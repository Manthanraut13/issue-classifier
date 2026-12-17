"""
FastAPI Backend for Issue Classification

Serves trained ML models via REST endpoints as specified in 06_API_SPEC.md.
Endpoints:
- GET /health - Liveness + model version
- POST /predict - Classify one issue
- POST /predict/batch - Classify up to 500 issues
- POST /duplicates - Top-k similar issues
- GET /issues/fetch - Fetch live GitHub issue and classify
- GET /metrics - Stored evaluation metrics
- GET /clusters - Cluster summary for dashboard
"""

import time
import sys
import os
from pathlib import Path

# Ensure the package can be imported via relative imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import uvicorn
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from typing import Optional

from .schemas import (
    PredictRequest, BatchPredictRequest, DuplicateRequest,
    IssueFetchRequest, MetricsRequest, PredictResponse,
    HealthResponse, ErrorResponse, DuplicateResponse,
    CategoryResponse, PriorityResponse, ComponentResponse
)
from .deps import load_models, load_metadata, get_vectorizer
from .predict import predict_issue, predict_duplicates

# Initialize FastAPI app
app = FastAPI(
    title="Issue Classifier API",
    description="AI-Powered GitHub Issue Classification",
    version="v1.0.0",
)

# CORS - will be configured for dashboard origin
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501"],  # Streamlit default
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state for models and metadata
model_state = {
    "loaded": False,
    "model_version": "vunknown",
    "metadata": {},
    "vectorizer": None,
    "models": {},  # per-task models
    "start_time": None,
}


@app.on_event("startup")
def startup_event():
    """Load models at startup."""
    import os
    from pathlib import Path
    
    model_dir = os.environ.get("MODEL_DIR", "models")
    model_path = Path(model_dir)
    
    if model_path.exists():
        loaded = load_models(str(model_path))
        metadata = load_metadata(str(model_path))
        
        model_state.update({
            "loaded": True,
            "model_version": metadata.get("version", "vunknown"),
            "metadata": metadata,
            "vectorizer": loaded.get("vectorizer"),
            "models": loaded,
        })
        
        model_state["start_time"] = time.time()
        
        print(f"Models loaded from {model_dir}")
        print(f"Model version: {model_state['model_version']}")
    else:
        print(f"Warning: Model directory {model_dir} not found.")
        print("API will return 503 until models are loaded.")


@app.get("/health", response_model=HealthResponse)
def health_check():
    """Liveness + model version endpoint."""
    elapsed = None
    if model_state["start_time"]:
        elapsed = time.time() - model_state["start_time"]
    
    status = "ok" if model_state["loaded"] else "initializing"
    
    return HealthResponse(
        status=status,
        model_version=model_state["model_version"],
        uptime=round(elapsed, 2) if elapsed else None,
    )


@app.post("/predict", response_model=PredictResponse)
def predict(request: PredictRequest):
    """Classify one issue."""
    if not model_state["loaded"]:
        raise HTTPException(status_code=503, detail="Models not loaded. Waiting for startup...")
    
    # Run prediction
    result = predict_issue(
        title=request.title,
        body=request.body,
        repo=request.repo,
        vectorizer=model_state["vectorizer"],
        models=model_state["models"],
        top_k=request.top_k_duplicates,
    )
    
    return PredictResponse(
        category=CategoryResponse(label=result["category"]["label"], confidence=result["category"]["confidence"]),
        priority=PriorityResponse(label=result["priority"]["label"], confidence=result["priority"]["confidence"]),
        component=ComponentResponse(
            label=result["component"]["label"],
            top3=[[lbl, round(conf, 3)] for lbl, conf in result["component"]["top3"]]
        ),
        team=result["team"],
        duplicates=[
            DuplicateResponse(
                number=d["number"],
                title=d["title"],
                similarity=round(d["similarity"], 3),
                url=d.get("url", "")
            )
            for d in result["duplicates"]
        ],
        model_version=model_state["model_version"],
    )


@app.post("/predict/batch")
def predict_batch(request: BatchPredictRequest):
    """Classify up to 500 issues."""
    if not model_state["loaded"]:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    results = []
    for issue in request.issues:
        result = predict_issue(
            title=issue.title,
            body=issue.body,
            repo=issue.repo,
            vectorizer=model_state["vectorizer"],
            models=model_state["models"],
            top_k=request.top_k_duplicates,
        )
        results.append(result)
    
    return {"results": results, "count": len(results)}


