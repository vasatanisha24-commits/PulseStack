# PulseStack

**An API monitoring and infrastructure observability workspace built with FastAPI, SQLite and React.**

PulseStack registers approved public HTTP endpoints, stores real check results and presents observed availability, latency, incidents and reliability metrics. It is an original portfolio project with interactive infrastructure visualization.

## Features

- Account-isolated monitoring endpoints with manual checks and optional scheduled monitoring.
- Recorded status codes, response times, check history and availability metrics.
- Incident detection, in-app alert rules and alert inbox.
- Reliability targets, service performance views and CSV export.
- Interactive infrastructure explorer and opt-in, read-only public status pages.
- Persistent local Docker storage, a same-origin gateway and hosted deployment smoke tests.

## Architecture

```mermaid
flowchart LR
  Browser["React + Vite monitoring dashboard"] -->|HTTPS / same-origin API| Gateway["Nginx gateway"]
  Gateway -->|private backend| API["FastAPI"]
  API --> Store[("SQLite endpoints + checks")]
  API --> Monitor["HTTP check runner"]
  Scheduler["Optional scheduler"] --> Monitor
  Monitor -->|approved public targets| Targets["Public HTTP services"]
  Monitor --> Store
  Store --> Incidents["Incidents + reliability"]
```

The local Docker Compose configuration uses separate frontend and backend containers and a named database volume. The optional hosted demo packages both services into one supervised Docker image.

## Run locally

With Docker Desktop running, from the PulseStack repository in PowerShell:

```powershell
$env:PULSESTACK_JWT_SECRET = python -c "import secrets; print(secrets.token_urlsafe(48))"
docker compose up --build -d
python -B scripts/smoke_check.py http://127.0.0.1:8081
```

Open http://127.0.0.1:8081, register a test account and monitor an approved public endpoint. Keep the JWT secret outside Git and reuse it securely if you need existing sessions to remain valid. Do not delete the database volume unless you intend to reset the local workspace.

For direct backend/frontend startup and the architecture evolution, see [development history](docs/development-history.md).

## Free public demo

The repository contains a free Render Blueprint and single-service Dockerfile. A live URL is not claimed until deployment and checks succeed. The hosted demonstration uses ephemeral SQLite storage, public test targets only and scheduled monitoring disabled. It is not an always-on monitoring service.

Verify the actual HTTPS origin and an explicitly published status link:

```powershell
$url = Read-Host "PulseStack live origin"
python -B scripts/smoke_check.py $url --wait 120
$link = Read-Host "Published status page link"
python -B scripts/check_public_status.py $link --wait 120
```

The public-status check performs only anonymous read operations and verifies the strict public response shape, no-store and noindex headers. It does not publish a page or inspect confidential labels.

## Verification

Run the backend and frontend checks locally:

```powershell
cd backend
..\.venv\Scripts\python.exe -m pytest -q
cd ../frontend
npm run lint
npm run build
```

See the [deployment and portfolio checklist](docs/demo-checklist.md). Production monitoring requires durable storage, secure ingress, abuse controls, a coordinated scheduler and independently tested recovery. Recorded health observations are not an uptime guarantee.
