import sqlite3
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="Service Telemetry Dashboard", layout="wide")
st.title("Service Telemetry & KPI Analytics Dashboard")

conn = sqlite3.connect("telemetry.db")
df = pd.read_sql_query("SELECT * FROM api_logs", conn)
summary_sql = pd.read_sql_query("""
    SELECT
        endpoint,
        COUNT(*) AS total_requests,
        ROUND(AVG(latency_ms), 1) AS avg_latency_ms,
        SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) AS error_count,
        ROUND(100.0 * SUM(CASE WHEN status_code >= 400 THEN 1 ELSE 0 END) / COUNT(*), 2) AS error_rate_pct
    FROM api_logs
    GROUP BY endpoint
    ORDER BY total_requests DESC
""", conn)
conn.close()

df["timestamp"] = pd.to_datetime(df["timestamp"])
df["hour"] = df["timestamp"].dt.floor("h")
df["is_error"] = df["status_code"] >= 400

st.sidebar.header("Filters & SLA Thresholds")
sel_endpoints = st.sidebar.multiselect("Endpoints", df["endpoint"].unique(), default=df["endpoint"].unique())
sel_tiers = st.sidebar.multiselect("User Tiers", df["user_tier"].unique(), default=df["user_tier"].unique())
err_threshold = st.sidebar.slider("Error Rate Alert (%)", 1.0, 15.0, 5.0)
p95_threshold = st.sidebar.slider("P95 Latency Alert (ms)", 100, 1000, 500)

filtered = df[df["endpoint"].isin(sel_endpoints) & df["user_tier"].isin(sel_tiers)]

total_req = len(filtered)
avg_lat = round(filtered["latency_ms"].mean(), 1) if total_req else 0
p95_lat = round(filtered["latency_ms"].quantile(0.95), 1) if total_req else 0
err_rate = round(100 * filtered["is_error"].mean(), 2) if total_req else 0

if err_rate > err_threshold or p95_lat > p95_threshold:
    st.error(f"SLA Breach Alert: Error Rate = {err_rate}% (limit {err_threshold}%), P95 = {p95_lat}ms (limit {p95_threshold}ms)")
else:
    st.success("All monitored services are operating within healthy SLA thresholds.")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Requests", f"{total_req:,}")
c2.metric("Avg Latency", f"{avg_lat} ms")
c3.metric("P95 Latency", f"{p95_lat} ms")
c4.metric("Error Rate", f"{err_rate}%")

col_left, col_right = st.columns(2)
hourly = filtered.groupby("hour", as_index=False)["latency_ms"].mean()
col_left.plotly_chart(px.line(hourly, x="hour", y="latency_ms", title="Average Latency Over Time (ms)"), use_container_width=True)

status_counts = filtered["status_code"].astype(str).value_counts().reset_index()
status_counts.columns = ["status_code", "count"]
status_counts = status_counts.sort_values("status_code")

fig_status = px.bar(status_counts, x="status_code", y="count", title="HTTP Status Code Distribution", text="count")
fig_status.update_xaxes(type="category")
col_right.plotly_chart(fig_status, use_container_width=True)

st.subheader("SQL Endpoint Health Summary")
st.dataframe(summary_sql, use_container_width=True)

st.subheader("Recent Failed Requests (4xx / 5xx)")
st.dataframe(filtered[filtered["is_error"]].sort_values("timestamp", ascending=False).head(15), use_container_width=True)
