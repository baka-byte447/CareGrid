"""Execution evidence is private, atomic and tied to the model that actually ran."""
from datetime import datetime, timedelta
from hashlib import sha256
from types import SimpleNamespace

import numpy as np
import pytest
from sqlalchemy import select

from backend.api import main
from backend.models import (AllocationRecommendation, Bed, BedAssignment, Equipment,
                            EquipmentAssignment, Patient, SurgeSimulationRun)
from ml.los import predictor
from rl.serving.numpy_policy import NumpyQPolicy
from rl.serving.service import AllocationService, DEFAULT_MODEL_PATH
from safety.layer import SafetyConfig, SafetyLayer
from simulator.hospital.state import Bed as SimBed, Equipment as SimEquipment, HospitalState
from simulator.patients.patient import Patient as SimPatient

RUN = dict(adaptive=True, arrival_rate_multiplier=2, duration_hours=12)


def test_cached_policy_does_not_share_review_history():
    first = main.get_allocation_service()
    second = main.get_allocation_service()
    assert first.policy is second.policy and first.policy is not None
    now = datetime(2026, 1, 1)
    patient = SimPatient("Synthetic", "36-50", 2, "General", 3, False, False, now)
    first.safety_layer.review(patient, HospitalState(current_time=now), 3)
    assert first.safety_layer.stats["reviewed"] == 1
    assert not second.safety_layer.stats and not second.safety_layer.audit_records
    assert not main.get_allocation_service().safety_layer.audit_records


def recommend(client, db, algorithm="dqn_safe"):
    patient = db.query(Patient).filter_by(current_status="WAITING", acuity=5).first()
    response = client.post("/allocation/recommend", json={"patient_id": patient.patient_id,
                                                         "algorithm": algorithm})
    assert response.status_code == 200
    body = response.json()
    assert "execution" not in body and "features" not in body
    return body, db.get(AllocationRecommendation, body["recommendation_id"])


def test_replay_recommendation(client, db_session):
    body, row = recommend(client, db_session)
    assert body["los_model_status"] == "trained"
    assert len(row.model_version) <= 50
    models, data = row.execution["models"], row.execution["evidence"]
    assert set(models) == {"bed", "los"}
    assert data["clock"] == "demo" and data["observation_version"] == 2
    model = NumpyQPolicy(DEFAULT_MODEL_PATH)
    assert model.artifact == models["bed"]
    features, inputs = np.array(data["features"], dtype=np.float32), data["inputs"]
    assert len(features) == 17
    np.testing.assert_allclose(model.q_values(features), row.q_values, atol=0.000051, rtol=0)
    proposal = model.best_action(features, inputs["mask"])
    assert proposal == data["proposed"] == row.proposed_action
    # Rebuild only the capabilities that affect independent safety.
    now = datetime(2026, 1, 1)
    state = HospitalState(current_time=now)
    for i, tier in enumerate(("ICU", "STEP_DOWN", "WARD")):
        violations = inputs["violations"][i]
        if "NO_FREE_BED" not in violations:
            state.beds[tier] = SimBed(tier, tier, "Unit", "AVAILABLE",
                                      "ISOLATION_BED_REQUIRED" not in violations)
    if any("NO_FREE_BED" not in v and "NO_VENTILATOR" not in v for v in inputs["violations"][:3]):
        state.equipment["V"] = SimEquipment("V", "VENTILATOR", "AVAILABLE", "Unit")
    patient = SimPatient("Synthetic", "36-50", inputs["acuity"], "General", 3, inputs["isolation"],
                         inputs["ventilator"], now - timedelta(hours=inputs["wait_hours"]))
    config = data["safety"].copy()
    config["max_wait_hours"] = {int(k): v for k, v in config["max_wait_hours"].items()}
    review = SafetyLayer(SafetyConfig(**config)).review(patient, state, proposal)
    assert review.final_action == data["final"] == row.final_action
    assert review.guardrail_triggered == data["guardrail"]
    assert review.status == data["disposition"]
    _, rules = recommend(client, db_session, "rule_based")
    assert not rules.execution["models"] and rules.execution["executed"] == "rule_based"
    assert row.model_version != rules.model_version
    rules_data = rules.execution["evidence"]
    assert rules_data["inputs"]["mask"][rules_data["final"]]
    assert rules_data["proposed"] == rules_data["final"]


