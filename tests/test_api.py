"""Integration tests for FastAPI REST endpoints and Swagger/OpenAPI 3.1 contract."""

from pathlib import Path

from fastapi.testclient import TestClient

from app.main import create_app


def _client(tmp_path: Path) -> TestClient:
    app = create_app(db_path=tmp_path / "api_test.db")
    return TestClient(app)


def test_full_event_ticketing_lifecycle_via_api(tmp_path: Path) -> None:
    client = _client(tmp_path)

    # Health check & Web UI
    assert client.get("/api/health").status_code == 200
    assert client.get("/").status_code == 200

    # 1. Register organizer & student
    org_res = client.post(
        "/api/users",
        json={"name": "Dr. Hasan", "email": "hasan@ruet.ac.bd", "role": "organizer"},
    )
    assert org_res.status_code == 201
    org_id = org_res.json()["id"]

    stu_res = client.post(
        "/api/users",
        json={
            "name": "Mizanur Rahman",
            "email": "mizanur@ruet.ac.bd",
            "role": "student",
            "student_id": "2203001",
        },
    )
    assert stu_res.status_code == 201
    stu_id = stu_res.json()["id"]

    # Duplicate email returns 400
    dup = client.post(
        "/api/users",
        json={"name": "Dup", "email": "MIZANUR@ruet.ac.bd", "role": "student"},
    )
    assert dup.status_code == 400
    assert len(client.get("/api/users").json()) == 2
    assert client.get(f"/api/users/{stu_id}").status_code == 200
    assert client.get("/api/users/999").status_code == 404

    # 2. Student cannot publish event (403); organizer can (201)
    forbidden = client.post(
        "/api/events",
        json={
            "title": "Unauthorized Event",
            "description": "Should fail role check",
            "category": "Tech",
            "venue": "Lab 1",
            "event_date": "2026-12-20T10:00:00",
            "capacity": 2,
            "base_price": 200.0,
            "organizer_id": stu_id,
        },
    )
    assert forbidden.status_code == 403

    ev_res = client.post(
        "/api/events",
        json={
            "title": "RUET AI Summit 2026",
            "description": "Keynotes, workshops, and poster demos",
            "category": "Technology",
            "venue": "RUET Auditorium",
            "event_date": "2026-12-22T09:30:00",
            "capacity": 2,
            "base_price": 400.0,
            "organizer_id": org_id,
        },
    )
    assert ev_res.status_code == 201
    event_id = ev_res.json()["id"]
    assert client.get(f"/api/events/{event_id}").status_code == 200
    assert client.get("/api/events?category=Technology").status_code == 200

    # 3. Book 2 confirmed student tickets (fills capacity=2)
    reg1 = client.post(
        "/api/registrations",
        json={
            "event_id": event_id,
            "user_id": stu_id,
            "ticket_type": "student",
            "pricing_strategy": "student",
            "quantity": 2,
            "payment_provider": "bkash",
        },
    )
    assert reg1.status_code == 201
    reg1_data = reg1.json()
    assert reg1_data["status"] == "confirmed"
    assert reg1_data["payment_ref"].startswith("BKX")
    # base=400 * 0.85 (student ticket) = 340 * 2 = 680; 25% discount = 170 -> 510.0
    assert reg1_data["final_price"] == 510.0

    # 4. Next booking overflows capacity -> automatically waitlisted
    reg2 = client.post(
        "/api/registrations",
        json={
            "event_id": event_id,
            "user_id": stu_id,
            "ticket_type": "standard",
            "pricing_strategy": "regular",
            "quantity": 1,
            "payment_provider": "stripe",
        },
    )
    assert reg2.status_code == 201
    assert reg2.json()["status"] == "waitlisted"
    assert reg2.json()["payment_ref"] is None

    # 5. Payments, notifications, and analytics
    assert len(client.get("/api/payments").json()) == 1
    assert len(client.get(f"/api/notifications?user_id={stu_id}").json()) == 6
    assert len(client.get("/api/registrations").json()) == 2

    dashboard = client.get("/api/analytics/dashboard").json()
    assert dashboard["total_events"] == 1
    assert dashboard["total_confirmed_registrations"] == 1
    assert dashboard["total_revenue"] == 510.0
    assert dashboard["events"][0]["occupancy_rate"] == 100.0

    # 6. Cancel registration & cancel event
    cancel_reg = client.post(f"/api/registrations/{reg2.json()['id']}/cancel")
    assert cancel_reg.status_code == 200
    assert cancel_reg.json()["status"] == "cancelled"
    assert client.post(f"/api/registrations/{reg2.json()['id']}/cancel").status_code == 400

    cancel_ev = client.post(f"/api/events/{event_id}/cancel")
    assert cancel_ev.status_code == 200
    assert cancel_ev.json()["status"] == "cancelled"
    assert client.post(f"/api/events/{event_id}/cancel").status_code == 400


def test_openapi_swagger_documentation_endpoints(tmp_path: Path) -> None:
    client = _client(tmp_path)
    schema_res = client.get("/openapi.json")
    assert schema_res.status_code == 200
    schema = schema_res.json()
    assert schema["info"]["title"] == "CampusEventHub API"
    assert "/api/events" in schema["paths"]
    assert "/api/registrations" in schema["paths"]
    assert "/api/analytics/dashboard" in schema["paths"]

    assert client.get("/docs").status_code == 200
    assert client.get("/redoc").status_code == 200
