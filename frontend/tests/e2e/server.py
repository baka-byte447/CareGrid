"""Run one disposable API until the Playwright fixture closes stdin."""
import os
import secrets
import socket
import sys
import tempfile
import threading
from datetime import datetime
from pathlib import Path


def main():
    root = Path(__file__).resolve().parents[3]
    os.chdir(root)
    sys.path.insert(0, str(root))
    with tempfile.TemporaryDirectory(prefix="caregrid-e2e-") as directory:
        path = Path(directory).resolve() / "hospital.sqlite"
        os.environ.update(
            APP_ENV="test", PYTHON_DOTENV_DISABLED="1",
            DATABASE_URL=f"sqlite:///{path.as_posix()}",
            JWT_SECRET_KEY=secrets.token_hex(32),
            CORS_ORIGINS="http://127.0.0.1",
        )
        import uvicorn
        from alembic import command
        from alembic.config import Config
        from backend.db.database import engine, SessionLocal

        if engine.url.drivername != "sqlite" or Path(engine.url.database).resolve() != path or path.exists():
            raise RuntimeError("Expected a new temporary SQLite database")
        command.upgrade(Config("alembic.ini"), "head")
        from backend.api.main import app
        from backend.auth.security import hash_password
        from backend.models import Bed, Equipment, Patient, User
        from backend.services.patient_lifecycle import create_encounter

        try:
            with SessionLocal.begin() as db:
                for role in ("admin", "doctor", "nurse"):
                    db.add(User(username=f"test_{role}", email=f"{role}@example.com", role=role,
                                hashed_password=hash_password(os.environ["E2E_PASSWORD"]), is_active=True))
                db.add(Bed(bed_id="ICU01", bed_type="ICU", ward="ICU", status="AVAILABLE",
                           isolation_capable=True))
                db.add(Equipment(equipment_id="VENT01", type="VENTILATOR", status="AVAILABLE", location="ICU"))
                db.add(Patient(patient_id="TEST01", age_group="36-50", acuity=5, specialty="Pulmonology",
                               predicted_los=2, isolation_required=True, ventilator_required=True,
                               arrival_time=datetime(2026, 1, 1, 8), current_status="WAITING"))
                db.flush()
                create_encounter(db, "TEST01")

            with socket.socket() as listener:
                listener.bind(("127.0.0.1", 0))
                server = uvicorn.Server(uvicorn.Config(app, log_level="warning"))

                def shutdown():
                    sys.stdin.read()
                    server.should_exit = True

                threading.Thread(target=shutdown, daemon=True).start()
                print(f"API_PORT={listener.getsockname()[1]}", flush=True)
                server.run(sockets=[listener])
        finally:
            engine.dispose()


if __name__ == "__main__":
    main()
