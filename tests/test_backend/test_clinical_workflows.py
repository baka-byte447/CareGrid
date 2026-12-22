from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import select

from backend.auth.security import create_access_token
from backend.models import (AuditLog, Bed, BedAssignment, Encounter, Equipment, EquipmentAssignment,
                            FhirResource, Patient, User, TelemetryRecord)


def identity(db, role):
    user = User(username="clinical_" + role, email=role + "@example.org",
                hashed_password="unused", role=role, is_active=True)
    db.add(user)
    db.commit()
    return {"Authorization": "Bearer " + create_access_token(data={"sub": str(user.id)})}


def visit(status="arrived", bed=None):
    data = {"resourceType": "Encounter", "id": "visit", "class": {"code": "IMP"},
            "status": status, "subject": {"reference": "Patient/incoming"}}
    if bed:
        data["location"] = [{"location": {"reference": "Location/" + bed}}]
    return data


def bundle(*items):
    return {"resourceType": "Bundle", "type": "transaction", "entry": [
        {"resource": item, "request": {"method": "POST", "url": item["resourceType"]}}
        for item in items]}


def triage(code="2"):
    return {"resourceType": "Condition", "id": "triage", "subject": {"reference": "Patient/incoming"},
            "severity": {"coding": [{"system": "urn:caregrid:acuity", "code": code}]}}


def snapshot(db):
    return [db.execute(select(model.__table__).order_by(*model.__table__.primary_key)).all()
            for model in (Patient, Encounter, Bed, Equipment, BedAssignment, EquipmentAssignment,
                          FhirResource, AuditLog, TelemetryRecord)]


@pytest.mark.parametrize("role", ["nurse", "doctor", "admin", "operator"])
def test_fhir_roles(client, db_session, role):
    headers = identity(db_session, role)
    def send(data):
        return client.post("/fhir/" + data["resourceType"], json=data, headers=headers)

    patient = {"resourceType": "Patient", "id": "incoming", "birthDate": "1980-01-01"}
    intake = bundle(patient, triage(), visit())
    wards = db_session.query(Bed).filter_by(bed_type="WARD").limit(2).all()
    admit = visit("in-progress", wards[0].bed_id)
    transfer = visit("in-progress", wards[1].bed_id)
    device = {"resourceType": "Device", "id": "new", "status": "active"}
    if role == "operator":
        for item in [intake, admit, transfer, visit("finished"), bundle(device)]:
            assert send(item).status_code == 403
        return
    assert send(intake).status_code == 201
    assert send(visit()).status_code == 201
    if role == "nurse":
        for item in [admit, visit("finished"), bundle(device), bundle(triage("3")),
                     bundle(dict(patient, birthDate="1950-01-01"), admit)]:
            before = snapshot(db_session)
            result = send(item)
            assert result.status_code == 403
            assert result.json()["resourceType"] == "OperationOutcome"
            assert snapshot(db_session) == before
        assert client.post("/fhir/Encounter", json=admit).status_code == 201
        assert send(admit).status_code == 201
        for item in [transfer, visit("finished")]:
            before = snapshot(db_session)
            assert send(item).status_code == 403
            assert snapshot(db_session) == before
        return
    assert send(bundle(device, admit)).status_code == 201
    assert send(admit).status_code == 201
    assert send(bundle(triage("5"))).status_code == 422
    assert send(transfer).status_code == 201
    assert send(visit("finished")).status_code == 201
    event = db_session.query(AuditLog).filter_by(action="ADMITTED").one()
    assert event.source == "fhir" and event.actor_id and event.encounter_id
    assert event.recommendation_id is None


