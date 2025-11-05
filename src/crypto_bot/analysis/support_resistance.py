"""Support and resistance detection utilities."""

from __future__ import annotations

import numpy as np
import pandas as pd


def identify_support_resistance(df: pd.DataFrame, window: int = 20) -> tuple[list[float], list[float]]:
    """Return support and resistance levels using rolling extremas and clustering."""

    highs = df["high"].rolling(window, center=True).max()
    lows = df["low"].rolling(window, center=True).min()

    resistance_candidates = highs[highs.shift(1) < highs][highs.shift(-1) < highs]
    support_candidates = lows[lows.shift(1) > lows][lows.shift(-1) > lows]

    resistances = _cluster_levels(resistance_candidates.dropna().values)
    supports = _cluster_levels(support_candidates.dropna().values)

    return supports, resistances


def _cluster_levels(levels: np.ndarray, tolerance: float = 0.003) -> list[float]:
    if levels.size == 0:
        return []

    sorted_levels = np.sort(levels)
    clusters = [[sorted_levels[0]]]

    for price in sorted_levels[1:]:
        if abs(price - clusters[-1][-1]) / clusters[-1][-1] <= tolerance:
            clusters[-1].append(price)
        else:
            clusters.append([price])

    return [float(np.mean(cluster)) for cluster in clusters]


__all__ = ["identify_support_resistance"]