def test_cache_fingerprints(tmp_path, monkeypatch):
    path = tmp_path / "weights.npz"
    path.write_bytes(DEFAULT_MODEL_PATH.read_bytes())
    model = NumpyQPolicy(path)
    expected = sha256(path.read_bytes()).hexdigest()
    path.write_bytes(b"replacement")
    assert model.artifact["sha256"] == expected != sha256(path.read_bytes()).hexdigest()
    los = tmp_path / "test.joblib"
    los.write_bytes(predictor.DEFAULT_MODEL.read_bytes())
    monkeypatch.setattr(predictor, "DEFAULT_MODEL", los)
    loaded = predictor.get_los_predictor()
    expected = sha256(los.read_bytes()).hexdigest()
    los.write_bytes(b"replacement")
    assert predictor.get_los_predictor() is loaded
    assert loaded.artifact["sha256"] == expected != sha256(los.read_bytes()).hexdigest()


def test_independent_outages(client, db_session, tmp_path, monkeypatch):
    for bed, los in [(True, True), (False, True), (True, False), (False, False)]:
        service = AllocationService(model_path=None if bed else tmp_path / "private.npz",
                                    los_predictor=None if los else predictor.FallbackLOSPredictor())
        monkeypatch.setattr(main, "get_allocation_service", lambda: service)
        body, row = recommend(client, db_session)
        assert body["algorithm"] == ("dqn_safe" if bed else "rule_based_fallback")
        assert body["los_model_status"] == ("trained" if los else "fallback" if bed else "unavailable")
        assert (body["los_estimate_days"] is not None) == los
        assert "private" not in str(body)
        assert ("bed" in row.execution["models"]) == bed
        assert ("los" in row.execution["models"]) == los
        assert (row.execution["evidence"].get("assumed_days") == 3) == (bed and not los)


def test_replay_surge_and_isolation(admin_client, db_session):
    def operational():
        return [db_session.execute(select(m.__table__).order_by(*m.__table__.primary_key)).all()
                for m in (Patient, Bed, Equipment, BedAssignment, EquipmentAssignment)]
    before = operational()
    response = admin_client.post("/surge/simulate", json=RUN)
    assert response.status_code == 200
    assert "execution" not in response.json()
    row = db_session.query(SurgeSimulationRun).one()
    data = row.execution["evidence"]
    assert set(row.execution["models"]) == {"bed", "resource", "surge", "los"}
    assert len(data["csv_sha256"]) == 4 and data["counts"]["reviewed"] > 0
    replay = admin_client.post("/surge/simulate", json=row.parameters)
    assert replay.status_code == 200
    new = db_session.query(SurgeSimulationRun).order_by(SurgeSimulationRun.id.desc()).first()
    assert new.execution["models"] == row.execution["models"]
    other = new.execution["evidence"]
    for key in ("csv_sha256", "decision_sha256", "counts", "interventions", "seed", "safety"):
        assert other[key] == data[key]
    assert other["metrics"] == data["metrics"]  # identical rounded responses, zero tolerance
    assert operational() == before


@pytest.mark.parametrize("agent", ["SurgeAgent", "ResourceManagerAgent"])
def test_required_agent_failure(agent, admin_client, db_session, monkeypatch):
    def bad(*args):
        raise ValueError("private details")
    monkeypatch.setattr("backend.services.surge." + agent + ".load", bad)
    response = admin_client.post("/surge/simulate", json=RUN)
    assert response.status_code == 503 and "private" not in response.text
    assert "policy unavailable" in response.text
    assert db_session.query(SurgeSimulationRun).count() == 0


