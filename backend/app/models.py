from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Boolean, DateTime
from .database import Base


from sqlalchemy import Float, ForeignKey, Text


class Endpoint(Base):
    __tablename__ = "endpoints"

    owner_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    url = Column(String(2048), nullable=False)
    method = Column(String(10), default="GET")
    is_active = Column(Boolean, default=True)
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )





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


from sqlalchemy import Index, text


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)

    endpoint_id = Column(
        Integer,
        ForeignKey("endpoints.id", ondelete="CASCADE"),
        nullable=False,
        index=True
    )

    opened_at = Column(
        DateTime(timezone=True),
        nullable=False
    )

    last_failure_at = Column(
        DateTime(timezone=True),
        nullable=False
    )

    resolved_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    failure_count = Column(
        Integer,
        nullable=False,
        default=1
    )

    last_status_code = Column(Integer, nullable=True)
    last_error = Column(Text, nullable=True)

    __table_args__ = (
        Index(
            "uq_open_incident_per_endpoint",
            "endpoint_id",
            unique=True,
            sqlite_where=text("resolved_at IS NULL"),
            postgresql_where=text("resolved_at IS NULL")
        ),
    )


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(254), unique=True, nullable=False, index=True)
    display_name = Column(String(80), nullable=False)
    password_hash = Column(String(512), nullable=False)
    is_active = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), nullable=False,
                        default=lambda: datetime.now(timezone.utc))


from sqlalchemy import CheckConstraint


class ReliabilityTarget(Base):
    """Per-endpoint check-success objective in integer basis points."""
    __tablename__ = "reliability_targets"

    endpoint_id = Column(Integer, ForeignKey("endpoints.id", ondelete="CASCADE"), primary_key=True)
    target_basis_points = Column(Integer, nullable=False, default=9990)
    __table_args__ = (
        CheckConstraint("target_basis_points >= 9000 AND target_basis_points <= 10000",
                        name="ck_reliability_target_range"),
    )


class AlertRule(Base):
    __tablename__ = 'alert_rules'

    endpoint_id = Column(Integer, ForeignKey('endpoints.id', ondelete='CASCADE'), primary_key=True)
    failure_threshold = Column(Integer, nullable=False, default=2)
    __table_args__ = (CheckConstraint('failure_threshold BETWEEN 1 AND 10', name='ck_alert_failure_threshold'),)


class Alert(Base):
    __tablename__ = 'alerts'

    id = Column(Integer, primary_key=True)
    incident_id = Column(Integer, ForeignKey('incidents.id', ondelete='CASCADE'), unique=True, nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False)
    acknowledged_at = Column(DateTime(timezone=True), nullable=True)


class StatusPage(Base):
    __tablename__='status_pages'
    owner_id=Column(Integer,ForeignKey('users.id',ondelete='CASCADE'),primary_key=True)
    slug=Column(String(64),unique=True,nullable=False,index=True)
    title=Column(String(80),nullable=False)
    is_published=Column(Boolean,nullable=False,default=False)
    updated_at=Column(DateTime(timezone=True),nullable=False,default=lambda:datetime.now(timezone.utc))


class StatusPageService(Base):
    __tablename__='status_page_services'
    owner_id=Column(Integer,ForeignKey('status_pages.owner_id',ondelete='CASCADE'),primary_key=True)
    endpoint_id=Column(Integer,ForeignKey('endpoints.id',ondelete='CASCADE'),primary_key=True)
    label=Column(String(80),nullable=False)
