# EHIA Clinic Management System - Project Plan

## 1. High-Level Architecture

The system follows a modern, containerized, 3-tier architecture:

```mermaid
graph TD
    Client[Client: Web/Mobile/Postman] -->|HTTP/REST| API[FastAPI Application Container]
    API -->|SQLAlchemy/AsyncPG| DB[(PostgreSQL 16 Container)]
    API -->|Logging/Auth| Internal[Internal Services: JWT, Logging]
```

-   **Backend Framework**: FastAPI (Python 3.12) for high performance and auto-generated documentation.
-   **Database**: PostgreSQL 16, interacted with via SQLModel (Pydantic + SQLAlchemy Core).
-   **Authentication**: Stateless JWT (JSON Web Tokens) with `OAuth2PasswordBearer`.
-   **Containerization**: Docker & Docker Compose for reproducible environments.
-   **Migration**: Alembic for database schema version control.

---

## 2. Database Schema (SQLModel)

All models inherit from `SQLModel`.

### 2.1 Core Models

**User (Staff)**
-   `id`: int (PK)
-   `username`: str (unique, index)
-   `password_hash`: str
-   `full_name`: str
-   `role`: str (e.g., "admin", "receptionist")
-   `is_active`: bool

**Department**
-   `id`: int (PK)
-   `name`: str (unique)
-   `description`: str | None
-   `is_active`: bool
-   *Relationships*: `doctors`, `visits`, `transactions`

**Doctor**
-   `id`: int (PK)
-   `name`: str
-   `specialization`: str
-   `department_id`: int (FK -> Department.id)
-   `is_active`: bool
-   *Relationships*: `department`, `visits`

**Patient**
-   `id`: int (PK)
-   `first_name`: str
-   `last_name`: str
-   `phone`: str (index)
-   `gender`: str
-   `age`: int
-   `address`: str | None
-   `prepaid_balance`: int (Number of sessions remaining)
-   `created_at`: datetime
-   *Relationships*: `visits`, `transactions`

### 2.2 Operational Models

**Visit (Queue/Turn)**
-   `id`: int (PK)
-   `date`: date (index)
-   `turn_number`: int
-   `patient_id`: int (FK -> Patient.id)
-   `doctor_id`: int (FK -> Doctor.id)
-   `department_id`: int (FK -> Department.id)
-   `status`: str (enum: PENDING, COMPLETED, CANCELLED)
-   `is_prepaid_used`: bool (True if deducted from package)
-   `created_at`: datetime

**Transaction (Financial)**
-   `id`: int (PK)
-   `type`: str (enum: CASH_IN, PACKAGE_PURCHASE, REFUND, TRANSFER_OUT)
-   `amount`: Decimal (10, 2)
-   `patient_id`: int | None (FK -> Patient.id)
-   `department_id`: int | None (FK -> Department.id)
-   `description`: str
-   `created_by`: int (FK -> User.id)
-   `timestamp`: datetime

---

## 3. Full API Endpoints List

### Authentication
-   `POST /auth/login` (Body: username, password) -> `{access_token}`

### Departments
-   `GET /departments/` -> `List[DepartmentRead]`
-   `POST /departments/` -> `DepartmentRead`
-   `PUT /departments/{id}`
-   `GET /departments/{id}/stats` (Income reports)

### Doctors
-   `GET /doctors/`
-   `POST /doctors/`
-   `GET /doctors/{id}/stats` (Patient/Visit counts)

### Patients
-   `GET /patients/` (Query: search, offset, limit)
-   `POST /patients/`
-   `GET /patients/{id}` (Includes profile, current prepaid balance)
-   `GET /patients/{id}/history` (Financial & Visit history)

### Visits (Queue Management)
-   `POST /visits/` (Check-in/Create Turn)
    -   *Logic*: Assigns next turn number for dept/today. Handles prepaid deduction logic.
-   `GET /visits/today` (Grouped by Department)
-   `PATCH /visits/{id}/status`

### Financials
-   `POST /finance/transaction` (Record generic Cash In/Out)
-   `POST /finance/purchase-package` (Buy sessions -> Updates Patient.prepaid_balance + Creates Transaction)
-   `POST /finance/refund` (Refund unused sessions -> Updates Patient - Creates Transaction)
-   `POST /finance/transfer` (Safe to Bank -> Creates Transaction)
-   `GET /finance/safe-balance` (Real-time calculation)
-   `GET /finance/reports/income` (Filtered by date/dept)

---

