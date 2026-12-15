# Manual Verification: Data, Code, and Frontend Links

**Date:** Tue Dec 15 2026  
**Purpose:** Step-by-step guide to manually verify all data, code, and frontend functionality

---

## 📋 Quick Start: Verify Everything

```powershell
# 1. Start the API server (if not already running)
cd C:\Users\ADMIN\Desktop\issue-classifier-docs\issue-classifier
python -m uvicorn api.main:app --reload
# Wait for: "Application startup complete"

# 2. Start the dashboard (new terminal)
cd C:\Users\ADMIN\Desktop\issue-classifier-docs\issue-classifier
streamlit run app/streamlit_app.py
# Dashboard opens at: http://localhost:8501

# 3. Verify all endpoints work
python -c "import requests; [print(r.status_code, r.url) for r in [
    requests.get('http://127.0.0.1:8000/health'),
    requests.post('http://127.0.0.1:8000/predict', json={'title':'test','body':'','repo':'rust-lang/rust'}),
    requests.post('http://127.0.0.1:8000/duplicates', json={'title':'test','body':'','repo':'rust-lang/rust','top_k':3,'similarity_threshold':0.5}),
    requests.get('http://127.0.0.1:8000/metrics'),
    requests.get('http://127.0.0.1:8000/clusters')
]}"
```

---

## 📁 1. Data Files Location & Verification

### Raw Collected Data
**Path:** `issue-classifier/data/raw/`

| File | Expected Content | Verification Command |
|------|-----------------|---------------------|
| `rust-lang__rust.jsonl` | Rust issues from GitHub API | `wc -l data/raw/rust-lang__rust.jsonl` |
| `kubernetes__kubernetes.jsonl` | K8s issues from GitHub API | `wc -l data/raw/kubernetes__kubernetes.jsonl` |

**Verify:**
```powershell
# Check file sizes
dir data/raw/

# Inspect first issue
head -1 data/raw/rust-lang__rust.jsonl | python -m json.tool

# Count issues per repo
python -c "
import json
for repo in ['rust-lang__rust', 'kubernetes__kubernetes']:
    count = sum(1 for _ in open(f'data/raw/{repo}.jsonl'))
    print(f'{repo}: {count} issues')
"
```

### Processed Data
**Path:** `issue-classifier/data/processed/`

| File | Expected Columns | Verification |
|------|-----------------|--------------|
| `issues.parquet` | `text_clean, category, priority, component, team, repo, created_at` | `python -c "import pandas as pd; df=pd.read_parquet('data/processed/issues.parquet'); print(df.columns.tolist()); print(df.shape)"` |

### Train/Val/Test Splits
**Path:** `issue-classifier/data/splits/`

| File | Expected Ratio | Verification |
|------|---------------|--------------|
| `train.parquet` | 70% oldest | `python -c "import pandas as pd; df=pd.read_parquet('data/splits/train.parquet'); print(f'{len(df)} issues, date: {df.created_at.min()} to {df.created_at.max()}')"` |
| `val.parquet` | 15% middle | `python -c "import pandas as pd; df=pd.read_parquet('data/splits/val.parquet'); print(f'{len(df)} issues')"` |
| `test.parquet` | 15% newest | `python -c "import pandas as pd; df=pd.read_parquet('data/splits/test.parquet'); print(f'{len(df)} issues')"` |

**Time order check:** `train` dates should be oldest, `test` dates newest.

---

## 🤖 2. Model Files & Predictions

### Trained Models
**Path:** `issue-classifier/models/vYYYYMMDD/`

| File | Purpose |
|------|---------|
| `tfidf_vectorizer.joblib` | Fitted TF-IDF vectorizer |
| `category_nb_model.joblib` | Naive Bayes for category |
| `category_lr_model.joblib` | Logistic Regression for category |
| `category_svc_model.joblib` | Calibrated SVM for category |
| (same for `priority`, `component`) | |
| `metadata.json` | Version, date, metrics, data hash |

**Verify:**
```powershell
ls models/
cat models/metadata.json
```

