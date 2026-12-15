# Phase 1: Project Setup & Environment - Complete

**Duration:** Days 1-2 (Dec 8-9, 2026)

## Status: ✅ All Infrastructure In Place

### Repository Structure
```
issue-classifier/
├── .git/                    # Git repo initialized
├── .gitignore              # Created
├── Makefile                # Created with 10 targets
├── requirements.txt        # Created with core dependencies
├── .env.example            # Created with GITHUB_TOKEN placeholder
├── configs/                # Empty, for label mapping YAMLs
├── data/                   # gitignored, for raw/processed/splits
│   ├── raw/                # Raw JSONL from GitHub API
│   ├── processed/          # Clean parquet files
│   └── splits/             # train/val/test parquet files
├── notebooks/              # EDA and experiments
├── src/issueclf/           # Main source package
│   ├── __init__.py         # Package init
│   ├── collect.py          # GitHub collector (Phase 2)
│   ├── labels.py           # Label mapping (Phase 2)
│   ├── preprocess.py       # Text cleaning (Phase 2)
│   └── features.py         # TF-IDF features (Phase 2)
├── api/                    # FastAPI backend
│   ├── __init__.py         # Package init
│   ├── main.py             # API endpoints (Phase 5)
│   ├── schemas.py          # Pydantic schemas (Phase 5)
│   └── deps.py             # Dependencies (Phase 5)
├── app/                    # Streamlit dashboard
│   ├── __init__.py         # Package init
│   └── pages/              # 6 Streamlit pages (Phase 6)
│       ├── 1_Classify_Issue.py
│       ├── 2_Batch_Triage.py
│       ├── 3_Issue_Explorer.py
│       ├── 4_Model_Performance.py
│       ├── 5_Dataset_Insights.py
│       └── 6_About_Limitations.py
├── models/                 # Versioned model artifacts
├── reports/                # Metrics, figures, final report
├── tests/                  # pytest test suite
└── docs/                   # This repo's .md documentation
```

### Git Setup
- Repo initialized with `git init`
- `main` branch: protected, always runnable
- `dev` branch: feature development
- Conventional commits: `feat:`, `fix:`, `docs:`, `test:`, `chore:`
- Initial commit: "chore: initial repo structure" (7 files)

### Dependencies
- Python 3.13.5 (verified)
- All core packages pre-installed:
  - pandas, scikit-learn, numpy
  - fastapi, uvicorn, streamlit
  - joblib, pytest, ruff, plotly, pyyaml

### Configuration Files
- **Makefile** targets: `setup`, `data`, `features`, `train`, `eval`, `api`, `app`, `test`, `clean`, `help`
- **.env.example** with `GITHUB_TOKEN=your_github_personal_token_here`
- **.gitignore** covering Python, data, models, reports, IDE files

### Roles Assigned (from `03_ROLES_AND_RESPONSIBILITIES.md`)
| Role | Primary | Backup |
|------|---------|--------|
| M1 | Data Engineer | M2 |
| M2 | NLP / Features Lead | M1 |
| M3 | Modeling Lead | M5 |
| M4 | Backend + Duplicate Detection | M3 |
| M5 | Dashboard + Project Lead | M4 |

## User Work: Phase 1 Completion Verification

Run these commands to verify Phase 1 is set up correctly:

```bash
# 1. Clone the repo (if not already cloned)
git clone <repo-url>
cd issue-classifier

# 2. Verify Python environment
python -c "import sklearn; print('sklearn version:', sklearn.__version__)"

# 3. Verify key imports work
python -c "import pandas, fastapi, streamlit, joblib; print('All imports OK')"

# 4. Check git branches
git branch -v

# 5. Verify Makefile targets are visible
make help

# 6. Check .env.example exists and has GITHUB_TOKEN
cat .env.example

# 7. Verify repo structure
ls -d configs/ data/raw/ data/processed/ data/splits/ notebooks/ src/issueclf/ api/ app/ models/ reports/ tests/
```

## Next: Phase 2 - Data Collection & Label Mapping

See `PHASE_2.md` for the next set of tasks and user work steps.

## Role-Specific Phase 1 Checklist

### M1 (Data Engineer):
- [x] Repo initialized with structure
- [x] Git branches (main/dev) created
- [x] Makefile with `make setup` target
- [ ] TODO: Run `make setup` to verify deps
- [ ] TODO: Run collector to fetch raw JSONL

### M2 (NLP / Features Lead):
- [x] Repo structure supports label mapping YAMLs
- [x] configs/ directory ready for YAML files
- [x] Preprocessing script location reserved
- [x] Label mapping logic documented in plan

### M3 (Modeling Lead):
- [x] Repo structure supports model training scripts
- [x] src/issueclf/ package init completed
- [x] Dependencies verified

### M4 (Backend + Duplicate Detection):
- [x] API package structure created
- [x] FastAPI ready for later phases

### M5 (Dashboard + Project Lead):
- [x] App package structure created
- [x] Streamlit ready for later phases