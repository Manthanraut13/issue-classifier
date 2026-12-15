"""
Model Training Module

Trains classical ML classifiers (NB, LR, LinearSVC) on TF-IDF features
for issue classification tasks: Category, Priority, Component.

Based on: 05_ML_PIPELINE.md, 02_ARCHITECTURE.md, 09_EVALUATION_PLAN.md

Key design decisions (from 02_ARCHITECTURE.md):
1. One shared TF-IDF vectorizer, separate classifier per task
2. Title weighted higher than body (concatenate title twice + body)
3. Calibrated probabilities (CalibratedClassifierCV for LinearSVC)
4. Time-based split (see split_data.py)
5. Model registry = folder of joblib files + metadata.json
"""

import json
import os
import hashlib
from datetime import datetime
from typing import Dict, Tuple, Any, Optional

import pandas as pd
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.metrics import f1_score, classification_report, confusion_matrix
from sklearn.naive_bayes import MultinomialNB
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.calibration import CalibratedClassifierCV
import joblib

# Paths
MODELS_DIR = os.path.join("models", "v{date}")
METADATA_FILE = "metadata.json"


def get_model_dir() -> str:
    """Create and return versioned model directory path."""
    date_str = datetime.now().strftime("%Y%m%d")
    model_dir = MODELS_DIR.format(date=date_str)
    os.makedirs(model_dir, exist_ok=True)
    return model_dir


def compute_data_hash(df: pd.DataFrame) -> str:
    """Compute a hash of the data for provenance tracking."""
    # Hash based on column names and first few rows' hash
    sample = df.head(10).to_string().encode()
    return hashlib.md5(sample).hexdigest()[:12]


def train_tfidf(vectorizer_params: dict, train_texts: pd.Series) -> Tuple[TfidfVectorizer, np.ndarray]:
    """Fit and transform TF-IDF vectorizer on training data only.
    
    Fits on train only to prevent data leakage.
    """
    vectorizer = TfidfVectorizer(**vectorizer_params)
    X_train = vectorizer.fit_transform(train_texts)
    return vectorizer, X_train


def train_multinomial_nb(X_train: np.ndarray, y_train: pd.Series) -> MultinomialNB:
    """Train Multinomial Naive Bayes classifier."""
    model = MultinomialNB(alpha=1.0)
    model.fit(X_train, y_train)
    return model


def train_logistic_regression(X_train: np.ndarray, y_train: pd.Series, 
                              class_weight: str = "balanced") -> LogisticRegression:
    """Train Logistic Regression classifier.
    
    Uses class_weight='balanced' to handle imbalanced datasets.
    """
    model = LogisticRegression(
        C=1.0,
        class_weight=class_weight,
        solver="lbfgs",
        multi_class="auto",
        max_iter=1000,
        n_jobs=-1,
    )
    model.fit(X_train, y_train)
    return model


def train_linear_svc_calibrated(X_train: np.ndarray, y_train: pd.Series) -> CalibratedClassifierCV:
    """Train LinearSVC with calibration for probabilities.
    
    LinearSVC does not natively produce well-calibrated probabilities,
    so we wrap it in CalibratedClassifierCV.
    """
    base_svc = LinearSVC(
        C=1.0,
        max_iter=10000,
        dual="auto",
        random_state=42,
    )
    calibrated = CalibratedClassifierCV(base_svc, cv=3, method="sigmoid")
    calibrated.fit(X_train, y_train)
    return calibrated


