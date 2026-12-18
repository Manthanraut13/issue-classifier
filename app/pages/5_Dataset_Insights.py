import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

# Warm color palette configuration
WARM_PRIMARY = "#e65b3f"       # Terracotta warm red
WARM_SECONDARY = "#f4a261"     # Amber/warm orange
WARM_BACKGROUND = "#faf8f5"    # Warm off-white/cream
WARM_CARD = "#ffffff"          # Clean card white
WARM_TEXT = "#2d3436"          # Dark charcoal
WARM_MUTED = "#6c757d"         # Medium gray/muted
WARM_GREEN = "#88b04f"         # Soft green for success
WARM_BLUE = "#4a90e2"          # Muted blue for references

st.set_page_config(page_title="Dataset Insights", page_icon="📊", layout="wide")

# Apply warm custom CSS
st.markdown(f"""
<style>
    .stApp {{
        background-color: {WARM_BACKGROUND};
        font-family: 'Inter', 'Helvetica Neue', sans-serif;
    }}
    h1, h2, h3, h4, h5, h6 {{
        color: {WARM_TEXT};
        font-weight: 600;
    }}
    .stTitle {{
        color: {WARM_TEXT};
    }}
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {{
        color: {WARM_TEXT};
    }}
    .stSidebar {{
        background-color: {WARM_CARD};
        border-right: 1px solid #e3e6e8;
    }}
    .stSidebar .stMarkdown, .stSidebar .stText, .stSidebar .stCaptyor {{
        color: {WARM_TEXT};
    }}
    .stSidebar .stInfo, .stSidebar .stError, .stSidebar .stWarning {{
        background-color: {WARM_BACKGROUND};
        border-left: 3px solid {WARM_PRIMARY};
    }}
    .stButton > button {{
        background-color: {WARM_PRIMARY};
        color: white;
        border: none;
        border-radius: 4px;
        font-weight: 500;
        padding: 0.5rem 1rem;
        transition: background-color 0.2s;
    }}
    .stButton > button:hover {{
        background-color: {WARM_SECONDARY};
        color: white;
    }}
    .stSelectbox > div > div > div {{
        border: 1px solid #e3e6e8;
        border-radius: 4px;
    }}
    .stExpander {{
        background-color: {WARM_CARD};
        border: 1px solid #e3e6e8;
        border-radius: 4px;
    }}
    .stExpander > summary {{
        color: {WARM_TEXT};
        font-weight: 500;
    }}
    .stTabs [data-baseweb="tab"] {{
        background-color: {WARM_CARD};
        border-radius: 4px;
        border: 1px solid #e3e6e8;
        padding: 0.5rem 1rem;
        color: {WARM_MUTED};
        font-weight: 500;
    }}
    .stTabs [data-baseweb="tab"][aria-selected="true"] {{
        background-color: {WARM_PRIMARY};
        color: white;
    }}
    .stMetric {{
        background-color: {WARM_CARD};
        border: 1px solid #e3e6e8;
        border-radius: 4px;
        padding: 0.8rem 1rem;
    }}
    .stMetric label {{
        color: {WARM_MUTED};
        font-size: 0.85rem;
    }}
    .stMetric .value {{
        color: {WARM_TEXT};
        font-size: 1.2rem;
        font-weight: 600;
    }}
    .stAlert > div {{
        border-radius: 4px;
    }}
    .stDataFrame {{
        border: 1px solid #e3e6e8;
        border-radius: 4px;
    }}
    .stPlotlyContainer {{
        background-color: {WARM_CARD};
        border-radius: 4px;
        padding: 0.5rem;
    }}
</style>
""", unsafe_allow_html=True)

st.title("📊 Dataset Insights")
st.markdown("Explore the dataset: class distributions, repo breakdown, issues over time, and other insights about the collected GitHub issues.")

st.sidebar.header("API Connection")
api_base = st.sidebar.text_input("API Base URL", "http://localhost:8000")

st.sidebar.header("Data Source")
data_source = st.sidebar.radio(
    "Select data source:",
    ["Processed data (data/processed/issues.parquet)", "API from FastAPI"]
)

df = None

if data_source == "Processed data (data/processed/issues.parquet)":
    try:
        df = pd.read_parquet("data/processed/issues.parquet")
        st.sidebar.success("Loaded processed data")
    except FileNotFoundError:
        st.sidebar.error("data/processed/issues.parquet not found")
        
elif data_source == "API from FastAPI":
    try:
        resp = requests.get(f"{api_base}/issues/fetch?url=https://github.com/rust-lang/rust/issues/1234")
        st.sidebar.info("API connection test")
    except:
        st.sidebar.warning("API may not be running")

