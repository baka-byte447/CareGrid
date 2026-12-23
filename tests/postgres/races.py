"""Opt in with CAREGRID_TEST_PG_BIN. Never reuse an application database."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Barrier
import os
import secrets
import socket
import subprocess
import sys
import tempfile

import pytest


@pytest.fixture(scope="module")
def hospital():
    binary = os.environ.get("CAREGRID_TEST_PG_BIN")
    if not binary or not Path(binary).is_absolute() or "backend.db.database" in sys.modules:
        pytest.fail("Run races.py separately with an absolute CAREGRID_TEST_PG_BIN directory")
    if os.environ.get("DATABASE_URL") not in (None, "", "sqlite://"):
        pytest.fail("Unset application DATABASE_URL for this isolated run")
    with tempfile.TemporaryDirectory(prefix="caregrid-pg-") as directory, pytest.MonkeyPatch.context() as env:
        root = Path(directory)
        cluster = root / "cluster"
        password = secrets.token_hex(24)
        username = "cg_" + secrets.token_hex(6)
        with socket.socket() as probe:
            probe.bind(("127.0.0.1", 0))
            port = probe.getsockname()[1]
        for key in list(os.environ):
            if key.startswith(("PG", "POSTGRES_")):
                env.delenv(key)
        env.setenv("APP_ENV", "test")
        env.setenv("PYTHON_DOTENV_DISABLED", "1")
        env.setenv("JWT_SECRET_KEY", secrets.token_hex(32))
        env.setenv("DATABASE_URL", f"postgresql+psycopg2://{username}:{password}@127.0.0.1:{port}/postgres")
        env.setenv("PGOPTIONS", "-c lock_timeout=5000 -c statement_timeout=10000")

        def run(tool, *args):
            exe = Path(binary) / (tool + (".exe" if os.name == "nt" else ""))
            subprocess.run([exe, "-D", cluster, *args], check=True, timeout=60,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))

        pw = root / "pw"
        pw.write_text(password + "\n", encoding="ascii")
        try:
            run("initdb", "-U", username, "-A", "scram-sha-256", "--pwfile", pw, "-E", "UTF8", "--no-locale")
        finally:
            pw.unlink(missing_ok=True)
        from backend.db.config import resolve_database_settings
        from backend.db.database import engine, SessionLocal
        from sqlalchemy import text
        for url in (engine.url, resolve_database_settings().url):
            if (url.host, url.port, url.username, url.database) != ("127.0.0.1", port, username, "postgres"):
                pytest.fail("Unexpected test database target")
        try:
            try:
                run("pg_ctl", "-l", root / "server.log", "-o", f"-h 127.0.0.1 -p {port}", "-w", "start")
            except subprocess.CalledProcessError:
                pytest.fail("Disposable PostgreSQL startup failed")
            with engine.connect() as conn:
                if Path(conn.scalar(text("SHOW data_directory"))).resolve() != cluster.resolve():
                    pytest.fail("Unexpected PostgreSQL cluster")
            from alembic import command
            from alembic.config import Config
            config = Config("alembic.ini")
            command.upgrade(config, "c592a16d304e")
            with engine.begin() as conn:
                conn.execute(text("INSERT INTO users (username, email, role, hashed_password, is_active, created_at) "
                                  "VALUES ('history', 'history@example.org', 'admin', 'unused', true, now())"))
                conn.execute(text("INSERT INTO surge_simulation_runs (requested_by, created_at, parameters, operations) "
                                  "SELECT id, now(), '{}', '{}' FROM users WHERE username='history'"))
            command.upgrade(config, "head")
            with engine.connect() as conn:
                assert conn.scalar(text("SELECT count(*) FROM surge_simulation_runs WHERE execution IS NULL")) == 1
            from backend.api.main import app
            from backend.auth.security import create_access_token
            from backend.models import User
            headers, actor_ids = [], []
            with SessionLocal.begin() as db:
                for name in ("first", "second"):
                    actor = User(username=name, email=name + "@example.org", role="doctor",
                                 hashed_password="unused", is_active=True)
                    db.add(actor)
                    db.flush()
                    actor_ids.append(actor.id)
                    headers.append({"Authorization": "Bearer " + create_access_token({"sub": str(actor.id)})})
            yield app, headers, SessionLocal, actor_ids
        finally:
            engine.dispose()
            if (cluster / "postmaster.pid").exists():
                run("pg_ctl", "-m", "fast", "-w", "stop")


@pytest.mark.parametrize("repeat", range(2))
@pytest.mark.parametrize("case", ["bed", "vent", "approve", "reject", "signal"])
def test_race(hospital, case, repeat):
    from fastapi.testclient import TestClient
    from backend.models import (AllocationRecommendation as Rec, AuditLog, Bed, BedAssignment,
                                Encounter, Equipment, EquipmentAssignment, TelemetryRecord, TransferRequestRecord)

    app, headers, sessions, actor_ids = hospital
    prefix = case[:3] + str(repeat)
    patients = [prefix + str(i) for i in range(2 if case in ("bed", "vent") else 1)]
    beds = ["B" + prefix + str(i) for i in range(2 if case == "vent" else 1)]
    device = "V" + prefix
    signal = case == "signal"
    with sessions.begin() as db:
        for bid in beds:
            db.add(Bed(bed_id=bid, bed_type="WARD" if signal else "ICU", ward="Test",
                       status="AVAILABLE", isolation_capable=True))
        if not signal:
            db.add(Equipment(equipment_id=device, type="VENTILATOR", status="AVAILABLE", location="ICU"))
    with TestClient(app) as client:
        def post(path, body):
            r = client.post(path, json=body, headers=headers[0])
            assert r.is_success, r.text
            return r.json()

        visits = [post("/patients/intake", dict(patient_id=pid, acuity=2 if signal else 5,
                       specialty="General", age_group="36-50", ventilator_required=not signal))["encounter_id"]
                  for pid in patients]
        jobs = []
        with sessions.begin() as db:
            # Retire unused inventory from previous cases in this disposable cluster.
            db.query(Bed).filter(Bed.status == "AVAILABLE", ~Bed.bed_id.in_(beds)).update({"status": "CLEANING"})
            db.query(Equipment).filter(Equipment.status == "AVAILABLE", Equipment.equipment_id != device).update(
                {"status": "MAINTENANCE"})
        if signal:
            post("/allocation/approve", {"patient_id": patients[0], "bed_id": beds[0]})
            jobs = [(f"/patients/{patients[0]}/telemetry", dict(respiratory_rate=26, spo2=90,
                     systolic_bp=100, pulse=110, temperature=37, consciousness="A", supplemental_oxygen=False))] * 2
        else:
            for i, pid in enumerate(patients):
                if case == "vent" and i:
                    with sessions.begin() as db:
                        db.get(Bed, beds[0]).status = "CLEANING"
                rec = post("/allocation/recommend", {"patient_id": pid})
                assert rec["recommended_bed_id"] == beds[i if case == "vent" else 0]
                jobs.append(("/allocation/approve", {"recommendation_id": rec["recommendation_id"]}))
            if case == "vent":
                with sessions.begin() as db:
                    db.get(Bed, beds[0]).status = "AVAILABLE"
            if case == "approve":
                jobs *= 2
            if case == "reject":
                jobs.append(("/allocation/reject", {**jobs[0][1], "reason": "Manual review"}))

        def total():
            return client.get("/metrics", headers=headers[0]).json()["approved_allocations"]

        before = total()
        gate = Barrier(2, timeout=10)

        def worker(i):
            path, body = jobs[i]
            gate.wait()
            return client.post(path, json=body, headers=headers[i])

        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(worker, range(2), timeout=30))
        codes = [r.status_code for r in results]
        print(case, repeat, codes, [r.json().get("status") for r in results])
        assert sorted(codes) == ([201, 201] if signal else [200, 409])
        with sessions() as db:
            def rows(model):
                return db.query(model).filter(model.encounter_id.in_(visits))
            if signal:
                assert rows(TelemetryRecord).count() == 2
                assert rows(TransferRequestRecord).filter_by(status="OPEN").count() == 1
                assert rows(AuditLog).filter_by(action="ICU_TRANSFER_REQUEST").count() == 1
                assert total() == before
                return
            winner = codes.index(200)
            approved = int(results[winner].json()["status"] == "APPROVED")
            assert total() == before + approved
            assert rows(Encounter).filter_by(status="WAITING").count() == len(visits) - approved
            assert rows(Encounter).filter_by(status="ADMITTED").count() == approved
            assert rows(BedAssignment).filter_by(released_at=None).count() == rows(BedAssignment).count() == approved
            assert rows(EquipmentAssignment).filter_by(released_at=None).count() == rows(EquipmentAssignment).count() == approved
            assert db.get(Equipment, device).status == ("IN_USE" if approved else "AVAILABLE")
            assert sum(db.get(Bed, bid).status == "OCCUPIED" for bid in beds) == approved
            decided = rows(Rec).filter(Rec.decision_status.is_not(None)).one()
            assert decided.recommendation_id == jobs[winner][1]["recommendation_id"]
            assert decided.decision_status == results[winner].json()["status"]
            assert decided.decided_by == actor_ids[winner]
            pending = rows(Rec).filter_by(decision_status=None).all()
            assert len(pending) == len(visits) - 1
            for other in pending:
                assert other.decided_by is other.decided_at is other.consumed_at is other.decision_reason is None
                assert db.get(Encounter, other.encounter_id).status == "WAITING"
            if approved:
                bed = rows(BedAssignment).one()
                equipment = rows(EquipmentAssignment).one()
                assert bed.encounter_id == equipment.encounter_id == decided.encounter_id
                assert bed.bed_id == decided.recommended_bed_id
                assert equipment.equipment_id == device
            events = rows(AuditLog).filter(AuditLog.action != "ENCOUNTER_CREATED").all()
            assert sorted(e.action for e in events) == (["ADMITTED", "APPROVED"] if approved else ["REJECTED"])
            assert all(e.recommendation_id == decided.recommendation_id and e.actor_id == decided.decided_by
                       and e.encounter_id == decided.encounter_id for e in events)


def test_simultaneous_execution_records(hospital):
    from fastapi.testclient import TestClient
    from backend.models import AllocationRecommendation

    app, headers, sessions, actor_ids = hospital
    gate = Barrier(2, timeout=10)
    with TestClient(app) as client:
        for i in range(2):
            assert client.post("/patients/intake", headers=headers[i], json=dict(
                patient_id=f"PAIR{i}", acuity=i + 2, specialty="General", age_group="36-50")).is_success

        def score(i):
            gate.wait()
            response = client.post("/allocation/recommend", headers=headers[i],
                                   json=dict(patient_id=f"PAIR{i}", algorithm="dqn_safe"))
            assert response.status_code == 200
            return response.json()["recommendation_id"]

        with ThreadPoolExecutor(2) as pool:
            ids = list(pool.map(score, range(2), timeout=30))
    with sessions() as db:
        for i, key in enumerate(ids):
            row = db.get(AllocationRecommendation, key)
            assert row.requested_by == actor_ids[i]
            assert row.execution["evidence"]["inputs"]["acuity"] == i + 2
            assert row.execution["models"]["bed"]["sha256"]
