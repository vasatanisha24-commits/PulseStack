# PulseStack Backend

FastAPI backend for endpoint monitoring and system health analytics.

## Features

- Endpoint registration and retrieval
- Endpoint deletion
- HTTP status monitoring
- Response latency measurement
- Network failure handling
- SQLite persistence
- Automated API tests

## Local Setup

Create a Python virtual environment:

    python -m venv .venv

Install dependencies:

    python -m pip install -r backend/requirements.txt

Run the application from the backend directory:

    python -m uvicorn app.main:app --reload

## API Reference

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | / | Application information |
| GET | /health | Service health |
| POST | /api/endpoints/ | Register endpoint |
| GET | /api/endpoints/ | List endpoints |
| GET | /api/endpoints/{id} | Retrieve endpoint |
| DELETE | /api/endpoints/{id} | Delete endpoint |
| POST | /api/endpoints/{id}/check | Execute monitoring check |

## Approved Monitoring Targets

The initial development version supports:

- https://example.com
- https://httpbin.org
- https://jsonplaceholder.typicode.com
- https://api.github.com

## Testing

Run from the backend directory:

    python -m pytest -v

## Interactive Documentation

Swagger UI: http://localhost:8000/docs

ReDoc: http://localhost:8000/redoc

## Current Limitations

Monitoring checks are triggered manually.
Authentication, scheduled monitoring, historical analytics,
production security and dashboard integration are planned
for upcoming releases.