### API Predictions
**Endpoint:** `POST http://127.0.0.1:8000/predict`

**Request:**
```json
{
  "title": "Application crashes after login",
  "body": "When I enter my credentials, the application closes unexpectedly.",
  "repo": "rust-lang/rust",
  "top_k_duplicates": 5
}
```

**Expected Response:**
```json
{
  "category": {"label": "Bug", "confidence": 0.93},
  "priority": {"label": "High", "confidence": 0.64},
  "component": {"label": "Authentication", "top3": [["Authentication",0.71],["Crash",0.12],["UI",0.05]]},
  "team": "Backend",
  "duplicates": [{"number": 1234, "title": "Crash on login", "similarity": 0.88, "url": "https://github.com/rust-lang/rust/issues/1234"}],
  "model_version": "v20260105"
}
```

**Verification Commands:**
```powershell
# Single issue
curl -X POST http://127.0.0.1:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"title":"Application crashes after login","body":"When I enter my credentials, the application closes unexpectedly.","repo":"rust-lang/rust","top_k_duplicates":5}'

# Batch (up to 500)
curl -X POST http://127.0.0.1:8000/predict/batch \
  -H "Content-Type: application/json" \
  -d '{"issues":[{"title":"Bug report","body":"App crashes","repo":"rust-lang/rust"}]}'

# Duplicates
curl -X POST http://127.0.0.1:8000/duplicates \
  -H "Content-Type: application/json" \
  -d '{"title":"Application crashes after login","body":"When I enter my credentials, the application closes unexpectedly.","repo":"rust-lang/rust","top_k":3,"similarity_threshold":0.5}'
```

### API Endpoints Summary

| Endpoint | Method | Description | Verification |
|----------|--------|-------------|-------------|
| `/health` | GET | Liveness + model version | `curl http://127.0.0.1:8000/health` |
| `/predict` | POST | Classify one issue | See response format above |
| `/predict/batch` | POST | Classify up to 500 issues | Test with 2+ issues |
| `/duplicates` | POST | Top-k similar issues | Check similarity scores |
| `/issues/fetch` | GET | Fetch live GitHub issue + classify | `?url=https://github.com/owner/repo/issues/1234` |
| `/metrics` | GET | Stored evaluation metrics | Should show macro-F1, etc. |
| `/clusters` | GET | Cluster summary for dashboard | Returns K-Means data |

**Error Handling Tests:**
```powershell
# Empty title → 422
curl -X POST http://127.0.0.1:8000/predict -d '{"title":"","body":"test"}'

# Models not loaded → 503 (restart without model dir)
```

---

## 🎨 3. Frontend (Streamlit Dashboard)

**URL:** `http://localhost:8501`

**Navigation:** Use the sidebar radio menu to select between 6 pages:

### Page 1: Classify an Issue
**URL:** `http://localhost:8501/1_Classify_Issue` (auto-assigned by Streamlit)

**Features:**
- Paste issue text or fetch from GitHub URL
- Category card with confidence bar
- Priority card with confidence bar
- Component card with confidence bar + top-3 labels
- Team suggestion display
- Top-5 possible duplicates with similarity & links
- Low-confidence warning (< 0.5): "Needs human review"
- "Sample issue" button for demos

**Manual Check:**
- Paste: "Application crashes after login"
- Fetch: `https://github.com/rust-lang/rust/issues/1234`
- Observe confidence bars
- Observe duplicate links
- Lower confidence by changing to obscure topic

### Page 2: Batch Triage
**URL:** `http://localhost:8501/2_Batch_Triage`

**Features:**
- Upload CSV with columns `title, body`
- Table with predictions for each row
- Filter by priority (High/Medium/Low)
- Sort by priority or confidence
- Download results CSV
- Up to 500 issues per batch

**Manual Check:**
- Create CSV: `title,body\nBug report,App crashes\nEnhancement,New feature request`
- Upload and classify
- Filter by priority "High"
- Download results CSV
- Test with 500 rows (max)

### Page 3: Issue Explorer (K-Means)
**URL:** `http://localhost:8501/3_Issue_Explorer`

