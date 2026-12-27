"""Compare past forecasts with the readings that have arrived since."""
import json
import pandas as pd
from config import DATA, HORIZON
from fetch import pm25

def score(preds, readings, city):
    """Attach actual and baseline (latest reading at forecast time) to one city's forecasts."""
    values = readings.set_index("time")["pm25"]
    out = preds[preds["city"] == city].copy()
    out["actual"] = out["target_time"].map(values)
    out["baseline"] = (out["target_time"] - pd.Timedelta(hours=HORIZON)).map(values)
    return out.dropna(subset=["actual", "baseline"])

if __name__ == "__main__":
    path = DATA / "predictions.csv"
    if not path.exists():
        raise SystemExit("No forecasts to score yet")
    preds = pd.read_csv(path)
    preds["target_time"] = pd.to_datetime(preds["target_time"], utc=True, format="ISO8601")
    preds = preds.drop_duplicates(["city", "target_time"], keep="last")
    sensors = json.loads((DATA / "sensors.json").read_text())
    now = pd.Timestamp.now(tz="UTC").floor("h")
    frames = [score(preds, pm25(sensor, now - pd.Timedelta(days=12), now), city)
              for city, sensor in sensors.items()]
    out = DATA / "scores.csv"
    if out.exists():  # keep scores from older runs
        old = pd.read_csv(out)
        old["target_time"] = pd.to_datetime(old["target_time"], utc=True, format="ISO8601")
        frames.insert(0, old)
    result = pd.concat(frames).drop_duplicates(["city", "target_time"], keep="last")
    result.to_csv(out, index=False)
    print(f"Scored forecasts: {len(result)}")
