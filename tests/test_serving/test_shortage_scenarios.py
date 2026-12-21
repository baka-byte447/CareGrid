"""
Tests for shortage scenarios and isolation overflow.
"""
from __future__ import annotations

import pytest

from rl.environment.hospital_env import CareGridHospitalEnv
from simulator.hospital.loader import load_hospital_state
from simulator.hospital.scenarios import SHORTAGE_SCENARIOS, apply_shortage
from simulator.patients.patient import Patient
from simulator.metrics.audit import audit_violations
from datetime import datetime


def test_shortage_scenarios_cut_capacities():
    data_dir = "data/synthetic"
    base_state = load_hospital_state(data_dir)
    icu_total = len([b for b in base_state.beds.values() if b.bed_type == "ICU"])
    vent_total = len([e for e in base_state.equipment.values() if e.type == "VENTILATOR"])

    # Test icu_shortage
    s = load_hospital_state(data_dir)
    apply_shortage(s, "icu_shortage", seed=42)
    icu_oos = sum(b.status == "OUT_OF_SERVICE" for b in s.beds.values() if b.bed_type == "ICU")
    assert icu_oos == icu_total // 2

    # Test equipment_shortage
    s = load_hospital_state(data_dir)
    apply_shortage(s, "equipment_shortage", seed=42)
    vent_maint = sum(e.status == "MAINTENANCE" for e in s.equipment.values() if e.type == "VENTILATOR")
    assert vent_maint == vent_total // 2

    # Test staff_shortage
    s = load_hospital_state(data_dir)
    apply_shortage(s, "staff_shortage", seed=42)
    gen_oos = sum(b.status == "OUT_OF_SERVICE" for b in s.beds.values() if b.bed_type in ("WARD", "STEP_DOWN"))
    assert gen_oos > 0

    # Test combined_crisis
    s = load_hospital_state(data_dir)
    apply_shortage(s, "combined_crisis", seed=42)
    assert sum(b.status == "OUT_OF_SERVICE" for b in s.beds.values() if b.bed_type == "ICU") == icu_total // 2
    assert sum(e.status == "MAINTENANCE" for e in s.equipment.values() if e.type == "VENTILATOR") == vent_total // 2


@pytest.mark.parametrize("enabled,ward_free,eligible", [
    (False, False, False), (True, True, False), (True, False, True),
])
def test_isolation_overflow_behavior(enabled, ward_free, eligible):
    p_iso = Patient(
        patient_id="P_ISO",
        age_group="ADULT",
        acuity=2,
        specialty="GENERAL",
        predicted_los=3.0,
        isolation_required=True,
        ventilator_required=False,
        arrival_time=datetime(2026, 1, 1, 8, 0, 0),
    )
    env = CareGridHospitalEnv(isolation_overflow=enabled)
    env.reset(seed=1, options={"patients": [p_iso]})
    for bed in env.state.beds_by_type("WARD"):
        if bed.isolation_capable:
            bed.status = "AVAILABLE" if ward_free else "OCCUPIED"

    patient = env.current_patient
    assert bool(env.valid_actions()[1]) == eligible
    env.step(1)
    assert patient.acuity == 2
    if eligible:
        assert patient.admission_time is not None
        assert patient.admission_acuity == 3
        bed = env.state.beds[patient.bed_id]
        assert bed.bed_type == "STEP_DOWN" and bed.isolation_capable
        assert audit_violations(env.engine)["total"] == 0
    else:
        assert patient.admission_time is None
