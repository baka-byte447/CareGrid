"""Dashboard snapshots use the demo timeline or an explicit operational UTC clock."""
import os
from datetime import datetime, timezone
from sqlalchemy import func
from sqlalchemy.orm import Session

from backend.models import Bed, BedAssignment, Encounter, Equipment
from backend.models import Patient as PatientRow
from simulator.hospital.state import Bed as SimBed
from simulator.hospital.state import Equipment as SimEquipment
from simulator.hospital.state import HospitalState
from simulator.patients.patient import Patient as SimPatient


def utc_now():
    return datetime.now(timezone.utc)


def naive_utc(value):
    return value.astimezone(timezone.utc).replace(tzinfo=None) if value.tzinfo else value


def clock_mode() -> str:
    mode = os.getenv("CAREGRID_CLOCK_MODE", "demo")
    if mode not in ("demo", "operational"):
        raise ValueError("CAREGRID_CLOCK_MODE must be demo or operational")
    return mode


def build_hospital_state(db: Session, *, clock=None) -> HospitalState:
    """Snapshot of current beds, equipment, waiting queue, admitted patients, and time.

    Queue membership
    ~~~~~~~~~~~~~~~~
    Patients with ``current_status == "WAITING"`` are authoritative for the queue.
    ``patients.current_status`` is kept in sync by ``patient_lifecycle.py``; it
    is denormalized from (and must agree with) the corresponding ``Encounter.status``.

    Admitted-patient map
    ~~~~~~~~~~~~~~~~~~~~
    ``state.admitted_patients`` is populated from active ``BedAssignment`` rows
    (those without a ``released_at``).  Legacy OCCUPIED beds without a matching
    BedAssignment are intentionally excluded (see migration c41a7d9e2b60).
    """
    state = HospitalState()

    # --- Beds ---
    for b in db.query(Bed).all():
        state.beds[b.bed_id] = SimBed(
            bed_id=b.bed_id, bed_type=b.bed_type, ward=b.ward,
            status=b.status.upper(), isolation_capable=b.isolation_capable,
        )

    # --- Equipment ---
    for e in db.query(Equipment).all():
        state.equipment[e.equipment_id] = SimEquipment(
            equipment_id=e.equipment_id, type=e.type,
            status=e.status.upper(), location=e.location,
        )

    # --- Waiting queue (ordered by arrival time — longest wait first) ---
    waiting_patients = (
        db.query(PatientRow)
        .filter(PatientRow.current_status == "WAITING")
        .order_by(PatientRow.arrival_time)
        .all()
    )
    state.waiting_queue = [p.patient_id for p in waiting_patients]

    # --- Admitted-patient map (patient_id -> bed_id) from active BedAssignments ---
    active_assignments = (
        db.query(BedAssignment.bed_id, Encounter.patient_id)
        .join(Encounter, Encounter.encounter_id == BedAssignment.encounter_id)
        .filter(BedAssignment.released_at.is_(None))
        .all()
    )
    state.admitted_patients = {patient_id: bed_id for bed_id, patient_id in active_assignments}

    mode = clock_mode()
    latest = db.scalar(func.max(PatientRow.arrival_time)) if mode == "demo" else None
    state.current_time = naive_utc(latest or (clock or utc_now)())

    return state


def to_simulator_patient(row: PatientRow) -> SimPatient:
    return SimPatient(
        patient_id=row.patient_id, age_group=row.age_group, acuity=row.acuity,
        specialty=row.specialty, predicted_los=row.predicted_los,
        isolation_required=row.isolation_required,
        ventilator_required=row.ventilator_required,
        arrival_time=naive_utc(row.arrival_time),
    )
