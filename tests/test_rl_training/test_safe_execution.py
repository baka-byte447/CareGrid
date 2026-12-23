from datetime import datetime, timedelta
from copy import deepcopy

import pytest

from backend.services.surge import run_adaptive
from rl.marl.evaluate_marl import evaluate_marl_episode
from rl.marl.multi_agent_env import CareGridMAEnv
from simulator.hospital.state import Bed, Equipment, HospitalState
from simulator.metrics.collector import MetricsCollector
from simulator.patients.patient import Patient


class Fixed:
    def __init__(self, action):
        self.action = action
        self.seen = []

    def predict(self, *args, **kwargs):
        return self.action

    def best_action(self, obs, valid_mask):
        self.seen.append((obs.tolist(), valid_mask.tolist()))
        return self.action if valid_mask[self.action] else 3


class LOS:
    def predict(self, patient):
        return 3.0


def fixture(status="AVAILABLE"):
    state = HospitalState()
    state.beds["B"] = Bed("B", "ICU", "Unit", "AVAILABLE", True)
    state.equipment["V"] = Equipment("V", "VENTILATOR", status, "Unit")
    patient = Patient("P", "36-50", 5, "General", 3, False, True, datetime(2026, 1, 1))
    return state, [patient]


def test_critical_wait(monkeypatch):
    state, patients = fixture()
    monkeypatch.setattr("backend.services.surge.SurgeAgent.load", lambda path: Fixed(0))
    monkeypatch.setattr("backend.services.surge.ResourceManagerAgent.load", lambda path: Fixed(0))
    monkeypatch.setattr("rl.marl.multi_agent_env.NumpyQPolicy", lambda path: Fixed(3))
    engine, _ = run_adaptive(state, patients, 1, MetricsCollector(datetime(2026, 1, 1), datetime(2026, 1, 1, 1)), predictor=LOS())
    assert len(engine.state.admitted_patients) == 1


def test_post_mobilization(monkeypatch):
    state, patients = fixture("MAINTENANCE")
    monkeypatch.setattr("rl.environment.hospital_env.load_hospital_state", lambda *a, **k: state)
    policy = Fixed(0)
    evaluate_marl_episode(patients, policy, Fixed(0), Fixed(2), drain_days=1/24, los_predictor=LOS())
    obs, mask = policy.seen[0]
    assert mask[0]
    assert obs[8] == 1.0


