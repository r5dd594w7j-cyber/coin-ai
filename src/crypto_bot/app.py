"""Core application orchestration for the crypto analysis bot."""

from __future__ import annotations

import asyncio
from collections import defaultdict
from dataclasses import asdict
from datetime import datetime, timezone
from typing import Dict, Optional

import pandas as pd

from .analysis.indicators import EMA_WINDOWS, compute_indicators, fibonacci_levels, trend_direction
from .analysis.patterns import detect_patterns
from .analysis.pump_dump import detect_pump_dump
from .analysis.support_resistance import identify_support_resistance
from .alerts.notifier import Notifier
from .config.settings import BotSettings, get_settings
from .data.ccxt_provider import CCXTDataProvider
from .forecasting.model import ForecastConfig, ForecastEngine
from .logging_utils.logger import configure_logging, logger
from .reporting.report_builder import ReportBuilder
from .scheduling.scheduler import BotScheduler
from .sentiment.analyzer import SentimentAnalyzer
from .signals.generator import RiskParameters, generate_signal
from .storage.database import SignalHistory, create_session_factory, init_db
from .utils.performance import PerformanceTracker
from .utils.types import AnalysisSummary, IndicatorSet, PatternSignal, PumpDumpSignal, SupportResistance


class CryptoAnalysisBot:
    """High-level orchestrator combining all subsystems."""

    def __init__(self, settings: Optional[BotSettings] = None) -> None:
        self.settings = settings or get_settings()
        configure_logging(self.settings.log_level)
        self.notifier = Notifier(self.settings.notifications)
        self.sentiment = SentimentAnalyzer(self.settings.sentiment)
        self.report_builder = ReportBuilder()
        self.scheduler = BotScheduler(self.settings.scheduler)
        self.performance = PerformanceTracker(max_history=200)
        self._providers: Dict[str, CCXTDataProvider] = {}
        self._forecasters: Dict[tuple[str, str], ForecastEngine] = {}
        self._last_prices: Dict[tuple[str, str], float] = {}
        self._last_rsi_state: Dict[tuple[str, str], str] = defaultdict(str)
        self._db_factory = create_session_factory(self.settings.database_url)

    async def start(self) -> None:
        """Start continuous analysis tasks."""

        logger.info("Starting Crypto Analysis Bot")
        await init_db(self.settings.database_url)

        tasks = []
        for symbol in self.settings.trading_pairs:
            for timeframe in self.settings.timeframes:
                tasks.append(asyncio.create_task(self._analysis_loop(symbol, timeframe)))

        self.scheduler.start()

        await asyncio.gather(*tasks)

    async def _analysis_loop(self, symbol: str, timeframe: str) -> None:
        interval = self.settings.scheduler.interval_seconds
        while True:
            try:
                summary = await self.single_run(symbol, timeframe)
                if summary:
                    formatted = self.format_summary(summary)
                    logger.info("%s", formatted)
            except Exception as exc:  # noqa: BLE001
                logger.exception("Analysis failed for %s %s: %s", symbol, timeframe, exc)
            await asyncio.sleep(interval)

    async def single_run(self, symbol: str, timeframe: str) -> AnalysisSummary | None:
        logger.debug("Running analysis for %s %s", symbol, timeframe)
        df = await self._fetch_candles(symbol, timeframe)
        if df is None or df.empty:
            logger.warning("No candle data for %s %s", symbol, timeframe)
            return None

        enriched = compute_indicators(df)
        enriched.dropna(inplace=True)
        if enriched.empty:
            return None

        fib_levels = fibonacci_levels(enriched)
        supports, resistances = identify_support_resistance(enriched)
        patterns_raw = detect_patterns(enriched)
        pump_signal, pump_prob, pump_reason = detect_pump_dump(enriched)

        forecast_engine = self._get_forecast_engine(symbol, timeframe)
        forecast_engine.train(enriched)
        forecast = forecast_engine.predict(enriched)

        sentiment = self.sentiment.aggregate(symbol.replace("/", ""))
        trade_signal = generate_signal(enriched, risk_params=RiskParameters(balance=10000))

        indicator_set = IndicatorSet(
            rsi=float(enriched["rsi"].iloc[-1]),
            macd=float(enriched["macd"].iloc[-1]),
            macd_signal=float(enriched["macd_signal"].iloc[-1]),
            macd_hist=float(enriched["macd_hist"].iloc[-1]),
            ema={window: float(enriched[f"ema_{window}"].iloc[-1]) for window in EMA_WINDOWS},
            sma={window: float(enriched.get(f"sma_{window}", pd.Series([0])).iloc[-1]) for window in EMA_WINDOWS},
            bollinger_upper=float(enriched["bb_upper"].iloc[-1]),
            bollinger_middle=float(enriched["bb_middle"].iloc[-1]),
            bollinger_lower=float(enriched["bb_lower"].iloc[-1]),
            stochastic_k=float(enriched["stoch_k"].iloc[-1]),
            stochastic_d=float(enriched["stoch_d"].iloc[-1]),
            stochastic_rsi_k=float(enriched["stoch_rsi_k"].iloc[-1]),
            stochastic_rsi_d=float(enriched["stoch_rsi_d"].iloc[-1]),
            vwap=float(enriched["vwap"].iloc[-1]),
            adx=float(enriched["adx"].iloc[-1]),
            atr=float(enriched["atr"].iloc[-1]),
            fibonacci_levels=fib_levels,
        )

        pattern_signals = [
            PatternSignal(name=name, detected=det, confidence=conf, target_price=target, notes=desc)
            for name, det, conf, target, desc in patterns_raw
        ]

        pump_dump = PumpDumpSignal(signal=pump_signal, probability=pump_prob, reason=pump_reason)

        summary = AnalysisSummary(
            asset=symbol,
            timeframe=timeframe,
            timestamp=datetime.now(timezone.utc),
            trend=trend_direction(enriched),
            indicators=indicator_set,
            support_resistance=SupportResistance(supports=supports, resistances=resistances),
            patterns=pattern_signals,
            forecast=forecast,
            sentiment=sentiment if sentiment.sample_size > 0 else None,
            pump_dump=pump_dump,
            trade_signal=trade_signal,
        )

        await self._persist_results(summary)
        self._evaluate_alerts(enriched, summary)
        self._generate_reports(summary, enriched)

        return summary

    async def _fetch_candles(self, symbol: str, timeframe: str) -> pd.DataFrame | None:
        provider = await self._get_provider(self.settings.default_exchange)
        since = None
        df = await provider.fetch_ohlcv(symbol, timeframe, since=since, limit=self.settings.max_candles)
        return df

    async def _get_provider(self, exchange_id: str) -> CCXTDataProvider:
        if exchange_id not in self._providers:
            credentials = self.settings.exchanges.get(exchange_id)
            self._providers[exchange_id] = CCXTDataProvider(exchange_id, credentials)
        return self._providers[exchange_id]

    def _get_forecast_engine(self, symbol: str, timeframe: str) -> ForecastEngine:
        key = (symbol, timeframe)
        if key not in self._forecasters:
            config = ForecastConfig(
                horizon_minutes=self.settings.models.retrain_interval_minutes,
                model_storage_path=self.settings.models.model_storage_path,
                enable_prophet=self.settings.models.enable_prophet,
                enable_regression=self.settings.models.enable_regression,
                enable_lstm=self.settings.models.enable_lstm,
            )
            self._forecasters[key] = ForecastEngine(config)
        return self._forecasters[key]

    async def _persist_results(self, summary: AnalysisSummary) -> None:
        async with self._db_factory() as session:
            history = SignalHistory(
                asset=summary.asset,
                timeframe=summary.timeframe,
                action=summary.trade_signal.action,
                confidence=summary.trade_signal.confidence,
                rationale=summary.trade_signal.rationale,
                target_price=summary.trade_signal.take_profit,
                stop_loss=summary.trade_signal.stop_loss,
                take_profit=summary.trade_signal.take_profit,
                metadata_json={
                    "trend": summary.trend,
                    "indicators": {
                        "rsi": summary.indicators.rsi,
                        "macd": summary.indicators.macd,
                    },
                    "pump_dump": asdict(summary.pump_dump) if summary.pump_dump else None,
                },
            )
            session.add(history)
            await session.commit()

    def _evaluate_alerts(self, df: pd.DataFrame, summary: AnalysisSummary) -> None:
        last_price = float(df["close"].iloc[-1])
        key = (summary.asset, summary.timeframe)
        previous_price = self._last_prices.get(key)
        if previous_price:
            move = (last_price - previous_price) / previous_price
            if abs(move) >= 0.05:
                direction = "yukarı" if move > 0 else "aşağı"
                message = (
                    f"{summary.asset} fiyatı % {abs(move)*100:.2f} {direction} hareket etti. "
                    f"Güncel fiyat: {last_price:.2f}"
                )
                self.notifier.notify(message)
        self._last_prices[key] = last_price

        rsi_value = summary.indicators.rsi
        if rsi_value is not None:
            state = "low" if rsi_value < 30 else "high" if rsi_value > 70 else "mid"
            if state != self._last_rsi_state[key] and state in {"low", "high"}:
                self.notifier.notify(
                    f"{summary.asset} RSI {rsi_value:.2f} seviyesinde ({'aşırı satım' if state == 'low' else 'aşırı alım'})."
                )
            self._last_rsi_state[key] = state

        ema20 = summary.indicators.ema.get(20)
        ema50 = summary.indicators.ema.get(50)
        if ema20 and ema50 and len(df) >= 2:
            prev_ema20 = df["ema_20"].iloc[-2]
            prev_ema50 = df["ema_50"].iloc[-2]
            crossed_up = ema20 > ema50 and prev_ema20 <= prev_ema50
            crossed_down = ema20 < ema50 and prev_ema20 >= prev_ema50
            if crossed_up:
                self.notifier.notify(f"{summary.asset} EMA20, EMA50 üzerine çıktı. Potansiyel yükseliş sinyali.")
            elif crossed_down:
                self.notifier.notify(f"{summary.asset} EMA20, EMA50 altına düştü. Potansiyel düşüş sinyali.")

    def _generate_reports(self, summary: AnalysisSummary, df: pd.DataFrame) -> None:
        html_path = self.report_builder.build_html(summary, df)
        pdf_path = self.report_builder.build_pdf(html_path)
        logger.debug("Report generated at %s%s", html_path, f" and {pdf_path}" if pdf_path else "")

    @staticmethod
    def format_summary(summary: AnalysisSummary) -> str:
        fibo = summary.indicators.fibonacci_levels.get("0.618") if summary.indicators.fibonacci_levels else None
        forecast_range = (
            f"{summary.forecast.lower_bound:.2f} – {summary.forecast.upper_bound:.2f}"
            if summary.forecast
            else "---"
        )
        macd_state = "Pozitif" if summary.indicators.macd >= summary.indicators.macd_signal else "Negatif"
        ema_condition = (
            "EMA50>EMA200"
            if summary.indicators.ema.get(50, 0) > summary.indicators.ema.get(200, 0)
            else "EMA50<=EMA200"
        )
        support = f"{summary.support_resistance.supports[0]:.2f}" if summary.support_resistance.supports else "---"
        resistance = (
            f"{summary.support_resistance.resistances[0]:.2f}" if summary.support_resistance.resistances else "---"
        )
        return (
            f"Coin: {summary.asset} | Zaman: {summary.timeframe} | "
            f"RSI: {summary.indicators.rsi:.2f} | MACD: {macd_state} | {ema_condition} | Trend: {summary.trend}\n"
            f"Destek: {support} | Direnç: {resistance} | Fibo 0.618: {fibo if fibo else '---'}\n"
            f"Tahmini Aralık: {forecast_range}\n"
            f"Sonuç: {summary.trade_signal.action} ({summary.trade_signal.rationale})"
        )


__all__ = ["CryptoAnalysisBot"]
