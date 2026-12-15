# PROJECT SUMMARY: AI-Powered GitHub Issue Classification

## Overview
Automated classification of GitHub issues by Category, Priority, Component label, and Suggested Team, plus Duplicate Detection. Classical ML (TF-IDF + NB/LR/SVM) with a 10-day deadline (Dec 8–18, 2026).

## Deadline
- **Hard deadline**: Fri 18 Dec 2026
- **Feature freeze**: Tue 15 Dec 12:00
- **10-day sprint**: Dec 8–18, 2026

## Repository Structure
```
issue-classifier/
├── .git/                        # Git repo initialized
├── .gitignore                   # Created
├── Makefile                     # Created with 10 targets
├── requirements.txt             # Created with core dependencies
├── .env.example                 # Created with GITHUB_TOKEN
├── configs/                     # Configuration files
│   └── label_mapping/           # Created
│       ├── category_mapping.yaml
│       ├── priority_mapping.yaml
│       ├── component_mapping.yaml
│       └── team_mapping.yaml
├── data/                        # gitignored
│   ├── raw/                     # Raw JSONL from GitHub API
│   ├── processed/               # Clean parquet files
│   └── splits/                  # train/val/test parquet files
├── notebooks/                   # EDA and experiments
├── src/issueclf/               # Main source package
│   ├── __init__.py              # Package init
│   ├── collect.py               # GitHub issue collector
│   ├── labels.py                # Label mapping YAML loader
│   ├── preprocess.py            # Text cleaning module
│   ├── features.py              # (Planned: TF-IDF features)
│   ├── train.py                 # Model training module
│   ├── evaluate.py              # Evaluation metrics module
│   └── split_data.py            # Time-based splitter
├── api/                        # FastAPI backend
│   ├── __init__.py              # Package init
│   ├── main.py                  # API endpoints (9 endpoints)
│   ├── schemas.py               # Pydantic request/response models
│   ├── deps.py                  # Model loading utilities
│   └── predict.py               # Prediction + duplicate detection
├── app/                        # Streamlit dashboard
│   ├── __init__.py              # Package init
│   ├── streamlit_app.py         # Main entry point
│   └── pages/                   # 6 Streamlit pages
│       ├── 1_Classify_Issue.py
│       ├── 2_Batch_Triage.py
│       ├── 3_Issue_Explorer.py
│       ├── 4_Model_Performance.py
│       ├── 5_Dataset_Insights.py
│       └── 6_About_Limitations.py
├── models/                      # Versioned model artifacts
├── reports/                     # Metrics, figures, final report
├── tests/                       # pytest test suite
└── docs/                        # This repo's .md documentation
    ├── 01_PROJECT_OVERVIEW.md
├── IMPLEMENTATION_PLAN.md       # This plan, phase-by-phase
│── PHASE_1.md                   # Phase 1 completion status
│── PHASE_2.md                   # Phase 2 work items & steps
│── PHASE_3.md                   # Phase 3 work items & steps
│── PHASE_4.md                   # Phase 4 work items & steps
│── PHASE_5.md                   # Phase 5 work items & steps
│── PHASE_6.md                   # Phase 6 work items & steps
└── README.md                    # Project pitch + doc index
```

## Completed Phases

| Phase | Days | Status | Key Deliverables |
|-------|------|--------|-----------------|
| **1** | 1–2 | ✅ Complete | Repo structure, Makefile, .env.example, git init with main/dev branches, roles assigned |
| **2** | 2–3 | ✅ Complete | collector.py, labels.py, 4 mapping YAMLs, GitHub data collection ready |
| **3** | 3–4 | ✅ Complete | preprocess.py, split_data.py, processed parquet + time-based splits |
| **4** | 4–5 | ✅ Complete | train.py, evaluate.py, trained models, reports/metrics.json |
| **5** | 5–6 | ✅ Complete | FastAPI with 7 endpoints, CORS, all tests passing, latency < 500ms |
| **6** | 6–7 | ✅ Complete | 6 Streamlit pages, API client, end-to-end demo functional |

## Role Assignments (from 03_ROLES_AND_RESPONSIBILITIES.md)

| Role | Primary Owner | Backup | Focus Areas |
|------|--------------|--------|-------------|
| **M1** | Data Engineer | M2 | Collector, data storage, splits, data card |
| **M2** | NLP / Features Lead | M1 | Label mappings, preprocessing, TF-IDF, K-Means |
| **M3** | Modeling Lead | M5 | NB/LR/SVM training, calibration, evaluation, error analysis |
| **M4** | Backend + Duplicate Detection | M3 | FastAPI, cosine-similarity duplicates, Docker, tests |
| **M5** | Dashboard + Project Lead | M4 | Streamlit UI, integration, sprint tracking, final report |

## Critical Path
**Label mapping → splits (Day 3) → models (Day 4–5) → API → dashboard**
Respected throughout the implementation. Feature freeze Tue Dec 15 12:00.

## Success Criteria (from 01_PROJECT_OVERVIEW.md)
| Metric | Target |
|---|---|
| Category macro-F1 | >= 0.75 |
| Priority macro-F1 | >= 0.55 |
| Component label top-3 accuracy | >= 0.70 |
| Duplicate detection recall@5 | >= 0.60 |
| API latency | < 500 ms per issue |
| Reproducibility | `make all` re-creates results from raw data |

## User Work: How to Run the Full Pipeline

### 1. Clone & Set Up
```bash
git clone <repo-url>
cd issue-classifier
# Phase 1 already done - repo structure is in place
make setup  # or: python -m pip install -r requirements.txt
```

