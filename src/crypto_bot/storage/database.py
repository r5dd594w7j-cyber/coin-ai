"""Database utilities using SQLAlchemy."""

from __future__ import annotations

from datetime import datetime

from sqlalchemy import JSON, Column, DateTime, Float, Integer, String, create_engine
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker


class Base(DeclarativeBase):
    pass


class SignalHistory(Base):
    __tablename__ = "signal_history"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    asset: Mapped[str] = mapped_column(String(32), index=True)
    timeframe: Mapped[str] = mapped_column(String(16), index=True)
    action: Mapped[str] = mapped_column(String(8))
    confidence: Mapped[float] = mapped_column(Float)
    rationale: Mapped[str] = mapped_column(String(512))
    target_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    stop_loss: Mapped[float | None] = mapped_column(Float, nullable=True)
    take_profit: Mapped[float | None] = mapped_column(Float, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    metadata_json: Mapped[dict | None] = mapped_column(JSON, nullable=True)


class PerformanceStats(Base):
    __tablename__ = "performance_stats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    asset: Mapped[str] = mapped_column(String(32), index=True)
    total_signals: Mapped[int] = mapped_column(Integer, default=0)
    successful_signals: Mapped[int] = mapped_column(Integer, default=0)
    average_return: Mapped[float] = mapped_column(Float, default=0.0)
    period: Mapped[str] = mapped_column(String(32), default="lifetime")
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


def create_session_factory(database_url: str) -> sessionmaker[AsyncSession]:
    engine = create_async_engine(database_url, echo=False, future=True)
    return sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


async def init_db(database_url: str) -> None:
    engine = create_async_engine(database_url, echo=False, future=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


__all__ = [
    "SignalHistory",
    "PerformanceStats",
    "create_session_factory",
    "init_db",
]
