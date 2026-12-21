"""Tests for the Phase 5 metrics pipeline, using tiny hand-built hospitals
so every expected number can be checked by hand."""
from datetime import datetime, timedelta

import pytest

from simulator.hospital.engine import SimulationEngine, BED_CLEANING_MINUTES
from simulator.hospital.state import Bed, Equipment, HospitalState
from simulator.metrics.audit import audit_violations
from simulator.metrics.collector import MetricsCollector
from simulator.metrics.summary import compute_metrics
from simulator.patients.patient import Patient

T0 = datetime(2026, 1, 1, 8, 0, 0)


def make_state(beds, vents=0):
    s = HospitalState()
    for bid, btype, iso in beds:
        s.beds[bid] = Bed(bid, btype, "W", "AVAILABLE", iso)
    for i in range(vents):
        s.equipment[f"V{i}"] = Equipment(f"V{i}", "VENTILATOR", "AVAILABLE", "ICU")
    return s


def make_patient(pid, acuity, los_days, arrival, iso=False, vent=False):
    return Patient(pid, "45-64", acuity, "General", los_days, iso, vent, arrival)


def run(state, patients, window_end):
    eng = SimulationEngine(state, patients)
    eng.seed_arrivals()
    col = MetricsCollector(T0, window_end)
    eng.run(on_tick=col.on_tick)
    return eng, col


def test_utilization_is_time_weighted():
    # 1 ICU bed occupied for exactly 1 day inside a 2-day window -> 50%
    eng, col = run(make_state([("ICU-1", "ICU", True)]),
                   [make_patient("P1", 5, 1.0, T0)], T0 + timedelta(days=2))
    m = compute_metrics(eng, col)
    assert m["icu_utilization"] == 0.5
    assert m["constraint_violations"]["total"] == 0


def test_waiting_time_when_bed_is_busy():
    # one ICU bed, two critical patients arriving together:
    # the second waits LOS + cleaning time
    state = make_state([("ICU-1", "ICU", True)])
    pts = [make_patient("P1", 5, 1.0, T0), make_patient("P2", 5, 1.0, T0)]
    eng, col = run(state, pts, T0 + timedelta(days=5))
    m = compute_metrics(eng, col)
    expected = 1440 + BED_CLEANING_MINUTES
    assert m["max_wait_min"] == expected
    assert m["avg_wait_min"] == expected / 2
    assert m["peak_waiting_queue"] == 1
    assert m["patients_still_waiting"] == 0


def test_ventilator_utilization():
    eng, col = run(make_state([("ICU-1", "ICU", True)], vents=2),
                   [make_patient("P1", 5, 1.0, T0, vent=True)], T0 + timedelta(days=2))
    m = compute_metrics(eng, col)
    # 1 of 2 ventilators busy for 1 of 2 days
    assert m["ventilator_utilization"] == 0.25


def test_audit_flags_deliberately_invalid_allocations():
    state = make_state([("WARD-1", "WARD", False)], vents=1)
    p = make_patient("P1", 5, 1.0, T0, iso=True, vent=True)   # needs ICU+iso+vent
    eng = SimulationEngine(state, [p])
    p.status, p.bed_id, p.equipment_id = "DISCHARGED", "WARD-1", None
    p.admission_time, p.discharge_time = T0, T0 + timedelta(days=1)
    v = audit_violations(eng)
    assert v["acuity_tier"] == 1
    assert v["isolation"] == 1
    assert v["ventilator"] == 1
    assert v["total"] == 3


def test_audit_detects_double_booking():
    state = make_state([("ICU-1", "ICU", True)])
    a = make_patient("A", 5, 2.0, T0)
    b = make_patient("B", 5, 2.0, T0 + timedelta(days=1))
    eng = SimulationEngine(state, [a, b])
    for p in (a, b):
        p.status, p.bed_id = "DISCHARGED", "ICU-1"
        p.admission_time = p.arrival_time
        p.discharge_time = p.arrival_time + timedelta(days=2)   # overlap of 1 day
    assert audit_violations(eng)["double_booking"] == 1


def test_rule_based_baseline_has_zero_violations_on_mixed_load():
    state = make_state(
        [("ICU-1", "ICU", True), ("ICU-2", "ICU", False),
         ("SD-1", "STEP_DOWN", True), ("W-1", "WARD", False), ("W-2", "WARD", True)],
        vents=1)
    pts = [make_patient(f"P{i}", 1 + i % 5, 0.5 + (i % 3) * 0.3,
                        T0 + timedelta(hours=i), iso=(i % 4 == 0), vent=(i % 7 == 0 and i % 5 >= 3))
           for i in range(40)]
    eng, col = run(state, pts, T0 + timedelta(hours=40))
    assert audit_violations(eng)["total"] == 0
    assert eng.admitted_count == len(pts)


@pytest.mark.parametrize("acuity,allowed", [
    (1, {"WARD"}), (2, {"WARD"}), (3, {"WARD", "STEP_DOWN"}),
    (4, {"STEP_DOWN", "ICU"}), (5, {"ICU"}),
])
@pytest.mark.parametrize("tier", ["WARD", "STEP_DOWN", "ICU"])
def test_admission_tiers(acuity, allowed, tier):
    p = make_patient("P", 5, 1, T0, iso=True)
    p.admission_time, p.admission_acuity, p.bed_id = T0, acuity, "B"
    engine = SimulationEngine(make_state([("B", tier, True)]), [p])
    assert audit_violations(engine)["total"] == int(tier not in allowed)


def test_shared_ventilator_across_two_ineligible_beds():
    state = make_state([("A", "ICU", True), ("B", "ICU", True)], vents=1)
    patients = [make_patient(pid, 1, 1, T0, vent=True) for pid in ("A", "B")]
    for p in patients:
        p.bed_id, p.equipment_id = p.patient_id, "V0"
        p.admission_time, p.discharge_time = T0, T0 + timedelta(hours=1)
    assert audit_violations(SimulationEngine(state, patients)) == {
        "acuity_tier": 2, "isolation": 0, "ventilator": 0, "double_booking": 1, "total": 3,
    }


def test_nested_active_stays_and_exact_handoff_on_both_resources():
    state = make_state([("B", "WARD", False)], vents=1)
    state.current_time = T0 + timedelta(hours=10)
    state.equipment["V0"].type = "PUMP"
    patients = [make_patient("waiting", 5, 1, T0, vent=True)]
    for start, end in [(0, 8), (1, 2), (3, 4), (8, None), (9, None)]:
        p = make_patient(str(start), 2, 1, T0, vent=True)
        p.bed_id, p.equipment_id = "B", "V0"
        p.admission_time = T0 + timedelta(hours=start)
        p.discharge_time = T0 + timedelta(hours=end) if end else None
        patients.append(p)
    engine = SimulationEngine(state, patients)
    assert audit_violations(engine) == {
        "acuity_tier": 0, "isolation": 0, "ventilator": 5, "double_booking": 6, "total": 11,
    }
    # The second active stay starts exactly at this earlier measurement horizon.
    horizon = T0 + timedelta(hours=9)
    metrics = compute_metrics(engine, MetricsCollector(T0, horizon), as_of=horizon)
    assert metrics["constraint_violations"]["double_booking"] == 4
    for p in patients:
        p.equipment_id = None
    assert audit_violations(engine)["double_booking"] == 3
