from datetime import UTC, datetime

from sqlalchemy import Column, DateTime, Float, Integer, String, UniqueConstraint

from db.database import Base


def utc_now() -> datetime:
    return datetime.now(UTC)


class EnvironmentData(Base):
    __tablename__ = "environment_data"
    __table_args__ = (UniqueConstraint("city", "pollutant", "timestamp", name="uq_environment_data"),)

    id = Column(Integer, primary_key=True, index=True)
    city = Column(String(255), nullable=False, index=True)
    pollutant = Column(String(50), nullable=False, index=True)
    value = Column(Float, nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)


class ImpactScore(Base):
    __tablename__ = "impact_scores"

    id = Column(Integer, primary_key=True, index=True)
    city = Column(String(255), nullable=False, index=True)
    score = Column(Float, nullable=False)
    risk_level = Column(String(50), nullable=False, index=True)
    calculated_at = Column(DateTime(timezone=True), nullable=False, default=utc_now, index=True)
