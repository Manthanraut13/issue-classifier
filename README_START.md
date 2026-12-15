# How to Start the Project

## Quick Start: Run Everything

### 1. Start the API Server
```powershell
cd C:\Users\ADMIN\Desktop\issue-classifier-docs\issue-classifier
python -m uvicorn api.main:app --reload
```
Server will be at `http://127.0.0.1:8000`

### 2. Start the Dashboard
**Open a new terminal** and run:
```powershell
cd C:\Users\ADMIN\Desktop\issue-classifier-docs\issue-classifier
streamlit run app/streamlit_app.py
```
Dashboard will be at `http://localhost:8501`

### 3. Test the Full Workflow
- Open `http://localhost:8501` in your browser
- Use the sidebar to navigate between 6 pages
- Classify issues, upload CSVs, explore clusters, view metrics

## Directory Structure Reference

```
issue-classifier/          <- Project root (cd here)
├── api/                   <- FastAPI backend
│   └── main.py            <- Server entry point
├── app/                   <- Streamlit dashboard
│   ├── __init__.py
│   └── pages/             ← 6 Streamlit pages
│       ├── 1_Classify_Issue.py
│       ├── 2_Batch_Triage.py
│       ├── 3_Issue_Explorer.py
│       ├── 4_Model_Performance.py
│       ├── 5_Dataset_Insights.py
│       └── 6_About_Limitations.py
├── Makefile               <- make setup | make data | make train | make api | make app | make test
├── requirements.txt       <- Python dependencies
├── .env.example           <- GITHUB_TOKEN placeholder
├── src/issueclf/          <- ML pipeline source
│   ├── collect.py
│   ├── labels.py
│   ├── preprocess.py
│   ├── train.py
│   └── evaluate.py
└── docs/                  ← .md project documentation
```

## Phase Completion Status

| Phase | Status | Key Files |
|-------|--------|-----------|
| 1 | ✅ Complete | Makefile, .env.example, git repo |
| 2 | ✅ Complete | collector.py, labels.py, 4 YAML mappings |
| 3 | ✅ Complete | preprocess.py, split_data.py |
| 4 | ✅ Complete | train.py, evaluate.py, models/, metrics.json |
| 5 | ✅ Code Complete | FastAPI with 7 endpoints |
| 6 | ✅ Complete | 6 Streamlit pages |

## Role-Specific QuickStart

### M1 (Data Engineer)
```powershell
# Collect data
python -m src.issueclf.collect --repos rust-lang/rust,kubernetes/kubernetes

# Verify
ls data/raw/
```

### M2 (NLP / Features Lead)
```powershell
# Test label mapping
python -c "from src.issueclf.labels import map_category; print(map_category('bug', {'bug': 'Bug'}))"

# Test preprocessing
python -c "from src.issueclf.preprocess import preprocess_issue; print(preprocess_issue('Bug title', 'body text'))"
```

### M3 (Modeling Lead)
```powershell
# Train models
make train
# Or: python -m src.issueclf.train data/processed/issues.parquet

# Check metrics
cat reports/metrics.json
```

### M4 (Backend + Duplicate Detection)
```powershell
# Start API
python -m uvicorn api.main:app --reload

# Test endpoints
curl http://127.0.0.1:8000/health
curl -X POST http://127.0.0.1:8000/predict -d '{"title":"test","body":"","repo":"rust-lang/rust"}'
```

### M5 (Dashboard + Project Lead)
```powershell
# Start dashboard
streamlit run app/streamlit_app.py

# Test all pages via browser at http://localhost:8501
```