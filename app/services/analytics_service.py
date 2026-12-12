"""Module 6: Analytics & Reporting Service."""

from __future__ import annotations

from typing import Any

from app.repositories import EventRepository, RegistrationRepository, UserRepository


class AnalyticsService:
    def __init__(
        self,
        event_repo: EventRepository,
        user_repo: UserRepository,
        registration_repo: RegistrationRepository,
    ) -> None:
        self.event_repo = event_repo
        self.user_repo = user_repo
        self.registration_repo = registration_repo

    def get_dashboard(self) -> dict[str, Any]:
        events = self.event_repo.list_all()
        users = self.user_repo.list_all()
        all_regs = self.registration_repo.list_all()

        event_summaries: list[dict[str, Any]] = []
        total_revenue = 0.0
        total_confirmed_regs = 0

        for event in events:
            regs = [r for r in all_regs if r["event_id"] == event["id"]]
            confirmed_seats = sum(r["quantity"] for r in regs if r["status"] == "confirmed")
            waitlisted_seats = sum(r["quantity"] for r in regs if r["status"] == "waitlisted")
            cancelled_count = sum(1 for r in regs if r["status"] == "cancelled")
            revenue = round(
                sum(float(r["final_price"]) for r in regs if r["status"] == "confirmed"), 2
            )
            confirmed_regs = sum(1 for r in regs if r["status"] == "confirmed")
            capacity = int(event["capacity"])
            occupancy = round((confirmed_seats / capacity) * 100.0, 2) if capacity > 0 else 0.0

            total_revenue += revenue
            total_confirmed_regs += confirmed_regs

            event_summaries.append(
                {
                    "event_id": event["id"],
                    "title": event["title"],
                    "capacity": capacity,
                    "confirmed_seats": confirmed_seats,
                    "waitlisted_seats": waitlisted_seats,
                    "cancelled_registrations": cancelled_count,
                    "occupancy_rate": occupancy,
                    "total_revenue": revenue,
                }
            )

        return {
            "total_events": len(events),
            "total_users": len(users),
            "total_confirmed_registrations": total_confirmed_regs,
            "total_revenue": round(total_revenue, 2),
            "events": event_summaries,
        }
