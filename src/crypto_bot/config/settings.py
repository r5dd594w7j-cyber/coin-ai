 """Configuration management for the crypto analysis bot."""

 from __future__ import annotations

 from functools import lru_cache
 from pathlib import Path
 from typing import List, Optional

 from pydantic import Field
 from pydantic_settings import BaseSettings, SettingsConfigDict


 class ExchangeCredentials(BaseSettings):
     """Credentials for exchange APIs."""

     api_key: Optional[str] = Field(default=None, repr=False)
     api_secret: Optional[str] = Field(default=None, repr=False)
     password: Optional[str] = Field(default=None, repr=False)
     model_config = SettingsConfigDict(extra="ignore")


 class NotificationSettings(BaseSettings):
     """Notification channel configuration."""

     telegram_token: Optional[str] = Field(default=None, repr=False)
     telegram_chat_id: Optional[str] = Field(default=None)
     discord_webhook: Optional[str] = Field(default=None, repr=False)
     email_sender: Optional[str] = Field(default=None)
     email_password: Optional[str] = Field(default=None, repr=False)
     email_smtp_server: str = "smtp.gmail.com"
     email_smtp_port: int = 587
     model_config = SettingsConfigDict(extra="ignore")


 class SentimentSettings(BaseSettings):
     """External data provider credentials for sentiment analysis."""

     twitter_bearer_token: Optional[str] = Field(default=None, repr=False)
     news_api_key: Optional[str] = Field(default=None, repr=False)
     reddit_client_id: Optional[str] = Field(default=None, repr=False)
     reddit_client_secret: Optional[str] = Field(default=None, repr=False)
     model_config = SettingsConfigDict(extra="ignore")


 class ModelSettings(BaseSettings):
     """Machine learning configuration for forecasting models."""

     model_type: str = Field(default="prophet")
     retrain_interval_minutes: int = Field(default=60)
     history_length: int = Field(default=2000)
     model_storage_path: Path = Field(default=Path("data/models"))
     enable_lstm: bool = True
     enable_prophet: bool = True
     enable_regression: bool = True
     model_config = SettingsConfigDict(extra="ignore")


 class SchedulerSettings(BaseSettings):
     """Scheduling configuration."""

     interval_seconds: int = 60
     sentiment_interval_minutes: int = 30
     report_interval_minutes: int = 240
     model_config = SettingsConfigDict(extra="ignore")


 class BotSettings(BaseSettings):
     """Top-level configuration for the bot."""

     environment: str = Field(default="development")
     default_exchange: str = Field(default="binance")
     trading_pairs: List[str] = Field(default_factory=lambda: ["BTC/USDT", "ETH/USDT"])
     timeframes: List[str] = Field(default_factory=lambda: ["1h", "4h", "1d"])
     max_candles: int = Field(default=2000)
     database_url: str = Field(default="sqlite+aiosqlite:///data/crypto_bot.db")
     log_level: str = Field(default="INFO")
     enable_fastapi: bool = True
     enable_cli: bool = True

     exchanges: dict[str, ExchangeCredentials] = Field(default_factory=dict)
     notifications: NotificationSettings = Field(default_factory=NotificationSettings)
     sentiment: SentimentSettings = Field(default_factory=SentimentSettings)
     models: ModelSettings = Field(default_factory=ModelSettings)
     scheduler: SchedulerSettings = Field(default_factory=SchedulerSettings)

     model_config = SettingsConfigDict(env_file=".env", env_nested_delimiter="__")


 @lru_cache(maxsize=1)
 def get_settings() -> BotSettings:
     """Return cached settings instance."""

     return BotSettings()


 __all__ = ["BotSettings", "get_settings"]
