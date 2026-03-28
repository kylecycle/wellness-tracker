# Project: Family Medication & Wellness Tracker

## Overview
Build a self-hosted web application for a single family (MVP) to track:
- Daily medication adherence
- Custom daily activities/items
- Mood and activity levels
- Journal entries
- Historical trends (daily, weekly, monthly)
- PDF export of logs

The system must be designed for **future multi-family support**, but initially deployed for a **single family via Docker Compose**.

---

## Core Principles
- Use **clean, boring, readable code**
- Follow **OOP and standard design patterns**
- Use **Test Driven Development (TDD)**
- Prefer **clarity over cleverness**
- Ensure **modular architecture**
- Design for **future extensibility**

---

## Tech Stack

### Backend
- Python 3.12+
- FastAPI
- SQLAlchemy (ORM)
- Alembic (migrations)
- Pydantic (validation)
- SQLite (WAL mode enabled)
- WeasyPrint (PDF generation)

### Frontend
- React 19 (functional components)
- Vite (dev server + production build)
- React Router v7 (tab/page navigation)
- TanStack Query v5 (React Query) — data fetching, caching, loading/error states
- Tailwind CSS
- Mobile-first responsive design
- Simple icon usage (Heroicons or similar)

### Infrastructure
- Docker Compose (separate dev and production configurations)
- VSCode Dev Container for local development
- Reverse proxy compatibility (subdomain routing)
- Persistent volume for SQLite

---

## Architecture

### High-Level Structure

```
wellness-tracker/
├── .devcontainer/
│   └── devcontainer.json          # VSCode Dev Container config
├── backend/
│   ├── api/              # FastAPI routers (one file per resource)
│   ├── services/         # Business logic, aggregations
│   ├── repositories/     # SQLAlchemy queries only, no logic
│   ├── models/           # SQLAlchemy ORM models
│   ├── schemas/          # Pydantic request/response schemas
│   ├── cli/              # Typer CLI (calls services directly)
│   ├── alembic/          # Database migrations
│   └── main.py           # FastAPI app entry point
├── frontend/
│   ├── src/
│   │   ├── components/   # Reusable UI components
│   │   ├── pages/        # Top-level views (Daily, History, Config)
│   │   └── api/          # Fetch wrappers for each backend endpoint
│   └── index.html
├── Dockerfile                     # Multi-stage: builder (Node) + development (Python) + production (Python)
├── docker-compose.yml             # Production (single container)
└── docker-compose.dev.yml         # Development (used by Dev Container)
```

### Request Flow

```
Browser
  └─► Frontend (React, :3000)
        └─► Backend API (FastAPI, :8000)
              └─► Service Layer
                    └─► Repository Layer
                          └─► SQLite (WAL mode, persistent volume)
```

The frontend communicates with the backend via relative paths (e.g. `/api/...`) so no hardcoded host/port is needed. In Docker Compose, a reverse proxy or Nginx routes requests: UI assets served statically, `/api/*` proxied to the backend container.

### Docker Topology

```
┌─────────────────────────────────────────┐
│ docker-compose                          │
│                                         │
│  ┌──────────┐     ┌──────────────────┐  │
│  │ frontend │────►│     backend      │  │
│  │  :3000   │     │  FastAPI :8000   │  │
│  └──────────┘     └────────┬─────────┘  │
│                            │            │
│                   ┌────────▼─────────┐  │
│                   │  SQLite volume   │  │
│                   └──────────────────┘  │
└─────────────────────────────────────────┘
```

### Layer Responsibilities

| Layer | Responsibility | May import |
|---|---|---|
| API (routers) | HTTP in/out, Pydantic validation, auth/PIN check | Services, Schemas |
| Service | Business rules, aggregations, enum mapping | Repositories, Models |
| Repository | DB queries and writes only | Models |
| CLI | Thin commands, output formatting | Services |


---

## Data Model Design

### Entities

#### Family
- id
- name

#### User
- id
- family_id (FK)
- name
- optional_pin_hash (nullable)
- created_at

#### Medication
- id
- user_id (FK)
- name
- is_active (boolean, default true) — soft-delete; preserves historical logs when discontinued
- created_at

#### DailyEntry
- id
- user_id (FK)
- date (unique per user)
- mood (enum)
- activity_level (enum)
- journal (text)
- created_at
- updated_at

> **Duplicate behavior:** `POST` returns 409 if an entry already exists for that date/user. Use `PATCH` to update an existing entry in-place.

#### MedicationLog
- id
- daily_entry_id (FK)
- medication_id (FK)
- taken (boolean)
- created_at

#### CustomItemDefinition
- id
- user_id (FK) — user-scoped template; persists across days
- name
- is_active (boolean, default true) — soft-delete; preserves historical logs when deactivated
- created_at

