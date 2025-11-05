"""Utilities to detect potential pump and dump events."""

from __future__ import annotations

import numpy as np
import pandas as pd


def detect_pump_dump(df: pd.DataFrame, window: int = 50) -> tuple[str, float, str]:
    """Detect rapid price and volume changes indicating pump or dump."""

    if len(df) < window + 1:
        return "NONE", 0.0, "Insufficient data"

    recent = df.tail(window)
    returns = recent["close"].pct_change().dropna()
    volume_change = recent["volume"].pct_change().dropna()

    price_spike = returns.mean() / (returns.std() + 1e-9)
    volume_spike = volume_change.mean() / (volume_change.std() + 1e-9)

    score = (abs(price_spike) + abs(volume_spike)) / 2

    if price_spike > 2 and volume_spike > 2:
        return "PUMP", min(score / 5, 1.0), "Price and volume spike detected"
    if price_spike < -2 and volume_spike > 2:
        return "DUMP", min(abs(score) / 5, 1.0), "Price drop with volume spike"

    return "NONE", min(abs(score) / 5, 1.0), "No significant anomaly"


__all__ = ["detect_pump_dump"]
