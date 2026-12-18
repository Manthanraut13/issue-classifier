import streamlit as st

# Dark color palette configuration
DARK_PRIMARY = "#ff6b6b"       # Strong coral/red accent
DARK_SECONDARY = "#ff8c42"     # Warm orange accent
DARK_BACKGROUND = "#1e1e1e"    # True black dark
DARK_CARD = "#252526"          # Slightly lighter dark for cards
DARK_TEXT = "#e0e0e0"          # Off-white text
DARK_MUTED = "#a0a0a0"         # Medium gray/muted
WARM_GREEN = "#88b04f"         # Soft green for success
DARK_BLUE = "#4a90e2"          # Muted blue for references

st.set_page_config(page_title="About / Limitations", page_icon="ℹ️", layout="wide")

# Apply dark custom CSS
st.markdown(f"""
<style>
    .stApp {{
        background-color: {DARK_BACKGROUND};
        color: {DARK_TEXT};
        font-family: 'Inter', 'Helvetica Neue', sans-serif;
    }}
    h1, h2, h3, h4, h5, h6 {{
        color: {DARK_TEXT};
        font-weight: 600;
    }}
    .stTitle {{
        color: {DARK_TEXT};
    }}
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {{
        color: {DARK_TEXT};
    }}
    .stSidebar {{
        background-color: {DARK_CARD};
        border-right: 1px solid #404040;
    }}
    .stSidebar .stMarkdown, .stSidebar .stText, .stSidebar .stCaptyor {{
        color: {DARK_TEXT};
    }}
    .stSidebar .stInfo, .stSidebar .stError, .stSidebar .stWarning {{
        background-color: {DARK_BACKGROUND};
        border-left: 3px solid {DARK_PRIMARY};
    }}
    .stButton > button {{
        background-color: {DARK_PRIMARY};
        color: white;
        border: none;
        border-radius: 4px;
        font-weight: 500;
        padding: 0.5rem 1rem;
        transition: background-color 0.2s;
    }}
    .stButton > button:hover {{
        background-color: {DARK_SECONDARY};
        color: white;
    }}
    .stSelectbox > div > div > div {{
        border: 1px solid #404040;
        border-radius: 4px;
        background-color: {DARK_CARD};
        color: {DARK_TEXT};
    }}
    .stExpander {{
        background-color: {DARK_CARD};
        border: 1px solid #404040;
        border-radius: 4px;
    }}
    .stExpander > summary {{
        color: {DARK_TEXT};
        font-weight: 500;
    }}
    .stTabs [data-baseweb="tab"] {{
        background-color: {DARK_CARD};
        border-radius: 4px;
        border: 1px solid #404040;
        padding: 0.5rem 1rem;
        color: {DARK_MUTED};
        font-weight: 500;
    }}
    .stTabs [data-baseweb="tab"][aria-selected="true"] {{
        background-color: {DARK_PRIMARY};
        color: white;
    }}
    .stMetric {{
        background-color: {DARK_CARD};
        border: 1px solid #404040;
        border-radius: 4px;
        padding: 0.8rem 1rem;
    }}
    .stMetric label {{
        color: {DARK_MUTED};
        font-size: 0.85rem;
    }}
    .stMetric .value {{
        color: {DARK_TEXT};
        font-size: 1.2rem;
        font-weight: 600;
    }}
    .stAlert > div {{
        border-radius: 4px;
    }}
    .stTable th {{
        background-color: {DARK_CARD};
        color: {DARK_TEXT};
        font-weight: 600;
        padding: 0.5rem;
    }}
    .stTable td {{
        background-color: {DARK_CARD};
        color: {DARK_TEXT};
        padding: 0.5rem;
    }}
</style>
""", unsafe_allow_html=True)

st.title("ℹ️ About / Limitations")
st.markdown("This section describes the data sources, methodology, caveats, and known limitations of the issue classification system.")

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
""", unsafe_allow_html=True)

st.markdown("## How Predictions Work", unsafe_allow_html=True)
st.markdown("""
- **Category**: Trained using Multinomial Naive Bayes, Logistic Regression, and Linear SVM on TF-IDF features
- **Priority**: Same three models, with `class_weight='balanced'` for imbalanced data
- **Component**: Same three models, trained to predict GitHub component labels
- **Team**: Derived from component label via mapping (e.g., `Authentication` → `Backend`, `UI` → `Frontend`)
- **Duplicate detection**: Cosine similarity over TF-IDF vectors of known issues

All models use a **shared TF-IDF vectorizer** fitted on the training set only (time-based split: 70% train, 15% val, 15% test).
""", unsafe_allow_html=True)

st.markdown("## Caveats & Known Limitations", unsafe_allow_html=True)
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
""", unsafe_allow_html=True)

st.markdown("## Model Selection & Evaluation", unsafe_allow_html=True)
st.markdown("""
- **Algorithms**: Classical ML only — Multinomial NB, Logistic Regression, Linear SVM (no transformers/LLMs)
- **Features**: TF-IDF with word bi-grams (1-2 grams), min_df=3, max_df=0.9, sublinear TF
- **Evaluation**: Time-based split (70% train, 15% val, 15% test), macro-F1 as primary metric
- **Baselines**: Majority class, keyword rules (e.g., "crash|error|exception" → Bug)
- **Targets** (from project overview):
  - Category macro-F1 >= 0.75
  - Priority macro-F1 >= 0.55
  - Component top-3 accuracy >= 0.70
  - Duplicate detection recall@5 >= 0.60
""", unsafe_allow_html=True)

st.markdown("## Report & Limitations Section (for Final Report)", unsafe_allow_html=True)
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
""", unsafe_allow_html=True)

st.markdown("## Feedback", unsafe_allow_html=True)
st.markdown("""
This project is a demo/local classification system. It does not write back to GitHub,
auto-post labels, or host issues. For production use:
- Add multilingual support
- Include deep learning / LLM fine-tuning
- Implement active learning loop with feedback buttons
- Host as API with Docker container
- Add multilingual and i18n support
""", unsafe_allow_html=True)

st.sidebar.button("Load Sample Issue for Demo", help="Load a sample issue to show in the Classify page")