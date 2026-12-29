from fastapi import FastAPI

app = FastAPI(
    title="PulseStack API",
    description="API monitoring and system health platform",
    version="0.1.0"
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
