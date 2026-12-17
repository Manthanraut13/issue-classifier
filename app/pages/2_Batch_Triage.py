import streamlit as st
import pandas as pd
import requests
import csv
import io

st.set_page_config(page_title="Batch Triage", page_icon="📦", layout="wide")

st.title("📦 Batch Triage")

st.markdown(
    "Upload a CSV file (`title, body`) to classify multiple issues at once. "
    "Download the results as a CSV file."
)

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
            
            if st.button("Classify All Issues"):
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
                                        "category": result.get("category", {}).get("label", ""),
                                        "priority": result.get("priority", {}).get("label", ""),
                                        "component": result.get("component", {}).get("label", ""),
                                        "team": result.get("team", ""),
                                        "confidence": result.get("category", {}).get("confidence", 0),
                                        "duplicate_count": len(result.get("duplicates", [])),
                                    })
                                else:
                                    results.append({
                                        "category": "Error",
                                        "priority": "",
                                        "component": "",
                                        "team": "",
                                        "confidence": 0,
                                        "duplicate_count": 0,
                                    })
                            except Exception as e:
                                results.append({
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