#### CustomItemLog
- id
- daily_entry_id (FK)
- custom_item_definition_id (FK) — all items must come from a definition (create inline in UI if needed)
- completed (boolean)
- created_at

---

## Enumerations

### Mood Scale (5-point)
- VERY_SICK
- SICK
- NEUTRAL
- HAPPY
- VERY_HAPPY

### Activity Scale
- VERY_LAZY
- LAZY
- NORMAL
- ACTIVE
- VERY_ACTIVE

---

## Backend Design

### Layers

#### API Layer
- FastAPI routers
- Input/output validation via Pydantic

#### Service Layer
- Business logic
- Aggregations (weekly/monthly averages)

> **Enum averaging:** Mood and activity are stored as enum strings. The service layer maps them to integers (1–5) for aggregation: VERY_SICK/VERY_LAZY=1, SICK/LAZY=2, NEUTRAL/NORMAL=3, HAPPY/ACTIVE=4, VERY_HAPPY/VERY_ACTIVE=5. Averages are returned as floats; the frontend renders them as approximate enum labels.

#### Repository Layer
- Database interactions only
- No business logic

---

## Required Features

### 1. User Tabs UI
- Each user has a dedicated tab/page
- Optional PIN protection (simple unlock per session)

---

### 2. Daily Logging
For a selected date:
- List all medications with checkboxes
- Ability to add custom items inline
- Journal text input
- Mood selector (icons)
- Activity selector (icons)

---

### 3. History Views

#### Daily View
- Full data for each day

#### Weekly View
- Average mood/activity per day

#### Monthly View
- Average mood/activity per week

---

### 4. Config Management

#### UI Config Page
- Add/edit users
- Add/edit medications per user

#### Import Config
- JSON upload
- Validate via Pydantic
- Persist to database

#### Export Config (optional)

---

### 5. PDF Export
- Select date range
- Generate server-side PDF via WeasyPrint
- Include:
  - Medications taken
  - Custom items
  - Mood
  - Activity
  - Journal text

---

### 6. Health Monitoring

#### Endpoint: `/health`
Must verify:
- Backend is running
- Database connection works
- Database is writable (test insert/rollback)

---

### 7. Logging (Critical)

Use structured JSON logging:
- Include:
  - timestamp
  - level
  - message
  - request_id
  - user_id (if available)

Log:
- All API requests
- Errors with stack traces
- DB failures

---

### 8. Password/PIN Handling

- Use bcrypt hashing
- Never store plaintext
- PIN is optional per user
- Session-based unlock (no full auth system)

---

## Database Requirements

- SQLite with WAL mode enabled
- Enforce constraints (unique daily entry per user per date)
- Use Alembic migrations

---

## API Design

### Users
- GET /users
- POST /users
- PATCH /users/{id}

### Medications
- GET /users/{id}/medications
- POST /users/{id}/medications
- PATCH /users/{id}/medications/{med_id} — rename or set is_active=false

### Custom Item Definitions
- GET /users/{id}/custom-item-definitions
- POST /users/{id}/custom-item-definitions
- PATCH /users/{id}/custom-item-definitions/{def_id} — rename or deactivate

### Daily Entries
- GET /users/{id}/entries?date=
- POST /users/{id}/entries — returns 409 if entry already exists for that date
- PATCH /users/{id}/entries/{date} — update mood, activity_level, journal

### Medication Logs (within an entry)
- PATCH /users/{id}/entries/{date}/medications/{med_id} — set taken=true/false

### Custom Item Logs (within an entry)
- POST /users/{id}/entries/{date}/custom-items — log a definition as completed/incomplete
- PATCH /users/{id}/entries/{date}/custom-items/{log_id} — update completed

### Reports
- GET /reports/pdf?user_id=&start_date=&end_date=

---

## Frontend Requirements

- Clean tab navigation (users)
- Mobile responsive
- Inline editing
- Optimistic UI updates (optional)
- Icon-based selectors for mood/activity

---

## CLI Interface

Every API operation must have a corresponding CLI command for testing, scripting, and offline use.

- Uses **Typer** (Python)
- Calls the **service layer directly** — not via HTTP — so business logic is never duplicated
- Lives in `cli/` as a separate module

Example commands:
```
wellness users list
wellness users create --name "Alice"
wellness medications list --user 1
wellness medications add --user 1 --name "Vitamin D"
wellness entries log --user 1 --date 2026-03-26 --mood HAPPY --activity ACTIVE
wellness medications mark --user 1 --date 2026-03-26 --med 2 --taken
wellness reports pdf --user 1 --start-date 2026-03-01 --end-date 2026-03-26
```

---

## Docker Requirements

Two configurations share a single multi-stage `Dockerfile`. Development runs two lightweight containers for hot reload; production collapses to one.

---

### Dockerfile (single file, three stages)

