import sqlite3
import pandas as pd

raw = pd.read_csv("events.csv")
raw["event_timestamp"] = pd.to_datetime(raw["event_timestamp"])

# 1. Audit checks
dup_retries = raw.sort_values("event_timestamp").groupby(
    ["session_id", "step"]
)["event_timestamp"].diff().dt.total_seconds().le(5).sum()

null_utms_on_buy = raw[(raw["step"] == "purchase") & (raw["utm_source"].isna())].shape[0]

print(f"Raw rows: {len(raw)}")
print(f"Rapid duplicate retries (<=5s): {dup_retries}")
print(f"Purchases missing utm_source: {null_utms_on_buy}")

# 2. Clean: remove duplicate step bursts inside the same session
clean = raw.sort_values("event_timestamp").drop_duplicates(
    subset=["session_id", "step"], keep="first"
).copy()

# Fill missing utm_source on purchases using the session's first known utm_source
session_utm = (
    clean.dropna(subset=["utm_source"])
    .groupby("session_id")["utm_source"]
    .first()
)
clean["utm_clean"] = clean["utm_source"].fillna(clean["session_id"].map(session_utm)).fillna("unknown")

clean.to_csv("events_clean.csv", index=False)

# Load into SQLite so you can run SQL right away
conn = sqlite3.connect("funnel.db")
raw.to_sql("events_raw", conn, if_exists="replace", index=False)
clean.to_sql("events_clean", conn, if_exists="replace", index=False)
conn.close()
print("Saved events_clean.csv and funnel.db")
