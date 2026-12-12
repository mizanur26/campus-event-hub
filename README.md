# CampusEventHub — Campus Event & Ticketing System

[![CampusEventHub CI](https://github.com/mizanur26/campus-event-hub/actions/workflows/ci.yml/badge.svg)](https://github.com/mizanur26/campus-event-hub/actions/workflows/ci.yml)

**Course:** CSE 3206 – Software Engineering Sessional (22 Series)  
**Institution:** Department of Computer Science & Engineering, Rajshahi University of Engineering & Technology (RUET)

CampusEventHub is a modular, persistent campus event & ticketing application built following the full Software Development Lifecycle (SDLC). It demonstrates **6 functional modules**, **4 GoF design patterns across all 3 categories**, **TDD unit & mock tests (95% coverage)**, **Selenium E2E browser testing**, **GitHub Actions CI/CD**, a complete **Git/GitHub PR & merge-conflict workflow**, and **Swagger / OpenAPI 3.1** as the self-directed new tool.

---

## Functional Modules

| # | Module | Implementation | Key Capabilities |
|---|--------|----------------|------------------|
| 1 | **User & Role Management** | `app/services/user_service.py` | Register students, organizers, and admins; email normalization & uniqueness |
| 2 | **Event Management** | `app/services/event_service.py` | Publish, filter, inspect, and cancel campus events with organizer role enforcement |
| 3 | **Ticket Registration & Waitlist** | `app/services/registration_service.py` | Book Standard/VIP/Student tickets, automatic waitlist when full, cancellations |
| 4 | **Payment & Discount Engine** | `app/services/payment_service.py` | Interchangeable discount strategies & unified Stripe/bKash gateway adapters |
| 5 | **Notification Service** | `app/services/notification_service.py` | Multi-channel (Email, SMS, In-App) alerts dispatched via Observer pattern |
| 6 | **Analytics & Reporting** | `app/services/analytics_service.py` | Real-time occupancy rates, waitlisted counts, and revenue per event |

---

## Design Patterns Applied

1. **Creational — Factory Method** (`app/patterns/ticket_factory.py`): `TicketFactory` instantiates `StandardTicket`, `VIPTicket`, and `StudentTicket` with distinct prefixes, multipliers, and perks.
2. **Structural — Adapter** (`app/patterns/payment_adapter.py`): `StripePaymentAdapter` and `BkashPaymentAdapter` adapt incompatible third-party payment SDKs behind a unified `PaymentProcessor` interface.
3. **Behavioral — Strategy** (`app/patterns/pricing_strategy.py`): `PricingStrategy` (`RegularPricing`, `EarlyBirdPricing`, `StudentDiscountPricing`, `GroupDiscountPricing`) replaces brittle `if/elif` chains.
4. **Behavioral — Observer** (`app/patterns/notification_observer.py`): `EventNotifier` decouples registration state changes from `EmailNotificationObserver`, `SMSNotificationObserver`, and `InAppAuditObserver`.

---

## Self-Directed New Tool: Swagger / OpenAPI 3.1

CampusEventHub adopts **Swagger / OpenAPI 3.1** (auto-generated from typed FastAPI routes & Pydantic v2 schemas, exported to [`docs/openapi.json`](docs/openapi.json), and served interactively at `/docs` and `/redoc`) as the self-directed software engineering tool beyond the sessional syllabus.

---

## Quick Start

```bash
git clone https://github.com/mizanur26/campus-event-hub.git
cd campus-event-hub
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Start the application (Web UI + REST API + Swagger UI)
uvicorn app.main:app --reload
```

- **Web UI:** http://127.0.0.1:8000
- **Swagger UI (OpenAPI 3.1):** http://127.0.0.1:8000/docs
- **ReDoc:** http://127.0.0.1:8000/redoc

---

## Running Tests & Exporting OpenAPI Schema

```bash
# Lint check
ruff check app tests scripts

# Unit, Mock, and API Integration Tests with Coverage (95% coverage)
pytest -m "not e2e" --cov=app --cov-report=term-missing -v

# Selenium End-to-End Browser Test (headless Chrome)
pytest -m e2e -v

# Export OpenAPI 3.1 schema to docs/openapi.json
PYTHONPATH=. python scripts/export_openapi.py
```

---

## Project Deliverables & Documentation

- **[Project Report](docs/PROJECT_REPORT.md)** — Requirements, User Stories, UI Mockup, Agile Process Model, Design Patterns & UML Class Diagram, Test Coverage Report, Git Workflow & Merge Conflict Log, and AI Usage Disclosure.
- **[Learning Log & Reflection Essay](docs/LEARNING_LOG_AND_REFLECTION.md)** — Self-directed learning log and 500–700 word reflection essay on Swagger/OpenAPI 3.1.
- **[Exported OpenAPI 3.1 Schema](docs/openapi.json)** — Machine-readable API specification for all 11 REST endpoints.
