import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
from typing import List

from simulator.hospital.state import HospitalState, Bed, StaffMember, Equipment
from simulator.patients.patient import Patient


def _read_csv(path: Path, fingerprints=None) -> List[dict]:
    data = path.read_bytes()
    if fingerprints is not None:
        fingerprints[path.name] = sha256(data).hexdigest()
    return list(csv.DictReader(StringIO(data.decode("utf-8"), newline="")))


def load_hospital_state(data_dir: str, start_empty: bool = True, *, fingerprints=None) -> HospitalState:
    data_dir = Path(data_dir)
    state = HospitalState()

    for row in _read_csv(data_dir / "beds.csv", fingerprints):
        bed = Bed(
            bed_id=row["bed_id"],
            bed_type=row["bed_type"],
            ward=row["ward"],
            status="AVAILABLE" if start_empty else row["status"],
            isolation_capable=row["isolation_capable"].strip().upper() == "YES",
        )
        state.beds[bed.bed_id] = bed

    for row in _read_csv(data_dir / "staff.csv", fingerprints):
        staff = StaffMember(
            staff_id=row["staff_id"],
            role=row["role"],
            skill_level=row["skill_level"],
            shift=row["shift"],
            workload=row["workload"],
        )
        state.staff[staff.staff_id] = staff

    for row in _read_csv(data_dir / "equipment.csv", fingerprints):
        eq = Equipment(
            equipment_id=row["equipment_id"],
            type=row["type"],
            status="AVAILABLE" if start_empty else row["status"],
            location=row["location"],
        )
        state.equipment[eq.equipment_id] = eq

    return state


def load_patients(data_dir: str, filename: str = "patients.csv", *, fingerprints=None) -> List[Patient]:
    """Loads the patient arrival list used to seed the event queue."""
    data_dir = Path(data_dir)
    rows = _read_csv(data_dir / filename, fingerprints)
    return [Patient.from_csv_row(row) for row in rows]
