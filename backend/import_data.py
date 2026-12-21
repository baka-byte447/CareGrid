import csv
from datetime import datetime
from pathlib import Path

from backend.db.database import SessionLocal
from backend.models.patient import Patient
from backend.models.bed import Bed
from backend.models.staff import Staff
from backend.models.equipment import Equipment
from backend.models.encounter import Encounter


DEMO_DIR = Path(__file__).resolve().parents[1] / "data" / "synthetic"
DATA_DIR = DEMO_DIR


def yes_no_to_bool(value):
    return value.strip().upper() == "YES"


def percentage_to_int(value):
    return int(value.strip().replace("%", ""))


def import_patients(db):
    """Import patients from CSV and create lifecycle Encounters for WAITING patients.

    Every WAITING patient receives a companion Encounter row so that subsequent
    allocation calls (approve_encounter, discharge_encounter, etc.) can operate
    through the full lifecycle immediately after import.
    """
    imported = 0
    encounters_created = 0
    with open(f"{DATA_DIR}/patients.csv", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            patient = Patient(
                patient_id=row["patient_id"],
                age_group=row["age_group"],
                acuity=int(row["acuity"]),
                specialty=row["specialty"],
                predicted_los=float(row["predicted_los"]),
                isolation_required=yes_no_to_bool(row["isolation_required"]),
                ventilator_required=yes_no_to_bool(row["ventilator_required"]),
                arrival_time=datetime.strptime(
                    row["arrival_time"],
                    "%Y-%m-%d %H:%M:%S"
                ),
                current_status=row["current_status"],
            )
            db.add(patient)
            imported += 1

            # Create a WAITING Encounter so the patient enters the lifecycle immediately.
            # ADMITTED/DISCHARGED patients from the CSV are legacy orphans — we do not
            # fabricate BedAssignment history for them (see migration c41a7d9e2b60).
            if row["current_status"] == "WAITING":
                encounter = Encounter(
                    patient_id=row["patient_id"],
                    acuity=int(row["acuity"]),
                    specialty=row["specialty"],
                    predicted_los=float(row["predicted_los"]),
                    isolation_required=yes_no_to_bool(row["isolation_required"]),
                    ventilator_required=yes_no_to_bool(row["ventilator_required"]),
                    arrival_time=datetime.strptime(row["arrival_time"], "%Y-%m-%d %H:%M:%S"),
                    status="WAITING",
                )
                db.add(encounter)
                encounters_created += 1

    return imported, encounters_created


def import_beds(db, *, demo=False):
    imported = 0
    with open(f"{DATA_DIR}/beds.csv", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            bed = Bed(
                bed_id=row["bed_id"],
                bed_type=row["bed_type"],
                ward=row["ward"],
                status="AVAILABLE" if demo and row["status"] == "OCCUPIED" else row["status"],
                isolation_capable=yes_no_to_bool(row["isolation_capable"]),
            )
            db.add(bed)
            imported += 1
    return imported


def import_staff(db):
    imported = 0
    with open(f"{DATA_DIR}/staff.csv", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            staff = Staff(
                staff_id=row["staff_id"],
                role=row["role"],
                skill_level=row["skill_level"],
                shift=row["shift"],
                workload=percentage_to_int(row["workload"]),
            )

            db.add(staff)
            imported += 1

    return imported


def import_equipment(db, *, demo=False):
    imported = 0
    with open(f"{DATA_DIR}/equipment.csv", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        for row in reader:
            equipment = Equipment(
                equipment_id=row["equipment_id"],
                type=row["type"],
                status="AVAILABLE" if demo and row["status"] == "IN_USE" else row["status"],
                location=row["location"],
            )

            db.add(equipment)
            imported += 1

    return imported


def main():
    db = SessionLocal()

    try:
        # These checks start the transaction used for the entire import.
        tables = (
            ("patients", Patient),
            ("beds", Bed),
            ("staff", Staff),
            ("equipment", Equipment),
        )
        populated_tables = [
            table_name
            for table_name, model in tables
            if db.query(model).first() is not None
        ]
        if populated_tables:
            raise RuntimeError(
                "Import aborted: target tables already contain records: "
                f"{', '.join(populated_tables)}. No CSV data was imported."
            )

        # The bundled snapshot has no patient links for occupied resources.
        demo = Path(DATA_DIR).resolve() == DEMO_DIR
        patient_count, encounter_count = import_patients(db)
        imported_counts = {
            "patients": patient_count,
            "encounters (WAITING)": encounter_count,
            "beds": import_beds(db, demo=demo),
            "staff": import_staff(db),
            "equipment": import_equipment(db, demo=demo),
        }

        db.commit()

        for table_name, count in imported_counts.items():
            print(f"Imported {table_name}: {count} records")
        print("CSV data imported successfully.")

    except Exception as e:
        db.rollback()
        print(f"Import failed: {e}")
        raise

    finally:
        db.close()

if __name__ == "__main__":
    main()
