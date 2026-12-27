import json
import joblib
import lightgbm as lgb
import pandas as pd
from sklearn.metrics import mean_absolute_error as mae
from config import DATA, MODELS, HORIZON
from features import build

df = build(pd.read_parquet(DATA / "raw.parquet")).dropna(subset=["target", "pm25_now"])
end, gap = df["time"].max(), pd.Timedelta(hours=HORIZON)
test_start, val_start = end - pd.Timedelta(days=90), end - pd.Timedelta(days=180)
train = df[df["time"] < val_start - gap]
val = df[(df["time"] >= val_start) & (df["time"] < test_start - gap)]
test = df[df["time"] >= test_start]
X = [c for c in df.columns if c not in ("time", "target")]

model = lgb.LGBMRegressor(objective="mae", n_estimators=2000, learning_rate=0.03, verbose=-1)
model.fit(train[X], train["target"], eval_set=[(val[X], val["target"])],
          callbacks=[lgb.early_stopping(100, verbose=False)])

base, ours = mae(test["target"], test["pm25_now"]), mae(test["target"], model.predict(test[X]))
result = {"baseline_mae": round(base, 2), "model_mae": round(ours, 2),
          "improvement_pct": round(100 * (base - ours) / base, 1)}
print(result)
MODELS.mkdir(exist_ok=True)
joblib.dump((model, X), MODELS / "model.joblib")
(MODELS / "metrics.json").write_text(json.dumps(result))
