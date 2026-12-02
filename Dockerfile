FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    APP_ENV=production

WORKDIR /app

COPY requirements-runtime.txt ./
RUN python -m pip install --no-cache-dir -r requirements-runtime.txt

COPY backend/ backend/
COPY alembic.ini ./
COPY alembic/ alembic/
COPY safety/ safety/
COPY simulator/ simulator/
COPY rl/ rl/
COPY ml/__init__.py ml/
COPY ml/los/*.py ml/los/
COPY ml/los/models/los_rf_v1.joblib ml/los/models/los_rf_v1.metadata.json ml/los/models/

COPY models/serving/*.npz models/serving/*.metadata.json models/serving/
COPY data/synthetic/beds.csv data/synthetic/staff.csv data/synthetic/equipment.csv data/synthetic/patients.csv data/synthetic/

USER 10001:10001
EXPOSE 8000
CMD ["sh", "-c", "exec python -m uvicorn backend.api.main:app --host 0.0.0.0 --port \"${PORT:-8000}\""]