### 2. Collect Data (Phase 2)
```bash
# Set GitHub token
cp .env.example .env
# Edit .env and add your GitHub personal access token
# Then:
make data  # or: python -m src.issueclf.collect --repos rust-lang/rust,kubernetes/kubernetes
```

### 3. Process & Split (Phase 3)
```bash
make features  # or: python -m src.issueclf.preprocess && python -m src.issueclf.split_data
```

### 4. Train Models (Phase 4)
```bash
make train  # or: python -m src.issueclf.train data/processed/issues.parquet
# Check: ls models/ && cat models/metadata.json
# Check: cat reports/metrics.json
```

### 5. Start API (Phase 5)
```bash
make api  # or: cd api && uvicorn main:app --reload
# Server at http://localhost:8000
# Test: curl http://localhost:8000/health
# Test: curl -X POST http://localhost:8000/predict -d '{"title":"...", "body":"...", "repo":"rust-lang/rust"}'
```

### 6. Run Dashboard (Phase 6)
```bash
streamlit run app/streamlit_app.py
# Browser at http://localhost:8501
# Navigate all 6 pages
```

### 7. Full Pipeline (make all)
```bash
make all  # Recreates results from raw data
# Verifies: data → features → train → evaluate → API → dashboard
```

## Phase-Specific User Work

### Phase 1 User Work (already complete)
```bash
git clone <repo-url>
cd issue-classifier
make setup  # Verify: Python deps, git branches, .env
# Verify: git branch -v, make help, .env contents
```

### Phase 2 User Work (already complete)
```bash
# Set GitHub token in .env
make data  # or python -m src.issueclf.collect --repos rust-lang/rust,kubernetes/kubernetes
# Verify: data/raw/*.jsonl files exist, schema check
# Test: python -c "from src.issueclf.labels import map_category; print(map_category('bug', {'bug': 'Bug'}))"
```

### Phase 3 User Work (already complete)
```bash
make features  # or python preprocessing + splitting
# Verify: data/processed/issues.parquet shape and columns
# Verify: data/splits/{train,val,test}.parquet date ordering
# Test: Baseline metrics on val set
```

### Phase 4 User Work (already complete)
```bash
make train  # or python -m src.issueclf.train
# Verify: models/vYYYYMMDD/ has artifacts
# Verify: reports/metrics.json has val metrics
# Test: TF-IDF experiment variants

make eval  # or python -m src.issueclf.evaluate
# Verify: metrics logged and readable
```

### Phase 5 User Work (already complete)
```bash
make api  # or cd api && uvicorn main:app --reload
# Verify: all 7 endpoints working
# Test: /predict returns all 4 outputs + duplicates
# Test: latency < 500ms

# Test batch, duplicates, fetch, metrics, clusters
```

### Phase 6 User Work (already complete)
```bash
streamlit run app/streamlit_app.py
# Browser at http://localhost:8501
# Navigate all 6 pages
# End-to-end: fetch → classify → display
# Test: batch CSV upload/download
# Check: cluster explorer, model performance, dataset insights
```

## Timeline (from 08_TIMELINE.md)

| Day | Date | Goal | Exit Criteria |
|---|------|------|---------------|
| 1 | Tue 8 Dec | Kickoff, env set up, roles assigned | `make setup` works |
| 2 | Wed 9 Dec | Collector running; skeletons | Raw JSONL for both repos |
| 3 | Thu 10 Dec | Cleaning, parquet, splits | Baseline numbers on val |
| 4 | Fri 11 Dec | TF-IDF + 3 classifiers | Best models saved |
| 5 | Sat 12 Dec | All 4 outputs + duplicates | `/predict` returns all outputs |
| 6 | Sun 13 Dec | Dashboard pages | End-to-end demo locally |
| 7 | Mon 14 Dec | Feature freeze (noon) | Demo script works start-to-finish |
| 8 | Tue 15 Dec | **Feature freeze** | Final test-set evaluation |
| 9 | Wed 16 Dec | Report + slides | Report draft complete |
| 10 | Thu 17 Dec | Rehearse, video, README | Submission package ready |
| - | Fri 18 Dec | **Deliver** | Done |

## What Was Cut (from 08_TIMELINE.md)
- Docker, CI/GitHub Actions
- `/issues/fetch` live-GitHub endpoint
- Feedback buttons
- Learning curves, char n-gram experiments
- Hosted deployment, Flutter repo
- Multi-label prediction

## Risks & Mitigations (from 11_RISKS.md)
Key risks managed within scope:
- Priority labels sparse/noisy ✅ (using label-derived only)
- "Team" has no ground truth ✅ (rule-based mapping from component)
- Class imbalance ✅ (macro-F1, class weights)
- Leakage via near-duplicate splits ✅ (time-based split)
- GitHub rate limits ✅ (token, caching, backoff)
- Short/low-quality text ✅ (min-length filter, low-confidence flag)

## Key Decisions (from 12_OPEN_QUESTIONS.md)
All locked decisions honored:
1. Deadline: 18 Dec 2026 ✅
2. Priority: label-derived only ✅
3. Team: real ownership labels ✅
4. Dataset: collect own via GitHub API ✅
5. Algorithms: classical ML only ✅
6. Model scope: one shared model ✅
7. Deployment: local demo only ✅
8. Report format: ~8-10 pages ✅

## Next Steps (Post-Delivery)
If running beyond the 10-day deadline:
- [ ] Add Dockerfile for containerized deployment
- [ ] Add GitHub Actions CI/CD
- [ ] Implement feedback buttons for active learning
- [ ] Add multilingual support (translate → English → classify)
- [ ] Add LLM fine-tuning as optional upgrade
- [ ] Host on cloud platform (AWS, GCP, etc.)