def test_audit_cursor(admin_client, db_session):
    stamp = datetime(2026, 1, 1, tzinfo=timezone.utc)
    db_session.add_all(AuditLog(action="OLD", timestamp=stamp) for _ in range(107))
    db_session.commit()
    expected = [row.id for row in db_session.query(AuditLog).order_by(AuditLog.id.desc())]
    seen = []
    params = {"limit": 25}
    while True:
        response = admin_client.get("/audit/events", params=params)
        assert response.status_code == 200
        body = response.json()
        seen.extend(row["id"] for row in body["audit"])
        assert all(row["actor_id"] is None and row["encounter_id"] is None for row in body["audit"])
        if not body["next_cursor"]:
            break
        params["cursor"] = body["next_cursor"]
        db_session.add(AuditLog(action="NEW", timestamp=stamp))
        db_session.commit()
    assert seen == expected
    for params in ({"cursor": "bad"}, {"limit": 101}, {"limit": 0}):
        assert admin_client.get("/audit/events", params=params).status_code == 422


SIGNAL = dict(respiratory_rate=26, spo2=90, systolic_bp=100, pulse=110, temperature=37,
              consciousness="A", supplemental_oxygen=False)


def start_visit(client, db, pid="VISIT", age="36-50"):
    intake = client.post("/patients/intake", json=dict(patient_id=pid, age_group=age, specialty="General", acuity=2))
    assert intake.status_code == 201
    rec = client.post("/allocation/recommend", json={"patient_id": pid}).json()
    assert client.post("/allocation/approve", json={"recommendation_id": rec["recommendation_id"]}).status_code == 200
    return intake.json()["encounter_id"], rec["recommended_bed_id"]


def test_request_history_and_readmission(client, db_session):
    db = db_session
    nurse = identity(db, "nurse")
    visit_id, bed = start_visit(client, db)
    path = "/patients/VISIT/telemetry"
    for _ in range(22):
        assert client.post(path, json=SIGNAL, headers=nurse).status_code == 201
    assert db.query(TelemetryRecord).count() == 22
    assert len(client.get("/clinical/activity").json()["telemetry"]) == 20
    request, = client.get("/clinical/requests", headers=nurse).json()
    assert request["observation_id"] == 1
    assert db.query(AuditLog).filter_by(action="ICU_TRANSFER_REQUEST").count() == 1
    url = f"/encounters/{visit_id}/requests/{request['id']}"
    ack = {"action": "acknowledge"}
    assert client.post(url, json=ack, headers=nurse).status_code == 403
    assert client.post("/encounters/1/requests/1", json=ack).status_code == 409
    assert client.post(url, json={"action": "close", "reason": "reviewed"}).status_code == 409
    assert client.post(url, json=ack).status_code == 200
    assert client.post(url, json=ack).status_code == 409
    assert client.post(url, json={"action": "close", "reason": "  "}).status_code == 422
    assert client.post(url, json={"action": "close", "reason": "Reviewed"}).status_code == 200
    assert client.post(url, json=ack).status_code == 409
    assert db.get(Bed, bed).status == "OCCUPIED"
    assert db.get(Encounter, visit_id).acuity == 5
    assert client.post(path, json=SIGNAL).status_code == 201
    assert client.post("/patients/VISIT/transfer", json={"destination_bed_id": bed}).status_code == 409
    assert len(client.get("/clinical/requests").json()) == 1
    assert client.post("/patients/VISIT/discharge").is_success
    second, _ = start_visit(client, db)
    assert second != visit_id and not client.get("/clinical/requests").json()
    history = client.get("/clinical/requests?history=true").json()
    assert [row["resolution"] for row in history] == ["DISCHARGE", "MANUAL"]
    assert all(row["encounter_id"] == visit_id and row["closed_by"] for row in history)
    assert history[1]["acknowledged_by"] and history[1]["reason"] == "Reviewed"


