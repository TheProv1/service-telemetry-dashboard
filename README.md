# Service Telemetry & KPI Analytics Dashboard

An application monitoring and analytics dashboard built with **Python, SQLite (SQL), Streamlit, and Plotly** to track API latency, error rates, and SLA compliance across backend endpoints.

![Dashboard Screenshot](screenshot.png)

## Key Features
- **SLA Threshold Alerting:** Real-time alerts when error rates or P95 latency breach configurable limits.
- **SQL Aggregation Layer:** Computes per-endpoint call volume, average latency, and error rates directly via SQL queries.
- **Interactive Filtering:** Slice metrics by API endpoint and user tier (`free`, `pro`, `enterprise`).
- **Root-Cause Table:** Displays recent `4xx`/`5xx` failed requests for fast debugging.

## Quick Start
```bash
pip install -r requirements.txt
python seed_data.py
streamlit run dashboard.py
