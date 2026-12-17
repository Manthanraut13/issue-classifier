# Test Data Instructions for Frontend

## 📋 Test Data Files Created

### 1. `test_data.json` - Single Issue Classification
**Location:** `issue-classifier/test_data.json`

Contains 5 sample GitHub issues with titles and bodies for single classification testing.

### 2. `test_batch.csv` - Batch Classification  
**Location:** `issue-classifier/test_batch.csv`

Contains 5 sample issues in CSV format for batch triage testing.

---

## 🚀 How to Test with Frontend

### Option A: Using Streamlit Dashboard (Recommended)

1. **Start the Streamlit dashboard:**
   ```bash
   cd issue-classifier
   streamlit run app/streamlit_app.py
   ```

2. **Navigate to the Classify page:**
   - Open browser to `http://localhost:8501`
   - Click "Classify" in the sidebar

3. **Test Single Issue Classification:**
   - Paste an issue title in the text area
   - Or paste the full issue body
   - Click "Classify Issue"
   - View predictions with confidence scores

4. **Test Batch Classification:**
   - Go to "Batch Triage" page
   - Upload `test_batch.csv` file
   - Click "Classify Batch"
   - Download results CSV

### Option B: Using API Endpoints

1. **Start the FastAPI server:**
   ```bash
   cd issue-classifier
   python -m uvicorn api.main:app --reload
   ```

2. **Test Health Endpoint:**
   ```bash
   curl http://127.0.0.1:8000/health
   ```

3. **Test Single Prediction:**
   ```bash
   curl -X POST "http://127.0.0.1:8000/predict" \
     -H "Content-Type: application/json" \
     -d '{"title": "Application crashes after login", "body": "When I enter credentials, app closes unexpectedly."}'
   ```

4. **Test Batch Prediction:**
   ```bash
   curl -X POST "http://127.0.0.1:8000/predict/batch" \
     -F "file=@test_batch.csv"
   ```

---

## 🔧 Model Verification

The test data uses the **latest trained models** from `models/v20261216/`:

| Model File | Purpose |
|------------|---------|
| `tfidf_vectorizer.joblib` | TF-IDF vectorizer (fitted on 490 issues) |
| `category_nb_model.joblib` | Naive Bayes category classifier |
| `category_lr_model.joblib` | Logistic Regression category classifier |
| `category_svc_model.joblib` | SVM category classifier |
| `priority_lr_model.joblib` | Logistic Regression priority classifier |
| `component_nb_model.joblib` | Naive Bayes component classifier |
| `metadata.json` | Model metadata and metrics |

**Expected model metrics** (from metadata.json):
- Category macro-F1: 0.6472
- Priority macro-F1: 0.5
- Component macro-F1: 0.5

---

## 📊 Test Issue Categories

| Issue Title | Expected Category | Expected Priority | Expected Component |
|-------------|------------------|-------------------|-------------------|
| Application crashes after login | Bug | High | Crash |
| Button not working on submission form | Bug | Medium | UI |
| Slow performance when loading dashboard | Bug | Medium | Performance |
| Memory leak detected in data processing | Bug | Medium | Performance |
| API endpoint returning 404 not found | Bug | Medium | API |

---

## ⚠️ Important Notes

1. **Models are trained on 490 issues** - results may vary for very different issue types
2. **Labels are mapped from GitHub labels** - see metadata.json for exact mappings
3. **Low confidence (< 0.5)** triggers "Needs human review" warnings in the frontend
4. **Duplicate detection** uses top-k similarity - may not find duplicates for these test issues

---

## 🧪 Troubleshooting

| Issue | Solution |
|-------|----------|
| "Model not found" error | Ensure `models/v20261216/` directory exists with all .joblib files |
| API returns 500 error | Check that API server is running and models loaded successfully |
| Predictions all "Unknown" | Check that issue text is not empty after preprocessing |
| CSV upload fails | Ensure file has 'title' and 'body' columns |

---

## 📝 Quick Test Commands

### Test Single Issue via Python:
```python
import requests
import json

response = requests.post(
    "http://127.0.0.1:8000/predict",
    json={"title": "Application crashes after login", "body": "When I enter credentials, app closes unexpectedly."}
)
print(response.json())
```

### Test Batch via Python:
```python
import requests
files = {"file": open("test_batch.csv", "rb")}
response = requests.post("http://127.0.0.1:8000/predict/batch", files=files)
print(response.json())
```

---

**Ready to test!** Use `test_data.json` for single issue classification and `test_batch.csv` for batch triage. The frontend will connect to the latest models in `models/v20261216/`.