@pytest.mark.parametrize("resolution", ["ICU_TRANSFER", "DISCHARGE"])
def test_fhir_resolves_request_atomically(client, db_session, resolution):
    db = db_session
    ward = db.query(Bed).filter_by(bed_type="WARD").first()
    icu = db.query(Bed).filter_by(bed_type="ICU").first()
    data = bundle({"resourceType": "Patient", "id": "incoming", "birthDate": "1980-01-01"},
                  triage(), visit("in-progress", ward.bed_id))
    assert client.post("/fhir/Bundle", json=data).status_code == 201
    assert client.post("/patients/incoming/telemetry", json=SIGNAL).status_code == 201
    change = visit("in-progress", icu.bed_id) if resolution == "ICU_TRANSFER" else visit("finished")
    bad = dict(visit(), id="missing", subject={"reference": "Patient/missing"})
    before = snapshot(db)
    assert client.post("/fhir/Bundle", json=bundle(change, bad)).status_code == 422
    assert snapshot(db) == before
    assert client.get("/clinical/requests").json()[0]["status"] == "OPEN"
    assert client.post("/fhir/Encounter", json=change).status_code == 201
    assert client.get("/clinical/requests").json() == []
    assert client.get("/clinical/requests?history=true").json()[0]["resolution"] == resolution
    assert db.query(AuditLog).filter_by(action="ICU_REQUEST_CLOSED").one().source == "fhir"


def test_visit_attribution_and_audit_denial(client, db_session):
    db = db_session
    admin = identity(db, "admin")
    assert client.get("/audit/events").status_code == 403
    first, _ = start_visit(client, db)
    assert client.post("/patients/VISIT/discharge").is_success
    second = client.post("/patients/intake", json=dict(patient_id="VISIT", age_group="36-50",
                         specialty="General", acuity=2)).json()["encounter_id"]
    rec = client.post("/allocation/recommend", json={"patient_id": "VISIT"}).json()
    assert client.post("/allocation/reject", headers=admin, json={
        "recommendation_id": rec["recommendation_id"], "reason": "Second visit review"}).is_success
    events = client.get("/audit/events", headers=admin).json()["audit"]
    by_action = {row["action"]: row for row in events}
    approved, rejected = by_action["APPROVED"], by_action["REJECTED"]
    assert approved["encounter_id"] == by_action["ADMITTED"]["encounter_id"] == first
    assert approved["recommendation_id"] == by_action["ADMITTED"]["recommendation_id"]
    assert rejected["encounter_id"] == second != first
    assert rejected["reason"] == "Second visit review" and rejected["recommendation_id"] == rec["recommendation_id"]
    assert approved["actor_id"] != rejected["actor_id"]
    assert approved["source"] == rejected["source"] == "api"


def test_unsupported_requests_skip_models(client, db_session, monkeypatch):
    from backend.api import main
    from ml.los import predictor
    calls = []
    monkeypatch.setattr(main, "get_allocation_service", lambda: calls.append("dqn"))
    monkeypatch.setattr(predictor, "get_los_predictor", lambda: calls.append("los"))
    for i, age in enumerate(("Unknown", "0-17", "31-50")):
        pid = f"OUT{i}"
        encounter_id, bid = start_visit(client, db_session, pid, age)
        assert db_session.get(Encounter, encounter_id).los_estimate_days is None
        if i < 2:
            assert client.post(f"/patients/{pid}/telemetry", json=SIGNAL).status_code == 422
        beds = client.get("/beds?include_eligibility=true").json()["beds"]
        assert next(b for b in beds if b["bed_id"] == bid)["predicted_los"] is None
    patients = client.get("/patients?include_eligibility=true").json()["patients"]
    assert all(not p["eligibility"]["los"] for p in patients if p["patient_id"].startswith("OUT"))
    for age, specialty in [("0-17", "General"), ("Unknown", "General"), ("36-50", "Emergency")]:
        intake = client.post("/patients/intake", json=dict(age_group=age, specialty=specialty, acuity=2)).json()
        result = client.post("/allocation/recommend", json={"patient_id": intake["patient_id"], "algorithm": "dqn_safe"})
        assert result.status_code == 422
        assert result.json()["detail"]["code"] == "manual_review_required"
    assert calls == []