```
FROM node:22-slim AS builder
  # npm ci + npm run build → /dist

FROM python:3.12-slim AS base
  # system deps (WeasyPrint libs, etc.), create non-root user (appuser)

FROM base AS development
  # all deps including dev tools (pytest, ruff, mypy)
  # source mounted as volume at /workspace
  # CMD: uvicorn --reload

FROM base AS production
  # runtime deps only
  # COPY --from=builder /dist /app/static
  # FastAPI mounts /app/static via StaticFiles — no Nginx needed
  # CMD: uvicorn (multiple workers, no reload)
```

---

### Development Environment (VSCode Dev Container)

**`docker-compose.dev.yml`** — two services:
- `backend` — targets `development` stage; source mounted as volume; Uvicorn `--reload` on `:8000`
- `frontend` — `node:22-slim` image; source mounted as volume; Vite HMR on `:5173`; proxies `/api/*` to backend (no Nginx needed)

Key dev behaviors:
- Source code **mounted**, not copied — edits take effect immediately, no rebuild
- Frontend Vite proxy handles `/api/*` routing to backend — no hardcoded URLs
- SQLite in a named volume (persists across container restarts)

**`.devcontainer/devcontainer.json`**
- `dockerComposeFile: ["../docker-compose.dev.yml"]`
- Attaches VSCode to the `backend` container
- `workspaceFolder: /workspace`
- `postCreateCommand`: installs Python deps (`pip install -e ".[dev]"`) and Node deps (`npm install`)
- `forwardPorts`: `:8000` (API), `:5173` (Vite)
- `remoteUser: appuser` (non-root)

VSCode extensions (pre-installed in container):
- `charliermarsh.ruff` — linter + formatter
- `ms-python.python`, `ms-python.pylance`
- `ms-python.mypy-type-checker`
- `dbaeumer.vscode-eslint`
- `esbenp.prettier-vscode`
- `bradlc.vscode-tailwindcss`
- `mtxr.sqltools` + `mtxr.sqltools-driver-sqlite` — query SQLite from VSCode
- `ms-azuretools.vscode-docker`

> **WSL2 note:** Always open the project from the WSL2 filesystem (`~/...`), not the Windows filesystem (`/mnt/c/...`). Mounting from the Windows filesystem into Docker is significantly slower and will break hot reload.

---

### Production Environment

**`docker-compose.yml`** — one service:
- `app` — targets `production` stage; FastAPI serves both the API (`/api/*`) and the built React app (`/`); `restart: unless-stopped`

Requirements:
- Named volume `db-data` mounted at `/data` in container — SQLite lives here
- Healthcheck using `GET /health`
- Single port exposed (`:8000`) — sits behind a reverse proxy in deployment
- Environment variables via `.env` (never hardcoded): `SECRET_KEY`, `DATABASE_URL`, `ALLOWED_HOSTS`
- Environment variables via `.env` file (never hardcoded):
  - `SECRET_KEY`
  - `DATABASE_URL`
  - `ALLOWED_HOSTS`

---

## Reverse Proxy Compatibility

- Must work behind subdomain (e.g., app.example.com)
- No hardcoded URLs
- Support X-Forwarded headers

---

## Testing Strategy (MANDATORY)

### TDD Workflow
1. Write tests FIRST
2. Tests must validate:
   - Business intent
   - Not just implementation

---

### Backend Tests
- Pytest
- Test:
  - API endpoints
  - Service logic
  - DB constraints

---

### Example Test Cases

#### Daily Entry
- Cannot create duplicate entry for same date/user
- Medication logs persist correctly

#### Aggregations
- Weekly averages correct
- Monthly averages correct

---

## Development Workflow

- Follow Agile mindset
- MVP first:
  - Users
  - Medications
  - Daily logging
- Then:
  - Reports
  - PDF export
  - Config import/export

---

## Future Enhancements (DO NOT IMPLEMENT YET)

- Medication scheduling
- Notifications/reminders
- Full authentication system
- Multi-family SaaS model
- PostgreSQL migration

---

## Non-Functional Requirements

- Fast (<200ms API response for normal ops)
- Simple deployment
- Low resource usage
- Easy to maintain

---

## Instructions to Claude Code

You MUST:
1. Ask clarifying questions if unclear
2. Implement using TDD strictly
3. Write clean, readable, maintainable code
4. Avoid overengineering
5. Validate all inputs via Pydantic
6. Ensure all features are fully implemented (no placeholders)
7. Run tests frequently during development

You MUST NOT:
- Skip writing tests
- Use global state improperly
- Hardcode configuration values
- Store sensitive data insecurely

---

## MVP Definition

The MVP is complete when:
- Users can be created
- Medications assigned
- Daily logs entered
- Data persists across restarts
- Basic UI is usable on mobile