@pytest.mark.parametrize("case", [
    "critical", "reserve", "overdue", "no_bed", "isolation", "no_vent", "mobilize",
    "denied", "overflow", "no_overflow", "interrupt", "cleaning", "shipped",
])
def test_safe_paths_match(case, monkeypatch):
    from rl.environment.hospital_env import CareGridHospitalEnv
    from rl.serving.numpy_policy import NumpyQPolicy
    from rl.serving.service import DEFAULT_MODEL_PATH
    from rl.marl.resource_agent import ResourceManagerAgent
    from rl.marl.surge_agent import SurgeAgent
    from safety.layer import SafetyLayer

    state, patients = fixture("MAINTENANCE" if case in ("mobilize", "no_vent") else "AVAILABLE")
    bed = state.beds["B"]
    patient = patients[0]
    start = patient.arrival_time
    resource_action = {"mobilize": 2, "denied": 2, "cleaning": 1}.get(case, 0)
    proposal = {"mobilize": 0, "reserve": 0, "overflow": 1, "no_overflow": 1}.get(case, 3)
    if case == "reserve":
        patient.acuity = 4
    if case == "overdue":
        patient.acuity, patient.ventilator_required, bed.bed_type = 2, False, "WARD"
        reset = CareGridHospitalEnv.reset

        def aged(self, **kwargs):
            result = reset(self, **kwargs)
            self.current_patient.arrival_time -= timedelta(hours=73)
            return result

        monkeypatch.setattr(CareGridHospitalEnv, "reset", aged)
    if case in ("overflow", "no_overflow"):
        patient.acuity, patient.ventilator_required, patient.isolation_required = 2, False, True
        bed.bed_type = "STEP_DOWN"
        bed.isolation_capable = case == "overflow"
    if case == "no_bed":
        bed.status = "OUT_OF_SERVICE"
    if case == "isolation":
        patient.isolation_required, bed.isolation_capable = True, False
    if case == "cleaning":
        bed.status = "CLEANING"
    if case in ("interrupt", "shipped", "cleaning", "mobilize"):
        patients.append(deepcopy(patient))
        patients[1].patient_id = "P2"

    reviews, moves = [], []
    review, apply = SafetyLayer.review, CareGridMAEnv._apply_resource_action

    def counted(self, patient, state, proposed, env):
        reviews.append(state.current_time)
        return review(self, patient, state, proposed, env)

    def intervention(self, action):
        moves.append(action)
        return apply(self, action)

    monkeypatch.setattr(SafetyLayer, "review", counted)
    monkeypatch.setattr(CareGridMAEnv, "_apply_resource_action", intervention)
    monkeypatch.setattr("rl.environment.hospital_env.load_hospital_state", lambda *a, **k: deepcopy(state))
    if case == "shipped":
        folder = DEFAULT_MODEL_PATH.parent
        surge = SurgeAgent.load(folder / "surge_agent.npz")
        resource = ResourceManagerAgent.load(folder / "resource_agent.npz")
        model = NumpyQPolicy(DEFAULT_MODEL_PATH)
    else:
        surge, resource, model = Fixed(int(case == "reserve")), Fixed(resource_action), Fixed(proposal)
        monkeypatch.setattr(SurgeAgent, "load", lambda path: surge)
        monkeypatch.setattr(ResourceManagerAgent, "load", lambda path: resource)
        monkeypatch.setattr("rl.marl.multi_agent_env.NumpyQPolicy", lambda path: model)
    planner, evaluator, meta, counts = [], [], {}, {}
    engine, interrupts = run_adaptive(deepcopy(state), patients, 1, MetricsCollector(start, start + timedelta(hours=1)),
                                    predictor=LOS(), trace=planner, diagnostics=meta, isolation_overflow=True)
    moves1 = list(moves)
    moves.clear()
    result = evaluate_marl_episode(patients, model, surge, resource, drain_days=1/24, los_predictor=LOS(),
                                   trace=evaluator, diagnostics=counts)
    assert planner == evaluator and len(planner) == result["decisions"]
    assert len(reviews) == 2 * len(planner)
    assert reviews[:len(planner)] == reviews[len(planner):]
    assert reviews[0] == start
    if case == "cleaning":
        assert reviews[2] == start + timedelta(minutes=10)
        assert planner[2]["admitted"]
    assert moves == moves1 and len(moves) == 1 + interrupts
    assert meta["evidence"]["counts"] == counts
    assert counts["reviewed"] == len(planner)
    if case != "shipped":
        n = len(planner)
        assert model.seen[:n] == model.seen[n:]
        obs, mask = model.seen[0]
        assert len(obs) == 17
    first = planner[0]
    if case in ("critical", "reserve", "interrupt", "denied"):
        assert first["proposed"] == 3 and first["final"] == 0 and first["admitted"]
        assert first["reasons"] == ["G1_CRITICAL_WAIT"]
    if case == "reserve":
        assert not mask[0]
    if case == "overdue":
        assert first["reasons"] == ["G2_MAX_WAIT"] and first["admitted"]
    if case in ("isolation", "no_bed", "no_vent", "no_overflow", "cleaning", "overflow"):
        assert first["final"] == 3 and not first["admitted"]
    if case == "overflow":
        assert mask[1] and "TIER_NOT_ALLOWED" in first["reasons"]
    if case == "no_overflow":
        assert not mask[1]
    if case == "denied":
        assert counts["applied_MOBILIZE_VENTILATOR"] == 0
    if case == "interrupt":
        assert interrupts == 1
    if case == "mobilize":
        assert obs[8] == 1 and mask[0] and first["proposed"] == 0
        assert model.seen[1][0][8] == 0
        assert engine.resource_interventions["mobilize_ventilator"] == 1
    if case == "cleaning":
        assert not mask[0] and counts["applied_EXPEDITE_CLEANING"] == 1


