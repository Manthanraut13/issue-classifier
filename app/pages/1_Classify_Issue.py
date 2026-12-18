import streamlit as st
import requests
import plotly.graph_objects as go

# Dark color palette configuration
DARK_PRIMARY = "#ff6b6b"       # Strong coral/red accent
DARK_SECONDARY = "#ff8c42"     # Warm orange accent
DARK_BACKGROUND = "#1e1e1e"    # True black dark
DARK_CARD = "#252526"          # Slightly lighter dark for cards
DARK_TEXT = "#e0e0e0"          # Off-white text
DARK_MUTED = "#a0a0a0"         # Muted gray
DARK_SUCCESS = "#9ece6a"       # Green for success
DARK_INFO = "#519f50"          # Teal/blue for info

st.set_page_config(page_title="Classify an Issue", page_icon="📋", layout="wide")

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
        border-radius: 4px 4px 0 0;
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
        padding: 1rem;
    }}
    .stMetric label {{
        color: {DARK_MUTED};
        font-size: 0.85rem;
    }}
    .stMetric .value {{
        color: {DARK_TEXT};
        font-size: 1.5rem;
        font-weight: 600;
    }}
    .stAlert > div {{
        border-radius: 4px;
    }}
    .stDataFrame {{
        border: 1px solid #404040;
        border-radius: 4px;
    }}
    .stDownloadButton > button {{
        background-color: {DARK_SECONDARY};
        color: white;
        border: none;
        border-radius: 4px;
        font-weight: 500;
        padding: 0.5rem 1rem;
    }}
    .stFileUploader {{
        border: 1px solid #404040;
        border-radius: 4px;
        background-color: {DARK_CARD};
    }}
</style>
""", unsafe_allow_html=True)

st.title("📋 Classify an Issue")
st.markdown("Paste or fetch a GitHub issue to classify by **Category**, **Priority**, **Component**, and **Team**.")

# Sidebar with options
st.sidebar.header("Input Options")
input_method = st.sidebar.radio(
    "Select input method:",
    ["Paste issue text", "Fetch from GitHub URL", "Use sample issue"],
)

# Initialize session state for results
if "classification_result" not in st.session_state:
    st.session_state.classification_result = None
if "sample_issue" not in st.session_state:
    st.session_state.sample_issue = None

# Sample issue button
if input_method == "Use sample issue":
    st.sidebar.info("Sample: 'Application crashes after login'")
    if st.sidebar.button("Load Sample Issue"):
        st.session_state.sample_issue = {
            "title": "Application crashes after login",
            "body": "When I enter my credentials, the application closes unexpectedly.",
            "repo": "rust-lang/rust"
        }
        st.rerun()

# Get title and body
if input_method == "Fetch from GitHub URL":
    st.sidebar.text_input("GitHub issue URL", "https://github.com/owner/repo/issues/1234", key="github_url")
    st.sidebar.text_input("Title (auto-filled from URL)", "", key="fetched_title")
    st.sidebar.text_area("Body (auto-filled from URL)", "", key="fetched_body")
    
    if st.sidebar.button("Fetch and Classify", type="primary"):
        try:
            # Extract owner/repo/issue number from URL
            parts = st.session_state.github_url.rstrip("/").split("/")
            if len(parts) >= 6 and parts[3] == "issues":
                owner, repo = parts[1], parts[2]
                issue_num = parts[5]
                fetch_url = f"http://localhost:8000/issues/fetch?url={st.session_state.github_url}&top_k_duplicates=5"
                resp = requests.get(fetch_url)
                if resp.status_code == 200:
                    data = resp.json()
                    st.session_state.classification_result = data
                    st.sidebar.success("Fetched and classified successfully!")
                else:
                    st.sidebar.error(f"Failed to fetch: {resp.text}")
            else:
                st.sidebar.error("Invalid GitHub issue URL format")
        except Exception as e:
            st.sidebar.error(f"Error: {e}")

elif input_method == "Paste issue text":
    c1, c2 = st.sidebar.columns(2)
    with c1:
        title = st.text_input("Issue Title", key="paste_title")
    with c2:
        body = st.text_area("Issue Body", height=200, key="paste_body")

    if st.button("Classify Issue", type="primary"):
        if not title.strip():
            st.sidebar.warning("Please enter a title.")
        else:
            with st.spinner("Classifying..."):
                try:
                    resp = requests.post(
                        "http://localhost:8000/predict",
                        json={"title": title, "body": body, "repo": "rust-lang/rust", "top_k_duplicates": 5}
                    )
                    if resp.status_code == 200:
                        st.session_state.classification_result = resp.json()
                        st.sidebar.success("Classification complete!")
                    else:
                        st.sidebar.error(f"API error: {resp.text}")
                except requests.exceptions.ConnectionError:
                    st.sidebar.error("Could not connect to API. Is the server running?")

# Display results
if st.session_state.classification_result:
    result = st.session_state.classification_result
    
    st.markdown("---")
    st.subheader("Classification Results")
    
    # Category card
    col1, col2, col3 = st.columns(3)
    with col1:
        cat = result.get("category", {}).get("label", "N/A")
        conf = result.get("category", {}).get("confidence", 0)
        st.success(f"**Category**: {cat}")
        st.caption(f"Confidence: {conf:.2f}")
        if conf < 0.5:
            st.caption("🟡 Needs human review (low confidence)")
    
    # Priority card
    with col2:
        pri = result.get("priority", {}).get("label", "N/A")
        pri_conf = result.get("priority", {}).get("confidence", 0)
        st.info(f"**Priority**: {pri}")
        st.caption(f"Confidence: {pri_conf:.2f}")
    
    # Component card
    with col3:
        comp = result.get("component", {}).get("label", "N/A")
        comp_conf = result.get("component", {}).get("confidence", 0)
        st.warning(f"**Component**: {comp}")
        st.caption(f"Confidence: {comp_conf:.2f}")
    
    # Team card
    st.success(f"**Suggested Team**: {result.get('team', 'N/A')}")
    
    # Duplicates section
    st.markdown("#### 🔍 Possible Duplicates")
    duplicates = result.get("duplicates", [])
    if duplicates:
        for i, dup in enumerate(duplicates[:5]):
            sim = dup.get("similarity", 0)
            dtitle = dup.get("title", "")[:60]
            dnumber = dup.get("number", "")
            url = dup.get("url", "")
            st.write(f"{i+1}. **#{dnumber}** — Similarity: {sim:.2f}")
            if url:
                st.caption(f"   [Read issue]({url})")
            else:
                st.caption(f"   Issue #{dnumber}")
    else:
        st.info("No duplicates found above the similarity threshold.")
    
    # Low confidence warning
    min_conf = min(
        result.get("category", {}).get("confidence", 1),
        result.get("priority", {}).get("confidence", 1),
        result.get("component", {}).get("confidence", 1),
    )
    if min_conf < 0.5:
        st.warning("⚠️ **Low confidence detection**: This classification needs human review. "
                   "Confidence below 0.5 suggests the model is uncertain.")
    
    # Contributing words panel
    st.markdown("#### 📝 Contributing Words")
    st.caption("Top terms influencing the classification (conceptual panel).")