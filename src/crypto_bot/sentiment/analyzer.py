"""Sentiment analysis from social and news sources."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

import numpy as np

from ..config.settings import SentimentSettings
from ..logging_utils.logger import logger
from ..utils.types import SentimentSnapshot

try:
    from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
except Exception:  # noqa: BLE001
    SentimentIntensityAnalyzer = None


@dataclass(slots=True)
class SentimentSourceResult:
    source: str
    positive: int
    neutral: int
    negative: int
    sample_size: int


class SentimentAnalyzer:
    def __init__(self, settings: SentimentSettings) -> None:
        self.settings = settings
        self._vader = SentimentIntensityAnalyzer() if SentimentIntensityAnalyzer else None

    def analyze_texts(self, texts: Iterable[str], source: str) -> SentimentSourceResult:
        pos = neu = neg = 0
        sample = 0
        for text in texts:
            sample += 1
            score = self._score_text(text)
            if score > 0.05:
                pos += 1
            elif score < -0.05:
                neg += 1
            else:
                neu += 1
        return SentimentSourceResult(source, pos, neu, neg, sample)

    def aggregate(self, symbol: str) -> SentimentSnapshot:
        sources: list[SentimentSourceResult] = []
        texts = self._fetch_social(symbol)
        if texts:
            sources.append(self.analyze_texts(texts, "social"))
        news = self._fetch_news(symbol)
        if news:
            sources.append(self.analyze_texts(news, "news"))

        if not sources:
            return SentimentSnapshot(positive=0, neutral=0, negative=0, sample_size=0, sources=[])

        positive = sum(item.positive for item in sources)
        neutral = sum(item.neutral for item in sources)
        negative = sum(item.negative for item in sources)
        sample_size = sum(item.sample_size for item in sources)
        return SentimentSnapshot(
            positive=positive,
            neutral=neutral,
            negative=negative,
            sample_size=sample_size,
            sources=[item.source for item in sources],
        )

    # Placeholder fetchers; integrate APIs as needed
    def _fetch_social(self, symbol: str) -> list[str]:
        logger.debug("Fetching social sentiment for %s", symbol)
        return []

    def _fetch_news(self, symbol: str) -> list[str]:
        logger.debug("Fetching news sentiment for %s", symbol)
        return []

    def _score_text(self, text: str) -> float:
        if self._vader:
            return float(self._vader.polarity_scores(text)["compound"])
        # fallback naive scoring
        positive_keywords = {"bull", "up", "gain", "moon", "rally"}
        negative_keywords = {"bear", "down", "loss", "dump", "crash"}
        tokens = text.lower().split()
        score = sum(token in positive_keywords for token in tokens) - sum(
            token in negative_keywords for token in tokens
        )
        return float(np.tanh(score))


__all__ = ["SentimentAnalyzer"]
