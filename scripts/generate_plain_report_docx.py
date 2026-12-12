"""Generate a plain, black-and-white academic Word (.docx) report for CSE 3206."""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt, RGBColor

BLACK = RGBColor(0, 0, 0)


def _set_run_font(run, name: str = "Times New Roman", size: float = 11, bold: bool = False, italic: bool = False) -> None:
    run.font.name = name
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = BLACK


def add_title_block(doc: Document) -> None:
    lines = [
        ("Rajshahi University of Engineering & Technology", 13, True),
        ("Department of Computer Science & Engineering", 12, True),
        ("CSE 3206 - Software Engineering Sessional (22 Series)", 11, True),
        ("Project Report, Learning Log, and Reflection Essay", 14, True),
    ]
    for text, size, bold in lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        run = p.add_run(text)
        _set_run_font(run, size=size, bold=bold)

    p_space = doc.add_paragraph()
    p_space.paragraph_format.space_after = Pt(4)

    meta = [
        ("Project Title:", "CampusEventHub - Campus Event & Ticketing System"),
        ("Student Name:", "Md. Mizanur Rahman"),
        ("GitHub Repository:", "https://github.com/mizanur26/campus-event-hub"),
        ("Self-Directed New Tool:", "Swagger / OpenAPI 3.1"),
    ]
    for label, value in meta:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(2)
        r1 = p.add_run(f"{label} ")
        _set_run_font(r1, size=11, bold=True)
        r2 = p.add_run(value)
        _set_run_font(r2, size=11, bold=False)


