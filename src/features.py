import numpy as np
import pandas as pd
from config import CITIES, HORIZON, WEATHER

def build(raw):
    out = []
    for city, g in raw.groupby("city"):
        g = g.drop_duplicates("time").set_index("time").sort_index().asfreq("h")
        g["city"] = city
        pm = g["pm25"].where(g["pm25"].between(0, 1000)).ffill(limit=3)
        f = pd.DataFrame({"city": city, "pm25_now": pm}, index=g.index)
        for lag in (1, 24, 168):
            f[f"lag_{lag}"] = pm.shift(lag)
        for win in (24, 72):
            f[f"mean_{win}"] = pm.rolling(win, min_periods=win // 2).mean()
        for col in WEATHER:  # weather forecast for the hour being predicted
            f[col] = g[col].shift(-HORIZON)
        local = (f.index + pd.Timedelta(hours=HORIZON)).tz_convert("Asia/Kolkata")
        f["hour"], f["month"], f["weekday"] = local.hour, local.month, local.dayofweek
        f["target"] = g["pm25"].where(g["pm25"].between(0, 1000)).shift(-HORIZON)
        out.append(f)
    df = pd.concat(out).rename_axis("time").reset_index()
    df["city"] = pd.Categorical(df["city"], categories=list(CITIES))
    return df
