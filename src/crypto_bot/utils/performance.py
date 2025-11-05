"""Performance tracking utilities."""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from typing import Deque


@dataclass
class SignalOutcome:
    profit: float
    success: bool


class PerformanceTracker:
    def __init__(self, max_history: int = 100) -> None:
        self.history: Deque[SignalOutcome] = deque(maxlen=max_history)

    def record(self, profit: float) -> None:
        self.history.append(SignalOutcome(profit=profit, success=profit > 0))

    @property
    def success_rate(self) -> float:
        if not self.history:
            return 0.0
        successes = sum(outcome.success for outcome in self.history)
        return successes / len(self.history)

    @property
    def average_profit(self) -> float:
        if not self.history:
            return 0.0
        return sum(outcome.profit for outcome in self.history) / len(self.history)


__all__ = ["PerformanceTracker"]
