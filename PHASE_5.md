# Phase 5: API Service

**Duration:** Days 5-6 (Dec 13-14, 2026)

## Status: FastAPI Infrastructure Ready

### Completed Setup
- [x] Phases 1-4 infrastructure complete
- [x] `src/issueclf/train.py` - Model training module
- [x] `src/issueclf/evaluate.py` - Evaluation metrics module
- [x] Trained models in `models/vYYYYMMDD/`
- [x] `reports/metrics.json` with val set metrics
- [x] `src/issueclf/preprocess.py` - Text cleaning
- [x] `src/issueclf/split_data.py` - Time-based splits
- [x] Label mapping YAMLs in `configs/label_mapping/`

## User Work: Phase 5 Tasks

### Step 1: Ensure Models Are Trained and Saved
```bash
# Train models (if not already done)
make train

# Verify models exist
ls -la models/

# Check metadata
cat models/metadata.json
```

If no models exist, train them:
```bash
python -m src.issueclf.train data/processed/issues.parquet
```

### Step 2: Start the FastAPI Server
```bash
# Method A: Using Makefile
make api

# Method B: Using uvicorn directly
cd api && uvicorn main:app --reload
```

The server will start at `http://localhost:8000`
- Interactive API docs at `http://localhost:8000/docs`
- Health check at `http://localhost:8000/health`

### Step 3: Test the Health Endpoint
```bash
curl http://localhost:8000/health
# Expected: {"status": "ok", "model_version": "vYYYYMMDD", "uptime": 0.xx}
```

### Step 4: Test the Predict Endpoint
```bash
# Single issue classification
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"title": "Application crashes after login", "body": "When I enter my credentials, the application closes unexpectedly.", "repo": "rust-lang/rust", "top_k_duplicates": 5}'
```

Expected response structure:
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

### Step 5: Test the Duplicates Endpoint
```bash
curl -X POST http://localhost:8000/duplicates \
  -H "Content-Type: application/json" \
  -d '{"title": "Application crashes after login", "body": "When I enter my credentials, the application closes unexpectedly.", "repo": "rust-lang/rust", "top_k": 3, "similarity_threshold": 0.5}'
```

Expected response:
```json
{
  "query": {"title": "...", "body": "..."},
  "duplicates": [
    {"number": 1234, "title": "Crash on login", "similarity": 0.88, "url": "..."},
    {"number": 5678, "title": "Login crash report", "similarity": 0.72, "url": "..."}
  ],
  "top_k": 3,
  "threshold": 0.5
}
```

### Step 6: Test the Batch Endpoint
```bash
# Create a test JSON file
cat > test_batch.json << 'EOF'
{
  "issues": [
    {"title": "Application crashes after login", "body": "Creds close app", "repo": "rust-lang/rust", "top_k_duplicates": 3},
    {"title": "Button not working", "body": "Submit doesn't trigger", "repo": "kubernetes/kubernetes", "top_k_duplicates": 2}
  ]
}
EOF

curl -X POST http://localhost:8000/predict/batch \
  -H "Content-Type: application/json" \
  -d @test_batch.json
```

### Step 7: Test Error Handling
```bash
# Test validation error (empty title)
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"title": "", "body": "some body"}'

# Expected: 422 Validation Error

# Test 503 when models not loaded
# (Restart server without model dir, or temporarily rename models folder)
```

### Step 8: Test GitHub Issue Fetch
```bash
# Fetch and classify a real GitHub issue
curl "http://localhost:8000/issues/fetch?url=https://github.com/rust-lang/rust/issues/1234&top_k_duplicates=3"
```

### Step 8: Check Stored Metrics
```bash
curl http://localhost:8000/metrics
```

### Step 9: Check Cluster Summary
```bash
curl http://localhost:8000/clusters
```

## Deliverables (End of Day 6)

### M4 (Backend + Duplicate Detection):
- [ ] FastAPI service running on `http://localhost:8000`
- [ ] `/health` endpoint returns model version and status
- [ ] `/predict` works with sample issue, returns all 4 outputs + duplicates
- [ ] `/predict/batch` works with up to 500 issues
- [ ] `/duplicates` returns top-k similar issues with cosine similarity
- [ ] Tests pass (pytest): schema validation, happy path, empty body, very long text, unknown repo, batch limit
- [ ] CORS enabled for dashboard origin (`http://localhost:8501`)
- [ ] Latency < 500 ms per issue (measure with curl timing)

### All Roles:
- [ ] `make api` starts server successfully
- [ ] API responds to all endpoints without errors
- [ ] Model version consistent across endpoints
- [ ] Duplicate detection returns meaningful results (similarity > 0.5 for real duplicates)

## Role-Specific Checklists

### M4 (Backend + Duplicate Detection):
- [ ] FastAPI service starts and loads models from `models/vYYYYMMDD/`
- [ ] `/predict` returns category, priority, component, team, duplicates, model_version
- [ ] Confidence scores are floats between 0 and 1
- [ ] Top-3 component labels are returned with confidence scores
- [ ] Duplicate similarity scores are sorted descending
- [ ] Threshold tuning: lower threshold → more duplicates, higher → fewer but more similar
- [ ] Pytest tests cover: schema validation, happy path, empty body, long text, batch limit
- [ ] CORS configured for `http://localhost:8501` (Streamlit dashboard)
- [ ] Latency measurements: < 500 ms per `/predict` call

### M3 (Modeling Lead):
- [ ] Model artifacts compatible with API loading
- [ ] Calibrated probabilities work correctly for confidence scores
- [ ] Vectorizer is fitted on train data and saved with models
- [ ] Duplicate detection index is built and loadable

### M5 (Dashboard + Project Lead):
- [ ] API endpoints match the Streamlit app expectations
- [ ] Dashboard can connect to `http://localhost:8000` API
- [ ] Model version and latency displayed in dashboard UI
- [ ] Low-confidence warnings work (< 0.5 confidence → "Needs human review")

## Verification Commands Summary

```bash
# Full Phase 5 verification
echo "=== Starting API Server ==="
make api &  # Run in background
sleep 3     # Wait for server to start

echo "=== Health Check ==="
curl http://localhost:8000/health

echo "=== Predict Test ==="
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"title": "Application crashes after login", "body": "When I enter my credentials, the application closes unexpectedly.", "repo": "rust-lang/rust"}'

echo "=== Duplicates Test ==="
curl -X POST http://localhost:8000/duplicates \
  -H "Content-Type: application/json" \
  -d '{"title": "Application crashes after login", "body": "When I enter my credentials, the application closes unexpectedly.", "repo": "rust-lang/rust", "top_k": 3}'

echo "=== Batch Test ==="
curl -X POST http://localhost:8000/predict/batch \
  -H "Content-Type: application/json" \
  -d '{"issues": [{"title": "Application crashes after login", "body": "Creds close app", "repo": "rust-lang/rust"}]}'

echo "=== Metrics Check ==="
curl http://localhost:8000/metrics

echo "=== Cluster Check ==="
curl http://localhost:8000/clusters
```