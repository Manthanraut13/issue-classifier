import streamlit as st
import sys
from pathlib import Path

# Add project root to path so we can import pages
sys.path.insert(0, str(Path(__file__).parent.parent))

st.set_page_config(page_title="Issue Classifier Dashboard", layout="wide")

st.sidebar.title("Issue Classifier Dashboard")
st.sidebar.markdown("---")
st.sidebar.header("Navigation")

page = st.sidebar.radio(
    "Go to",
    [
        "1. Classify an Issue",
        "2. Batch Triage",
        "3. Issue Explorer",
        "4. Model Performance",
        "5. Dataset Insights",
        "6. About / Limitations",
    ],
)

st.sidebar.markdown("---")
st.sidebar.caption("API Server: http://localhost:8000")

# Import pages directly
import importlib

PAGES = {
    "1. Classify an Issue": "app.pages.1_Classify_Issue",
    "2. Batch Triage": "app.pages.2_Batch_Triage",
    "3. Issue Explorer": "app.pages.3_Issue_Explorer",
    "4. Model Performance": "app.pages.4_Model_Performance",
    "5. Dataset Insights": "app.pages.5_Dataset_Insights",
    "6. About / Limitations": "app.pages.6_About_Limitations",
}

if page in PAGES:
    module_name = PAGES[page]
    # Import the module and call its run() function
    try:
        module = importlib.import_module(module_name)
        if hasattr(module, "run"):
            module.run()
        else:
            st.title(f"📋 {page}")
            st.info(f"Page {page} loaded successfully")
            st.caption("This page has content but no run() function defined")
    except Exception as e:
        st.title(f"📋 {page}")
        st.error(f"Error loading page: {e}")
        st.caption(f"Module: {module_name}")