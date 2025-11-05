"""Notification channels for alerting."""

from __future__ import annotations

import smtplib
from email.message import EmailMessage

import requests

from ..config.settings import NotificationSettings
from ..logging_utils.logger import logger


class Notifier:
    def __init__(self, settings: NotificationSettings) -> None:
        self.settings = settings

    def notify(self, message: str) -> None:
        self._notify_telegram(message)
        self._notify_discord(message)
        self._notify_email(message)

    def _notify_telegram(self, message: str) -> None:
        if not self.settings.telegram_token or not self.settings.telegram_chat_id:
            return
        url = (
            f"https://api.telegram.org/bot{self.settings.telegram_token}/sendMessage"
            f"?chat_id={self.settings.telegram_chat_id}&text={message}"
        )
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
        except Exception as exc:  # noqa: BLE001
            logger.error("Telegram notification failed: %s", exc)

    def _notify_discord(self, message: str) -> None:
        if not self.settings.discord_webhook:
            return
        try:
            response = requests.post(self.settings.discord_webhook, json={"content": message}, timeout=10)
            response.raise_for_status()
        except Exception as exc:  # noqa: BLE001
            logger.error("Discord notification failed: %s", exc)

    def _notify_email(self, message: str) -> None:
        if not self.settings.email_sender or not self.settings.email_password:
            return
        email = EmailMessage()
        email["Subject"] = "Crypto Bot Alert"
        email["From"] = self.settings.email_sender
        email["To"] = self.settings.email_sender
        email.set_content(message)

        try:
            with smtplib.SMTP(self.settings.email_smtp_server, self.settings.email_smtp_port) as server:
                server.starttls()
                server.login(self.settings.email_sender, self.settings.email_password)
                server.send_message(email)
        except Exception as exc:  # noqa: BLE001
            logger.error("Email notification failed: %s", exc)


__all__ = ["Notifier"]
