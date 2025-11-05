"""FastAPI application exposing analysis endpoints."""

from __future__ import annotations

import asyncio
from datetime import datetime

from fastapi import Depends, FastAPI, HTTPException

from ..app import CryptoAnalysisBot
from ..config.settings import BotSettings, get_settings
from ..utils.types import AnalysisSummary

app = FastAPI(title="Crypto Analysis Bot")


async def get_bot(settings: BotSettings = Depends(get_settings)) -> CryptoAnalysisBot:
    return CryptoAnalysisBot(settings)


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "timestamp": datetime.utcnow().isoformat()}


@app.get("/analyze", response_model=dict)
async def analyze(symbol: str, timeframe: str = "4h", bot: CryptoAnalysisBot = Depends(get_bot)) -> dict:
    summary = await bot.single_run(symbol, timeframe)
    if summary is None:
        raise HTTPException(status_code=404, detail="Analysis failed")
    return _serialize_summary(summary)


def _serialize_summary(summary: AnalysisSummary) -> dict:
    return {
        "asset": summary.asset,
        "timeframe": summary.timeframe,
        "timestamp": summary.timestamp.isoformat(),
        "trend": summary.trend,
        "indicators": {
            "rsi": summary.indicators.rsi,
            "macd": summary.indicators.macd,
            "macd_signal": summary.indicators.macd_signal,
            "ema": summary.indicators.ema,
            "fibonacci": summary.indicators.fibonacci_levels,
        },
        "support_resistance": {
            "supports": summary.support_resistance.supports,
            "resistances": summary.support_resistance.resistances,
        },
        "patterns": [
            {
                "name": pattern.name,
                "detected": pattern.detected,
                "confidence": pattern.confidence,
                "target_price": pattern.target_price,
            }
            for pattern in summary.patterns
        ],
        "forecast": {
            "model": summary.forecast.model,
            "predicted_price": summary.forecast.predicted_price,
            "lower_bound": summary.forecast.lower_bound,
            "upper_bound": summary.forecast.upper_bound,
        }
        if summary.forecast
        else None,
        "sentiment": {
            "positive": summary.sentiment.positive,
            "neutral": summary.sentiment.neutral,
            "negative": summary.sentiment.negative,
            "positive_ratio": summary.sentiment.positive_ratio,
        }
        if summary.sentiment
        else None,
        "pump_dump": {
            "signal": summary.pump_dump.signal,
            "probability": summary.pump_dump.probability,
            "reason": summary.pump_dump.reason,
        }
        if summary.pump_dump
        else None,
        "trade_signal": {
            "action": summary.trade_signal.action,
            "confidence": summary.trade_signal.confidence,
            "rationale": summary.trade_signal.rationale,
            "stop_loss": summary.trade_signal.stop_loss,
            "take_profit": summary.trade_signal.take_profit,
        },
    }


__all__ = ["app"]
