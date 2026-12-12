"""Unit tests isolating database, payment, and notification dependencies with mocks."""

from unittest.mock import MagicMock

import pytest

from app.models import (
    EventCreate,
    PaymentProviderType,
    PricingStrategyType,
    RegistrationCreate,
    TicketType,
    UserCreate,
    UserRole,
)
from app.patterns.payment_adapter import PaymentResult
from app.services.analytics_service import AnalyticsService
from app.services.event_service import EventService
from app.services.notification_service import NotificationService
from app.services.payment_service import PaymentService
from app.services.registration_service import RegistrationService
from app.services.user_service import UserService


def test_user_service_normalizes_email_and_rejects_duplicate() -> None:
    user_repo = MagicMock()
    user_repo.get_by_email.return_value = None
    user_repo.create.return_value = {"id": 1, "email": "alice@ruet.ac.bd", "role": "student"}

    service = UserService(user_repo)
    created = service.register_user(
        UserCreate(name="  Alice ", email="  Alice@RUET.AC.BD ", role=UserRole.STUDENT, student_id=" 2203010 ")
    )
    assert created["id"] == 1
    user_repo.create.assert_called_once_with(
        name="Alice", email="alice@ruet.ac.bd", role="student", student_id="2203010"
    )

    user_repo.get_by_email.return_value = {"id": 1, "email": "alice@ruet.ac.bd"}
    with pytest.raises(ValueError, match="already registered"):
        service.register_user(UserCreate(name="Alice", email="alice@ruet.ac.bd", role=UserRole.STUDENT))


def test_event_service_enforces_organizer_role_and_double_cancel_guard() -> None:
    event_repo = MagicMock()
    user_repo = MagicMock()
    reg_repo = MagicMock()

    user_repo.get_by_id.return_value = {"id": 2, "role": "student"}
    service = EventService(event_repo, user_repo, reg_repo)

    payload = EventCreate(
        title="Robotics Expo",
        description="Annual RUET robotics showcase",
        category="Robotics",
        venue="Auditorium",
        event_date="2026-12-28T10:00:00",
        capacity=100,
        base_price=150.0,
        organizer_id=2,
    )
    with pytest.raises(PermissionError, match="Only organizers or admins"):
        service.create_event(payload)

    event_repo.get_by_id.return_value = {"id": 5, "status": "cancelled"}
    with pytest.raises(ValueError, match="already cancelled"):
        service.cancel_event(5)


def test_payment_service_uses_mocked_adapter_and_persists_record() -> None:
    pay_repo = MagicMock()
    pay_repo.create.return_value = {"id": 10, "transaction_ref": "BKX-MOCK", "status": "succeeded"}

    fake_processor = MagicMock()
    fake_processor.charge.return_value = PaymentResult(
        provider="bkash",
        transaction_ref="BKX-MOCK",
        amount=250.0,
        currency="BDT",
        status="succeeded",
    )

    service = PaymentService(pay_repo, adapter_resolver=lambda _: fake_processor)
    record = service.process_payment(1, "bkash", 250.0, "student@ruet.ac.bd")

    assert record["transaction_ref"] == "BKX-MOCK"
    fake_processor.charge.assert_called_once_with(
        amount=250.0, currency="BDT", user_email="student@ruet.ac.bd"
    )
    pay_repo.create.assert_called_once()


def test_registration_service_confirmed_booking_with_all_dependencies_mocked() -> None:
    reg_repo = MagicMock()
    event_repo = MagicMock()
    user_repo = MagicMock()
    payment_service = MagicMock()
    notification_service = MagicMock()

    event_repo.get_by_id.return_value = {
        "id": 1,
        "title": "RUET CSE Fest",
        "capacity": 10,
        "base_price": 200.0,
        "status": "published",
    }
    user_repo.get_by_id.return_value = {"id": 2, "email": "mizanur@ruet.ac.bd"}
    reg_repo.count_confirmed_seats.return_value = 3
    reg_repo.create.return_value = {
        "id": 99,
        "event_id": 1,
        "user_id": 2,
        "ticket_code": "VIP-ABC12345",
        "ticket_type": "vip",
        "pricing_strategy": "early_bird",
        "quantity": 2,
        "final_price": 595.0,
        "status": "confirmed",
        "created_at": "2026-12-12T00:00:00Z",
    }
    payment_service.process_payment.return_value = {"transaction_ref": "ch_mock999"}

    service = RegistrationService(reg_repo, event_repo, user_repo, payment_service, notification_service)
    result = service.register(
        RegistrationCreate(
            event_id=1,
            user_id=2,
            ticket_type=TicketType.VIP,
            pricing_strategy=PricingStrategyType.EARLY_BIRD,
            quantity=2,
            payment_provider=PaymentProviderType.STRIPE,
        )
    )

    assert result["status"] == "confirmed"
    assert result["payment_ref"] == "ch_mock999"
    payment_service.process_payment.assert_called_once()
    notification_service.dispatch.assert_called_once()


def test_registration_service_waitlists_when_capacity_exceeded() -> None:
    reg_repo = MagicMock()
    event_repo = MagicMock()
    user_repo = MagicMock()
    payment_service = MagicMock()
    notification_service = MagicMock()

    event_repo.get_by_id.return_value = {
        "id": 1,
        "title": "AI Workshop",
        "capacity": 5,
        "base_price": 100.0,
        "status": "published",
    }
    user_repo.get_by_id.return_value = {"id": 3, "email": "student@ruet.ac.bd"}
    reg_repo.count_confirmed_seats.return_value = 4
    reg_repo.create.return_value = {
        "id": 100,
        "event_id": 1,
        "user_id": 3,
        "ticket_code": "STD-WAIT0001",
        "ticket_type": "standard",
        "pricing_strategy": "regular",
        "quantity": 2,
        "final_price": 200.0,
        "status": "waitlisted",
        "created_at": "2026-12-12T00:00:00Z",
    }

    service = RegistrationService(reg_repo, event_repo, user_repo, payment_service, notification_service)
    result = service.register(
        RegistrationCreate(event_id=1, user_id=3, quantity=2)
    )

    assert result["status"] == "waitlisted"
    assert result["payment_ref"] is None
    payment_service.process_payment.assert_not_called()
    notification_service.dispatch.assert_called_once()


def test_notification_service_and_analytics_service_with_mocks() -> None:
    notif_repo = MagicMock()
    notif_repo.create.side_effect = lambda user_id, channel, message: {
        "user_id": user_id,
        "channel": channel,
        "message": message,
    }
    notif_service = NotificationService(notif_repo)
    sent = notif_service.dispatch(1, "u@ruet.ac.bd", "Tech Talk", "Confirmed!")
    assert len(sent) == 3

    event_repo = MagicMock()
    user_repo = MagicMock()
    reg_repo = MagicMock()
    event_repo.list_all.return_value = [{"id": 1, "title": "Tech Talk", "capacity": 10}]
    user_repo.list_all.return_value = [{"id": 1}, {"id": 2}]
    reg_repo.list_all.return_value = [
        {"event_id": 1, "quantity": 4, "final_price": 800.0, "status": "confirmed"},
        {"event_id": 1, "quantity": 1, "final_price": 200.0, "status": "waitlisted"},
        {"event_id": 1, "quantity": 1, "final_price": 200.0, "status": "cancelled"},
    ]

    analytics = AnalyticsService(event_repo, user_repo, reg_repo).get_dashboard()
    assert analytics["total_events"] == 1
    assert analytics["total_users"] == 2
    assert analytics["total_revenue"] == 800.0
    assert analytics["events"][0]["occupancy_rate"] == 40.0
