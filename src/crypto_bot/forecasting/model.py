"""Machine learning forecasting modules."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd

from ..utils.types import ForecastResult

try:
    from prophet import Prophet
except Exception:  # noqa: BLE001
    Prophet = None

try:
    from sklearn.ensemble import RandomForestRegressor
except Exception:  # noqa: BLE001
    RandomForestRegressor = None

try:
    import torch
    from torch import nn
except Exception:  # noqa: BLE001
    torch = None
    nn = None


@dataclass(slots=True)
class ForecastConfig:
    horizon_minutes: int = 60
    model_storage_path: Path = Path("data/models")
    enable_prophet: bool = True
    enable_regression: bool = True
    enable_lstm: bool = False


class ForecastEngine:
    """Combines multiple forecasting techniques."""

    def __init__(self, config: ForecastConfig) -> None:
        self.config = config
        self.config.model_storage_path.mkdir(parents=True, exist_ok=True)
        self._prophet_model: Optional[Prophet] = None if Prophet else None
        self._regressor: Optional[RandomForestRegressor] = None
        self._lstm: Optional[nn.Module] = None

    def _train_prophet(self, df: pd.DataFrame) -> None:
        if not Prophet:
            return
        data = df.reset_index()[["timestamp", "close"]].rename(columns={"timestamp": "ds", "close": "y"})
        self._prophet_model = Prophet()
        self._prophet_model.fit(data)

    def _train_regressor(self, df: pd.DataFrame) -> None:
        if not RandomForestRegressor:
            return
        features = self._build_features(df)
        target = df["close"].shift(-1).dropna()
        features = features.iloc[:-1]
        model = RandomForestRegressor(n_estimators=200, random_state=42)
        model.fit(features, target)
        self._regressor = model

    def _build_features(self, df: pd.DataFrame) -> pd.DataFrame:
        features = pd.DataFrame(index=df.index)
        features["close"] = df["close"]
        features["returns"] = df["close"].pct_change().fillna(0)
        features["volume"] = df["volume"].pct_change().fillna(0)
        for col in [c for c in df.columns if c.startswith("ema_") or c.startswith("sma_")]:
            features[col] = df[col]
        features.fillna(method="ffill", inplace=True)
        features.fillna(method="bfill", inplace=True)
        return features

    def train(self, df: pd.DataFrame) -> None:
        if self.config.enable_prophet:
            self._train_prophet(df)
        if self.config.enable_regression:
            self._train_regressor(df)
        # LSTM training omitted for brevity

    def predict(self, df: pd.DataFrame) -> ForecastResult | None:
        latest = df.iloc[-1]
        price = float(latest["close"])
        lower, upper = price * 0.97, price * 1.03
        predictions: list[float] = []

        if self._prophet_model and self.config.enable_prophet:
            future = self._prophet_model.make_future_dataframe(periods=self.config.horizon_minutes, freq="min")
            forecast = self._prophet_model.predict(future).tail(1)
            predictions.append(float(forecast["yhat"].iloc[0]))
            lower = float(forecast["yhat_lower"].iloc[0])
            upper = float(forecast["yhat_upper"].iloc[0])

        if self._regressor and self.config.enable_regression:
            features = self._build_features(df).iloc[[-1]]
            pred = float(self._regressor.predict(features)[0])
            predictions.append(pred)
            lower = min(lower, pred * 0.98)
            upper = max(upper, pred * 1.02)

        if not predictions:
            return None

        predicted_price = float(np.mean(predictions))

        return ForecastResult(
            model="ensemble",
            horizon_minutes=self.config.horizon_minutes,
            predicted_price=predicted_price,
            lower_bound=lower,
            upper_bound=upper,
            generated_at=datetime.now(timezone.utc),
        )


__all__ = ["ForecastEngine", "ForecastConfig"]
