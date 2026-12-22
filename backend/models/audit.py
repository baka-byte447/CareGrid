
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, String, Text

from backend.db.database import Base


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    __table_args__ = (Index("ix_audit_time_id", "timestamp", "id"),)
    encounter_id = Column(ForeignKey("encounters.encounter_id"), nullable=True)
    actor_id = Column(ForeignKey("users.id"), nullable=True)
    recommendation_id = Column(ForeignKey("allocation_recommendations.recommendation_id"), nullable=True)
    source = Column(String(20), nullable=True)
    reason = Column(Text, nullable=True)
    patient_id = Column(String(10), nullable=True, index=True)
    bed_id = Column(String(10), nullable=True)
    action = Column(String(30), nullable=False)
    algorithm = Column(String(30), nullable=False, default="rule_based")
    timestamp = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )
