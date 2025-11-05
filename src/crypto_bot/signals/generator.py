"""Signal generation based on indicators and price action."""

from __future__ import annotations

from datetime import datetime, timezone

import pandas as pd

from ..utils.types import SignalAction, TradeSignal
from .risk_management import RiskParameters, compute_stop_loss_take_profit


def generate_signal(
    df: pd.DataFrame,
    *,
    risk_params: RiskParameters | None = None,
) -> TradeSignal:
    last = df.iloc[-1]
    action: SignalAction = "HOLD"
    rationale_parts: list[str] = []
    confidence = 0.5

    if last["rsi"] < 30 and last["macd"] > last["macd_signal"] and last["close"] > last["ema_20"]:
        action = "BUY"
        rationale_parts.append("RSI oversold, MACD bullish cross, price above EMA20")
        confidence += 0.25
    elif last["rsi"] > 70 and last["macd"] < last["macd_signal"] and last["close"] < last["ema_20"]:
        action = "SELL"
        rationale_parts.append("RSI overbought, MACD bearish cross, price below EMA20")
        confidence += 0.25
    else:
        rationale_parts.append("Indicators neutral")

    ema_trend = [last.get("ema_20"), last.get("ema_50"), last.get("ema_200")]
    if all(ema_trend):
        if ema_trend[0] > ema_trend[1] > ema_trend[2]:
            rationale_parts.append("EMA stack bullish")
            if action == "BUY":
                confidence += 0.15
        elif ema_trend[0] < ema_trend[1] < ema_trend[2]:
            rationale_parts.append("EMA stack bearish")
            if action == "SELL":
                confidence += 0.15

    stop_loss = take_profit = None
    if risk_params is not None:
        stop_loss, take_profit = compute_stop_loss_take_profit(last["close"], last.get("atr"), action)

    rationale = "; ".join(rationale_parts)
    confidence = min(confidence, 0.95)

    return TradeSignal(
        action=action,
        confidence=confidence,
        rationale=rationale,
        timestamp=datetime.now(timezone.utc),
        target_price=take_profit,
        stop_loss=stop_loss,
        take_profit=take_profit,
    )


__all__ = ["generate_signal"]