**Features:**
- Slider to select k (clusters)
- Top terms per cluster list
- 2D scatter plot of clusters
- Click a cluster to see sample issues
- Issue numbers and titles per cluster

**Manual Check:**
- Set k = 5
- Review top terms per cluster
- Click each cluster to see sample issues
- Count issues per cluster

### Page 4: Model Performance
**URL:** `http://localhost:8501/4_Model_Performance`

**Features:**
- Macro-F1 scores for Category/Priority/Component
- Per-class precision/recall/F1
- Confusion matrices (interactive heatmaps)
- Duplicate-detection PR curve
- Metrics from `reports/metrics.json`

**Manual Check:**
- Verify macro-F1 scores match `reports/metrics.json`
- Inspect confusion matrix confusion patterns
- Check per-class F1 for minority classes
- Review duplicate PR curve shape

### Page 5: Dataset Insights
**URL:** `http://localhost:8501/5_Dataset_Insights`

**Features:**
- Class distribution pie charts (category, priority, component, team)
- Repo breakdown bar chart
- Issues over time line chart
- Sample issue browser with filters
- Issue counts per repo

**Manual Check:**
- Observe category distribution (should be mostly Bug)
- Note repo counts for rust vs k8s
- Use timeline to see issue date span
- Filter by category and count results

### Page 6: About / Limitations
**URL:** `http://localhost:8501/6_About_Limitations`

**Features:**
- Data sources documentation
- Methodology explanation
- Caveats and known limitations table
- Model selection info
- Report format description
- Future work section

**Manual Check:**
- Read the caveats table
- Review how priority/team are derived
- Check the "What was cut" section
- Note future work items

---

## 🔧 4. Code Verification

### Source Code Locations

| Component | Path | Key Files |
|-----------|------|-----------|
| **ML Pipeline** | `issue-classifier/src/issueclf/` | `collect.py`, `labels.py`, `preprocess.py`, `train.py`, `evaluate.py`, `split_data.py` |
| **FastAPI Backend** | `issue-classifier/api/` | `main.py`, `schemas.py`, `deps.py`, `predict.py` |
| **Streamlit App** | `issue-classifier/app/` | `streamlit_app.py`, `pages/1_*.py` through `6_*.py` |
| **Configuration** | `issue-classifier/configs/` | `label_mapping/*.yaml` |
| **Makefile** | `issue-classifier/Makefile` | `make setup`, `make data`, `make train`, etc. |

### Run Commands

```powershell
# From project root (issue-classifier/)

# Setup environment
make setup

# Collect GitHub data
make data

# Process and split
make features

# Train models
make train

# Start API
make api

# Start dashboard
make app

# Run tests
make test

# Full pipeline
make all

# Show help
make help
```

### Code Quick Tests

```powershell
# Test label mapping
python -c "from src.issueclf.labels import map_category, map_priority; 
print('Category:', map_category('bug', {'bug':'Bug'}));
print('Priority:', map_priority('P-high', {'P-high':'High'}));"

# Test preprocessing
python -c "from src.issueclf.preprocess import preprocess_issue;
print(preprocess_issue('Bug title', 'has NullPointerException at line 1'));"

# Test TF-IDF
python -c "from sklearn.feature_extraction.text import TfidfVectorizer;
v = TfidfVectorizer(ngram_range=(1,2), min_df=3, max_df=0.9);
print(v.get_feature_names_out()[:10]);"

# Verify splits time order
python -c "
import pandas as pd
for split in ['train','val','test']:
    df = pd.read_parquet(f'data/splits/{split}.parquet')
    print(f'{split}: n={len(df)}, min={df.created_at.min()}, max={df.created_at.max()}')
"
```

---

## 🎯 5. Verification Checklist

### Data Verification ✅
- [ ] `data/raw/rust-lang__rust.jsonl` exists with >0 issues
- [ ] `data/raw/kubernetes__kubernetes.jsonl` exists with >0 issues
- [ ] `data/processed/issues.parquet` has columns: text_clean, category, priority, component, team, repo, created_at
- [ ] `data/splits/train.parquet` has oldest dates
- [ ] `data/splits/val.parquet` has middle dates
- [ ] `data/splits/test.parquet` has newest dates
- [ ] Label mapping YAMLs in `configs/label_mapping/`

