"""
Dependencies for FastAPI

Model loading, saving, and utility functions.
"""

import json
import os
from pathlib import Path
from typing import Optional, Dict, Any

import joblib
import pandas as pd


def get_model_dir(model_dir: str = "models") -> Path:
    """Get the model directory path."""
    return Path(model_dir)


def load_metadata(model_dir: str = "models") -> dict:
    """Load metadata.json from model directory."""
    metadata_path = Path(model_dir) / "metadata.json"
    if metadata_path.exists():
        with open(metadata_path, "r", encoding="utf-8") as f:
            return json.load(f)
    return {}


def load_models(model_dir: str = "models") -> dict:
    """Load all model artifacts from directory.
    
    Returns dict with vectorizer and per-task models.
    """
    model_path = Path(model_dir)
    
    # Load vectorizer
    vectorizer_path = model_path / "tfidf_vectorizer.joblib"
    vectorizer = joblib.load(vectorizer_path) if vectorizer_path.exists() else None
    
    # Load per-task models
    models = {}
    for task in ["category", "priority", "component"]:
        task_models = {}
        for model_type in ["nb_model", "lr_model", "svc_model"]:
            model_file = model_path / f"{task}_{model_type}.joblib"
            task_models[model_type] = joblib.load(str(model_file)) if model_file.exists() else None
        
        # Also try loading the combined vectorizer for this task
        task_vectorizer_file = model_path / f"{task}_tfidf_vectorizer.joblib"
        task_vectorizer = joblib.load(str(task_vectorizer_file)) if task_vectorizer_file.exists() else vectorizer
        
        models[task] = {
            "nb_model": task_models["nb_model"],
            "lr_model": task_models["lr_model"],
            "svc_model": task_models["svc_model"],
            "vectorizer": task_vectorizer,
        }
    
    return {"vectorizer": vectorizer, "models": models}


def get_vectorizer(models: dict) -> Any:
    """Get the shared TF-IDF vectorizer from models dict.
    
    Accepts either the full load_models output or the inner models dict.
    """
    inner = models.get("models", models)  # Handle both formats
    if inner and "category" in inner:
        return inner["category"].get("vectorizer") or inner.get("vectorizer")
    return None


def predict_issue(
    title: str,
    body: str,
    repo: Optional[str],
    vectorizer,
    models: dict,
    top_k: int = 5,
) -> dict:
    """Make prediction for a single issue.
    
    Returns dict with category, priority, component, team, and duplicates.
    """
    import numpy as np
    
    # Combine title and body (title weighted higher)
    text = f"{title} {title} {body}"
    
    # Vectorize
    if vectorizer:
        X = vectorizer.transform([text])
    else:
        # Fallback: simple tokenization with params that work for single doc
        from sklearn.feature_extraction.text import TfidfVectorizer
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), min_df=1, max_df=1.0, sublinear_tf=True)
        X = vectorizer.fit_transform([text])
    
    predictions = {}
    
    # Category prediction (using calibrated SVC)
    if models and "category" in models and models["category"]["svc_model"]:
        svc = models["category"]["svc_model"]
        cat_pred = svc.predict(X)[0]
        try:
            cat_prob = svc.predict_proba(X)[0]
            cat_confidence = float(max(cat_prob))
        except (AttributeError, ValueError):
            cat_confidence = 0.5
        
        predictions["category"] = {
            "label": str(cat_pred),
            "confidence": round(cat_confidence, 4),
        }
    else:
        predictions["category"] = {"label": "Unknown", "confidence": 0.0}
    
    # Priority prediction (using Logistic Regression with class_weight balanced)
    if models and "priority" in models and models["priority"]["lr_model"]:
        lr = models["priority"]["lr_model"]
        pri_pred = lr.predict(X)[0]
        try:
            pri_prob = lr.predict_proba(X)[0]
            pri_confidence = float(max(pri_prob))
        except (AttributeError, ValueError):
            pri_confidence = 0.5
        
        predictions["priority"] = {
            "label": str(pri_pred),
            "confidence": round(pri_confidence, 4),
        }
    else:
        predictions["priority"] = {"label": "Medium", "confidence": 0.5}
    
    # Component prediction (using calibrated SVC)
    if models and "component" in models and models["component"]["svc_model"]:
        svc = models["component"]["svc_model"]
        comp_pred = svc.predict(X)[0]
        try:
            comp_prob = svc.predict_proba(X)[0]
            # Get top 3
            top_indices = comp_prob.argsort()[-3:][::-1]
            top3 = [(str(comp_prob[i]), float(comp_prob[i])) for i in top_indices]
            # Sort by confidence descending
            top3.sort(key=lambda x: x[1], reverse=True)
            comp_confidence = float(comp_prob[top_indices[0]])
        except (AttributeError, ValueError):
            top3 = [["Unknown", 0.5]]
            comp_confidence = 0.5
        
        predictions["component"] = {
            "label": str(comp_pred),
            "confidence": round(comp_confidence, 4),
            "top3": [[lbl, round(float(conf), 3)] for lbl, conf in top3],
        }
    else:
        predictions["component"] = {
            "label": "Other",
            "confidence": 0.5,
            "top3": [["Other", 0.5], ["Unknown", 0.3], ["API", 0.2]],
        }
    
    # Team prediction (derived from component)
    comp_label = predictions.get("component", {}).get("label", "Other")
    team_mapping = {
        "Authentication": "Backend",
        "Crash": "Backend",
        "API": "Backend",
        "Performance": "Backend",
        "UI": "Frontend",
        "Documentation": "Docs",
        "Crash": "Backend",
    }
    team = team_mapping.get(comp_label, "Unknown")
    
    # Duplicate detection
    from .predict import predict_duplicates as _predict_duplicates
    duplicates = _predict_duplicates(
        title=title,
        body=body,
        repo=repo,
        vectorizer=vectorizer,
        models=models,
        top_k=top_k,
    )
    
    predictions["team"] = team
    predictions["duplicates"] = duplicates
    
    return predictions