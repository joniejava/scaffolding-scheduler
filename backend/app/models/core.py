from sqlalchemy import Column, Integer, String, DateTime, func
from .db import Base

class Customer(Base):
    __tablename__ = "customers"
    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    billing_email = Column(String(255))
    billing_phone = Column(String(50))
    billing_address = Column(String(500))
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

from sqlalchemy import ForeignKey, Enum as SAEnum, DateTime
from sqlalchemy.orm import relationship
import enum

class PhaseType(str, enum.Enum):
    ERECT = "ERECT"
    DISMANTLE = "DISMANTLE"

class PhaseStatus(str, enum.Enum):
    SCHEDULED = "SCHEDULED"
    UP = "UP"
    AWAITING_DISMANTLE = "AWAITING_DISMANTLE"
    DOWN = "DOWN"
    CANCELLED = "CANCELLED"

class Job(Base):
    __tablename__ = "jobs"
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    customer_name = Column(String(200))
    site_address = Column(String(500))
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    phases = relationship("JobPhase", back_populates="job", cascade="all,delete-orphan")

class JobPhase(Base):
    __tablename__ = "job_phases"
    id = Column(Integer, primary_key=True)
    job_id = Column(Integer, ForeignKey("jobs.id", ondelete="CASCADE"), nullable=False)
    type = Column(SAEnum(PhaseType), nullable=False)
    status = Column(SAEnum(PhaseStatus), nullable=False, default=PhaseStatus.SCHEDULED)
    start_dt = Column(DateTime, nullable=False)
    end_dt = Column(DateTime, nullable=False)
    crew_name = Column(String(120), nullable=True)

    job = relationship("Job", back_populates="phases")

from sqlalchemy import Text
from sqlalchemy import TIMESTAMP
from sqlalchemy import ForeignKey
from sqlalchemy.orm import relationship

class Photo(Base):
    __tablename__ = "photos"
    id = Column(Integer, primary_key=True)
    phase_id = Column(Integer, ForeignKey("job_phases.id", ondelete="CASCADE"), nullable=False)
    path = Column(String(1024), nullable=False)       # local filesystem path
    url = Column(String(1024), nullable=False)        # public-ish URL via StaticFiles
    kind = Column(String(50), nullable=False, default="SITE")  # e.g., SITE/BEFORE/AFTER
    taken_ts = Column(TIMESTAMP(timezone=True), nullable=True)
    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    phase = relationship("JobPhase", backref="photos")
