"""Task scheduling for continuous operation."""

from __future__ import annotations

from apscheduler.schedulers.asyncio import AsyncIOScheduler

from ..config.settings import SchedulerSettings


class BotScheduler:
    def __init__(self, settings: SchedulerSettings) -> None:
        self.settings = settings
        self.scheduler = AsyncIOScheduler()

    def start(self) -> None:
        if not self.scheduler.running:
            self.scheduler.start()

    def shutdown(self) -> None:
        if self.scheduler.running:
            self.scheduler.shutdown()


__all__ = ["BotScheduler"]
