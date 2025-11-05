"""Risk management utilities for trade suggestions."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(slots=True)
class RiskParameters:
    balance: float
    risk_per_trade: float = 0.01
    reward_multiplier: float = 3.0


def calculate_position_size(price: float, stop_loss: float, params: RiskParameters) -> float:
    risk_amount = params.balance * params.risk_per_trade
    risk_per_unit = abs(price - stop_loss)
    if risk_per_unit == 0:
        return 0.0
    quantity = risk_amount / risk_per_unit
    return max(quantity, 0.0)


def compute_stop_loss_take_profit(price: float, atr: float, direction: str) -> tuple[float | None, float | None]:
    if atr is None or atr == 0:
        return None, None

    if direction == "BUY":
        return price - 1.5 * atr, price + 3.0 * atr
    if direction == "SELL":
        return price + 1.5 * atr, price - 3.0 * atr
    return None, None


__all__ = ["RiskParameters", "calculate_position_size", "compute_stop_loss_take_profit"]
