from collections import Counter
from shutil import copyfile

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend import import_data
from backend.db.database import Base
from backend.models import Bed, BedAssignment, Encounter, Equipment, EquipmentAssignment, Patient, Staff
from backend.services.patient_lifecycle import approve_encounter, complete_bed_cleaning, discharge_encounter


@pytest.fixture
def fresh_demo(monkeypatch):
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    sessions = sessionmaker(engine, autoflush=False)
    monkeypatch.setattr(import_data, "SessionLocal", sessions)
    try:
        yield sessions
    finally:
        engine.dispose()


def check_seed(db):
    assert db.query(Staff).count() == 45
    patients = db.query(Patient).all()
    assert len(patients) == 1000
    assert all(p.current_status == "WAITING" for p in patients)
    assert sorted((e.patient_id, e.status) for e in db.query(Encounter)) == sorted(
        (p.patient_id, "WAITING") for p in patients
    )
    assert Counter(b.status for b in db.query(Bed)) == {"AVAILABLE": 91, "CLEANING": 9}
    assert Counter(e.status for e in db.query(Equipment)) == {"AVAILABLE": 70, "MAINTENANCE": 10}
    assert db.query(BedAssignment).count() == db.query(EquipmentAssignment).count() == 0


@pytest.mark.parametrize("run", [1, 2])
def test_first_run(fresh_demo, run):
    import_data.main()
    with fresh_demo() as db:
        check_seed(db)
    with pytest.raises(RuntimeError, match="already contain records"):
        import_data.main()
    with fresh_demo() as db:
        check_seed(db)
        visit = db.query(Encounter).filter_by(acuity=5, ventilator_required=True, isolation_required=False).first()
        bed = db.query(Bed).filter_by(bed_type="ICU", status="AVAILABLE").first()
        approve_encounter(db, visit.encounter_id, bed.bed_id)
        db.commit()
        device = db.get(Equipment, db.query(EquipmentAssignment).one().equipment_id)
        assert (bed.status, device.status) == ("OCCUPIED", "IN_USE")
        discharge_encounter(db, visit.encounter_id)
        db.commit()
        assert (bed.status, device.status) == ("CLEANING", "AVAILABLE")
        complete_bed_cleaning(db, bed.bed_id)
        db.commit()
        assert bed.status == "AVAILABLE"


def test_import_rollback(fresh_demo, monkeypatch):
    def fail(db):
        db.flush()
        assert db.query(Bed).count() == 100
        raise ValueError("bad staff data")

    monkeypatch.setattr(import_data, "import_staff", fail)
    with pytest.raises(ValueError, match="bad staff"):
        import_data.main()
    with fresh_demo() as db:
        for model in (Patient, Encounter, Bed, Staff, Equipment):
            assert db.query(model).count() == 0


def test_other_csv_directory_keeps_source_occupancy(fresh_demo, monkeypatch, tmp_path):
    for name in ("beds.csv", "patients.csv", "equipment.csv", "staff.csv"):
        copyfile(import_data.DEMO_DIR / name, tmp_path / name)
    monkeypatch.setattr(import_data, "DATA_DIR", tmp_path)
    import_data.main()
    with fresh_demo() as db:
        assert db.query(Bed).filter_by(status="OCCUPIED").count() == 73
        assert db.query(Equipment).filter_by(status="IN_USE").count() == 42


def test_demo_keeps_out_of_service_beds(monkeypatch, fresh_demo, tmp_path):
    (tmp_path / "beds.csv").write_text(
        "bed_id,bed_type,ward,status,isolation_capable\n"
        "B1,ICU,North,OUT_OF_SERVICE,YES\n", encoding="utf8",
    )
    monkeypatch.setattr(import_data, "DATA_DIR", tmp_path)
    with fresh_demo() as db:
        import_data.import_beds(db, demo=True)
        db.flush()
        bed = db.get(Bed, "B1")
        assert bed.status == "OUT_OF_SERVICE" and bed.isolation_capable
