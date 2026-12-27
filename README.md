# PM2.5 Forecaster: Kolkata, Delhi, Mumbai

Forecasts fine-particle pollution (PM2.5) 48 hours after the latest sensor reading, every day.

**[Live dashboard](https://pm25-forecaster-twjapnom5mxbmc8n7lnyzj.streamlit.app)**

## Results

Tested on the most recent 90 days of data, which were not used for training.

| Method | MAE (µg/m³) |
|---|---|
| Baseline: latest reading stays the same | 30.88 |
| LightGBM | 27.51 |

The model reduces MAE by **10.9%**. Live accuracy is tracked on the dashboard.

## How it works

```mermaid
flowchart LR
  A[OpenAQ readings] --> C[Features]
  B[Open-Meteo weather] --> C
  C --> D[LightGBM]
  D --> E[Daily forecast]
  E --> F[Scoring against actuals]
  F --> G[Streamlit dashboard]
```

- **Data:** about two years of hourly data from one station per area: Padmapukur (Howrah), Anand Vihar (Delhi) and Chakala-Andheri East (Mumbai).
- **Features:** current and past PM2.5, rolling averages, weather forecast, hour, month, weekday and city.
- **Validation:** split by time (train, then 90 days of validation, then 90 days of test).
- **Automation:** GitHub Actions forecasts and scores daily.

## Why 48 hours

The sensor feed can lag by about a day. A 24-hour forecast would arrive too late to be useful.

## Limitations

- One station does not represent a whole city.
- The average error is still large, so forecasts are rough estimates.
- Training uses stitched short-range weather forecasts, so test scores may be optimistic.
- Results come from a single 90-day test window.
- The model is retrained manually.

## Run it yourself

```bash
pip install -r requirements.txt
# add OPENAQ_API_KEY=your_key to a .env file
python src/fetch.py
python src/fix_mumbai.py   # picks a Mumbai station with enough data
python src/train.py
python src/predict.py
streamlit run app/dashboard.py
```