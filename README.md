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

## Reliability objectives and reports

Open **Reliability** from the authenticated dashboard header. Select a 1-, 7- or
30-day window to view each owned service's check-success objective and incident
spans. Refresh to query the latest persisted records, or export the current report
as JSON. Endpoints with no checks remain unmeasured rather than receiving a
perfect score.

The default target is 99.90% successful checks; the accepted target range is
90.00%–100.00%. Targets are stored per endpoint as integer basis points (9900 =
99%). Meeting a target is decided using exact counts, not a rounded percentage.
The allowed failure count is the floor of the selected sample count multiplied
by the target's failure fraction; this is a budget for the observed sample, not
a forecast or remaining time-based error budget. Fewer than 20 observations
are flagged as a limited sample; this threshold is a UI heuristic.

Check-success percentages are **not** measured continuous uptime or contractual
SLA compliance. Manual checks and interruptions in scheduled monitoring affect
the sample. Incident spans are clipped to the chosen report window; unresolved
incidents extend to the report end, which can overstate downtime when monitoring
is paused or interrupted. The report includes paused endpoints and never fills
missing observations with synthetic checks.

Authenticated API:
- `GET /api/endpoints/reliability/summary?days=7` (1–90 days)
- `PUT /api/endpoints/{endpoint_id}/reliability-target` with body
  `{"target_basis_points": 9990}`

Reports and target updates only operate on endpoints owned by the authenticated
account. The existing database initializer creates the new targets table without
altering older monitoring records. Deleting an endpoint also deletes its target.

## Alert inbox

Open **Alerts** from the authenticated header. The unread counter polls every
30 seconds, and the inbox displays up to 50 newest notifications. Configure
one to ten consecutive failed checks per endpoint (default two). A threshold
is evaluated on the next failed check, creating at most one alert for each
incident. A successful check resolves the underlying incident; acknowledgement
only marks the notification as reviewed. Previously resolved incidents are
not backfilled. An open incident predating the feature can trigger an alert
on its next qualifying failed check.

Authenticated routes:
- `GET /api/endpoints/alerts/inbox`
- `GET /api/endpoints/alerts/unread-count`
- `PUT /api/endpoints/{endpoint_id}/alert-rule` with `{"failure_threshold": 2}`
- `PUT /api/endpoints/alerts/{alert_id}/acknowledge`

In-app alerts are persisted in the same transaction as observed monitoring
results. No email, SMS or external notifications are sent. Paused services
do not produce new checks. The existing single-process scheduler and write
lock remain development-only; a multi-worker deployment needs coordination.

## Infrastructure explorer

Open **Infrastructure** in the authenticated header. Filter real monitored
endpoints by status or search term, rotate or tilt the CSS 3D platform, or
switch to a flat view. Select a service to view its latest 24 checks and eight
incidents. Run a manual check or pause/resume monitoring from the same view.
The explorer groups independent endpoints; it does not infer dependency links,
network geography or continuous uptime. Pending and paused services remain
distinct states.

- Authenticated `GET /api/endpoints/topology/snapshot`: latest observed states.
- Authenticated `GET /api/endpoints/{endpoint_id}/topology-detail`: recent checks and incidents.

The snapshot uses a partitioned query to select the latest record per owned
endpoint. The flat view offers the same controls without 3D transformations.

## Shareable status pages

Open **Status page** in your authenticated workspace. Choose up to 30 of your
own services, enter custom public labels, save settings, then publish explicitly.
The share link opens a separate read-only view without signing in. It includes
only the page title, selected labels, latest observed states/check timestamps
and up to 20 open or recently resolved incident spans (last seven days).
It omits internal endpoint URLs, error descriptions, account details and IDs.

Unpublishing hides the page. Replacing the link invalidates the previous URL.
Anyone with the published link can view its contents, so never place confidential
information in a public label. Existing services are not selected automatically.
The link is machine-generated and is not an authentication credential. If the
last selected endpoint is deleted, the public page shows no listed services.

Local public URLs use the frontend origin with `?status=<slug>` and will not be
internet-accessible until deployment. The reader refreshes every 30 seconds and
marks previously fetched data as stale on a connection failure.

API: owner-only `GET/PUT /api/endpoints/status-page/settings`, `POST .../publish`,
`POST .../unpublish`, `POST .../rotate`; published read-only
`GET /api/endpoints/status-page/public/{slug}`.

## Reproducible deployment rehearsal

