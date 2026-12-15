import streamlit as st

st.set_page_config(page_title="About / Limitations", page_icon="ℹ️", layout="wide")

st.title("ℹ️ About / Limitations")

st.markdown(
    "This section describes the data sources, methodology, caveats, and known "
    "limitations of the issue classification system."
)

st.sidebar.header("About")

st.markdown("## Data Sources")
st.markdown("""
- **Repositories analyzed**: `rust-lang/rust` and `kubernetes/kubernetes`
- **Data collection**: GitHub REST API issues endpoint
- **Date range**: Issues collected from repository creation up to dataset freeze
- **Label types**: Priority labels (P-high/P-medium/P-low for rust; critical-urgent/important-soon/important-longterm/backlog for k8s)
- **Category labels**: GitHub `type: bug`, `type: enhancement`, `type: feature-request` (rust only)
- **Team labels**: `T-*` prefixes for rust, `sig/*` and `area/*` for kubernetes
- **Collection method**: Read-only API access, no write-back to repositories
""")

st.markdown("## How Predictions Work")
st.markdown("""
- **Category**: Trained using Multinomial Naive Bayes, Logistic Regression, and Linear SVM on TF-IDF features
- **Priority**: Same three models, with `class_weight='balanced'` for imbalanced data
- **Component**: Same three models, trained to predict GitHub component labels
- **Team**: Derived from component label via mapping (e.g., `Authentication` → `Backend`, `UI` → `Frontend`)
- **Duplicate detection**: Cosine similarity over TF-IDF vectors of known issues

All models use a **shared TF-IDF vectorizer** fitted on the training set only (time-based split: 70% train, 15% val, 15% test).
""")

st.markdown("## Caveats & Known Limitations")
st.markdown("""
| Limitation | Description | Impact |
|---|---|---|
| **Sparse labels** | Priority labels are sparse in some repos; many issues have no priority label | May limit achievable Priority macro-F1 |
| **No ground truth for 'Team'** | Team labels exist in rust (`T-*`) and k8s (`sig/*, area/*`) but may not cover all issues | Team accuracy is derived from component mapping |
| **Class imbalance** | Most issues are `Bug` category; `Feature-request` and others are sparse | Macro-F1 penalizes poor performance on minority classes more than accuracy would |
| **Ordinal priority** | Priority is treated as multi-class; ordinal relationship (High > Medium > Lost) is partially captured via "within-one-level" accuracy | Full ordinal MAE provides additional info |
| **Text quality varies** | Some issues are very short (template-only), others are long with code blocks | Short text is harder to classify; low-confidence flag available in UI |
| **No multilingual support** | Models trained on English text only | Non-English issues may have lower confidence |
| **Time-dependent performance** | Model trained on historical issues; may not generalize to radically new problem types | Report per-repo scores; note in limitations |
| **K-Means exploratory only** | Clusters are for analysis, not for production prediction | Do not use cluster assignment for automatic labeling |
""")

st.markdown("## Model Selection & Evaluation")
st.markdown("""
- **Algorithms**: Classical ML only — Multinomial NB, Logistic Regression, Linear SVM (no transformers/LLMs)
- **Features**: TF-IDF with word bi-grams (1-2 grams), min_df=3, max_df=0.9, sublinear TF
- **Evaluation**: Time-based split (70% train, 15% val, 15% test), macro-F1 as primary metric
- **Baselines**: Majority class, keyword rules (e.g., "crash|error|exception" → Bug)
- **Targets** (from 01_PROJECT_OVERVIEW.md):
  - Category macro-F1 >= 0.75
  - Priority macro-F1 >= 0.55
  - Component top-3 accuracy >= 0.70
  - Duplicate detection recall@5 >= 0.60
""")

st.markdown("## Report & Limitations Section (for Final Report)")
st.markdown("""
When writing the final report (~8-10 pages), include:
1. **Data collection**: Repos, time range, label statistics, number of issues
2. **Preprocessing**: Cleaning steps, what was removed/kept, rationale
3. **TF-IDF experiments**: n-gram range, sublinear TF, max_features, title weighting
4. **Model comparison**: Table with NB / LR / SVM macro-F1, per-class F1, confusion matrices
5. **Error analysis**: 50 misclassified examples grouped by cause (ambiguous, label noise, short text, template-only)
6. **Duplicate detection**: Recall@5, precision at threshold, threshold tuning rationale
7. **Per-repo generalization**: Train on A-D, test on E; note cross-repo performance
8. **Limitations**: All items from this page, plus any discovered during demo
9. **Future work**: Potential improvements if time/project allows
""")

st.markdown("## Feedback")
st.markdown("""
This project is a demo/local classification system. It does not write back to GitHub,
auto-post labels, or host issues. For production use:
- Add multilingual support
- Include deep learning / LLM fine-tuning
- Implement active learning loop with feedback buttons
- Host as API with Docker container
- Add multilingual and i18n support
""")

# Sample issues button concept
st.sidebar.button("Load Sample Issue for Demo", help="Load a sample issue to show in the Classify page")