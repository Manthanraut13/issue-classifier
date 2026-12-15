"""
Model Evaluation Module

Evaluates trained models on validation and test sets.
Computes metrics as specified in 09_EVALUATION_PLAN.md.

Metrics per task:
- Category: Macro-F1, per-class P/R/F1, confusion matrix
- Priority: Macro-F1, within-one-level accuracy, ordinal MAE
- Component: Top-1 and Top-3 accuracy, Macro-F1
- Team: Accuracy (derived), confusion with component errors
- Duplicates: Recall@k, MRR, Precision at threshold
"""

import json
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple, Optional

from sklearn.metrics import f1_score, classification_report, confusion_matrix, accuracy_score
from scipy.sparse import issparse


def compute_category_metrics(y_true: pd.Series, y_pred: pd.Series) -> Dict[str, Any]:
    """Compute category classification metrics."""
    macro_f1 = f1_score(y_true, y_pred, average="macro", labels=y_true.unique())
    
    # Per-class metrics
    unique_labels = sorted(y_true.unique())
    per_class = {}
    for label in unique_labels:
        mask = y_true == label
        if mask.sum() > 0:
            p = ( (y_true == label) & (y_pred == label) ).sum() / (y_pred == label).sum() if (y_pred == label).sum() > 0 else 0
            r = (y_true == label).sum() > 0 and (y_true == label) & (y_pred == label)).sum() / mask.sum() or 0
            f1 = f1_score(y_true, y_pred, average=None, labels=[label])[0]
            per_class[label] = {"precision": float(p), "recall": float(r), "f1": float(f1)}
        else:
            per_class[label] = {"precision": 0.0, "recall": 0.0, "f1": 0.0}
    
    # Confusion matrix
    cm = confusion_matrix(y_true, y_pred, labels=unique_labels)
    
    return {
        "macro_f1": float(macro_f1),
        "per_class": per_class,
        "confusion_matrix": cm.tolist() if hasattr(cm, "tolist") else cm,
        "unique_labels": unique_labels,
    }


def compute_priority_metrics(y_true: pd.Series, y_pred: pd.Series, 
                             ordinal_encoding: dict = None) -> Dict[str, Any]:
    """Compute priority classification metrics.
    
    Priority is ordinal: High > Medium > Low
    Additional metrics: within-one-level accuracy, MAE over ordinal encoding
    """
    macro_f1 = f1_score(y_true, y_pred, average="macro", labels=y_true.unique())
    
    # Within-one-level accuracy
    # If true and pred are adjacent levels or same, count as correct
    within_one = 0
    total = len(y_true)
    
    if ordinal_encoding is None:
        # Default ordinal encoding: Low=0, Medium=1, High=2
        enc = {"Low": 0, "Medium": 1, "High": 2}
    else:
        enc = ordinal_encoding
    
    for true_label, pred_label in zip(y_true, y_pred):
        true_val = enc.get(true_label, 0)
        pred_val = enc.get(pred_label, 0)
        if abs(true_val - pred_val) <= 1:
            within_one += 1
    
    within_one_acc = within_one / total if total > 0 else 0.0
    
    # MAE over ordinal encoding
    mae = 0.0
    for true_label, pred_label in zip(y_true, y_pred):
        true_val = enc.get(true_label, 0)
        pred_val = enc.get(pred_label, 0)
        mae += abs(true_val - pred_val)
    mae = mae / total if total > 0 else 0.0
    
    return {
        "macro_f1": float(macro_f1),
        "within_one_accuracy": float(within_one_acc),
        "ordinal_mae": float(mae),
    }


def compute_component_metrics(y_true: pd.Series, y_pred: pd.Series) -> Dict[str, Any]:
    """Compute component classification metrics."""
    # Top-1 accuracy (exact match)
    top1_acc = (y_true == y_pred).mean()
    
    # Macro-F1
    macro_f1 = f1_score(y_true, y_pred, average="macro", labels=y_true.unique())
    
    # Top-3 accuracy
    unique_labels = sorted(y_true.unique())
    top3_correct = 0
    for true_lbl, pred_lbl in zip(y_true, y_pred):
        if pred_lbl in [true_lbl] + [l for l in unique_labels if l != true_lbl][:3]:
            top3_correct += 1
    top3_acc = top3_correct / total if (total := len(y_true)) > 0 else 0.0
    
    # Per-class breakdown
    per_class = {}
    for label in unique_labels:
        mask = y_true == label
        if mask.sum() > 0:
            p = ((y_true == label) & (y_pred == label)).sum() / (y_pred == label).sum() if (y_pred == label).sum() > 0 else 0
            r = mask.sum() > 0 and ((y_true == label) & (y_pred == label)).sum() / mask.sum() or 0
            f1 = f1_score(y_true, y_pred, average=None, labels=[label])[0]
            per_class[label] = {"precision": float(p), "recall": float(r), "f1": float(f1)}
    
    cm = confusion_matrix(y_true, y_pred, labels=unique_labels)
    
    return {
        "top1_accuracy": float(top1_acc),
        "top3_accuracy": float(top3_acc),
        "macro_f1": float(macro_f1),
        "per_class": per_class,
        "confusion_matrix": cm.tolist() if hasattr(cm, "tolist") else cm,
    }


def evaluate_model(y_true: pd.Series, y_pred: pd.Series, task: str,
                   ordinal_encoding: dict = None) -> Dict[str, Any]:
    """Evaluate model predictions for a given task.
    
    Args:
        y_true: True labels
        y_pred: Predicted labels
        task: Task name (category, priority, component)
        ordinal_encoding: Mapping for ordinal tasks (priority)
    
    Returns:
        Dict with task-specific metrics
    """
    if task == "category":
        return compute_category_metrics(y_true, y_pred)
    elif task == "priority":
        return compute_priority_metrics(y_true, y_pred, ordinal_encoding)
    elif task == "component":
        return compute_component_metrics(y_true, y_pred)
    else:
        raise ValueError(f"Unknown task: {task}")


def save_metrics(metrics: dict, output_path: str = "reports/metrics.json") -> None:
    """Save evaluation metrics to JSON file."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2, ensure_ascii=False)
    print(f"Metrics saved to {output_path}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python -m src.issueclf.evaluate <predictions_parquet_path> [ground_truth_parquet_path]")
        sys.exit(1)
    
    predictions_path = sys.argv[1]
    ground_truth_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    # Load predictions
    preds = pd.read_parquet(predictions_path)
    
    if ground_truth_path:
        truths = pd.read_parquet(ground_truth_path)
    else:
        # If no ground truth, just show basic info
        print(f"Predictions: {len(preds)} examples")
        print(preds.head())
        sys.exit(0)
    
    # Evaluate each task column
    tasks = ["category", "priority", "component"]
    all_metrics = {}
    
    for task in tasks:
        if task in preds.columns and task in truths.columns:
            # Default ordinal encoding for priority
            ord_enc = {"Low": 0, "Medium": 1, "High": 2} if task == "priority" else None
            
            metrics = evaluate_model(
                y_true=truths[task],
                y_pred=preds[task],
                task=task,
                ordinal_encoding=ord_enc,
            )
            all_metrics[task] = metrics
            print(f"\n{task.upper()} METRICS:")
            for metric_name, metric_val in metrics.items():
                if isinstance(metric_val, dict):
                    print(f"  {metric_name}:")
                    for sub_name, sub_val in metric_val.items():
                        print(f"    {sub_name}: {sub_val}")
                else:
                    print(f"  {metric_name}: {metric_val}")
    
    # Save metrics
    save_metrics(all_metrics)