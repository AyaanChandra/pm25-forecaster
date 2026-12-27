import json
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
st.set_page_config(page_title="PM2.5 Forecaster", layout="wide")
st.title("PM2.5 forecast: Kolkata, Delhi, Mumbai")

log = ROOT / "data" / "predictions.csv"
if not log.exists():
    st.info("No forecasts yet. Run: python src/predict.py")
    st.stop()

df = pd.read_csv(log)
for col in ("made_at", "target_time"):
    df[col] = pd.to_datetime(df[col], utc=True).dt.tz_convert("Asia/Kolkata")
df = df.drop_duplicates(["city", "target_time"], keep="last")

latest = df.sort_values("target_time").groupby("city").tail(1)
for column, row in zip(st.columns(len(latest)), latest.itertuples()):
    column.metric(row.city, f"{row.forecast:.0f} µg/m³")
    column.caption(f"For {row.target_time:%d %b, %H:%M} IST")

st.subheader("Forecast history")
st.line_chart(df.pivot(index="target_time", columns="city", values="forecast"))

metrics = ROOT / "models" / "metrics.json"
if metrics.exists():
    m = json.loads(metrics.read_text())
    st.subheader("Test performance (48 hours ahead)")
    a, b, c = st.columns(3)
    a.metric("Model MAE", m["model_mae"])
    b.metric("Baseline MAE", m["baseline_mae"])
    c.metric("Improvement", f"{m['improvement_pct']}%")