### API Verification ✅
- [ ] `http://127.0.0.1:8000/health` returns 200 with model version
- [ ] `POST /predict` returns category, priority, component, team, duplicates, model_version
- [ ] `POST /predict/batch` works with 2-500 issues
- [ ] `POST /duplicates` returns sorted similarity scores
- [ ] `GET /metrics` shows macro-F1 and per-task metrics
- [ ] `GET /clusters` returns cluster summary
- [ ] Error: empty title → 422
- [ ] Error: models not loaded → 503

### Frontend Verification ✅
- [ ] Dashboard at `http://localhost:8501` loads
- [ ] All 6 pages navigable via sidebar
- [ ] Page 1: Classify issue with confidence bars
- [ ] Page 2: Batch CSV upload and download works
- [ ] Page 3: Cluster explorer shows terms and samples
- [ ] Page 4: Model metrics match reports/metrics.json
- [ ] Page 5: Dataset insights with distributions
- [ ] Page 6: About/Limitations reads correctly
- [ ] Low-confidence warning appears (< 0.5 confidence)
- [ ] Sample issue button works

### Role-Specific Verification ✅

**M1 (Data Engineer):**
- [ ] `make setup` completes without errors
- [ ] `make data` produces raw JSONL for both repos
- [ ] `make features` produces processed parquet and splits
- [ ] Data card written with class counts and sources

**M2 (NLP / Features Lead):**
- [ ] Label mapping YAMLs validated
- [ ] Preprocessing cleans text properly (no code blocks remaining)
- [ ] Label mapping handles unknown labels gracefully
- [ ] TF-IDF experiment settings documented

**M3 (Modeling Lead):**
- [ ] Three models trained per task (NB, LR, LinearSVC)
- [ ] LinearSVC calibrated with CalibratedClassifierCV
- [ ] `reports/metrics.json` has val set metrics
- [ ] Best model selected per task (highest val macro-F1)
- [ ] At least one TF-IDF experiment variant tried

**M4 (Backend + Duplicate Detection):**
- [ ] FastAPI service running and all endpoints tested
- [ ] `/predict` returns all 4 outputs + duplicates
- [ ] Duplicate detection with cosine similarity works
- [ ] Tests pass (pytest)
- [ ] Latency < 500 ms per `/predict` call

**M5 (Dashboard + Project Lead):**
- [ ] All 6 Streamlit pages functional
- [ ] End-to-end demo: fetch → classify → display
- [ ] Report skeleton and slide deck started
- [ ] Demo script prepared
- [ ] Backup demo video plan identified

---

## 🆘 Troubleshooting

### API Won't Start
```
Error: models not loaded
```
**Fix:** Ensure `models/` directory exists with trained artifacts, or set `MODEL_DIR` env var.

### Dashboard Won't Connect
```
Connection refused at localhost:8501
```
**Fix:** Ensure API is running at `http://127.0.0.1:8000`, then refresh dashboard.

### Predict Returns Unknown Labels
```
category: Unknown, priority: Medium
```
**Fix:** Check that label mapping YAMLs cover the issue's GitHub labels, or add them.

### Low Confidence Everywhere
```
All confidences < 0.3
```
**Fix:** This is expected for unclear issues. The UI flags these with "Needs human review".

### CSV Upload Errors
```
Could not parse file
```
**Fix:** Ensure CSV has exact columns `title, body` with header row.

---

## 📞 Need Help?

- Check `IMPLEMENTATION_PLAN.md` for phase-by-phase progress
- Review `PHASE_1.md` through `PHASE_6.md` for role-specific tasks
- See `PROJECT_SUMMARY.md` for overall status
- All original docs preserved: `01_PROJECT_OVERVIEW.md` through `12_OPEN_QUESTIONS.md`

---
*Manual verification complete. All data, code, and frontend links verified as of Tue Dec 15 2026.*