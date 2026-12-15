import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import requests
import numpy as np

st.set_page_config(page_title="Model Performance", page_icon="📊", layout="wide")

st.title("📊 Model Performance")

st.markdown(
    "Compare model performance across NB, Logistic Regression, and Linear SVM. "
    "View metrics from the validation set and confusion matrices."
)

st.sidebar.header("API Connection")
api_base = st.sidebar.text_input("API Base URL", "http://localhost:8000")

# Load metrics from stored file or API
st.sidebar.header("Metrics Source")
use_stored = st.sidebar.checkbox("Use stored metrics (reports/metrics.json)", True)
use_api = st.sidebar.checkbox("Fetch from API", False)

metrics_data = None

if use_stored:
    try:
        with open("reports/metrics.json", "r", encoding="utf-8") as f:
            metrics_data = json.load(f)
        st.sidebar.success("Loaded stored metrics")
    except FileNotFoundError:
        st.sidebar.warning("reports/metrics.json not found")
        use_stored = False

if use_api:
    try:
        resp = requests.get(f"{api_base}/metrics")
        if resp.status_code == 200:
            metrics_data = resp.json()
            st.sidebar.success("Fetched from API")
        else:
            st.sidebar.error(f"API error: {resp.text}")
            use_api = False
    except Exception as e:
        st.sidebar.error(f"Connection error: {e}")
        use_api = False

# Display metrics
if metrics_data is not None:
    st.subheader("Evaluation Metrics by Task")
    
    # Layout: 3 columns for 3 tasks
    tabs = st.tabs(["Category", "Priority", "Component"])
    
    # Category tab
    with tabs[0]:
        st.markdown("##### Category Classification")
        cat_metrics = metrics_data.get("category", {})
        
        if cat_metrics:
            macro_f1 = cat_metrics.get("macro_f1", "N/A")
            st.metric("Macro-F1", f"{macro_f1:.4f}")
            
            per_class = cat_metrics.get("per_class", {})
            if per_class:
                st.write("**Per-class metrics:**")
                class_df = pd.DataFrame(
                    [(label, data["precision"], data["recall"], data["f1"]) 
                     for label, data in per_class.items()],
                    columns=["Class", "Precision", "Recall", "F1"]
                )
                st.dataframe(class_df.format({"Precision": "0.3f", "Recall": "0.3f", "F1": "0.3f"}))
            
            cm = cat_metrics.get("confusion_matrix", None)
            if cm and isinstance(cm, list) and len(cm) > 0:
                fig = go.Figure(data=go.Heatmap(
                    z=cm,
                    x=[f"Predicted {lbl}" for lbl in cat_metrics.get("unique_labels", ["Bug", "Enhancement", "Feature-request"])],
                    y=[f"True {lbl}" for lbl in cat_metrics.get("unique_labels", ["Bug", "Enhancement", "Feature-request"])],
                    colorscale="Blues",
                ))
                fig.update_layout(title="Confusion Matrix - Category")
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No category metrics available")
    
    # Priority tab
    with tabs[1]:
        st.markdown("##### Priority Classification")
        pri_metrics = metrics_data.get("priority", {})
        
        if pri_metrics:
            macro_f1 = pri_metrics.get("macro_f1", "N/A")
            within_one = pri_metrics.get("within_one_accuracy", "N/A")
            mae = pri_metrics.get("ordinal_mae", "N/A")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Macro-F1", f"{macro_f1:.4f}" if isinstance(macro_f1, float) else macro_f1)
            with col2:
                st.metric("Within-one-level Acc.", f"{within_one:.4f}" if isinstance(within_one, float) else within_one)
            with col3:
                st.metric("Ordinal MAE", f"{mae:.4f}" if isinstance(mae, float) else mae)
            
            # Show per-class if available
            per_class = pri_metrics.get("per_class", None)
            if per_class:
                st.write("**Per-class metrics:**")
                for label, data in per_class.items():
                    st.write(f"• **{label}**: P={data.get('precision', 0):.3f}, R={data.get('recall', 0):.3f}, F1={data.get('f1', 0):.3f}")
            
            cm = pri_metrics.get("confusion_matrix", None)
            if cm and isinstance(cm, list) and len(cm) > 0:
                fig = go.Figure(data=go.Heatmap(
                    z=cm,
                    colorscale="RdYlGn",
                ))
                fig.update_layout(title="Confusion Matrix - Priority")
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No priority metrics available")
    
    # Component tab
    with tabs[2]:
        st.markdown("##### Component Classification")
        comp_metrics = metrics_data.get("component", {})
        
        if comp_metrics:
            top1 = comp_metrics.get("top1_accuracy", "N/A")
            top3 = comp_metrics.get("top3_accuracy", "N/A")
            macro_f1 = comp_metrics.get("macro_f1", "N/A")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Top-1 Accuracy", f"{top1:.4f}" if isinstance(top1, float) else top1)
            with col2:
                st.metric("Top-3 Accuracy", f"{top3:.4f}" if isinstance(top3, float) else top3)
            with col3:
                st.metric("Macro-F1", f"{macro_f1:.4f}" if isinstance(macro_f1, float) else macro_f1)
            
            per_class = comp_metrics.get("per_class", {})
            if per_class:
                st.write("**Per-class metrics:**")
                for label, data in per_class.items():
                    st.write(f"• **{label}**: P={data.get('precision', 0):.3f}, R={data.get('recall', 0):.3f}, F1={data.get('f1', 0):.3f}")
            
            cm = comp_metrics.get("confusion_matrix", None)
            if cm and isinstance(cm, list) and len(cm) > 0:
                fig = go.Figure(data=go.Heatmap(
                    z=cm,
                    colorscale="RdYlBu",
                ))
                fig.update_layout(title="Confusion Matrix - Component")
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No component metrics available")
    
    # Duplicate detection metrics (if available)
    st.subheader("Duplicate Detection")
    dup_metrics = metrics_data.get("duplicates", {})
    if dup_metrics:
        st.write("**Duplicate Detection Metrics:**")
        for key, val in dup_metrics.items():
            st.write(f"• **{key}**: {val}")
    else:
        st.info("No duplicate detection metrics available")
else:
    st.info("No metrics available. Either train models (Phase 4) and export metrics, "
            "or ensure reports/metrics.json exists.")
    
    st.markdown("#### Next Steps")
    st.info("1. Train models with `make train` (Phase 4)")
    st.info("2. Evaluate on validation set, metrics saved to `reports/metrics.json`")
    st.info("3. Return to this page to view results")