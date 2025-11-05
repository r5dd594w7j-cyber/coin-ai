 """Technical indicator computations."""

 from __future__ import annotations

 import numpy as np
 import pandas as pd
 import pandas_ta as pta
 import ta


 EMA_WINDOWS = [20, 50, 100, 200]
 SMA_WINDOWS = [20, 50, 100, 200]


 def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
     """Compute a comprehensive set of indicators for a OHLCV dataframe."""

     indicators = df.copy()

     indicators["rsi"] = ta.momentum.RSIIndicator(close=indicators["close"], window=14).rsi()

     macd = ta.trend.MACD(close=indicators["close"], window_slow=26, window_fast=12, window_sign=9)
     indicators["macd"] = macd.macd()
     indicators["macd_signal"] = macd.macd_signal()
     indicators["macd_hist"] = macd.macd_diff()

     for window in EMA_WINDOWS:
         indicators[f"ema_{window}"] = ta.trend.EMAIndicator(close=indicators["close"], window=window).ema_indicator()

     for window in SMA_WINDOWS:
         indicators[f"sma_{window}"] = ta.trend.SMAIndicator(close=indicators["close"], window=window).sma_indicator()

     bb = ta.volatility.BollingerBands(close=indicators["close"], window=20, window_dev=2)
     indicators["bb_upper"] = bb.bollinger_hband()
     indicators["bb_middle"] = bb.bollinger_mavg()
     indicators["bb_lower"] = bb.bollinger_lband()

     stoch = ta.momentum.StochasticOscillator(
         high=indicators["high"],
         low=indicators["low"],
         close=indicators["close"],
         window=14,
     )
     indicators["stoch_k"] = stoch.stoch()
     indicators["stoch_d"] = stoch.stoch_signal()

     stoch_rsi = pta.stochrsi(indicators["close"], length=14)
     indicators["stoch_rsi_k"] = stoch_rsi["STOCHRSIk_14_14_3_3"]
     indicators["stoch_rsi_d"] = stoch_rsi["STOCHRSId_14_14_3_3"]

     indicators["vwap"] = pta.vwap(high=indicators["high"], low=indicators["low"], close=indicators["close"], volume=indicators["volume"])

     indicators["adx"] = ta.trend.ADXIndicator(
         high=indicators["high"], low=indicators["low"], close=indicators["close"], window=14
     ).adx()

     indicators["atr"] = ta.volatility.AverageTrueRange(
         high=indicators["high"], low=indicators["low"], close=indicators["close"], window=14
     ).average_true_range()

     return indicators


 def fibonacci_levels(df: pd.DataFrame, lookback: int = 250) -> dict[str, float]:
     """Calculate Fibonacci retracement levels for the lookback period."""

     recent = df.tail(lookback)
     high = recent["high"].max()
     low = recent["low"].min()

     levels = {
         "0.0": high,
         "0.236": high - 0.236 * (high - low),
         "0.382": high - 0.382 * (high - low),
         "0.5": high - 0.5 * (high - low),
         "0.618": high - 0.618 * (high - low),
         "0.786": high - 0.786 * (high - low),
         "1.0": low,
     }
     return levels


 def trend_direction(df: pd.DataFrame) -> str:
     """Determine trend direction based on EMA alignment and price action."""

     last = df.iloc[-1]
     ema20 = last.get("ema_20")
     ema50 = last.get("ema_50")
     ema200 = last.get("ema_200")

     if ema20 and ema50 and ema200:
         if ema20 > ema50 > ema200 and last["close"] > ema20:
             return "bullish"
         if ema20 < ema50 < ema200 and last["close"] < ema20:
             return "bearish"

     recent_changes = np.diff(df["close"].tail(10))
     if np.all(np.abs(recent_changes) < 0.002 * df["close"].iloc[-1]):
         return "sideways"

     return "unknown"


 __all__ = ["compute_indicators", "fibonacci_levels", "trend_direction", "EMA_WINDOWS", "SMA_WINDOWS"]
