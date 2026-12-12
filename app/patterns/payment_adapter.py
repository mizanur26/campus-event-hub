"""Structural Pattern: Adapter for heterogeneous external payment gateways."""

from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class PaymentResult:
    provider: str
    transaction_ref: str
    amount: float
    currency: str
    status: str


class PaymentProcessor(ABC):
    """Target interface expected by CampusEventHub's PaymentService."""

    @abstractmethod
    def charge(self, amount: float, currency: str, user_email: str) -> PaymentResult:
        """Process a payment and return a normalized PaymentResult."""


class StripeSDKClient:
    """Simulated third-party Stripe SDK with cents-based charge API."""

    def create_charge(self, amount_cents: int, currency_code: str, receipt_email: str) -> dict[str, Any]:
        if amount_cents < 0:
            raise ValueError("Stripe charge amount must be non-negative.")
        return {
            "id": f"ch_{uuid.uuid4().hex[:10]}",
            "paid": True,
            "amount_cents": amount_cents,
            "currency": currency_code.lower(),
            "receipt_email": receipt_email,
        }


class BkashSDKClient:
    """Simulated third-party bKash merchant API with BDT string payload."""

    def execute_payment(self, amount_str: str, payer_reference: str) -> dict[str, Any]:
        if float(amount_str) < 0:
            raise ValueError("bKash amount must be non-negative.")
        return {
            "trxID": f"BKX{uuid.uuid4().hex[:9].upper()}",
            "transactionStatus": "Completed",
            "amount": amount_str,
            "payerReference": payer_reference,
        }


class StripePaymentAdapter(PaymentProcessor):
    """Adapts StripeSDKClient to the unified PaymentProcessor interface."""

    def __init__(self, client: StripeSDKClient | None = None) -> None:
        self.client = client or StripeSDKClient()

    def charge(self, amount: float, currency: str, user_email: str) -> PaymentResult:
        cents = int(round(amount * 100))
        response = self.client.create_charge(
            amount_cents=cents,
            currency_code=currency,
            receipt_email=user_email,
        )
        return PaymentResult(
            provider="stripe",
            transaction_ref=response["id"],
            amount=round(amount, 2),
            currency=currency.upper(),
            status="succeeded" if response.get("paid") else "failed",
        )


class BkashPaymentAdapter(PaymentProcessor):
    """Adapts BkashSDKClient to the unified PaymentProcessor interface."""

    def __init__(self, client: BkashSDKClient | None = None) -> None:
        self.client = client or BkashSDKClient()

    def charge(self, amount: float, currency: str, user_email: str) -> PaymentResult:
        response = self.client.execute_payment(
            amount_str=f"{amount:.2f}",
            payer_reference=user_email,
        )
        return PaymentResult(
            provider="bkash",
            transaction_ref=response["trxID"],
            amount=round(amount, 2),
            currency=currency.upper(),
            status="succeeded" if response.get("transactionStatus") == "Completed" else "failed",
        )


def get_payment_adapter(provider: str) -> PaymentProcessor:
    adapters: dict[str, type[PaymentProcessor]] = {
        "stripe": StripePaymentAdapter,
        "bkash": BkashPaymentAdapter,
    }
    adapter_cls = adapters.get(provider.lower())
    if adapter_cls is None:
        raise ValueError(f"Unsupported payment provider: {provider}")
    return adapter_cls()
