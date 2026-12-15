# Phase 4: Model Training & Evaluation

**Duration:** Days 4-5 (Dec 12-13, 2026)

## Status: Training & Evaluation Infrastructure Ready

### Completed Setup
- [x] Phases 1-3 infrastructure complete
- [x] `data/processed/issues.parquet` with clean text and mapped labels
- [x] `data/splits/{train,val,test}.parquet` with time-based splits
- [x] `src/issueclf/train.py` - Model training module
- [x] `src/issueclf/evaluate.py` - Evaluation metrics module
- [x] Label mapping YAMLs in `configs/label_mapping/`

## User Work: Phase 4 Tasks

### Step 1: Train ML Models
```bash
# Method A: Using Makefile
make train

# Method B: Using Python directly
python -m src.issueclf.train data/processed/issues.parquet
```

The training script will:
1. Load `train.parquet` and `val.parquet`
2. Fit `TfidfVectorizer(ngram_range=(1,2), min_df=3, max_df=0.9, sublinear_tf=True, max_features=100k, stop_words='english')` on train texts only
3. Train 3 models per task (Category, Priority, Component):
   - **Multinomial Naive Bayes** (fast, baseline)
   - **Logistic Regression** (main probabilistic model, `class_weight='balanced'`)
   - **LinearSVC** with `CalibratedClassifierCV` for probabilities
4. Compute train-set macro-F1 for each model
5. Save models to `models/vYYYYMMDD/` with `metadata.json`
6. Print comparison table

### Step 2: Verify Trained Models
```bash
# Check saved models
ls -la models/

# View metadata
cat models/metadata.json

# List model files
python -c "
import joblib
import os
model_dir = 'models/'
for f in os.listdir(model_dir):
    if f.endswith('.joblib'):
        print(f'  {f}')
"
```

### Step 3: Evaluate on Validation Set
```bash
# Using Makefile (if available)
make eval

# Or run evaluation directly
python -m src.issueclf.evaluate reports/metrics.json data/splits/val.parquet
```

The evaluation will:
1. Load the best trained model (or all three)
2. Transform val set texts using the fitted TF-IDF vectorizer
3. Generate predictions for category, priority, component
4. Compute metrics as specified in `09_EVALUATION_PLAN.md`:
   - **Category**: Macro-F1, per-class P/R/F1, confusion matrix
   - **Priority**: Macro-F1, within-one-level accuracy, ordinal MAE
   - **Component**: Top-1 and Top-3 accuracy, Macro-F1
5. Log results to `reports/metrics.json`

### Step 4: Review Evaluation Results
```bash
# Check the metrics file
cat reports/metrics.json

# Example output format:
{
  "category": {
    "macro_f1": 0.XXX,
    "per_class": {
      "Bug": {"precision": 0.XX, "recall": 0.XX, "f1": 0.XX},
      "Enhancement": {"precision": 0.XX, "recall": 0.XX, "f1": 0.XX},
      "Feature-request": {"precision": 0.XX, "recall": 0.XX, "f1": 0.XX}
    },
    "confusion_matrix": [[...]]
  },
  "priority": {
    "macro_f1": 0.XX,
    "within_one_accuracy": 0.XX,
    "ordinal_mae": 0.XX
  },
  "component": {
    "top1_accuracy": 0.XX,
    "top3_accuracy": 0.XX,
    "macro_f1": 0.XX,
    "per_class": {...}
  }
}
```

### Step 5: TF-IDF Experimentation (Optional but Recommended)
You can experiment with different TF-IDF parameters by modifying the `vectorizer_params` in `train.py`:
- `ngram_range=(1,3)` instead of `(1,2)`
- `max_features=50000` or `None` (no limit)
- `sublinear_tf=False` or `True`
- `stop_words=None` (keep stop words)
- `analyzer='char'`, `ngram_range=(3,5)` for character n-grams

Example experiment command:
```python
from src.issueclf.train import train_all_tasks
results = train_all_tasks(train_df, vectorizer_params={
    "ngram_range": (1, 3),
    "max_features": 50000,
    "sublinear_tf": False,
})
```

## Deliverables (End of Day 5)

### M3 (Modeling Lead):
- [ ] Three trained model artifacts per task (NB, LR, LinearSVC) with metadata
- [ ] `reports/metrics.json` with val set metrics for all tasks
- [ ] Best model selected per task (based on macro-F1)
- [ ] TF-IDF experiment results documented (at least one variant tried)
- [ ] Models ready for API ingestion

### M4 (Backend + Duplicate Detection):
- [ ] Model artifacts format compatible with API predict function
- [ ] API prediction contract verified (see Phase 5)
- [ ] Calibration of LinearSVC probabilities confirmed

### All Roles:
- [ ] `make train` runs end-to-end and produces valid output
- [ ] Metrics are reproducible (same data → same results with fixed seed)
- [ ] Baseline scores documented (majority class, keyword rules)

## Role-Specific Checklists

### M3 (Modeling Lead):
- [ ] Train NB, LR, LinearSVC for all 3 tasks (category, priority, component)
- [ ] Calibrate LinearSVC with `CalibratedClassifierCV`
- [ ] Evaluate on val set, log `reports/metrics.json`
- [ ] Select best model per task (highest val macro-F1)
- [ ] Experiment with at least one TF-IDF variant
- [ ] Document error analysis insights

### M4 (Backend + Duplicate Detection):
- [ ] Verify model artifacts can be loaded by API
- [ ] Test that `/predict` endpoint can use the saved models
- [ ] Ensure probability calibration works for confidence scores
- [ ] Begin thinking about duplicate detection index construction

### M2 (NLP / Features Lead):
- [ ] Verify preprocessing produces clean `text_clean` column
- [ ] Test label mapping consistency between raw labels and mapped columns
- [ ] Review TF-IDF experiment results
- [ ] Note any preprocessing improvements needed

### M1 (Data Engineer):
- [ ] Ensure train/val/test splits are correct and no leakage
- [ ] Verify data hash in model metadata matches processed data
- [ ] Update data card with model baseline scores

## Verification Commands Summary

```bash
# Full Phase 4 verification
echo "=== Trained Models ==="
ls -la models/

echo "=== Model Metadata ==="
cat models/metadata.json

echo "=== Validation Metrics ==="
cat reports/metrics.json

echo "=== Quick Test ==="
python -c "
import pandas as pd
from src.issueclf.train import load_models, get_model_dir

# Load models
model_dir = get_model_dir()
models = load_models(model_dir)
print(f'Loaded models from {model_dir}')

# Check what's loaded
for task in ['category', 'priority', 'component']:
    if task in models and 'svc_model' in models[task]:
        print(f'{task} SVC model loaded successfully')
    else:
        print(f'{task} model NOT fully loaded')
"
```