@pytest.mark.parametrize("failure", ["nan", "exception"])
def test_mixed_fallback(failure, admin_client, db_session, monkeypatch):
    def invalid(*args):
        if failure == "exception":
            raise ValueError("private details")
        return float("nan")

    model = SimpleNamespace(predict=invalid, predict_many=lambda patients: [invalid(p) for p in patients])
    monkeypatch.setattr(predictor, "get_los_predictor", lambda: model)
    monkeypatch.setattr("backend.services.surge.get_los_predictor", lambda: model)
    body, _ = recommend(admin_client, db_session)
    assert body["los_model_status"] == "fallback" and body["los_estimate_days"] is None
    original = NumpyQPolicy.q_values
    calls = 0

    def flaky(self, obs):
        nonlocal calls
        calls += 1
        if calls == 2:
            return np.full(4, invalid())
        return original(self, obs)

    monkeypatch.setattr(NumpyQPolicy, "q_values", flaky)
    result = admin_client.post("/surge/simulate", json=RUN).json()
    assert result["policy_status"]["bed"] == "mixed"
    assert result["bed_fallback_count"] == 1
    assert result["los_model_status"] == "fallback" and result["assumed_los_days"] == 3
    row = db_session.query(SurgeSimulationRun).one()
    assert "los" not in row.execution["models"]
    assert row.execution["evidence"]["counts"]["bed_fallback"] == 1


def test_surge_commit_failure(admin_client, db_session, monkeypatch):
    def fail():
        db_session.flush()
        raise RuntimeError("private details")
    monkeypatch.setattr(db_session, "commit", fail)
    response = admin_client.post("/surge/simulate", json=RUN)
    assert response.status_code == 500 and "private" not in response.text
    assert db_session.query(SurgeSimulationRun).count() == 0


def test_bed_artifact_unavailable_after_success(admin_client, db_session, monkeypatch, tmp_path):
    from rl.serving import service
    good = admin_client.post("/surge/simulate", json=RUN).json()
    assert good["policy_status"]["bed"] == "trained"
    monkeypatch.setattr(service, "DEFAULT_MODEL_PATH", tmp_path / "missing.npz")
    for degraded in (False, True):
        if degraded:
            monkeypatch.setattr(predictor, "DEFAULT_MODEL", tmp_path / "missing.joblib")
        response = admin_client.post("/surge/simulate", json=RUN)
        assert response.status_code == 200
        body = response.json()
        assert body["policy_status"]["bed"] == "lowest_feasible"
        assert body["los_model_status"] == ("fallback" if degraded else "trained")
        assert body["assumed_los_days"] is None
        latest = db_session.query(SurgeSimulationRun).order_by(SurgeSimulationRun.id.desc()).first()
        assert "bed" not in latest.execution["models"]
        assert body["bed_fallback_count"] == latest.execution["evidence"]["counts"]["reviewed"] > 0


def test_incompatible_and_nonfinite_bed_policy(client, db_session, tmp_path, monkeypatch):
    file = tmp_path / "bad.npz"
    file.write_bytes(b"incompatible")
    bad = AllocationService(model_path=file)
    for service in (bad, AllocationService()):
        if service.policy:
            monkeypatch.setattr(service.policy, "q_values", lambda obs: np.full(4, np.nan))
        monkeypatch.setattr(main, "get_allocation_service", lambda: service)
        body, row = recommend(client, db_session)
        assert body["algorithm"] == "rule_based_fallback" and body["q_values"] is None
        assert row.execution["requested"] == "dqn_safe" and "bed" not in row.execution["models"]
        assert "bad.npz" not in str(body)


def test_invalid_outcome_rolls_back(admin_client, db_session, monkeypatch):
    monkeypatch.setattr(main, "compute_metrics", lambda *args, **kwargs: {})
    assert admin_client.post("/surge/simulate", json=RUN).status_code == 500
    assert db_session.query(SurgeSimulationRun).count() == 0


def test_recommendation_commit_failure(client, db_session, monkeypatch):
    def fail():
        assert db_session.query(AllocationRecommendation).one().execution
        raise RuntimeError("synthetic commit failure")

    monkeypatch.setattr(db_session, "commit", fail)
    patient = db_session.query(Patient).filter_by(current_status="WAITING", acuity=5).first()
    response = client.post("/allocation/recommend", json={"patient_id": patient.patient_id, "algorithm": "dqn_safe"})
    assert response.status_code == 500 and "synthetic commit failure" not in response.text
    assert db_session.query(AllocationRecommendation).count() == 0
