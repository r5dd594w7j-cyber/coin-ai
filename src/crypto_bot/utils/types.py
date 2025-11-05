 """Typed models used across the crypto analysis bot."""

 from __future__ import annotations

 from dataclasses import dataclass, field
 from datetime import datetime
 from typing import Literal, Optional


 TrendDirection = Literal["bullish", "bearish", "sideways", "unknown"]
 SignalAction = Literal["BUY", "SELL", "HOLD"]


 @dataclass(slots=True)
 class Candle:
     """Represents a single OHLCV candle."""

     timestamp: datetime
     open: float
     high: float
     low: float
     close: float
     volume: float


 @dataclass(slots=True)
 class IndicatorSet:
     """Container for calculated indicators."""

     rsi: Optional[float] = None
     macd: Optional[float] = None
     macd_signal: Optional[float] = None
     macd_hist: Optional[float] = None
     ema: dict[int, float] = field(default_factory=dict)
     sma: dict[int, float] = field(default_factory=dict)
     bollinger_upper: Optional[float] = None
     bollinger_middle: Optional[float] = None
     bollinger_lower: Optional[float] = None
     stochastic_k: Optional[float] = None
     stochastic_d: Optional[float] = None
     stochastic_rsi_k: Optional[float] = None
     stochastic_rsi_d: Optional[float] = None
     vwap: Optional[float] = None
     adx: Optional[float] = None
     atr: Optional[float] = None
     fibonacci_levels: dict[str, float] = field(default_factory=dict)


 @dataclass(slots=True)
 class SupportResistance:
     """Support and resistance levels."""

     supports: list[float] = field(default_factory=list)
     resistances: list[float] = field(default_factory=list)


 @dataclass(slots=True)
 class PatternSignal:
     """Technical chart pattern detection result."""

     name: str
     detected: bool
     confidence: float
     target_price: Optional[float] = None
     notes: Optional[str] = None


 @dataclass(slots=True)
 class ForecastResult:
     """Short-term price forecast."""

     model: str
     horizon_minutes: int
     predicted_price: float
     lower_bound: float
     upper_bound: float
     generated_at: datetime


 @dataclass(slots=True)
 class SentimentSnapshot:
     """Aggregated sentiment data."""

     positive: float
     neutral: float
     negative: float
     sample_size: int
     sources: list[str] = field(default_factory=list)

     @property
     def positive_ratio(self) -> float:
         return (self.positive / max(self.sample_size, 1)) * 100


 @dataclass(slots=True)
 class PumpDumpSignal:
     """Pump and dump detection result."""

     signal: Literal["PUMP", "DUMP", "NONE"]
     probability: float
     reason: str


 @dataclass(slots=True)
 class TradeSignal:
     """Aggregated trading signal based on indicators and price action."""

     action: SignalAction
     confidence: float
     rationale: str
     timestamp: datetime
     target_price: Optional[float] = None
     stop_loss: Optional[float] = None
     take_profit: Optional[float] = None


 @dataclass(slots=True)
 class AnalysisSummary:
     """Comprehensive summary of analysis results."""

     asset: str
     timeframe: str
     timestamp: datetime
     trend: TrendDirection
     indicators: IndicatorSet
     support_resistance: SupportResistance
     patterns: list[PatternSignal]
     forecast: Optional[ForecastResult]
     sentiment: Optional[SentimentSnapshot]
     pump_dump: Optional[PumpDumpSignal]
     trade_signal: TradeSignal


 __all__ = [
     "TrendDirection",
     "SignalAction",
     "Candle",
     "IndicatorSet",
     "SupportResistance",
     "PatternSignal",
     "ForecastResult",
     "SentimentSnapshot",
     "PumpDumpSignal",
     "TradeSignal",
     "AnalysisSummary",
 ]