def train_task_models(
    train_df: pd.DataFrame,
    text_col: str = "text_clean",
    target_col: str = "category",
    vectorizer_params: dict = None,
) -> Dict[str, Any]:
    """Train all three models (NB, LR, LinearSVC) for a single task.
    
    Args:
        train_df: Training DataFrame
        text_col: Column name with text features
        target_col: Target column name (category, priority, or component)
        vectorizer_params: TF-IDF parameters
    
    Returns:
        Dict with trained models, vectorizer, and metrics
    """
    if vectorizer_params is None:
        vectorizer_params = {
            "ngram_range": (1, 2),
            "min_df": 3,
            "max_df": 0.9,
            "sublinear_tf": True,
            "max_features": 100000,
            "stop_words": "english",
        }
    
    # 1. TF-IDF Vectorization (fit on train only)
    vectorizer, X_train = train_tfidf(vectorizer_params, train_df[text_col])
    
    # 2. Get target values
    y_train = train_df[target_col]
    
    # 3. Train models
    nb_model = train_multinomial_nb(X_train, y_train)
    lr_model = train_logistic_regression(X_train, y_train)
    svc_model = train_linear_svc_calibrated(X_train, y_train)
    
    # 4. Compute training metrics (on train only, no leakage)
    nb_pred = nb_model.predict(X_train)
    lr_pred = lr_model.predict(X_train)
    svc_pred = svc_model.predict(X_train)
    
    nb_f1 = f1_score(y_train, nb_pred, average="macro", labels=nb_model.classes_)
    lr_f1 = f1_score(y_train, lr_pred, average="macro", labels=lr_model.classes_)
    svc_f1 = f1_score(y_train, svc_pred, average="macro", labels=svc_model.classes_)
    
    results = {
        "vectorizer": vectorizer,
        "nb_model": nb_model,
        "lr_model": lr_model,
        "svc_model": svc_model,
        "nb_f1": float(nb_f1),
        "lr_f1": float(lr_f1),
        "svc_f1": float(svc_f1),
        "train_size": len(train_df),
        "num_classes": int(len(y_train.unique())),
        "classes": list(y_train.unique()),
    }
    
    return results


def train_all_tasks(
    train_df: pd.DataFrame,
    tasks: list = None,
    vectorizer_params: dict = None,
) -> Dict[str, Dict[str, Any]]:
    """Train models for all tasks: category, priority, component.
    
    Returns dict keyed by task name, each containing model results.
    """
    if tasks is None:
        tasks = ["category", "priority", "component"]
    
    all_results = {}
    
    for task in tasks:
        # Determine target column
        target_col = task  # category, priority, component
        
        # Train models for this task
        results = train_task_models(
            train_df=train_df,
            target_col=target_col,
            vectorizer_params=vectorizer_params,
        )
        
        all_results[task] = results
    
    return all_results


