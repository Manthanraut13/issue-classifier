# AI-Powered GitHub Issue Classification

A system that ingests a new issue (title + body) and returns:
- **Category** (Bug/Enhancement/Feature-request)
- **Priority** (High/Medium/Low)
- **Component** label (Authentication, Crash, API, UI, etc.)
- **Suggested Team** (derived from component)
- **Duplicate issues** via cosine similarity

## Technology Stack
- Python 3.11, pandas, scikit-learn
- TF-IDF feature extraction
- Multinomial Naive Bayes, Logistic Regression, Linear SVM
- FastAPI backend, Streamlit dashboard

## Project Status
- 10-day sprint: Dec 8–18, 2026
- Classical ML only (no transformers/LLMs)
- Local demo only (no Docker/hosting)

## Document Index
| File | Purpose |
|---|---|
| `01_PROJECT_OVERVIEW.md` | Goals, scope, deliverables, success criteria |
| `02_ARCHITECTURE.md` | System design, components, data flow |
| `03_ROLES_AND_RESPONSIBILITIES.md` | Who does what, interfaces between members |
| `04_DATASET_AND_LABELING.md` | Data collection, label mapping |
| `05_ML_PIPELINE.md` | Preprocessing, TF-IDF, models, K-Means, duplicates |
| `06_API_SPEC.md` | FastAPI endpoints and schemas |
| `07_DASHBOARD_SPEC.md` | Streamlit pages and UX |
| `08_TIMELINE.md` | Week-by-week plan and milestones |
| `09_EVALUATION_PLAN.md` | Metrics, splits, baselines, error analysis |
| `10_GIT_WORKFLOW_AND_REPO.md` | Repo structure, branching, conventions |
| `11_RISKS.md` | Risks and mitigations |
| `12_OPEN_QUESTIONS.md` | Decisions log + remaining open items |

## Quick Start

```bash
# 1. Install dependencies
make setup

# 2. Collect GitHub issues (requires GITHUB_TOKEN)
make data

# 3. Process and split data
make features

# 4. Train models
make train

# 5. Start API server
make api

# 6. Start dashboard
make app
```