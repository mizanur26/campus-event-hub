"""TDD unit and mock tests for the 4 GoF design patterns."""

from unittest.mock import MagicMock

import pytest

from app.patterns.notification_observer import (
    EmailNotificationObserver,
    EventNotifier,
    InAppAuditObserver,
    NotificationEvent,
    SMSNotificationObserver,
)
from app.patterns.payment_adapter import (
    BkashPaymentAdapter,
    StripePaymentAdapter,
    get_payment_adapter,
)
from app.patterns.pricing_strategy import PricingContext
from app.patterns.ticket_factory import TicketFactory


def test_ticket_factory_creates_standard_vip_and_student_tickets() -> None:
    std = TicketFactory.create_ticket("standard", 200.0)
    vip = TicketFactory.create_ticket("vip", 200.0)
    stu = TicketFactory.create_ticket("student", 200.0)

    assert std.ticket_code.startswith("STD-")
    assert std.unit_price == 200.0

    assert vip.ticket_code.startswith("VIP-")
    assert vip.unit_price == 350.0
    assert "Front-row reserved seating" in vip.perks

    assert stu.ticket_code.startswith("STU-")
    assert stu.unit_price == 170.0


def test_ticket_factory_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError, match="Unsupported ticket type"):
        TicketFactory.create_ticket("backstage", 100.0)
    with pytest.raises(ValueError, match="Base price cannot be negative"):
        TicketFactory.create_ticket("standard", -50.0)


def test_pricing_strategies_calculate_expected_totals() -> None:
    assert PricingContext.compute("regular", 100.0, 2) == 200.0
    assert PricingContext.compute("early_bird", 100.0, 2) == 170.0
    assert PricingContext.compute("student", 100.0, 2) == 150.0
    assert PricingContext.compute("student", 400.0, 10) == 3500.0  # Capped at BDT 500 discount
    assert PricingContext.compute("group", 100.0, 4) == 400.0
    assert PricingContext.compute("group", 100.0, 5) == 375.0


def test_pricing_context_rejects_invalid_strategy_or_values() -> None:
    with pytest.raises(ValueError, match="Unknown pricing strategy"):
        PricingContext.compute("flash_sale", 100.0, 1)
    with pytest.raises(ValueError, match="Unit price"):
        PricingContext.compute("regular", -10.0, 1)
    with pytest.raises(ValueError, match="quantity"):
        PricingContext.compute("regular", 100.0, 0)


def test_payment_adapters_isolate_external_sdks_with_mocks() -> None:
    stripe_client = MagicMock()
    stripe_client.create_charge.return_value = {"id": "ch_mock123", "paid": True}
    stripe_adapter = StripePaymentAdapter(client=stripe_client)

    res_stripe = stripe_adapter.charge(250.50, "BDT", "student@ruet.ac.bd")
    assert res_stripe.provider == "stripe"
    assert res_stripe.transaction_ref == "ch_mock123"
    assert res_stripe.status == "succeeded"
    stripe_client.create_charge.assert_called_once_with(
        amount_cents=25050, currency_code="BDT", receipt_email="student@ruet.ac.bd"
    )

    bkash_client = MagicMock()
    bkash_client.execute_payment.return_value = {
        "trxID": "BKXMOCK99",
        "transactionStatus": "Completed",
    }
    bkash_adapter = BkashPaymentAdapter(client=bkash_client)

    res_bkash = bkash_adapter.charge(150.0, "BDT", "student@ruet.ac.bd")
    assert res_bkash.provider == "bkash"
    assert res_bkash.transaction_ref == "BKXMOCK99"
    assert res_bkash.status == "succeeded"
    bkash_client.execute_payment.assert_called_once_with(
        amount_str="150.00", payer_reference="student@ruet.ac.bd"
    )


def test_get_payment_adapter_factory_helper() -> None:
    assert isinstance(get_payment_adapter("stripe"), StripePaymentAdapter)
    assert isinstance(get_payment_adapter("bkash"), BkashPaymentAdapter)
    with pytest.raises(ValueError, match="Unsupported payment provider"):
        get_payment_adapter("crypto")


def test_event_notifier_dispatches_to_subscribed_observers_with_mocks() -> None:
    mock_email_sender = MagicMock()
    mock_sms_gateway = MagicMock()

    email_obs = EmailNotificationObserver(sender=mock_email_sender)
    sms_obs = SMSNotificationObserver(gateway=mock_sms_gateway)
    audit_obs = InAppAuditObserver()

    notifier = EventNotifier()
    notifier.subscribe(email_obs)
    notifier.subscribe(sms_obs)
    notifier.subscribe(audit_obs)

    event = NotificationEvent(
        user_id=7,
        user_email="mizanur@ruet.ac.bd",
        event_title="RUET CSE Fest 2026",
        message="Ticket STU-12345678 confirmed.",
    )
    deliveries = notifier.notify(event)

    assert len(deliveries) == 3
    assert {channel for channel, _ in deliveries} == {"email", "sms", "in_app"}
    mock_email_sender.assert_called_once_with(
        "mizanur@ruet.ac.bd", "RUET CSE Fest 2026", "Ticket STU-12345678 confirmed."
    )
    mock_sms_gateway.assert_called_once_with(7, "Ticket STU-12345678 confirmed.")

    notifier.unsubscribe(sms_obs)
    assert len(notifier.notify(event)) == 2
