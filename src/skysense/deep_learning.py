"""Small, location-safe LSTM benchmark for one-day temperature forecasting."""
from __future__ import annotations

import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from .evaluation import regression_metrics
from .features import make_split


class TemperatureLSTM(nn.Module):
    def __init__(self, feature_count: int, hidden: int = 32):
        super().__init__()
        self.lstm = nn.LSTM(feature_count, hidden, batch_first=True)
        self.head = nn.Sequential(nn.Linear(hidden, 16), nn.ReLU(), nn.Linear(16, 1))

    def forward(self, values):
        output, _ = self.lstm(values)
        return self.head(output[:, -1]).squeeze(-1)


def _sequences(daily: pd.DataFrame, sequence_days: int = 14):
    columns = ["temperature_celsius", "precip_mm", "humidity", "pressure_mb", "wind_kph"]
    arrays, targets, dates, locations = [], [], [], []
    top_locations = daily.groupby("location_id").size().nlargest(60).index
    for location_id, group in daily[daily.location_id.isin(top_locations)].groupby("location_id"):
        aligned = group.set_index("date")[columns].sort_index().asfreq("D")
        values = aligned.to_numpy(dtype=np.float32)
        for end in range(sequence_days, len(aligned) - 1):
            window = values[end - sequence_days:end]
            target = values[end, 0]
            if np.isfinite(window).all() and np.isfinite(target):
                arrays.append(window); targets.append(target); dates.append(aligned.index[end]); locations.append(location_id)
    return np.asarray(arrays), np.asarray(targets), pd.DatetimeIndex(dates), np.asarray(locations), columns


def run_lstm(daily: pd.DataFrame, config: dict, reports: Path, models: Path) -> dict:
    torch.manual_seed(config["seed"])
    X, y, dates, locations, columns = _sequences(daily)
    persistence = X[:, -1, 0].copy()
    split = make_split(pd.Series(dates), config["validation_days"], config["test_days"])
    train_mask = dates < split.validation_start
    val_mask = (dates >= split.validation_start) & (dates < split.test_start)
    test_mask = (dates >= split.test_start) & (dates <= split.test_end)
    limit = config["deep_learning_max_sequences"]
    train_indices = np.flatnonzero(train_mask)[-limit:]
    mean = X[train_indices].mean(axis=(0, 1), keepdims=True)
    std = X[train_indices].std(axis=(0, 1), keepdims=True).clip(min=1e-6)
    target_mean, target_std = y[train_indices].mean(), max(y[train_indices].std(), 1e-6)
    X = (X - mean) / std
    y_scaled = (y - target_mean) / target_std
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = TemperatureLSTM(X.shape[-1]).to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    loss_fn = nn.MSELoss()
    loader = DataLoader(TensorDataset(torch.tensor(X[train_indices]), torch.tensor(y_scaled[train_indices])),
                        batch_size=256, shuffle=True, generator=torch.Generator().manual_seed(config["seed"]))
    best_state, best_val, losses = None, float("inf"), []
    started = time.perf_counter()
    for epoch in range(config["deep_learning_epochs"]):
        model.train(); batch_losses = []
        for xb, yb in loader:
            xb, yb = xb.to(device), yb.to(device)
            optimizer.zero_grad(); loss = loss_fn(model(xb), yb); loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); optimizer.step()
            batch_losses.append(float(loss.detach().cpu()))
        model.eval()
        with torch.no_grad():
            val_pred = model(torch.tensor(X[val_mask]).to(device)).cpu().numpy()
        val_loss = float(np.mean((val_pred - y_scaled[val_mask]) ** 2))
        losses.append({"epoch": epoch + 1, "train_mse_scaled": float(np.mean(batch_losses)), "validation_mse_scaled": val_loss})
        if val_loss < best_val:
            best_val = val_loss
            best_state = {k: v.detach().cpu().clone() for k, v in model.state_dict().items()}
    elapsed = time.perf_counter() - started
    model.load_state_dict(best_state); model.to(device); model.eval()
    with torch.no_grad():
        test_pred = model(torch.tensor(X[test_mask]).to(device)).cpu().numpy() * target_std + target_mean
    scale = float(np.mean(np.abs(np.diff(y[train_indices]))))
    lstm_metrics = regression_metrics(y[test_mask], test_pred, scale)
    persistence_metrics = regression_metrics(y[test_mask], persistence[test_mask], scale)
    result = {
        "target": "temperature_celsius", "horizon_days": 1, "model": "lstm_14day_sequence",
        "partition": "test", "n": int(test_mask.sum()), "train_seconds": elapsed,
        "epochs": config["deep_learning_epochs"], "parameters": sum(p.numel() for p in model.parameters()),
        "device": str(device), "sequence_days": 14, "features": columns,
        **lstm_metrics,
        "matched_persistence": persistence_metrics,
        "relative_rmse_improvement_vs_matched_persistence_percent": float(
            100 * (persistence_metrics["rmse"] - lstm_metrics["rmse"]) / persistence_metrics["rmse"]
        ),
    }
    models.mkdir(parents=True, exist_ok=True)
    torch.save({"state_dict": best_state, "feature_mean": mean, "feature_std": std,
                "target_mean": target_mean, "target_std": target_std, "metadata": result}, models / "temperature_lstm_h1.pt")
    loss_frame = pd.DataFrame(losses)
    loss_frame.to_csv(reports / "metrics/deep_learning_losses.csv", index=False)
    pd.DataFrame({"location_id": locations[test_mask], "target_date": dates[test_mask],
                  "target_value": y[test_mask], "prediction": test_pred,
                  "persistence": persistence[test_mask]}).to_csv(reports / "metrics/deep_learning_predictions.csv", index=False)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figure, axis = plt.subplots(figsize=(9, 4.8))
    axis.plot(loss_frame.epoch, loss_frame.train_mse_scaled, marker="o", label="Training")
    axis.plot(loss_frame.epoch, loss_frame.validation_mse_scaled, marker="o", label="Validation")
    axis.set(title="Compact LSTM Training History", xlabel="Epoch", ylabel="Scaled mean squared error",
             xticks=loss_frame.epoch)
    axis.legend(frameon=False)
    figure.tight_layout()
    figure.savefig(reports / "figures/lstm_training_validation_loss.png", dpi=180, facecolor="white")
    plt.close(figure)
    (reports / "metrics/deep_learning_metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result

