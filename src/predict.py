import json
import joblib
import pandas as pd
from config import CITIES, DATA, MODELS, HORIZON
from features import build
from fetch import pm25, weather

model, X = joblib.load(MODELS / "model.joblib")
sensors = json.loads((DATA / "sensors.json").read_text())
now = pd.Timestamp.now(tz="UTC").floor("h")
rows = []
for city, (lat, lon) in CITIES.items():
    w = weather("https://api.open-meteo.com/v1/forecast", lat, lon, past_days=10, forecast_days=3)
    df = w.merge(pm25(sensors[city], now - pd.Timedelta(days=10), now), on="time", how="left")
    f = build(df.assign(city=city))
    latest = f[(f["time"] <= now) & f["pm25_now"].notna()].tail(1)
    if latest.empty or latest["time"].iloc[0] < now - pd.Timedelta(hours=36):
        print(city, "skipped. Last reading (UTC):", "none in 10 days" if latest.empty else latest["time"].iloc[0])
        continue
    value = float(model.predict(latest[X])[0])
    target = latest["time"].iloc[0] + pd.Timedelta(hours=HORIZON)
    print(f"{city}: {value:.0f} µg/m³ at {target.tz_convert('Asia/Kolkata'):%d %b %H:%M} IST")
    rows.append({"made_at": now, "city": city, "target_time": target, "forecast": round(value, 1)})
if rows:
    path = DATA / "predictions.csv"
    pd.DataFrame(rows).to_csv(path, mode="a", header=not path.exists(), index=False)