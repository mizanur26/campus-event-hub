# CampusEventHub — Campus Event & Ticketing System

**CSE 3206 – Software Engineering Sessional (22 Series)**  
Department of Computer Science & Engineering, Rajshahi University of Engineering & Technology (RUET)

A full-stack campus event & ticketing application built following the complete Software Development Lifecycle (SDLC), featuring:
- **6 Functional Modules** (Events, Users & Roles, Ticket Registrations, Payments & Discounts, Notifications, Analytics)
- **4 Design Patterns** across all 3 GoF categories (Factory Method, Adapter, Strategy, Observer)
- **TDD Unit Tests, Mocks, and Selenium E2E Tests** with coverage reporting
- **Swagger / OpenAPI 3.1** (self-directed new tool)
- **GitHub Actions CI/CD** & structured Git branch/PR workflow

## Quick Start

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

- Web UI: `http://127.0.0.1:8000`
- Swagger UI (OpenAPI): `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`
