# CSE 3206 – Software Engineering Sessional (22 Series)
## Project Report: CampusEventHub (Campus Event & Ticketing System)

- **Student:** Md. Mizanur Rahman (GitHub: [`mizanur26`](https://github.com/mizanur26))
- **Department:** Computer Science & Engineering, Rajshahi University of Engineering & Technology (RUET)
- **Repository:** https://github.com/mizanur26/campus-event-hub

---

## 1. Requirements & Process Model

### 1.1 Functional Requirements
- **FR-1 (User & Role Management):** Users can register with a name, normalized unique email, role (`student`, `organizer`, `admin`), and optional student ID.
- **FR-2 (Event Publishing & Filtering):** Organizers and admins can publish campus events with title, description, category, venue, date, capacity, and base price; students are restricted from publishing (`HTTP 403`). Events can be listed, filtered by category, and cancelled.
- **FR-3 (Ticket Booking & Tiering):** Users can book `standard`, `vip`, or `student` tickets for published events, receiving unique ticket codes and tier-specific perks.
- **FR-4 (Automatic Waitlist):** When confirmed seats plus requested quantity exceed event capacity, the booking is automatically placed on the `waitlisted` queue without charging payment.
- **FR-5 (Dynamic Pricing & Payment Processing):** Ticket totals are computed via selectable discount strategies (`regular`, `early_bird`, `student`, `group`) and settled through either `bkash` or `stripe`.
- **FR-6 (Multi-Channel Notifications):** Booking confirmations, waitlists, and cancellations automatically dispatch Email, SMS, and In-App Audit notifications and store them persistently.
- **FR-7 (Analytics & Reporting):** Organizers can view real-time campus-wide metrics (total events, users, confirmed bookings, total revenue) and per-event occupancy rates.

### 1.2 Non-Functional Requirements
- **NFR-1 (Persistence):** All entities are persisted in SQLite (`campus_events.db`) with foreign-key integrity constraints enabled.
- **NFR-2 (Extensibility):** New ticket tiers, discount policies, payment gateways, or notification channels can be added without modifying core service logic (Open/Closed Principle).
- **NFR-3 (Testability & Reliability):** Automated test suite achieves **95% line coverage** with external dependencies isolated via mocks and verified on every push in GitHub Actions CI.
- **NFR-4 (API Discoverability):** Every endpoint is self-documented via OpenAPI 3.1 (`/docs`, `/redoc`, and `docs/openapi.json`).

### 1.3 User Stories
1. *As a campus organizer*, I want to publish events with seat capacities and base prices so students can discover and book seats online.
2. *As a RUET student*, I want to apply my student discount when booking a ticket with bKash so I pay the subsidized fare quickly.
3. *As a student*, I want to be automatically waitlisted if an event is full so I do not lose my place or get charged prematurely.
4. *As an attendee*, I want instant booking notifications across channels so I have my ticket code and confirmation details saved.
5. *As an organizer*, I want an analytics dashboard showing occupancy percentage and revenue so I can track event turnout.

### 1.4 Simple UI Prototype / Mock-up

```text
+-----------------------------------------------------------------------+
| CampusEventHub [CSE 3206 • RUET]        [Swagger UI]  [ReDoc]         |
+-----------------------------------------------------------------------+
| [ Total Events ] [ Users ] [ Confirmed Bookings ] [ Revenue (BDT) ]   |
+-----------------------------------------------------------------------+
| [ 1. Register User ]  | [ 2. Publish Event ]   | [ 3. Book Ticket ]   |
|  Name / Email / Role  |  Title / Venue / Cap   |  Event / User        |
|  Student ID           |  Base Price / Org      |  Tier / Strategy     |
|  [ Register User ]    |  [ Publish Event ]     |  Qty / bKash|Stripe  |
|                       |                        |  [ Confirm & Pay ]   |
+-----------------------------------------------------------------------+
| [ Published Campus Events ]       | [ Recent Notifications (Observer) ]|
|  • RUET CSE Fest 2026 (1/100)     |  • [EMAIL] Confirmed VIP-...       |
|  • RUET AI Summit 2026 (2/2)      |  • [SMS]   Confirmed VIP-...       |
+-----------------------------------------------------------------------+
```

*(A live working version of this mock-up is implemented in `app/static/index.html` and served at `http://127.0.0.1:8000/`.)*

### 1.5 Chosen Process Model: Agile (Iterative & Incremental)
We selected an **Agile Iterative & Incremental** model organized into short feature-branch increments (Core Persistence -> Design Patterns -> Pricing Refinements -> Services/API/UI -> Testing & CI -> Documentation). Unlike Waterfall, which locks design upfront, Agile allowed us to reject an early hardcoded pricing prototype (PR #2), refactor cleanly to the Strategy pattern (PR #3), handle concurrent pricing rule updates via conflict resolution (PR #4–#5), and validate every increment continuously through TDD and GitHub Actions CI.

---

## 2. Design Patterns & UML Class Diagram

We implemented **4 GoF design patterns across all 3 categories**:

| Pattern | Category | Problem Solved | Alternative Rejected |
|---------|----------|----------------|----------------------|
| **Factory Method** (`TicketFactory`) | Creational | Encapsulates creation of `StandardTicket`, `VIPTicket`, and `StudentTicket` with distinct code prefixes, pricing multipliers, and perks. | **Rejected:** Hardcoding `if ticket_type == ...` inside `RegistrationService`, which couples booking orchestration to every ticket tier and violates OCP. |
| **Adapter** (`StripePaymentAdapter`, `BkashPaymentAdapter`) | Structural | Normalizes incompatible third-party SDK signatures (Stripe cents-based `create_charge` vs. bKash string-based `execute_payment`) into one `PaymentProcessor.charge()` interface. | **Rejected:** Calling vendor SDKs directly inside `PaymentService`, which would require rewriting service and test code whenever a new gateway is added. |
| **Strategy** (`PricingStrategy` & `PricingContext`) | Behavioral | Allows runtime selection of interchangeable pricing policies (`Regular`, `EarlyBird`, `Student`, `Group`) with clean unit testability. | **Rejected:** Monolithic `if/elif` discount helper (explicitly demonstrated and rejected in **PR #2**), which becomes brittle as promo rules evolve. |
| **Observer** (`EventNotifier` & `NotificationObserver`) | Behavioral | Decouples booking/cancellation workflows from delivery channels (`Email`, `SMS`, `In-App Audit`) so channels can subscribe/unsubscribe dynamically. | **Rejected:** Hardcoding direct email/SMS calls inside `RegistrationService`, which tightly couples core booking logic to notification side effects. |

### UML Class Diagram

```mermaid
classDiagram
    class Ticket {
        <<abstract>>
        +build(base_price: float) TicketSpec
    }
    class StandardTicket
    class VIPTicket
    class StudentTicket
    class TicketFactory {
        +create_ticket(ticket_type: str, base_price: float) TicketSpec
    }
    Ticket <|-- StandardTicket
    Ticket <|-- VIPTicket
    Ticket <|-- StudentTicket
    TicketFactory ..> Ticket : creates

    class PricingStrategy {
        <<abstract>>
        +name: str
        +calculate_total(unit_price: float, quantity: int) float
    }
    class RegularPricing
    class EarlyBirdPricing
    class StudentDiscountPricing {
        +DISCOUNT_RATE: float = 0.25
        +MAX_DISCOUNT_AMOUNT: float = 500.0
    }
    class GroupDiscountPricing
    class PricingContext {
        +resolve(strategy_name: str) PricingStrategy
        +compute(strategy_name: str, unit_price: float, quantity: int) float
    }
    PricingStrategy <|-- RegularPricing
    PricingStrategy <|-- EarlyBirdPricing
    PricingStrategy <|-- StudentDiscountPricing
    PricingStrategy <|-- GroupDiscountPricing
    PricingContext o-- PricingStrategy

    class PaymentProcessor {
        <<abstract>>
        +charge(amount: float, currency: str, user_email: str) PaymentResult
    }
    class StripePaymentAdapter
    class BkashPaymentAdapter
    class StripeSDKClient
    class BkashSDKClient
    PaymentProcessor <|-- StripePaymentAdapter
    PaymentProcessor <|-- BkashPaymentAdapter
    StripePaymentAdapter --> StripeSDKClient
    BkashPaymentAdapter --> BkashSDKClient

    class NotificationObserver {
        <<abstract>>
        +channel: str
        +update(event: NotificationEvent) str
    }
    class EmailNotificationObserver
    class SMSNotificationObserver
    class InAppAuditObserver
    class EventNotifier {
        +subscribe(observer: NotificationObserver)
        +unsubscribe(observer: NotificationObserver)
        +notify(event: NotificationEvent)
    }
    NotificationObserver <|-- EmailNotificationObserver
    NotificationObserver <|-- SMSNotificationObserver
    NotificationObserver <|-- InAppAuditObserver
    EventNotifier o-- NotificationObserver

    class RegistrationService
    class PaymentService
    class NotificationService
    RegistrationService --> TicketFactory
    RegistrationService --> PricingContext
    RegistrationService --> PaymentService
    RegistrationService --> NotificationService
    PaymentService --> PaymentProcessor
    NotificationService --> EventNotifier
```

---

## 3. Software Testing & Coverage Summary

- **TDD Approach:** Core persistence (`tests/test_repositories.py`) and design patterns (`tests/test_patterns.py`) were developed test-first alongside each feature branch before building the API and UI layers.
- **Mock Isolation (`tests/test_services_mocked.py` & `tests/test_patterns.py`):** `unittest.mock.MagicMock` isolates SQLite repositories, Stripe/bKash SDK clients, and external Email/SMS senders so unit tests run deterministically in milliseconds with zero external side effects.
- **API & OpenAPI Contract Tests (`tests/test_api.py`):** Verifies the complete lifecycle (user registration, role enforcement, booking, waitlist overflow, cancellation, analytics, and `/openapi.json`, `/docs`, `/redoc`).
- **Selenium E2E Test (`tests/test_e2e_selenium.py`):** Launches a live `uvicorn` server with an isolated SQLite DB and drives headless Chrome through registering an organizer, publishing an event, booking a VIP Early-Bird ticket via Stripe, and asserting updated live KPI counters and Observer logs.
- **Continuous Integration (`.github/workflows/ci.yml`):** GitHub Actions runs Ruff linting, `pytest --cov=app --cov-fail-under=85`, OpenAPI export verification, and headless Chrome Selenium E2E tests on every push and PR.

### Coverage Summary (`pytest -m "not e2e" --cov=app`)

| Module | Statements | Missed | Coverage |
|--------|------------|--------|----------|
| `app/database.py` | 18 | 0 | **100%** |
| `app/models.py` | 108 | 0 | **100%** |
| `app/patterns/ticket_factory.py` | 34 | 0 | **100%** |
| `app/patterns/notification_observer.py` | 59 | 0 | **100%** |
| `app/patterns/payment_adapter.py` | 44 | 4 | **91%** |
| `app/patterns/pricing_strategy.py` | 57 | 4 | **93%** |
| `app/repositories.py` | 118 | 6 | **95%** |
| `app/services/analytics_service.py` | 28 | 0 | **100%** |
| `app/services/payment_service.py` | 14 | 0 | **100%** |
| `app/services/user_service.py` | 20 | 0 | **100%** |
| `app/services/event_service.py` | 39 | 3 | **92%** |
| `app/services/notification_service.py` | 22 | 2 | **91%** |
| `app/services/registration_service.py` | 60 | 4 | **93%** |
| `app/main.py` | 114 | 11 | **90%** |
| **TOTAL** | **735** | **34** | **95%** |

*(17/17 unit, mock, and API tests passed + 1/1 Selenium E2E browser test passed in GitHub Actions CI.)*

---

## 4. Configuration Management (Git & GitHub Workflow)

### 4.1 Branch Naming & Commit Convention
- All work was performed on feature branches following `feature/<topic>` naming.
- Commits follow Conventional Commits (`chore:`, `feat:`, `fix:`, `test:`, `merge:`, `docs:`).

### 4.2 Pull Request History
| PR | Branch | Outcome | Review Summary |
|----|--------|---------|----------------|
| **#1** | `feature/core-models-and-db` | **Accepted & Merged** | SQLite schema, Pydantic models, repositories, and TDD tests verified. |
| **#2** | `feature/hardcoded-pricing` | **Rejected & Closed** | Architecture review rejected monolithic `if/elif` pricing for violating OCP; requested Strategy pattern. |
| **#3** | `feature/design-patterns` | **Accepted & Merged** | Implemented Factory Method, Adapter, Strategy, and Observer with mocked TDD tests. |
| **#4** | `feature/student-discount-boost` | **Accepted & Merged** | Increased RUET student discount rate from 20% to 25%. |
| **#5** | `feature/student-discount-cap` | **Accepted & Merged (Conflict Resolved)** | Added BDT 500 student discount cap and resolved content merge conflict with PR #4. |
| **#6** | `feature/services-api-and-ui` | **Revised, Accepted & Merged** | Review requested email normalization & double-cancel guard; revised in commit `4974529` and merged. |
| **#7** | `feature/testing-and-ci` | **Accepted & Merged** | Added mocked service tests, API tests, Selenium E2E, and GitHub Actions CI (all checks green). |
| **#8** | `feature/docs-and-report` | **Accepted & Merged** | Added README, Project Report, Learning Log, and Reflection Essay. |

### 4.3 Merge Conflict & Resolution Log
- **How the conflict happened:** Two parallel branches (`feature/student-discount-boost` and `feature/student-discount-cap`) were created from the same base commit (`d8bfe1d`). PR #4 merged `DISCOUNT_RATE = 0.25` into `main`, while `feature/student-discount-cap` modified the exact same block in `app/patterns/pricing_strategy.py` to add `MAX_DISCOUNT_AMOUNT = 500.0`.
- **Conflict encountered:** Running `git merge main` on `feature/student-discount-cap` produced:
  `CONFLICT (content): Merge conflict in app/patterns/pricing_strategy.py` inside `StudentDiscountPricing`.
- **How it was resolved:** Inspected the `<<<<<<< HEAD` / `=======` / `>>>>>>> main` markers, combined both valid business rules (`DISCOUNT_RATE = 0.25` from `main` AND `MAX_DISCOUNT_AMOUNT = 500.0` from `feature/student-discount-cap`), added a regression unit test asserting that a BDT 4000 student order is capped at BDT 500 discount (`3500.0`), verified all tests passed with `pytest`, and committed the merge resolution (`38ed450`) before merging PR #5.

---

## 5. Self-Directed New Tool: Swagger / OpenAPI 3.1

- **Why chosen:** CampusEventHub exposes 11 REST endpoints across 6 modules. Maintaining manual API docs quickly drifts out of sync with code. **Swagger / OpenAPI 3.1** (integrated via FastAPI and Pydantic v2) turns typed code into a single source of truth that generates interactive Swagger UI (`/docs`), ReDoc (`/redoc`), and a machine-readable `docs/openapi.json` contract.
- **Comparison with an alternative:** Compared against **manually maintained Postman collections**. While Postman is great for ad-hoc manual requests, collections must be updated by hand whenever a field or enum changes, causing documentation drift. OpenAPI 3.1 regenerates automatically from code, validates in CI (`scripts/export_openapi.py` + `tests/test_api.py`), and can even be imported into Postman if needed.
- **Real use in the project:** Defined `OPENAPI_TAGS`, Pydantic `Field(..., examples=[...])`, explicit HTTP status codes, and response models across all 6 modules, exported `docs/openapi.json`, and verified contract integrity in CI.

---

## 6. AI Usage Disclosure

In accordance with the CSE 3206 assignment policy: AI assistance (Antigravity coding assistant) was used during development to scaffold boilerplate code, refine test cases, structure documentation, and streamline GitHub CLI workflows. Every architectural decision, design pattern, test case, merge conflict resolution, and line of code has been reviewed and understood by the student for live demonstration and viva defense.
