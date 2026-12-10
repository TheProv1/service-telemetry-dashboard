import sqlite3
import random
from datetime import datetime, timedelta

conn = sqlite3.connect("telemetry.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS api_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    timestamp TEXT NOT NULL,
    endpoint TEXT NOT NULL,
    method TEXT NOT NULL,
    status_code INTEGER NOT NULL,
    latency_ms REAL NOT NULL,
    user_tier TEXT NOT NULL
)
""")
cur.execute("DELETE FROM api_logs")

endpoints = [
    ("/api/query", "POST", 240, 0.06),
    ("/api/ingest", "POST", 420, 0.08),
    ("/api/summarize", "POST", 310, 0.04),
    ("/health", "GET", 25, 0.01),
]
tiers = ["free", "pro", "enterprise"]
now = datetime.now()

rows = []
for _ in range(800):
    ep, method, base_lat, err_prob = random.choice(endpoints)
    ts = (now - timedelta(hours=random.randint(0, 168), minutes=random.randint(0, 59))).isoformat()
    is_error = random.random() < err_prob
    status = random.choice([400, 422, 500, 503]) if is_error else 200
    latency = round(max(10.0, random.gauss(base_lat * (1.8 if is_error else 1.0), base_lat * 0.25)), 1)
    rows.append((ts, ep, method, status, latency, random.choice(tiers)))

cur.executemany(
    "INSERT INTO api_logs (timestamp, endpoint, method, status_code, latency_ms, user_tier) VALUES (?, ?, ?, ?, ?, ?)",
    rows,
)
conn.commit()
conn.close()
print("Seeded 800 telemetry records into telemetry.db")
