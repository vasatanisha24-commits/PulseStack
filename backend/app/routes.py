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
    new_endpoint = Endpoint(
        name=endpoint.name,
        url=str(endpoint.url),
        method=endpoint.method
    )

    db.add(new_endpoint)
    db.commit()
    db.refresh(new_endpoint)

    return new_endpoint
