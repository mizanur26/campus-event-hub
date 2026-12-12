"""Domain models and Pydantic schemas for CampusEventHub."""

from __future__ import annotations

from enum import Enum
from pydantic import BaseModel, ConfigDict, Field


class UserRole(str, Enum):
    STUDENT = "student"
    ORGANIZER = "organizer"
    ADMIN = "admin"


class TicketType(str, Enum):
    STANDARD = "standard"
    VIP = "vip"
    STUDENT = "student"


class PricingStrategyType(str, Enum):
    REGULAR = "regular"
    EARLY_BIRD = "early_bird"
    STUDENT = "student"
    GROUP = "group"


class PaymentProviderType(str, Enum):
    STRIPE = "stripe"
    BKASH = "bkash"


class UserCreate(BaseModel):
    name: str = Field(..., min_length=2, max_length=100, examples=["Md. Mizanur Rahman"])
    email: str = Field(..., min_length=5, max_length=150, examples=["mizanur@ruet.ac.bd"])
    role: UserRole = Field(default=UserRole.STUDENT, examples=["student"])
    student_id: str | None = Field(default=None, examples=["2203001"])


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    email: str
    role: UserRole
    student_id: str | None = None
    created_at: str


class EventCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=150, examples=["RUET CSE Fest 2026"])
    description: str = Field(..., min_length=5, max_length=1000, examples=["Annual tech festival & hackathon."])
    category: str = Field(..., min_length=2, max_length=50, examples=["Technology"])
    venue: str = Field(..., min_length=2, max_length=120, examples=["RUET Central Auditorium"])
    event_date: str = Field(..., examples=["2026-12-20T10:00:00"])
    capacity: int = Field(..., gt=0, le=10000, examples=[200])
    base_price: float = Field(..., ge=0.0, examples=[300.0])
    organizer_id: int = Field(..., gt=0, examples=[1])


class EventOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    category: str
    venue: str
    event_date: str
    capacity: int
    base_price: float
    organizer_id: int
    status: str
    created_at: str
    booked_seats: int = 0


class RegistrationCreate(BaseModel):
    event_id: int = Field(..., gt=0, examples=[1])
    user_id: int = Field(..., gt=0, examples=[2])
    ticket_type: TicketType = Field(default=TicketType.STANDARD, examples=["student"])
    pricing_strategy: PricingStrategyType = Field(
        default=PricingStrategyType.REGULAR, examples=["student"]
    )
    quantity: int = Field(default=1, ge=1, le=20, examples=[1])
    payment_provider: PaymentProviderType = Field(
        default=PaymentProviderType.BKASH, examples=["bkash"]
    )


class RegistrationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    event_id: int
    user_id: int
    ticket_code: str
    ticket_type: TicketType
    pricing_strategy: str
    quantity: int
    final_price: float
    status: str
    created_at: str
    perks: list[str] = Field(default_factory=list)
    payment_ref: str | None = None


class PaymentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    registration_id: int
    provider: str
    transaction_ref: str
    amount: float
    currency: str
    status: str
    created_at: str


class NotificationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    channel: str
    message: str
    created_at: str


class EventAnalyticsOut(BaseModel):
    event_id: int
    title: str
    capacity: int
    confirmed_seats: int
    waitlisted_seats: int
    cancelled_registrations: int
    occupancy_rate: float
    total_revenue: float


class DashboardAnalyticsOut(BaseModel):
    total_events: int
    total_users: int
    total_confirmed_registrations: int
    total_revenue: float
    events: list[EventAnalyticsOut]
