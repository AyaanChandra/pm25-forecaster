import json
from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
st.set_page_config(page_title="PM2.5 Forecaster", layout="wide")
st.title("PM2.5 forecast: Kolkata, Delhi, Mumbai")

def load(name):
    path = ROOT / "data" / name
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path)
    if not df.empty:
        df["target_time"] = pd.to_datetime(df["target_time"], utc=True, format="ISO8601").dt.tz_convert("Asia/Kolkata")
    return df

df = load("predictions.csv")
if df.empty:
    st.info("No forecasts yet.")
    st.stop()
df = df.drop_duplicates(["city", "target_time"], keep="last").sort_values("target_time")

latest = df.groupby("city").tail(1)
for column, row in zip(st.columns(len(latest)), latest.itertuples()):
    column.metric(row.city, f"{row.forecast:.0f} µg/m³")
    column.caption(f"For {row.target_time:%d %b, %H:%M} IST")

st.subheader("Forecast history")
st.line_chart(df, x="target_time", y="forecast", color="city")

st.subheader("Live accuracy")
scores = load("scores.csv")
if scores.empty:
    st.info("Waiting for the first forecasts to reach their target time.")
else:
    a, b, c = st.columns(3)
    a.metric("Model MAE", f"{(scores['forecast'] - scores['actual']).abs().mean():.1f}")
    b.metric("Baseline MAE", f"{(scores['baseline'] - scores['actual']).abs().mean():.1f}")
    c.metric("Forecasts scored", len(scores))
    st.dataframe(scores[["city", "target_time", "forecast", "actual"]]
                 .sort_values("target_time", ascending=False), hide_index=True)

metrics = ROOT / "models" / "metrics.json"
if metrics.exists():
    m = json.loads(metrics.read_text())
    st.subheader("Test performance (48 hours ahead)")
    a, b, c = st.columns(3)
    a.metric("Model MAE", m["model_mae"])
    b.metric("Baseline MAE", m["baseline_mae"])
    c.metric("Improvement", f"{m['improvement_pct']}%")