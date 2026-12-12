"""Creational Pattern: Factory Method for campus event tickets."""

from __future__ import annotations

import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class TicketSpec:
    ticket_type: str
    ticket_code: str
    unit_price: float
    perks: list[str]


class Ticket(ABC):
    """Abstract ticket product created by TicketFactory."""

    @abstractmethod
    def build(self, base_price: float) -> TicketSpec:
        """Build a concrete ticket specification with type-specific pricing and perks."""


class StandardTicket(Ticket):
    def build(self, base_price: float) -> TicketSpec:
        return TicketSpec(
            ticket_type="standard",
            ticket_code=f"STD-{uuid.uuid4().hex[:8].upper()}",
            unit_price=round(base_price, 2),
            perks=["General auditorium seating", "Digital participation certificate"],
        )


class VIPTicket(Ticket):
    VIP_MULTIPLIER = 1.75

    def build(self, base_price: float) -> TicketSpec:
        return TicketSpec(
            ticket_type="vip",
            ticket_code=f"VIP-{uuid.uuid4().hex[:8].upper()}",
            unit_price=round(base_price * self.VIP_MULTIPLIER, 2),
            perks=[
                "Front-row reserved seating",
                "Speaker lounge access & refreshments",
                "Priority swag kit",
                "Digital participation certificate",
            ],
        )


class StudentTicket(Ticket):
    STUDENT_SUBSIDY = 0.85

    def build(self, base_price: float) -> TicketSpec:
        return TicketSpec(
            ticket_type="student",
            ticket_code=f"STU-{uuid.uuid4().hex[:8].upper()}",
            unit_price=round(base_price * self.STUDENT_SUBSIDY, 2),
            perks=["Student zone seating", "Digital participation certificate", "RUET ID verified"],
        )


class TicketFactory:
    """Factory Method registry that instantiates concrete Ticket variants."""

    _registry: dict[str, type[Ticket]] = {
        "standard": StandardTicket,
        "vip": VIPTicket,
        "student": StudentTicket,
    }

    @classmethod
    def create_ticket(cls, ticket_type: str, base_price: float) -> TicketSpec:
        if base_price < 0:
            raise ValueError("Base price cannot be negative.")
        ticket_cls = cls._registry.get(ticket_type.lower())
        if ticket_cls is None:
            raise ValueError(f"Unsupported ticket type: {ticket_type}")
        return ticket_cls().build(base_price)