@app.post("/duplicates", response_model=dict)
def detect_duplicates(request: DuplicateRequest):
    """Top-k similar issues via cosine similarity."""
    if not model_state["loaded"]:
        raise HTTPException(status_code=503, detail="Models not loaded")
    
    result = predict_duplicates(
        title=request.title,
        body=request.body,
        repo=request.repo,
        vectorizer=model_state["vectorizer"],
        models=model_state["models"],
        top_k=request.top_k,
        threshold=request.similarity_threshold,
    )
    
    return {
        "query": {"title": request.title, "body": request.body},
        "duplicates": [
            {
                "number": d["number"],
                "title": d["title"],
                "similarity": round(d["similarity"], 4),
                "url": d.get("url", "")
            }
            for d in result["duplicates"]
        ],
        "top_k": request.top_k,
        "threshold": request.similarity_threshold,
    }


@app.get("/issues/fetch")
def fetch_issue(request: IssueFetchRequest):
    """Fetch a live GitHub issue and classify it."""
    import requests
    
    # Parse issue number from URL
    # Expected format: https://github.com/owner/issue/issues/1234
    try:
        parts = request.url.rstrip("/").split("/")
        if len(parts) >= 6 and parts[3] == "issues":
            owner = parts[1]
            repo = parts[2]
            issue_number = int(parts[5])
        else:
            raise ValueError("Invalid GitHub issue URL format")
    except (ValueError, IndexError) as e:
        raise HTTPException(status_code=422, detail=f"Invalid GitHub issue URL: {e}")
    
    # Fetch from GitHub API
    token = os.environ.get("GITHUB_TOKEN", "")
    headers = {}
    if token:
        headers["Authorization"] = f"token {token}"
    
    api_url = f"https://api.github.com/repos/{owner}/{repo}/issues/{issue_number}"
    
    try:
        response = requests.get(api_url, headers=headers, timeout=30)
        if response.status_code == 403:
            raise HTTPException(status_code=503, detail="GitHub API rate limited")
        if response.status_code != 200:
            raise HTTPException(status_code=404, detail=f"Issue not found ({response.status_code})")
        
        github_issue = response.json()
    except requests.exceptions.RequestException as e:
        raise HTTPException(status_code=503, detail=f"Failed to fetch from GitHub: {e}")
    
    # Classify the fetched issue
    title = github_issue.get("title", "")
    body = github_issue.get("body") or ""
    labels = github_issue.get("labels", [])
    label_names = [lbl.get("name", "") for lbl in labels]
    
    # Run prediction
    result = predict_issue(
        title=title,
        body=body,
        repo=f"{owner}/{repo}",
        vectorizer=model_state["vectorizer"],
        models=model_state["models"],
        top_k=request.top_k_duplicates,
    )
    
    # Build response
    duplicates = result["duplicates"]
    
    return {
        "issue_number": issue_number,
        "title": title,
        "body": body,
        "category": result["category"],
        "priority": result["priority"],
        "component": result["component"],
        "team": result["team"],
        "duplicates": duplicates,
        "model_version": model_state["model_version"],
    }


@app.get("/metrics")
def get_metrics():
    """Stored evaluation metrics of the loaded model."""
    metadata = model_state.get("metadata", {})
    
    # Try to load reports/metrics.json if available
    import os
    metrics_path = "reports/metrics.json"
    if os.path.exists(metrics_path):
        with open(metrics_path, "r", encoding="utf-8") as f:
            metrics = json.load(f)
        return {"stored_metrics": metrics, "model_version": model_state["model_version"]}
    
    # Return metadata metrics if no stored metrics
    return {
        "stored_metrics": metadata.get("metrics", {}),
        "model_version": model_state["model_version"],
        "note": "No reports/metrics.json found; returning model metadata metrics",
    }


@app.get("/clusters")
def get_clusters():
    """Cluster summary for the dashboard."""
    # Try to load cluster data
    try:
        # Check if cluster data exists
        import os
        import pandas as pd
        
        # Try loading from parquet if available
        train_path = "data/splits/train.parquet"
        if os.path.exists(train_path):
            df = pd.read_parquet(train_path)
            # Return basic issue count and categories as proxy for cluster info
            return {
                "clusters": {
                    "note": "Cluster analysis available via dashboard",
                    "total_issues": len(df),
                    "categories": df['category'].value_counts().to_dict() if 'category' in df.columns else {},
                    "repos": df['repo'].value_counts().to_dict() if 'repo' in df.columns else {}
                }
            }
        else:
            return {
                "clusters": {
                    "note": "Training data not found",
                    "total_issues": 0,
                    "message": "Run training to enable cluster analysis"
                }
            }
    except Exception as e:
        return {
            "clusters": {
                "note": "Cluster data unavailable",
                "error": str(e),
                "message": "Clustering could not be computed"
            }
        }


@app.exception_handler(HTTPException)
def http_exception_handler(request, exc):
    """Custom HTTP exception handler."""
    return {"detail": exc.detail}


def main():
    """Run the FastAPI server."""
    uvicorn.run("api.main:app", host="0.0.0.0", port=8000, reload=True)


if __name__ == "__main__":
    main()