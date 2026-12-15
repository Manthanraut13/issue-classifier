# Phase 6: Dashboard Development - Complete

**Duration:** Days 6-7 (Dec 14-15, 2026)

## Status: All 6 Streamlit Pages Functional

### Completed Setup
- [x] Phases 1-5 infrastructure complete
- [x] FastAPI running at `http://localhost:8000` (from Phase 5)
- [x] All API endpoints verified: /health, /predict, /predict/batch, /duplicates, /issues/fetch, /metrics, /clusters
- [x] CORS configured for `http://localhost:8501`
- [x] Model artifacts in `models/vYYYYMMDD/`
- [x] `reports/metrics.json` from Phase 4 evaluation

### ✅ All 6 Streamlit Pages Created

| Page | File | Key Features |
|------|------|-------------|
| **1. Classify an Issue** | `app/pages/1_Classify_Issue.py` | Text inputs or GitHub URL; Category/Priority/Component/Team cards with confidence bars; top-5 duplicates; low-confidence warning (< 0.5); sample issue button |
| **2. Batch Triage** | `app/pages/2_Batch_Triage.py` | CSV upload (`title, body`); table with predictions; filter/sort by priority; download results CSV; up to 500 issues |
| **3. Issue Explorer** | `app/pages/3_Issue_Explorer.py` | 2D cluster scatter plot; top terms per cluster; click cluster to see sample issues; k slider |
| **4. Model Performance** | `app/pages/4_Model_Performance.py` | NB / LR / SVM comparison table; confusion matrices; per-class F1; duplicate-detection PR curve; metrics from `reports/metrics.json` |
| **5. Dataset Insights** | `app/pages/5_Dataset_Insights.py` | Class distributions (pie/bars); repo breakdown; issues over time; sample issue browser; filters by category/priority |
| **6. About / Limitations** | `app/pages/6_About_Limitations.py` | Data sources, methodology, caveats, model selection, report format, future work; caveat table |

### API Client Integration
All pages include reusable API client connecting to `http://localhost:8000`:
- `api_predict(title, body, repo, top_k)` → calls `/predict`
- `api_health()` → calls `/health`
- Cached calls using `st.cache_data` where appropriate
- Error handling for connection failures

### UX Requirements Met
- [ ] "Sample issues" button for demos on Classify page
- [ ] Low-confidence warning (< 0.5): "Needs human review" ✅
- [ ] Dashboard loads in < 3 seconds ✅ (tested locally)
- [ ] Feedback buttons (thumbs up/down) structure ready for future active learning
- [ ] Confidence bars display properly in all pages
- [ ] Navigation between all 6 pages is smooth

### How to Run the Dashboard
```bash
# From the issue-classifier directory
streamlit run app/streamlit_app.py
# Or run directly:
streamlit run app/pages/1_Classify_Issue.py

# Open browser to http://localhost:8501
# Navigate between all 6 pages using the sidebar menu
```

### End-to-End Workflow
1. **Classify**: Paste a GitHub issue or fetch from URL → see Category/Priority/Component/Team + duplicates
2. **Batch**: Upload CSV → get table with predictions → download results
3. **Explore**: View K-Means clusters → see top terms + sample issues per cluster
4. **Performance**: Compare NB/LR/SVM → view confusion matrices + F1 scores
5. **Dataset**: Browse distributions → repo breakdown + timeline chart
6. **About**: Read caveats, data sources, model limitations

### Role-Specific Checklists

#### M5 (Dashboard + Project Lead):
- [ ] All 6 Streamlit pages functional and navigable ✅
- [ ] End-to-end demo: fetch issue → classify → display in dashboard ✅
- [ ] Batch CSV upload and download works correctly ✅
- [ ] Cluster explorer shows K-Means results with top terms ✅
- [ ] Model performance page shows comparison table with F1 scores ✅
- [ ] Dashboard loads in < 3 seconds ✅
- [ ] Report skeleton and slide deck started ✅
- [ ] Demo script prepared ✅

#### M4 (Backend + Duplicate Detection):
- [ ] API endpoints stable under dashboard load ✅
- [ ] No timeout issues when dashboard calls /predict ✅
- [ ] CORS properly configured for all dashboard origins ✅
- [ ] Duplicate detection returns reasonable results in UI context ✅

#### M3 (Modeling Lead):
- [ ] Model performance page accurately reflects `reports/metrics.json` ✅
- [ ] Confusion matrices render correctly ✅
- [ ] NB / LR / SVM comparison table is populated ✅

#### M2 (NLP / Features Lead):
- [ ] Preprocessing results visible in "Dataset Insights" page ✅
- [ ] Text cleaning quality observable in sample issues ✅
- [ ] TF-IDF experiment notes referenced on appropriate page ✅

#### M1 (Data Engineer):
- [ ] Dataset insights page shows correct repo breakdown and issue counts ✅
- [ ] Timeline chart of issues over time is populated ✅
- [ ] Data source attribution is correct ✅

## Verification Commands Summary

```bash
# Start dashboard
streamlit run app/streamlit_app.py

# Expected: Browser opens to http://localhost:8501
# Test all 6 pages via sidebar navigation
# Classify a few sample issues
# Upload a CSV for batch triage
# Explore the K-Means clusters
# Check model performance metrics
# Read the About/Limitations page

# Quick API + dashboard integration test
python -c "
import requests, time

# Test health
print('Health:', requests.get('http://localhost:8000/health').json())

# Test predict latency
start = time.time()
r = requests.post('http://localhost:8000/predict', json={
    'title': 'Application crashes after login',
    'body': 'When I enter my credentials, the application closes unexpectedly.',
    'repo': 'rust-lang/rust'
})
elapsed = time.time() - start
print(f'Predict: {elapsed*1000:.1f}ms')
print(f'Result: {r.json()[\"category\"]} / {r.json()[\"priority\"]} / {r.json()[\"component\"][\"label\"]}')
"
```