def test_staff_closure_proxy_and_float():
    from simulator.hospital.scenarios import apply_shortage
    from simulator.hospital.state import StaffMember
    from rl.environment.hospital_env import CareGridHospitalEnv

    state, patients = fixture()
    state.beds.clear()
    for i in range(13):
        state.beds[str(i)] = Bed(str(i), "WARD" if i < 8 else "STEP_DOWN", "Unit", "AVAILABLE", True)
    apply_shortage(state, "staff_shortage", seed=7)
    closed = {key for key, b in state.beds.items() if b.status == "OUT_OF_SERVICE"}
    assert len(closed) == 2
    state.staff["A"] = StaffMember("A", "Doctor", "General", "Day", "20%")
    state.staff["B"] = StaffMember("B", "Nurse", "Step-down", "Day", "5%")
    env = CareGridMAEnv(base_env=CareGridHospitalEnv(los_predictor=LOS()))
    env.reset(options={"patients": patients, "initial_state": state})
    before = deepcopy(state)
    mask = env.env.valid_actions().tolist()
    assert env.valid_resource_actions()[3]
    assert env.apply_intervention(3) == (True, 0.05)
    before.staff["A"].skill_level = "Critical-care"
    before.nurse_fatigue_index = 0.15
    assert state == before and env.env.valid_actions().tolist() == mask
    assert env.apply_intervention(3)[0]
    assert state.staff["B"].skill_level == "Critical-care"
    assert not env.valid_resource_actions()[3]
    before = deepcopy(state)
    assert env.apply_intervention(3) == (False, 0.0)
    assert state == before and state.nurse_fatigue_index == 0.30
    assert state.beds.keys() == before.beds.keys()
    assert {k for k, b in state.beds.items() if b.status == "OUT_OF_SERVICE"} == closed
    assert env.env.engine.resource_interventions["float_staff"] == 2


def test_finished_safe_episode_cannot_apply_another_intervention():
    from rl.environment.hospital_env import CareGridHospitalEnv

    state, patients = fixture("MAINTENANCE")
    base = CareGridHospitalEnv(max_episode_days=1/24, observation_version=2, los_predictor=LOS())
    env = CareGridMAEnv(base_env=base, bed_policy=Fixed(3), safe=True)
    env.reset(options={"patients": patients, "initial_state": state})
    env.step((0, 0))
    assert base._done and base.current_patient is None
    before = env.counts.copy()
    with pytest.raises(RuntimeError, match="finished"):
        env.step((0, 2))
    assert env.counts == before and state.equipment["V"].status == "MAINTENANCE"


def test_strict_research_rejects_scoring_failure(monkeypatch):
    class Broken(Fixed):
        def best_action(self, obs, valid_mask):
            raise ValueError("private detail")

    state, patients = fixture()
    start = patients[0].arrival_time
    monkeypatch.setattr("rl.marl.multi_agent_env.NumpyQPolicy", lambda path: Broken(0))
    with pytest.raises(RuntimeError, match="Bed policy scoring failed"):
        run_adaptive(deepcopy(state), patients, 1, MetricsCollector(start, start + timedelta(hours=1)),
                     predictor=LOS(), strict=True)
    with pytest.raises(RuntimeError, match="Bed policy scoring failed"):
        evaluate_marl_episode(patients, Broken(0), Fixed(0), Fixed(0), drain_days=1/24, los_predictor=LOS())
