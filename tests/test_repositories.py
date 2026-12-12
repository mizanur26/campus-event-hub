"""TDD unit tests for SQLite persistence and repositories."""

from pathlib import Path

from app.database import Database
from app.repositories import (
    EventRepository,
    NotificationRepository,
    PaymentRepository,
    RegistrationRepository,
    UserRepository,
)


def _make_db(tmp_path: Path) -> Database:
    return Database(tmp_path / "test_campus.db")


def test_user_repository_create_and_fetch(tmp_path: Path) -> None:
    db = _make_db(tmp_path)
    repo = UserRepository(db)

    created = repo.create("Ayesha Rahman", "ayesha@ruet.ac.bd", "organizer", None)
    assert created["id"] == 1
    assert created["email"] == "ayesha@ruet.ac.bd"

    fetched = repo.get_by_email("ayesha@ruet.ac.bd")
    assert fetched is not None
    assert fetched["name"] == "Ayesha Rahman"
    assert len(repo.list_all()) == 1


def test_event_and_registration_persistence(tmp_path: Path) -> None:
    db = _make_db(tmp_path)
    user_repo = UserRepository(db)
    event_repo = EventRepository(db)
    reg_repo = RegistrationRepository(db)
    pay_repo = PaymentRepository(db)
    notif_repo = NotificationRepository(db)

    organizer = user_repo.create("Dr. Kamal", "kamal@ruet.ac.bd", "organizer")
    student = user_repo.create("Mizanur", "mizanur@ruet.ac.bd", "student", "2203001")

    event = event_repo.create(
        title="RUET Hackathon 2026",
        description="24-hour inter-university software hackathon",
        category="Technology",
        venue="CSE Building Lab 3",
        event_date="2026-12-25T09:00:00",
        capacity=50,
        base_price=200.0,
        organizer_id=organizer["id"],
    )
    assert event["status"] == "published"
    assert len(event_repo.list_all(category="Technology")) == 1

    reg = reg_repo.create(
        event_id=event["id"],
        user_id=student["id"],
        ticket_code="STU-TEST0001",
        ticket_type="student",
        pricing_strategy="student",
        quantity=2,
        final_price=320.0,
        status="confirmed",
    )
    assert reg_repo.count_confirmed_seats(event["id"]) == 2

    payment = pay_repo.create(
        registration_id=reg["id"],
        provider="bkash",
        transaction_ref="BKASH-REF-1",
        amount=320.0,
        currency="BDT",
        status="succeeded",
    )
    assert payment["status"] == "succeeded"

    notif = notif_repo.create(student["id"], "email", "Your ticket is confirmed!")
    assert notif["channel"] == "email"
    assert len(notif_repo.list_by_user(student["id"])) == 1
