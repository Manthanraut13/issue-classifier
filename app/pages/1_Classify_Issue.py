import streamlit as st
import requests
import plotly.graph_objects as go

st.set_page_config(page_title="Classify an Issue", page_icon="📋", layout="wide")

st.title("📋 Classify an Issue")

st.markdown(
    "Paste or fetch a GitHub issue to classify by Category, Priority, Component, and Team."
)

# Sidebar with options
st.sidebar.header("Input Options")
input_method = st.sidebar.radio(
    "Select input method:",
    ["Paste issue text", "Fetch from GitHub URL", "Use sample issue"]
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
    github_url = st.sidebar.text_input(
        "GitHub issue URL",
        "https://github.com/owner/repo/issues/1234"
    )
    title = st.sidebar.text_input("Title (auto-filled from URL)", "")
    body = st.sidebar.text_area("Body (auto-filled from URL)", "")
    
    if st.sidebar.button("Fetch and Classify"):
        try:
            # Extract owner/repo/issue number from URL
            parts = github_url.rstrip("/").split("/")
            if len(parts) >= 6 and parts[3] == "issues":
                owner, repo = parts[1], parts[2]
                issue_num = parts[5]
                fetch_url = f"http://localhost:8000/issues/fetch?url={github_url}&top_k_duplicates=5"
                resp = requests.get(fetch_url)
                if resp.status_code == 200:
                    data = resp.json()
                    title = data.get("title", title)
                    body = data.get("body", body)
                    st.session_state.classification_result = data
                else:
                    st.error(f"Failed to fetch: {resp.text}")
            else:
                st.error("Invalid GitHub issue URL format")
        except Exception as e:
            st.error(f"Error: {e}")

elif input_method == "Paste issue text":
    title = st.text_input("Issue Title", "")
    body = st.text_area("Issue Body", height=200)

    if st.button("Classify Issue"):
        if not title.strip():
            st.warning("Please enter a title.")
        else:
            with st.spinner("Classifying..."):
                try:
                    resp = requests.post(
                        "http://localhost:8000/predict",
                        json={"title": title, "body": body, "repo": "rust-lang/rust", "top_k_duplicates": 5}
                    )
                    if resp.status_code == 200:
                        st.session_state.classification_result = resp.json()
                    else:
                        st.error(f"API error: {resp.text}")
                except requests.exceptions.ConnectionError:
                    st.error("Could not connect to API. Is the server running?")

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
        st.info(f"**Category**: {cat}\n\nConfidence: {conf:.2f}")
        if conf < 0.5:
            st.caption("🟡 Needs human review (low confidence)")
    
    # Priority card
    with col2:
        pri = result.get("priority", {}).get("label", "N/A")
        pri_conf = result.get("priority", {}).get("confidence", 0)
        pri_color = "🔴" if pri_conf < 0.5 else "🟢"
        st.info(f"{pri_color} **Priority**: {pri}\n\nConfidence: {pri_conf:.2f}")
    
    # Component card
    with col3:
        comp = result.get("component", {}).get("label", "N/A")
        comp_conf = result.get("component", {}).get("confidence", 0)
        st.info(f"**Component**: {comp}\n\nConfidence: {comp_conf:.2f}")
    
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