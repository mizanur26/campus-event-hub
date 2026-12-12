"""Behavioral Pattern: Observer for decoupled event & registration notifications."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class NotificationEvent:
    user_id: int
    user_email: str
    event_title: str
    message: str


class NotificationObserver(ABC):
    """Observer interface notified whenever a domain event occurs."""

    @property
    @abstractmethod
    def channel(self) -> str:
        """Delivery channel identifier (e.g., email, sms, in_app)."""

    @abstractmethod
    def update(self, event: NotificationEvent) -> str:
        """Handle the notification event and return a delivery summary."""


class EmailNotificationObserver(NotificationObserver):
    def __init__(self, sender: Callable[[str, str, str], None] | None = None) -> None:
        self._sender = sender

    @property
    def channel(self) -> str:
        return "email"

    def update(self, event: NotificationEvent) -> str:
        body = f"[Email -> {event.user_email}] {event.event_title}: {event.message}"
        if self._sender:
            self._sender(event.user_email, event.event_title, event.message)
        return body


class SMSNotificationObserver(NotificationObserver):
    def __init__(self, gateway: Callable[[int, str], None] | None = None) -> None:
        self._gateway = gateway

    @property
    def channel(self) -> str:
        return "sms"

    def update(self, event: NotificationEvent) -> str:
        body = f"[SMS -> user#{event.user_id}] {event.event_title}: {event.message}"
        if self._gateway:
            self._gateway(event.user_id, event.message)
        return body


class InAppAuditObserver(NotificationObserver):
    @property
    def channel(self) -> str:
        return "in_app"

    def update(self, event: NotificationEvent) -> str:
        return f"[In-App] {event.event_title}: {event.message}"


class EventNotifier:
    """Subject that manages subscribed NotificationObservers and dispatches events."""

    def __init__(self) -> None:
        self._observers: list[NotificationObserver] = []

    def subscribe(self, observer: NotificationObserver) -> None:
        if observer not in self._observers:
            self._observers.append(observer)

    def unsubscribe(self, observer: NotificationObserver) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event: NotificationEvent) -> list[tuple[str, str]]:
        deliveries: list[tuple[str, str]] = []
        for observer in self._observers:
            summary = observer.update(event)
            deliveries.append((observer.channel, summary))
        return deliveries
