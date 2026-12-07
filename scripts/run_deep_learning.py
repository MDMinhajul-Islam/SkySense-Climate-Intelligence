import json
from pathlib import Path

import pandas as pd

from skysense.deep_learning import run_lstm


if __name__ == "__main__":
    config = json.loads(Path("configs/fast.json").read_text())
    daily = pd.read_parquet("data/processed/weather_daily_snapshots.parquet")
    result = run_lstm(daily, config, Path("reports"), Path("models"))
    print(json.dumps(result, indent=2))

