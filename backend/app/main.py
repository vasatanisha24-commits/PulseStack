import asyncio
import os
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from .schema import initialize_database
from .routes import router
from .incident_routes import incident_router
from .auth_routes import auth_router
from .auth import get_jwt_secret, get_current_user
from .models import User
from .worker import MonitoringWorker

@asynccontextmanager
async def lifespan(app):
    get_jwt_secret()
    worker = MonitoringWorker()
    app.state.monitoring_worker = worker
    worker.start()
    try:
        yield
    finally:
        await asyncio.to_thread(worker.stop)

app = FastAPI(title="PulseStack API", description="Authenticated monitoring workspace", version="0.3.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware,
    allow_origins=[os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")],
    allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def root():
    return {"application":"PulseStack", "version":"0.3.0", "message":"Monitoring API is running"}

@app.get("/health")
def health_check():
    return {"status":"healthy", "service":"pulsestack-api"}

@app.get("/api/monitoring/status")
def monitoring_status(user: User = Depends(get_current_user)):
    # Do not expose aggregate activity across other users.
    status = app.state.monitoring_worker.status()
    return {key:status[key] for key in ("enabled", "running", "interval_seconds", "poll_seconds")}

initialize_database()
app.include_router(router)
app.include_router(incident_router)
app.include_router(auth_router)
