"""Command line interface for the bot."""

from __future__ import annotations

import asyncio
from typing import Optional

import typer

from ..app import CryptoAnalysisBot
from ..config.settings import get_settings

app = typer.Typer(name="crypto-bot")


@app.command()
def run(
    symbol: Optional[str] = typer.Option(None, help="Trading pair symbol, e.g. BTC/USDT"),
    timeframe: Optional[str] = typer.Option(None, help="Timeframe, e.g. 1h"),
) -> None:
    settings = get_settings()
    bot = CryptoAnalysisBot(settings)

    if symbol:
        settings.trading_pairs = [symbol]
    if timeframe:
        settings.timeframes = [timeframe]

    asyncio.run(bot.start())


@app.command()
def analyze(symbol: str, timeframe: str = "4h") -> None:
    settings = get_settings()
    bot = CryptoAnalysisBot(settings)
    result = asyncio.run(bot.single_run(symbol, timeframe))
    if result:
        typer.echo(
            f"Coin: {result.asset} | Zaman: {result.timeframe}\n"
            f"RSI: {result.indicators.rsi:.2f} | MACD: {'Pozitif' if result.indicators.macd > result.indicators.macd_signal else 'Negatif'} | "
            f"EMA50>{'EMA200' if result.indicators.ema.get(50, 0) > result.indicators.ema.get(200, 0) else 'EMA200 değil'} | "
            f"Trend: {result.trend}\n"
            f"Destek: {result.support_resistance.supports[:1]} | Direnç: {result.support_resistance.resistances[:1]} | "
            f"Fibo 0.618: {result.indicators.fibonacci_levels.get('0.618')}\n"
            f"Tahmini Aralık: {result.forecast.lower_bound if result.forecast else '---'} – {result.forecast.upper_bound if result.forecast else '---'}\n"
            f"Sonuç: {result.trade_signal.action} ({result.trade_signal.rationale})"
        )


def main() -> None:
    app()


if __name__ == "__main__":  # pragma: no cover
    main()
