from .incidents import persist_check, delete_endpoint_with_history
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from .database import get_db
from .models import Endpoint
from .schemas import EndpointCreate, EndpointResponse

router = APIRouter(
    prefix="/api/endpoints",
    tags=["Endpoints"]
)


@router.post("/", response_model=EndpointResponse, status_code=201)
def create_endpoint(
    endpoint: EndpointCreate,
    db: Session = Depends(get_db)
):
    try:
        validate_target(str(endpoint.url))
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    new_endpoint = Endpoint(
        name=endpoint.name,
        url=str(endpoint.url),
        method=endpoint.method
    )

    db.add(new_endpoint)
    db.commit()
    db.refresh(new_endpoint)

    return new_endpoint


from fastapi import HTTPException


@router.get("/", response_model=list[EndpointResponse])
def list_endpoints(db: Session = Depends(get_db)):
    return db.query(Endpoint).order_by(Endpoint.id.desc()).all()


@router.get("/{endpoint_id}", response_model=EndpointResponse)
def get_endpoint(
    endpoint_id: int,
    db: Session = Depends(get_db)
):
    endpoint = db.get(Endpoint, endpoint_id)

    if endpoint is None:
        raise HTTPException(
            status_code=404,
            detail="Endpoint not found"
        )

    return endpoint


from .models import MonitoringResult


@router.delete("/{endpoint_id}")
def delete_endpoint(
    endpoint_id: int,
    db: Session = Depends(get_db)
):
    endpoint = db.get(Endpoint, endpoint_id)

    if endpoint is None:
        raise HTTPException(
            status_code=404,
            detail="Endpoint not found"
        )

    if not delete_endpoint_with_history(db, endpoint_id):
        raise HTTPException(
            status_code=404,
            detail="Endpoint not found"
        )

    return {
        "message": "Endpoint deleted successfully",
        "endpoint_id": endpoint_id
    }


from .monitor import check_endpoint, validate_target


@router.post("/{endpoint_id}/check")
def run_monitoring_check(
    endpoint_id: int,
    db: Session = Depends(get_db)
):
    endpoint = db.get(Endpoint, endpoint_id)

    if endpoint is None:
        raise HTTPException(
            status_code=404,
            detail="Endpoint not found"
        )

    if not endpoint.is_active:
        raise HTTPException(
            status_code=400,
            detail="Endpoint is inactive"
        )

    try:
        result = check_endpoint(
            endpoint.url,
            endpoint.method
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )

    record = persist_check(db, endpoint_id, result)

    if record is None:
        raise HTTPException(
            status_code=409,
            detail="Endpoint is no longer available for monitoring"
        )

    return {
        "check_id": record.id,
        "endpoint_id": endpoint.id,
        **result
    }


from fastapi import Query
from .schemas import MonitoringResultResponse


@router.get(
    "/{endpoint_id}/history",
    response_model=list[MonitoringResultResponse]
)
def get_monitoring_history(
    endpoint_id: int,
    limit: int = Query(default=60, ge=1, le=200),
    db: Session = Depends(get_db)
):
    endpoint = db.get(Endpoint, endpoint_id)

    if endpoint is None:
        raise HTTPException(
            status_code=404,
            detail="Endpoint not found"
        )

    return (
        db.query(MonitoringResult)
        .filter(MonitoringResult.endpoint_id == endpoint_id)
        .order_by(
            MonitoringResult.checked_at.desc(),
            MonitoringResult.id.desc()
        )
        .limit(limit)
        .all()
    )




from .schemas import EndpointStateUpdate
from .incidents import write_lock


@router.patch(
    "/{endpoint_id}/state",
    response_model=EndpointResponse
)
def update_endpoint_state(
    endpoint_id: int,
    update: EndpointStateUpdate,
    db: Session = Depends(get_db)
):
    with write_lock:
        endpoint = db.get(
            Endpoint,
            endpoint_id,
            populate_existing=True
        )

        if endpoint is None:
            raise HTTPException(
                status_code=404,
                detail="Endpoint not found"
            )

        endpoint.is_active = update.is_active

        db.commit()
        db.refresh(endpoint)

        return endpoint
