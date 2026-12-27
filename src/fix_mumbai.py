"""Try other Mumbai stations and keep the one with the most PM2.5 hours."""
import json
import pandas as pd
from config import CITIES, DATA
from fetch import aq, pm25

lat, lon = CITIES["Mumbai"]
raw = pd.read_parquet(DATA / "raw.parquet")
raw["time"] = pd.to_datetime(raw["time"], utc=True)
mumbai = raw[raw["city"] == "Mumbai"].drop(columns="pm25")
start, end = mumbai["time"].min(), mumbai["time"].max()

locs = aq("/locations", coordinates=f"{lat},{lon}", radius=25000, parameters_id=2, limit=100)
recent = pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=3)
candidates = [(s["id"], l["name"]) for l in locs
              if l.get("datetimeLast") and pd.Timestamp(l["datetimeLast"]["utc"]) > recent
              for s in l["sensors"] if s["parameter"]["name"] == "pm25"]
candidates.sort(reverse=True)  # newer sensor ids first

best = None
for sensor, name in candidates[:8]:
    data = pm25(sensor, start, end)
    hours = int(mumbai["time"].isin(data["time"]).sum())
    print(f"{name} | sensor {sensor} | {hours} hours")
    if best is None or hours > best[0]:
        best = (hours, sensor, name, data)
    if hours > 12000:
        break

hours, sensor, name, data = best
print(f"Using {name} ({hours} hours)")
fixed = mumbai.merge(data, on="time", how="left")
pd.concat([raw[raw["city"] != "Mumbai"], fixed]).to_parquet(DATA / "raw.parquet", index=False)
sensors = json.loads((DATA / "sensors.json").read_text())
sensors["Mumbai"] = sensor
(DATA / "sensors.json").write_text(json.dumps(sensors))
