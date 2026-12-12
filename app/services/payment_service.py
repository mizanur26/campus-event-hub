"""Module 4: Payment & Discount Engine Service (uses Adapter pattern)."""

from __future__ import annotations

from typing import Any, Callable

from app.patterns.payment_adapter import PaymentProcessor, get_payment_adapter
from app.repositories import PaymentRepository


class PaymentService:
    def __init__(
        self,
        payment_repo: PaymentRepository,
        adapter_resolver: Callable[[str], PaymentProcessor] = get_payment_adapter,
    ) -> None:
        self.payment_repo = payment_repo
        self.adapter_resolver = adapter_resolver

    def process_payment(
        self,
        registration_id: int,
        provider: str,
        amount: float,
        user_email: str,
        currency: str = "BDT",
    ) -> dict[str, Any]:
        processor = self.adapter_resolver(provider)
        result = processor.charge(amount=amount, currency=currency, user_email=user_email)
        return self.payment_repo.create(
            registration_id=registration_id,
            provider=result.provider,
            transaction_ref=result.transaction_ref,
            amount=result.amount,
            currency=result.currency,
            status=result.status,
        )

    def list_payments(self) -> list[dict[str, Any]]:
        return self.payment_repo.list_all()
