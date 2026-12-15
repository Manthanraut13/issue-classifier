import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as plotly
import requests

st.set_page_config(page_title="Issue Explorer", page_icon="🔍", layout="wide")

st.title("🔍 Issue Explorer (K-Means)")

st.markdown(
    "Explore issue clusters using K-Means analysis. "
    "Select the number of clusters and view the structure of each cluster."
)

st.sidebar.header("API Connection")
api_base = st.sidebar.text_input("API Base URL", "http://localhost:8000")

# Load cluster data
st.sidebar.header("Cluster Settings")
k = st.sidebar.slider("Number of clusters (k)", 2, 15, 5)

if st.sidebar.button("Refresh Cluster Data"):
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
st.write(f"**Number of clusters**: {cluster_data.get('k', k)}")
st.write(f"**Total issues analyzed**: {cluster_data.get('total_issues', 0)}")

# Top terms per cluster
st.markdown("#### Top Terms per Cluster")
terms_by_cluster = cluster_data.get("top_terms", {})
if terms_by_cluster:
    for cluster_id in sorted(terms_by_cluster.keys(), key=lambda x: int(x)):
        terms = terms_by_cluster[cluster_id]
        with st.expander(f"Cluster {cluster_id} - Top {len(terms)} terms"):
            for term, weight in terms[:10]:
                st.write(f"• **{term}**: {weight:.3f}")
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
            st.plotly_chart(fig, use_container_width=True)
            
            # Show cluster sizes
            if "cluster" in df_data.columns:
                st.write("**Cluster sizes:**")
                cluster_sizes = df_data["cluster"].value_counts().sort_index()
                for cluster_id, size in cluster_sizes.items():
                    st.write(f"• Cluster {cluster_id}: {size} issues")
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
            st.write(f"• **{key}**: {val}")

# Sample issues per cluster
st.markdown("#### Sample Issues per Cluster")
samples_by_cluster = cluster_data.get("sample_issues", {})
if samples_by_cluster:
    selected_cluster = st.selectbox(
        "Select a cluster to explore sample issues",
        options=sorted(samples_by_cluster.keys(), key=lambda x: int(x))
    )
    
    samples = samples_by_cluster[selected_cluster]
    st.write(f"**Cluster {selected_cluster}** - Showing {len(samples)} sample issues:")
    
    for i, sample in enumerate(samples[:10]):
        issue_title = sample.get("title", "No title")[:80]
        issue_number = sample.get("number", "N/A")
        similarity = sample.get("similarity", 0)
        st.write(f"{i+1}. **#{issue_number}** — {issue_title}"
                 f" (similarity: {similarity:.2f})")
else:
    st.info("No sample issues available. Cluster data may need to be rebuilt.")