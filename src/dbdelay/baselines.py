"""Baselines the model must beat. Usage: python -m dbdelay.baselines [test_start_date]"""
import sys

import numpy as np
from sklearn.metrics import average_precision_score, precision_score, recall_score

from dbdelay.db import load


def previous_stop_score(prev_departure_delay_min: np.ndarray) -> np.ndarray:
    """Score = the delay the train already had when leaving the previous stop."""
    return np.nan_to_num(prev_departure_delay_min.astype(float), nan=0.0)


def report(name: str, y: np.ndarray, score: np.ndarray, threshold: float = 6.0) -> None:
    pred = score >= threshold
    print(
        f"{name:28s} PR-AUC {average_precision_score(y, score):.3f}  "
        f"precision {precision_score(y, pred, zero_division=0):.3f}  recall {recall_score(y, pred):.3f}"
    )


def main(test_start: str) -> None:
    df = load().execute(
        "SELECT * FROM features WHERE arrival_planned_time >= ?", [test_start]
    ).df()
    y = df["is_late"].to_numpy()
    print(f"Test rows from {test_start}: {len(df):,}, late rate {y.mean():.1%}")
    report("Previous-stop delay", y, previous_stop_score(df["prev_departure_delay_min"].to_numpy()))
    report("Station 28-day average", y, df["station_avg_delay_28d"].fillna(0).to_numpy(), threshold=3.0)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "2025-09-01")
