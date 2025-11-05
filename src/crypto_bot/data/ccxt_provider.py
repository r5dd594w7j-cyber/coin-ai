 """CCXT-based data provider implementation."""

 from __future__ import annotations

 import asyncio
 from datetime import datetime, timezone
 from typing import Iterable

 import ccxt.async_support as ccxt_async
 import pandas as pd

 from ..config.settings import ExchangeCredentials
 from ..logging_utils.logger import logger
 from .base import CandleDataProvider, ExponentialBackoff


 class CCXTDataProvider(CandleDataProvider):
   """Fetches OHLCV data using CCXT."""

   def __init__(
       self,
       exchange_id: str,
       credentials: ExchangeCredentials | None = None,
       *,
       backoff: ExponentialBackoff | None = None,
   ) -> None:
       if not hasattr(ccxt_async, exchange_id):
           raise ValueError(f"Unsupported exchange: {exchange_id}")

       exchange_class = getattr(ccxt_async, exchange_id)
       kwargs = {
           "enableRateLimit": True,
           "timeout": 30000,
       }

       if credentials:
           cred_dict = {
               "apiKey": credentials.api_key,
               "secret": credentials.api_secret,
               "password": credentials.password,
           }
           kwargs.update({k: v for k, v in cred_dict.items() if v})

       self.exchange = exchange_class(kwargs)
       self.backoff = backoff or ExponentialBackoff()

   async def fetch_ohlcv(
       self,
       symbol: str,
       timeframe: str,
       since: datetime | None = None,
       limit: int | None = None,
   ) -> pd.DataFrame:
       since_ms = int(since.replace(tzinfo=timezone.utc).timestamp() * 1000) if since else None
       ohlcv = await self.exchange.fetch_ohlcv(symbol, timeframe, since=since_ms, limit=limit)
       df = pd.DataFrame(ohlcv, columns=["timestamp", "open", "high", "low", "close", "volume"])
       df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
       df.set_index("timestamp", inplace=True)
       df.sort_index(inplace=True)
       return df

   async def stream_ohlcv(
       self,
       symbol: str,
       timeframe: str,
       *,
       limit: int = 100,
   ) -> Iterable[pd.DataFrame]:
       attempt = 0
       while True:
           try:
               attempt += 1
               df = await self.fetch_ohlcv(symbol, timeframe, limit=limit)
               yield df
               attempt = 0
               delay = self.exchange.parse_timeframe(timeframe)
               await asyncio.sleep(max(delay, 1))
           except Exception as exc:  # noqa: BLE001
               delay = self.backoff.get_delay(attempt)
               logger.exception(
                   "Data stream error for %s %s: %s. Reconnecting in %.2fs",
                   symbol,
                   timeframe,
                   exc,
                   delay,
               )
               await asyncio.sleep(delay)

   async def close(self) -> None:
       await self.exchange.close()


 __all__ = ["CCXTDataProvider"]
