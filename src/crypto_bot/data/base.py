 """Abstract interfaces for market data providers."""

 from __future__ import annotations

 from abc import ABC, abstractmethod
 from datetime import datetime
 from typing import Iterable, Protocol

 import pandas as pd


 class CandleDataProvider(Protocol):
     """Protocol for objects capable of providing candle data."""

     async def fetch_ohlcv(
         self,
         symbol: str,
         timeframe: str,
         since: datetime | None = None,
         limit: int | None = None,
     ) -> pd.DataFrame:
         ...

     async def stream_ohlcv(
         self,
         symbol: str,
         timeframe: str,
         *,
         limit: int = 100,
     ) -> Iterable[pd.DataFrame]:
         ...


 class ReconnectionPolicy(ABC):
     """Policies that determine reconnection behaviour for data streams."""

     @abstractmethod
     def get_delay(self, attempt: int) -> float:
         """Return how long to wait before the next reconnection attempt."""


 class ExponentialBackoff(ReconnectionPolicy):
     """Simple exponential backoff policy."""

     def __init__(self, base: float = 1.0, factor: float = 2.0, max_delay: float = 60.0) -> None:
         self.base = base
         self.factor = factor
         self.max_delay = max_delay

     def get_delay(self, attempt: int) -> float:
         delay = self.base * (self.factor ** max(attempt - 1, 0))
         return min(delay, self.max_delay)


 __all__ = ["CandleDataProvider", "ReconnectionPolicy", "ExponentialBackoff"]
