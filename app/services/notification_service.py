"""Module 5: Notification Service (uses Observer pattern)."""

from __future__ import annotations

from typing import Any

from app.patterns.notification_observer import (
    EmailNotificationObserver,
    EventNotifier,
    InAppAuditObserver,
    NotificationEvent,
    SMSNotificationObserver,
)
from app.repositories import NotificationRepository


class NotificationService:
    def __init__(
        self,
        notification_repo: NotificationRepository,
        notifier: EventNotifier | None = None,
    ) -> None:
        self.notification_repo = notification_repo
        if notifier is not None:
            self.notifier = notifier
        else:
            self.notifier = EventNotifier()
            self.notifier.subscribe(EmailNotificationObserver())
            self.notifier.subscribe(SMSNotificationObserver())
            self.notifier.subscribe(InAppAuditObserver())

    def dispatch(
        self,
        user_id: int,
        user_email: str,
        event_title: str,
        message: str,
    ) -> list[dict[str, Any]]:
        event = NotificationEvent(
            user_id=user_id,
            user_email=user_email,
            event_title=event_title,
            message=message,
        )
        deliveries = self.notifier.notify(event)
        persisted = [
            self.notification_repo.create(user_id=user_id, channel=channel, message=summary)
            for channel, summary in deliveries
        ]
        return persisted

    def list_for_user(self, user_id: int) -> list[dict[str, Any]]:
        return self.notification_repo.list_by_user(user_id)

    def list_all(self) -> list[dict[str, Any]]:
        return self.notification_repo.list_all()
