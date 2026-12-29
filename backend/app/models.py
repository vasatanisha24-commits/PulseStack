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


from sqlalchemy import Float, ForeignKey, Text


class MonitoringResult(Base):
    __tablename__ = "monitoring_results"

    id = Column(Integer, primary_key=True, index=True)

    endpoint_id = Column(
        Integer,
        ForeignKey("endpoints.id"),
        nullable=False,
        index=True
    )

    status_code = Column(Integer, nullable=True)
    response_time = Column(Float, nullable=True)
    is_available = Column(Boolean, nullable=False)
    error_message = Column(Text, nullable=True)

    checked_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
