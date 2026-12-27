from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DATA, MODELS = ROOT / "data", ROOT / "models"
CITIES = {"Kolkata": (22.5726, 88.3639), "Delhi": (28.6139, 77.2090), "Mumbai": (19.0760, 72.8777)}
WEATHER = ["temperature_2m", "relative_humidity_2m", "precipitation", "wind_speed_10m", "wind_direction_10m"]
HORIZON = 48
