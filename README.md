# PM2.5 forecaster (Kolkata, Delhi, Mumbai)

1. `pip install -r requirements.txt`
2. Create a `.env` file with `OPENAQ_API_KEY=your_key`
3. `python src/fetch.py`
4. `python src/train.py`
5. `python src/predict.py`

Limitation: training uses stitched short-range weather forecasts, which are likely more accurate
than a true 24-hour-ahead forecast, so test scores may be a little optimistic.

To do: dashboard, API, daily GitHub Actions job.