The Docker Compose bundle starts a single backend process with a persistent SQLite
volume and a production frontend served by Nginx. API requests use the same origin,
and only the frontend is published, on loopback. This is a local rehearsal, **not**
a publicly hosted deployment.

From the project root in PowerShell, with Docker Desktop running:

```powershell
$env:PULSESTACK_JWT_SECRET = python -c "import secrets; print(secrets.token_urlsafe(48))"
docker compose config --quiet
docker compose up --build -d
docker compose ps
Invoke-RestMethod http://127.0.0.1:8081/health
```

Open http://127.0.0.1:8081 and create a throwaway demo account. The compose database is
separate from your development database. To keep sessions valid across restarts,
reuse the same secret through a secure environment or secret manager. Do not commit it.
The named volume persists with `docker compose down`; **do not** run `down -v` unless
you intentionally want to delete the container data.

Review GitHub Actions' Verify application workflow and confirm backend and frontend
checks pass. Before external hosting, configure HTTPS, restricted ingress, auth and
request throttling at the edge, secret management, persistent storage and tested
backups. Keep the backend private: forwarded client headers are trusted only because
the supplied Nginx proxy overwrites them at the internal boundary. Verify that the
monitoring target allowlist cannot access internal hosts and that scheduled monitoring
is enabled through the existing app configuration only when wanted. A single backend
worker avoids duplicate scheduler loops; do not scale it until scheduling is coordinated.
Public status pages are opt-in and may reveal public labels, service state and incident
timings; share only deliberately published links. No uptime guarantee is implied.

## Deployment smoke check and gateway controls

The same-origin local Compose gateway limits bursts on registration and login,
rejects framing, sets a restrictive referrer policy, and avoids logging API URLs
that may contain shareable status identifiers. The backend container does not
emit request access logs. Preserve sanitized application/event monitoring in a
real deployment.

Rebuild the local rehearsal stack, confirm health, and run the read-only smoke
test from the repository root:

```powershell
docker compose up --build -d
docker compose ps
python -B scripts/smoke_check.py http://127.0.0.1:8081
```

For a hosted HTTPS deployment, substitute the real origin. The check validates
the frontend shell, API health and anonymous access rejection. It does not
create a user, monitor a target, publish a status page, or establish scheduler
behavior. Before external hosting, configure persistent storage, TLS, trusted
client IP handling, edge throttling and approved monitoring targets. Keep the
backend private and review the configuration with real Docker builds first.

## Free hosted portfolio demo

The root Dockerfile.render packages the React build, the private loopback
FastAPI server and the same-origin Nginx gateway in one web service. The process
supervisor waits for API readiness before opening the gateway and shuts down
both child processes if one exits. The normal local Docker Compose setup is
unchanged. The browser displays a public-demo notice only in the hosted build.

**This is an ephemeral demonstration, not durable hosting.**
Render's free web services can sleep while idle; local SQLite data, accounts
and links may disappear on restarts/deploys. Use fictional data and unique demo
passwords, never genuine financial records, sensitive endpoint labels, secrets,
or passwords reused elsewhere. Scheduled checks are intentionally OFF; manually check only approved public targets. Do not advertise continuous uptime on free hosting.

1. Review and push the repository to GitHub.
2. Sign in to https://dashboard.render.com/ and choose New > Blueprint.
3. Connect this GitHub repository and its main branch. The root render.yaml
   explicitly selects a Docker web service on the Free plan with no disk or
   paid resources. Review the cost before creating it; stop if it is not free.
4. Deploy the Blueprint. Wait for the service to become Live and open its
   assigned HTTPS URL. Render generates a random JWT secret from the Blueprint; do not print or copy it into Git.
5. Warm the service by visiting its website after a cold start. From your
   repository root, run the smoke check against the actual assigned origin:
   `python -B scripts/smoke_check.py https://YOUR-SERVICE.onrender.com`.
6. Run the manual "Validate hosted demo container" workflow in GitHub Actions
   if you want a separate build-and-smoke rehearsal. It uses a disposable
   container and does not create any external service.

Auto-deploy is off to avoid resetting demo data on every push. When ready to
update, explicitly deploy the latest commit in Render. The provided gateway
uses shared-source admission limits; behind a platform proxy, several visitors
may share that quota. This is a conservative demo setting, not a production
multi-tenant rate-limiting design. Do not add a payment method or enable paid
resources if the goal is strictly free hosting; observe the workspace's shared
free instance-hour, bandwidth and build limits.

Official platform documentation:
- https://render.com/docs/free
- https://render.com/docs/docker
- https://render.com/docs/blueprint-spec
