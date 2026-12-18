import streamlit as st
import pandas as pd
import requests
import csv
import io

# Dark color palette configuration
DARK_PRIMARY = "#ff6b6b"       # Strong coral/red accent
DARK_SECONDARY = "#ff8c42"     # Warm orange accent
DARK_BACKGROUND = "#1e1e1e"    # True black dark
DARK_CARD = "#252526"          # Slightly lighter dark for cards
DARK_TEXT = "#e0e0e0"          # Off-white text
DARK_MUTED = "#a0a0a0"         # Muted gray
DARK_SUCCESS = "#9ece6a"       # Green for success
DARK_INFO = "#519f50"          # Teal/blue for references

st.set_page_config(page_title="Batch Triage", page_icon="📦", layout="wide")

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

st.title("📦 Batch Triage")
st.markdown("Upload a CSV file (`title, body`) to classify multiple issues at once. Download the results as a CSV file.")

st.sidebar.header("API Connection")
api_base = st.sidebar.text_input("API Base URL", "http://localhost:8000")
top_k = st.sidebar.slider("Top-k duplicates", 1, 20, 5)

# CSV upload
st.subheader("Upload CSV")
st.info("CSV must have columns: `title, body`")
uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"])

if uploaded_file is not None:
    # Read the CSV
    try:
        df = pd.read_csv(uploaded_file)
        # Check column names after mangle_dupe_cols (case-insensitive)
        lower_cols = {c.lower().strip(): c for c in df.columns}
        if "title" not in lower_cols or "body" not in lower_cols:
            st.error("CSV must contain 'title' and 'body' columns.")
        else:
            st.write("Preview of uploaded data:")
            st.dataframe(df.head(3))
            
            if st.button("Classify All Issues", type="primary"):
                if len(df) > 500:
                    st.error("Maximum 500 issues per batch. Please upload a smaller file.")
                else:
                    with st.spinner("Classifying batch of {} issues...".format(len(df))):
                        results = []
                        progress = st.progress(0)
                        
                        for i, row in df.iterrows():
                            title = row["title"] if pd.notna(row["title"]) else ""
                            body = row["body"] if pd.notna(row["body"]) else ""
                            
                            try:
                                resp = requests.post(
                                    f"{api_base}/predict",
                                    json={"title": title, "body": body, "repo": "rust-lang/rust", "top_k_duplicates": top_k}
                                )
                                if resp.status_code == 200:
                                    result = resp.json()
                                    results.append({
                                        "title": title,
                                        "body": body,
                                        "category": result.get("category", {}).get("label", ""),
                                        "priority": result.get("priority", {}).get("label", ""),
                                        "component": result.get("component", {}).get("label", ""),
                                        "team": result.get("team", ""),
                                        "confidence": result.get("category", {}).get("confidence", 0),
                                        "duplicate_count": len(result.get("duplicates", [])),
                                    })
                                else:
                                    results.append({
                                        "title": title,
                                        "body": body,
                                        "category": "Error",
                                        "priority": "",
                                        "component": "",
                                        "team": "",
                                        "confidence": 0,
                                        "duplicate_count": 0,
                                    })
                            except Exception as e:
                                results.append({
                                    "title": title,
                                    "body": body,
                                    "category": "Exception",
                                    "priority": "",
                                    "component": "",
                                    "team": "",
                                    "confidence": 0,
                                    "duplicate_count": 0,
                                })
                            
                            progress.progress((i + 1) / len(df))
                        
                        # Create results DataFrame
                        results_df = pd.DataFrame(results)
                        
                        # Merge with original
                        result_df = pd.concat([df.reset_index(drop=True), results_df], axis=1)
                        
                        st.success("Batch classification complete!")
                        
                        st.subheader("Results")
                        st.dataframe(result_df)
                        
                        # Filter/sort by priority
                        st.subheader("Filter & Sort")
                        if "priority" in result_df.columns:
                            selected_priority = st.multiselect(
                                "Filter by priority", 
                                options=sorted(result_df["priority"].unique()),
                                default=sorted(result_df["priority"].unique())
                            )
                            filtered_df = result_df[result_df["priority"].isin(selected_priority)] if selected_priority else result_df
                            
                            sort_option = st.selectbox(
                                "Sort by",
                                ["None", "Priority (High→Low)", "Priority (Low→High)", "Confidence"]
                            )
                            
                            if sort_option == "Priority (High→Low)":
                                filtered_df = filtered_df.sort_values(
                                    by="priority", 
                                    key=lambda x: x.map({"High": 3, "Medium": 2, "Low": 1, "Other": 0}), 
                                    ascending=False
                                )
                            elif sort_option == "Priority (Low→High)":
                                filtered_df = filtered_df.sort_values(
                                    by="priority", 
                                    key=lambda x: x.map({"High": 3, "Medium": 2, "Low": 1, "Other": 0}), 
                                    ascending=True
                                )
                        
                        st.dataframe(filtered_df)
                        
                        # Download button
                        csv = filtered_df.to_csv(index=False).encode("utf-8")
                        st.download_button(
                            label="Download results as CSV",
                            data=csv,
                            file_name="batch_triage_results.csv",
                            mime="text/csv",
                        )
    
    except Exception as e:
        st.error(f"Error reading CSV: {e}")
else:
    st.info("👆 Upload a CSV file to begin batch triage.")
    st.caption("Expected format: columns `title` and `body`, one issue per row.")