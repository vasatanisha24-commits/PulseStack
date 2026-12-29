from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from .database import Base


class Endpoint(Base):
    __tablename__ = "endpoints"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    url = Column(String(2048), nullable=False)
    method = Column(String(10), default="GET")
    is_active = Column(Boolean, default=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