def test_model_vocabulary_and_mixed_batch(monkeypatch):
    from pathlib import Path
    from types import SimpleNamespace
    from backend.api.fhir import age_band
    from backend.services.eligibility import AGE_GROUPS, SPECIALTIES, eligibility
    from backend.services.length_of_stay import admission_los_estimates
    from ml.los import predictor
    from datetime import date

    form = Path("frontend/src/pages/AdmissionQueuePage.tsx").read_text(encoding="utf8")
    for age in AGE_GROUPS:
        for specialty in SPECIALTIES:
            assert eligibility(age, specialty)["dqn"]
            assert f'value="{age}"' in form and f'value="{specialty}"' in form
    for year, before, after in [(2008, "0-17", "18-35"), (1990, "18-35", "36-50"),
                                (1975, "36-50", "51-65"), (1960, "51-65", "65+")]:
        assert age_band(date(year, 3, 2), date(2026, 3, 1)) == before
        assert age_band(date(year, 3, 2), date(2026, 3, 2)) == after
    seen = []
    def predict(rows):
        seen.extend(rows)
        return [1.2, 4.3]
    monkeypatch.setattr(predictor, "get_los_predictor", lambda: SimpleNamespace(predict_many=predict))
    rows = [(Encounter(encounter_id=i, specialty=s, acuity=2), a) for i, (a, s) in enumerate([
        ("36-50", "General"), ("31-50", "General"), ("65+", "Trauma"), ("65+", "Unknown"),
        ("Unknown", "General")])]
    rows[-1][0].los_estimate_days = 3.7
    assert admission_los_estimates(rows) == {0: 1.2, 2: 4.3, 4: 3.7}
    assert [row["specialty"] for row in seen] == ["General", "Trauma"]


def test_fhir_atomic_denial_aliases_and_replay(client, db_session):
    nurse = identity(db_session, "nurse")
    alias = {"reference": "urn:uuid:new-patient"}
    data = bundle({"resourceType": "Patient", "id": "incoming"}, dict(triage(), subject=alias),
                  dict(visit(), subject=alias), dict(visit("finished"), id="other", subject={"reference": "Patient/P0001"}))
    data["entry"][0]["fullUrl"] = alias["reference"]
    # A second new patient allows the final entry to reach its discharge check.
    data["entry"][-1]["resource"]["subject"]["reference"] = "Patient/other"
    data["entry"].extend(bundle({"resourceType": "Patient", "id": "other"},
        dict(triage(), id="other-condition", subject={"reference": "Patient/other"}))["entry"])
    before = snapshot(db_session)
    result = client.post("/fhir/Bundle", headers=nurse, json=data)
    assert result.status_code == 403 and result.json()["resourceType"] == "OperationOutcome"
    assert snapshot(db_session) == before
    assert client.post("/fhir/Bundle", json=data).status_code == 201
    events = db_session.query(AuditLog).count()
    assert client.post("/fhir/Bundle", json=data).status_code == 201
    assert db_session.query(AuditLog).count() == events
    assert db_session.get(Patient, "other").current_status == "DISCHARGED"
    for path, body in [("Bundle", data), ("Encounter", visit())]:
        result = client.post("/fhir/" + path, json=body, headers={"Authorization": "Bearer invalid"})
        assert result.status_code == 401 and result.json()["resourceType"] == "OperationOutcome"


def test_fhir_existing_profile_and_assigned_device(client, db_session):
    nurse = identity(db_session, "nurse")
    patient = {"resourceType": "Patient", "id": "incoming", "birthDate": "1970-01-01"}
    assert client.post("/fhir/Bundle", json=bundle(patient, triage(), visit())).is_success
    requirements = [{"url": "urn:caregrid:" + name + "-required", "valueBoolean": True}
                    for name in ["ventilator", "isolation"]]
    changes = bundle(dict(patient, extension=requirements), triage("5"))
    assert client.post("/fhir/Bundle", json=changes, headers=nurse).status_code == 403
    assert client.post("/fhir/Bundle", json=changes).status_code == 201
    active = db_session.query(Encounter).filter_by(patient_id="incoming").one()
    assert active.acuity == 5 and active.isolation_required and active.ventilator_required
    bed = db_session.query(Bed).filter_by(bed_type="ICU", isolation_capable=True).first()
    assert client.post("/fhir/Encounter", json=visit("in-progress", bed.bed_id)).is_success
    device = db_session.query(EquipmentAssignment).one().equipment_id
    before = snapshot(db_session)
    assert client.post("/fhir/Bundle", json=bundle({"resourceType": "Device", "id": device,
                       "type": {"text": "pump"}})).status_code == 422
    assert snapshot(db_session) == before


