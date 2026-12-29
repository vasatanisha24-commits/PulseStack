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
