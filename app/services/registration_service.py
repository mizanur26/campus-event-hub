"""Module 3: Ticket Registration & Waitlist Service (Factory + Strategy + Adapter + Observer)."""

from __future__ import annotations

from typing import Any

from app.models import RegistrationCreate
from app.patterns.pricing_strategy import PricingContext
from app.patterns.ticket_factory import TicketFactory
from app.repositories import EventRepository, RegistrationRepository, UserRepository
from app.services.notification_service import NotificationService
from app.services.payment_service import PaymentService


class RegistrationService:
    def __init__(
        self,
        registration_repo: RegistrationRepository,
        event_repo: EventRepository,
        user_repo: UserRepository,
        payment_service: PaymentService,
        notification_service: NotificationService,
    ) -> None:
        self.registration_repo = registration_repo
        self.event_repo = event_repo
        self.user_repo = user_repo
        self.payment_service = payment_service
        self.notification_service = notification_service

    def register(self, payload: RegistrationCreate) -> dict[str, Any]:
        event = self.event_repo.get_by_id(payload.event_id)
        if not event:
            raise LookupError(f"Event {payload.event_id} not found.")
        if event["status"] != "published":
            raise ValueError("Cannot register for a cancelled event.")

        user = self.user_repo.get_by_id(payload.user_id)
        if not user:
            raise LookupError(f"User {payload.user_id} not found.")

        ticket_spec = TicketFactory.create_ticket(
            ticket_type=payload.ticket_type.value,
            base_price=float(event["base_price"]),
        )
        final_price = PricingContext.compute(
            strategy_name=payload.pricing_strategy.value,
            unit_price=ticket_spec.unit_price,
            quantity=payload.quantity,
        )

        confirmed_seats = self.registration_repo.count_confirmed_seats(event["id"])
        status = (
            "confirmed"
            if confirmed_seats + payload.quantity <= int(event["capacity"])
            else "waitlisted"
        )

        registration = self.registration_repo.create(
            event_id=event["id"],
            user_id=user["id"],
            ticket_code=ticket_spec.ticket_code,
            ticket_type=ticket_spec.ticket_type,
            pricing_strategy=payload.pricing_strategy.value,
            quantity=payload.quantity,
            final_price=final_price,
            status=status,
        )

        payment_ref: str | None = None
        if status == "confirmed":
            payment = self.payment_service.process_payment(
                registration_id=registration["id"],
                provider=payload.payment_provider.value,
                amount=final_price,
                user_email=user["email"],
            )
            payment_ref = payment["transaction_ref"]
            notice = (
                f"Confirmed {payload.quantity}x {ticket_spec.ticket_type.upper()} ticket(s) "
                f"({ticket_spec.ticket_code}) — Paid BDT {final_price:.2f} via {payload.payment_provider.value}."
            )
        else:
            notice = (
                f"Event is at capacity. You have been added to the WAITLIST "
                f"for {payload.quantity} seat(s) ({ticket_spec.ticket_code})."
            )

        self.notification_service.dispatch(
            user_id=user["id"],
            user_email=user["email"],
            event_title=event["title"],
            message=notice,
        )

        registration["perks"] = ticket_spec.perks
        registration["payment_ref"] = payment_ref
        return registration

    def cancel_registration(self, registration_id: int) -> dict[str, Any]:
        reg = self.registration_repo.get_by_id(registration_id)
        if not reg:
            raise LookupError(f"Registration {registration_id} not found.")
        if reg["status"] == "cancelled":
            raise ValueError("Registration is already cancelled.")

        updated = self.registration_repo.update_status(registration_id, "cancelled")
        assert updated is not None

        user = self.user_repo.get_by_id(reg["user_id"])
        event = self.event_repo.get_by_id(reg["event_id"])
        if user and event:
            self.notification_service.dispatch(
                user_id=user["id"],
                user_email=user["email"],
                event_title=event["title"],
                message=f"Registration {reg['ticket_code']} has been cancelled.",
            )
        updated["perks"] = []
        updated["payment_ref"] = None
        return updated

    def list_registrations(self, event_id: int | None = None) -> list[dict[str, Any]]:
        regs = (
            self.registration_repo.list_by_event(event_id)
            if event_id is not None
            else self.registration_repo.list_all()
        )
        for reg in regs:
            reg.setdefault("perks", [])
            reg.setdefault("payment_ref", None)
        return regs
