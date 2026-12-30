from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from .database import get_db
from .models import Endpoint, MonitoringResult, User
from .schemas import EndpointCreate, EndpointResponse, MonitoringResultResponse, EndpointStateUpdate
from .monitor import check_endpoint, validate_target
from .auth import get_current_user
from .incidents import persist_check, delete_endpoint_with_history, write_lock
from .reliability_routes import router as reliability_router
from .alert_routes import router as alert_router
from .topology_routes import router as topology_router
from .status_routes import router as status_router

router = APIRouter(prefix="/api/endpoints", tags=["Endpoints"])

def owned_endpoint(db, endpoint_id, user_id):
    endpoint = db.query(Endpoint).filter(Endpoint.id == endpoint_id, Endpoint.owner_id == user_id).first()
    if endpoint is None:
        raise HTTPException(404, "Endpoint not found")
    return endpoint

@router.post("/", response_model=EndpointResponse, status_code=201)
def create_endpoint(endpoint: EndpointCreate, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    try:
        validate_target(str(endpoint.url))
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    new_endpoint = Endpoint(owner_id=user.id, name=endpoint.name, url=str(endpoint.url), method=endpoint.method)
    db.add(new_endpoint)
    db.commit()
    db.refresh(new_endpoint)
    return new_endpoint

@router.get("/", response_model=list[EndpointResponse])
def list_endpoints(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.query(Endpoint).filter(Endpoint.owner_id == user.id).order_by(Endpoint.id.desc()).all()

@router.get("/{endpoint_id}", response_model=EndpointResponse)
def get_endpoint(endpoint_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return owned_endpoint(db, endpoint_id, user.id)

@router.delete("/{endpoint_id}")
def delete_endpoint(endpoint_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    owned_endpoint(db, endpoint_id, user.id)
    if not delete_endpoint_with_history(db, endpoint_id):
        raise HTTPException(404, "Endpoint not found")
    return {"message":"Endpoint deleted successfully", "endpoint_id":endpoint_id}

@router.post("/{endpoint_id}/check")
def run_monitoring_check(endpoint_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    endpoint = owned_endpoint(db, endpoint_id, user.id)
    if not endpoint.is_active:
        raise HTTPException(400, "Endpoint is inactive")
    try:
        result = check_endpoint(endpoint.url, endpoint.method)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    record = persist_check(db, endpoint_id, result)
    if record is None:
        raise HTTPException(409, "Endpoint is no longer available for monitoring")
    return {"check_id":record.id, "endpoint_id":endpoint_id, **result}

@router.get("/{endpoint_id}/history", response_model=list[MonitoringResultResponse])
def get_monitoring_history(endpoint_id: int, limit: int = Query(default=60, ge=1, le=200),
                           db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    owned_endpoint(db, endpoint_id, user.id)
    return db.query(MonitoringResult).filter(MonitoringResult.endpoint_id == endpoint_id).order_by(
        MonitoringResult.checked_at.desc(), MonitoringResult.id.desc()).limit(limit).all()

@router.patch("/{endpoint_id}/state", response_model=EndpointResponse)
def update_endpoint_state(endpoint_id: int, update: EndpointStateUpdate,
                          db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    with write_lock:
        endpoint = owned_endpoint(db, endpoint_id, user.id)
        endpoint.is_active = update.is_active
        db.commit()
        db.refresh(endpoint)
        return endpoint


router.include_router(reliability_router)
router.include_router(alert_router)
router.include_router(topology_router)
router.include_router(status_router)
