# Automated Excel & Telemetry Data Validator

A lightweight data-quality validation web app built with **Python**, **Pandas**, and **Streamlit**. Upload multiple CSV or Excel files at once to automatically detect schema mismatches, duplicate rows, missing values, and numeric outliers—and export a clean anomaly report.

## Features
- **Multi-file Upload:** Supports `.csv`, `.xlsx`, and `.xls` files (uses the first uploaded file as the reference schema).
- **Schema Validation:** Flags missing or extra columns across files.
- **Data Quality Checks:** Detects exact duplicate rows and blank/null entries per column.
- **Outlier Detection:** Identifies extreme numeric spikes using the IQR (Interquartile Range) method.
- **Exportable Report:** Generates a structured summary table and a downloadable `validation_anomaly_report.csv`.

## Tech Stack
- Python
- Pandas
- Streamlit
- OpenPyXL

## Sample Data Included
- `rtu_telemetry_reference.csv` – Clean baseline RTU telemetry file
- `rtu_telemetry_errors.csv` – Contains duplicate rows, missing values, and numeric outliers
- `rtu_telemetry_schema_mismatch.xlsx` – Contains a schema mismatch, duplicates, missing values, and an outlier

## How to Run Locally
1. Clone this repository:
   ```bash
   git clone [https://github.com/shreyash2602/telemetry-data-validator.git](https://github.com/shreyash2602/telemetry-data-validator.git)
   cd telemetry-data-validator
2. Install dependencies:
   ```bash
   pip install streamlit pandas openpyxl
4. Run the app:
   ```bash
   streamlit run app.py
6. Upload
   `rtu_telemetry_reference.csv` first, followed by the other two sample files, to test all validation checks.   
