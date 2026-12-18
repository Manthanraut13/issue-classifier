import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as plotly
import requests

# Dark color palette configuration
DARK_PRIMARY = "#ff6b6b"       # Strong coral/red accent
DARK_SECONDARY = "#ff8c42"     # Warm orange accent
DARK_BACKGROUND = "#1e1e1e"    # True black dark
DARK_CARD = "#252526"          # Slightly lighter dark for cards
DARK_TEXT = "#e0e0e0"          # Off-white text
DARK_MUTED = "#a0a0a0"         # Muted gray
DARK_SUCCESS = "#9ece6a"       # Green for success
DARK_INFO = "#519f50"          # Teal/blue for references

st.set_page_config(page_title="Issue Explorer", page_icon="🔍", layout="wide")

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
    .stPlotlyContainer {{
        background-color: {DARK_CARD};
        border-radius: 4px;
        padding: 0.5rem;
    }}
</style>
""", unsafe_allow_html=True)

st.title("🔍 Issue Explorer (K-Means)")
st.markdown("Explore issue clusters using K-Means analysis. Select the number of clusters and view the structure of each cluster.")

st.sidebar.header("API Connection")
api_base = st.sidebar.text_input("API Base URL", "http://localhost:8000")

st.sidebar.header("Cluster Settings")
k = st.sidebar.slider("Number of clusters (k)", 2, 15, 5)

if st.sidebar.button("Refresh Cluster Data", type="primary"):
    with st.spinner("Loading cluster data..."):
        try:
            resp = requests.get(f"{api_base}/clusters")
            if resp.status_code == 200:
                st.session_state.cluster_data = resp.json()
                st.sidebar.success("Cluster data loaded!")
            else:
                st.sidebar.error(f"API error: {resp.text}")
        except Exception as e:
            st.sidebar.error(f"Connection error: {e}")

# Check if we have cluster data
if "cluster_data" not in st.session_state:
    st.info("Click 'Refresh Cluster Data' to load K-Means clusters from the API.")
    st.caption("Cluster data comes from the FastAPI /clusters endpoint, which analyzes "
               "the training set with K-Means + TruncatedSVD.")
    st.stop()

cluster_data = st.session_state.cluster_data

# Display cluster overview
st.subheader("Cluster Overview")
col1, col2 = st.columns(2)
with col1:
    st.write(f"**Number of clusters**: {cluster_data.get('k', k)}")
with col2:
    st.write(f"**Total issues analyzed**: {cluster_data.get('total_issues', 0)}")

# Top terms per cluster
st.markdown("#### Top Terms per Cluster")
terms_by_cluster = cluster_data.get("top_terms", {})
if terms_by_cluster:
    for cluster_id in sorted(terms_by_cluster.keys(), key=lambda x: int(x)):
        terms = terms_by_cluster[cluster_id]
        with st.expander(f"Cluster {cluster_id} - Top {len(terms)} terms"):
            for term, weight in terms[:10]:
                st.success(f"• **{term}**: {weight:.3f}")
else:
    st.info("No term data available. Ensure models have been trained and the cluster index is built.")

# 2D Scatter plot (if available)
st.markdown("#### 2D Cluster Scatter")
spatial_data = cluster_data.get("spatial_data", None)
if spatial_data:
    import plotly.graph_objects as go
    
    # Convert to DataFrame for plotting
    try:
        df_data = pd.DataFrame(spatial_data)
        if "x" in df_data.columns and "y" in df_data.columns:
            # Color by cluster
            fig = px.scatter(
                df_data, 
                x="x", y="y", 
                color="cluster" if "cluster" in df_data.columns else None,
                title="Issue Clusters (2D Projection)",
                hover_data=["issue_title"] if "issue_title" in df_data.columns else None,
                width=800, height=600
            )
            fig.update_traces(marker=dict(size=6, line=dict(width=0, color=DARK_MUTED)))
            fig.update_layout(
                plot_bgcolor=DARK_CARD, 
                paper_bgcolor=DARK_BACKGROUND,
                font_color=DARK_TEXT
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Show cluster sizes
            if "cluster" in df_data.columns:
                st.write("**Cluster sizes:**")
                cluster_sizes = df_data["cluster"].value_counts().sort_index()
                for cluster_id, size in cluster_sizes.items():
                    st.success(f"Cluster {cluster_id}: {size} issues")
    except Exception as e:
        st.error(f"Error plotting clusters: {e}")
        st.write("Spatial data available but could not render plot.")
else:
    st.info("2D spatial projection not available. This requires TruncatedSVD dimensionality reduction "
            "on the TF-IDF matrix, which should be built during the model training phase.")

# Alternative: show cluster info from metadata
st.write("Cluster metadata:")
for key, val in cluster_data.items():
    if key not in ["top_terms", "spatial_data"]:
        st.success(f"**{key}**: {val}")

# Sample issues per cluster
st.markdown("#### Sample Issues per Cluster")
samples_by_cluster = cluster_data.get("sample_issues", {})
if samples_by_cluster:
    selected_cluster = st.selectbox(
        "Select a cluster to explore sample issues",
        options=sorted(samples_by_cluster.keys(), key=lambda x: int(x))
    )
    
    samples = samples_by_cluster[selected_cluster]
    st.success(f"Cluster {selected_cluster} - Showing {len(samples)} sample issues:")
    
    for i, sample in enumerate(samples[:10]):
        issue_title = sample.get("title", "No title")[:80]
        issue_number = sample.get("number", "N/A")
        similarity = sample.get("similarity", 0)
        st.success(f"{i+1}. **#{issue_number}** — {issue_title}"
                 f" (similarity: {similarity:.2f})")
else:
    st.info("No sample issues available. Cluster data may need to be rebuilt.")