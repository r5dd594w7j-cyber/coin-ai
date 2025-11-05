"""Pattern detection for classical technical analysis formations."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import numpy as np
import pandas as pd


@dataclass(slots=True)
class PatternDefinition:
    name: str
    detector: Callable[[pd.DataFrame], tuple[bool, float, float | None]]
    description: str


def _detect_triangle(df: pd.DataFrame) -> tuple[bool, float, float | None]:
    closes = df["close"].tail(120).values
    highs = df["high"].tail(120).values
    lows = df["low"].tail(120).values

    if len(highs) < 10 or len(lows) < 10:
        return False, 0.0, None

    upper_line = np.polyfit(range(len(highs)), highs, 1)
    lower_line = np.polyfit(range(len(lows)), lows, 1)

    slope_diff = abs(upper_line[0] - lower_line[0])
    narrowing = highs.max() - lows.min()
    last_range = highs[-1] - lows[-1]

    if narrowing > 0 and last_range / narrowing < 0.3 and slope_diff < 0.5:
        breakout_target = closes[-1] + (narrowing * 0.75)
        return True, 0.65, breakout_target
    return False, 0.0, None


def _detect_flag(df: pd.DataFrame) -> tuple[bool, float, float | None]:
    closes = df["close"].tail(80).values
    returns = np.diff(closes) / closes[:-1]
    if len(returns) < 40:
        return False, 0.0, None

    impulse = np.mean(returns[-40:-20])
    consolidation = np.mean(np.abs(returns[-20:]))

    if impulse > 0.01 and consolidation < 0.005:
        target = closes[-1] + impulse * len(closes)
        return True, 0.6, target
    if impulse < -0.01 and consolidation < 0.005:
        target = closes[-1] + impulse * len(closes)
        return True, 0.6, target
    return False, 0.0, None


def _detect_double_top(df: pd.DataFrame) -> tuple[bool, float, float | None]:
    highs = df["high"].tail(200)
    if highs.empty:
        return False, 0.0, None
    max_idx = highs.idxmax()
    recent_highs = highs.loc[max_idx:].nlargest(2)
    if len(recent_highs) < 2:
        return False, 0.0, None

    diff = abs(recent_highs.iloc[0] - recent_highs.iloc[1]) / recent_highs.iloc[0]
    neckline = df["low"].loc[max_idx:].min()
    if diff < 0.005:
        target = neckline - (recent_highs.mean() - neckline)
        return True, 0.55, float(target)
    return False, 0.0, None


def _detect_double_bottom(df: pd.DataFrame) -> tuple[bool, float, float | None]:
    lows = df["low"].tail(200)
    if lows.empty:
        return False, 0.0, None
    min_idx = lows.idxmin()
    recent_lows = lows.loc[min_idx:].nsmallest(2)
    if len(recent_lows) < 2:
        return False, 0.0, None

    diff = abs(recent_lows.iloc[0] - recent_lows.iloc[1]) / recent_lows.iloc[0]
    neckline = df["high"].loc[min_idx:].max()
    if diff < 0.005:
        target = neckline + (neckline - recent_lows.mean())
        return True, 0.55, float(target)
    return False, 0.0, None


def _detect_head_shoulders(df: pd.DataFrame) -> tuple[bool, float, float | None]:
    closes = df["close"].tail(200)
    if len(closes) < 30:
        return False, 0.0, None
    peaks = closes.rolling(5).max()
    shoulders = peaks.nlargest(3)
    if len(shoulders) < 3:
        return False, 0.0, None

    sorted_peaks = shoulders.sort_values(ascending=False)
    head = sorted_peaks.iloc[0]
    shoulder_level = sorted_peaks.iloc[1:3].mean()

    if (head - shoulder_level) / shoulder_level > 0.03:
        neckline = closes.min()
        target = neckline - (head - neckline)
        return True, 0.5, float(target)
    return False, 0.0, None


def detect_patterns(df: pd.DataFrame) -> list[tuple[str, bool, float, float | None, str]]:
    """Run all pattern detectors and return results."""

    patterns = [
        PatternDefinition("Triangle", _detect_triangle, "Symmetrical triangle breakout potential"),
        PatternDefinition("Flag", _detect_flag, "Continuation flag pattern"),
        PatternDefinition("Double Top", _detect_double_top, "Reversal double top pattern"),
        PatternDefinition("Double Bottom", _detect_double_bottom, "Reversal double bottom pattern"),
        PatternDefinition("Head and Shoulders", _detect_head_shoulders, "Classic H&S pattern"),
    ]

    results: list[tuple[str, bool, float, float | None, str]] = []
    for definition in patterns:
        try:
            detected, confidence, target = definition.detector(df)
        except Exception:  # noqa: BLE001
            detected, confidence, target = False, 0.0, None
        results.append((definition.name, detected, confidence, target, definition.description))

    return results


__all__ = ["detect_patterns"]