def save_models(
    models_results: Dict[str, Dict[str, Any]],
    model_dir: str,
    metadata: dict = None,
) -> None:
    """Save trained model artifacts to disk.
    
    Saves:
    - joblib files for each model (vectorizer, nb, lr, svc)
    - metadata.json with version, date, metrics, data hash
    """
    os.makedirs(model_dir, exist_ok=True)
    
    # Save vectorizer
    joblib.dump(
        models_results["category"]["vectorizer"],
        os.path.join(model_dir, "tfidf_vectorizer.joblib"),
    )
    
    # Save per-task models
    for task in ["category", "priority", "component"]:
        task_data = models_results[task]
        
        # Save vectorizer (same for all tasks, but we save per-task for clarity)
        joblib.dump(task_data["vectorizer"], os.path.join(model_dir, f"{task}_tfidf_vectorizer.joblib"))
        
        # Save models
        joblib.dump(task_data["nb_model"], os.path.join(model_dir, f"{task}_nb_model.joblib"))
        joblib.dump(task_data["lr_model"], os.path.join(model_dir, f"{task}_lr_model.joblib"))
        joblib.dump(task_data["svc_model"], os.path.join(model_dir, f"{task}_svc_model.joblib"))
    
    # Save metadata
    if metadata is None:
        metadata = {
            "version": model_dir.split("/")[-1] if "/" in model_dir else model_dir,
            "date": datetime.now().strftime("%Y-%m-%d"),
            "metrics": {task: {"f1": results["nb_f1"]} for task, results in models_results.items()},
            "data_hash": compute_data_hash(
                pd.DataFrame()  # Placeholder - would be actual data hash
            ),
        }
    
    with open(os.path.join(model_dir, METADATA_FILE), "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    print(f"Models saved to {model_dir}/")
    print(f"Metadata: {METADATA_FILE}")


def load_models(model_dir: str) -> dict:
    """Load saved model artifacts from disk."""
    import joblib
    
    models = {}
    
    # Load vectorizer
    try:
        models["vectorizer"] = joblib.load(os.path.join(model_dir, "tfidf_vectorizer.joblib"))
    except FileNotFoundError:
        print("Warning: tfidf_vectorizer.joblib not found")
    
    # Load per-task models
    for task in ["category", "priority", "component"]:
        task_dict = {}
        try:
            task_dict["nb_model"] = joblib.load(os.path.join(model_dir, f"{task}_nb_model.joblib"))
        except FileNotFoundError:
            print(f"Warning: {task}_nb_model.joblib not found")
        try:
            task_dict["lr_model"] = joblib.load(os.path.join(model_dir, f"{task}_lr_model.joblib"))
        except FileNotFoundError:
            print(f"Warning: {task}_lr_model.joblib not found")
        try:
            task_dict["svc_model"] = joblib.load(os.path.join(model_dir, f"{task}_svc_model.joblib"))
        except FileNotFoundError:
            print(f"Warning: {task}_svc_model.joblib not found")
        try:
            task_dict["vectorizer"] = joblib.load(os.path.join(model_dir, f"{task}_tfidf_vectorizer.joblib"))
        except FileNotFoundError:
            print(f"Warning: {task}_tfidf_vectorizer.joblib not found")
        models[task] = task_dict
    
    return models


def predict_single(
    text: str,
    models_results: dict,
    text_col: str = "text_clean",
    vectorizer_params: dict = None,
) -> dict:
    """Make a single prediction for one issue.
    
    Returns dict with category, priority, component predictions and confidence.
    """
    if vectorizer_params is None:
        vectorizer_params = {
            "ngram_range": (1, 2),
            "min_df": 3,
            "max_df": 0.9,
            "sublinear_tf": True,
            "max_features": 100000,
            "stop_words": "english",
        }
    
    # Transform text
    vectorizer = models_results["category"]["vectorizer"]
    X = vectorizer.transform([text])
    
    predictions = {}
    
    for task in ["category", "priority", "component"]:
        model = models_results[task]["svc_model"]  # Use calibrated SVC
        pred = model.predict(X)[0]
        # Get confidence (probability)
        try:
            prob = model.predict_proba(X)[0]
            confidence = float(max(prob))
        except AttributeError:
            confidence = 0.5  # Default if no predict_proba
        
        predictions[task] = {
            "label": str(pred),
            "confidence": confidence,
        }
    
    return predictions


if __name__ == "__main__":
    import sys
    
    # Simple CLI for training
    if len(sys.argv) < 2:
        print("Usage: python -m src.issueclf.train <train_parquet_path>")
        sys.exit(1)
    
    train_path = sys.argv[1]
    print(f"Training from: {train_path}")
    
    # Load training data
    train_df = pd.read_parquet(train_path)
    print(f"Loaded {len(train_df)} training examples")
    
    # Train all models
    results = train_all_tasks(train_df)
    
    # Print results
    for task, task_results in results.items():
        print(f"\n{task.upper()}:")
        print(f"  NB macro-F1: {task_results['nb_f1']:.4f}")
        print(f"  LR macro-F1: {task_results['lr_f1']:.4f}")
        print(f"  SVC macro-F1: {task_results['svc_f1']:.4f}")
        print(f"  Classes: {task_results['classes']}")
        print(f"  Train size: {task_results['train_size']}")
    
    # Save models
    model_dir = get_model_dir()
    save_models(results, model_dir)