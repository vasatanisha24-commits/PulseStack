from .auth_routes import auth_router
from .auth import get_jwt_secret
from .incident_routes import incident_router
import asyncio
import os

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routes import router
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


app = FastAPI(
    title="PulseStack API",
    description="API monitoring and system health platform",
    version="0.2.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv(
            "FRONTEND_ORIGIN",
            "http://localhost:5173"
        )
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def root():
    return {
        "application": "PulseStack",
        "version": "0.2.0",
        "message": "Monitoring API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "pulsestack-api"
    }


@app.get("/api/monitoring/status")
def monitoring_status():
    worker = app.state.monitoring_worker
    return worker.status()


Base.metadata.create_all(bind=engine)

app.include_router(router)
app.include_router(auth_router)
app.include_router(incident_router)