def add_h1(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    _set_run_font(run, size=12.5, bold=True)


def add_h2(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    _set_run_font(run, size=11.5, bold=True)


def add_body(doc: Document, text: str, space_after: float = 5) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    run = p.add_run(text)
    _set_run_font(run, size=11)


def add_bullet(doc: Document, lead: str, text: str) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(1)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.15
    if lead:
        r1 = p.add_run(f"{lead} ")
        _set_run_font(r1, size=11, bold=True)
    r2 = p.add_run(text)
    _set_run_font(r2, size=11)


def add_mono_block(doc: Document, text: str, font_size: float = 8.5) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.0
    run = p.add_run(text.strip("\n"))
    _set_run_font(run, name="Courier New", size=font_size)


def add_plain_table(doc: Document, headers: list[str], rows: list[list[str]]) -> None:
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for idx, h in enumerate(headers):
        cell = table.rows[0].cells[idx]
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(h)
        _set_run_font(run, size=10, bold=True)

    for r_idx, row_data in enumerate(rows, start=1):
        for c_idx, val in enumerate(row_data):
            cell = table.rows[r_idx].cells[c_idx]
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(val)
            _set_run_font(run, size=9.5)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(3)


def build_report(output_path: Path) -> None:
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Times New Roman"
    normal_style.font.size = Pt(11)
    normal_style.font.color.rgb = BLACK

    # Header / Title Block
    add_title_block(doc)

    # 1. System Overview
    add_h1(doc, "1. Problem Statement and System Overview")
    add_body(
        doc,
        "CampusEventHub is a persistent campus event and ticketing application developed for CSE 3206 "
        "following the full Software Development Lifecycle (SDLC). It is built with Python, FastAPI, "
        "SQLite, and a browser-based Web UI, and is structured into six functional modules:",
    )
    add_plain_table(
        doc,
        ["Module", "File", "Responsibility"],
        [
            ["1. User & Role Management", "app/services/user_service.py", "Register students, organizers, and admins; email normalization and uniqueness."],
            ["2. Event Management", "app/services/event_service.py", "Publish, filter, view, and cancel campus events with organizer role enforcement."],
            ["3. Ticket Registration & Waitlist", "app/services/registration_service.py", "Book Standard/VIP/Student tickets, auto-waitlist when full, handle cancellations."],
            ["4. Payment & Discount Engine", "app/services/payment_service.py", "Apply pricing strategies and process payments via Stripe or bKash adapters."],
            ["5. Notification Service", "app/services/notification_service.py", "Dispatch and store Email, SMS, and In-App notifications via Observer pattern."],
            ["6. Analytics & Reporting", "app/services/analytics_service.py", "Compute real-time occupancy rates, waitlisted counts, and revenue per event."],
        ],
    )

    # 2. Requirements and Process Model
    add_h1(doc, "2. Requirements and Process Model")
    add_h2(doc, "2.1 Functional Requirements")
    add_bullet(doc, "FR-1 (Users):", "Users can register with name, unique normalized email, role (student, organizer, admin), and optional student ID.")
    add_bullet(doc, "FR-2 (Events):", "Organizers and admins can publish and cancel events; students cannot publish events (HTTP 403). Events can be filtered by category.")
    add_bullet(doc, "FR-3 (Tickets):", "Users can book standard, vip, or student tickets and receive unique ticket codes with tier-specific perks.")
    add_bullet(doc, "FR-4 (Waitlist):", "When confirmed seats plus requested quantity exceed capacity, registrations are automatically placed on the waitlist without charging payment.")
    add_bullet(doc, "FR-5 (Pricing & Payments):", "Totals are calculated using selectable pricing strategies (regular, early_bird, student, group) and processed via bKash or Stripe.")
    add_bullet(doc, "FR-6 (Notifications):", "Confirmations, waitlists, and cancellations trigger Email, SMS, and In-App notifications saved in SQLite.")
    add_bullet(doc, "FR-7 (Analytics):", "Organizers can view campus-wide totals and per-event occupancy percentage and revenue.")

    add_h2(doc, "2.2 Non-Functional Requirements")
    add_bullet(doc, "NFR-1 (Persistence):", "All records are stored persistently in SQLite with foreign-key constraints enabled.")
    add_bullet(doc, "NFR-2 (Extensibility):", "New ticket types, discount strategies, payment providers, or notification channels can be added without modifying core services.")
    add_bullet(doc, "NFR-3 (Reliability):", "Automated unit, mock, API, and Selenium E2E tests run in GitHub Actions CI with 95% line coverage.")
    add_bullet(doc, "NFR-4 (API Documentation):", "All 11 REST endpoints are automatically documented in OpenAPI 3.1 (/docs, /redoc, and docs/openapi.json).")

    add_h2(doc, "2.3 User Stories")
    add_bullet(doc, "US-1:", "As an organizer, I want to publish campus events with capacity and base price so students can book seats online.")
    add_bullet(doc, "US-2:", "As a student, I want to apply my student discount and pay with bKash so I get my subsidized ticket immediately.")
    add_bullet(doc, "US-3:", "As a student, I want to be automatically waitlisted when an event is full so I am not charged prematurely.")
    add_bullet(doc, "US-4:", "As an attendee, I want confirmation notifications logged automatically so I keep my ticket code.")
    add_bullet(doc, "US-5:", "As an organizer, I want an analytics summary of occupancy and revenue so I can evaluate event turnout.")

    add_h2(doc, "2.4 Simple Prototype / Wireframe Mock-up")
    add_mono_block(
        doc,
        """
+-----------------------------------------------------------------------+
| CampusEventHub [CSE 3206 - RUET]          [Swagger UI]   [ReDoc]      |
+-----------------------------------------------------------------------+
| [ Total Events ] [ Users ] [ Confirmed Bookings ] [ Revenue (BDT) ]   |
+-----------------------------------------------------------------------+
| [ 1. Register User ] | [ 2. Publish Event ]   | [ 3. Book Ticket ]    |
|  Name / Email / Role |  Title / Description   |  Event / Attendee     |
|  Student ID          |  Category / Venue      |  Tier / Strategy      |
|  [ Register User ]   |  Capacity / Price / Org|  Qty / bKash|Stripe   |
|                      |  [ Publish Event ]     |  [ Confirm & Pay ]    |
+-----------------------------------------------------------------------+
| [ Published Campus Events ]       | [ Recent Notifications Log ]      |
|  - RUET CSE Fest 2026 (1/100)     |  - [EMAIL] Confirmed VIP-...      |
|  - RUET AI Summit 2026 (2/2)      |  - [SMS]   Confirmed VIP-...      |
+-----------------------------------------------------------------------+
""",
    )
    add_body(doc, "The live implementation of this wireframe is served at http://127.0.0.1:8000/ (app/static/index.html).")

    add_h2(doc, "2.5 Chosen Process Model: Agile (Iterative and Incremental)")
    add_body(
        doc,
        "An Agile iterative and incremental model was selected over Waterfall. Development was divided "
        "into focused feature-branch increments: (1) core persistence and models, (2) design patterns, "
        "(3) pricing rule refinements, (4) service modules, FastAPI endpoints, and Web UI, (5) automated "
        "testing and CI, and (6) documentation. This allowed rejecting an early hardcoded pricing "
        "prototype in PR #2, refactoring cleanly to the Strategy pattern in PR #3, and verifying every "
        "increment continuously with TDD and GitHub Actions CI.",
    )

    # 3. Design Patterns and UML
    add_h1(doc, "3. Design Patterns and UML Class Diagram")
    add_body(doc, "Four GoF design patterns spanning all three categories (Creational, Structural, Behavioral) were implemented:")
    add_plain_table(
        doc,
        ["Pattern & Category", "Problem Solved", "Alternative Rejected"],
        [
            [
                "Factory Method\n(Creational)\nTicketFactory",
                "Encapsulates creation of StandardTicket, VIPTicket, and StudentTicket with distinct prefixes, price multipliers, and perks.",
                "Hardcoding if/elif ticket instantiation directly inside RegistrationService, which violates Open/Closed Principle.",
            ],
            [
                "Adapter\n(Structural)\nStripePaymentAdapter,\nBkashPaymentAdapter",
                "Unifies incompatible third-party SDK APIs (Stripe cents-based create_charge vs. bKash string-based execute_payment) behind PaymentProcessor.",
                "Calling third-party payment SDKs directly inside PaymentService, tightly coupling business logic to a single vendor.",
            ],
            [
                "Strategy\n(Behavioral)\nPricingStrategy",
                "Allows runtime switching of Regular, EarlyBird, Student (25%, capped at BDT 500), and Group (5+ tickets) discount policies.",
                "Monolithic if/elif pricing helper (explicitly prototyped and rejected during review in PR #2).",
            ],
            [
                "Observer\n(Behavioral)\nEventNotifier",
                "Decouples booking and cancellation workflows from Email, SMS, and In-App notification channels.",
                "Directly calling email and SMS functions inside RegistrationService, causing tight coupling and harder unit testing.",
            ],
        ],
    )

    add_h2(doc, "3.1 UML Class Diagram")
    add_mono_block(
        doc,
        """
+------------------------+         +-----------------------------------+
| <<abstract>> Ticket    |         | <<abstract>> PricingStrategy      |
| +build(base_price)     |         | +name: str                        |
+-----------+------------+         | +calculate_total(unit, qty): float|
            ^                      +-----------------+-----------------+
   +--------+--------+                               ^
   |        |        |              +---------+------+------+---------+
[Standard] [VIP] [Student]          |         |             |         |
   ^                           [Regular] [EarlyBird]   [Student]  [Group]
   | (creates)                                              ^
+--+---------------------+         +------------------------+----------+
|     TicketFactory      |         |          PricingContext           |
| +create_ticket(t, p)   |         | +resolve(name) / +compute(...)    |
+------------------------+         +-----------------------------------+
            ^                                       ^
            |                                       |
            +-------------------+-------------------+
                                |
                    +-----------+-----------+
                    |  RegistrationService  |
                    | +register(payload)    |
                    | +cancel_registration()|
                    +-----+-----------+-----+
                          |           |
           +--------------+           +--------------+
           v                                         v
+----------+-------------+               +-----------+--------------+
|     PaymentService     |               |   NotificationService    |
| +process_payment(...)  |               | +dispatch(...)           |
+----------+-------------+               +-----------+--------------+
           |                                         |
           v                                         v
+----------+-------------+               +-----------+--------------+
| <<abstract>>           |               |      EventNotifier       |
| PaymentProcessor       |               | +subscribe(observer)     |
| +charge(amt, cur, mail)|               | +notify(event)           |
+----------+-------------+               +-----------+--------------+
           ^                                         | notifies
     +-----+-----+                                   v
     |           |                       +-----------+--------------+
[StripeAdapter] [BkashAdapter]           | <<abstract>>             |
     |           |                       | NotificationObserver     |
     v           v                       | +update(event): str      |
[StripeSDK]  [BkashSDK]                  +-----------+--------------+
                                                     ^
                                       +-------------+-------------+
                                       |             |             |
                                [EmailObserver] [SMSObserver] [InAppObserver]
""",
        font_size=8.0,
    )

    # 4. Software Testing
    add_h1(doc, "4. Software Testing and Coverage Summary")
    add_bullet(doc, "TDD Unit Tests:", "Repository persistence (tests/test_repositories.py) and all four design patterns (tests/test_patterns.py) were developed test-first.")
    add_bullet(doc, "Mock Isolation:", "tests/test_services_mocked.py and tests/test_patterns.py use unittest.mock.MagicMock to isolate SQLite repositories, Stripe/bKash SDKs, and Email/SMS senders.")
    add_bullet(doc, "API & OpenAPI Contract Tests:", "tests/test_api.py validates the full event-ticketing lifecycle, HTTP 400/403/404 errors, waitlist overflow, analytics, and /openapi.json, /docs, /redoc.")
    add_bullet(doc, "Selenium E2E Test:", "tests/test_e2e_selenium.py runs headless Chrome against a live FastAPI server to register an organizer, publish an event, book a VIP Early-Bird ticket via Stripe, and verify live KPI and Observer updates.")
    add_bullet(doc, "CI Pipeline:", ".github/workflows/ci.yml runs Ruff linting, pytest with >=85% coverage gate, OpenAPI export, and Selenium E2E on every push and pull request.")

    add_h2(doc, "4.1 Test Coverage Summary (pytest -m 'not e2e' --cov=app)")
    add_plain_table(
        doc,
        ["Module", "Statements", "Missed", "Coverage"],
        [
            ["app/database.py", "18", "0", "100%"],
            ["app/models.py", "108", "0", "100%"],
            ["app/patterns/ticket_factory.py", "34", "0", "100%"],
            ["app/patterns/notification_observer.py", "59", "0", "100%"],
            ["app/patterns/payment_adapter.py", "44", "4", "91%"],
            ["app/patterns/pricing_strategy.py", "57", "4", "93%"],
            ["app/repositories.py", "118", "6", "95%"],
            ["app/services/analytics_service.py", "28", "0", "100%"],
            ["app/services/payment_service.py", "14", "0", "100%"],
            ["app/services/user_service.py", "20", "0", "100%"],
            ["app/services/event_service.py", "39", "3", "92%"],
            ["app/services/notification_service.py", "22", "2", "91%"],
            ["app/services/registration_service.py", "60", "4", "93%"],
            ["app/main.py", "114", "11", "90%"],
            ["TOTAL", "735", "34", "95%"],
        ],
    )
    add_body(doc, "Result: 17/17 unit, mock, and API tests passed (95% line coverage), plus 1/1 Selenium E2E browser test passed in GitHub Actions CI.")

    # 5. Configuration Management
    add_h1(doc, "5. Configuration Management (Git and GitHub)")
    add_body(
        doc,
        "All development used feature branches named feature/<topic> and Conventional Commits "
        "(chore:, feat:, fix:, test:, merge:, docs:). Eight pull requests were created and reviewed on GitHub:",
    )
    add_plain_table(
        doc,
        ["PR", "Branch", "Status", "Review Outcome"],
        [
            ["#1", "feature/core-models-and-db", "Accepted & Merged", "SQLite schema, Pydantic models, repositories, and TDD tests approved."],
            ["#2", "feature/hardcoded-pricing", "Rejected & Closed", "Rejected in review: monolithic if/elif pricing violates OCP; replaced by PR #3."],
            ["#3", "feature/design-patterns", "Accepted & Merged", "Factory Method, Adapter, Strategy, and Observer with mocked TDD tests approved."],
            ["#4", "feature/student-discount-boost", "Accepted & Merged", "Increased student discount rate from 20% to 25%."],
            ["#5", "feature/student-discount-cap", "Accepted & Merged", "Added BDT 500 discount cap and resolved merge conflict with PR #4."],
            ["#6", "feature/services-api-and-ui", "Revised & Merged", "Review requested email normalization and double-cancel guard; fixed in commit 4974529."],
            ["#7", "feature/testing-and-ci", "Accepted & Merged", "Added mocked service tests, API tests, Selenium E2E, and GitHub Actions CI."],
            ["#8", "feature/docs-and-report", "Accepted & Merged", "Added README, Project Report, Learning Log, and Reflection Essay."],
        ],
    )

    add_h2(doc, "5.1 Merge Conflict and Resolution Note")
    add_body(
        doc,
        "Two parallel branches (feature/student-discount-boost and feature/student-discount-cap) were "
        "branched from the same main commit (d8bfe1d). PR #4 merged DISCOUNT_RATE = 0.25 into main, "
        "while feature/student-discount-cap modified the same class block in app/patterns/pricing_strategy.py "
        "to add MAX_DISCOUNT_AMOUNT = 500.0. Running 'git merge main' on feature/student-discount-cap "
        "triggered a content conflict in StudentDiscountPricing. The conflict was resolved manually by "
        "combining both business rules (25% rate from main and BDT 500 maximum cap from the feature branch), "
        "adding a regression test in tests/test_patterns.py, verifying all tests passed, and committing the "
        "merge resolution (commit 38ed450) in PR #5.",
    )

    # 6. Self-Directed New Tool
    add_h1(doc, "6. Self-Directed New Tool: Swagger / OpenAPI 3.1")
    add_bullet(doc, "Reason for Choice:", "CampusEventHub exposes 11 REST endpoints across 6 modules. OpenAPI 3.1 (via FastAPI and Pydantic v2) makes typed application code the single source of truth for runtime validation, interactive Swagger UI (/docs), ReDoc (/redoc), and machine-readable contract export (docs/openapi.json).")
    add_bullet(doc, "Comparison with an Alternative:", "Compared against manually maintained Postman collections. Manual Postman collections drift out of sync whenever fields or status codes change, whereas OpenAPI 3.1 regenerates automatically from code and is verified continuously in CI.")
    add_bullet(doc, "Real Use in the Project:", "Configured OPENAPI_TAGS across all 6 modules, added Pydantic Field examples, exported docs/openapi.json via scripts/export_openapi.py, and asserted schema paths and /docs availability in tests/test_api.py and GitHub Actions CI.")

    # 7. Learning Log
    doc.add_page_break()
    add_h1(doc, "7. Self-Directed Learning Log")
    add_plain_table(
        doc,
        ["Session", "Activity & Resource", "Key Takeaway", "Application in Project"],
        [
            [
                "Session 1",
                "OpenAPI 3.1 Specification overview & Swagger UI docs (swagger.io)",
                "Understood paths, components/schemas, tags, and HTTP status code contracts.",
                "Designed the 6-module REST resource structure across 11 endpoints.",
            ],
            [
                "Session 2",
                "FastAPI OpenAPI metadata & Pydantic v2 Field(examples=...) documentation",
                "Learned how Python type hints and Pydantic v2 generate validated JSON Schema automatically.",
                "Added OPENAPI_TAGS, summaries, and RUET campus examples in app/models.py and app/main.py.",
            ],
            [
                "Session 3",
                "Exporting and validating OpenAPI schemas in CI pipelines",
                "Realized API specs stay reliable only when exported and checked automatically in tests and CI.",
                "Built scripts/export_openapi.py -> docs/openapi.json and added assertions in tests/test_api.py and ci.yml.",
            ],
            [
                "Session 4",
                "Interactive endpoint testing via /docs (Swagger UI) and /redoc",
                "Saw how interactive 'Try it out' accelerates frontend-backend debugging and live demos.",
                "Linked /docs and /redoc directly from the Web UI navigation bar.",
            ],
        ],
    )

    # 8. Reflection Essay (524 words)
    add_h1(doc, "8. Reflection Essay")
    essay_paragraphs = [
        "Choosing Swagger / OpenAPI 3.1 as my self-directed software engineering tool fundamentally changed how I approached designing and validating CampusEventHub. In earlier lab tasks, I documented APIs informally in text files or tested endpoints manually with ad-hoc HTTP requests. That approach always broke down as soon as a request field, enum value, or status code changed. Because CampusEventHub spans six interconnected modules—user management, event publishing, ticket registration with waitlisting, payment adapters, observer-based notifications, and analytics—I needed a disciplined, machine-readable contract that stayed synchronized with the codebase. I considered maintaining a shared Postman collection instead, but rejected it because Postman collections are manually edited artifacts that silently drift from implementation. OpenAPI 3.1, generated directly from FastAPI route definitions and Pydantic v2 models, solved this by making typed application code the single source of truth for both runtime validation and interactive documentation.",
        "Applying OpenAPI in a real project was not effortless, and three specific challenges taught me practical lessons. First, default auto-generated schemas are noisy and unhelpful without deliberate curation; endpoints initially appeared under a single 'default' group with generic 'string' placeholders. Organizing endpoints into six openapi_tags, adding concise summaries, and annotating Pydantic fields with realistic campus examples transformed /docs into genuinely usable documentation. Second, handling domain exceptions cleanly required mapping service-layer errors (ValueError, LookupError, PermissionError) to accurate HTTP status codes (400, 404, 403) so the documented contract matched actual server behavior. Third, I realized that generating an OpenAPI document locally was not enough—if someone modified a route later without checking the schema, docs/openapi.json could still become stale. Adding scripts/export_openapi.py and contract assertions inside tests/test_api.py and GitHub Actions CI ensured that schema generation and validation run automatically on every pull request.",
        "Evaluating my learning resources honestly revealed a clear contrast in quality. The official FastAPI documentation on metadata, response models, and OpenAPI customization was outstanding: its examples were concise, up to date with Pydantic v2, and immediately applicable. The official OpenAPI 3.1 specification on Swagger's site was valuable as a reference for understanding schema components, though dense for a first-time reader. By contrast, several older blog tutorials I initially consulted were frustrating because they relied on deprecated Pydantic v1 syntax (schema_extra instead of examples), which caused validation warnings until I switched back to official documentation. That experience reinforced a key self-directed learning habit: verify tutorial patterns against primary documentation and automated tests rather than copying snippets blindly.",
        "Looking ahead, the most logical next skill to learn based on lessons from this project is Docker and Containerized Deployment (with PostgreSQL). While SQLite and local virtual environments worked well for rapid TDD, mock isolation, and GitHub Actions CI, moving CampusEventHub toward real campus-wide deployment during major events like RUET CSE Fest would require concurrent database writes, strict environment parity between development and production, and reproducible multi-service orchestration. In addition, I plan to explore OpenAPI-driven client code generation (such as openapi-typescript) so the frontend automatically consumes the exported docs/openapi.json contract with compile-time type safety. Learning Docker Compose to containerize the FastAPI service alongside PostgreSQL—and combining it with automated contract testing and CI/CD pipelines—will build directly on the architecture, design patterns, and self-directed engineering habits I developed throughout CSE 3206.",
    ]
    for para in essay_paragraphs:
        add_body(doc, para, space_after=6)

    # 9. AI Usage Disclosure
    add_h1(doc, "9. AI Usage Disclosure")
    add_body(
        doc,
        "In accordance with the CSE 3206 assignment guidelines, AI assistance (Antigravity coding "
        "assistant) was used during development to scaffold boilerplate code, refine test cases, "
        "format documentation, and streamline GitHub CLI workflows. Every architectural decision, "
        "design pattern, test case, merge conflict resolution, and line of code has been reviewed "
        "and understood by the student for live demonstration and viva defense.",
    )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_path))
    print(f"Generated plain black-and-white report: {output_path}")


if __name__ == "__main__":
    build_report(Path("docs/CSE3206_Project_Report_CampusEventHub.docx"))