# Display insights if data loaded
if df is not None:
    st.subheader("Dataset Overview")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("Total Issues", len(df))
    with col2:
        st.metric("Number of Repos", df['repo'].nunique() if 'repo' in df.columns else 1)
    with col3:
        if 'created_at' in df.columns:
            created_at = pd.to_datetime(df['created_at'], errors='coerce')
            date_span = (created_at.max() - created_at.min()).days
            st.metric("Date Span (days)", date_span)
    
    # Class distributions
    st.subheader("Class Distributions")
    
    if 'category' in df.columns:
        st.write("**Category Distribution:**")
        fig = px.pie(df, names='category', title="Category Distribution",
                     hole=0.4, color_discrete_sequence=["#e65b3f", "#f4a261", "#ff6b6b", "#ff8c42", "#f6e05e"])
        st.plotly_chart(fig, use_container_width=True)
    
    if 'priority' in df.columns:
        st.write("**Priority Distribution:**")
        fig = px.bar(df['priority'].value_counts(), 
                     labels={'value': 'Count', 'index': 'Priority'},
                     title="Priority Distribution",
                     color_discrete_sequence=["#e65b3f", "#f4a261", "#ff6b6b"])
        st.plotly_chart(fig, use_container_width=True)
    
    if 'component' in df.columns:
        st.write("**Component Distribution (Top 15):**")
        top_components = df['component'].value_counts().head(15)
        fig = px.bar(x=top_components.index, y=top_components.values,
                     labels={'x': 'Component', 'y': 'Count'},
                     title="Top 15 Components",
                     color_discrete_sequence=["#e65b3f", "#f4a261", "#ff6b6b", "#ff8c42", "#f6e05e"] * 15)
        st.plotly_chart(fig, use_container_width=True)
    
    if 'team' in df.columns:
        st.write("**Team Distribution:**")
        fig = px.pie(df, names='team', title="Team Distribution",
                     hole=0.3, color_discrete_sequence=["#e65b3f", "#f4a261", "#ff6b6b", "#ff8c42", "#f6e05e"])
        st.plotly_chart(fig, use_container_width=True)
    
    # Repo breakdown
    st.subheader("Repo Breakdown")
    if 'repo' in df.columns:
        repo_counts = df['repo'].value_counts()
        st.write(f"**Issues per repo:**")
        for repo, count in repo_counts.items():
            st.success(f"• **{repo}**: {count} issues")
        
        fig = px.pie(values=repo_counts.values, names=repo_counts.index,
                     title="Issue Distribution by Repo",
                     color_discrete_sequence=["#e65b3f", "#f4a261", "#ff6b6b", "#ff8c42", "#f6e05e"])
        st.plotly_chart(fig, use_container_width=True)
    
    # Issues over time
    st.subheader("Issues Over Time")
    if 'created_at' in df.columns:
        df_time = df.copy()
        df_time['created_at'] = pd.to_datetime(df_time['created_at'])
        df_time['date'] = df_time['created_at'].dt.date
        daily_counts = df_time.groupby('date').size().reset_index(name='count')
        
        fig = px.line(daily_counts, x='date', y='count',
                      title="Issues Over Time",
                      labels={'date': 'Date', 'count': 'Issues per Day'},
                      line_color="#e65b3f")
        st.plotly_chart(fig, use_container_width=True)
    
    # Sample issues browser
    st.subheader("Sample Issue Browser")
    st.write("Filter and browse sample issues from the dataset.")
    
    if 'category' in df.columns and 'priority' in df.columns:
        # Filters
        col1, col2 = st.columns(2)
        with col1:
            selected_category = st.multiselect(
                "Filter by Category",
                options=df['category'].unique() if 'category' in df.columns else [],
                default=[]
            )
        with col2:
            selected_priority = st.multiselect(
                "Filter by Priority",
                options=df['priority'].unique() if 'priority' in df.columns else [],
                default=[]
            )
        
        filtered = df
        if selected_category:
            filtered = filtered[filtered['category'].isin(selected_category)]
        if selected_priority:
            filtered = filtered[filtered['priority'].isin(selected_priority)]
        
        st.success(f"Showing {len(filtered)} of {len(df)} issues")
        st.dataframe(filtered[['title', 'category', 'priority', 'component', 'repo']].head(20))
    
else:
    st.info("👆 Select a data source to begin exploration.")
    st.markdown("#### Expected Data Format")
    st.code("""
Columns in data/processed/issues.parquet:
- text_clean: cleaned issue text
- category: Bug / Enhancement / Feature-request
- priority: High / Medium / Low (or P-high / P-medium / P-low)
- component: Authentication / Crash / API / UI / etc.
- team: T-compiler / T-docs / Backend / Frontend / etc.
- repo: owner/repo name
- created_at: issue creation date
- title: original issue title
- body: original issue body
    """)