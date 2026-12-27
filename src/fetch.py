import os, time
import pandas as pd
import requests
from dotenv import load_dotenv
from config import CITIES, DATA, WEATHER

load_dotenv()
AQ = "https://api.openaq.org/v3"

def get(url, params, headers=None):
    for attempt in range(5):
        r = requests.get(url, params=params, headers=headers, timeout=60)
        if r.status_code not in (408, 429) and r.status_code < 500:
            break
        time.sleep(15 * (attempt + 1))
    r.raise_for_status()
    return r.json()

def aq(path, **params):
    return get(AQ + path, params, {"X-API-Key": os.environ["OPENAQ_API_KEY"].strip()})["results"]

def find_sensor(lat, lon):
    """PM2.5 sensor near the city that is still reporting and has the longest history."""
    locs = aq("/locations", coordinates=f"{lat},{lon}", radius=25000, parameters_id=2, limit=100)
    recent = pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=3)
    live = [l for l in locs if l.get("datetimeLast") and l.get("datetimeFirst")
            and pd.Timestamp(l["datetimeLast"]["utc"]) > recent]
    for loc in sorted(live, key=lambda l: l["datetimeFirst"]["utc"]):
        for s in loc["sensors"]:
            if s["parameter"]["name"] == "pm25":
                print("  station:", loc["name"], "| sensor", s["id"])
                return s["id"]
    raise RuntimeError("No active PM2.5 sensor found")

def pm25(sensor, start, end):
    rows, page = [], 1
    while True:
        batch = aq(f"/sensors/{sensor}/hours", datetime_from=start.isoformat(),
                   datetime_to=end.isoformat(), limit=1000, page=page)
        rows += [(x["period"]["datetimeFrom"]["utc"], x["value"]) for x in batch]
        if len(batch) < 1000:
            break
        page += 1
        time.sleep(1)
    df = pd.DataFrame(rows, columns=["time", "pm25"])
    df["time"] = pd.to_datetime(df["time"], utc=True).dt.floor("h")
    return df.groupby("time", as_index=False)["pm25"].mean()

def weather(url, lat, lon, **extra):
    params = dict(latitude=lat, longitude=lon, hourly=",".join(WEATHER), timezone="UTC", **extra)
    df = pd.DataFrame(get(url, params)["hourly"])
    df["time"] = pd.to_datetime(df["time"], utc=True)
    return df

if __name__ == "__main__":
    end = pd.Timestamp.now(tz="UTC").floor("h")
    start = end - pd.Timedelta(days=730)
    frames, sensors = [], {}
    for city, (lat, lon) in CITIES.items():
        print(city)
        sensors[city] = find_sensor(lat, lon)
        w = weather("https://historical-forecast-api.open-meteo.com/v1/forecast", lat, lon,
                    start_date=str(start.date()), end_date=str(end.date()))
        df = w.merge(pm25(sensors[city], start, end), on="time", how="left")
        print("  hours with PM2.5:", df["pm25"].notna().sum())
        frames.append(df.assign(city=city))
    DATA.mkdir(exist_ok=True)
    pd.concat(frames).to_parquet(DATA / "raw.parquet", index=False)
    pd.Series(sensors).to_json(DATA / "sensors.json")
