from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import os

app = FastAPI(
    title="PulseStack API",
    description="API monitoring and system health platform",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.get("/")
def root():
    return {
        "application": "PulseStack",
        "version": "0.1.0",
        "message": "Monitoring API is running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "pulsestack-api"
    }


from .database import Base, engine
from .routes import router

Base.metadata.create_all(bind=engine)

app.include_router(router)
