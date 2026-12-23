from datetime import datetime, timezone
from sqlalchemy import Index, Text, text, JSON, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column
from backend.db.database import Base


class FhirResource(Base):
    __tablename__ = "fhir_resources"
    reference: Mapped[str] = mapped_column(String(80), primary_key=True)
    local_id: Mapped[str] = mapped_column(String(64))
    resource: Mapped[dict] = mapped_column(JSON)


class TelemetryRecord(Base):
    __tablename__ = "telemetry_records"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    encounter_id: Mapped[int] = mapped_column(ForeignKey("encounters.encounter_id"), index=True)
    observed_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    observations: Mapped[dict] = mapped_column(JSON)
    score: Mapped[int] = mapped_column(Integer)
    risk: Mapped[str] = mapped_column(String(20))
    transfer_requested: Mapped[bool]


class SurgeSimulationRun(Base):
    __tablename__ = "surge_simulation_runs"
    execution: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    requested_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    parameters: Mapped[dict] = mapped_column(JSON)
    operations: Mapped[dict] = mapped_column(JSON)


class TransferRequestRecord(Base):
    __tablename__ = "icu_transfer_requests"
    __table_args__ = (
        Index("uq_icu_request_active", "encounter_id", unique=True,
              sqlite_where=text("closed_at IS NULL"), postgresql_where=text("closed_at IS NULL")),
    )
    id: Mapped[int] = mapped_column(primary_key=True)
    encounter_id: Mapped[int] = mapped_column(ForeignKey("encounters.encounter_id"))
    observation_id: Mapped[int] = mapped_column(ForeignKey("telemetry_records.id"), unique=True)
    status: Mapped[str] = mapped_column(String(20), default="OPEN")
    requested_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    requested_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    acknowledged_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    closed_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    reason: Mapped[str | None] = mapped_column(Text)
    resolution: Mapped[str | None] = mapped_column(String(30))
