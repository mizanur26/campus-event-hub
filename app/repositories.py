"""Repository layer for persistent SQLite data access."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from app.database import Database


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class UserRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    def create(self, name: str, email: str, role: str, student_id: str | None = None) -> dict[str, Any]:
        now = _utc_now()
        with self.db.connect() as conn:
            cur = conn.execute(
                "INSERT INTO users (name, email, role, student_id, created_at) VALUES (?, ?, ?, ?, ?)",
                (name, email, role, student_id, now),
            )
            conn.commit()
            row = conn.execute("SELECT * FROM users WHERE id = ?", (cur.lastrowid,)).fetchone()
            return dict(row)

    def get_by_id(self, user_id: int) -> dict[str, Any] | None:
        with self.db.connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
            return dict(row) if row else None

    def get_by_email(self, email: str) -> dict[str, Any] | None:
        with self.db.connect() as conn:
            row = conn.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
            return dict(row) if row else None

    def list_all(self) -> list[dict[str, Any]]:
        with self.db.connect() as conn:
            rows = conn.execute("SELECT * FROM users ORDER BY id ASC").fetchall()
            return [dict(r) for r in rows]


class EventRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    def create(
        self,
        title: str,
        description: str,
        category: str,
        venue: str,
        event_date: str,
        capacity: int,
        base_price: float,
        organizer_id: int,
    ) -> dict[str, Any]:
        now = _utc_now()
        with self.db.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO events (
                    title, description, category, venue, event_date,
                    capacity, base_price, organizer_id, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'published', ?)
                """,
                (title, description, category, venue, event_date, capacity, base_price, organizer_id, now),
            )
            conn.commit()
            row = conn.execute("SELECT * FROM events WHERE id = ?", (cur.lastrowid,)).fetchone()
            return dict(row)

    def get_by_id(self, event_id: int) -> dict[str, Any] | None:
        with self.db.connect() as conn:
            row = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
            return dict(row) if row else None

    def list_all(self, category: str | None = None) -> list[dict[str, Any]]:
        with self.db.connect() as conn:
            if category:
                rows = conn.execute(
                    "SELECT * FROM events WHERE category = ? ORDER BY id DESC", (category,)
                ).fetchall()
            else:
                rows = conn.execute("SELECT * FROM events ORDER BY id DESC").fetchall()
            return [dict(r) for r in rows]

    def update_status(self, event_id: int, status: str) -> dict[str, Any] | None:
        with self.db.connect() as conn:
            conn.execute("UPDATE events SET status = ? WHERE id = ?", (status, event_id))
            conn.commit()
            row = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
            return dict(row) if row else None


class RegistrationRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    def create(
        self,
        event_id: int,
        user_id: int,
        ticket_code: str,
        ticket_type: str,
        pricing_strategy: str,
        quantity: int,
        final_price: float,
        status: str,
    ) -> dict[str, Any]:
        now = _utc_now()
        with self.db.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO registrations (
                    event_id, user_id, ticket_code, ticket_type,
                    pricing_strategy, quantity, final_price, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event_id,
                    user_id,
                    ticket_code,
                    ticket_type,
                    pricing_strategy,
                    quantity,
                    final_price,
                    status,
                    now,
                ),
            )
            conn.commit()
            row = conn.execute(
                "SELECT * FROM registrations WHERE id = ?", (cur.lastrowid,)
            ).fetchone()
            return dict(row)

    def get_by_id(self, registration_id: int) -> dict[str, Any] | None:
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT * FROM registrations WHERE id = ?", (registration_id,)
            ).fetchone()
            return dict(row) if row else None

    def list_by_event(self, event_id: int) -> list[dict[str, Any]]:
        with self.db.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM registrations WHERE event_id = ? ORDER BY id DESC", (event_id,)
            ).fetchall()
            return [dict(r) for r in rows]

    def list_all(self) -> list[dict[str, Any]]:
        with self.db.connect() as conn:
            rows = conn.execute("SELECT * FROM registrations ORDER BY id DESC").fetchall()
            return [dict(r) for r in rows]

    def count_confirmed_seats(self, event_id: int) -> int:
        with self.db.connect() as conn:
            row = conn.execute(
                "SELECT COALESCE(SUM(quantity), 0) AS total FROM registrations WHERE event_id = ? AND status = 'confirmed'",
                (event_id,),
            ).fetchone()
            return int(row["total"]) if row else 0

    def update_status(self, registration_id: int, status: str) -> dict[str, Any] | None:
        with self.db.connect() as conn:
            conn.execute(
                "UPDATE registrations SET status = ? WHERE id = ?", (status, registration_id)
            )
            conn.commit()
            row = conn.execute(
                "SELECT * FROM registrations WHERE id = ?", (registration_id,)
            ).fetchone()
            return dict(row) if row else None


class PaymentRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    def create(
        self,
        registration_id: int,
        provider: str,
        transaction_ref: str,
        amount: float,
        currency: str,
        status: str,
    ) -> dict[str, Any]:
        now = _utc_now()
        with self.db.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO payments (
                    registration_id, provider, transaction_ref, amount, currency, status, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (registration_id, provider, transaction_ref, amount, currency, status, now),
            )
            conn.commit()
            row = conn.execute("SELECT * FROM payments WHERE id = ?", (cur.lastrowid,)).fetchone()
            return dict(row)

    def list_all(self) -> list[dict[str, Any]]:
        with self.db.connect() as conn:
            rows = conn.execute("SELECT * FROM payments ORDER BY id DESC").fetchall()
            return [dict(r) for r in rows]


class NotificationRepository:
    def __init__(self, db: Database) -> None:
        self.db = db

    def create(self, user_id: int, channel: str, message: str) -> dict[str, Any]:
        now = _utc_now()
        with self.db.connect() as conn:
            cur = conn.execute(
                "INSERT INTO notifications (user_id, channel, message, created_at) VALUES (?, ?, ?, ?)",
                (user_id, channel, message, now),
            )
            conn.commit()
            row = conn.execute(
                "SELECT * FROM notifications WHERE id = ?", (cur.lastrowid,)
            ).fetchone()
            return dict(row)

    def list_by_user(self, user_id: int) -> list[dict[str, Any]]:
        with self.db.connect() as conn:
            rows = conn.execute(
                "SELECT * FROM notifications WHERE user_id = ? ORDER BY id DESC", (user_id,)
            ).fetchall()
            return [dict(r) for r in rows]

    def list_all(self) -> list[dict[str, Any]]:
        with self.db.connect() as conn:
            rows = conn.execute("SELECT * FROM notifications ORDER BY id DESC").fetchall()
            return [dict(r) for r in rows]