## 4. Business Rules Document

1.  **Turn Management**:
    -   **Scope**: Per Department, Per Day.
    -   **Logic**: On `POST /visits/`, query `MAX(turn_number)` for `current_date` AND `department_id`.
    -   **Next Turn**: If no visits yet, turn is 1. Else, `max + 1`.
    -   **Reset**: Implicitly handled by filtering by `date=today`.

2.  **Prepaid Packages**:
    -   **Purchase**: Patient pays `X` amount for `Y` sessions. `Transaction` recorded (Income). `Patient.prepaid_balance` incremented by `Y`.
    -   **Usage**: When booking a visit (`POST /visits/`), if `Patient.prepaid_balance > 0`, system asks/defaults to use prepaid.
    -   **Deduction**: `Patient.prepaid_balance` decrements by 1. `Visit.is_prepaid_used` = True. No financial `Transaction` generated for the visit itself (revenue was recognized at package purchase).

3.  **Safe Balance**:
    -   `SUM(CASH_IN)` + `SUM(PACKAGE_PURCHASE)` - `SUM(REFUND)` - `SUM(TRANSFER_OUT)`.

4.  **Refunds**:
    -   Calculate `amount_per_session` (simplified or tracked).
    -   Refund = `unused_sessions * rate`.
    -   `Transaction` type `REFUND`. `Patient.prepaid_balance` reduced.

---

## 5. Folder Structure

```text
Backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # App entry point
│   ├── core/
│   │   ├── config.py        # Env vars (Settings)
│   │   ├── security.py      # JWT logic
│   │   └── db.py            # DB Session/Engine
│   ├── models/              # SQLModel classes
│   │   ├── user.py
│   │   ├── patient.py
│   │   ├── department.py
│   │   ├── visit.py
│   │   └── transaction.py
│   ├── schemas/             # Pydantic schemas (Req/Res)
│   ├── api/                 # Route handlers
│   │   ├── v1/
│   │   │   ├── auth.py
│   │   │   ├── patients.py
│   │   │   ├── visits.py
│   │   │   └── finance.py
│   └── services/            # Complex business logic (Queue, Calc)
├── alembic/                 # Migrations
├── tests/
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

---

## 6. Docker Setup

-   **Dockerfile**:
    -   Base: `python:3.12-slim`.
    -   Multi-stage build (builder vs runner) to keep image small.
    -   Installs dependencies via `poetry` or `pip`.
    -   Entrypoint runs migrations (`alembic upgrade head`) then starts `uvicorn`.

-   **docker-compose.yml**:
    -   **db**: Image `postgres:16-alpine`. Environment vars for user/pass/db. Volume `pgdata:/var/lib/postgresql/data` for persistence.
    -   **backend**: Builds from `.`. Depends on `db`. Ports `8000:8000`. Volume `./app:/app/app` for hot-reloading in dev.

---

## 7. Git & PR Strategy

-   **Main Branch**: `main` (Production ready).
-   **Feature Branches**: `feat/auth`, `feat/patient-crud`, `fix/turn-logic`.
-   **Commit Style**: Conventional Commits (e.g., `feat: add patient list endpoint`, `fix: reset turn counter`).
-   **Workflow**:
    1.  Create branch.
    2.  Implement atomic change.
    3.  Commit.
    4.  Push.
    5.  "Create PR" (Simulated by asking for review).

---

## 8. Step-by-Step Implementation Plan

### Phase 1: Foundation & Auth
1.  **Project Skeleton**: Setup folders, `pyproject.toml`, Docker config.
2.  **Database Core**: Setup `SQLModel` engine, `Alembic` config.
3.  **Authentication**: Implement `User` model, JWT utility, Login endpoint.

### Phase 2: Core Clinic Data
4.  **Departments & Doctors**: Models, CRUD endpoints.
5.  **Patients**: Model, CRUD, Search.

### Phase 3: The Queue (Visits)
6.  **Visit Model**: DB schema.
7.  **Turn Logic**: Service to calculate next turn number safely.
8.  **Visit Endpoints**: Create visit, List today's queue.

### Phase 4: Financial Engine
9.  **Transactions**: Model & Basic CRUD.
10. **Packages**: Logic for purchasing and incrementing balance.
11. **Deduction**: Update Visit creation to handle prepaid.
12. **Refunds & Transfers**: Endpoints.

### Phase 5: Reporting & Final Polish
13. **Reports**: Income aggregations.
14. **Cleanup**: Comments, README, final Docker check.

