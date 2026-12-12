"""Module 2: Event Management Service."""

from __future__ import annotations

from typing import Any

from app.models import EventCreate
from app.repositories import EventRepository, RegistrationRepository, UserRepository


class EventService:
    def __init__(
        self,
        event_repo: EventRepository,
        user_repo: UserRepository,
        registration_repo: RegistrationRepository,
    ) -> None:
        self.event_repo = event_repo
        self.user_repo = user_repo
        self.registration_repo = registration_repo

    def create_event(self, payload: EventCreate) -> dict[str, Any]:
        organizer = self.user_repo.get_by_id(payload.organizer_id)
        if not organizer:
            raise LookupError(f"Organizer {payload.organizer_id} not found.")
        if organizer["role"] not in ("organizer", "admin"):
            raise PermissionError("Only organizers or admins can publish campus events.")

        event = self.event_repo.create(
            title=payload.title,
            description=payload.description,
            category=payload.category,
            venue=payload.venue,
            event_date=payload.event_date,
            capacity=payload.capacity,
            base_price=payload.base_price,
            organizer_id=payload.organizer_id,
        )
        event["booked_seats"] = 0
        return event

    def get_event(self, event_id: int) -> dict[str, Any]:
        event = self.event_repo.get_by_id(event_id)
        if not event:
            raise LookupError(f"Event {event_id} not found.")
        event["booked_seats"] = self.registration_repo.count_confirmed_seats(event_id)
        return event

    def list_events(self, category: str | None = None) -> list[dict[str, Any]]:
        events = self.event_repo.list_all(category=category)
        for event in events:
            event["booked_seats"] = self.registration_repo.count_confirmed_seats(event["id"])
        return events

    def cancel_event(self, event_id: int) -> dict[str, Any]:
        event = self.event_repo.get_by_id(event_id)
        if not event:
            raise LookupError(f"Event {event_id} not found.")
        if event["status"] == "cancelled":
            raise ValueError(f"Event {event_id} is already cancelled.")
        updated = self.event_repo.update_status(event_id, "cancelled")
        assert updated is not None
        updated["booked_seats"] = self.registration_repo.count_confirmed_seats(event_id)
        return updated
