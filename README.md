# PulseStack

An API monitoring and infrastructure observability platform
for tracking service availability, latency and incident history.

## Features

- Manual HTTP monitoring
- Configurable background monitoring worker
- Persistent monitoring history
- Automatic incident detection and recovery tracking
- Endpoint pause and resume
- Searchable service management
- Per-service performance analytics
- Minimum, maximum, p95 and p99 latency metrics
- Recorded availability timelines
- CSV monitoring reports
- Responsive dashboard with CSS 3D visualization
- Automated backend and frontend tests
- GitHub Actions continuous integration

## Technology Stack

- React and Vite
- FastAPI and Python
- SQLAlchemy and SQLite
- Recharts
- Lucide React
- Pytest and Node.js Test Runner

## Architecture

    React Dashboard
          |
          v
       FastAPI
          |
    Monitoring Engine <--- Background Worker
          |
          v
    Monitoring Results and Incidents
          |
       SQLite

## Local Development

### Backend

From the repository root:

    python -m venv .venv
    .venv\Scripts\python.exe -m pip install -r backend\requirements.txt
    cd backend
    ..\.venv\Scripts\python.exe -m uvicorn app.main:app --reload --port 8000

### Automatic Monitoring

Before starting the backend, configure the PowerShell environment:

    $env:MONITORING_ENABLED="true"
    $env:MONITORING_INTERVAL_SECONDS="60"
    $env:MONITORING_POLL_SECONDS="10"

The worker is disabled by default.

### Frontend

In a separate terminal, from the repository root:

    cd frontend
    npm ci
    npm run dev

Frontend: http://localhost:5173
API documentation: http://127.0.0.1:8000/docs

## API Endpoints

| Method | Route | Purpose |
|---|---|---|
| GET | /health | API health |
| GET | /api/monitoring/status | Worker status |
| GET | /api/endpoints/ | List monitored services |
| POST | /api/endpoints/ | Register service |
| GET | /api/endpoints/{id} | Retrieve service |
| PATCH | /api/endpoints/{id}/state | Pause or resume |
| DELETE | /api/endpoints/{id} | Delete service and history |
| POST | /api/endpoints/{id}/check | Manual check |
| GET | /api/endpoints/{id}/history | Monitoring history |
| GET | /api/incidents/ | Incident history |

## Testing

Backend:

    python -m pytest -v

Frontend:

    npm run lint
    npm run build
    node --test src/lib/metrics.test.js src/lib/latency.test.js src/lib/report.test.js

## Current Scope

PulseStack currently runs as a single-user development
application with an opt-in, single-process scheduler.

Monitoring is restricted to approved public hosts.
Availability percentages represent recorded check success,
not continuous uptime guarantees.

Incidents are opened after a failed check and resolved after
a successful check. Durations represent observed failure
and recovery intervals.

The frontend retrieves recent monitoring samples rather
than every historical record.

Production authentication, PostgreSQL migration, coordinated
scheduling, rate limits and deployment remain in development.

## Project Status

Under active development.


## Authentication and Legacy Workspaces

Set a private `PULSESTACK_JWT_SECRET` in `backend/.env` before running the API.
Generate the value with Python's `secrets.token_urlsafe(48)`; never commit it.
Register a local account and sign in to use the monitoring workspace.
Passwords are stored as Argon2 hashes and access tokens expire after 30 minutes.
The browser keeps its access token in memory, so a full page reload requires signing in again.

`POST /api/auth/register`, `POST /api/auth/login` and authenticated `GET /api/auth/me`
are available. All service, check, incident and worker-status routes require a valid bearer token.
Endpoint ownership is enforced server-side. The local scheduler only monitors owned services
belonging to active accounts.

The additive SQLite migration retains previous rows without assigning them to an arbitrary account.
Old unowned endpoints remain hidden and unmonitored. After registering a local owner account,
stop the server, change directory to `backend`, and run
`..\.venv\Scripts\python.exe -m app.claim_legacy --email YOUR_EMAIL --confirm`
only if all previously unowned monitoring data belongs to that account. The operation does not
reassign endpoints already owned by other accounts.

## Deployment readiness

This remains a local development release. Production deployment requires HTTPS, login and
registration rate limits, controlled account onboarding, durable session/logout handling,
database migrations for production PostgreSQL, and cross-worker scheduling coordination.
Public demo endpoint validation remains restricted to the existing approved hosts.