def test_operational_clock_and_stale_review(client, db_session, monkeypatch):
    from backend.api import main
    from backend.services import hospital_state as snapshots
    from rl.environment.observation import build_observation
    from rl.serving.service import AllocationService
    from safety.layer import SafetyLayer, SafetyConfig
    from safety.rules import WAIT_ACTION

    monkeypatch.setenv("CAREGRID_CLOCK_MODE", "operational")
    offset = timezone(timedelta(hours=5, minutes=30))
    start = datetime(2026, 1, 1, 5, 30, tzinfo=offset)
    intake = client.post("/patients/intake", json=dict(patient_id="CLOCK", age_group="36-50",
                         specialty="General", acuity=2, arrival_time=start.isoformat()))
    assert intake.status_code == 201
    patient = snapshots.to_simulator_patient(db_session.get(Patient, "CLOCK"))
    assert patient.arrival_time == datetime(2026, 1, 1)
    layer = SafetyLayer(SafetyConfig(guardrails=True))
    for hour in (-1, 71, 72):
        state = snapshots.build_hospital_state(db_session, clock=lambda: start + timedelta(hours=hour))
        assert state.current_time == patient.arrival_time + timedelta(hours=hour)
        obs = build_observation(patient, state, los_estimate=2, now=None, version=2)
        assert obs.shape == (17,) and obs[14] == pytest.approx(max(0, hour) / 168)
        decision = layer.review(patient, state, WAIT_ACTION)
        assert decision.guardrail_triggered == ("G2_MAX_WAIT" if hour == 72 else None)
    state.beds.clear()
    assert layer.review(patient, state, WAIT_ACTION).final_action == WAIT_ACTION

    service = AllocationService()
    service.safety_layer = layer
    monkeypatch.setattr(service.policy, "best_action", lambda *a, **kw: WAIT_ACTION)
    monkeypatch.setattr(main, "get_allocation_service", lambda: service)
    times = iter([start + timedelta(hours=73), start + timedelta(hours=74)])
    monkeypatch.setattr(snapshots, "utc_now", lambda: next(times))
    rec = client.post("/allocation/recommend", json={"patient_id": "CLOCK", "algorithm": "dqn_safe"}).json()
    assert rec["safety"]["rule_triggered"] == "G2_MAX_WAIT"
    db_session.query(Bed).filter_by(bed_type="WARD").update({"status": "CLEANING"})
    db_session.commit()
    result = client.post("/allocation/approve", json={"recommendation_id": rec["recommendation_id"]})
    assert result.status_code == 409 and "safety" in result.json()["detail"]
    assert next(times, None) is None
    assert db_session.query(BedAssignment).count() == 0
    monkeypatch.setenv("CAREGRID_CLOCK_MODE", "invalid")
    with pytest.raises(ValueError, match="CAREGRID_CLOCK_MODE"):
        snapshots.build_hospital_state(db_session)


def test_stale_dqn_for_unsupported_patient(client, db_session, monkeypatch):
    from backend.api import main
    from backend.models import AllocationRecommendation
    patient = db_session.query(Patient).filter_by(acuity=5).first()
    enc = db_session.query(Encounter).filter_by(patient_id=patient.patient_id).one()
    rec = AllocationRecommendation(patient_id=patient.patient_id, encounter_id=enc.encounter_id,
        algorithm="dqn_safe", status="RECOMMENDED", recommended_bed_id=db_session.query(Bed).first().bed_id,
        reason="Previously eligible", los_estimate_days=1.25)
    db_session.add(rec)
    patient.age_group = "Unknown"
    db_session.commit()
    monkeypatch.setattr(main, "get_allocation_service", lambda: pytest.fail("DQN should not run"))
    result = client.post("/allocation/approve", json={"recommendation_id": rec.recommendation_id})
    assert result.status_code == 409 and "Manual review" in result.json()["detail"]
    assert enc.los_estimate_days is None and rec.decision_status is None
