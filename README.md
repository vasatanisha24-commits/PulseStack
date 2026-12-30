<div align="center">

# PulseStack

### Know your infrastructure.

An API monitoring and observability workspace that transforms real HTTP checks into service-health insights, reliability reports, incidents and shareable status pages.

[![Open PulseStack](https://img.shields.io/badge/LIVE_DEMO-Open_PulseStack-14B8A6?style=for-the-badge&logo=render&logoColor=white)](https://tanisha-pulsestack-demo.onrender.com/)
[![Source](https://img.shields.io/badge/SOURCE-GitHub-24292F?style=for-the-badge&logo=github&logoColor=white)](https://github.com/vasatanisha24-commits/PulseStack)

![React](https://img.shields.io/badge/React-20232A?style=flat-square&logo=react&logoColor=61DAFB)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?style=flat-square&logo=sqlite&logoColor=white)
![Recharts](https://img.shields.io/badge/Recharts-185CBE?style=flat-square)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white)

[Experience the demo](#experience-pulsestack) · [Features](#what-pulsestack-does) · [Architecture](#system-architecture) · [Local setup](#run-locally) · [Testing](#quality-and-testing)

</div>

---

## Overview

When an API fails, a developer needs more than a red status indicator. They need to know which service is affected, how it has behaved over time, whether an incident is open, and what can safely be shared with others.

PulseStack brings these tasks together in one responsive monitoring dashboard. It registers approved public endpoints, performs real GET or HEAD requests, persists their outcomes and derives latency and check-success metrics from recorded observations. Its interactive CSS 3D infrastructure explorer provides a visual alternative to the service table, while reliability targets and an alert inbox make check history more useful.

## Experience PulseStack

**Live application:** [tanisha-pulsestack-demo.onrender.com](https://tanisha-pulsestack-demo.onrender.com/)

| Step | What to explore |
| :--- | :--- |
| **1. Create a test workspace** | Register using a demo-only account and unique password. |
| **2. Register a service** | Add an approved test endpoint such as `https://api.github.com/` and select GET. |
| **3. Run a check** | Inspect the measured latency, HTTP status code and persisted check history. |
| **4. Explore incidents** | For an approved failure test, register `https://httpbin.org/status/503` and check it manually. Review the resulting incident and alert rules. |
| **5. Explore infrastructure** | Rotate or tilt the infrastructure view, select a service, inspect recent checks and adjust reliability objectives. |
| **6. Publish a status page** | Opt in to sharing selected services using non-sensitive public labels; revoke the link when finished. |

> [!IMPORTANT]
> This free Render deployment is an **ephemeral, manual-check demonstration**. Scheduled monitoring is disabled on the hosted demo; the service may sleep, and accounts, history and public links may disappear on restart. Use only allowed public test services and fictional account details. It is not an always-on monitoring service.

## What PulseStack does

| Module | Capabilities |
| :--- | :--- |
| **Observability dashboard** | Latest state, recorded check-success rate, average latency, response-time history and p95/p99 statistics. |
| **Endpoint management** | Register approved GET/HEAD targets, run manual checks, pause or resume monitoring and manage stored endpoints. |
| **Scheduled monitoring** | Optional single-process scheduler for local development; disabled on the free hosted demo. |
| **Incident management** | Detect failures, track incident spans and resolve incidents after a successful observation. |
| **Alert inbox** | Configure consecutive-failure thresholds, inspect persisted in-app notifications and acknowledge alerts. |
| **Reliability** | Set per-service check-success targets, inspect limited samples and analyze 1-, 7- and 30-day observation windows. |
| **Infrastructure explorer** | Interactive CSS 3D and flat views, status filters, service selection and recent check/incident details. |
| **Public status pages** | Explicitly publish selected services with custom labels, revoke or rotate links, and expose a redacted read-only view. |
| **Data & operations** | CSV export, account isolation, SQLite history, API smoke checks, Docker and a same-origin deployment gateway. |

## System architecture

```mermaid
flowchart LR
    U["User / Browser"] --> F["React · Vite<br/>Monitoring dashboard"]
    F -->|"HTTPS / same-origin API"| G["Nginx<br/>Reverse proxy"]
    G --> A["FastAPI<br/>Authenticated API"]
    A --> M["HTTP check runner"]
    S["Optional local scheduler"] --> M
    M -->|"Approved public targets"| T["HTTP service"]
    M --> D[("SQLite<br/>Checks + incidents")]
    A --> D
    D --> R["Reliability calculations<br/>Alert inbox"]
    R --> A
    D --> P["Redacted public<br/>status response"]
    P --> A
```

The dashboard reads stored observations through authenticated API routes. Local Docker Compose separates the frontend and backend and uses a named database volume; the hosted demo combines the frontend and a private-loopback API in a supervised Docker image.

### Monitoring and incident lifecycle

```mermaid
flowchart TD
    A["Manual check or<br/>local scheduled check"] --> B["Validate approved target"]
    B --> C["Send HTTP request<br/>and record outcome"]
    C --> D{"Successful?"}
    D -->|Yes| E["Record success<br/>Resolve open incident if present"]
    D -->|No| F["Record failure<br/>Open or update incident"]
    F --> G{"Failure threshold met?"}
    G -->|Yes| H["Create in-app alert<br/>at most once per incident"]
    G -->|No| I["Wait for further observations"]
    E --> J["Refresh history<br/>and reliability views"]
    H --> J
    I --> J
```

### Engineering decisions

| Decision | Why it matters |
| :--- | :--- |
| **Stored observations** | Analytics are computed from real recorded check outcomes, not simulated chart values. |
| **Approved monitoring targets** | Destination validation limits what the monitoring runner can request. This is a defensive demo boundary, not a complete production network-security review. |
| **Account isolation** | Private endpoints, checks and configuration are scoped to the authenticated account. |
| **Observation-based reliability** | Check-success percentages are calculated from observed samples; services without checks are unmeasured rather than marked healthy. |
| **Explicit publication** | Public status pages reveal chosen labels, observed states and incident spans; internal URLs, error messages and account details are omitted. |
| **Independent health probes** | The frontend and API can be smoke-tested without writing monitoring data. |

## Technology stack

| Layer | Technology |
| :--- | :--- |
| Frontend | React, Vite, JavaScript, responsive CSS |
| Visualization | Recharts, Lucide icons, interactive CSS 3D topology |
| Backend | Python, FastAPI, Pydantic, HTTP check runner |
| Database | SQLite, SQLAlchemy |
| Authentication | JWT-based authenticated workspaces |
| Infrastructure | Docker, Docker Compose, Nginx, Render |
| Verification | pytest, frontend lint/build, GitHub Actions, smoke-check utilities |

## Run locally

### Docker Compose (recommended)

Requires Docker Desktop, Git and Python.

```powershell
git clone https://github.com/vasatanisha24-commits/PulseStack.git
cd PulseStack
$env:PULSESTACK_JWT_SECRET = python -c "import secrets; print(secrets.token_urlsafe(48))"
docker compose up --build -d
python -B scripts/smoke_check.py http://127.0.0.1:8081
```

Open **http://127.0.0.1:8081**, register a test account, and add an approved public endpoint.

Keep the JWT secret outside Git. Reuse the same securely stored value across container restarts if existing sessions need to remain valid. `docker compose down` stops the stack without deleting its named volume; avoid deleting that volume if you need the monitoring history.

For direct frontend/backend startup, environment configuration and scheduler documentation, consult the [development history](docs/development-history.md).

## API highlights

The endpoints below require authentication unless otherwise noted. The local FastAPI Swagger UI lists request and response schemas.

| Method | Route | Purpose |
| :--- | :--- | :--- |
| GET | `/health` | Public API liveness |
| POST | `/api/endpoints/` | Register a service |
| GET | `/api/endpoints/` | List owned services |
| POST | `/api/endpoints/{id}/check` | Perform a real HTTP check |
| DELETE | `/api/endpoints/{id}` | Remove a service |
| GET | `/api/endpoints/reliability/summary?days=7` | Reliability report |
| PUT | `/api/endpoints/{id}/reliability-target` | Update a service objective |
| GET | `/api/endpoints/alerts/inbox` | In-app alert inbox |
| PUT | `/api/endpoints/{id}/alert-rule` | Configure failure threshold |
| GET | `/api/endpoints/topology/snapshot` | Latest infrastructure snapshot |
| GET / PUT | `/api/endpoints/status-page/settings` | Manage publication settings |
| GET | `/api/endpoints/status-page/public/{slug}` | Anonymous published status view |

Example endpoint-registration request body:

```json
{
  "name": "GitHub API",
  "url": "https://api.github.com/",
  "method": "GET"
}
```

## Understanding reliability metrics

- **Check success rate:** successful recorded checks divided by the number of recorded checks.
- **Average latency:** mean of recorded response-time observations.
- **p95 / p99:** latency percentiles that help describe the slower end of the observed distribution.
- **Reliability target:** configured success-rate objective evaluated against observed counts, not a contractual SLA.
- **Incident span:** elapsed time inferred between recorded incident observations; gaps in monitoring can distort this estimate.

Manual checks and gaps in scheduling affect the sample. Check-success rates are **not measured continuous uptime**. Pending and paused services are distinct states, and the application does not invent checks for missing observations.

## Repository layout

```text
PulseStack/
├── backend/             FastAPI application and pytest suite
│   ├── app/             Models, routes and monitoring services
│   └── tests/
├── frontend/            React dashboard, analytics, CSS 3D explorer
│   └── src/
├── scripts/             Deployment and public-status acceptance checks
├── docs/                Technical history and demo checklist
├── .github/workflows/   Continuous integration / hosted-image verification
├── Dockerfile.render    Single-service public demo image
├── render.yaml          Free demo deployment blueprint
└── README.md
```

## Quality and testing

From the repository root, with the development environment and frontend dependencies installed:

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest -q
cd ../frontend
npm run lint
npm run build
```

The test suite includes endpoint validation, backend API behavior, incident and alert logic, ownership isolation, reliability calculations, topology snapshots and public-status response boundaries. Test results depend on the checked-out revision.

Read-only hosted verification:

```powershell
python -B scripts/smoke_check.py https://tanisha-pulsestack-demo.onrender.com --wait 120
```

After explicitly publishing a status page, use:

```powershell
$link = Read-Host "Published status page URL"
python -B scripts/check_public_status.py $link --wait 120
```

## Deployment and limitations

- **Hosted demo:** [Render](https://tanisha-pulsestack-demo.onrender.com/), using `Dockerfile.render` and `render.yaml`.
- **Storage:** local Compose persists SQLite in a named volume; the public free demo uses ephemeral storage.
- **Monitoring:** scheduled checks are local-only in this configuration; hosted users initiate manual checks.
- **Alerts:** in-app only. Email, SMS and pager delivery are not implemented.
- **Topology:** visualizes registered independent services, not inferred network links or geography.
- **Production boundary:** durable storage, independent security review, abuse controls, coordinated scheduling and verified recovery are prerequisites for production monitoring.

Further reading: [Deployment & portfolio checklist](docs/demo-checklist.md) · [Technical development history](docs/development-history.md).

---

<div align="center">

**Built by [Tanisha Vasa](https://github.com/vasatanisha24-commits)**

Full-stack development · Observability · System design

[Live demo](https://tanisha-pulsestack-demo.onrender.com/) · [Source repository](https://github.com/vasatanisha24-commits/PulseStack)

</div>
