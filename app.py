import io
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Data & Telemetry Validator", layout="wide")
st.title("Automated Excel & Telemetry Data Validator")
st.caption("Upload multiple CSV or Excel files to check schema mismatches, duplicates, missing values, and numeric outliers.")

uploaded_files = st.file_uploader(
    "Upload CSV or Excel files",
    type=["csv", "xlsx", "xls"],
    accept_multiple_files=True,
)

def load_file(file):
    if file.name.endswith(".csv"):
        return pd.read_csv(file)
    return pd.read_excel(file)

if uploaded_files:
    dataframes = {}
    summary_rows = []
    anomaly_logs = []

    for f in uploaded_files:
        try:
            df = load_file(f)
            dataframes[f.name] = df
        except Exception as e:
            st.error(f"Could not read {f.name}: {e}")
            continue

    if dataframes:
        # Use the first file as the reference schema
        ref_name = list(dataframes.keys())[0]
        ref_cols = set(dataframes[ref_name].columns)

        for name, df in dataframes.items():
            cols = set(df.columns)
            missing_cols = sorted(list(ref_cols - cols))
            extra_cols = sorted(list(cols - ref_cols))
            duplicate_rows = int(df.duplicated().sum())
            missing_cells = int(df.isna().sum().sum())

            # Detect simple IQR outliers on numeric columns
            outlier_count = 0
            for col in df.select_dtypes(include="number").columns:
                s = df[col].dropna()
                if len(s) >= 4:
                    q1, q3 = s.quantile(0.25), s.quantile(0.75)
                    iqr = q3 - q1
                    if iqr > 0:
                        outliers = s[(s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)]
                        outlier_count += len(outliers)
                        if len(outliers) > 0:
                            anomaly_logs.append({
                                "File": name,
                                "Check": "Outlier (IQR)",
                                "Column": col,
                                "Details": f"{len(outliers)} values outside [{q1 - 1.5*iqr:.2f}, {q3 + 1.5*iqr:.2f}]"
                            })

            if missing_cols or extra_cols:
                anomaly_logs.append({
                    "File": name,
                    "Check": "Schema Mismatch",
                    "Column": ", ".join(missing_cols + extra_cols),
                    "Details": f"Missing: {missing_cols or 'None'} | Extra: {extra_cols or 'None'}"
                })

            if duplicate_rows > 0:
                anomaly_logs.append({
                    "File": name,
                    "Check": "Duplicate Rows",
                    "Column": "All",
                    "Details": f"{duplicate_rows} exact duplicate rows found"
                })

            if missing_cells > 0:
                null_cols = df.isna().sum()
                for col, cnt in null_cols[null_cols > 0].items():
                    anomaly_logs.append({
                        "File": name,
                        "Check": "Missing Values",
                        "Column": col,
                        "Details": f"{int(cnt)} null/blank entries"
                    })

            summary_rows.append({
                "File": name,
                "Rows": len(df),
                "Columns": len(df.columns),
                "Schema Match": "Yes" if not (missing_cols or extra_cols) else "No",
                "Duplicate Rows": duplicate_rows,
                "Missing Cells": missing_cells,
                "Numeric Outliers": outlier_count,
            })

        st.subheader("1. File Summary")
        summary_df = pd.DataFrame(summary_rows)
        st.dataframe(summary_df, use_container_width=True)

        st.subheader("2. Anomaly & Quality Report")
        if anomaly_logs:
            report_df = pd.DataFrame(anomaly_logs)
            st.dataframe(report_df, use_container_width=True)

            # Exportable CSV report
            csv_buf = io.StringIO()
            report_df.to_csv(csv_buf, index=False)
            st.download_button(
                label="Download Anomaly Report (CSV)",
                data=csv_buf.getvalue(),
                file_name="validation_anomaly_report.csv",
                mime="text/csv",
            )
        else:
            st.success("All files passed schema, duplicate, missing-value, and outlier checks!")
else:
    st.info("Upload one or more CSV/Excel files to begin validation. The first file acts as the reference schema.")