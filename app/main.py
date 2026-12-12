"""FastAPI application entry point with Swagger/OpenAPI 3.1 documentation and Web UI."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.database import DEFAULT_DB_PATH, Database
from app.models import (
    DashboardAnalyticsOut,
    EventCreate,
    EventOut,
    NotificationOut,
    PaymentOut,
    RegistrationCreate,
    RegistrationOut,
    UserCreate,
    UserOut,
)
from app.repositories import (
    EventRepository,
    NotificationRepository,
    PaymentRepository,
    RegistrationRepository,
    UserRepository,
)
from app.services.analytics_service import AnalyticsService
from app.services.event_service import EventService
from app.services.notification_service import NotificationService
from app.services.payment_service import PaymentService
from app.services.registration_service import RegistrationService
from app.services.user_service import UserService

OPENAPI_TAGS = [
    {"name": "Users", "description": "Module 1 — Student, organizer, and admin accounts."},
    {"name": "Events", "description": "Module 2 — Campus event publishing, listing, and cancellation."},
    {
        "name": "Registrations",
        "description": "Module 3 — Ticket booking (Factory Method + Strategy), automatic waitlist, and cancellation.",
    },
    {"name": "Payments", "description": "Module 4 — Payment ledger powered by Stripe & bKash Adapters."},
    {"name": "Notifications", "description": "Module 5 — Multi-channel alerts powered by the Observer pattern."},
    {"name": "Analytics", "description": "Module 6 — Real-time attendance, occupancy, and revenue reporting."},
]

STATIC_DIR = Path(__file__).parent / "static"


def create_app(db_path: str | Path = DEFAULT_DB_PATH) -> FastAPI:
    db = Database(db_path)

    user_repo = UserRepository(db)
    event_repo = EventRepository(db)
    reg_repo = RegistrationRepository(db)
    pay_repo = PaymentRepository(db)
    notif_repo = NotificationRepository(db)

    user_service = UserService(user_repo)
    event_service = EventService(event_repo, user_repo, reg_repo)
    payment_service = PaymentService(pay_repo)
    notification_service = NotificationService(notif_repo)
    registration_service = RegistrationService(
        registration_repo=reg_repo,
        event_repo=event_repo,
        user_repo=user_repo,
        payment_service=payment_service,
        notification_service=notification_service,
    )
    analytics_service = AnalyticsService(event_repo, user_repo, reg_repo)

    app = FastAPI(
        title="CampusEventHub API",
        version="1.0.0",
        description=(
            "REST API for **CampusEventHub**, a campus event & ticketing platform built for "
            "**CSE 3206 – Software Engineering Sessional (RUET)**.\n\n"
            "Demonstrates 6 functional modules, 4 GoF design patterns (Factory Method, Adapter, "
            "Strategy, Observer), SQLite persistence, TDD/mocking, Selenium E2E tests, and "
            "interactive **Swagger / OpenAPI 3.1** documentation."
        ),
        openapi_tags=OPENAPI_TAGS,
        contact={"name": "Md. Mizanur Rahman (RUET CSE 22 Series)", "url": "https://github.com/mizanur26/campus-event-hub"},
        license_info={"name": "MIT License"},
    )

    if STATIC_DIR.exists():
        app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

    @app.get("/", include_in_schema=False)
    def serve_ui() -> Any:
        index_path = STATIC_DIR / "index.html"
        if index_path.exists():
            return FileResponse(str(index_path))
        return {"message": "CampusEventHub API is running. Visit /docs for Swagger UI."}

    @app.get("/api/health", tags=["Analytics"], summary="Service health check")
    def health() -> dict[str, str]:
        return {"status": "ok", "service": "CampusEventHub"}

    # --- Module 1: Users ---
    @app.post("/api/users", response_model=UserOut, status_code=201, tags=["Users"], summary="Register a new campus user")
    def create_user(payload: UserCreate) -> dict[str, Any]:
        try:
            return user_service.register_user(payload)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get("/api/users", response_model=list[UserOut], tags=["Users"], summary="List all registered users")
    def list_users() -> list[dict[str, Any]]:
        return user_service.list_users()

    @app.get("/api/users/{user_id}", response_model=UserOut, tags=["Users"], summary="Get user details by ID")
    def get_user(user_id: int) -> dict[str, Any]:
        try:
            return user_service.get_user(user_id)
        except LookupError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    # --- Module 2: Events ---
    @app.post("/api/events", response_model=EventOut, status_code=201, tags=["Events"], summary="Publish a new campus event")
    def create_event(payload: EventCreate) -> dict[str, Any]:
        try:
            return event_service.create_event(payload)
        except LookupError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except PermissionError as exc:
            raise HTTPException(status_code=403, detail=str(exc)) from exc

    @app.get("/api/events", response_model=list[EventOut], tags=["Events"], summary="List all campus events")
    def list_events(category: str | None = Query(default=None, description="Optional category filter")) -> list[dict[str, Any]]:
        return event_service.list_events(category=category)

    @app.get("/api/events/{event_id}", response_model=EventOut, tags=["Events"], summary="Get event details by ID")
    def get_event(event_id: int) -> dict[str, Any]:
        try:
            return event_service.get_event(event_id)
        except LookupError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/api/events/{event_id}/cancel", response_model=EventOut, tags=["Events"], summary="Cancel a published event")
    def cancel_event(event_id: int) -> dict[str, Any]:
        try:
            return event_service.cancel_event(event_id)
        except LookupError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    # --- Module 3: Registrations ---
    @app.post(
        "/api/registrations",
        response_model=RegistrationOut,
        status_code=201,
        tags=["Registrations"],
        summary="Book event ticket(s) or join waitlist",
    )
    def create_registration(payload: RegistrationCreate) -> dict[str, Any]:
        try:
            return registration_service.register(payload)
        except LookupError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    @app.get(
        "/api/registrations",
        response_model=list[RegistrationOut],
        tags=["Registrations"],
        summary="List ticket registrations",
    )
    def list_registrations(event_id: int | None = Query(default=None)) -> list[dict[str, Any]]:
        return registration_service.list_registrations(event_id=event_id)

    @app.post(
        "/api/registrations/{registration_id}/cancel",
        response_model=RegistrationOut,
        tags=["Registrations"],
        summary="Cancel an existing registration",
    )
    def cancel_registration(registration_id: int) -> dict[str, Any]:
        try:
            return registration_service.cancel_registration(registration_id)
        except LookupError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc

    # --- Module 4: Payments ---
    @app.get("/api/payments", response_model=list[PaymentOut], tags=["Payments"], summary="List all recorded payments")
    def list_payments() -> list[dict[str, Any]]:
        return payment_service.list_payments()

    # --- Module 5: Notifications ---
    @app.get(
        "/api/notifications",
        response_model=list[NotificationOut],
        tags=["Notifications"],
        summary="List dispatched notifications",
    )
    def list_notifications(user_id: int | None = Query(default=None)) -> list[dict[str, Any]]:
        if user_id is not None:
            return notification_service.list_for_user(user_id)
        return notification_service.list_all()

    # --- Module 6: Analytics ---
    @app.get(
        "/api/analytics/dashboard",
        response_model=DashboardAnalyticsOut,
        tags=["Analytics"],
        summary="Get campus-wide event & revenue analytics",
    )
    def get_analytics() -> dict[str, Any]:
        return analytics_service.get_dashboard()

    return app


app = create_app()
