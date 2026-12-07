# CareGrid | Function and artifact reference

[Return to the presentation guide](ml_rl_master_guide.md)

Use the package index to find a definition. Signatures show declared types and defaults. For unannotated returns, the entry records the returned expression or gives its structured fields in the expandable implementation. Each implementation preserves the order of checks, state updates and return branches in this checkout.

**simulator** / [__init__.py](#simulator---init---py) / [events/__init__.py](#simulator-events---init---py) / [events/event_queue.py](#simulator-events-event-queue-py) / [hospital/__init__.py](#simulator-hospital---init---py) / [hospital/allocation_rules.py](#simulator-hospital-allocation-rules-py) / [hospital/dashboard.py](#simulator-hospital-dashboard-py) / [hospital/deterioration.py](#simulator-hospital-deterioration-py) / [hospital/engine.py](#simulator-hospital-engine-py) / [hospital/loader.py](#simulator-hospital-loader-py) / [hospital/policy.py](#simulator-hospital-policy-py) / [hospital/run.py](#simulator-hospital-run-py) / [hospital/scenarios.py](#simulator-hospital-scenarios-py) / [hospital/state.py](#simulator-hospital-state-py) / [metrics/__init__.py](#simulator-metrics---init---py) / [metrics/audit.py](#simulator-metrics-audit-py) / [metrics/collector.py](#simulator-metrics-collector-py) / [metrics/summary.py](#simulator-metrics-summary-py) / [patients/__init__.py](#simulator-patients---init---py) / [patients/patient.py](#simulator-patients-patient-py) / [patients/streams.py](#simulator-patients-streams-py)

**ml/los** / [__init__.py](#ml-los---init---py) / [data.py](#ml-los-data-py) / [evaluate.py](#ml-los-evaluate-py) / [features.py](#ml-los-features-py) / [model.py](#ml-los-model-py) / [predictor.py](#ml-los-predictor-py) / [train.py](#ml-los-train-py)

**rl/environment** / [__init__.py](#rl-environment---init---py) / [hospital_env.py](#rl-environment-hospital-env-py) / [observation.py](#rl-environment-observation-py) / [rewards.py](#rl-environment-rewards-py)

**rl/agents** / [__init__.py](#rl-agents---init---py) / [double_dqn.py](#rl-agents-double-dqn-py) / [masked_dqn.py](#rl-agents-masked-dqn-py) / [sb3_utils.py](#rl-agents-sb3-utils-py)

**rl/training** / [__init__.py](#rl-training---init---py) / [callbacks.py](#rl-training-callbacks-py) / [config.py](#rl-training-config-py) / [envs.py](#rl-training-envs-py) / [plot_val_log.py](#rl-training-plot-val-log-py) / [run_experiments.py](#rl-training-run-experiments-py) / [train_dqn.py](#rl-training-train-dqn-py) / [warmup.py](#rl-training-warmup-py)

**rl/evaluation** / [__init__.py](#rl-evaluation---init---py) / [compare.py](#rl-evaluation-compare-py) / [diagnose.py](#rl-evaluation-diagnose-py) / [evaluate.py](#rl-evaluation-evaluate-py) / [policies.py](#rl-evaluation-policies-py)

**safety** / [__init__.py](#safety---init---py) / [events.py](#safety-events-py) / [layer.py](#safety-layer-py) / [rules.py](#safety-rules-py)

**rl/marl** / [__init__.py](#rl-marl---init---py) / [evaluate_marl.py](#rl-marl-evaluate-marl-py) / [multi_agent_env.py](#rl-marl-multi-agent-env-py) / [resource_agent.py](#rl-marl-resource-agent-py) / [surge_agent.py](#rl-marl-surge-agent-py) / [train_marl.py](#rl-marl-train-marl-py)

**rl/serving** / [__init__.py](#rl-serving---init---py) / [explainability.py](#rl-serving-explainability-py) / [export_policy.py](#rl-serving-export-policy-py) / [numpy_policy.py](#rl-serving-numpy-policy-py) / [service.py](#rl-serving-service-py)

**backend** / [services/hospital_state.py](#backend-services-hospital-state-py) / [services/length_of_stay.py](#backend-services-length-of-stay-py) / [services/surge.py](#backend-services-surge-py) / [api/main.py](#backend-api-main-py) / [api/telemetry.py](#backend-api-telemetry-py)

[Model artifacts and validation runs](#artifact-ledger)

<a id="simulator---init---py"></a>

## [simulator/__init__.py](../simulator/__init__.py)

Package initializer. Empty package marker.

<a id="simulator-events---init---py"></a>

## [simulator/events/__init__.py](../simulator/events/__init__.py)

Package initializer. Empty package marker.

<a id="simulator-events-event-queue-py"></a>

## [simulator/events/event_queue.py](../simulator/events/event_queue.py)

Orders future events by simulated time and a stable sequence number.

### [Event](../simulator/events/event_queue.py#L8)

Fields and defaults

~~~python
timestamp: datetime
seq: int
event_type: str = field(compare=False)
payload: Dict[str, Any] = field(compare=False, default_factory=dict)
~~~

### [EventQueue](../simulator/events/event_queue.py#L15)

**[EventQueue.__init__](../simulator/events/event_queue.py#L17)**

~~~python
EventQueue.__init__(self)
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self):
    self._heap=[]
    self._counter = itertools.count()
~~~

</details>

**[EventQueue.schedule](../simulator/events/event_queue.py#L21)**

~~~python
EventQueue.schedule(self, timestamp: datetime, event_type: str, payload: dict=None) -> None
~~~

Assign a fresh sequence number and push the timestamped record into the heap.

<details><summary>Follow the implementation</summary>

~~~python
def schedule(self, timestamp: datetime, event_type: str, payload: dict = None) -> None:
    seq = next(self._counter)
    heapq.heappush(self._heap, Event(timestamp, seq, event_type, payload or {}))
~~~

</details>

**[EventQueue.pop](../simulator/events/event_queue.py#L25)**

~~~python
EventQueue.pop(self) -> Event
~~~

Remove and return the earliest event, breaking timestamp ties by insertion order.

<details><summary>Follow the implementation</summary>

~~~python
def pop(self) -> Event:
    return heapq.heappop(self._heap)
~~~

</details>

**[EventQueue.peek](../simulator/events/event_queue.py#L28)**

~~~python
EventQueue.peek(self) -> Event
~~~

Return the next event without removing it from the queue.

<details><summary>Follow the implementation</summary>

~~~python
def peek(self) -> Event:
    """Return the next event without removing it from the queue."""
    return self._heap[0]
~~~

</details>

**[EventQueue.is_empty](../simulator/events/event_queue.py#L32)**

~~~python
EventQueue.is_empty(self) -> bool
~~~

<details><summary>Follow the implementation</summary>

~~~python
def is_empty(self) -> bool:
    return len(self._heap) == 0
~~~

</details>

**[EventQueue.__len__](../simulator/events/event_queue.py#L35)**

~~~python
EventQueue.__len__(self) -> int
~~~

<details><summary>Follow the implementation</summary>

~~~python
def __len__(self) -> int:
    return len(self._heap)
~~~

</details>

<a id="simulator-hospital---init---py"></a>

## [simulator/hospital/__init__.py](../simulator/hospital/__init__.py)

Package initializer. Empty package marker.

<a id="simulator-hospital-allocation-rules-py"></a>

## [simulator/hospital/allocation_rules.py](../simulator/hospital/allocation_rules.py)

Resolves a tier to physical resources and validates the proposed admission.

<details><summary>Module constants and configured values</summary>

~~~python
REASON_NO_VENTILATOR = "No available ventilator"
REASON_NO_BED = "No compatible available bed found"
~~~

</details>

### [AllocationDecision](../simulator/hospital/allocation_rules.py#L21)

Fields and defaults

~~~python
bed_id: str
equipment_id: Optional[str] = None
~~~

### [AllocationResult](../simulator/hospital/allocation_rules.py#L31)

A decision plus a human-readable reason (used by the API and, later, the
audit log / explanation panel). `decision` is None when the patient must keep
waiting.

Fields and defaults

~~~python
decision: Optional[AllocationDecision]
reason: str
~~~

### [AllocationValidationError](../simulator/hospital/allocation_rules.py#L39)

Raised when an allocation violates simulator invariants.

**[candidate_bed_types](../simulator/hospital/allocation_rules.py#L43)**

~~~python
candidate_bed_types(acuity: int) -> List[str]
~~~

Acceptable bed tiers for an acuity level, in order of preference.
Raises ValueError for acuity outside 1-5.

<details><summary>Follow the implementation</summary>

~~~python
def candidate_bed_types(acuity: int) -> List[str]:
    """Acceptable bed tiers for an acuity level, in order of preference.
    Raises ValueError for acuity outside 1-5."""
    if acuity == 5:
        return ["ICU"]
    if acuity == 4:
        return ["ICU", "STEP_DOWN"]
    if acuity == 3:
        return ["STEP_DOWN", "WARD"]
    if acuity in (1, 2):
        return ["WARD"]
    raise ValueError(f"Invalid patient acuity: {acuity!r} (expected 1-5)")
~~~

</details>

**[_pick_bed](../simulator/hospital/allocation_rules.py#L57)**

~~~python
_pick_bed(candidates: List[Bed]) -> Optional[Bed]
~~~

Return the lowest eligible bed ID's bed object, or None if the candidate list is empty.

<details><summary>Follow the implementation</summary>

~~~python
def _pick_bed(candidates: List[Bed]) -> Optional[Bed]:
    if not candidates:
        return None
    return min(candidates, key=lambda b: b.bed_id)
~~~

</details>

**[allocation_error](../simulator/hospital/allocation_rules.py#L63)**

~~~python
allocation_error(patient: Patient, state: HospitalState, decision: AllocationDecision, *, check_patient_status: bool=True) -> Optional[str]
~~~

Return a clear reason if a proposed allocation is invalid, else ``None``.

<details><summary>Follow the implementation</summary>

~~~python
def allocation_error(
    patient: Patient,
    state: HospitalState,
    decision: AllocationDecision,
    *,
    check_patient_status: bool = True,
) -> Optional[str]:
    """Return a clear reason if a proposed allocation is invalid, else ``None``.

    This function is read-only and is shared by the environment and engine so
    policy-side feasibility checks cannot drift from the engine's safety checks.
    """
    if not isinstance(decision, AllocationDecision):
        return "decision_must_be_an_AllocationDecision"
    if check_patient_status:
        if patient.patient_id in state.admitted_patients or patient.status == "ADMITTED":
            return "patient_already_admitted"
        if patient.status == "DISCHARGED":
            return "patient_already_discharged"
        if patient.status != "WAITING":
            return "patient_not_waiting"

    bed = state.beds.get(decision.bed_id)
    if bed is None:
        return "bed_not_found"
    if bed.status != "AVAILABLE":
        return "bed_not_available"
    try:
        acceptable_types = candidate_bed_types(patient.acuity)
    except ValueError:
        return "invalid_acuity"
    if bed.bed_type not in acceptable_types:
        return "bed_type_incompatible_with_acuity"
    if patient.isolation_required and not bed.isolation_capable:
        return "bed_not_isolation_capable"

    if patient.ventilator_required:
        if not decision.equipment_id:
            return "ventilator_required"
        equipment = state.equipment.get(decision.equipment_id)
        if equipment is None:
            return "equipment_not_found"
        if equipment.type != "VENTILATOR":
            return "equipment_not_a_ventilator"
        if equipment.status != "AVAILABLE":
            return "ventilator_unavailable"
    elif decision.equipment_id is not None:
        return "unneeded_equipment_must_not_be_reserved"
    return None
~~~

</details>

**[validate_allocation](../simulator/hospital/allocation_rules.py#L114)**

~~~python
validate_allocation(patient: Patient, state: HospitalState, decision: AllocationDecision) -> None
~~~

Raise before mutation if the proposed allocation is not safe.

<details><summary>Follow the implementation</summary>

~~~python
def validate_allocation(patient: Patient, state: HospitalState, decision: AllocationDecision) -> None:
    """Raise before mutation if the proposed allocation is not safe."""
    reason = allocation_error(patient, state, decision)
    if reason is not None:
        raise AllocationValidationError(
            f"Invalid allocation for patient {patient.patient_id!r}: {reason}."
        )
~~~

</details>

**[allocation_for_bed_type](../simulator/hospital/allocation_rules.py#L123)**

~~~python
allocation_for_bed_type(patient: Patient, state: HospitalState, bed_type: str) -> tuple[Optional[AllocationDecision], Optional[str]]
~~~

Choose the deterministic feasible allocation for a requested bed type.

<details><summary>Follow the implementation</summary>

~~~python
def allocation_for_bed_type(
    patient: Patient, state: HospitalState, bed_type: str
) -> tuple[Optional[AllocationDecision], Optional[str]]:
    """Choose the deterministic feasible allocation for a requested bed type."""
    try:
        acceptable_types = candidate_bed_types(patient.acuity)
    except ValueError:
        return None, "invalid_acuity"
    if bed_type not in acceptable_types:
        return None, "bed_type_incompatible_with_acuity"
    candidates = state.available_beds_by_type(bed_type)
    if patient.isolation_required:
        candidates = [bed for bed in candidates if bed.isolation_capable]
    bed = _pick_bed(candidates)
    if bed is None:
        return None, "no_compatible_bed_available"

    equipment_id = None
    if patient.ventilator_required:
        vents = state.available_ventilators()
        if not vents:
            return None, "ventilator_unavailable"
        equipment_id = min(vents, key=lambda equipment: equipment.equipment_id).equipment_id

    decision = AllocationDecision(bed_id=bed.bed_id, equipment_id=equipment_id)
    # Keep feasibility and final engine validation on the same contract.
    reason = allocation_error(patient, state, decision)
    return (None, reason) if reason else (decision, None)
~~~

</details>

**[evaluate_allocation](../simulator/hospital/allocation_rules.py#L153)**

~~~python
evaluate_allocation(patient: Patient, state: HospitalState) -> AllocationResult
~~~

Rule-based recommendation with a reason. Pure: reads state, never mutates it.

<details><summary>Follow the implementation</summary>

~~~python
def evaluate_allocation(patient: Patient, state: HospitalState) -> AllocationResult:
    """Rule-based recommendation with a reason. Pure: reads state, never mutates it.

    The ventilator is checked before beds, so a bed is never offered to a patient
    who cannot be safely cared for in it (and the API keeps its specific reason).
    Raises ValueError for acuity outside 1-5."""
    bed_types = candidate_bed_types(patient.acuity)
    if patient.ventilator_required and not state.available_ventilators():
        return AllocationResult(None, REASON_NO_VENTILATOR)
    for bed_type in bed_types:
        decision, _ = allocation_for_bed_type(patient, state, bed_type)
        if decision is not None:
            return AllocationResult(decision, f"Compatible {bed_type} bed available")
    return AllocationResult(None, REASON_NO_BED)
~~~

</details>

**[decide_bed](../simulator/hospital/allocation_rules.py#L169)**

~~~python
decide_bed(patient: Patient, state: HospitalState) -> Optional[AllocationDecision]
~~~

Decision only (None = stays WAITING). Used by the simulator engine.

<details><summary>Follow the implementation</summary>

~~~python
def decide_bed(patient: Patient, state: HospitalState) -> Optional[AllocationDecision]:
    """Decision only (None = stays WAITING). Used by the simulator engine."""
    return evaluate_allocation(patient, state).decision
~~~

</details>

<a id="simulator-hospital-dashboard-py"></a>

## [simulator/hospital/dashboard.py](../simulator/hospital/dashboard.py)

Formats a simulator state snapshot for a human watching a run.

**[print_dashboard](../simulator/hospital/dashboard.py#L4)**

~~~python
print_dashboard(state: HospitalState) -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def print_dashboard(state: HospitalState) -> None:
    snap = state.snapshot()
    print("-" * 40)
    print("CAREGRID SIMULATION")
    print("-" * 40)
    print(f"Time: {snap['time']}")
    print()
    for bed_type, counts in snap["beds"].items():
        label = bed_type.replace("_", "-").title()
        print(f"{label:<12} {counts['occupied']}/{counts['total']} occupied "
              f"({counts['available']} free, {counts['cleaning']} cleaning)")
    print()
    print(f"Waiting patients: {snap['waiting_count']}")
    print()
    vents = snap["ventilators"]
    print(f"Ventilators: {vents['available']} available / {vents['total']} total")
    print("-" * 40)
~~~

</details>

<a id="simulator-hospital-deterioration-py"></a>

## [simulator/hospital/deterioration.py](../simulator/hospital/deterioration.py)

Maps adult observations to NEWS2 and organ assessment inputs to classic SOFA.

**[news2](../simulator/hospital/deterioration.py#L5)**

~~~python
news2(respiratory_rate, spo2, systolic_bp, pulse, temperature, consciousness, supplemental_oxygen=False, oxygen_scale=1)
~~~

Score each vital-sign band, oxygen and consciousness components, add them and classify the total and single red component.

Return expressions

~~~python
(total, risk)
~~~

<details><summary>Follow the implementation</summary>

~~~python
def news2(respiratory_rate, spo2, systolic_bp, pulse, temperature, consciousness,
          supplemental_oxygen=False, oxygen_scale=1):
    rr = (3, 1, 0, 2, 3)[bisect_right((9, 12, 21, 25), respiratory_rate)]
    if oxygen_scale == 1:
        oxygen = (3, 2, 1, 0)[bisect_right((92, 94, 96), spo2)]
    else:
        oxygen = (3, 2, 1, 0, 1, 2, 3)[bisect_right((84, 86, 88, 93, 95, 97), spo2)]
        if spo2 >= 93 and not supplemental_oxygen:
            oxygen = 0
    bp = (3, 2, 1, 0, 3)[bisect_right((91, 101, 111, 220), systolic_bp)]
    hr = (3, 1, 0, 1, 2, 3)[bisect_right((41, 51, 91, 111, 131), pulse)]
    temp = (3, 1, 0, 1, 2)[bisect_right((35.1, 36.1, 38.1, 39.1), temperature)]
    components = [rr, oxygen, bp, hr, temp, 0 if consciousness.upper() in ("A", "ALERT") else 3,
                  2 if supplemental_oxygen else 0]
    total = sum(components)
    risk = "high" if total >= 7 else "medium" if total >= 5 else "single_red" if 3 in components else "low"
    return total, risk
~~~

</details>

**[classic_sofa](../simulator/hospital/deterioration.py#L24)**

~~~python
classic_sofa(*, pao2_fio2_mmhg, respiratory_support, platelets_10e9_l, bilirubin_mg_dl, map_mmhg, dopamine, dobutamine, epinephrine, norepinephrine, glasgow_coma_scale, creatinine_mg_dl, urine_ml_24h)
~~~

Classic SOFA, Sepsis-3 Table 1. Inputs represent the worst values for a 24-hour assessment.

Return expressions

~~~python
{'score': sum(components.values()), 'components': components}
~~~

<details><summary>Follow the implementation</summary>

~~~python
def classic_sofa(*, pao2_fio2_mmhg, respiratory_support, platelets_10e9_l, bilirubin_mg_dl,
                 map_mmhg, dopamine, dobutamine, epinephrine, norepinephrine,
                 glasgow_coma_scale, creatinine_mg_dl, urine_ml_24h):
    """Classic SOFA, Sepsis-3 Table 1. Inputs represent the worst values for a 24-hour assessment."""
    respiration = sum(pao2_fio2_mmhg < t for t in (400, 300))
    if respiratory_support:
        respiration += sum(pao2_fio2_mmhg < t for t in (200, 100))
    cardiovascular = int(map_mmhg < 70)
    if dopamine > 0 or dobutamine > 0:
        cardiovascular = 2
    if dopamine > 5 or epinephrine > 0 or norepinephrine > 0:
        cardiovascular = 3
    if dopamine > 15 or epinephrine > 0.1 or norepinephrine > 0.1:
        cardiovascular = 4
    renal = max(bisect_right((1.2, 2.0, 3.5, 5.0), creatinine_mg_dl),
                4 if urine_ml_24h < 200 else 3 if urine_ml_24h < 500 else 0)
    components = {
        "respiration": respiration,
        "coagulation": sum(platelets_10e9_l < t for t in (150, 100, 50, 20)),
        "liver": bisect_right((1.2, 2.0, 6.0, 12.0), bilirubin_mg_dl),
        "cardiovascular": cardiovascular,
        "neurological": sum(glasgow_coma_scale < t for t in (15, 13, 10, 6)),
        "renal": renal,
    }
    return {"score": sum(components.values()), "components": components}
~~~

</details>

<a id="simulator-hospital-engine-py"></a>

## [simulator/hospital/engine.py](../simulator/hospital/engine.py)

Coordinates the event clock, patients, resources, interventions and pending policy decisions.

<details><summary>Module constants and configured values</summary>

~~~python
BED_CLEANING_MINUTES = 25  
~~~

</details>

### [SimulationEngine](../simulator/hospital/engine.py#L16)

**[SimulationEngine.__init__](../simulator/hospital/engine.py#L17)**

~~~python
SimulationEngine.__init__(self, state: HospitalState, patients: List[Patient], *, deterioration=True, seed=0)
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self, state: HospitalState, patients: List[Patient], *, deterioration=True, seed=0):
    self.state = state
    self.patients: Dict[str, Patient] = {p.patient_id: p for p in patients}
    self.queue = EventQueue()
    self.denied_overtime = 0.0
    self._release_times = {}
    self.transfer_requests = []
    self._rng = Random(seed)
    self.deterioration = deterioration
    self.admitted_count = 0
    self.discharged_count = 0
    # External-decision mode is opt-in; the legacy run() path is unchanged.
    self._external_decision_mode = False
    self._external_tick: Optional[Callable[[HospitalState], None]] = None
    self._pending_patient_id: Optional[str] = None
    self._deferred_waiters = set()
    self._last_event_time: Optional[datetime] = None
    # Resource Manager hooks (default = standard BED_CLEANING_MINUTES, no interventions)
    self._cleaning_minutes: Dict[str, int] = {}
    self.resource_interventions: Dict[str, int] = {
        "expedite_cleaning": 0,
        "mobilize_ventilator": 0,
        "float_staff": 0,
    }
~~~

</details>

**[SimulationEngine.seed_arrivals](../simulator/hospital/engine.py#L42)**

~~~python
SimulationEngine.seed_arrivals(self) -> None
~~~

Converts every loaded patient into a PATIENT_ARRIVAL event.

<details><summary>Follow the implementation</summary>

~~~python
def seed_arrivals(self) -> None:
    """Converts every loaded patient into a PATIENT_ARRIVAL event."""
    for patient in self.patients.values():
        self.queue.schedule(
            patient.arrival_time, "PATIENT_ARRIVAL", {"patient_id": patient.patient_id}
        )
~~~

</details>

**[SimulationEngine._handle_arrival](../simulator/hospital/engine.py#L50)**

~~~python
SimulationEngine._handle_arrival(self, patient_id: str) -> None
~~~

Obtain the baseline decision, admit immediately if feasible or append the waiting ID.

<details><summary>Follow the implementation</summary>

~~~python
def _handle_arrival(self, patient_id: str) -> None:
    patient = self.patients[patient_id]
    decision = decide_bed(patient, self.state)
    if decision is not None:
        self._admit(patient, decision)
    else:
        self.state.waiting_queue.append(patient_id)
~~~

</details>

**[SimulationEngine._admit](../simulator/hospital/engine.py#L59)**

~~~python
SimulationEngine._admit(self, patient: Patient, decision: AllocationDecision) -> None
~~~

Mark resources occupied, record the admission snapshot, sample deterioration and schedule discharge using the realized duration.

<details><summary>Follow the implementation</summary>

~~~python
def _admit(self, patient: Patient, decision: AllocationDecision) -> None:
    bed = self.state.beds[decision.bed_id]
    bed.status = "OCCUPIED"

    if decision.equipment_id is not None:
        self.state.equipment[decision.equipment_id].status = "IN_USE"

    patient.status = "ADMITTED"
    patient.bed_id = decision.bed_id
    patient.equipment_id = decision.equipment_id
    patient.admission_acuity = patient.acuity
    patient.admission_time = self.state.current_time

    self.state.admitted_patients[patient.patient_id] = decision.bed_id
    self.admitted_count += 1

    los_minutes = patient.predicted_los * 24 * 60
    discharge_time = self.state.current_time + timedelta(
        minutes=los_minutes
    )

    patient.discharge_time = discharge_time
    risk = 0.015 * patient.acuity + (0.04 if patient.age_group in ("65+", "65-79", "80+") else 0)
    if self.deterioration and bed.bed_type in ("WARD", "STEP_DOWN") and los_minutes > 0:
        if self._rng.random() < risk * (1.5 if bed.bed_type == "STEP_DOWN" else 1):
            when = patient.admission_time + timedelta(minutes=los_minutes * self._rng.uniform(.1, .9))
            self.queue.schedule(when, "DETERIORATION", {
                "patient_id": patient.patient_id, "respiratory_rate": self._rng.randint(20, 32),
                "spo2": self._rng.randint(87, 95), "systolic_bp": self._rng.randint(85, 115),
                "pulse": self._rng.randint(95, 135), "temperature": 38.2, "consciousness": "A",
            })

    self.queue.schedule(
        discharge_time,
        "PATIENT_DISCHARGE",
        {"patient_id": patient.patient_id},
    )
~~~

</details>

**[SimulationEngine._advance_clock](../simulator/hospital/engine.py#L98)**

~~~python
SimulationEngine._advance_clock(self, now)
~~~

Recover fatigue over elapsed hours, reset overtime on a date change and set simulated time.

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def _advance_clock(self, now):
    previous = self.state.current_time
    if previous and now >= previous:
        hours = (now - previous).total_seconds() / 3600
        self.state.nurse_fatigue_index = max(0, self.state.nurse_fatigue_index - .02 * hours)
        if now.date() != previous.date():
            self.state.turnaround_overtime_minutes = 0
    self.state.current_time = now
~~~

</details>

**[SimulationEngine._clinical_event](../simulator/hospital/engine.py#L107)**

~~~python
SimulationEngine._clinical_event(self, event)
~~~

Check admission location and status, score synthetic vitals, then record or schedule an ICU transfer request.

Return expressions

~~~python
None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def _clinical_event(self, event):
    patient = self.patients[event.payload["patient_id"]]
    if patient.status != "ADMITTED" or self.state.beds[patient.bed_id].bed_type == "ICU":
        return
    if event.event_type == "TRANSFER_REQUEST":
        self.transfer_requests.append(dict(event.payload, timestamp=event.timestamp))
        return
    vitals = dict(event.payload)
    del vitals["patient_id"]
    score, _ = news2(**vitals)
    if score >= 7:
        patient.acuity = 5
        self.queue.schedule(event.timestamp, "TRANSFER_REQUEST", {
            "patient_id": patient.patient_id, "destination": "ICU", "news2": score,
        })
~~~

</details>

**[SimulationEngine._handle_discharge](../simulator/hospital/engine.py#L123)**

~~~python
SimulationEngine._handle_discharge(self, patient_id: str) -> None
~~~

Release equipment and the admitted mapping, then schedule the cleaning bed's release.

<details><summary>Follow the implementation</summary>

~~~python
def _handle_discharge(self, patient_id: str) -> None:
    patient = self.patients[patient_id]
    bed = self.state.beds[patient.bed_id]

    patient.status = "DISCHARGED"
    patient.discharge_time = self.state.current_time
    self.discharged_count += 1
    del self.state.admitted_patients[patient_id]

    if patient.equipment_id is not None:
        self.state.equipment[patient.equipment_id].status = "AVAILABLE"

    bed.status = "CLEANING"
    clean_mins = BED_CLEANING_MINUTES
    release_time = self.state.current_time + timedelta(minutes=clean_mins)
    self._release_times[bed.bed_id] = release_time
    self.queue.schedule(release_time, "BED_RELEASE", {"bed_id": bed.bed_id})
~~~

</details>

**[SimulationEngine._handle_bed_release](../simulator/hospital/engine.py#L141)**

~~~python
SimulationEngine._handle_bed_release(self, bed_id: str) -> None
~~~

Return a cleaning bed to availability and retry waiting patients.

<details><summary>Follow the implementation</summary>

~~~python
def _handle_bed_release(self, bed_id: str) -> None:
    if self.state.beds[bed_id].status != "CLEANING":
        return
    self.state.beds[bed_id].status = "AVAILABLE"
    self._retry_waiting_queue()
~~~

</details>

**[SimulationEngine.expedite_cleaning](../simulator/hospital/engine.py#L151)**

~~~python
SimulationEngine.expedite_cleaning(self, bed_type: str='ICU', minutes: int=10) -> int
~~~

Shorten cleaning time for `bed_type` and accelerate any beds
currently in CLEANING state. Returns count of beds accelerated.

<details><summary>Follow the implementation</summary>

~~~python
def expedite_cleaning(self, bed_type: str = "ICU", minutes: int = 10) -> int:
    """Shorten cleaning time for `bed_type` and accelerate any beds
    currently in CLEANING state. Returns count of beds accelerated."""
    self._cleaning_minutes[bed_type] = max(1, int(minutes))
    accelerated = 0
    now = self.state.current_time
    if now is not None:
        new_release = now + timedelta(minutes=self._cleaning_minutes[bed_type])
        for b in self.state.cleaning_beds_by_type(bed_type):
            previous = self._release_times.get(b.bed_id, now + timedelta(minutes=BED_CLEANING_MINUTES))
            saved = (previous - new_release).total_seconds() / 60
            if saved <= 0:
                continue
            if self.state.turnaround_overtime_minutes + saved > 300:
                self.denied_overtime += saved
                continue
            self.state.turnaround_overtime_minutes += saved
            self._release_times[b.bed_id] = new_release
            self.queue.schedule(new_release, "BED_RELEASE", {"bed_id": b.bed_id})
            accelerated += 1
    self.resource_interventions["expedite_cleaning"] += 1
    return accelerated
~~~

</details>

**[SimulationEngine.mobilize_ventilator](../simulator/hospital/engine.py#L174)**

~~~python
SimulationEngine.mobilize_ventilator(self) -> Optional[str]
~~~

Bring one ventilator out of MAINTENANCE into AVAILABLE status.

<details><summary>Follow the implementation</summary>

~~~python
def mobilize_ventilator(self) -> Optional[str]:
    """Bring one ventilator out of MAINTENANCE into AVAILABLE status."""
    maint = sorted(self.state.maintenance_ventilators(), key=lambda e: e.equipment_id)
    if not maint:
        return None
    vent = maint[0]
    vent.status = "AVAILABLE"
    self.resource_interventions["mobilize_ventilator"] += 1
    return vent.equipment_id
~~~

</details>

**[SimulationEngine.float_staff](../simulator/hospital/engine.py#L184)**

~~~python
SimulationEngine.float_staff(self, from_skill: str='General', to_skill: str='Critical-care') -> Optional[str]
~~~

Reassign the lowest-workload staff member from `from_skill` to `to_skill`.

<details><summary>Follow the implementation</summary>

~~~python
def float_staff(
    self, from_skill: str = "General", to_skill: str = "Critical-care"
) -> Optional[str]:
    """Reassign the lowest-workload staff member from `from_skill` to `to_skill`."""
    candidates = self.state.staff_by_skill(from_skill)
    if not candidates:
        return None

    def _wl(s) -> float:
        try:
            return float(str(s.workload).rstrip("%"))
        except ValueError:
            return 100.0

    chosen = min(candidates, key=_wl)
    self.state.nurse_fatigue_index = min(1.0, self.state.nurse_fatigue_index + 0.15)
    chosen.skill_level = to_skill
    self.resource_interventions["float_staff"] += 1
    return chosen.staff_id
~~~

</details>

**[SimulationEngine._retry_waiting_queue](../simulator/hospital/engine.py#L204)**

~~~python
SimulationEngine._retry_waiting_queue(self) -> None
~~~

After a bed frees up, re-attempt allocation for waiting patients,
oldest-first, looping until a full pass makes no further progress.

<details><summary>Follow the implementation</summary>

~~~python
def _retry_waiting_queue(self) -> None:
    """After a bed frees up, re-attempt allocation for waiting patients,
    oldest-first, looping until a full pass makes no further progress."""
    progressed = True
    while progressed and self.state.waiting_queue:
        progressed = False
        for patient_id in list(self.state.waiting_queue):
            patient = self.patients[patient_id]
            decision = decide_bed(patient, self.state)
            if decision is not None:
                self.state.waiting_queue.remove(patient_id)
                self._admit(patient, decision)
                progressed = True
~~~

</details>

**[SimulationEngine.enable_external_decisions](../simulator/hospital/engine.py#L219)**

~~~python
SimulationEngine.enable_external_decisions(self, on_tick: Optional[Callable[[HospitalState], None]]=None) -> None
~~~

Enable event stepping for an external policy (e.g. a Gymnasium agent).

<details><summary>Follow the implementation</summary>

~~~python
def enable_external_decisions(
    self, on_tick: Optional[Callable[[HospitalState], None]] = None
) -> None:
    """Enable event stepping for an external policy (e.g. a Gymnasium agent).

    Arrivals and newly available beds become decision points instead of being
    allocated automatically. The default run() behavior remains rule-based.

    on_tick(state), if given, is called exactly where run() would call it: after
    every processed event AND after each admit / defer decision, so a
    MetricsCollector sees the same state changes in both modes and its
    time-weighted utilization is comparable between rule-based and RL runs.
    """
    self._external_tick = on_tick
    self._external_decision_mode = True
    self._pending_patient_id = None
    self._deferred_waiters.clear()
~~~

</details>

**[SimulationEngine._notify_external_tick](../simulator/hospital/engine.py#L237)**

~~~python
SimulationEngine._notify_external_tick(self) -> None
~~~

Notify the registered external observer of the current state when a hook is set.

<details><summary>Follow the implementation</summary>

~~~python
def _notify_external_tick(self) -> None:
    if self._external_tick is not None:
        self._external_tick(self.state)
~~~

</details>

**[SimulationEngine.pending_patient_id](../simulator/hospital/engine.py#L242)**

~~~python
SimulationEngine.pending_patient_id(self) -> Optional[str]
~~~

<details><summary>Follow the implementation</summary>

~~~python
@property
def pending_patient_id(self) -> Optional[str]:
    return self._pending_patient_id
~~~

</details>

**[SimulationEngine.advance_to_decision](../simulator/hospital/engine.py#L245)**

~~~python
SimulationEngine.advance_to_decision(self, max_time: Optional[datetime]=None) -> Optional[str]
~~~

Process events until a patient decision is required or the episode ends.

<details><summary>Follow the implementation</summary>

~~~python
def advance_to_decision(self, max_time: Optional[datetime] = None) -> Optional[str]:
    """Process events until a patient decision is required or the episode ends.

    Existing discharges and bed-cleaning events continue to be processed. A
    waiting patient is reconsidered when a bed is released, oldest first.
    """
    if not self._external_decision_mode:
        raise RuntimeError("Call enable_external_decisions() before stepping externally.")
    if self._pending_patient_id is not None:
        return self._pending_patient_id

    while not self.queue.is_empty():
        next_event = self.queue.peek()
        if max_time is not None and next_event.timestamp > max_time:
            self._advance_clock(max_time)
            return None
        event = self.queue.pop()
        self._advance_clock(event.timestamp)
        if self._last_event_time != event.timestamp:
            self._deferred_waiters.clear()
            self._last_event_time = event.timestamp

        if event.event_type == "BED_RELEASE":
            due = self._release_times.get(event.payload["bed_id"])
            if due is not None and due != event.timestamp:
                continue
        if event.event_type == "PATIENT_ARRIVAL":
            self._notify_external_tick()      # time advanced; state unchanged
            patient_id = event.payload["patient_id"]
            # Ignore stale/duplicate arrival events instead of offering an
            # already admitted or discharged patient for another admission.
            patient = self.patients[patient_id]
            if patient.status == "WAITING" and patient_id not in self.state.admitted_patients:
                self._pending_patient_id = patient_id
                return patient_id
        elif event.event_type in ("DETERIORATION", "TRANSFER_REQUEST"):
            self._clinical_event(event)
        elif event.event_type == "PATIENT_DISCHARGE":
            self._handle_discharge(event.payload["patient_id"])
            self._notify_external_tick()
        elif event.event_type == "BED_RELEASE":
            bed_id = event.payload["bed_id"]
            if self.state.beds[bed_id].status != "CLEANING":
                continue
            self.state.beds[bed_id].status = "AVAILABLE"
            self._notify_external_tick()
            # Preserve queue order, but only ask the policy to act when at
            # least one complete, currently feasible allocation exists.
            for patient_id in self.state.waiting_queue:
                if patient_id in self._deferred_waiters:
                    continue
                patient = self.patients[patient_id]
                if decide_bed(patient, self.state) is not None:
                    self._pending_patient_id = patient_id
                    return patient_id
    return None
~~~

</details>

**[SimulationEngine.defer_pending_patient](../simulator/hospital/engine.py#L302)**

~~~python
SimulationEngine.defer_pending_patient(self) -> str
~~~

Keep the pending patient waiting and avoid repeating the decision at this time.

<details><summary>Follow the implementation</summary>

~~~python
def defer_pending_patient(self) -> str:
    """Keep the pending patient waiting and avoid repeating the decision at this time."""
    if self._pending_patient_id is None:
        raise RuntimeError("There is no pending patient decision.")
    patient_id = self._pending_patient_id
    if patient_id not in self.state.waiting_queue:
        self.state.waiting_queue.append(patient_id)
    self._deferred_waiters.add(patient_id)
    self._pending_patient_id = None
    self._notify_external_tick()
    return patient_id
~~~

</details>

**[SimulationEngine.admit_pending_patient](../simulator/hospital/engine.py#L314)**

~~~python
SimulationEngine.admit_pending_patient(self, decision: AllocationDecision) -> str
~~~

Validate and admit the pending patient without partial mutation on error.

<details><summary>Follow the implementation</summary>

~~~python
def admit_pending_patient(self, decision: AllocationDecision) -> str:
    """Validate and admit the pending patient without partial mutation on error."""
    if not self._external_decision_mode:
        raise RuntimeError(
            "admit_pending_patient() requires external-decision mode; "
            "call enable_external_decisions() first."
        )
    if self._pending_patient_id is None:
        raise RuntimeError("There is no pending patient decision.")
    patient_id = self._pending_patient_id
    patient = self.patients.get(patient_id)
    if patient is None:
        raise RuntimeError(f"Pending patient {patient_id!r} does not exist in the engine.")

    # Validate every precondition before touching the waiting queue, patient,
    # bed/equipment state, counters, or pending-decision pointer.
    validate_allocation(patient, self.state, decision)
    if patient_id in self.state.waiting_queue:
        self.state.waiting_queue.remove(patient_id)
    self._admit(patient, decision)
    self._pending_patient_id = None
    self._deferred_waiters.discard(patient_id)
    self._notify_external_tick()
    return patient_id
~~~

</details>

**[SimulationEngine.run](../simulator/hospital/engine.py#L339)**

~~~python
SimulationEngine.run(self, max_time: Optional[datetime]=None, on_tick: Optional[Callable[[HospitalState], None]]=None) -> None
~~~

Runs until the event queue drains or max_time is reached.
Events beyond max_time remain in the queue.
on_tick(state), if provided, is called after every processed event.

<details><summary>Follow the implementation</summary>

~~~python
def run(
    self,
    max_time: Optional[datetime] = None,
    on_tick: Optional[Callable[[HospitalState], None]] = None,
) -> None:
    """
    Runs until the event queue drains or max_time is reached.
    Events beyond max_time remain in the queue.
    on_tick(state), if provided, is called after every processed event.
    """
    if self._external_decision_mode:
        raise RuntimeError(
            "run() is unavailable in external-decision mode. "
            "Use advance_to_decision() and submit an explicit action."
        )
    while not self.queue.is_empty():
        # Check the next event before removing it from the queue.
        if (
            max_time is not None
            and self.queue.peek().timestamp > max_time
        ):
            break

        event = self.queue.pop()

        self._advance_clock(event.timestamp)

        if event.event_type == "BED_RELEASE":
            due = self._release_times.get(event.payload["bed_id"])
            if due is not None and due != event.timestamp:
                continue
        if event.event_type == "PATIENT_ARRIVAL":
            self._handle_arrival(event.payload["patient_id"])
        elif event.event_type in ("DETERIORATION", "TRANSFER_REQUEST"):
            self._clinical_event(event)
        elif event.event_type == "PATIENT_DISCHARGE":
            self._handle_discharge(event.payload["patient_id"])
        elif event.event_type == "BED_RELEASE":
            self._handle_bed_release(event.payload["bed_id"])

        if on_tick is not None:
            on_tick(self.state)
~~~

</details>

<a id="simulator-hospital-loader-py"></a>

## [simulator/hospital/loader.py](../simulator/hospital/loader.py)

Reads the synthetic inventory and patient tables into simulator types.

**[_read_csv](../simulator/hospital/loader.py#L9)**

~~~python
_read_csv(path: Path) -> List[dict]
~~~

Read CSV rows as dictionaries for typed conversion.

<details><summary>Follow the implementation</summary>

~~~python
def _read_csv(path: Path) -> List[dict]:
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))
~~~

</details>

**[load_hospital_state](../simulator/hospital/loader.py#L14)**

~~~python
load_hospital_state(data_dir: str, start_empty: bool=True) -> HospitalState
~~~

Build indexed bed, staff and equipment records from CSVs, applying the requested initial occupancy convention.

<details><summary>Follow the implementation</summary>

~~~python
def load_hospital_state(data_dir: str, start_empty: bool = True) -> HospitalState:
    data_dir = Path(data_dir)
    state = HospitalState()

    for row in _read_csv(data_dir / "beds.csv"):
        bed = Bed(
            bed_id=row["bed_id"],
            bed_type=row["bed_type"],
            ward=row["ward"],
            status="AVAILABLE" if start_empty else row["status"],
            isolation_capable=row["isolation_capable"].strip().upper() == "YES",
        )
        state.beds[bed.bed_id] = bed

    for row in _read_csv(data_dir / "staff.csv"):
        staff = StaffMember(
            staff_id=row["staff_id"],
            role=row["role"],
            skill_level=row["skill_level"],
            shift=row["shift"],
            workload=row["workload"],
        )
        state.staff[staff.staff_id] = staff

    for row in _read_csv(data_dir / "equipment.csv"):
        eq = Equipment(
            equipment_id=row["equipment_id"],
            type=row["type"],
            status="AVAILABLE" if start_empty else row["status"],
            location=row["location"],
        )
        state.equipment[eq.equipment_id] = eq

    return state
~~~

</details>

**[load_patients](../simulator/hospital/loader.py#L50)**

~~~python
load_patients(data_dir: str, filename: str='patients.csv') -> List[Patient]
~~~

Loads the patient arrival list used to seed the event queue.

<details><summary>Follow the implementation</summary>

~~~python
def load_patients(data_dir: str, filename: str = "patients.csv") -> List[Patient]:
    """Loads the patient arrival list used to seed the event queue."""
    data_dir = Path(data_dir)
    rows = _read_csv(data_dir / filename)
    return [Patient.from_csv_row(row) for row in rows]
~~~

</details>

<a id="simulator-hospital-policy-py"></a>

## [simulator/hospital/policy.py](../simulator/hospital/policy.py)

Dispatches an allocation request by registered algorithm name.

<details><summary>Module constants and configured values</summary>

~~~python
Policy = Callable[[Patient, HospitalState], AllocationResult]
DEFAULT_ALGORITHM = "rule_based"
_POLICIES: Dict[str, Policy] = {DEFAULT_ALGORITHM: evaluate_allocation}
~~~

</details>

**[register_policy](../simulator/hospital/policy.py#L23)**

~~~python
register_policy(name: str, policy: Policy) -> None
~~~

Bind a new or replacement callable to the algorithm name.

<details><summary>Follow the implementation</summary>

~~~python
def register_policy(name: str, policy: Policy) -> None:
    _POLICIES[name] = policy
~~~

</details>

**[available_algorithms](../simulator/hospital/policy.py#L27)**

~~~python
available_algorithms() -> List[str]
~~~

Sort the registered policy names for deterministic inspection.

<details><summary>Follow the implementation</summary>

~~~python
def available_algorithms() -> List[str]:
    return sorted(_POLICIES)
~~~

</details>

**[recommend](../simulator/hospital/policy.py#L31)**

~~~python
recommend(patient: Patient, state: HospitalState, algorithm: str=DEFAULT_ALGORITHM) -> AllocationResult
~~~

<details><summary>Follow the implementation</summary>

~~~python
def recommend(patient: Patient, state: HospitalState,
              algorithm: str = DEFAULT_ALGORITHM) -> AllocationResult:
    try:
        policy = _POLICIES[algorithm]
    except KeyError:
        raise ValueError(
            f"Unknown algorithm '{algorithm}'. Available: {available_algorithms()}") from None
    return policy(patient, state)
~~~

</details>

<a id="simulator-hospital-run-py"></a>

## [simulator/hospital/run.py](../simulator/hospital/run.py)

Runs a CSV-backed simulation and reports state and measurements.

**[main](../simulator/hospital/run.py#L14)**

~~~python
main()
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def main():
    parser = argparse.ArgumentParser(description="CareGrid-RL Simulator (rule-based baseline)")
    parser.add_argument("--data", default="data/synthetic", help="Directory with synthetic CSVs")
    parser.add_argument("--patients", default="patients.csv", help="Patient arrivals file")
    parser.add_argument("--dashboard-every-hours", type=float, default=1.0,
                         help="Print the dashboard every N simulated hours (0 = never)")
    args = parser.parse_args()

    state = load_hospital_state(args.data)
    patients = load_patients(args.data, args.patients)

    engine = SimulationEngine(state, patients)
    engine.seed_arrivals()

    print(f"Loaded {len(state.beds)} beds, {len(state.staff)} staff, "
          f"{len(state.equipment)} equipment, {len(patients)} patients.\n")

    last_dashboard_time = [None]
    interval = timedelta(hours=args.dashboard_every_hours) if args.dashboard_every_hours > 0 else None

    def on_tick(current_state):
        if interval is None:
            return
        if (last_dashboard_time[0] is None
                or current_state.current_time - last_dashboard_time[0] >= interval):
            print_dashboard(current_state)
            last_dashboard_time[0] = current_state.current_time

    engine.run(on_tick=on_tick)

    discharged = [p for p in engine.patients.values() if p.status == "DISCHARGED"]
    still_waiting = len(state.waiting_queue)
    wait_times = [p.wait_minutes for p in engine.patients.values() if p.wait_minutes is not None]
    avg_wait = sum(wait_times) / len(wait_times) if wait_times else 0.0

    print("\n" + "=" * 40)
    print("SIMULATION COMPLETE")
    print("=" * 40)
    print(f"Total patients loaded:     {len(patients)}")
    print(f"Total admitted:            {engine.admitted_count}")
    print(f"Total discharged:          {len(discharged)}")
    print(f"Still waiting at end:      {still_waiting}")
    print(f"Average wait (admitted):   {avg_wait:.1f} minutes")
    print("=" * 40)
~~~

</details>

<a id="simulator-hospital-scenarios-py"></a>

## [simulator/hospital/scenarios.py](../simulator/hospital/scenarios.py)

Applies repeatable inventory shortages or time compression to arrivals.

<details><summary>Module constants and configured values</summary>

~~~python
SCENARIO_MULTIPLIERS = {
    "normal": 1.0,
    "moderate_surge": 1.6,
    "severe_surge": 2.7,
}
SHORTAGE_SCENARIOS = {
    "icu_shortage": "50% ICU beds taken out of service",
    "equipment_shortage": "50% ventilators in maintenance",
    "staff_shortage": "20% ward and step-down beds out of service",
    "combined_crisis": "moderate surge arrivals + 50% ICU cut + 50% ventilator cut",
}
~~~

</details>

**[apply_shortage](../simulator/hospital/scenarios.py#L26)**

~~~python
apply_shortage(state, name: str, seed: int=0) -> None
~~~

Take beds or equipment out of service according to shortage scenario.

<details><summary>Follow the implementation</summary>

~~~python
def apply_shortage(state, name: str, seed: int = 0) -> None:
    """Take beds or equipment out of service according to shortage scenario."""
    if not name or name == "none" or name not in SHORTAGE_SCENARIOS:
        return
    import numpy as np

    rng = np.random.default_rng(seed)

    if name in ("icu_shortage", "combined_crisis"):
        icu_beds = sorted(
            [b for b in state.beds.values() if b.bed_type == "ICU"],
            key=lambda b: b.bed_id,
        )
        n_cut = len(icu_beds) // 2
        if icu_beds and n_cut > 0:
            for b in rng.choice(icu_beds, size=n_cut, replace=False):
                b.status = "OUT_OF_SERVICE"

    if name in ("equipment_shortage", "combined_crisis"):
        vents = sorted(
            [e for e in state.equipment.values() if e.type == "VENTILATOR"],
            key=lambda e: e.equipment_id,
        )
        n_cut = len(vents) // 2
        if vents and n_cut > 0:
            for e in rng.choice(vents, size=n_cut, replace=False):
                e.status = "MAINTENANCE"

    if name == "staff_shortage":
        general_beds = sorted(
            [b for b in state.beds.values() if b.bed_type in ("WARD", "STEP_DOWN")],
            key=lambda b: b.bed_id,
        )
        n_cut = max(1, int(len(general_beds) * 0.20))
        if general_beds and n_cut > 0:
            for b in rng.choice(general_beds, size=n_cut, replace=False):
                b.status = "OUT_OF_SERVICE"
~~~

</details>

**[scale_arrivals](../simulator/hospital/scenarios.py#L65)**

~~~python
scale_arrivals(patients: Iterable, multiplier: float) -> None
~~~

Compress (multiplier > 1) or stretch (< 1) arrival times IN PLACE,
measured from the earliest arrival.

<details><summary>Follow the implementation</summary>

~~~python
def scale_arrivals(patients: Iterable, multiplier: float) -> None:
    """Compress (multiplier > 1) or stretch (< 1) arrival times IN PLACE,
    measured from the earliest arrival."""
    if multiplier <= 0:
        raise ValueError("multiplier must be > 0")
    patients = list(patients)
    if multiplier == 1.0 or not patients:
        return
    start = min(p.arrival_time for p in patients)
    for p in patients:
        p.arrival_time = start + (p.arrival_time - start) / multiplier
~~~

</details>

<a id="simulator-hospital-state-py"></a>

## [simulator/hospital/state.py](../simulator/hospital/state.py)

Provides indexed inventory, queue membership, clinical assignments and typed lookups.

### [Bed](../simulator/hospital/state.py#L7)

Fields and defaults

~~~python
bed_id: str
bed_type: str            
ward: str
status: str              
isolation_capable: bool
~~~

### [StaffMember](../simulator/hospital/state.py#L16)

Fields and defaults

~~~python
staff_id: str
role: str
skill_level: str
shift: str
workload: str             
~~~

### [Equipment](../simulator/hospital/state.py#L25)

Fields and defaults

~~~python
equipment_id: str
type: str                  
status: str                 
location: str
~~~

### [HospitalState](../simulator/hospital/state.py#L33)

Fields and defaults

~~~python
beds: Dict[str, Bed] = field(default_factory=dict)
staff: Dict[str, StaffMember] = field(default_factory=dict)
equipment: Dict[str, Equipment] = field(default_factory=dict)
current_time: Optional[datetime] = None
waiting_queue: List[str] = field(default_factory=list)              
admitted_patients: Dict[str, str] = field(default_factory=dict)     
nurse_fatigue_index: float = 0.0
turnaround_overtime_minutes: float = 0.0
~~~

**[HospitalState.beds_by_type](../simulator/hospital/state.py#L46)**

~~~python
HospitalState.beds_by_type(self, bed_type: str) -> List[Bed]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def beds_by_type(self, bed_type: str) -> List[Bed]:
    return [b for b in self.beds.values() if b.bed_type == bed_type]
~~~

</details>

**[HospitalState.available_beds_by_type](../simulator/hospital/state.py#L49)**

~~~python
HospitalState.available_beds_by_type(self, bed_type: str) -> List[Bed]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def available_beds_by_type(self, bed_type: str) -> List[Bed]:
    return [b for b in self.beds_by_type(bed_type) if b.status == "AVAILABLE"]
~~~

</details>

**[HospitalState.available_ventilators](../simulator/hospital/state.py#L52)**

~~~python
HospitalState.available_ventilators(self) -> List[Equipment]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def available_ventilators(self) -> List[Equipment]:
    return [e for e in self.equipment.values()
            if e.type == "VENTILATOR" and e.status == "AVAILABLE"]
~~~

</details>

**[HospitalState.maintenance_ventilators](../simulator/hospital/state.py#L56)**

~~~python
HospitalState.maintenance_ventilators(self) -> List[Equipment]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def maintenance_ventilators(self) -> List[Equipment]:
    return [e for e in self.equipment.values()
            if e.type == "VENTILATOR" and e.status == "MAINTENANCE"]
~~~

</details>

**[HospitalState.cleaning_beds_by_type](../simulator/hospital/state.py#L60)**

~~~python
HospitalState.cleaning_beds_by_type(self, bed_type: str) -> List[Bed]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def cleaning_beds_by_type(self, bed_type: str) -> List[Bed]:
    return [b for b in self.beds_by_type(bed_type) if b.status == "CLEANING"]
~~~

</details>

**[HospitalState.staff_by_skill](../simulator/hospital/state.py#L63)**

~~~python
HospitalState.staff_by_skill(self, skill_level: str) -> List[StaffMember]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def staff_by_skill(self, skill_level: str) -> List[StaffMember]:
    return [s for s in self.staff.values() if s.skill_level == skill_level]
~~~

</details>

**[HospitalState.snapshot](../simulator/hospital/state.py#L66)**

~~~python
HospitalState.snapshot(self) -> dict
~~~

A point-in-time summary of hospital occupancy .

<details><summary>Follow the implementation</summary>

~~~python
def snapshot(self) -> dict:
    """A point-in-time summary of hospital occupancy ."""
    summary = {}
    for bed_type in ("ICU", "STEP_DOWN", "WARD"):
        beds = self.beds_by_type(bed_type)
        occupied = sum(1 for b in beds if b.status == "OCCUPIED")
        cleaning = sum(1 for b in beds if b.status == "CLEANING")
        total = len(beds)
        summary[bed_type] = {
            "occupied": occupied,
            "cleaning": cleaning,
            "available": total - occupied - cleaning,
            "total": total,
        }

    vents_total = sum(1 for e in self.equipment.values() if e.type == "VENTILATOR")
    vents_available = len(self.available_ventilators())

    return {
        "time": self.current_time,
        "beds": summary,
        "waiting_count": len(self.waiting_queue),
        "ventilators": {"available": vents_available, "total": vents_total},
    }
~~~

</details>

<a id="simulator-metrics---init---py"></a>

## [simulator/metrics/__init__.py](../simulator/metrics/__init__.py)

Package initializer. Empty package marker.

<a id="simulator-metrics-audit-py"></a>

## [simulator/metrics/audit.py](../simulator/metrics/audit.py)

Checks completed admission records independently of the policy that produced them.

<details><summary>Module constants and configured values</summary>

~~~python
ALLOWED_TIERS = {
    5:{"ICU"},
    4:{"ICU","STEP_DOWN"},
}
~~~

</details>

**[audit_violations](../simulator/metrics/audit.py#L9)**

~~~python
audit_violations(engine) -> Dict[str, int]
~~~

Visit admitted patients, count tier/isolation/equipment discrepancies, sort bed intervals and count overlaps.

<details><summary>Follow the implementation</summary>

~~~python
def audit_violations(engine) -> Dict[str, int]:
    beds = engine.state.beds
    equipment = engine.state.equipment
    counts = {
        "acuity_tier":0,
        "isolation":0,
        "ventilator":0,
        "double_booking":0,
    }

    stays =defaultdict(list)

    for p in engine.patients.values():
        if p.admission_time is None:
            continue
        bed  = beds[p.bed_id]
        allowed = ALLOWED_TIERS.get(p.admission_acuity or p.acuity)
        if allowed is not None and bed.bed_type not in allowed:
            counts["acuity_tier"]+=1
        if p.isolation_required and not bed.isolation_capable:
            counts["isolation"]+=1
        if p.ventilator_required:
            eq = equipment.get(p.equipment_id) if p.equipment_id else None
            if eq is None or eq.type!= "VENTILATOR":
                counts["ventilator"]+=1
        end = p.discharge_time or engine.state.current_time
        stays[p.bed_id].append((p.admission_time, end))

    for intervals in stays.values():
        intervals.sort()
        for(_, prev_end), (next_start, _) in zip(intervals, intervals[1:]):
            if next_start<prev_end:
                counts["double_booking"]+=1

    counts["total"]= sum(counts.values())
    return counts
~~~

</details>

<a id="simulator-metrics-collector-py"></a>

## [simulator/metrics/collector.py](../simulator/metrics/collector.py)

Integrates occupancy over a bounded time window.

<details><summary>Module constants and configured values</summary>

~~~python
BED_TYPES = ("ICU", "STEP_DOWN", "WARD")
~~~

</details>

### [MetricsCollector](../simulator/metrics/collector.py#L8)

**[MetricsCollector.__init__](../simulator/metrics/collector.py#L9)**

~~~python
MetricsCollector.__init__(self, window_start: datetime, window_end: datetime)
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self, window_start:datetime, window_end:datetime):
    self.window_start = window_start
    self.window_end = window_end

    self._last_time:Optional[datetime] = None
    self._last_occupied:Dict[str,int] = {t:0 for t in BED_TYPES}
    self._last_vents_in_use = 0
    self.last_waiting = 0

    self.occupied_minutes : Dict[str, float] = {t:0.0 for t in BED_TYPES}
    self.vent_in_use_minutes = 0.0
    self.peak_waiting = 0
~~~

</details>

**[MetricsCollector._overlap_minutes](../simulator/metrics/collector.py#L22)**

~~~python
MetricsCollector._overlap_minutes(self, a: datetime, b: datetime) -> float
~~~

Clip the interval to the collector window and clamp disjoint overlap to zero.

<details><summary>Follow the implementation</summary>

~~~python
def _overlap_minutes(self, a:datetime, b:datetime) -> float:
    lo = max(a, self.window_start)
    hi = min(b, self.window_end)
    return max((hi-lo).total_seconds()/60.0,0.0)
~~~

</details>

**[MetricsCollector.on_tick](../simulator/metrics/collector.py#L27)**

~~~python
MetricsCollector.on_tick(self, state: HospitalState) -> None
~~~

Integrate the previous counts over the elapsed overlap, then sample current occupancy, equipment and queue length.

<details><summary>Follow the implementation</summary>

~~~python
def on_tick(self, state:HospitalState) -> None:
    now = state.current_time
    if self._last_time is not None:
        dt = self._overlap_minutes(self._last_time,now)
        if dt>0:
            for t in BED_TYPES:
                self.occupied_minutes[t]+=self._last_occupied[t]*dt
            self.vent_in_use_minutes+=self._last_vents_in_use*dt

    self._last_time = now
    for t in BED_TYPES:
        self._last_occupied[t] = sum(
            1 for b in state.beds.values()
            if b.bed_type == t and b.status == "OCCUPIED"
        )
    self._last_vents_in_use = sum(
        1 for e in state.equipment.values()
        if e.type == "VENTILATOR" and e.status == "IN_USE"
    )
    self._last_waiting = len(state.waiting_queue)
    if self.window_start <= now <= self.window_end:
        self.peak_waiting = max(self.peak_waiting, self._last_waiting)
~~~

</details>

**[MetricsCollector.window_minutes](../simulator/metrics/collector.py#L51)**

~~~python
MetricsCollector.window_minutes(self) -> float
~~~

Convert the measurement window duration from seconds to minutes.

<details><summary>Follow the implementation</summary>

~~~python
@property
def window_minutes(self) -> float:
    return (self.window_end - self.window_start).total_seconds()/60.0
~~~

</details>

<a id="simulator-metrics-summary-py"></a>

## [simulator/metrics/summary.py](../simulator/metrics/summary.py)

Derives utilization and wait distributions, including elapsed waits for unfinished cases.

**[_pct](../simulator/metrics/summary.py#L8)**

~~~python
_pct(values, q)
~~~

Select the requested percentile of the ordered wait values.

Return expressions

~~~python
0.0
s[min(int(len(s) * q), len(s) - 1)]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def _pct(values, q):
    if not values:
        return 0.0
    s =sorted(values)
    return s[min(int(len(s)*q),len(s)-1)]
~~~

</details>

**[compute_metrics](../simulator/metrics/summary.py#L14)**

~~~python
compute_metrics(engine, collector: MetricsCollector, as_of=None) -> Dict
~~~

Gather observed and horizon-censored waits, normalize occupied minutes by capacity and summarize admissions and discharges.

<details><summary>Follow the implementation</summary>

~~~python
def compute_metrics(engine, collector: MetricsCollector, as_of=None) -> Dict:
    patients = list(engine.patients.values())
    waits = [p.wait_minutes for p in patients if p.wait_minutes is not None]
    window = collector.window_minutes or 1.0
    beds_by_type = {t: sum(1 for b in engine.state.beds.values()if b.bed_type==t) for t in BED_TYPES}
    total_beds = sum(beds_by_type.values())
    vents_total= sum(1 for e in engine.state.equipment.values() if e.type=="VENTILATOR")

    utilization = {
        t:round(collector.occupied_minutes[t] / (beds_by_type[t]*window),4)
        for t in BED_TYPES if beds_by_type[t]
    }
    overall_util = (sum(collector.occupied_minutes.values()) / (total_beds*window) if total_beds else 0.0)

    waits_by_acuity={}
    for a in range(1,6):
        w = [p.wait_minutes for p in patients if (p.admission_acuity or p.acuity) == a and p.wait_minutes is not None]
        waits_by_acuity[str(a)] = round(sum(w) / len(w), 2) if w else None

    # Patients never admitted would otherwise be silently dropped from the averages,
    # which lets a policy look good by leaving hard patients waiting. Count them as
    # having waited until the end of the run (a lower bound on their true wait).
    # `as_of` is the common evaluation end time. Pass it whenever policies are compared:
    # an episode can stop early (e.g. nothing was admitted, so no event is left), and
    # censoring at "the last event" would then flatter exactly the worst policies.
    now = as_of if as_of is not None else engine.state.current_time
    censored = [
        p.wait_minutes if p.wait_minutes is not None
        else max((now - p.arrival_time).total_seconds() / 60.0, 0.0)
        for p in patients if now is not None and p.arrival_time <= now
    ]

    discharged = sum(1 for p in patients if p.status =="DISCHARGED")

    discharged_in_window = sum(
        1 for p in patients if p.discharge_time is not None and collector.window_start <= p.discharge_time<=collector.window_end
    )
    window_days = window/(60*24)


    return {
        "patients_total": len(patients),
        "patients_admitted": engine.admitted_count,
        "patients_discharged": discharged,
        "patients_still_waiting": len(engine.state.waiting_queue),
        "avg_wait_min": round(sum(waits) / len(waits), 2) if waits else 0.0,
        "median_wait_min": round(statistics.median(waits), 2) if waits else 0.0,
        "avg_wait_incl_unadmitted_min": round(sum(censored) / len(censored), 2) if censored else 0.0,
        "p90_wait_incl_unadmitted_min": round(_pct(censored, 0.90), 2),
        "p90_wait_min": round(_pct(waits, 0.90), 2),
        "max_wait_min": round(max(waits), 2) if waits else 0.0,
        "avg_wait_by_acuity_min": waits_by_acuity,
        "pct_admitted_within_60min": round(
            sum(1 for w in waits if w <= 60) / len(waits), 4) if waits else 0.0,
        "icu_utilization": utilization.get("ICU"),
        "step_down_utilization": utilization.get("STEP_DOWN"),
        "ward_utilization": utilization.get("WARD"),
        "overall_bed_utilization": round(overall_util, 4),
        "ventilator_utilization": round(
            collector.vent_in_use_minutes / (vents_total * window), 4) if vents_total else None,
        "bed_turnover_per_bed_per_day": round(discharged_in_window / total_beds / window_days, 4)
            if total_beds and window_days else 0.0,
        "peak_waiting_queue": collector.peak_waiting,
        "constraint_violations": audit_violations(engine),
        "measurement_window_hours": round(window / 60, 1),
    }
~~~

</details>

<a id="simulator-patients---init---py"></a>

## [simulator/patients/__init__.py](../simulator/patients/__init__.py)

Package initializer. Empty package marker.

<a id="simulator-patients-patient-py"></a>

## [simulator/patients/patient.py](../simulator/patients/patient.py)

Carries intake attributes, realized occupancy duration and lifecycle timestamps.

### [Patient](../simulator/patients/patient.py#L6)

Fields and defaults

~~~python
patient_id: str
age_group: str
acuity: int
specialty: str
predicted_los: float       
isolation_required: bool
ventilator_required: bool
arrival_time: datetime
status: str = "WAITING"
bed_id: Optional[str] = None
equipment_id: Optional[str] = None
admission_time: Optional[datetime] = None
discharge_time : Optional[datetime] = None
admission_acuity: Optional[int] = None
~~~

**[Patient.wait_minutes](../simulator/patients/patient.py#L25)**

~~~python
Patient.wait_minutes(self) -> Optional[float]
~~~

Return admission minus arrival in minutes, or None while the patient still waits.

<details><summary>Follow the implementation</summary>

~~~python
@property
def wait_minutes(self) -> Optional[float]:
    if self.admission_time is None:
        return None
    return (self.admission_time- self.arrival_time).total_seconds()/ 60.0
~~~

</details>

**[Patient.from_csv_row](../simulator/patients/patient.py#L31)**

~~~python
Patient.from_csv_row(cls, row: dict) -> 'Patient'
~~~

Cast acuity and duration, parse the timestamp and YES flags and construct a waiting patient.

<details><summary>Follow the implementation</summary>

~~~python
@classmethod
def from_csv_row(cls, row: dict) -> "Patient":
    return cls(
    patient_id=row["patient_id"],
    age_group=row["age_group"],
    acuity=int(row["acuity"]),
    specialty=row["specialty"],
    predicted_los=float(row["predicted_los"]),
    isolation_required=row["isolation_required"].strip().upper() == "YES",
    ventilator_required=row["ventilator_required"].strip().upper() == "YES",
    arrival_time=datetime.strptime(
        row["arrival_time"], "%Y-%m-%d %H:%M:%S"
    ),
)
~~~

</details>

<a id="simulator-patients-streams-py"></a>

## [simulator/patients/streams.py](../simulator/patients/streams.py)

Produces reproducible independent patient streams and samples episode loads.

<details><summary>Module constants and configured values</summary>

~~~python
GENERATOR_PATH = (Path(__file__).resolve().parents[2]
                  / "data" / "synthetic" / "generate_synthetic_data.py")
DEMO_DATASET_SEED = 42
LOS_TRAIN_SEED = 1001
LOS_TEST_SEED = 2002
RESERVED_SEEDS = frozenset({DEMO_DATASET_SEED, LOS_TRAIN_SEED, LOS_TEST_SEED})
TRAIN_SEEDS = range(10_000, 10_500)     # 500 distinct training streams
VAL_SEEDS = range(80_000, 80_020)       # 20 validation streams (checkpoint / config selection)
VAL_CONFIRM_SEEDS = range(81_000, 81_020)  # 20 confirmation streams (never used for selection)
EVAL_SEEDS = range(90_000, 90_050)      # 50 held-out evaluation streams (final claim only)
STREAM_START = datetime(2026, 1, 1, 8, 0, 0)
_MAX_RATE_PER_HOUR = 3.0                # above every scenario rate in the generator
MODES = ("normal", "moderate_surge", "severe_surge")
~~~

</details>

**[_load_generator](../simulator/patients/streams.py#L46)**

~~~python
_load_generator()
~~~

Load the shared synthetic generator module by path before seeding it for the requested stream.

Return expressions

~~~python
module
~~~

<details><summary>Follow the implementation</summary>

~~~python
def _load_generator():
    spec = importlib.util.spec_from_file_location("caregrid_generator", GENERATOR_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)        # note: this seeds `random` with 42
    return module
~~~

</details>

**[generate_stream](../simulator/patients/streams.py#L53)**

~~~python
generate_stream(seed: int, days: float=30.0, mode: str='normal') -> List[Patient]
~~~

Patients arriving during the first `days` days of a fresh hospital timeline.
Same (seed, days, mode) always gives the same stream.

<details><summary>Follow the implementation</summary>

~~~python
def generate_stream(seed: int, days: float = 30.0, mode: str = "normal") -> List[Patient]:
    """Patients arriving during the first `days` days of a fresh hospital timeline.
    Same (seed, days, mode) always gives the same stream."""
    if mode not in MODES:
        raise ValueError(f"Unknown mode '{mode}'. Choose from {MODES}")
    if days <= 0:
        raise ValueError("days must be positive")
    gen = _load_generator()
    random.seed(seed)                      # re-seed AFTER import (import sets 42)
    n = int(days * 24 * _MAX_RATE_PER_HOUR) + 50
    rows = gen.generate_patients(num_patients=n, mode=mode, start_time=STREAM_START)
    patients = [Patient.from_csv_row(r) for r in rows]
    horizon = STREAM_START.timestamp() + days * 86400
    return [p for p in patients if p.arrival_time.timestamp() <= horizon]
~~~

</details>

### [StreamSampler](../simulator/patients/streams.py#L69)

Callable for CareGridHospitalEnv(patient_source=...): every reset() draws a
new stream, reproducibly from the env's own seeded random generator.

**[StreamSampler.__init__](../simulator/patients/streams.py#L73)**

~~~python
StreamSampler.__init__(self, seeds: Sequence[int]=TRAIN_SEEDS, days: float=30.0, mode: str='normal')
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self, seeds: Sequence[int] = TRAIN_SEEDS, days: float = 30.0,
             mode: str = "normal"):
    seeds = list(seeds)
    if not seeds:
        raise ValueError("seeds must not be empty")
    clash = RESERVED_SEEDS.intersection(seeds)
    if clash:
        raise ValueError(f"Seeds {sorted(clash)} are reserved for the demo dataset / LOS model")
    self.seeds, self.days, self.mode = seeds, days, mode
    self.last_seed: Optional[int] = None
~~~

</details>

**[StreamSampler.__call__](../simulator/patients/streams.py#L84)**

~~~python
StreamSampler.__call__(self, rng: np.random.Generator) -> List[Patient]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def __call__(self, rng: np.random.Generator) -> List[Patient]:
    self.last_seed = int(self.seeds[int(rng.integers(len(self.seeds)))])
    return generate_stream(self.last_seed, self.days, self.mode)
~~~

</details>

### [MixedStreamSampler](../simulator/patients/streams.py#L89)

Like StreamSampler, but every reset() also draws the SCENARIO at random, e.g.
70% normal / 30% moderate_surge, so one agent sees both quiet and busy hospitals.

**[MixedStreamSampler.__init__](../simulator/patients/streams.py#L93)**

~~~python
MixedStreamSampler.__init__(self, mode_weights: dict, seeds: Sequence[int]=TRAIN_SEEDS, days: float=30.0)
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self, mode_weights: dict, seeds: Sequence[int] = TRAIN_SEEDS,
             days: float = 30.0):
    if not mode_weights:
        raise ValueError("mode_weights must not be empty")
    bad = [m for m in mode_weights if m not in MODES]
    if bad:
        raise ValueError(f"Unknown modes {bad}. Choose from {MODES}")
    if any(w <= 0 for w in mode_weights.values()):
        raise ValueError("mode weights must be positive")
    seeds = list(seeds)
    if not seeds:
        raise ValueError("seeds must not be empty")
    clash = RESERVED_SEEDS.intersection(seeds)
    if clash:
        raise ValueError(f"Seeds {sorted(clash)} are reserved for the demo dataset / LOS model")
    total = float(sum(mode_weights.values()))
    self.modes = list(mode_weights)
    self.probs = np.array([mode_weights[m] / total for m in self.modes])
    self.seeds, self.days = seeds, days
    self.last_mode: Optional[str] = None
    self.last_seed: Optional[int] = None
~~~

</details>

**[MixedStreamSampler.__call__](../simulator/patients/streams.py#L115)**

~~~python
MixedStreamSampler.__call__(self, rng: np.random.Generator) -> List[Patient]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def __call__(self, rng: np.random.Generator) -> List[Patient]:
    self.last_mode = str(self.modes[int(rng.choice(len(self.modes), p=self.probs))])
    self.last_seed = int(self.seeds[int(rng.integers(len(self.seeds)))])
    return generate_stream(self.last_seed, self.days, self.last_mode)
~~~

</details>

<a id="ml-los---init---py"></a>

## [ml/los/__init__.py](../ml/los/__init__.py)

Package initializer. Its declarations and exports appear below.

~~~python
DEFAULT_LOS_DAYS = 3.0


class LOSModelError(RuntimeError):
    """The trained LOS model could not be initialized."""
~~~

### [LOSModelError](../ml/los/__init__.py#L4)

The trained LOS model could not be initialized.

<a id="ml-los-data-py"></a>

## [ml/los/data.py](../ml/los/data.py)

Separates synthetic LOS labels from intake records and isolates evaluation data.

<details><summary>Module constants and configured values</summary>

~~~python
REPO_ROOT = Path(__file__).resolve().parents[2]
GENERATOR_PATH = REPO_ROOT / "data" / "synthetic" / "generate_synthetic_data.py"
TARGET = "los_days"
TRAIN_SEED = 1001
TEST_SEED = 2002
~~~

</details>

**[_load_generator](../ml/los/data.py#L19)**

~~~python
_load_generator()
~~~

Load the shared synthetic generator module by path before seeding it for the requested stream.

Return expressions

~~~python
module
~~~

<details><summary>Follow the implementation</summary>

~~~python
def _load_generator():
    spec = importlib.util.spec_from_file_location("caregrid_generator", GENERATOR_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)      # note: this seeds `random` with 42
    return module
~~~

</details>

**[generate_frame](../ml/los/data.py#L26)**

~~~python
generate_frame(n: int, seed: int, mode: str='normal') -> Tuple[pd.DataFrame, pd.Series]
~~~

Returns (X, y) for n freshly generated synthetic patients.

<details><summary>Follow the implementation</summary>

~~~python
def generate_frame(n: int, seed: int, mode: str = "normal") -> Tuple[pd.DataFrame, pd.Series]:
    """Returns (X, y) for n freshly generated synthetic patients."""
    gen = _load_generator()
    random.seed(seed)                    # re-seed AFTER import (import sets 42)
    rows = gen.generate_patients(num_patients=n, mode=mode,
                                 start_time=datetime(2026, 1, 1, 8, 0, 0))
    X = to_frame(rows)
    y = pd.Series([float(r["predicted_los"]) for r in rows], name=TARGET)
    return X, y
~~~

</details>

**[load_simulation_patients](../ml/los/data.py#L37)**

~~~python
load_simulation_patients(data_dir: str='data/synthetic', filename: str='patients.csv') -> Tuple[pd.DataFrame, pd.Series]
~~~

The patients the simulator actually runs: used ONLY for evaluation.

<details><summary>Follow the implementation</summary>

~~~python
def load_simulation_patients(data_dir: str = "data/synthetic",
                             filename: str = "patients.csv") -> Tuple[pd.DataFrame, pd.Series]:
    """The patients the simulator actually runs: used ONLY for evaluation."""
    df = pd.read_csv(REPO_ROOT / data_dir / filename)
    X = to_frame(df.to_dict("records"))
    y = df["predicted_los"].astype(float).rename(TARGET)
    return X, y
~~~

</details>

<a id="ml-los-evaluate-py"></a>

## [ml/los/evaluate.py](../ml/los/evaluate.py)

Scores predictions and compares performance against reference methods.

**[_scores](../ml/los/evaluate.py#L11)**

~~~python
_scores(y_true, y_pred) -> Dict[str, float]
~~~

Compute MAE, square root of mean squared error, and R-squared, rounded to four decimals.

<details><summary>Follow the implementation</summary>

~~~python
def _scores(y_true, y_pred) -> Dict[str, float]:
    return {
        "mae_days": round(float(mean_absolute_error(y_true, y_pred)), 4),
        "rmse_days": round(float(np.sqrt(mean_squared_error(y_true, y_pred))), 4),
        "r2": round(float(r2_score(y_true, y_pred)), 4),
    }
~~~

</details>

**[evaluate](../ml/los/evaluate.py#L19)**

~~~python
evaluate(model, X: pd.DataFrame, y: pd.Series, X_train: pd.DataFrame, y_train: pd.Series) -> Dict
~~~

Clip predictions, compare against global and acuity means from training, then report group errors and average signed bias.

<details><summary>Follow the implementation</summary>

~~~python
def evaluate(model, X: pd.DataFrame, y: pd.Series, X_train: pd.DataFrame,
             y_train: pd.Series) -> Dict:
    pred = np.clip(model.predict(X), LOS_MIN_DAYS, LOS_MAX_DAYS)

    global_mean = np.full(len(y), y_train.mean())
    acuity_means = y_train.groupby(X_train["acuity"]).mean()
    acuity_pred = X["acuity"].map(acuity_means).fillna(y_train.mean()).to_numpy()

    by_acuity = {}
    for a in sorted(X["acuity"].unique()):
        m = (X["acuity"] == a).to_numpy()
        by_acuity[str(int(a))] = {
            "n": int(m.sum()),
            "mae_days": round(float(mean_absolute_error(y[m], pred[m])), 4),
            "mean_actual": round(float(y[m].mean()), 3),
            "mean_predicted": round(float(pred[m].mean()), 3),
        }

    return {
        "n": int(len(y)),
        "random_forest": _scores(y, pred),
        "baseline_global_mean": _scores(y, global_mean),
        "baseline_acuity_mean": _scores(y, acuity_pred),
        "by_acuity": by_acuity,
        "mean_error_bias_days": round(float((pred - y).mean()), 4),
    }
~~~

</details>

<a id="ml-los-features-py"></a>

## [ml/los/features.py](../ml/los/features.py)

Builds the identical ordered five-column frame from mappings or patient objects.

<details><summary>Module constants and configured values</summary>

~~~python
CATEGORICAL = ["age_group", "specialty"]
NUMERIC = ["acuity"]
BINARY = ["isolation_required", "ventilator_required"]
FEATURES: List[str] = CATEGORICAL + NUMERIC + BINARY
LOS_MIN_DAYS = 1.0
LOS_MAX_DAYS = 10.0
~~~

</details>

**[_as_bool](../ml/los/features.py#L15)**

~~~python
_as_bool(value: Any) -> int
~~~

Accepts bool, 0/1, or the CSV strings 'YES'/'NO'.

<details><summary>Follow the implementation</summary>

~~~python
def _as_bool(value: Any) -> int:
    """Accepts bool, 0/1, or the CSV strings 'YES'/'NO'."""
    if isinstance(value, str):
        return 1 if value.strip().upper() in ("YES", "Y", "TRUE", "1") else 0
    return int(bool(value))
~~~

</details>

**[_get](../ml/los/features.py#L22)**

~~~python
_get(record: Any, name: str) -> Any
~~~

Read a named attribute from either a dictionary-like intake record or an object.

<details><summary>Follow the implementation</summary>

~~~python
def _get(record: Any, name: str) -> Any:
    if isinstance(record, Mapping):
        return record[name]
    return getattr(record, name)
~~~

</details>

**[to_frame](../ml/los/features.py#L28)**

~~~python
to_frame(records: Iterable[Any]) -> pd.DataFrame
~~~

Builds the model input frame from simulator Patient objects OR dicts
(CSV rows / API payloads). Same code path for training and inference, so
the two cannot drift apart.

<details><summary>Follow the implementation</summary>

~~~python
def to_frame(records: Iterable[Any]) -> pd.DataFrame:
    """Builds the model input frame from simulator Patient objects OR dicts
    (CSV rows / API payloads). Same code path for training and inference, so
    the two cannot drift apart."""
    rows = []
    for r in records:
        rows.append({
            "age_group": str(_get(r, "age_group")),
            "specialty": str(_get(r, "specialty")),
            "acuity": int(_get(r, "acuity")),
            "isolation_required": _as_bool(_get(r, "isolation_required")),
            "ventilator_required": _as_bool(_get(r, "ventilator_required")),
        })
    return pd.DataFrame(rows, columns=FEATURES)
~~~

</details>

<a id="ml-los-model-py"></a>

## [ml/los/model.py](../ml/los/model.py)

Constructs the preprocessing and Random Forest pipeline.

**[build_pipeline](../ml/los/model.py#L9)**

~~~python
build_pipeline(n_estimators: int=200, min_samples_leaf: int=20, max_depth=None, random_state: int=42) -> Pipeline
~~~

One-hot encode categories and pass through numeric features before fitting the forest.

<details><summary>Follow the implementation</summary>

~~~python
def build_pipeline(n_estimators: int = 200, min_samples_leaf: int = 20,
                   max_depth=None, random_state: int = 42) -> Pipeline:
    pre = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
        ("num", "passthrough", NUMERIC + BINARY),
    ])
    rf = RandomForestRegressor(
        n_estimators=n_estimators,
        min_samples_leaf=min_samples_leaf,
        max_depth=max_depth,
        random_state=random_state,
        n_jobs=-1,
    )
    return Pipeline([("prep", pre), ("rf", rf)])
~~~

</details>

<a id="ml-los-predictor-py"></a>

## [ml/los/predictor.py](../ml/los/predictor.py)

Validates, caches and serves trained LOS estimates and defines degraded-mode behavior.

<details><summary>Module constants and configured values</summary>

~~~python
DEFAULT_MODEL = Path(__file__).parent / "models" / "los_rf_v1.joblib"
logger = logging.getLogger(__name__)
_load_lock = Lock()
~~~

</details>

### [LOSPredictor](../ml/los/predictor.py#L25)

**[LOSPredictor.__init__](../ml/los/predictor.py#L26)**

~~~python
LOSPredictor.__init__(self, pipeline, metadata: Optional[Dict]=None)
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self, pipeline, metadata: Optional[Dict] = None):
    self._pipeline = pipeline
    self.metadata = metadata or {}
~~~

</details>

**[LOSPredictor.load](../ml/los/predictor.py#L31)**

~~~python
LOSPredictor.load(cls, path: Optional[Path]=None) -> 'LOSPredictor'
~~~

Validate sidecar metadata, deserialize the pipeline, verify fitted schema and hyperparameters, then probe one example.

<details><summary>Follow the implementation</summary>

~~~python
@classmethod
def load(cls, path: Optional[Path] = None) -> "LOSPredictor":
    path = Path(path) if path else DEFAULT_MODEL
    if not path.is_file():
        raise FileNotFoundError(
            f"LOS model not found at {path}. Restore the bundled artifact or "
            "train a local model with python -m ml.los.train"
        )
    try:
        meta_path = path.with_suffix(".metadata.json")
        metadata = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
        if not isinstance(metadata, dict) or metadata.get("features", FEATURES) != FEATURES:
            raise ValueError("metadata does not match the LOS feature schema")
        if not isinstance(metadata.get("model_name", "los_rf"), str):
            raise ValueError("metadata model_name must be a string")
        if metadata.get("sklearn_version", sklearn.__version__) != sklearn.__version__:
            raise ValueError(
                f"metadata requires scikit-learn {metadata['sklearn_version']}; "
                f"installed version is {sklearn.__version__}"
            )
        # Load only trusted artifacts. Joblib uses pickle.
        with warnings.catch_warnings():
            warnings.simplefilter("error", InconsistentVersionWarning)
            pipeline = joblib.load(path)
        check_is_fitted(pipeline)
        if list(pipeline.feature_names_in_) != FEATURES:
            raise ValueError("trained model does not match the LOS feature schema")
        params = pipeline.get_params()
        if any(params.get(f"rf__{name}") != value
               for name, value in metadata.get("hyperparameters", {}).items()):
            raise ValueError("trained model does not match the metadata hyperparameters")
        predictor = cls(pipeline, metadata)
        predictor.predict({
            "age_group": "36-50",
            "specialty": "General",
            "acuity": 3,
            "isolation_required": False,
            "ventilator_required": False,
        })
    except Exception as exc:
        raise LOSModelError(f"Unable to load LOS model at {path}: {exc}") from exc
    return predictor
~~~

</details>

**[LOSPredictor.model_name](../ml/los/predictor.py#L74)**

~~~python
LOSPredictor.model_name(self) -> str
~~~

<details><summary>Follow the implementation</summary>

~~~python
@property
def model_name(self) -> str:
    return self.metadata.get("model_name", "los_rf")
~~~

</details>

**[LOSPredictor.predict_many](../ml/los/predictor.py#L77)**

~~~python
LOSPredictor.predict_many(self, patients: Iterable[Any]) -> List[float]
~~~

Build the five-column batch, predict, reject nonfinite outputs, clip and round the day estimates.

<details><summary>Follow the implementation</summary>

~~~python
def predict_many(self, patients: Iterable[Any]) -> List[float]:
    patients = list(patients)
    if not patients:
        return []
    raw = self._pipeline.predict(to_frame(patients))
    if not np.isfinite(raw).all():
        raise ValueError("trained model returned a non-finite LOS estimate")
    return [round(float(v), 2) for v in np.clip(raw, LOS_MIN_DAYS, LOS_MAX_DAYS)]
~~~

</details>

**[LOSPredictor.predict](../ml/los/predictor.py#L86)**

~~~python
LOSPredictor.predict(self, patient: Any) -> float
~~~

<details><summary>Follow the implementation</summary>

~~~python
def predict(self, patient: Any) -> float:
    return self.predict_many([patient])[0]
~~~

</details>

### [LOSModelStatus](../ml/los/predictor.py#L91)

Fields and defaults

~~~python
status: str
model_name: str | None = None
reason: str | None = None
~~~

**[_load_serving_model](../ml/los/predictor.py#L98)**

~~~python
_load_serving_model(path: Path) -> tuple[LOSPredictor | None, LOSModelStatus]
~~~

Attempt a strict load, classify missing and incompatible artifacts separately, and cache model and status together.

<details><summary>Follow the implementation</summary>

~~~python
@lru_cache(maxsize=1)
def _load_serving_model(path: Path) -> tuple[LOSPredictor | None, LOSModelStatus]:
    try:
        predictor = LOSPredictor.load(path)
    except FileNotFoundError as exc:
        reason = "artifact_missing"
        logger.warning("LOS fallback active: %s", exc)
    except LOSModelError as exc:
        reason = "artifact_invalid_or_incompatible"
        logger.warning("LOS fallback active: %s", exc)
    else:
        return predictor, LOSModelStatus("trained", model_name=predictor.model_name)
    return None, LOSModelStatus("fallback", reason=reason)
~~~

</details>

**[get_los_model_status](../ml/los/predictor.py#L112)**

~~~python
get_los_model_status() -> LOSModelStatus
~~~

Read the cached load status under the shared initialization lock.

<details><summary>Follow the implementation</summary>

~~~python
def get_los_model_status() -> LOSModelStatus:
    with _load_lock:
        return _load_serving_model(DEFAULT_MODEL)[1]
~~~

</details>

**[get_los_predictor](../ml/los/predictor.py#L117)**

~~~python
get_los_predictor() -> LOSPredictor
~~~

Return the cached fitted model or raise LOSModelError with the fallback reason.

<details><summary>Follow the implementation</summary>

~~~python
def get_los_predictor() -> LOSPredictor:
    with _load_lock:
        predictor, status = _load_serving_model(DEFAULT_MODEL)
    if predictor is None:
        raise LOSModelError(f"Trained LOS model unavailable ({status.reason})")
    return predictor
~~~

</details>

### [FallbackLOSPredictor](../ml/los/predictor.py#L125)

Fixed LOS feature for simulations that can continue in degraded mode.

**[FallbackLOSPredictor.predict](../ml/los/predictor.py#L128)**

~~~python
FallbackLOSPredictor.predict(self, patient: Any) -> float
~~~

<details><summary>Follow the implementation</summary>

~~~python
def predict(self, patient: Any) -> float:
    return DEFAULT_LOS_DAYS
~~~

</details>

**[FallbackLOSPredictor.predict_many](../ml/los/predictor.py#L131)**

~~~python
FallbackLOSPredictor.predict_many(self, patients: Iterable[Any]) -> List[float]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def predict_many(self, patients: Iterable[Any]) -> List[float]:
    return [DEFAULT_LOS_DAYS for _ in patients]
~~~

</details>

<a id="ml-los-train-py"></a>

## [ml/los/train.py](../ml/los/train.py)

Tunes the leaf size, fits the final forest and records versioned evaluation evidence.

<details><summary>Module constants and configured values</summary>

~~~python
MODELS_DIR = Path(__file__).parent / "models"
~~~

</details>

**[noise_floor_mae](../ml/los/train.py#L23)**

~~~python
noise_floor_mae(X: pd.DataFrame, y: pd.Series) -> float
~~~

Approximate best-possible MAE on this synthetic data. The generator's LOS
depends only on acuity, age 65+ and ventilator need plus random noise, so the
mean LOS within those groups is the ideal predictor; its MAE is the floor.

<details><summary>Follow the implementation</summary>

~~~python
def noise_floor_mae(X: pd.DataFrame, y: pd.Series) -> float:
    """Approximate best-possible MAE on this synthetic data. The generator's LOS
    depends only on acuity, age 65+ and ventilator need plus random noise, so the
    mean LOS within those groups is the ideal predictor; its MAE is the floor."""
    keys = [X["acuity"], (X["age_group"] == "65+").astype(int), X["ventilator_required"]]
    ideal = y.groupby(keys).transform("mean")
    return round(float(mean_absolute_error(y, ideal)), 4)
~~~

</details>

**[main](../ml/los/train.py#L32)**

~~~python
main()
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def main():
    ap = argparse.ArgumentParser(description="Train the CareGrid LOS model")
    ap.add_argument("--n-train", type=int, default=20000)
    ap.add_argument("--n-test", type=int, default=5000)
    ap.add_argument("--version", default="v1")
    ap.add_argument("--no-grid", action="store_true", help="skip CV tuning, use min_samples_leaf=20")
    args = ap.parse_args()

    print(f"Generating data (train={args.n_train}, test={args.n_test}) ...")
    X_tr, y_tr = generate_frame(args.n_train, TRAIN_SEED)
    X_te, y_te = generate_frame(args.n_test, TEST_SEED)
    X_sim, y_sim = load_simulation_patients()

    best_leaf, cv_table = 20, None
    if not args.no_grid:
        print("Tuning min_samples_leaf with 5-fold CV (MAE) ...")
        grid = GridSearchCV(build_pipeline(n_estimators=100),
                            {"rf__min_samples_leaf": [1, 5, 20, 50, 100]},
                            scoring="neg_mean_absolute_error", cv=5, n_jobs=1)
        grid.fit(X_tr, y_tr)
        best_leaf = int(grid.best_params_["rf__min_samples_leaf"])
        cv_table = {str(p["rf__min_samples_leaf"]): round(float(-s), 4)
                    for p, s in zip(grid.cv_results_["params"], grid.cv_results_["mean_test_score"])}
        print(f"  CV MAE by min_samples_leaf: {cv_table} -> best {best_leaf}")

    model = build_pipeline(n_estimators=200, min_samples_leaf=best_leaf)
    model.fit(X_tr, y_tr)

    metrics = {
        "holdout_synthetic": evaluate(model, X_te, y_te, X_tr, y_tr),
        "simulation_patients": evaluate(model, X_sim, y_sim, X_tr, y_tr),
        "noise_floor_mae_days": noise_floor_mae(X_te, y_te),
    }

    name = f"los_rf_{args.version}"
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODELS_DIR / f"{name}.joblib", compress=3)
    meta = {
        "model_name": name,
        "algorithm": "RandomForestRegressor (sklearn Pipeline with one-hot encoding)",
        "target": "los_days (true LOS from the synthetic generator)",
        "features": FEATURES,
        "hyperparameters": {"n_estimators": 200, "min_samples_leaf": best_leaf},
        "cv_mae_by_min_samples_leaf": cv_table,
        "n_train": args.n_train, "n_test": args.n_test,
        "train_seed": TRAIN_SEED, "test_seed": TEST_SEED,
        "trained_at": datetime.now().isoformat(timespec="seconds"),
        "sklearn_version": sklearn.__version__,
        "numpy_version": np.__version__,
        "metrics": metrics,
    }
    (MODELS_DIR / f"{name}.metadata.json").write_text(json.dumps(meta, indent=2))

    h = metrics["holdout_synthetic"]
    print(f"\nHoldout MAE (days):  RF {h['random_forest']['mae_days']} | "
          f"acuity-mean {h['baseline_acuity_mean']['mae_days']} | "
          f"global-mean {h['baseline_global_mean']['mae_days']} | "
          f"noise floor ~{metrics['noise_floor_mae_days']}")
    print(f"Holdout R2:          RF {h['random_forest']['r2']}")
    s = metrics["simulation_patients"]
    print(f"patients.csv MAE:    RF {s['random_forest']['mae_days']} (n={s['n']})")
    print(f"Saved: {MODELS_DIR / (name + '.joblib')}")
~~~

</details>

<a id="rl-environment---init---py"></a>

## [rl/environment/__init__.py](../rl/environment/__init__.py)

Package initializer. Empty package marker.

<a id="rl-environment-hospital-env-py"></a>

## [rl/environment/hospital_env.py](../rl/environment/hospital_env.py)

Exposes simulator decisions as Gymnasium transitions.

<details><summary>Module constants and configured values</summary>

~~~python
BED_ACTIONS = ("ICU", "STEP_DOWN", "WARD")
WAIT_ACTION = 3
OBSERVATION_FEATURES = (
    "acuity",                      # acuity / 5
    "age_65_plus",
    "isolation_required",
    "ventilator_required",
    "los_estimate",                # LOS model estimate / 10 (never the true stay)
    "icu_beds_available",          # available / total, per tier
    "step_down_beds_available",
    "ward_beds_available",
    "ventilators_available",
    "waiting_queue_size",          # log1p(waiting) / log1p(200), capped at 1
    "icu_isolation_beds_available",        # available / total isolation-capable, per tier
    "step_down_isolation_beds_available",
    "ward_isolation_beds_available",
    "critical_share_of_queue",     # waiting patients with acuity >= 4 / waiting patients
)
N_OBSERVATIONS = len(OBSERVATION_FEATURES)
OBSERVATION_FEATURES_V2 = OBSERVATION_FEATURES + (
    "wait_so_far",                 # min(wait_days / 7.0, 1.0)
    "time_of_day_sin",             # (sin(2*pi*hour/24) + 1) / 2
    "time_of_day_cos",             # (cos(2*pi*hour/24) + 1) / 2
)
N_OBSERVATIONS_V2 = len(OBSERVATION_FEATURES_V2)
QUEUE_LOG_CAP = 200
REWARD_MODES = ("legacy", "queue_cost")
~~~

</details>

### [CareGridHospitalEnv](../rl/environment/hospital_env.py#L69)

Event-driven, single-agent allocation environment over a synthetic episode.

Fields and defaults

~~~python
metadata = {"render_modes": ["human"]}
~~~

**[CareGridHospitalEnv.__init__](../rl/environment/hospital_env.py#L81)**

~~~python
CareGridHospitalEnv.__init__(self, data_dir: Optional[str | Path]=None, patient_file: str='patients.csv', max_episode_days: float=30.0, los_predictor: Optional[Any]=None, render_mode: Optional[str]=None, wait_penalty: float=0.05, invalid_action_penalty: float=1.0, admission_reward: float=1.0, patient_source: Optional[Callable[[np.random.Generator], list]]=None, reward_mode: str='legacy', acuity_weights: Optional[dict]=None, reward_scale: float=10.0, observation_version: int=1, isolation_overflow: bool=False, shortage_scenario: Optional[str]=None) -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def __init__(
    self,
    data_dir: Optional[str | Path] = None,
    patient_file: str = "patients.csv",
    max_episode_days: float = 30.0,
    los_predictor: Optional[Any] = None,
    render_mode: Optional[str] = None,
    wait_penalty: float = 0.05,
    invalid_action_penalty: float = 1.0,
    admission_reward: float = 1.0,
    patient_source: Optional[Callable[[np.random.Generator], list]] = None,
    reward_mode: str = "legacy",
    acuity_weights: Optional[dict] = None,
    reward_scale: float = 10.0,
    observation_version: int = 1,
    isolation_overflow: bool = False,
    shortage_scenario: Optional[str] = None,
) -> None:
    super().__init__()
    project_root = Path(__file__).resolve().parents[2]
    self.data_dir = Path(data_dir) if data_dir else project_root / "data" / "synthetic"
    self.patient_file = patient_file
    self.max_episode_days = float(max_episode_days)
    if self.max_episode_days <= 0:
        raise ValueError("max_episode_days must be positive")
    self.los_predictor = los_predictor
    self.render_mode = render_mode
    self.wait_penalty = float(wait_penalty)
    self.invalid_action_penalty = float(invalid_action_penalty)
    self.admission_reward = float(admission_reward)
    self.patient_source = patient_source
    if reward_mode not in REWARD_MODES:
        raise ValueError(f"reward_mode must be one of {REWARD_MODES}, got {reward_mode!r}")
    if reward_scale <= 0:
        raise ValueError("reward_scale must be positive")
    self.reward_mode = reward_mode
    self.acuity_weights = validate_weights(acuity_weights)
    self.reward_scale = float(reward_scale)
    self._tracker = QueueCostTracker(self.acuity_weights)
    self._user_tick: Optional[Callable] = None
    if observation_version not in (1, 2):
        raise ValueError(f"observation_version must be 1 or 2, got {observation_version!r}")
    self.observation_version = int(observation_version)
    self.isolation_overflow = bool(isolation_overflow)
    self.shortage_scenario = shortage_scenario
    n_obs = N_OBSERVATIONS if self.observation_version == 1 else N_OBSERVATIONS_V2
    self.action_space = spaces.Discrete(4)
    self.observation_space = spaces.Box(
        low=0.0, high=1.0, shape=(n_obs,), dtype=np.float32)
    self.state: Optional[HospitalState] = None
    self.engine: Optional[SimulationEngine] = None
    self._patients: dict[str, Patient] = {}
    self._los_estimates: dict[str, float] = {}
    self._start_time: Optional[datetime] = None
    self._end_time: Optional[datetime] = None
    self._current_patient_id: Optional[str] = None
    self._done = False
    self._decision_count = 0
    self._last_info: dict[str, Any] = {}
~~~

</details>

**[CareGridHospitalEnv.current_patient](../rl/environment/hospital_env.py#L142)**

~~~python
CareGridHospitalEnv.current_patient(self) -> Optional[Patient]
~~~

The patient the agent is currently deciding for (None between episodes).

<details><summary>Follow the implementation</summary>

~~~python
@property
def current_patient(self) -> Optional[Patient]:
    """The patient the agent is currently deciding for (None between episodes)."""
    if self._current_patient_id is None:
        return None
    return self._patients.get(self._current_patient_id)
~~~

</details>

**[CareGridHospitalEnv._on_tick](../rl/environment/hospital_env.py#L148)**

~~~python
CareGridHospitalEnv._on_tick(self, state: HospitalState) -> None
~~~

Engine hook: charge the queue cost, then forward to the caller's own hook
(e.g. a MetricsCollector given through reset(options={'on_tick': ...})).

<details><summary>Follow the implementation</summary>

~~~python
def _on_tick(self, state: HospitalState) -> None:
    """Engine hook: charge the queue cost, then forward to the caller's own hook
    (e.g. a MetricsCollector given through reset(options={'on_tick': ...}))."""
    if self.reward_mode == "queue_cost":
        self._tracker.update(state, self._patients)
    if self._user_tick is not None:
        self._user_tick(state)
~~~

</details>

**[CareGridHospitalEnv.valid_actions](../rl/environment/hospital_env.py#L156)**

~~~python
CareGridHospitalEnv.valid_actions(self) -> np.ndarray
~~~

Boolean mask over the 4 actions for the CURRENT patient: True where the hard
rules (tier for the acuity, isolation bed, ventilator, bed free) allow it.
WAIT is always valid. Use it to mask Q-values when acting (never to train).

<details><summary>Follow the implementation</summary>

~~~python
def valid_actions(self) -> np.ndarray:
    """Boolean mask over the 4 actions for the CURRENT patient: True where the hard
    rules (tier for the acuity, isolation bed, ventilator, bed free) allow it.
    WAIT is always valid. Use it to mask Q-values when acting (never to train)."""
    mask = np.zeros(4, dtype=bool)
    mask[WAIT_ACTION] = True
    patient = self.current_patient
    if patient is None or self.state is None:
        return mask
    for index, bed_type in enumerate(BED_ACTIONS):
        orig_acuity = patient.acuity
        try:
            if (
                self.isolation_overflow
                and patient.acuity in (1, 2)
                and patient.isolation_required
                and bed_type == "STEP_DOWN"
            ):
                ward_iso = [b for b in self.state.beds_by_type("WARD") if b.isolation_capable]
                ward_free = sum(b.status == "AVAILABLE" for b in ward_iso)
                if ward_free == 0:
                    patient.acuity = 3
            decision, _ = allocation_for_bed_type(patient, self.state, bed_type)
            mask[index] = decision is not None
        finally:
            patient.acuity = orig_acuity
    return mask
~~~

</details>

**[CareGridHospitalEnv._ensure_predictor](../rl/environment/hospital_env.py#L184)**

~~~python
CareGridHospitalEnv._ensure_predictor(self) -> Any
~~~

Load the trained LOS predictor on first use or reuse the injected predictor.

<details><summary>Follow the implementation</summary>

~~~python
def _ensure_predictor(self) -> Any:
    if self.los_predictor is None:
        self.los_predictor = LOSPredictor.load()
    return self.los_predictor
~~~

</details>

**[CareGridHospitalEnv._estimate_los](../rl/environment/hospital_env.py#L189)**

~~~python
CareGridHospitalEnv._estimate_los(self, patients: list) -> dict[str, float]
~~~

One batched LOS-model call per episode instead of one per step (a single
call costs ~10 ms, a batch ~0.06 ms per patient). The estimate depends only on
attributes known at arrival, so it can be computed up front without leaking
anything about the future or the true stay.

<details><summary>Follow the implementation</summary>

~~~python
def _estimate_los(self, patients: list) -> dict[str, float]:
    """One batched LOS-model call per episode instead of one per step (a single
    call costs ~10 ms, a batch ~0.06 ms per patient). The estimate depends only on
    attributes known at arrival, so it can be computed up front without leaking
    anything about the future or the true stay."""
    predictor = self._ensure_predictor()
    if hasattr(predictor, "predict_many"):
        values = predictor.predict_many(patients)
    else:
        values = [predictor.predict(p) for p in patients]
    return {p.patient_id: float(v) for p, v in zip(patients, values)}
~~~

</details>

**[CareGridHospitalEnv.reset](../rl/environment/hospital_env.py#L201)**

~~~python
CareGridHospitalEnv.reset(self, *, seed: Optional[int]=None, options: Optional[dict]=None)
~~~

Choose starting inventory and stream, apply shortage, batch-estimate LOS, initialize external decisions and advance to the first patient.

Return expressions

~~~python
(self._observation(), self._info())
~~~

<details><summary>Follow the implementation</summary>

~~~python
def reset(self, *, seed: Optional[int] = None, options: Optional[dict] = None):
    super().reset(seed=seed)
    # Seed is accepted for Gymnasium reproducibility. The supplied patient
    # arrival file is fixed; stochastic extensions should use self.np_random.
    self.state = (options or {}).get("initial_state") or load_hospital_state(str(self.data_dir), start_empty=True)
    shortage = (options or {}).get("shortage_scenario") or self.shortage_scenario
    if shortage:
        from simulator.hospital.scenarios import apply_shortage
        apply_shortage(self.state, shortage, seed=seed or 0)
    if options and options.get("patients") is not None:
        loaded_patients = deepcopy(list(options["patients"]))
    elif self.patient_source is not None:
        loaded_patients = list(self.patient_source(self.np_random))
    else:
        loaded_patients = load_patients(str(self.data_dir), self.patient_file)
    if not loaded_patients:
        raise ValueError("The episode has no patients (empty file, stream or options)")
    self._patients = {patient.patient_id: patient for patient in loaded_patients}
    self._los_estimates = self._estimate_los(loaded_patients)
    self.engine = SimulationEngine(self.state, list(self._patients.values()), seed=seed or 0,
                                   deterioration=(options or {}).get("deterioration", False))
    self._user_tick = (options or {}).get("on_tick")
    self._tracker.reset()
    self.engine.enable_external_decisions(on_tick=self._on_tick)
    self.engine.seed_arrivals()
    self._start_time = min(p.arrival_time for p in self._patients.values())
    self._end_time = self._start_time + timedelta(days=self.max_episode_days)
    self._current_patient_id = None
    self._done = False
    self._decision_count = 0
    self._last_info = {}
    self._advance_to_decision()
    return self._observation(), self._info()
~~~

</details>

**[CareGridHospitalEnv.step](../rl/environment/hospital_env.py#L235)**

~~~python
CareGridHospitalEnv.step(self, action: int)
~~~

Check the pending patient, admit or defer the requested action, advance time, settle the reward and expose termination and diagnostics.

Return expressions

~~~python
(self._observation(), 0.0, True, False, self._info())
(self._observation(), float(reward), terminated, truncated, self._info())
~~~

<details><summary>Follow the implementation</summary>

~~~python
def step(self, action: int):
    if self._done or self.engine is None or self.state is None:
        raise RuntimeError("Episode is finished. Call reset() before step().")
    if self._current_patient_id is None:
        self._finish_episode(truncated=False)
        return self._observation(), 0.0, True, False, self._info()

    patient = self._patients[self._current_patient_id]
    reward = 0.0
    action = int(action)
    admitted = False
    invalid_reason = None
    allocation = None

    if action == WAIT_ACTION:
        self.engine.defer_pending_patient()
        reward -= self.wait_penalty
    elif action not in (0, 1, 2):
        invalid_reason = "action_out_of_range"
        self.engine.defer_pending_patient()
        reward -= self.invalid_action_penalty
    else:
        requested_type = BED_ACTIONS[action]
        allocation, invalid_reason = self._allocation_for(patient, requested_type)
        if allocation is None:
            # Hard constraint: no unsafe allocation occurs. Invalid choice is
            # treated as wait, so the episode always makes progress.
            self.engine.defer_pending_patient()
            reward -= self.invalid_action_penalty
        else:
            orig_acuity = patient.acuity
            try:
                if (
                    self.isolation_overflow
                    and patient.acuity in (1, 2)
                    and patient.isolation_required
                    and requested_type == "STEP_DOWN"
                ):
                    patient.acuity = 3
                self.engine.admit_pending_patient(allocation)
            finally:
                patient.acuity = orig_acuity
            admitted = True
            reward += self.admission_reward
            # Small preference for avoiding unnecessary waits while keeping
            # the reward scale interpretable for later DQN experiments.
            if patient.arrival_time and self.state.current_time:
                elapsed_days = max(0.0, (self.state.current_time - patient.arrival_time).total_seconds() / 86400)
                reward -= min(elapsed_days, 10.0) * self.wait_penalty

    self._decision_count += 1
    self._last_info = {
        "patient_id": patient.patient_id,
        "action": action,
        "requested_bed_type": BED_ACTIONS[action] if action in (0, 1, 2) else "WAIT" if action == WAIT_ACTION else "INVALID",
        "admitted": admitted,
        "invalid_reason": invalid_reason,
        "allocation": ({"bed_id": allocation.bed_id, "equipment_id": allocation.equipment_id} if allocation else None),
        "decision_count": self._decision_count,
    }
    self._advance_to_decision()
    if self.reward_mode == "queue_cost":
        if self._done:
            self._tracker.close(self._end_time)
        cost = self._tracker.pop()
        reward = -cost / self.reward_scale
        if invalid_reason is not None:
            reward -= self.invalid_action_penalty
        self._last_info["queue_cost"] = cost
    terminated = self._done and not self._last_info.get("time_limit_reached", False)
    truncated = self._done and self._last_info.get("time_limit_reached", False)
    return self._observation(), float(reward), terminated, truncated, self._info()
~~~

</details>

**[CareGridHospitalEnv._allocation_for](../rl/environment/hospital_env.py#L308)**

~~~python
CareGridHospitalEnv._allocation_for(self, patient: Patient, bed_type: str)
~~~

Use the simulator's shared feasibility rules for an agent action.

Return expressions

~~~python
allocation_for_bed_type(patient, self.state, bed_type)
~~~

<details><summary>Follow the implementation</summary>

~~~python
def _allocation_for(self, patient: Patient, bed_type: str):
    """Use the simulator's shared feasibility rules for an agent action."""
    assert self.state is not None
    orig_acuity = patient.acuity
    try:
        if (
            self.isolation_overflow
            and patient.acuity in (1, 2)
            and patient.isolation_required
            and bed_type == "STEP_DOWN"
        ):
            ward_iso = [b for b in self.state.beds_by_type("WARD") if b.isolation_capable]
            ward_free = sum(b.status == "AVAILABLE" for b in ward_iso)
            if ward_free == 0:
                patient.acuity = 3
        return allocation_for_bed_type(patient, self.state, bed_type)
    finally:
        patient.acuity = orig_acuity
~~~

</details>

**[CareGridHospitalEnv._advance_to_decision](../rl/environment/hospital_env.py#L327)**

~~~python
CareGridHospitalEnv._advance_to_decision(self) -> None
~~~

Advance the event engine until another patient is actionable or the episode ends.

<details><summary>Follow the implementation</summary>

~~~python
def _advance_to_decision(self) -> None:
    assert self.engine is not None and self.state is not None and self._end_time is not None
    patient_id = self.engine.advance_to_decision(max_time=self._end_time)
    if patient_id is None:
        time_limit = not self.engine.queue.is_empty() and self.engine.queue.peek().timestamp > self._end_time
        self._finish_episode(truncated=time_limit)
        self._current_patient_id = None
    else:
        self._current_patient_id = patient_id
~~~

</details>

**[CareGridHospitalEnv._finish_episode](../rl/environment/hospital_env.py#L337)**

~~~python
CareGridHospitalEnv._finish_episode(self, truncated: bool) -> None
~~~

Set completion state and remember whether the horizon truncated the episode.

<details><summary>Follow the implementation</summary>

~~~python
def _finish_episode(self, truncated: bool) -> None:
    self._done = True
    self._last_info["time_limit_reached"] = bool(truncated)
    self._last_info["episode_summary"] = {
        "admitted": self.engine.admitted_count if self.engine else 0,
        "discharged": self.engine.discharged_count if self.engine else 0,
        "waiting": len(self.state.waiting_queue) if self.state else 0,
        "decisions": self._decision_count,
    }
~~~

</details>

**[CareGridHospitalEnv._observation](../rl/environment/hospital_env.py#L347)**

~~~python
CareGridHospitalEnv._observation(self) -> np.ndarray
~~~

Fetch the current patient's cached estimate and supply the patient map, clock and state to the shared encoder.

<details><summary>Follow the implementation</summary>

~~~python
def _observation(self) -> np.ndarray:
    assert self.state is not None
    patient = self._patients.get(self._current_patient_id) if self._current_patient_id else None
    if patient is None:
        # Terminal observation is all zeros; no hidden patient target is exposed.
        n_obs = N_OBSERVATIONS if self.observation_version == 1 else N_OBSERVATIONS_V2
        return np.zeros(n_obs, dtype=np.float32)
    predicted_los = self._los_estimates[patient.patient_id]
    return build_observation(
        patient=patient,
        state=self.state,
        los_estimate=predicted_los,
        now=self.state.current_time,
        version=self.observation_version,
        patients_by_id=self._patients,
    )
~~~

</details>

**[CareGridHospitalEnv._info](../rl/environment/hospital_env.py#L364)**

~~~python
CareGridHospitalEnv._info(self) -> dict[str, Any]
~~~

Expose decision diagnostics and the next valid-action mask.

<details><summary>Follow the implementation</summary>

~~~python
def _info(self) -> dict[str, Any]:
    info = dict(self._last_info)
    if self.state is not None:
        info["simulation_time"] = self.state.current_time.isoformat() if self.state.current_time else None
        info["waiting_count"] = len(self.state.waiting_queue)
        info["admitted_count"] = self.engine.admitted_count if self.engine else 0
    # which actions are valid for the NEXT decision (used for masked Bellman targets)
    info["next_valid_actions"] = self.valid_actions().tolist()
    return info
~~~

</details>

**[CareGridHospitalEnv.render](../rl/environment/hospital_env.py#L374)**

~~~python
CareGridHospitalEnv.render(self)
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def render(self):
    if self.render_mode == "human" and self.state is not None:
        print(self.state.snapshot())
~~~

</details>

**[CareGridHospitalEnv.close](../rl/environment/hospital_env.py#L378)**

~~~python
CareGridHospitalEnv.close(self)
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def close(self):
    self._done = True
~~~

</details>

<a id="rl-environment-observation-py"></a>

## [rl/environment/observation.py](../rl/environment/observation.py)

Encodes patient, inventory, queue and clock using the serving/training contract.

<details><summary>Module constants and configured values</summary>

~~~python
BED_ACTIONS = ("ICU", "STEP_DOWN", "WARD")
QUEUE_LOG_CAP = 200
N_OBSERVATIONS = 14   # obs v1
N_OBSERVATIONS_V2 = 17  # obs v2 (adds wait_so_far, tod_sin, tod_cos)
~~~

</details>

**[build_observation](../rl/environment/observation.py#L27)**

~~~python
build_observation(patient: Optional[Patient], state: HospitalState, los_estimate: float, now: Optional[datetime], version: int=2, patients_by_id: Optional[dict]=None) -> np.ndarray
~~~

Build the RL observation vector for *patient* given *state*.

<details><summary>Follow the implementation</summary>

~~~python
def build_observation(
    patient: Optional[Patient],
    state: HospitalState,
    los_estimate: float,
    now: Optional[datetime],
    version: int = 2,
    patients_by_id: Optional[dict] = None,
) -> np.ndarray:
    """Build the RL observation vector for *patient* given *state*.

    Parameters
    ----------
    patient:
        The patient currently awaiting an allocation decision. If None, a
        zero vector is returned (terminal observation).
    state:
        Live hospital state (beds, equipment, waiting_queue, current_time).
    los_estimate:
        Pre-computed LOS prediction for this patient (days).
    now:
        Wall-clock time for time-of-day features.  Falls back to
        ``state.current_time`` when None.
    version:
        Observation version: 1 (14 features) or 2 (17 features).
    patients_by_id:
        Mapping patient_id → Patient used to compute critical_share_of_queue.
        May be None; if so, the queue-critical feature is 0.
    """
    if version not in (1, 2):
        raise ValueError(f"version must be 1 or 2, got {version!r}")

    n_obs = N_OBSERVATIONS if version == 1 else N_OBSERVATIONS_V2

    if patient is None:
        return np.zeros(n_obs, dtype=np.float32)

    effective_now = now or state.current_time

    values = [
        patient.acuity / 5.0,
        1.0 if patient.age_group in ("65+", "65_PLUS", "SENIOR", "ELDERLY") else 0.0,
        float(patient.isolation_required),
        float(patient.ventilator_required),
        min(max(float(los_estimate), 1.0), 10.0) / 10.0,
    ]

    # Bed availability per tier
    for bed_type in BED_ACTIONS:
        beds = state.beds_by_type(bed_type)
        available = sum(b.status == "AVAILABLE" for b in beds)
        values.append(available / len(beds) if beds else 0.0)

    # Ventilator availability
    vents = [e for e in state.equipment.values() if e.type == "VENTILATOR"]
    available_vents = sum(e.status == "AVAILABLE" for e in vents)
    values.append(available_vents / len(vents) if vents else 0.0)

    # Queue size (log-normalised)
    values.append(
        min(float(np.log1p(len(state.waiting_queue))) / np.log1p(QUEUE_LOG_CAP), 1.0)
    )

    # Isolation-capable bed availability per tier
    for bed_type in BED_ACTIONS:
        iso_beds = [b for b in state.beds_by_type(bed_type) if b.isolation_capable]
        free = sum(b.status == "AVAILABLE" for b in iso_beds)
        values.append(free / len(iso_beds) if iso_beds else 0.0)

    # Critical share of queue (acuity >= 4)
    waiting = state.waiting_queue
    if waiting and patients_by_id:
        critical = sum(
            patients_by_id[pid].acuity >= 4
            for pid in waiting
            if pid in patients_by_id
        )
        values.append(critical / len(waiting))
    else:
        values.append(0.0)

    # v2 extra features
    if version == 2:
        # wait_so_far: how long has this patient been waiting? (normalised to 7 days)
        if patient.arrival_time and effective_now:
            elapsed_days = max(
                0.0,
                (effective_now - patient.arrival_time).total_seconds() / 86400.0,
            )
            wait_val = min(elapsed_days / 7.0, 1.0)
        else:
            wait_val = 0.0

        # time_of_day (sin / cos encoding, shifted to [0, 1])
        if effective_now:
            hour = effective_now.hour + effective_now.minute / 60.0
            tod_sin = (np.sin(2.0 * np.pi * hour / 24.0) + 1.0) / 2.0
            tod_cos = (np.cos(2.0 * np.pi * hour / 24.0) + 1.0) / 2.0
        else:
            tod_sin, tod_cos = 0.5, 0.5

        values.extend([float(wait_val), float(tod_sin), float(tod_cos)])

    return np.asarray(values, dtype=np.float32)
~~~

</details>

<a id="rl-environment-rewards-py"></a>

## [rl/environment/rewards.py](../rl/environment/rewards.py)

Accumulates the time integral of acuity-weighted waiting.

<details><summary>Module constants and configured values</summary>

~~~python
DEFAULT_ACUITY_WEIGHTS: Dict[int, float] = {1: 1.0, 2: 1.0, 3: 2.0, 4: 4.0, 5: 8.0}
~~~

</details>

**[validate_weights](../rl/environment/rewards.py#L24)**

~~~python
validate_weights(weights: Optional[Mapping[int, float]]) -> Dict[int, float]
~~~

Returns a clean copy of the weights (default table when None).

<details><summary>Follow the implementation</summary>

~~~python
def validate_weights(weights: Optional[Mapping[int, float]]) -> Dict[int, float]:
    """Returns a clean copy of the weights (default table when None)."""
    if weights is None:
        return dict(DEFAULT_ACUITY_WEIGHTS)
    clean = {int(k): float(v) for k, v in weights.items()}
    missing = [a for a in range(1, 6) if a not in clean]
    if missing:
        raise ValueError(f"acuity_weights must define acuity levels 1-5 (missing {missing})")
    if any(v <= 0 for v in clean.values()):
        raise ValueError("acuity_weights must all be positive")
    return clean
~~~

</details>

### [QueueCostTracker](../rl/environment/rewards.py#L37)

**[QueueCostTracker.__init__](../rl/environment/rewards.py#L38)**

~~~python
QueueCostTracker.__init__(self, weights: Mapping[int, float])
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self, weights: Mapping[int, float]):
    self.weights = validate_weights(weights)
    self.reset()
~~~

</details>

**[QueueCostTracker.reset](../rl/environment/rewards.py#L42)**

~~~python
QueueCostTracker.reset(self) -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def reset(self) -> None:
    self._last_time: Optional[datetime] = None
    self._weighted_queue = 0.0
    self._accrued = 0.0
~~~

</details>

**[QueueCostTracker.update](../rl/environment/rewards.py#L47)**

~~~python
QueueCostTracker.update(self, state, patients) -> None
~~~

Call after every engine event / decision with the current state.

<details><summary>Follow the implementation</summary>

~~~python
def update(self, state, patients) -> None:
    """Call after every engine event / decision with the current state."""
    now = state.current_time
    if now is None:
        return
    if self._last_time is not None and now > self._last_time:
        days = (now - self._last_time).total_seconds() / 86400.0
        self._accrued += days * self._weighted_queue
    self._last_time = now
    self._weighted_queue = sum(
        self.weights[patients[pid].acuity] for pid in state.waiting_queue)
~~~

</details>

**[QueueCostTracker.close](../rl/environment/rewards.py#L59)**

~~~python
QueueCostTracker.close(self, end_time: datetime) -> None
~~~

Charge the still-waiting patients until the common horizon end, so every
policy is costed to the same instant (also when the event queue ran dry).

<details><summary>Follow the implementation</summary>

~~~python
def close(self, end_time: datetime) -> None:
    """Charge the still-waiting patients until the common horizon end, so every
    policy is costed to the same instant (also when the event queue ran dry)."""
    if self._last_time is not None and end_time > self._last_time:
        days = (end_time - self._last_time).total_seconds() / 86400.0
        self._accrued += days * self._weighted_queue
        self._last_time = end_time
~~~

</details>

**[QueueCostTracker.pop](../rl/environment/rewards.py#L67)**

~~~python
QueueCostTracker.pop(self) -> float
~~~

Cost accrued since the previous pop (in weighted patient-days).

<details><summary>Follow the implementation</summary>

~~~python
def pop(self) -> float:
    """Cost accrued since the previous pop (in weighted patient-days)."""
    value, self._accrued = self._accrued, 0.0
    return value
~~~

</details>

<a id="rl-agents---init---py"></a>

## [rl/agents/__init__.py](../rl/agents/__init__.py)

Package initializer. Empty package marker.

<a id="rl-agents-double-dqn-py"></a>

## [rl/agents/double_dqn.py](../rl/agents/double_dqn.py)

Separates next-action selection and target valuation during replay updates.

### [DoubleDQN](../rl/agents/double_dqn.py#L24)

Stable-Baselines3 DQN overriding train() for Double Q-learning.

**[DoubleDQN.__init__](../rl/agents/double_dqn.py#L30)**

~~~python
DoubleDQN.__init__(self, policy, env, masked_targets: bool=True, **kwargs)
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self, policy, env, masked_targets: bool = True, **kwargs):
    if masked_targets:
        kwargs.setdefault("replay_buffer_class", MaskedReplayBuffer)
    self.masked_targets = masked_targets
    super().__init__(policy, env, **kwargs)
~~~

</details>

**[DoubleDQN.train](../rl/agents/double_dqn.py#L36)**

~~~python
DoubleDQN.train(self, gradient_steps: int, batch_size: int=100) -> None
~~~

Choose the feasible next action online, gather its target-network value, then optimize current-action Q by smooth L1 loss.

<details><summary>Follow the implementation</summary>

~~~python
def train(self, gradient_steps: int, batch_size: int = 100) -> None:
    # Switch to train mode (affects batch norm / dropout)
    self.policy.set_training_mode(True)
    # Update learning rate according to schedule
    self._update_learning_rate(self.policy.optimizer)

    losses = []
    for _ in range(gradient_steps):
        # Sample replay buffer
        replay_data = self.replay_buffer.sample(batch_size, env=self._vec_normalize_env)
        discounts = replay_data.discounts if replay_data.discounts is not None else self.gamma

        with th.no_grad():
            # 1. Action selection using the ONLINE network (q_net)
            next_q_online = self.policy.q_net(replay_data.next_observations)
            if hasattr(replay_data, "next_valid") and self.masked_targets:
                # Mask invalid actions with -inf so argmax only picks valid ones
                masked_online = next_q_online.masked_fill(~replay_data.next_valid, float("-inf"))
                # If all actions were invalid (should never happen), fall back to unmasked
                fallback = next_q_online.argmax(dim=1, keepdim=True)
                best_actions = masked_online.argmax(dim=1, keepdim=True)
                has_finite = th.isfinite(th.gather(masked_online, dim=1, index=best_actions))
                next_actions = th.where(has_finite, best_actions, fallback)
            else:
                next_actions = next_q_online.argmax(dim=1, keepdim=True)

            # 2. Action evaluation using the TARGET network (q_net_target)
            next_q_target = self.policy.q_net_target(replay_data.next_observations)
            next_q_values = th.gather(next_q_target, dim=1, index=next_actions)

            # 1-step TD target
            target_q_values = replay_data.rewards + (1 - replay_data.dones) * discounts * next_q_values

        # Get current Q-values estimates
        current_q_values = self.policy.q_net(replay_data.observations)

        # Retrieve the q-values for the actions from the replay buffer
        current_q_values = th.gather(current_q_values, dim=1, index=replay_data.actions.long())

        # Compute Huber loss (less sensitive to outliers)
        loss = F.smooth_l1_loss(current_q_values, target_q_values)
        losses.append(loss.item())

        # Optimize the policy
        self.policy.optimizer.zero_grad()
        loss.backward()
        # Clip gradient norm
        th.nn.utils.clip_grad_norm_(self.policy.parameters(), self.max_grad_norm)
        self.policy.optimizer.step()

    # Increase update counter
    self._n_updates += gradient_steps

    self.logger.record("train/n_updates", self._n_updates, exclude="tensorboard")
    self.logger.record("train/loss", np.mean(losses))
~~~

</details>

<a id="rl-agents-masked-dqn-py"></a>

## [rl/agents/masked_dqn.py](../rl/agents/masked_dqn.py)

Stores next-action feasibility and restricts the target-network maximum.

<details><summary>Module constants and configured values</summary>

~~~python
N_ACTIONS = 4
~~~

</details>

**[masked_next_values](../rl/agents/masked_dqn.py#L30)**

~~~python
masked_next_values(next_q: th.Tensor, next_valid: th.Tensor) -> th.Tensor
~~~

max over valid actions of next_q, shape (batch, 1). Invalid entries become -inf;
a row with no valid action (cannot happen: WAIT is always valid) falls back to the
unmasked max instead of -inf.

<details><summary>Follow the implementation</summary>

~~~python
def masked_next_values(next_q: th.Tensor, next_valid: th.Tensor) -> th.Tensor:
    """max over valid actions of next_q, shape (batch, 1). Invalid entries become -inf;
    a row with no valid action (cannot happen: WAIT is always valid) falls back to the
    unmasked max instead of -inf."""
    masked = next_q.masked_fill(~next_valid, float("-inf"))
    best = masked.max(dim=1).values
    fallback = next_q.max(dim=1).values
    best = th.where(th.isfinite(best), best, fallback)
    return best.reshape(-1, 1)
~~~

</details>

### [MaskedSamples](../rl/agents/masked_dqn.py#L41)

Fields and defaults

~~~python
observations: th.Tensor
actions: th.Tensor
next_observations: th.Tensor
dones: th.Tensor
rewards: th.Tensor
discounts: Optional[th.Tensor]
next_valid: th.Tensor
~~~

### [MaskedReplayBuffer](../rl/agents/masked_dqn.py#L51)

ReplayBuffer that also remembers the valid-action mask of each next state.

**[MaskedReplayBuffer.__init__](../rl/agents/masked_dqn.py#L54)**

~~~python
MaskedReplayBuffer.__init__(self, buffer_size, observation_space, action_space, device='auto', n_envs=1, optimize_memory_usage=False, handle_timeout_termination=True)
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self, buffer_size, observation_space, action_space, device="auto", n_envs=1,
             optimize_memory_usage=False, handle_timeout_termination=True):
    if n_envs != 1:
        raise ValueError("MaskedReplayBuffer supports a single environment")
    super().__init__(buffer_size, observation_space, action_space, device=device, n_envs=n_envs,
                     optimize_memory_usage=False, handle_timeout_termination=handle_timeout_termination)
    self.next_valid = np.ones((self.buffer_size, N_ACTIONS), dtype=bool)
~~~

</details>

**[MaskedReplayBuffer.add](../rl/agents/masked_dqn.py#L62)**

~~~python
MaskedReplayBuffer.add(self, obs, next_obs, action, reward, done, infos) -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def add(self, obs, next_obs, action, reward, done, infos) -> None:
    mask = infos[0].get("next_valid_actions")
    self.next_valid[self.pos] = np.ones(N_ACTIONS, dtype=bool) if mask is None else np.asarray(mask, dtype=bool)
    super().add(obs, next_obs, action, reward, done, infos)   # advances self.pos
~~~

</details>

**[MaskedReplayBuffer._get_samples](../rl/agents/masked_dqn.py#L67)**

~~~python
MaskedReplayBuffer._get_samples(self, batch_inds: np.ndarray, env: Any=None) -> MaskedSamples
~~~

Attach the stored next-state feasibility masks to the sampled SB3 transitions.

<details><summary>Follow the implementation</summary>

~~~python
def _get_samples(self, batch_inds: np.ndarray, env: Any = None) -> MaskedSamples:
    base = super()._get_samples(batch_inds, env)
    return MaskedSamples(*base, next_valid=th.as_tensor(self.next_valid[batch_inds], device=self.device))
~~~

</details>

### [MaskedDQN](../rl/agents/masked_dqn.py#L72)

stable-baselines3 DQN whose Bellman target maxes over valid next actions only.

**[MaskedDQN.__init__](../rl/agents/masked_dqn.py#L75)**

~~~python
MaskedDQN.__init__(self, policy, env, **kwargs)
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self, policy, env, **kwargs):
    kwargs.setdefault("replay_buffer_class", MaskedReplayBuffer)
    super().__init__(policy, env, **kwargs)
~~~

</details>

**[MaskedDQN.train](../rl/agents/masked_dqn.py#L79)**

~~~python
MaskedDQN.train(self, gradient_steps: int, batch_size: int=100) -> None
~~~

Sample masked replay, compute the feasible target-network maximum, gather chosen-action Q and take a clipped smooth-L1 optimization step.

<details><summary>Follow the implementation</summary>

~~~python
def train(self, gradient_steps: int, batch_size: int = 100) -> None:
    # Identical to stable-baselines3 DQN.train, except for the masked maximum below.
    self.policy.set_training_mode(True)
    self._update_learning_rate(self.policy.optimizer)

    losses = []
    for _ in range(gradient_steps):
        replay_data = self.replay_buffer.sample(batch_size, env=self._vec_normalize_env)
        discounts = replay_data.discounts if replay_data.discounts is not None else self.gamma

        with th.no_grad():
            next_q_values = self.q_net_target(replay_data.next_observations)
            next_q_values = masked_next_values(next_q_values, replay_data.next_valid)
            target_q_values = replay_data.rewards + (1 - replay_data.dones) * discounts * next_q_values

        current_q_values = self.q_net(replay_data.observations)
        current_q_values = th.gather(current_q_values, dim=1, index=replay_data.actions.long())

        loss = F.smooth_l1_loss(current_q_values, target_q_values)
        losses.append(loss.item())

        self.policy.optimizer.zero_grad()
        loss.backward()
        th.nn.utils.clip_grad_norm_(self.policy.parameters(), self.max_grad_norm)
        self.policy.optimizer.step()

    self._n_updates += gradient_steps
    self.logger.record("train/n_updates", self._n_updates, exclude="tensorboard")
    self.logger.record("train/loss", np.mean(losses))
~~~

</details>

<a id="rl-agents-sb3-utils-py"></a>

## [rl/agents/sb3_utils.py](../rl/agents/sb3_utils.py)

Converts the SB3 network into a four-score callable for evaluation.

**[sb3_q_fn](../rl/agents/sb3_utils.py#L10)**

~~~python
sb3_q_fn(model) -> Callable[[np.ndarray], np.ndarray]
~~~

Returns obs -> array of the 4 action values, from a trained SB3 DQN model.
Pair with rl.evaluation.policies.masked_greedy_policy.

<details><summary>Follow the implementation</summary>

~~~python
def sb3_q_fn(model) -> Callable[[np.ndarray], np.ndarray]:
    """Returns obs -> array of the 4 action values, from a trained SB3 DQN model.
    Pair with rl.evaluation.policies.masked_greedy_policy."""
    import torch

    def q_fn(obs: np.ndarray) -> np.ndarray:
        with torch.no_grad():
            tensor, _ = model.policy.obs_to_tensor(np.asarray(obs, dtype=np.float32))
            return model.policy.q_net(tensor).cpu().numpy().reshape(-1)

    return q_fn
~~~

</details>

<a id="rl-training---init---py"></a>

## [rl/training/__init__.py](../rl/training/__init__.py)

Package initializer. Empty package marker.

<a id="rl-training-callbacks-py"></a>

## [rl/training/callbacks.py](../rl/training/callbacks.py)

Selects checkpoints by comparable validation wait and saves resume state.

<details><summary>Module constants and configured values</summary>

~~~python
TRACKED = (("acuity_weighted_avg_wait_min", "weighted_wait"),
           ("avg_wait_incl_unadmitted_min", "avg_wait"),
           ("critical_avg_wait_min", "critical_wait"),
           ("patients_still_waiting", "still_waiting"),
           ("icu_utilization", "icu_util"),
           ("invalid_actions", "invalid_actions"))
~~~

</details>

**[score_policy_on_validation](../rl/training/callbacks.py#L36)**

~~~python
score_policy_on_validation(policy: Policy, config: DQNConfig, predictor: Any, n_streams: int) -> Dict[str, Any]
~~~

{'val_score': float, mode: {metric: mean}} on the first n_streams validation streams.

<details><summary>Follow the implementation</summary>

~~~python
def score_policy_on_validation(policy: Policy, config: DQNConfig, predictor: Any,
                               n_streams: int) -> Dict[str, Any]:
    """{'val_score': float, mode: {metric: mean}} on the first n_streams validation streams."""
    seeds = list(VAL_SEEDS)[:n_streams]
    total_w = float(sum(config.mode_weights.values()))
    obs_ver = getattr(config, "observation_version", 1)
    out: Dict[str, Any] = {"val_score": 0.0}
    for mode, weight in config.mode_weights.items():
        res = evaluate_on_streams(policy, seeds=seeds, days=config.stream_days, mode=mode,
                                  drain_days=config.drain_days, los_predictor=predictor,
                                  observation_version=obs_ver)
        s = res["summary"]
        out[mode] = {short: s[key]["mean"] for key, short in TRACKED}
        out["val_score"] += (weight / total_w) * s["acuity_weighted_avg_wait_min"]["mean"]
    out["val_score"] = round(out["val_score"], 4)
    return out
~~~

</details>

### [ValidationCallback](../rl/training/callbacks.py#L54)

Fields and defaults

~~~python
resumed = False
_elapsed_before = 0.0
~~~

**[ValidationCallback.__init__](../rl/training/callbacks.py#L55)**

~~~python
ValidationCallback.__init__(self, config: DQNConfig, predictor: Any, run_dir: Path)
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self, config: DQNConfig, predictor: Any, run_dir: Path):
    super().__init__(verbose=0)
    self.config, self.predictor, self.run_dir = config, predictor, Path(run_dir)
    self.best_score = float("inf")
    self.best_step = 0
    if getattr(config, "burn_in", True):
        self.min_select_step = int(config.exploration_fraction * config.total_timesteps)
    else:
        self.min_select_step = 0
    self.history: List[dict] = []
    self._next_eval = config.val_every_steps
    self._log_path = self.run_dir / "val_log.csv"
    self._header_written = False
~~~

</details>

**[ValidationCallback._on_training_start](../rl/training/callbacks.py#L69)**

~~~python
ValidationCallback._on_training_start(self) -> None
~~~

Start the elapsed timer, create the run directory and prepare the log for a new or resumed run.

<details><summary>Follow the implementation</summary>

~~~python
def _on_training_start(self) -> None:
    import time
    self._t_start = time.time()
    self.run_dir.mkdir(parents=True, exist_ok=True)
    if self._log_path.exists() and not self.resumed:
        self._log_path.unlink()
~~~

</details>

**[ValidationCallback.save_resume_state](../rl/training/callbacks.py#L80)**

~~~python
ValidationCallback.save_resume_state(self, elapsed_seconds: float=0.0) -> None
~~~

Model + replay buffer first, then the small state file that marks them as complete.

<details><summary>Follow the implementation</summary>

~~~python
def save_resume_state(self, elapsed_seconds: float = 0.0) -> None:
    """Model + replay buffer first, then the small state file that marks them as complete."""
    self.model.save(self.run_dir / "resume.zip")
    self.model.save_replay_buffer(self.run_dir / "resume_buffer.pkl")
    state = {"num_timesteps": int(self.num_timesteps), "best_score": self.best_score,
             "best_step": self.best_step, "next_eval": self._next_eval,
             "elapsed_seconds": float(elapsed_seconds + self._elapsed())}
    tmp = self.run_dir / "resume_state.json.tmp"
    tmp.write_text(json.dumps(state))
    tmp.replace(self.run_dir / "resume_state.json")
~~~

</details>

**[ValidationCallback.restore](../rl/training/callbacks.py#L91)**

~~~python
ValidationCallback.restore(self, state: dict) -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def restore(self, state: dict) -> None:
    self.best_score = state["best_score"] if state["best_score"] is not None else float("inf")
    self.best_step = int(state["best_step"])
    self._next_eval = int(state["next_eval"])
    self._header_written = self._log_path.exists()
    self.resumed = True
    self._elapsed_before = float(state.get("elapsed_seconds", 0.0))
~~~

</details>

**[ValidationCallback._elapsed](../rl/training/callbacks.py#L101)**

~~~python
ValidationCallback._elapsed(self) -> float
~~~

<details><summary>Follow the implementation</summary>

~~~python
def _elapsed(self) -> float:
    import time
    return time.time() - getattr(self, "_t_start", time.time())
~~~

</details>

**[ValidationCallback.validate](../rl/training/callbacks.py#L105)**

~~~python
ValidationCallback.validate(self) -> Dict[str, Any]
~~~

Evaluate masked greedy play on the validation split, log performance and replace the best checkpoint when selection conditions hold.

<details><summary>Follow the implementation</summary>

~~~python
def validate(self) -> Dict[str, Any]:
    policy = masked_greedy_policy(sb3_q_fn(self.model))
    result = score_policy_on_validation(policy, self.config, self.predictor,
                                        self.config.val_streams_during_training)
    row = {"timesteps": int(self.num_timesteps), "val_score": result["val_score"],
           "epsilon": round(float(getattr(self.model, "exploration_rate", 0.0)), 4)}
    for mode in self.config.mode_weights:
        for _, short in TRACKED:
            row[f"{mode}_{short}"] = result[mode][short]
    with open(self._log_path, "a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(row))
        if not self._header_written:
            writer.writeheader()
            self._header_written = True
        writer.writerow(row)
    self.history.append(row)
    if self.num_timesteps >= self.min_select_step and result["val_score"] < self.best_score:
        self.best_score, self.best_step = result["val_score"], int(self.num_timesteps)
        self.model.save(self.run_dir / "best.zip")
    print(f"[validation] step {self.num_timesteps:>9,d}  val_score {result['val_score']:9.2f}  "
          f"(best {self.best_score:.2f} @ {self.best_step:,d})  eps {row['epsilon']:.3f}"
          f"{'' if self.num_timesteps >= self.min_select_step else '  [burn-in]'}", flush=True)
    return result
~~~

</details>

**[ValidationCallback._on_step](../rl/training/callbacks.py#L129)**

~~~python
ValidationCallback._on_step(self) -> bool
~~~

Check the timestep threshold and invoke validation and resume bookkeeping when due.

<details><summary>Follow the implementation</summary>

~~~python
def _on_step(self) -> bool:
    if self.num_timesteps >= self._next_eval:
        self.validate()
        self._next_eval += self.config.val_every_steps
        self.save_resume_state(self._elapsed_before)
    return True
~~~

</details>

<a id="rl-training-config-py"></a>

## [rl/training/config.py](../rl/training/config.py)

Defines experiment defaults, serializable run settings and a smoke configuration.

### [DQNConfig](../rl/training/config.py#L14)

Fields and defaults

~~~python
run_name: str = "dqn_v1_s0"
seed: int = 0
out_dir: str = "rl/agents/models"
total_timesteps: int = 1_000_000
net_arch: Tuple[int, ...] = (128, 128)
learning_rate: float = 3e-4
learning_rate_final: Optional[float] = None   # if set: linear decay learning_rate -> this value
buffer_size: int = 500_000
learning_starts: int = 10_000
batch_size: int = 128
tau: float = 1.0                       # hard target-network copy
target_update_interval: int = 2_000
train_freq: int = 4
gradient_steps: int = 1
gamma: float = 0.995
exploration_initial_eps: float = 1.0
exploration_final_eps: float = 0.05
exploration_fraction: float = 0.3
max_grad_norm: float = 10.0
masked_targets: bool = True           # MaskedDQN: Bellman max over valid next actions only
algorithm: str = "masked_dqn"         # "masked_dqn", "double_dqn", or "dqn"
burn_in: bool = True                  # If False, any checkpoint can become best.zip
observation_version: int = 1          # 1: 14 features, 2: 17 features (+wait +time_of_day)
heuristic_warmup_steps: int = 0       # Steps to pre-fill replay buffer with H3 transitions
mode_weights: Dict[str, float] = field(
    default_factory=lambda: {"normal": 0.7, "moderate_surge": 0.3})
stream_days: float = 30.0
drain_days: float = 7.0
reward_scale: float = 10.0
invalid_action_penalty: float = 0.1
acuity_weights: Dict[int, float] = field(default_factory=lambda: dict(DEFAULT_ACUITY_WEIGHTS))
val_every_steps: int = 50_000
val_streams_during_training: int = 10
final_val_streams: int = 20
~~~

**[DQNConfig.smoke](../rl/training/config.py#L57)**

~~~python
DQNConfig.smoke(cls, **overrides) -> 'DQNConfig'
~~~

Tiny configuration that exercises the whole pipeline in about a minute.

<details><summary>Follow the implementation</summary>

~~~python
@classmethod
def smoke(cls, **overrides) -> "DQNConfig":
    """Tiny configuration that exercises the whole pipeline in about a minute."""
    base = dict(run_name="smoke", total_timesteps=20_000, stream_days=5.0, drain_days=2.0,
                learning_starts=1_000, buffer_size=50_000, batch_size=64,
                target_update_interval=500, exploration_fraction=0.5,
                val_every_steps=5_000, val_streams_during_training=3, final_val_streams=3)
    base.update(overrides)
    return cls(**base)
~~~

</details>

**[DQNConfig.to_dict](../rl/training/config.py#L66)**

~~~python
DQNConfig.to_dict(self) -> dict
~~~

<details><summary>Follow the implementation</summary>

~~~python
def to_dict(self) -> dict:
    d = asdict(self)
    d["net_arch"] = list(self.net_arch)
    d["acuity_weights"] = {str(k): v for k, v in self.acuity_weights.items()}
    return d
~~~

</details>

<a id="rl-training-envs-py"></a>

## [rl/training/envs.py](../rl/training/envs.py)

Combines a fresh-stream sampler and the queue-cost environment under an SB3 Monitor.

**[make_training_env](../rl/training/envs.py#L15)**

~~~python
make_training_env(config: DQNConfig, predictor)
~~~

Combine the mixed training sampler, LOS predictor and reward parameters with an SB3 Monitor.

Return expressions

~~~python
Monitor(env)
~~~

<details><summary>Follow the implementation</summary>

~~~python
def make_training_env(config: DQNConfig, predictor):
    from stable_baselines3.common.monitor import Monitor
    env = CareGridHospitalEnv(
        los_predictor=predictor,
        max_episode_days=config.stream_days + config.drain_days,
        reward_mode="queue_cost",
        acuity_weights=config.acuity_weights,
        reward_scale=config.reward_scale,
        invalid_action_penalty=config.invalid_action_penalty,
        patient_source=MixedStreamSampler(config.mode_weights, TRAIN_SEEDS, config.stream_days),
        observation_version=getattr(config, "observation_version", 1),
    )
    return Monitor(env)
~~~

</details>

<a id="rl-training-plot-val-log-py"></a>

## [rl/training/plot_val_log.py](../rl/training/plot_val_log.py)

Turns the validation CSV into a checkpoint learning curve.

**[main](../rl/training/plot_val_log.py#L17)**

~~~python
main() -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def main() -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", required=True, help="comma-separated run names")
    ap.add_argument("--models-dir", default="rl/agents/models")
    ap.add_argument("--out", default="docs/results/dqn_v1_learning_curve.png")
    args = ap.parse_args()

    fig, ax = plt.subplots(figsize=(9, 5))
    baselines = {}
    for run in [r for r in args.runs.split(",") if r]:
        run_dir = Path(args.models_dir) / run
        rows = list(csv.DictReader(open(run_dir / "val_log.csv")))
        ax.plot([int(r["timesteps"]) for r in rows], [float(r["val_score"]) for r in rows],
                marker="o", markersize=3, label=run)
        meta_path = run_dir / "metadata.json"
        if meta_path.exists() and not baselines:
            baselines = {k: v["val_score"] for k, v in json.loads(meta_path.read_text())["baseline_validation"].items()}
    styles = {"b1_rule": ("tab:red", "B1 rule baseline"), "h1_lowest_tier": ("tab:green", "H1 heuristic"),
              "h3_combined": ("tab:olive", "H3 heuristic")}
    for key, (color, label) in styles.items():
        if key in baselines:
            ax.axhline(baselines[key], color=color, linestyle="--", linewidth=1.2, label=f"{label} ({baselines[key]:.0f})")
    ax.set_xlabel("training steps")
    ax.set_ylabel("validation score (weighted wait, min; lower = better)")
    ax.set_title("DQN validation score during training")
    ax.set_yscale("log")
    ax.grid(alpha=0.3, which="both")
    ax.legend(fontsize=8)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(args.out, dpi=130)
    print(f"Saved {args.out}")
~~~

</details>

<a id="rl-training-run-experiments-py"></a>

## [rl/training/run_experiments.py](../rl/training/run_experiments.py)

Declares factor changes, executes named runs and summarizes available metadata.

<details><summary>Module constants and configured values</summary>

~~~python
EXPERIMENTS: Dict[str, Dict[str, Any]] = {
    "x0_control": {
        "description": "Control: Masked DQN baseline (300k, 20 val streams, no burn-in)",
        "config": dict(
            algorithm="masked_dqn",
            total_timesteps=300_000,
            val_every_steps=25_000,
            val_streams_during_training=20,
            final_val_streams=20,
            burn_in=False,
        ),
    },
    "x1_double_dqn": {
        "description": "X1: Double DQN (online net action selection, target net evaluation)",
        "config": dict(
            algorithm="double_dqn",
            total_timesteps=300_000,
            val_every_steps=25_000,
            val_streams_during_training=20,
            final_val_streams=20,
            burn_in=False,
        ),
    },
    "x2a_lr_low": {
        "description": "X2a: Lower learning rate (1e-4 vs default 3e-4)",
        "config": dict(
            algorithm="masked_dqn",
            learning_rate=1e-4,
            total_timesteps=300_000,
            val_every_steps=25_000,
            val_streams_during_training=20,
            final_val_streams=20,
            burn_in=False,
        ),
    },
    "x2b_lr_high": {
        "description": "X2b: Higher learning rate (1e-3 vs default 3e-4)",
        "config": dict(
            algorithm="masked_dqn",
            learning_rate=1e-3,
            total_timesteps=300_000,
            val_every_steps=25_000,
            val_streams_during_training=20,
            final_val_streams=20,
            burn_in=False,
        ),
    },
    "x3_reward_scale": {
        "description": "X3: Reward scale 50.0 (variance reduction, scale 50 vs 10)",
        "config": dict(
            algorithm="masked_dqn",
            reward_scale=50.0,
            invalid_action_penalty=0.5,
            total_timesteps=300_000,
            val_every_steps=25_000,
            val_streams_during_training=20,
            final_val_streams=20,
            burn_in=False,
        ),
    },
    "x4_gamma": {
        "description": "X4: Discount factor gamma 0.99 (vs default 0.995)",
        "config": dict(
            algorithm="masked_dqn",
            gamma=0.99,
            total_timesteps=300_000,
            val_every_steps=25_000,
            val_streams_during_training=20,
            final_val_streams=20,
            burn_in=False,
        ),
    },
    "x5_heuristic_warmup": {
        "description": "X5: Heuristic replay seeding (50k H3 transitions pre-filled)",
        "config": dict(
            algorithm="masked_dqn",
            heuristic_warmup_steps=50_000,
            total_timesteps=300_000,
            val_every_steps=25_000,
            val_streams_during_training=20,
            final_val_streams=20,
            burn_in=False,
        ),
    },
    "x6_obs_v2": {
        "description": "X6: Observation v2 (17 features: +wait_so_far, +time_of_day_sin/cos)",
        "config": dict(
            algorithm="masked_dqn",
            observation_version=2,
            total_timesteps=300_000,
            val_every_steps=25_000,
            val_streams_during_training=20,
            final_val_streams=20,
            burn_in=False,
        ),
    },
    "x7_combo": {
        "description": "X7: Combined top winners (Double DQN + Obs v2 + Warmup + Reward scale 50)",
        "config": dict(
            algorithm="double_dqn",
            observation_version=2,
            reward_scale=50.0,
            invalid_action_penalty=0.5,
            heuristic_warmup_steps=25_000,
            total_timesteps=300_000,
            val_every_steps=25_000,
            val_streams_during_training=20,
            final_val_streams=20,
            burn_in=False,
        ),
    },
}
~~~

</details>

**[run_experiment](../rl/training/run_experiments.py#L136)**

~~~python
run_experiment(exp_name: str, smoke: bool=False, timesteps: int=None) -> dict
~~~

Resolve the factor configuration, apply optional timestep or smoke overrides and call the trainer.

<details><summary>Follow the implementation</summary>

~~~python
def run_experiment(exp_name: str, smoke: bool = False, timesteps: int = None) -> dict:
    if exp_name not in EXPERIMENTS:
        raise ValueError(f"Unknown experiment: {exp_name}. Available: {list(EXPERIMENTS.keys())}")

    info = EXPERIMENTS[exp_name]
    cfg_args = dict(info["config"])
    cfg_args["run_name"] = exp_name
    if timesteps is not None:
        cfg_args["total_timesteps"] = timesteps

    if smoke:
        cfg_args["total_timesteps"] = 2_000
        cfg_args["val_every_steps"] = 1_000
        cfg_args["val_streams_during_training"] = 2
        cfg_args["final_val_streams"] = 2

    config = DQNConfig(**cfg_args)
    print(f"\n{'='*70}\nStarting experiment: {exp_name}\nDescription: {info['description']}\n{'='*70}\n", flush=True)
    return train(config)
~~~

</details>

**[summarize_experiments](../rl/training/run_experiments.py#L157)**

~~~python
summarize_experiments(models_dir: str='rl/agents/models') -> None
~~~

Read the retained metadata, extract selected-checkpoint validation metrics and display the available factors in score order.

<details><summary>Follow the implementation</summary>

~~~python
def summarize_experiments(models_dir: str = "rl/agents/models") -> None:
    p = Path(models_dir)
    rows = []
    for exp_name in EXPERIMENTS:
        exp_dir = p / exp_name
        meta_file = exp_dir / "metadata.json"
        if not meta_file.exists():
            continue
        try:
            meta = json.loads(meta_file.read_text())
            val = meta.get("best_checkpoint_validation", {})
            val_score = val.get("val_score", float("nan"))
            norm = val.get("normal", {}).get("weighted_wait", float("nan"))
            mod = val.get("moderate_surge", {}).get("weighted_wait", float("nan"))
            best_step = meta.get("best_step", 0)
            rows.append({
                "name": exp_name,
                "val_score": val_score,
                "normal": norm,
                "moderate": mod,
                "best_step": best_step,
                "description": EXPERIMENTS[exp_name]["description"],
            })
        except Exception as e:
            print(f"Error reading {meta_file}: {e}", file=sys.stderr)

    if not rows:
        print("No completed experiment metadata found.")
        return

    print("\n" + "=" * 80)
    print("CareGrid-RL Phase 8 Learning Fixes Summary (Validation 20 streams)")
    print("=" * 80)
    print(f"{'Experiment':<22} | {'Val Score':<10} | {'Normal':<10} | {'Moderate':<10} | {'Best Step':<10}")
    print("-" * 80)

    # Reference baselines (from Phase 8 targets):
    print(f"{'B1 (Rule-based)':<22} | {'1326.3':<10} | {'440.6':<10} | {'3392.9':<10} | {'--':<10}")
    print(f"{'H1 (Lowest-tier)':<22} | {'1064.0':<10} | {'193.1':<10} | {'3096.2':<10} | {'--':<10}")
    print(f"{'H3 (Combined)':<22} | {'1082.9':<10} | {'209.0':<10} | {'3121.9':<10} | {'--':<10}")
    print("-" * 80)

    for r in sorted(rows, key=lambda x: x["val_score"]):
        print(f"{r['name']:<22} | {r['val_score']:<10.2f} | {r['normal']:<10.2f} | {r['moderate']:<10.2f} | {r['best_step']:<10,d}")
    print("=" * 80 + "\n")
~~~

</details>

**[main](../rl/training/run_experiments.py#L204)**

~~~python
main() -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def main() -> None:
    ap = argparse.ArgumentParser(description="CareGrid-RL Experiment Runner (PR-3)")
    ap.add_argument("--list", action="store_true", help="list configured experiments")
    ap.add_argument("--run", type=str, default=None, help="run a specific experiment name")
    ap.add_argument("--smoke", action="store_true", help="run in tiny smoke mode (2k steps)")
    ap.add_argument("--timesteps", type=int, default=None, help="override timesteps")
    ap.add_argument("--summary", action="store_true", help="show summary table of completed runs")
    args = ap.parse_args()

    if args.list:
        print("\nConfigured Phase 8 Experiments:")
        for name, info in EXPERIMENTS.items():
            print(f"  {name:<22} : {info['description']}")
        print()
        return

    if args.summary:
        summarize_experiments()
        return

    if args.run:
        run_experiment(args.run, smoke=args.smoke, timesteps=args.timesteps)
    else:
        ap.print_help()
~~~

</details>

<a id="rl-training-train-dqn-py"></a>

## [rl/training/train_dqn.py](../rl/training/train_dqn.py)

Builds or resumes an SB3 agent, validates it and records artifacts and provenance.

**[_git_commit](../rl/training/train_dqn.py#L25)**

~~~python
_git_commit() -> Optional[str]
~~~

Read the repository revision for the training metadata.

<details><summary>Follow the implementation</summary>

~~~python
def _git_commit() -> Optional[str]:
    try:
        out = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, timeout=10,
                             cwd=Path(__file__).resolve().parents[2])
        return out.stdout.strip() or None
    except Exception:
        return None
~~~

</details>

**[_versions](../rl/training/train_dqn.py#L34)**

~~~python
_versions() -> dict
~~~

Record runtime package versions as part of checkpoint provenance.

<details><summary>Follow the implementation</summary>

~~~python
def _versions() -> dict:
    import gymnasium, sklearn, stable_baselines3, torch
    return {"python": platform.python_version(), "torch": torch.__version__,
            "stable_baselines3": stable_baselines3.__version__, "gymnasium": gymnasium.__version__,
            "numpy": np.__version__, "scikit_learn": sklearn.__version__}
~~~

</details>

**[_learning_rate](../rl/training/train_dqn.py#L41)**

~~~python
_learning_rate(config: DQNConfig)
~~~

Constant, or linearly annealed learning_rate -> learning_rate_final over the run
(SB3 passes the remaining training progress, 1.0 at the start and 0.0 at the end).

Return expressions

~~~python
config.learning_rate
lambda progress_remaining: end + (start - end) * progress_remaining
~~~

<details><summary>Follow the implementation</summary>

~~~python
def _learning_rate(config: DQNConfig):
    """Constant, or linearly annealed learning_rate -> learning_rate_final over the run
    (SB3 passes the remaining training progress, 1.0 at the start and 0.0 at the end)."""
    if config.learning_rate_final is None:
        return config.learning_rate
    start, end = config.learning_rate, config.learning_rate_final
    return lambda progress_remaining: end + (start - end) * progress_remaining
~~~

</details>

**[_new_model](../rl/training/train_dqn.py#L50)**

~~~python
_new_model(algorithm, env, config: DQNConfig)
~~~

Choose a DQN implementation and pass the configured architecture and optimizer, replay, target and exploration settings.

See the structured return fields in the implementation.

<details><summary>Follow the implementation</summary>

~~~python
def _new_model(algorithm, env, config: DQNConfig):
    return algorithm(
        "MlpPolicy", env,
        learning_rate=_learning_rate(config), buffer_size=config.buffer_size,
        learning_starts=config.learning_starts, batch_size=config.batch_size, tau=config.tau,
        gamma=config.gamma, train_freq=config.train_freq, gradient_steps=config.gradient_steps,
        target_update_interval=config.target_update_interval,
        exploration_fraction=config.exploration_fraction,
        exploration_initial_eps=config.exploration_initial_eps,
        exploration_final_eps=config.exploration_final_eps, max_grad_norm=config.max_grad_norm,
        policy_kwargs={"net_arch": list(config.net_arch)}, seed=config.seed, device="cpu", verbose=1)
~~~

</details>

**[train](../rl/training/train_dqn.py#L63)**

~~~python
train(config: DQNConfig, predictor=None, resume: bool=False) -> dict
~~~

Seed the training libraries, build or restore the agent, optionally prefill replay, learn with validation and record the final evidence.

<details><summary>Follow the implementation</summary>

~~~python
def train(config: DQNConfig, predictor=None, resume: bool = False) -> dict:
    import torch
    from stable_baselines3 import DQN

    from ml.los.predictor import LOSPredictor
    from rl.agents.double_dqn import DoubleDQN
    from rl.agents.masked_dqn import MaskedDQN
    from rl.agents.sb3_utils import sb3_q_fn
    from rl.evaluation.policies import (always_wait_policy, combined_heuristic_policy,
                                        lowest_tier_first_policy, make_random_policy,
                                        masked_greedy_policy, rule_based_policy)
    from rl.training.callbacks import ValidationCallback, score_policy_on_validation
    from rl.training.envs import make_training_env
    from rl.training.warmup import fill_replay_buffer_with_heuristic

    run_dir = Path(config.out_dir) / config.run_name
    run_dir.mkdir(parents=True, exist_ok=True)
    random.seed(config.seed)
    np.random.seed(config.seed)
    torch.manual_seed(config.seed)
    torch.set_num_threads(1)                 # tiny network: one thread is fastest, no oversubscription

    predictor = predictor or LOSPredictor.load()
    env = make_training_env(config, predictor)

    algo_name = getattr(config, "algorithm", "masked_dqn")
    if algo_name == "double_dqn":
        algorithm = DoubleDQN
    elif config.masked_targets:
        algorithm = MaskedDQN
    else:
        algorithm = DQN

    resume_state = None
    state_file = run_dir / "resume_state.json"
    if resume and state_file.exists() and (run_dir / "resume.zip").exists() \
            and (run_dir / "resume_buffer.pkl").exists():
        resume_state = json.loads(state_file.read_text())
    if resume_state is not None:
        model = algorithm.load(run_dir / "resume.zip", env=env, device="cpu")
        model.load_replay_buffer(run_dir / "resume_buffer.pkl")
        print(f"[resume] continuing {config.run_name} from step {model.num_timesteps:,d}", flush=True)
    else:
        model = _new_model(algorithm, env, config)
        if getattr(config, "heuristic_warmup_steps", 0) > 0:
            print(f"[warmup] pre-filling replay buffer with {config.heuristic_warmup_steps:,d} H3 transitions...", flush=True)
            added = fill_replay_buffer_with_heuristic(model, env, config.heuristic_warmup_steps, combined_heuristic_policy)
            print(f"[warmup] added {added:,d} transitions to buffer (now {model.replay_buffer.size():,d})", flush=True)

    callback = ValidationCallback(config, predictor, run_dir)
    if resume_state is not None:
        callback.restore(resume_state)
    started = datetime.now()
    t0 = time.time()
    remaining = max(config.total_timesteps - int(model.num_timesteps), 0)
    model.learn(total_timesteps=remaining, callback=callback, progress_bar=False,
                reset_num_timesteps=resume_state is None)
    duration = time.time() - t0 + (callback._elapsed_before if resume_state is not None else 0.0)
    if not callback.history or callback.history[-1]["timesteps"] != int(model.num_timesteps):
        callback.validate()                               # always score the final network too
    model.save(run_dir / "last.zip")

    best = algorithm.load(run_dir / "best.zip", device="cpu")
    n = config.final_val_streams
    final_val = score_policy_on_validation(masked_greedy_policy(sb3_q_fn(best)), config, predictor, n)
    context = {name: score_policy_on_validation(policy, config, predictor, n)
               for name, policy in (("b1_rule", rule_based_policy), ("h1_lowest_tier", lowest_tier_first_policy),
                                    ("h3_combined", combined_heuristic_policy),
                                    ("random", make_random_policy(0)), ("always_wait", always_wait_policy))}
    metadata = {
        "run_name": config.run_name, "seed": config.seed, "config": config.to_dict(),
        "versions": _versions(), "git_commit": _git_commit(),
        "started_at": started.isoformat(timespec="seconds"),
        "duration_seconds": round(duration, 1),
        "steps_per_second": round(config.total_timesteps / max(duration, 1e-9), 1),
        "resumed_from_step": None if resume_state is None else int(resume_state["num_timesteps"]),
        "best_val_score_during_training": round(callback.best_score, 4),
        "best_step": callback.best_step,
        "final_validation_streams": n,
        "best_checkpoint_validation": final_val,
        "baseline_validation": context,
    }
    (run_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    for leftover in ("resume.zip", "resume_buffer.pkl", "resume_state.json"):    # run is complete
        (run_dir / leftover).unlink(missing_ok=True)
    print(f"\nSaved {run_dir}  (best step {callback.best_step:,d}, validation score "
          f"{final_val['val_score']:.2f} vs B1 {context['b1_rule']['val_score']:.2f}, "
          f"H1 {context['h1_lowest_tier']['val_score']:.2f})", flush=True)
    return metadata
~~~

</details>

**[_parse_weights](../rl/training/train_dqn.py#L154)**

~~~python
_parse_weights(text: str) -> dict
~~~

Parse CLI scenario weights into the configuration mapping.

<details><summary>Follow the implementation</summary>

~~~python
def _parse_weights(text: str) -> dict:
    return {k.strip(): float(v) for k, v in (item.split("=") for item in text.split(",") if item)}
~~~

</details>

**[main](../rl/training/train_dqn.py#L158)**

~~~python
main() -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def main() -> None:
    ap = argparse.ArgumentParser(description="Train a CareGrid DQN allocation agent")
    ap.add_argument("--run-name", default="dqn_v1_s0")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--timesteps", type=int, default=None)
    ap.add_argument("--smoke", action="store_true", help="tiny pipeline check (~1 minute)")
    ap.add_argument("--out-dir", default="rl/agents/models")
    ap.add_argument("--algorithm", choices=["masked_dqn", "double_dqn", "dqn"], default=None)
    ap.add_argument("--learning-rate", type=float, default=None)
    ap.add_argument("--gamma", type=float, default=None)
    ap.add_argument("--learning-rate-final", type=float, default=None, help="enables linear LR decay")
    ap.add_argument("--reward-scale", type=float, default=None)
    ap.add_argument("--unmasked-targets", action="store_true", help="plain SB3 DQN (ablation)")
    ap.add_argument("--burn-in", dest="burn_in", action="store_true", default=None,
                    help="enforce exploration burn-in before checkpoint selection")
    ap.add_argument("--no-burn-in", dest="burn_in", action="store_false",
                    help="disable burn-in requirement so any checkpoint can be selected")
    ap.add_argument("--observation-version", type=int, choices=[1, 2], default=None,
                    help="1: standard 14 features, 2: 17 features (+wait_so_far +time_of_day)")
    ap.add_argument("--heuristic-warmup-steps", type=int, default=None,
                    help="pre-fill replay buffer with transitions from H3 heuristic")
    ap.add_argument("--resume", action="store_true",
                    help="continue an interrupted run from its last checkpoint (written every --val-every steps)")
    ap.add_argument("--invalid-penalty", type=float, default=None,
                    help="keep proportional to --reward-scale (0.1 at scale 10)")
    ap.add_argument("--target-update-interval", type=int, default=None)
    ap.add_argument("--buffer-size", type=int, default=None)
    ap.add_argument("--batch-size", type=int, default=None)
    ap.add_argument("--net-arch", default=None, help="comma separated, e.g. 128,128")
    ap.add_argument("--exploration-fraction", type=float, default=None)
    ap.add_argument("--mode-weights", default=None, help="e.g. normal=0.7,moderate_surge=0.3")
    ap.add_argument("--val-every", type=int, default=None)
    ap.add_argument("--val-streams", type=int, default=None,
                    help="number of validation streams during training")
    args = ap.parse_args()

    overrides = {"run_name": args.run_name, "seed": args.seed, "out_dir": args.out_dir}
    for flag, field_name in (("timesteps", "total_timesteps"), ("learning_rate", "learning_rate"),
                             ("gamma", "gamma"), ("target_update_interval", "target_update_interval"),
                             ("learning_rate_final", "learning_rate_final"), ("reward_scale", "reward_scale"),
                             ("invalid_penalty", "invalid_action_penalty"),
                             ("buffer_size", "buffer_size"), ("batch_size", "batch_size"),
                             ("exploration_fraction", "exploration_fraction"), ("val_every", "val_every_steps"),
                             ("algorithm", "algorithm"), ("observation_version", "observation_version"),
                             ("heuristic_warmup_steps", "heuristic_warmup_steps"),
                             ("val_streams", "val_streams_during_training")):
        value = getattr(args, flag)
        if value is not None:
            overrides[field_name] = value
    if args.burn_in is not None:
        overrides["burn_in"] = args.burn_in
    if args.unmasked_targets:
        overrides["masked_targets"] = False
        overrides["algorithm"] = "dqn"
    if args.net_arch:
        overrides["net_arch"] = tuple(int(x) for x in args.net_arch.split(","))
    if args.mode_weights:
        overrides["mode_weights"] = _parse_weights(args.mode_weights)
    config = DQNConfig.smoke(**overrides) if args.smoke else DQNConfig(**overrides)
    train(config, resume=args.resume)
~~~

</details>

<a id="rl-training-warmup-py"></a>

## [rl/training/warmup.py](../rl/training/warmup.py)

Populates replay with H3 decisions and their observed outcomes.

**[fill_replay_buffer_with_heuristic](../rl/training/warmup.py#L13)**

~~~python
fill_replay_buffer_with_heuristic(model: Any, env: Any, n_steps: int, policy: Any) -> int
~~~

Run `policy` on `env` for `n_steps` and add every transition to `model.replay_buffer`.

<details><summary>Follow the implementation</summary>

~~~python
def fill_replay_buffer_with_heuristic(model: Any, env: Any, n_steps: int, policy: Any) -> int:
    """Run `policy` on `env` for `n_steps` and add every transition to `model.replay_buffer`.

    Returns the number of steps added.
    """
    if n_steps <= 0:
        return 0

    obs = env.reset()
    if isinstance(obs, tuple):
        obs = obs[0]

    underlying = env.unwrapped if hasattr(env, "unwrapped") else env

    steps_added = 0
    while steps_added < n_steps:
        # Single-decision policy call
        single_obs = obs[0] if (isinstance(obs, np.ndarray) and obs.ndim > 1) else obs
        action = int(policy(single_obs, underlying))

        step_res = env.step(action)
        if len(step_res) == 5:
            next_obs, reward, terminated, truncated, info = step_res
            done = bool(terminated or truncated)
        else:
            next_obs, reward, done, info = step_res

        single_next = next_obs[0] if (isinstance(next_obs, np.ndarray) and next_obs.ndim > 1) else next_obs

        # Format arrays for SB3 ReplayBuffer (expects batch dim n_envs=1)
        rb_obs = np.asarray(single_obs).reshape(1, -1)
        rb_next_obs = np.asarray(single_next).reshape(1, -1)
        rb_action = np.array([[action]])
        rb_reward = np.array([float(reward)])
        rb_done = np.array([bool(done)])
        rb_infos = [info] if isinstance(info, dict) else list(info)

        model.replay_buffer.add(rb_obs, rb_next_obs, rb_action, rb_reward, rb_done, rb_infos)
        steps_added += 1

        if done:
            obs = env.reset()
            if isinstance(obs, tuple):
                obs = obs[0]
        else:
            obs = next_obs

    return steps_added
~~~

</details>

<a id="rl-evaluation---init---py"></a>

## [rl/evaluation/__init__.py](../rl/evaluation/__init__.py)

Package initializer. Empty package marker.

<a id="rl-evaluation-compare-py"></a>

## [rl/evaluation/compare.py](../rl/evaluation/compare.py)

Pairs policies on identical streams, bootstraps differences and writes reports.

<details><summary>Module constants and configured values</summary>

~~~python
REPO_ROOT = Path(__file__).resolve().parents[2]
POLICY_ALIASES = {
    "b1": "rule_based", "h1": "h1_lowest_tier", "h2": "h2_protect_isolation",
    "h3": "h3_combined", "random": "random", "always_wait": "always_wait",
}
HEURISTICS = ("h1", "h2", "h3")
REPORT_METRICS = (
    ("acuity_weighted_avg_wait_min", "Weighted wait (min)", 1),
    ("avg_wait_incl_unadmitted_min", "Avg wait (min)", 1),
    ("critical_avg_wait_min", "Critical wait (min)", 1),
    ("low_acuity_isolation_avg_wait_min", "Low-acuity isolation wait (min)", 1),
    ("p90_wait_incl_unadmitted_min", "P90 wait (min)", 1),
    ("icu_utilization", "ICU util", 2),
    ("patients_still_waiting", "Still waiting", 1),
    ("peak_waiting_queue", "Peak queue", 1),
    ("invalid_actions", "Invalid actions", 1),
    ("constraint_violations", "Violations", 1),
)
PRIMARY_METRICS = ("acuity_weighted_avg_wait_min", "avg_wait_incl_unadmitted_min",
                   "critical_avg_wait_min")
~~~

</details>

**[paired_bootstrap](../rl/evaluation/compare.py#L58)**

~~~python
paired_bootstrap(diffs: Sequence[float], n_resamples: int=10000, seed: int=0) -> Dict[str, float]
~~~

Bootstrap the mean of per-stream differences (policy minus baseline).
Returns mean, 95% CI and win_rate = share of streams where the policy is better
(difference < 0, lower is better).

<details><summary>Follow the implementation</summary>

~~~python
def paired_bootstrap(diffs: Sequence[float], n_resamples: int = 10_000, seed: int = 0) -> Dict[str, float]:
    """Bootstrap the mean of per-stream differences (policy minus baseline).
    Returns mean, 95% CI and win_rate = share of streams where the policy is better
    (difference < 0, lower is better)."""
    diffs = np.asarray([d for d in diffs if d is not None], dtype=float)
    if diffs.size == 0:
        raise ValueError("diffs must not be empty")
    rng = np.random.default_rng(seed)
    idx = rng.integers(0, diffs.size, size=(n_resamples, diffs.size))
    means = diffs[idx].mean(axis=1)
    return {
        "mean": float(diffs.mean()),
        "ci_low": float(np.percentile(means, 2.5)),
        "ci_high": float(np.percentile(means, 97.5)),
        "win_rate": float((diffs < 0).mean()),
        "n": int(diffs.size),
    }
~~~

</details>

**[get_metric](../rl/evaluation/compare.py#L79)**

~~~python
get_metric(run: Dict[str, Any], key: str)
~~~

Return expressions

~~~python
run['invalid_actions']
run['episode_return']
run['metrics']['constraint_violations']['total']
run['metrics'].get(key)
~~~

<details><summary>Follow the implementation</summary>

~~~python
def get_metric(run: Dict[str, Any], key: str):
    if key == "invalid_actions":
        return run["invalid_actions"]
    if key == "episode_return":
        return run["episode_return"]
    if key == "constraint_violations":
        return run["metrics"]["constraint_violations"]["total"]
    return run["metrics"].get(key)
~~~

</details>

**[compare_policies](../rl/evaluation/compare.py#L89)**

~~~python
compare_policies(policies: Dict[str, Policy], modes: Sequence[str], seeds_by_mode: Dict[str, Sequence[int]], days: float=30.0, drain_days: float=7.0, los_predictor: Any=None, record_actions: bool=True, verbose: bool=False) -> Dict[str, Dict[str, List[dict]]]
~~~

results[mode][policy_name] = list of evaluate_policy results aligned by stream seed.

<details><summary>Follow the implementation</summary>

~~~python
def compare_policies(policies: Dict[str, Policy], modes: Sequence[str], seeds_by_mode: Dict[str, Sequence[int]],
                     days: float = 30.0, drain_days: float = 7.0, los_predictor: Any = None,
                     record_actions: bool = True, verbose: bool = False) -> Dict[str, Dict[str, List[dict]]]:
    """results[mode][policy_name] = list of evaluate_policy results aligned by stream seed."""
    results: Dict[str, Dict[str, List[dict]]] = {m: {name: [] for name in policies} for m in modes}
    for mode in modes:
        for seed in seeds_by_mode[mode]:
            stream = generate_stream(int(seed), days=days, mode=mode)   # generated ONCE, shared
            for name, policy in policies.items():
                t0 = time.time()
                run = evaluate_policy(policy, stream, drain_days=drain_days, los_predictor=los_predictor,
                                      name=name, record_actions=record_actions)
                run["stream_seed"] = int(seed)
                results[mode][name].append(run)
                if verbose:
                    print(f"  {mode:15s} seed {seed} {name:14s} {time.time() - t0:5.1f}s", flush=True)
    return results
~~~

</details>

**[summarize](../rl/evaluation/compare.py#L110)**

~~~python
summarize(results: Dict[str, Dict[str, List[dict]]], heuristics: Sequence[str]=HEURISTICS, baseline: str='b1', metrics: Sequence[str]=PRIMARY_METRICS, n_resamples: int=10000) -> Dict[str, Any]
~~~

Per mode and policy: mean/std of every report metric, plus paired comparisons against
the baseline and against the best heuristic (best = lowest mean, per metric).

<details><summary>Follow the implementation</summary>

~~~python
def summarize(results: Dict[str, Dict[str, List[dict]]], heuristics: Sequence[str] = HEURISTICS,
              baseline: str = "b1", metrics: Sequence[str] = PRIMARY_METRICS,
              n_resamples: int = 10_000) -> Dict[str, Any]:
    """Per mode and policy: mean/std of every report metric, plus paired comparisons against
    the baseline and against the best heuristic (best = lowest mean, per metric)."""
    summary: Dict[str, Any] = {}
    for mode, by_policy in results.items():
        stats: Dict[str, Dict[str, Any]] = {}
        for name, runs in by_policy.items():
            stats[name] = {}
            keys = [k for k, _, _ in REPORT_METRICS] + ["episode_return"]
            for key in keys:
                vals = [v for v in (get_metric(r, key) for r in runs) if v is not None]
                stats[name][key] = ({"mean": float(np.mean(vals)), "std": float(np.std(vals))}
                                    if vals else {"mean": None, "std": None})
        comparisons: Dict[str, Dict[str, Any]] = {}
        present_h = [h for h in heuristics if h in by_policy]
        for name, runs in by_policy.items():
            comparisons[name] = {}
            for metric in metrics:
                values = {name: [get_metric(r, metric) for r in runs]}
                targets = {}
                if baseline in by_policy and name != baseline:
                    targets["vs_" + baseline] = baseline
                if present_h:
                    best = min(present_h, key=lambda h: _mean(by_policy[h], metric))
                    if name != best:
                        targets["vs_best_heuristic"] = best
                for label, ref in targets.items():
                    ref_vals = [get_metric(r, metric) for r in by_policy[ref]]
                    pairs = [(a, b) for a, b in zip(values[name], ref_vals) if a is not None and b is not None]
                    if pairs:
                        res = paired_bootstrap([a - b for a, b in pairs], n_resamples=n_resamples)
                        res["reference"] = ref
                        comparisons[name].setdefault(metric, {})[label] = res
        summary[mode] = {"stats": stats, "comparisons": comparisons}
    return summary
~~~

</details>

**[_mean](../rl/evaluation/compare.py#L149)**

~~~python
_mean(runs: List[dict], metric: str) -> float
~~~

<details><summary>Follow the implementation</summary>

~~~python
def _mean(runs: List[dict], metric: str) -> float:
    vals = [v for v in (get_metric(r, metric) for r in runs) if v is not None]
    return float(np.mean(vals)) if vals else float("inf")
~~~

</details>

**[_fmt](../rl/evaluation/compare.py#L156)**

~~~python
_fmt(stat: Optional[dict], decimals: int) -> str
~~~

<details><summary>Follow the implementation</summary>

~~~python
def _fmt(stat: Optional[dict], decimals: int) -> str:
    if not stat or stat["mean"] is None:
        return "n/a"
    return f"{stat['mean']:.{decimals}f} ± {stat['std']:.{decimals}f}"
~~~

</details>

**[write_markdown_report](../rl/evaluation/compare.py#L162)**

~~~python
write_markdown_report(summary: Dict[str, Any], meta: Dict[str, Any], path: Path, title: str) -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def write_markdown_report(summary: Dict[str, Any], meta: Dict[str, Any], path: Path, title: str) -> None:
    lines = [f"# {title}", "",
             f"_Split: **{meta['split']}** (seeds {meta['seed_ranges']}), {meta['days']:g}-day streams, "
             f"{meta['drain_days']:g} days drain, generated {meta['created_at']}. Mean ± std across streams; "
             f"lower is better for waits. All policies were evaluated on identical streams._", ""]
    for mode, block in summary.items():
        n = meta["streams_per_mode"][mode]
        lines += [f"## {mode} ({n} streams)", "",
                  "| Policy | " + " | ".join(label for _, label, _ in REPORT_METRICS) + " |",
                  "|---|" + "---|" * len(REPORT_METRICS)]
        for name, stats in block["stats"].items():
            lines.append(f"| {name} | " + " | ".join(_fmt(stats[k], d) for k, _, d in REPORT_METRICS) + " |")
        lines += ["", "**Paired differences** (policy minus reference; negative = policy is better; "
                      "95% bootstrap CI; win = share of streams where the policy is better)", "",
                  "| Policy | Metric | vs | Mean diff | 95% CI | Win rate |", "|---|---|---|---|---|---|"]
        for name, per_metric in block["comparisons"].items():
            for metric, refs in per_metric.items():
                for label, r in refs.items():
                    lines.append(f"| {name} | {metric} | {r['reference']} | {r['mean']:.1f} | "
                                 f"[{r['ci_low']:.1f}, {r['ci_high']:.1f}] | {r['win_rate']:.0%} |")
        lines.append("")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")
~~~

</details>

**[compact_runs](../rl/evaluation/compare.py#L187)**

~~~python
compact_runs(results: Dict[str, Dict[str, List[dict]]]) -> Dict[str, Any]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def compact_runs(results: Dict[str, Dict[str, List[dict]]]) -> Dict[str, Any]:
    keep = [k for k, _, _ in REPORT_METRICS if k not in ("invalid_actions", "constraint_violations")]
    out: Dict[str, Any] = {}
    for mode, by_policy in results.items():
        out[mode] = {}
        for name, runs in by_policy.items():
            out[mode][name] = [{
                "seed": r["stream_seed"], "decisions": r["decisions"],
                "invalid_actions": r["invalid_actions"], "episode_return": r["episode_return"],
                "constraint_violations": r["metrics"]["constraint_violations"]["total"],
                **{k: r["metrics"].get(k) for k in keep},
            } for r in runs]
    return out
~~~

</details>

**[action_distribution](../rl/evaluation/compare.py#L202)**

~~~python
action_distribution(results: Dict[str, Dict[str, List[dict]]]) -> Dict[str, Any]
~~~

Behaviour analysis: how often each policy picks each action per acuity level.

<details><summary>Follow the implementation</summary>

~~~python
def action_distribution(results: Dict[str, Dict[str, List[dict]]]) -> Dict[str, Any]:
    """Behaviour analysis: how often each policy picks each action per acuity level."""
    out: Dict[str, Any] = {}
    for mode, by_policy in results.items():
        out[mode] = {}
        for name, runs in by_policy.items():
            total = {str(a): np.zeros(4) for a in range(1, 6)}
            for r in runs:
                for a, counts in r.get("action_counts", {}).items():
                    total[a] += np.array(counts)
            out[mode][name] = {a: (v / v.sum()).round(3).tolist() if v.sum() else [0, 0, 0, 0]
                               for a, v in total.items()}
    return out
~~~

</details>

**[resolve_seeds](../rl/evaluation/compare.py#L219)**

~~~python
resolve_seeds(split: str, n_streams: int, final: bool) -> Sequence[int]
~~~

Validation streams for development; evaluation streams only with an explicit --final.

<details><summary>Follow the implementation</summary>

~~~python
def resolve_seeds(split: str, n_streams: int, final: bool) -> Sequence[int]:
    """Validation streams for development; evaluation streams only with an explicit --final."""
    if split == "val":
        pool = list(VAL_SEEDS)
    elif split == "eval":
        if not final:
            raise SystemExit("The evaluation split is reserved for the final claim: add --final "
                             "(use --split val for development and tuning).")
        pool = list(EVAL_SEEDS)
    else:
        raise ValueError(f"unknown split {split!r}")
    if n_streams > len(pool):
        raise SystemExit(f"--split {split} has only {len(pool)} streams")
    return pool[:n_streams]
~~~

</details>

**[load_agent_policy](../rl/evaluation/compare.py#L235)**

~~~python
load_agent_policy(path: str) -> Policy
~~~

<details><summary>Follow the implementation</summary>

~~~python
def load_agent_policy(path: str) -> Policy:
    from stable_baselines3 import DQN
    from rl.agents.sb3_utils import sb3_q_fn
    model = DQN.load(path, device="cpu")
    pol = masked_greedy_policy(sb3_q_fn(model))
    if hasattr(model, "observation_space") and model.observation_space.shape[0] == 17:
        pol.observation_version = 2
    return pol
~~~

</details>

**[main](../rl/evaluation/compare.py#L245)**

~~~python
main() -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def main() -> None:
    ap = argparse.ArgumentParser(description="Compare allocation policies on identical streams")
    ap.add_argument("--policies", default="b1,h1,h2,h3,random,always_wait")
    ap.add_argument("--agent", default="", help="comma-separated paths to trained DQN .zip files")
    ap.add_argument("--modes", default=",".join(MODES))
    ap.add_argument("--split", choices=("val", "eval"), default="val")
    ap.add_argument("--final", action="store_true", help="required for --split eval")
    ap.add_argument("--streams", type=int, default=20)
    ap.add_argument("--severe-streams", type=int, default=None, help="override stream count for severe_surge")
    ap.add_argument("--days", type=float, default=30.0)
    ap.add_argument("--drain-days", type=float, default=7.0)
    ap.add_argument("--resamples", type=int, default=10_000)
    ap.add_argument("--out-md", default="")
    ap.add_argument("--out-json", default="")
    ap.add_argument("--safe", action="store_true", help="also evaluate agent wrapped with SafetyLayer")
    ap.add_argument("--title", default="Policy comparison")
    args = ap.parse_args()

    policies: Dict[str, Policy] = {}
    for short in [p for p in args.policies.split(",") if p]:
        policies[short] = BASELINES[POLICY_ALIASES.get(short, short)]()
    for path in [p for p in args.agent.split(",") if p]:
        name = Path(path).parent.name
        base_pol = load_agent_policy(path)
        policies[name] = base_pol
        if args.safe:
            from safety.layer import SafetyLayer
            from rl.evaluation.policies import safe_policy
            policies[f"{name}_safe"] = safe_policy(base_pol, SafetyLayer())
    modes = [m for m in args.modes.split(",") if m]
    seeds_by_mode = {m: resolve_seeds(args.split, args.severe_streams if (m == "severe_surge" and
                                      args.severe_streams) else args.streams, args.final) for m in modes}

    from ml.los.predictor import LOSPredictor
    predictor = LOSPredictor.load()
    t0 = time.time()
    results = compare_policies(policies, modes, seeds_by_mode, args.days, args.drain_days, predictor,
                               verbose=True)
    summary = summarize(results, n_resamples=args.resamples)
    pool = VAL_SEEDS if args.split == "val" else EVAL_SEEDS
    meta = {"split": args.split, "seed_ranges": f"{pool.start}-{pool.stop - 1}", "days": args.days,
            "drain_days": args.drain_days, "created_at": datetime.now().isoformat(timespec="seconds"),
            "streams_per_mode": {m: len(seeds_by_mode[m]) for m in modes}, "policies": list(policies),
            "runtime_seconds": round(time.time() - t0, 1)}
    if args.out_md:
        write_markdown_report(summary, meta, Path(args.out_md), args.title)
        print(f"Saved {args.out_md}")
    if args.out_json:
        out = {"meta": meta, "summary": summary, "action_distribution": action_distribution(results),
               "runs": compact_runs(results)}
        Path(args.out_json).parent.mkdir(parents=True, exist_ok=True)
        Path(args.out_json).write_text(json.dumps(out, indent=1))
        print(f"Saved {args.out_json}")
    for mode, block in summary.items():
        print(f"\n{mode}")
        for name, stats in block["stats"].items():
            print(f"  {name:14s} weighted {stats['acuity_weighted_avg_wait_min']['mean']:9.1f} | "
                  f"avg {stats['avg_wait_incl_unadmitted_min']['mean']:9.1f} | "
                  f"critical {stats['critical_avg_wait_min']['mean'] or float('nan'):8.1f}")
~~~

</details>

<a id="rl-evaluation-diagnose-py"></a>

## [rl/evaluation/diagnose.py](../rl/evaluation/diagnose.py)

Breaks policy behavior down by patient group, action and feasible alternatives.

<details><summary>Module constants and configured values</summary>

~~~python
REPO_ROOT = Path(__file__).resolve().parents[2]
RESULTS_DIR = REPO_ROOT / "docs" / "results"
ACTION_NAMES = ["ICU", "STEP_DOWN", "WARD", "WAIT"]
REFERENCE_POLICIES = {
    "b1": rule_based_policy,
    "h1": lowest_tier_first_policy,
    "h3": combined_heuristic_policy,
}
~~~

</details>

**[resolve_seeds](../rl/evaluation/diagnose.py#L41)**

~~~python
resolve_seeds(split: str, n_streams: int) -> Sequence[int]
~~~

Return seeds for the given split.

<details><summary>Follow the implementation</summary>

~~~python
def resolve_seeds(split: str, n_streams: int) -> Sequence[int]:
    """Return seeds for the given split."""
    pools = {"val": VAL_SEEDS, "val_confirm": VAL_CONFIRM_SEEDS, "eval": EVAL_SEEDS}
    if split not in pools:
        raise ValueError(f"Unknown split {split!r}; use val, val_confirm")
    pool = list(pools[split])
    if n_streams > len(pool):
        raise SystemExit(f"--split {split} has only {len(pool)} streams")
    return pool[:n_streams]
~~~

</details>

**[run_diagnosis](../rl/evaluation/diagnose.py#L52)**

~~~python
run_diagnosis(agent_path: Optional[str], seeds: Sequence[int], modes: Sequence[str]=('normal', 'moderate_surge'), days: float=30.0, drain_days: float=7.0, los_predictor: Any=None) -> Dict[str, Any]
~~~

Run all reference policies + agent on the same streams; return diagnostics.

<details><summary>Follow the implementation</summary>

~~~python
def run_diagnosis(
    agent_path: Optional[str],
    seeds: Sequence[int],
    modes: Sequence[str] = ("normal", "moderate_surge"),
    days: float = 30.0,
    drain_days: float = 7.0,
    los_predictor: Any = None,
) -> Dict[str, Any]:
    """Run all reference policies + agent on the same streams; return diagnostics."""
    policies: Dict[str, Policy] = dict(REFERENCE_POLICIES)

    agent_q_fn = None
    q_records: Dict[str, List[np.ndarray]] = {m: [] for m in modes}

    if agent_path:
        from stable_baselines3 import DQN
        from rl.agents.sb3_utils import sb3_q_fn
        model = DQN.load(agent_path, device="cpu")
        raw_q_fn = sb3_q_fn(model)

        current_mode = ["normal"]

        def tracking_agent_policy(obs: np.ndarray, env) -> int:
            q = np.array(raw_q_fn(obs), dtype=float).reshape(-1)
            q_records[current_mode[0]].append(q.copy())
            q_masked = q.copy()
            q_masked[~env.valid_actions()] = -np.inf
            return int(np.argmax(q_masked))

        policies["agent"] = tracking_agent_policy

    results: Dict[str, Any] = {}
    for mode in modes:
        if agent_path:
            current_mode[0] = mode
        results[mode] = {}
        for seed in seeds:
            stream = generate_stream(int(seed), days=days, mode=mode)
            for name, policy in policies.items():
                t0 = time.time()
                run = evaluate_policy(
                    policy, stream, drain_days=drain_days,
                    los_predictor=los_predictor, name=name,
                    record_actions=True,
                )
                run["stream_seed"] = int(seed)
                results[mode].setdefault(name, []).append(run)
                elapsed = time.time() - t0
                wt = run["metrics"].get("acuity_weighted_avg_wait_min", 0)
                print(f"  {mode:15s} seed {seed} {name:10s}  wt_wait={wt:8.1f}  "
                      f"still_waiting={run['metrics'].get('patients_still_waiting', 0)}  "
                      f"{elapsed:4.1f}s", flush=True)

    # Attach Q records if agent was run
    if agent_path:
        results["_q_records"] = q_records

    return results
~~~

</details>

**[compute_diagnostics](../rl/evaluation/diagnose.py#L112)**

~~~python
compute_diagnostics(results: Dict[str, Any]) -> Dict[str, Any]
~~~

Compute summary diagnostics from raw results.

<details><summary>Follow the implementation</summary>

~~~python
def compute_diagnostics(results: Dict[str, Any]) -> Dict[str, Any]:
    """Compute summary diagnostics from raw results."""
    diag: Dict[str, Any] = {}
    q_records = results.get("_q_records", {})

    for mode in ("normal", "moderate_surge"):
        if mode not in results:
            continue
        by_policy = results[mode]
        mode_diag: Dict[str, Any] = {}
        for name, runs in by_policy.items():
            total_counts = {str(a): np.zeros(4) for a in range(1, 6)}
            total_wait_feasible = 0
            total_wait_feasible_by_acuity = {str(a): 0 for a in range(1, 6)}
            total_decisions = 0
            weighted_waits = []
            avg_waits = []
            still_waitings = []
            icu_utils = []
            acuity_waits = {str(a): [] for a in range(1, 6)}

            for r in runs:
                for a, counts in r.get("action_counts", {}).items():
                    total_counts[a] += np.array(counts)
                total_wait_feasible += r.get("wait_with_feasible_bed", 0)
                for a, c in r.get("wait_with_feasible_by_acuity", {}).items():
                    total_wait_feasible_by_acuity[a] += c
                total_decisions += r["decisions"]
                weighted_waits.append(r["metrics"]["acuity_weighted_avg_wait_min"])
                avg_waits.append(r["metrics"]["avg_wait_incl_unadmitted_min"])
                still_waitings.append(r["metrics"]["patients_still_waiting"])
                icu_utils.append(r["metrics"]["icu_utilization"])

                m_acuity = r["metrics"].get("avg_wait_by_acuity_min", {})
                for a in range(1, 6):
                    v = m_acuity.get(a) or m_acuity.get(str(a))
                    if v is not None:
                        acuity_waits[str(a)].append(v)

            # Normalize action distributions
            action_dist = {}
            for a, v in total_counts.items():
                s = v.sum()
                action_dist[a] = (v / s).round(4).tolist() if s > 0 else [0, 0, 0, 0]

            total_actions = sum(v.sum() for v in total_counts.values())
            wait_feasible_rate = (total_wait_feasible / total_actions) if total_actions > 0 else 0

            acuity_wait_means = {
                a: round(float(np.mean(vals)), 1) if vals else 0.0
                for a, vals in acuity_waits.items()
            }

            policy_stats = {
                "action_dist_per_acuity": action_dist,
                "wait_with_feasible_bed_total": int(total_wait_feasible),
                "wait_with_feasible_rate": round(wait_feasible_rate, 4),
                "wait_feasible_by_acuity": total_wait_feasible_by_acuity,
                "weighted_wait_mean": round(float(np.mean(weighted_waits)), 2),
                "weighted_wait_std": round(float(np.std(weighted_waits)), 2),
                "avg_wait_mean": round(float(np.mean(avg_waits)), 2),
                "still_waiting_mean": round(float(np.mean(still_waitings)), 2),
                "icu_util_mean": round(float(np.mean(icu_utils)), 4),
                "acuity_waits_mean": acuity_wait_means,
                "decisions_total": int(total_decisions),
            }

            # If agent, compute Q-value statistics
            if name == "agent" and mode in q_records and len(q_records[mode]) > 0:
                q_arr = np.array(q_records[mode])  # shape (N, 4)
                q_spreads = q_arr.max(axis=1) - q_arr.min(axis=1)
                policy_stats["q_stats"] = {
                    "mean_q_per_action": q_arr.mean(axis=0).round(3).tolist(),
                    "min_q_per_action": q_arr.min(axis=0).round(3).tolist(),
                    "max_q_per_action": q_arr.max(axis=0).round(3).tolist(),
                    "mean_q_spread": round(float(q_spreads.mean()), 3),
                    "max_q_spread": round(float(q_spreads.max()), 3),
                }

            mode_diag[name] = policy_stats

        diag[mode] = mode_diag

    return diag
~~~

</details>

**[format_report](../rl/evaluation/diagnose.py#L198)**

~~~python
format_report(diag: Dict[str, Any], agent_path: Optional[str], split: str, n_streams: int) -> str
~~~

Format diagnostics as a markdown report.

<details><summary>Follow the implementation</summary>

~~~python
def format_report(diag: Dict[str, Any], agent_path: Optional[str],
                  split: str, n_streams: int) -> str:
    """Format diagnostics as a markdown report."""
    lines = [
        "# Phase 8 DQN Diagnosis Report",
        "",
        f"_Generated: {datetime.now().isoformat(timespec='seconds')}_  ",
        f"_Split: **{split}** ({n_streams} streams per scenario)_  ",
        "",
    ]

    if agent_path:
        lines += [f"**Agent checkpoint**: `{agent_path}`", ""]

    for mode, by_policy in diag.items():
        lines += [f"## Scenario: {mode}", "",
                  "### 1. Summary Performance", "",
                  "| Policy | Weighted wait (min) | Avg wait (min) | Still waiting | ICU util | WAIT-feasible rate | Decisions |",
                  "|:-------|--------------------:|---------------:|--------------:|---------:|-------------------:|----------:|"]
        for name, d in by_policy.items():
            lines.append(
                f"| **{name}** | {d['weighted_wait_mean']:.1f} ± {d['weighted_wait_std']:.1f} | "
                f"{d['avg_wait_mean']:.1f} | {d['still_waiting_mean']:.1f} | "
                f"{d['icu_util_mean']:.2%} | {d['wait_with_feasible_rate']:.4f} | "
                f"{d['decisions_total']} |"
            )
        lines.append("")

        # Per-acuity average waits
        lines += ["### 2. Wait by Acuity Level (minutes)", "",
                  "| Policy | Acuity 1 | Acuity 2 | Acuity 3 | Acuity 4 | Acuity 5 |",
                  "|:-------|---------:|---------:|---------:|---------:|---------:|"]
        for name, d in by_policy.items():
            aw = d.get("acuity_waits_mean", {})
            lines.append(
                f"| {name} | {aw.get('1', 0):.1f} | {aw.get('2', 0):.1f} | "
                f"{aw.get('3', 0):.1f} | {aw.get('4', 0):.1f} | {aw.get('5', 0):.1f} |"
            )
        lines.append("")

        # Action distribution per acuity
        lines += ["### 3. Action Distribution per Acuity Level", ""]
        for name, d in by_policy.items():
            lines += [f"#### {name}", "",
                      "| Acuity | ICU (0) | STEP_DOWN (1) | WARD (2) | WAIT (3) | Feasible WAITs |",
                      "|:-------|--------:|--------------:|---------:|---------:|---------------:|"]
            for a in range(1, 6):
                dist = d["action_dist_per_acuity"][str(a)]
                wf = d["wait_feasible_by_acuity"].get(str(a), 0)
                lines.append(
                    f"| Acuity {a} | {dist[0]:.3f} | {dist[1]:.3f} | {dist[2]:.3f} | "
                    f"{dist[3]:.3f} | {wf} |"
                )
            lines.append("")

        # Q-statistics if present
        if "agent" in by_policy and "q_stats" in by_policy["agent"]:
            qs = by_policy["agent"]["q_stats"]
            lines += ["### 4. Agent Q-Value Statistics", "",
                      f"- **Mean Q-spread per decision**: `{qs['mean_q_spread']}`  ",
                      f"- **Max Q-spread per decision**: `{qs['max_q_spread']}`  ",
                      "",
                      "| Action | Mean Q | Min Q | Max Q |",
                      "|:-------|-------:|------:|------:|"]
            for idx, act in enumerate(ACTION_NAMES):
                lines.append(
                    f"| {act} ({idx}) | {qs['mean_q_per_action'][idx]:.3f} | "
                    f"{qs['min_q_per_action'][idx]:.3f} | {qs['max_q_per_action'][idx]:.3f} |"
                )
            lines.append("")

    return "\n".join(lines)
~~~

</details>

**[main](../rl/evaluation/diagnose.py#L272)**

~~~python
main() -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def main() -> None:
    ap = argparse.ArgumentParser(description="Diagnose DQN agent behaviour vs baselines")
    ap.add_argument("--agent", default="", help="path to trained DQN .zip file")
    ap.add_argument("--streams", type=int, default=20,
                    help="number of streams per mode")
    ap.add_argument("--split", choices=("val", "val_confirm"), default="val")
    ap.add_argument("--modes", default="normal,moderate_surge")
    ap.add_argument("--days", type=float, default=30.0)
    ap.add_argument("--drain-days", type=float, default=7.0)
    ap.add_argument("--out", default="", help="output markdown path (default: docs/results/phase8_diagnosis.md)")
    args = ap.parse_args()

    seeds = resolve_seeds(args.split, args.streams)
    modes = [m for m in args.modes.split(",") if m]

    from ml.los.predictor import LOSPredictor
    predictor = LOSPredictor.load()

    agent_path = args.agent or None
    print(f"Running diagnosis: {len(seeds)} streams x {len(modes)} modes, "
          f"policies: b1, h1, h3{', agent' if agent_path else ''}", flush=True)

    results = run_diagnosis(agent_path, seeds, modes, args.days, args.drain_days, predictor)
    diag = compute_diagnostics(results)
    report = format_report(diag, agent_path, args.split, args.streams)

    out_path = Path(args.out) if args.out else RESULTS_DIR / "phase8_diagnosis.md"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(report, encoding="utf-8")
    print(f"\nSaved report to: {out_path}")

    # Print summary to stdout
    for mode, by_policy in diag.items():
        print(f"\n=== {mode} ===")
        for name, d in by_policy.items():
            print(f"  {name:10s}  wt_wait={d['weighted_wait_mean']:8.1f}  "
                  f"still_waiting={d['still_waiting_mean']:5.1f}  "
                  f"wait_feasible_rate={d['wait_with_feasible_rate']:.4f}")
~~~

</details>

<a id="rl-evaluation-evaluate-py"></a>

## [rl/evaluation/evaluate.py](../rl/evaluation/evaluate.py)

Executes whole simulated episodes and aggregates waits, safety, utilization and return over patient streams.

<details><summary>Module constants and configured values</summary>

~~~python
RESULTS_DIR = Path(__file__).resolve().parents[2] / "experiments" / "results"
SUMMARY_KEYS = (
    "avg_wait_incl_unadmitted_min", "p90_wait_incl_unadmitted_min", "avg_wait_min",
    "icu_utilization", "step_down_utilization", "ward_utilization",
    "overall_bed_utilization", "bed_turnover_per_bed_per_day",
    "patients_still_waiting", "peak_waiting_queue",
    "acuity_weighted_avg_wait_min", "critical_avg_wait_min", "low_acuity_isolation_avg_wait_min",
)
~~~

</details>

**[wait_group_metrics](../rl/evaluation/evaluate.py#L44)**

~~~python
wait_group_metrics(patients, as_of, weights=None) -> Dict[str, Any]
~~~

Waiting-time metrics that depend on WHO waited (all censored at `as_of`: a patient
never admitted counts as waiting until then, identically for every policy).

<details><summary>Follow the implementation</summary>

~~~python
def wait_group_metrics(patients, as_of, weights=None) -> Dict[str, Any]:
    """Waiting-time metrics that depend on WHO waited (all censored at `as_of`: a patient
    never admitted counts as waiting until then, identically for every policy).

    acuity_weighted_avg_wait_min   sum(w * wait) / sum(w): the training objective
    critical_avg_wait_min          acuity 4-5
    low_acuity_isolation_avg_wait_min   acuity 1-2 needing isolation (None if none exist)"""
    weights = weights or DEFAULT_ACUITY_WEIGHTS
    rows = []
    for p in patients:
        if p.arrival_time > as_of:
            continue
        end = p.admission_time if p.admission_time is not None else as_of
        rows.append((p, max((end - p.arrival_time).total_seconds() / 60.0, 0.0)))

    def mean(selected):
        return round(sum(w for _, w in selected) / len(selected), 2) if selected else None

    total_w = sum(weights[p.admission_acuity or p.acuity] for p, _ in rows)
    weighted = (sum(weights[p.admission_acuity or p.acuity] * w for p, w in rows) / total_w) if total_w else 0.0
    return {
        "acuity_weighted_avg_wait_min": round(weighted, 2),
        "critical_avg_wait_min": mean([r for r in rows if (r[0].admission_acuity or r[0].acuity) >= 4]),
        "low_acuity_isolation_avg_wait_min": mean(
            [r for r in rows if (r[0].admission_acuity or r[0].acuity) <= 2 and r[0].isolation_required]),
    }
~~~

</details>

**[evaluate_policy](../rl/evaluation/evaluate.py#L72)**

~~~python
evaluate_policy(policy: Policy, patients: Sequence, *, drain_days: float=7.0, los_predictor: Any=None, name: str='policy', data_dir: Optional[str]=None, record_actions: bool=False, observation_version: int=1, shortage_scenario: Optional[str]=None, isolation_overflow: bool=False) -> Dict[str, Any]
~~~

Run one episode over `patients` and return the standard metrics.

<details><summary>Follow the implementation</summary>

~~~python
def evaluate_policy(policy: Policy, patients: Sequence, *, drain_days: float = 7.0,
                    los_predictor: Any = None, name: str = "policy",
                    data_dir: Optional[str] = None,
                    record_actions: bool = False,
                    observation_version: int = 1,
                    shortage_scenario: Optional[str] = None,
                    isolation_overflow: bool = False) -> Dict[str, Any]:
    """Run one episode over `patients` and return the standard metrics.

    The episode lasts until `drain_days` after the last arrival; patients still
    waiting then are reported as such. Utilization is measured between the first and
    last arrival (same window as experiments/run_experiment.py).

    record_actions=True adds result['action_counts']: for each acuity '1'..'5' how often
    each action [ICU, STEP_DOWN, WARD, WAIT] was chosen (what the policy actually does)."""
    arrivals = [p.arrival_time for p in patients]
    start, last = min(arrivals), max(arrivals)
    horizon_days = (last - start).total_seconds() / 86400 + drain_days

    collector = MetricsCollector(window_start=start, window_end=last)
    obs_ver = getattr(policy, "observation_version", observation_version)
    env = CareGridHospitalEnv(data_dir=data_dir, max_episode_days=horizon_days,
                              los_predictor=los_predictor,
                              observation_version=obs_ver,
                              isolation_overflow=isolation_overflow)
    obs, _ = env.reset(seed=0, options={"patients": list(patients),
                                        "on_tick": collector.on_tick,
                                        "shortage_scenario": shortage_scenario})
    total_reward, decisions, invalid = 0.0, 0, 0
    action_counts = {str(a): [0, 0, 0, 0] for a in range(1, 6)}
    wait_with_feasible_bed = 0
    wait_with_feasible_by_acuity = {str(a): 0 for a in range(1, 6)}
    while True:
        action = policy(obs, env)
        if record_actions and env.current_patient is not None:
            action_counts[str(env.current_patient.acuity)][int(action)] += 1
            if int(action) == 3 and env.valid_actions()[:3].any():
                wait_with_feasible_bed += 1
                wait_with_feasible_by_acuity[str(env.current_patient.acuity)] += 1
        obs, reward, terminated, truncated, info = env.step(action)
        total_reward += reward
        decisions += 1
        invalid += info.get("invalid_reason") is not None
        if terminated or truncated:
            break
    as_of = start + timedelta(days=horizon_days)
    metrics = compute_metrics(env.engine, collector, as_of=as_of)
    metrics.update(wait_group_metrics(env.engine.patients.values(), as_of))
    result = {
        "policy": name,
        "decisions": decisions,
        "invalid_actions": int(invalid),
        "episode_return": round(total_reward, 3),
        "metrics": metrics,
    }
    if record_actions:
        result["action_counts"] = action_counts
        result["wait_with_feasible_bed"] = wait_with_feasible_bed
        result["wait_with_feasible_by_acuity"] = wait_with_feasible_by_acuity
    env.close()
    return result
~~~

</details>

**[evaluate_on_streams](../rl/evaluation/evaluate.py#L135)**

~~~python
evaluate_on_streams(policy: Policy, *, seeds: Sequence[int]=tuple(EVAL_SEEDS[:5]), days: float=30.0, mode: str='normal', drain_days: float=7.0, los_predictor: Any=None, name: str='policy', observation_version: int=1) -> Dict[str, Any]
~~~

Evaluate on several held-out patient streams and aggregate (mean, std).

<details><summary>Follow the implementation</summary>

~~~python
def evaluate_on_streams(policy: Policy, *, seeds: Sequence[int] = tuple(EVAL_SEEDS[:5]),
                        days: float = 30.0, mode: str = "normal", drain_days: float = 7.0,
                        los_predictor: Any = None, name: str = "policy",
                        observation_version: int = 1) -> Dict[str, Any]:
    """Evaluate on several held-out patient streams and aggregate (mean, std)."""
    runs: List[Dict[str, Any]] = []
    for seed in seeds:
        stream = generate_stream(seed, days=days, mode=mode)
        run = evaluate_policy(policy, stream, drain_days=drain_days,
                              los_predictor=los_predictor, name=name,
                              observation_version=observation_version)
        run["stream_seed"] = int(seed)
        runs.append(run)

    def agg(values):
        arr = np.array([v for v in values if v is not None], dtype=float)
        if arr.size == 0:
            return {"mean": None, "std": None}
        return {"mean": round(float(arr.mean()), 4), "std": round(float(arr.std()), 4)}

    summary = {k: agg(r["metrics"][k] for r in runs) for k in SUMMARY_KEYS}
    summary["episode_return"] = agg(r["episode_return"] for r in runs)
    summary["invalid_actions"] = agg(r["invalid_actions"] for r in runs)
    summary["constraint_violations"] = agg(
        r["metrics"]["constraint_violations"]["total"] for r in runs)
    return {"policy": name, "mode": mode, "days": days, "streams": len(runs),
            "summary": summary, "runs": runs}
~~~

</details>

**[main](../rl/evaluation/evaluate.py#L164)**

~~~python
main() -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def main() -> None:
    ap = argparse.ArgumentParser(description="Evaluate a baseline policy on held-out streams")
    ap.add_argument("--policy", choices=sorted(BASELINES), default="rule_based")
    ap.add_argument("--mode", choices=MODES, default="normal")
    ap.add_argument("--days", type=float, default=30.0)
    ap.add_argument("--streams", type=int, default=5, help="number of held-out streams")
    ap.add_argument("--save", action="store_true", help="write JSON to experiments/results/")
    args = ap.parse_args()

    seeds = list(EVAL_SEEDS)[:args.streams]
    result = evaluate_on_streams(BASELINES[args.policy](), seeds=seeds, days=args.days,
                                 mode=args.mode, name=args.policy)
    print(f"Policy: {args.policy} | scenario: {args.mode} | {args.days:g} days | "
          f"{result['streams']} held-out streams (seeds {seeds[0]}..{seeds[-1]})")
    for key, v in result["summary"].items():
        if v["mean"] is None:
            print(f"  {key:34s} {'n/a':>12s}")
        else:
            print(f"  {key:34s} {v['mean']:>12.3f}  (std {v['std']:.3f})")
    if args.save:
        RESULTS_DIR.mkdir(parents=True, exist_ok=True)
        out = RESULTS_DIR / f"eval__{args.policy}__{args.mode}__{datetime.now():%Y%m%d_%H%M%S}.json"
        out.write_text(json.dumps(result, indent=2))
        print(f"Saved: {out}")
~~~

</details>

<a id="rl-evaluation-policies-py"></a>

## [rl/evaluation/policies.py](../rl/evaluation/policies.py)

Implements the baseline ladder, model adapters, masked selection and safety wrapper.

<details><summary>Module constants and configured values</summary>

~~~python
Policy = Callable[[np.ndarray, CareGridHospitalEnv], int]
BASELINES = {
    "rule_based": lambda: rule_based_policy,
    "b1": lambda: rule_based_policy,                       # alias used in reports
    "h1_lowest_tier": lambda: lowest_tier_first_policy,
    "h2_protect_isolation": lambda: protect_isolation_policy,
    "h3_combined": lambda: combined_heuristic_policy,
    "always_wait": lambda: always_wait_policy,
    "random": lambda: make_random_policy(0),
}
~~~

</details>

**[rule_based_policy](../rl/evaluation/policies.py#L19)**

~~~python
rule_based_policy(obs: np.ndarray, env: CareGridHospitalEnv) -> int
~~~

Baseline B1: the strict rule table, executed through the environment.
Reproduces SimulationEngine.run() exactly (tested).

<details><summary>Follow the implementation</summary>

~~~python
def rule_based_policy(obs: np.ndarray, env: CareGridHospitalEnv) -> int:
    """Baseline B1: the strict rule table, executed through the environment.
    Reproduces SimulationEngine.run() exactly (tested)."""
    decision = decide_bed(env.current_patient, env.state)
    if decision is None:
        return WAIT_ACTION
    return BED_ACTIONS.index(env.state.beds[decision.bed_id].bed_type)
~~~

</details>

**[always_wait_policy](../rl/evaluation/policies.py#L28)**

~~~python
always_wait_policy(obs: np.ndarray, env: CareGridHospitalEnv) -> int
~~~

Sanity floor: never admits anyone.

<details><summary>Follow the implementation</summary>

~~~python
def always_wait_policy(obs: np.ndarray, env: CareGridHospitalEnv) -> int:
    """Sanity floor: never admits anyone."""
    return WAIT_ACTION
~~~

</details>

**[make_random_policy](../rl/evaluation/policies.py#L33)**

~~~python
make_random_policy(seed: int=0) -> Policy
~~~

Sanity floor: uniformly random action (invalid choices are rejected safely).

<details><summary>Follow the implementation</summary>

~~~python
def make_random_policy(seed: int = 0) -> Policy:
    """Sanity floor: uniformly random action (invalid choices are rejected safely)."""
    rng = np.random.default_rng(seed)
    return lambda obs, env: int(rng.integers(4))
~~~

</details>

**[model_policy](../rl/evaluation/policies.py#L39)**

~~~python
model_policy(model) -> Policy
~~~

Wraps any trained model with `predict(obs, deterministic=True)` (e.g. a
Stable-Baselines3 DQN) as a policy.

<details><summary>Follow the implementation</summary>

~~~python
def model_policy(model) -> Policy:
    """Wraps any trained model with `predict(obs, deterministic=True)` (e.g. a
    Stable-Baselines3 DQN) as a policy."""
    return lambda obs, env: int(np.asarray(model.predict(obs, deterministic=True)[0]).reshape(-1)[0])
~~~

</details>

**[_first_feasible](../rl/evaluation/policies.py#L45)**

~~~python
_first_feasible(env: CareGridHospitalEnv, tiers) -> int
~~~

Index of the first bed tier that can take the current patient right now, else WAIT.

<details><summary>Follow the implementation</summary>

~~~python
def _first_feasible(env: CareGridHospitalEnv, tiers) -> int:
    """Index of the first bed tier that can take the current patient right now, else WAIT."""
    patient = env.current_patient
    for tier in tiers:
        decision, _ = allocation_for_bed_type(patient, env.state, tier)
        if decision is not None:
            return BED_ACTIONS.index(tier)
    return WAIT_ACTION
~~~

</details>

**[lowest_tier_first_policy](../rl/evaluation/policies.py#L55)**

~~~python
lowest_tier_first_policy(obs: np.ndarray, env: CareGridHospitalEnv) -> int
~~~

Heuristic H1: try the acceptable tiers cheapest-first (the REVERSE of the rule
table's order), so scarce ICU beds stay free for patients who need them.

<details><summary>Follow the implementation</summary>

~~~python
def lowest_tier_first_policy(obs: np.ndarray, env: CareGridHospitalEnv) -> int:
    """Heuristic H1: try the acceptable tiers cheapest-first (the REVERSE of the rule
    table's order), so scarce ICU beds stay free for patients who need them."""
    return _first_feasible(env, list(reversed(candidate_bed_types(env.current_patient.acuity))))
~~~

</details>

**[protect_isolation_policy](../rl/evaluation/policies.py#L61)**

~~~python
protect_isolation_policy(obs: np.ndarray, env: CareGridHospitalEnv) -> int
~~~

Heuristic H2: rule-table order, except an acuity-3 isolation patient may only use
a step-down bed, never one of the very few ward isolation beds (those are the only
place acuity 1-2 isolation patients can go).

<details><summary>Follow the implementation</summary>

~~~python
def protect_isolation_policy(obs: np.ndarray, env: CareGridHospitalEnv) -> int:
    """Heuristic H2: rule-table order, except an acuity-3 isolation patient may only use
    a step-down bed, never one of the very few ward isolation beds (those are the only
    place acuity 1-2 isolation patients can go)."""
    patient = env.current_patient
    if patient.acuity == 3 and patient.isolation_required:
        return _first_feasible(env, ["STEP_DOWN"])
    return _first_feasible(env, candidate_bed_types(patient.acuity))
~~~

</details>

**[combined_heuristic_policy](../rl/evaluation/policies.py#L71)**

~~~python
combined_heuristic_policy(obs: np.ndarray, env: CareGridHospitalEnv) -> int
~~~

Heuristic H3 = H1 (cheapest tier first) + the H2 isolation override.

<details><summary>Follow the implementation</summary>

~~~python
def combined_heuristic_policy(obs: np.ndarray, env: CareGridHospitalEnv) -> int:
    """Heuristic H3 = H1 (cheapest tier first) + the H2 isolation override."""
    patient = env.current_patient
    if patient.acuity == 3 and patient.isolation_required:
        return _first_feasible(env, ["STEP_DOWN"])
    return _first_feasible(env, list(reversed(candidate_bed_types(patient.acuity))))
~~~

</details>

**[masked_greedy_policy](../rl/evaluation/policies.py#L79)**

~~~python
masked_greedy_policy(q_fn: Callable[[np.ndarray], np.ndarray]) -> Policy
~~~

Greedy policy over Q-values with the hard-rule mask applied: invalid actions can
never be chosen (WAIT is always valid, so a choice always exists). `q_fn(obs)` must
return the 4 action values; see rl/agents/sb3_utils.py for a Stable-Baselines3 model.

<details><summary>Follow the implementation</summary>

~~~python
def masked_greedy_policy(q_fn: Callable[[np.ndarray], np.ndarray]) -> Policy:
    """Greedy policy over Q-values with the hard-rule mask applied: invalid actions can
    never be chosen (WAIT is always valid, so a choice always exists). `q_fn(obs)` must
    return the 4 action values; see rl/agents/sb3_utils.py for a Stable-Baselines3 model."""
    def policy(obs: np.ndarray, env: CareGridHospitalEnv) -> int:
        q = np.array(q_fn(obs), dtype=float).reshape(-1)
        q[~env.valid_actions()] = -np.inf
        return int(np.argmax(q))
    return policy
~~~

</details>

**[safe_policy](../rl/evaluation/policies.py#L102)**

~~~python
safe_policy(base_policy: Policy, layer) -> Policy
~~~

Wrap any policy with a SafetyLayer: the layer validates (and may override)
each decision before it reaches the environment.

<details><summary>Follow the implementation</summary>

~~~python
def safe_policy(base_policy: Policy, layer) -> Policy:
    """Wrap any policy with a SafetyLayer: the layer validates (and may override)
    each decision before it reaches the environment.

    The wrapped policy has the same (obs, env) -> action signature as any other policy.
    After running an episode, check ``layer.override_rate`` and ``layer.stats``.
    """
    def policy(obs: np.ndarray, env: CareGridHospitalEnv) -> int:
        proposed = base_policy(obs, env)
        patient = env.current_patient
        state = env.state
        if patient is None or state is None:
            return proposed
        decision = layer.review(patient, state, proposed, env=env)
        return decision.final_action
    policy.observation_version = getattr(base_policy, "observation_version", 1)
    return policy
~~~

</details>

<a id="safety---init---py"></a>

## [safety/__init__.py](../safety/__init__.py)

Package initializer. Its declarations and exports appear below.

~~~python
"""
CareGrid Safety Layer: independent safety validation for allocation decisions.

This package provides a safety layer that validates and optionally overrides
allocation decisions made by any policy (rule-based, heuristic, or RL agent).
It is intentionally independent of simulator/hospital/allocation_rules.py:
the constraints are derived from clinical documentation and the audit module.

No torch or SB3 imports at module level.
"""
~~~

<a id="safety-events-py"></a>

## [safety/events.py](../safety/events.py)

Represents a safety review result and its serializable audit entry.

### [SafetyDecision](../safety/events.py#L14)

Result of SafetyLayer.review().

Fields and defaults

~~~python
proposed_action: int
final_action: int
status: str  # "APPROVED" or "OVERRIDDEN"
reason_codes: List[str] = field(default_factory=list)
fallback_used: bool = False
guardrail_triggered: Optional[str] = None  # e.g. "G1_CRITICAL_WAIT", "G2_MAX_WAIT"
~~~

**[SafetyDecision.was_overridden](../safety/events.py#L24)**

~~~python
SafetyDecision.was_overridden(self) -> bool
~~~

<details><summary>Follow the implementation</summary>

~~~python
@property
def was_overridden(self) -> bool:
    return self.status == "OVERRIDDEN"
~~~

</details>

### [AuditRecord](../safety/events.py#L29)

Flat dict-shaped record for the future backend audit log.

Fields and defaults

~~~python
timestamp: Optional[datetime] = None
patient_id: str = ""
patient_acuity: int = 0
proposed_action: int = 0
final_action: int = 0
status: str = ""
reason_codes: str = ""  # comma-joined
fallback_used: bool = False
guardrail_triggered: str = ""
~~~

**[AuditRecord.to_dict](../safety/events.py#L41)**

~~~python
AuditRecord.to_dict(self) -> Dict[str, Any]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def to_dict(self) -> Dict[str, Any]:
    return {
        "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        "patient_id": self.patient_id,
        "patient_acuity": self.patient_acuity,
        "proposed_action": self.proposed_action,
        "final_action": self.final_action,
        "status": self.status,
        "reason_codes": self.reason_codes,
        "fallback_used": self.fallback_used,
        "guardrail_triggered": self.guardrail_triggered,
    }
~~~

</details>

<a id="safety-layer-py"></a>

## [safety/layer.py](../safety/layer.py)

Reviews each proposal, applies guardrails and records override counters.

<details><summary>Module constants and configured values</summary>

~~~python
DEFAULT_MAX_WAIT_HOURS: Dict[int, float] = {
    5: 2.0,    # Critical: max 2 hours
    4: 6.0,    # High: max 6 hours
    3: 24.0,   # Medium: max 24 hours
    2: 72.0,   # Low: max 72 hours
    1: 72.0,   # Minimal: max 72 hours
}
~~~

</details>

### [SafetyConfig](../safety/layer.py#L44)

Configuration for the safety layer.

Fields and defaults

~~~python
fallback: str = "h3"
guardrails: bool = True
critical_acuity: int = 4
max_wait_hours: Dict[int, float] = field(
    default_factory=lambda: dict(DEFAULT_MAX_WAIT_HOURS))
~~~

### [SafetyLayer](../safety/layer.py#L65)

Validates and optionally overrides allocation decisions.

**[SafetyLayer.__init__](../safety/layer.py#L75)**

~~~python
SafetyLayer.__init__(self, config: Optional[SafetyConfig]=None)
~~~

Returns None on normal completion.

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self, config: Optional[SafetyConfig] = None):
    self.config = config or SafetyConfig()
    # Counters
    self.stats: Dict[str, int] = Counter()
    self.audit_records: List[Dict[str, Any]] = []
~~~

</details>

**[SafetyLayer.reset_stats](../safety/layer.py#L81)**

~~~python
SafetyLayer.reset_stats(self) -> None
~~~

Reset counters and audit records (e.g. between episodes).

<details><summary>Follow the implementation</summary>

~~~python
def reset_stats(self) -> None:
    """Reset counters and audit records (e.g. between episodes)."""
    self.stats = Counter()
    self.audit_records = []
~~~

</details>

**[SafetyLayer._get_fallback_action](../safety/layer.py#L86)**

~~~python
SafetyLayer._get_fallback_action(self, patient, state, env=None) -> int
~~~

Compute the fallback action using the configured heuristic.

<details><summary>Follow the implementation</summary>

~~~python
def _get_fallback_action(self, patient, state, env=None) -> int:
    """Compute the fallback action using the configured heuristic.

    This is intentionally independent of allocation_rules.py — it uses the
    env's valid_actions() mask when available, otherwise checks feasibility
    via safety.rules directly.
    """
    if env is not None:
        # Use the environment's valid_actions for the fallback heuristic
        from rl.evaluation.policies import (combined_heuristic_policy,
                                            rule_based_policy)
        if self.config.fallback == "b1":
            return rule_based_policy(None, env)
        else:
            return combined_heuristic_policy(None, env)

    # Without env, use safety.rules to find feasible actions
    feasible = feasible_actions(patient, state)
    bed_actions = [a for a in feasible if a != WAIT_ACTION]
    if not bed_actions:
        return WAIT_ACTION

    if self.config.fallback == "h3":
        # H3: lowest tier first (reversed order), with isolation protection
        # For acuity 3 isolation patients, only STEP_DOWN
        if patient.acuity == 3 and patient.isolation_required:
            return 1 if 1 in bed_actions else WAIT_ACTION  # STEP_DOWN
        # Reverse order: WARD(2) -> STEP_DOWN(1) -> ICU(0) — cheapest first
        for a in reversed(bed_actions):
            return a
    else:
        # B1: rule-table order (highest tier first)
        return bed_actions[0]

    return WAIT_ACTION
~~~

</details>

**[SafetyLayer._patient_wait_hours](../safety/layer.py#L122)**

~~~python
SafetyLayer._patient_wait_hours(self, patient, state) -> float
~~~

Hours the patient has been waiting (0 if just arrived).

<details><summary>Follow the implementation</summary>

~~~python
def _patient_wait_hours(self, patient, state) -> float:
    """Hours the patient has been waiting (0 if just arrived)."""
    if state.current_time is None or patient.arrival_time is None:
        return 0.0
    delta = (state.current_time - patient.arrival_time).total_seconds()
    return max(delta / 3600.0, 0.0)
~~~

</details>

**[SafetyLayer.review](../safety/layer.py#L129)**

~~~python
SafetyLayer.review(self, patient, state, proposed_action: int, env=None) -> SafetyDecision
~~~

Validate a proposed action and return the safety decision.

<details><summary>Follow the implementation</summary>

~~~python
def review(
    self,
    patient,
    state,
    proposed_action: int,
    env=None,
) -> SafetyDecision:
    """Validate a proposed action and return the safety decision.

    Parameters
    ----------
    patient : Patient
    state : HospitalState
    proposed_action : int
        The action proposed by the policy (0-3).
    env : CareGridHospitalEnv, optional
        If available, used for fallback heuristic computation.

    Returns
    -------
    SafetyDecision
        Contains proposed_action, final_action, status, reason_codes, etc.
    """
    self.stats["reviewed"] += 1
    decision = SafetyDecision(
        proposed_action=proposed_action,
        final_action=proposed_action,
        status="APPROVED",
    )

    # --- Hard constraint check ---
    hard_violations = check_hard_constraints(patient, state, proposed_action)
    if hard_violations:
        decision.reason_codes = hard_violations
        # Override with fallback
        fallback_action = self._get_fallback_action(patient, state, env)
        # Re-validate the fallback
        fb_violations = check_hard_constraints(patient, state, fallback_action)
        if fb_violations:
            fallback_action = WAIT_ACTION  # ultimate safe default
        decision.final_action = fallback_action
        decision.status = "OVERRIDDEN"
        decision.fallback_used = True
        self.stats["overridden"] += 1
        self.stats[f"overridden_acuity_{patient.acuity}"] += 1
        for rc in hard_violations:
            self.stats[f"reason_{rc}"] += 1

    # --- Soft guardrails (only when enabled and action was approved so far) ---
    if self.config.guardrails and decision.status == "APPROVED":
        override_reason = self._check_guardrails(patient, state, proposed_action)
        if override_reason:
            fallback_action = self._get_fallback_action(patient, state, env)
            # Re-validate fallback
            fb_violations = check_hard_constraints(patient, state, fallback_action)
            if fb_violations:
                fallback_action = WAIT_ACTION

            # Only override if fallback is different and not WAIT
            # (guardrails fire to prevent unnecessary WAIT, so overriding to WAIT is pointless)
            if fallback_action != proposed_action and fallback_action != WAIT_ACTION:
                decision.final_action = fallback_action
                decision.status = "OVERRIDDEN"
                decision.fallback_used = True
                decision.guardrail_triggered = override_reason
                self.stats["overridden"] += 1
                self.stats[f"overridden_acuity_{patient.acuity}"] += 1
                self.stats[f"guardrail_{override_reason}"] += 1

    # Record audit
    record = AuditRecord(
        timestamp=state.current_time,
        patient_id=patient.patient_id,
        patient_acuity=patient.acuity,
        proposed_action=proposed_action,
        final_action=decision.final_action,
        status=decision.status,
        reason_codes=",".join(decision.reason_codes),
        fallback_used=decision.fallback_used,
        guardrail_triggered=decision.guardrail_triggered or "",
    )
    self.audit_records.append(record.to_dict())

    return decision
~~~

</details>

**[SafetyLayer._check_guardrails](../safety/layer.py#L214)**

~~~python
SafetyLayer._check_guardrails(self, patient, state, action: int) -> Optional[str]
~~~

Check soft guardrails G1/G2. Returns reason string or None.

<details><summary>Follow the implementation</summary>

~~~python
def _check_guardrails(self, patient, state, action: int) -> Optional[str]:
    """Check soft guardrails G1/G2. Returns reason string or None."""
    if action != WAIT_ACTION:
        return None  # guardrails only fire on WAIT decisions

    # Check if any bed action is feasible
    has_feasible = any(
        is_action_feasible(patient, state, a)
        for a in (0, 1, 2)
    )
    if not has_feasible:
        return None  # no feasible alternative, WAIT is the only option

    # G1: Critical patient should not wait when feasible beds exist
    if patient.acuity >= self.config.critical_acuity:
        return "G1_CRITICAL_WAIT"

    # G2: Patient exceeding max wait time
    wait_hours = self._patient_wait_hours(patient, state)
    max_hours = self.config.max_wait_hours.get(patient.acuity, float("inf"))
    if wait_hours >= max_hours:
        return "G2_MAX_WAIT"

    return None
~~~

</details>

**[SafetyLayer.override_rate](../safety/layer.py#L240)**

~~~python
SafetyLayer.override_rate(self) -> float
~~~

Fraction of reviewed decisions that were overridden.

<details><summary>Follow the implementation</summary>

~~~python
@property
def override_rate(self) -> float:
    """Fraction of reviewed decisions that were overridden."""
    reviewed = self.stats.get("reviewed", 0)
    if reviewed == 0:
        return 0.0
    return self.stats.get("overridden", 0) / reviewed
~~~

</details>

<a id="safety-rules-py"></a>

## [safety/rules.py](../safety/rules.py)

Independently enumerates hard reasons a tier cannot be allocated.

<details><summary>Module constants and configured values</summary>

~~~python
BED_TIERS = {0: "ICU", 1: "STEP_DOWN", 2: "WARD"}
WAIT_ACTION = 3
VALID_ACTIONS = {0, 1, 2, 3}
ACUITY_TO_ALLOWED_TIERS: Dict[int, frozenset] = {
    5: frozenset({"ICU"}),
    4: frozenset({"ICU", "STEP_DOWN"}),
    3: frozenset({"STEP_DOWN", "WARD"}),
    2: frozenset({"WARD"}),
    1: frozenset({"WARD"}),
}
~~~

</details>

**[check_hard_constraints](../safety/rules.py#L39)**

~~~python
check_hard_constraints(patient, state, action: int) -> List[str]
~~~

Return a list of reason codes for every hard constraint violated.

<details><summary>Follow the implementation</summary>

~~~python
def check_hard_constraints(
    patient,
    state,
    action: int,
) -> List[str]:
    """Return a list of reason codes for every hard constraint violated.

    An empty list means the proposed action passes all hard checks.
    WAIT always returns an empty list.

    Parameters
    ----------
    patient : simulator.patients.patient.Patient
        The patient being allocated.
    state : simulator.hospital.state.HospitalState
        Current hospital state (beds, equipment, queues).
    action : int
        Proposed action: 0=ICU, 1=STEP_DOWN, 2=WARD, 3=WAIT.
    """
    reasons: List[str] = []

    # H1: action range
    if action not in VALID_ACTIONS:
        reasons.append("ACTION_OUT_OF_RANGE")
        return reasons  # can't check further without a valid action

    # WAIT is always safe from a hard-constraint perspective
    if action == WAIT_ACTION:
        return reasons

    # H2: tier compatibility with acuity
    tier = BED_TIERS.get(action)
    if tier is None:
        reasons.append("ACTION_OUT_OF_RANGE")
        return reasons

    allowed = ACUITY_TO_ALLOWED_TIERS.get(patient.acuity)
    if allowed is None:
        reasons.append("TIER_NOT_ALLOWED")  # unknown acuity
        return reasons
    if tier not in allowed:
        reasons.append("TIER_NOT_ALLOWED")

    # H3: bed availability
    beds_of_tier = [b for b in state.beds.values()
                    if b.bed_type == tier and b.status == "AVAILABLE"]
    if not beds_of_tier:
        reasons.append("NO_FREE_BED")
        return reasons  # no point checking isolation on non-existent beds

    # H4: isolation requirement
    if patient.isolation_required:
        iso_beds = [b for b in beds_of_tier if b.isolation_capable]
        if not iso_beds:
            reasons.append("ISOLATION_BED_REQUIRED")

    # H5: ventilator requirement
    if patient.ventilator_required:
        vents = [e for e in state.equipment.values()
                 if e.type == "VENTILATOR" and e.status == "AVAILABLE"]
        if not vents:
            reasons.append("NO_VENTILATOR")

    return reasons
~~~

</details>

**[is_action_feasible](../safety/rules.py#L105)**

~~~python
is_action_feasible(patient, state, action: int) -> bool
~~~

True if the action violates no hard constraints.

<details><summary>Follow the implementation</summary>

~~~python
def is_action_feasible(patient, state, action: int) -> bool:
    """True if the action violates no hard constraints."""
    return len(check_hard_constraints(patient, state, action)) == 0
~~~

</details>

**[feasible_actions](../safety/rules.py#L110)**

~~~python
feasible_actions(patient, state) -> List[int]
~~~

Return all actions that pass hard checks (WAIT is always included).

<details><summary>Follow the implementation</summary>

~~~python
def feasible_actions(patient, state) -> List[int]:
    """Return all actions that pass hard checks (WAIT is always included)."""
    return [a for a in sorted(VALID_ACTIONS)
            if is_action_feasible(patient, state, a)]
~~~

</details>

<a id="rl-marl---init---py"></a>

## [rl/marl/__init__.py](../rl/marl/__init__.py)

Package initializer. Its declarations and exports appear below.

~~~python
"""
CareGrid Multi-Agent Reinforcement Learning (MARL) package.

Implements 3-agent hierarchical coordination:
  - Surge Agent (Macro): decides hospital operating mode (NORMAL vs SURGE).
  - Resource Manager Agent (Meso): manages bed cleaning speed, ventilator
    mobilization, and critical-care staff floating.
  - Bed Agent (Micro): executes bed assignments under active mode & supply.
"""
from rl.marl.multi_agent_env import CareGridMAEnv
from rl.marl.resource_agent import ResourceManagerAgent
from rl.marl.surge_agent import SurgeAgent

__all__ = ["CareGridMAEnv", "SurgeAgent", "ResourceManagerAgent"]
~~~

<a id="rl-marl-evaluate-marl-py"></a>

## [rl/marl/evaluate_marl.py](../rl/marl/evaluate_marl.py)

Runs matched scenario benchmarks and explicitly reviews micro decisions for safety.

<details><summary>Module constants and configured values</summary>

~~~python
REPO_ROOT = Path(__file__).resolve().parents[2]
~~~

</details>

**[_make_dqn_safe_policy](../rl/marl/evaluate_marl.py#L56)**

~~~python
_make_dqn_safe_policy(bed_policy: NumpyQPolicy)
~~~

Wrap the exported bed policy in masked greedy selection and independent safety review.

Return expressions

~~~python
wrapped
~~~

<details><summary>Follow the implementation</summary>

~~~python
def _make_dqn_safe_policy(bed_policy: NumpyQPolicy):
    base = masked_greedy_policy(lambda o: bed_policy.q_values(o))
    base.observation_version = 2
    layer = SafetyLayer(SafetyConfig(fallback="h3", guardrails=True))
    wrapped = safe_policy(base, layer)
    wrapped.observation_version = 2
    return wrapped
~~~

</details>

**[evaluate_marl_episode](../rl/marl/evaluate_marl.py#L65)**

~~~python
evaluate_marl_episode(patients: Sequence, bed_policy: NumpyQPolicy, surge_agent: SurgeAgent, resource_agent: ResourceManagerAgent, *, drain_days: float=7.0, los_predictor: Any=None, shortage_scenario: Optional[str]=None, isolation_overflow: bool=True, macro_interval: int=10, icu_reserve_ratio: float=0.2) -> Dict[str, Any]
~~~

Run one full episode of the 3-agent MARL + SafetyLayer on `patients`.

<details><summary>Follow the implementation</summary>

~~~python
def evaluate_marl_episode(
    patients: Sequence,
    bed_policy: NumpyQPolicy,
    surge_agent: SurgeAgent,
    resource_agent: ResourceManagerAgent,
    *,
    drain_days: float = 7.0,
    los_predictor: Any = None,
    shortage_scenario: Optional[str] = None,
    isolation_overflow: bool = True,
    macro_interval: int = 10,
    icu_reserve_ratio: float = 0.20,
) -> Dict[str, Any]:
    """Run one full episode of the 3-agent MARL + SafetyLayer on `patients`."""
    arrivals = [p.arrival_time for p in patients]
    start, last = min(arrivals), max(arrivals)
    horizon_days = (last - start).total_seconds() / 86400 + drain_days

    collector = MetricsCollector(window_start=start, window_end=last)
    env = CareGridHospitalEnv(
        max_episode_days=horizon_days,
        los_predictor=los_predictor,
        observation_version=2,
        isolation_overflow=isolation_overflow,
    )
    obs, _ = env.reset(
        seed=0,
        options={
            "patients": list(patients),
            "deterioration": True,
            "on_tick": collector.on_tick,
            "shortage_scenario": shortage_scenario,
        },
    )

    safety = SafetyLayer(SafetyConfig(fallback="h3", guardrails=True))
    total_reward = 0.0
    decisions = 0
    invalid = 0
    current_mode = 0
    surge_steps = 0

    coordinator = CareGridMAEnv(base_env=env, bed_policy=bed_policy, macro_interval=macro_interval)
    next_macro = 0
    while True:
        if decisions >= next_macro or coordinator._check_macro_interrupt(env.state, env.current_patient):
            current_mode = surge_agent.predict(coordinator._get_surge_obs())
            coordinator.current_mode = current_mode
            surge_steps += int(current_mode == MODE_SURGE)
            action = resource_agent.predict(coordinator.get_resource_obs(), valid_mask=coordinator.valid_resource_actions())
            coordinator._apply_resource_action(action)
            next_macro = decisions + macro_interval

        # Micro Bed Agent decision
        patient = env.current_patient
        valid_mask = env.valid_actions()
        if current_mode == MODE_SURGE and patient is not None and patient.acuity < 5 and env.state is not None:
            icu_beds = env.state.beds_by_type("ICU")
            free_icu = sum(b.status == "AVAILABLE" for b in icu_beds)
            if free_icu <= max(1, int(len(icu_beds) * icu_reserve_ratio)):
                valid_mask[0] = False

        proposed = bed_policy.best_action(obs, valid_mask=valid_mask)
        if patient is not None and env.state is not None:
            action = safety.review(patient, env.state, proposed, env=env).final_action
        else:
            action = proposed

        obs, reward, terminated, truncated, info = env.step(action)
        total_reward += reward
        decisions += 1
        invalid += info.get("invalid_reason") is not None
        if terminated or truncated:
            break

    as_of = start + timedelta(days=horizon_days)
    metrics = compute_metrics(env.engine, collector, as_of=as_of)
    metrics.update(wait_group_metrics(env.engine.patients.values(), as_of))
    interventions = dict(env.engine.resource_interventions) if env.engine else {}
    env.close()
    return {
        "policy": "marl_3agent_safe",
        "decisions": decisions,
        "invalid_actions": int(invalid),
        "episode_return": round(total_reward, 3),
        "metrics": metrics,
        "surge_epochs": surge_steps,
        "resource_interventions": interventions,
    }
~~~

</details>

**[_agg](../rl/marl/evaluate_marl.py#L156)**

~~~python
_agg(runs: List[Dict[str, Any]]) -> Dict[str, Any]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def _agg(runs: List[Dict[str, Any]]) -> Dict[str, Any]:
    keys = [
        "acuity_weighted_avg_wait_min",
        "avg_wait_incl_unadmitted_min",
        "critical_avg_wait_min",
        "low_acuity_isolation_avg_wait_min",
        "icu_utilization",
        "patients_still_waiting",
    ]
    out: Dict[str, Any] = {"n": len(runs)}
    for k in keys:
        vals = [r["metrics"].get(k) for r in runs if r["metrics"].get(k) is not None]
        out[k] = round(float(np.mean(vals)), 2) if vals else None
    out["invalid_actions"] = round(float(np.mean([r["invalid_actions"] for r in runs])), 2)
    out["violations"] = round(
        float(np.mean([r["metrics"]["constraint_violations"]["total"] for r in runs])), 2
    )
    return out
~~~

</details>

**[run_all_benchmarks](../rl/marl/evaluate_marl.py#L176)**

~~~python
run_all_benchmarks(n_streams: int=50, bed_model_path: str='models/serving/dqn_x6_obs_v2.npz', surge_model_path: str='models/serving/surge_agent.npz', resource_model_path: str='models/serving/resource_agent.npz') -> None
~~~

Load models, assemble paired demand and shortage scenarios, evaluate policies and report their aggregate differences.

<details><summary>Follow the implementation</summary>

~~~python
def run_all_benchmarks(
    n_streams: int = 50,
    bed_model_path: str = "models/serving/dqn_x6_obs_v2.npz",
    surge_model_path: str = "models/serving/surge_agent.npz",
    resource_model_path: str = "models/serving/resource_agent.npz",
) -> None:
    seeds = list(EVAL_SEEDS[:n_streams])
    los = LOSPredictor.load()
    bed_policy = NumpyQPolicy(bed_model_path)
    surge_agent = SurgeAgent.load(surge_model_path) if Path(surge_model_path).exists() else SurgeAgent()
    resource_agent = (
        ResourceManagerAgent.load(resource_model_path)
        if Path(resource_model_path).exists()
        else ResourceManagerAgent()
    )
    dqn_safe = _make_dqn_safe_policy(bed_policy)

    scenarios = [
        ("normal", "normal", None),
        ("moderate_surge", "moderate_surge", None),
        ("severe_surge", "severe_surge", None),
        ("icu_shortage", "normal", "icu_shortage"),
        ("equipment_shortage", "normal", "equipment_shortage"),
        ("staff_shortage", "normal", "staff_shortage"),
        ("combined_crisis", "moderate_surge", "combined_crisis"),
    ]

    all_runs: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
    summary: Dict[str, Dict[str, Any]] = {}

    for label, arrival_mode, shortage in scenarios:
        print(f"\n=== Benchmarking {label} ({n_streams} streams) ===")
        runs_by_pol: Dict[str, List[Dict[str, Any]]] = {
            "b1": [],
            "h1": [],
            "h3": [],
            "dqn_safe": [],
            "marl_3agent_safe": [],
        }
        for s in seeds:
            stream = generate_stream(int(s), days=30.0, mode=arrival_mode)
            runs_by_pol["b1"].append(
                evaluate_policy(rule_based_policy, stream, los_predictor=los, name="b1", shortage_scenario=shortage)
            )
            runs_by_pol["h1"].append(
                evaluate_policy(lowest_tier_first_policy, stream, los_predictor=los, name="h1", shortage_scenario=shortage)
            )
            runs_by_pol["h3"].append(
                evaluate_policy(combined_heuristic_policy, stream, los_predictor=los, name="h3", shortage_scenario=shortage)
            )
            runs_by_pol["dqn_safe"].append(
                evaluate_policy(dqn_safe, stream, los_predictor=los, name="dqn_safe", shortage_scenario=shortage)
            )
            runs_by_pol["marl_3agent_safe"].append(
                evaluate_marl_episode(
                    stream,
                    bed_policy,
                    surge_agent,
                    resource_agent,
                    los_predictor=los,
                    shortage_scenario=shortage,
                    isolation_overflow=True,
                )
            )

        all_runs[label] = runs_by_pol
        summary[label] = {p: _agg(r) for p, r in runs_by_pol.items()}
        # Paired bootstrap: MARL vs B1 and MARL vs dqn_safe on weighted wait
        marl_w = [r["metrics"]["acuity_weighted_avg_wait_min"] for r in runs_by_pol["marl_3agent_safe"]]
        b1_w = [r["metrics"]["acuity_weighted_avg_wait_min"] for r in runs_by_pol["b1"]]
        dqn_w = [r["metrics"]["acuity_weighted_avg_wait_min"] for r in runs_by_pol["dqn_safe"]]
        summary[label]["bootstrap_marl_vs_b1"] = paired_bootstrap([m - b for m, b in zip(marl_w, b1_w)])
        summary[label]["bootstrap_marl_vs_dqn"] = paired_bootstrap([m - d for m, d in zip(marl_w, dqn_w)])

        for p in ("b1", "h1", "h3", "dqn_safe", "marl_3agent_safe"):
            row = summary[label][p]
            print(
                f"  {p:16s} | weighted_wait={row['acuity_weighted_avg_wait_min']:7.1f} | "
                f"crit_wait={row['critical_avg_wait_min']:7.1f} | "
                f"still_wait={row['patients_still_waiting']:5.1f} | viol={row['violations']}"
            )

    # Save curated JSONs
    curated_dir = REPO_ROOT / "experiments" / "results" / "curated"
    docs_dir = REPO_ROOT / "docs" / "results"
    curated_dir.mkdir(parents=True, exist_ok=True)
    docs_dir.mkdir(parents=True, exist_ok=True)

    shortage_labels = ["icu_shortage", "equipment_shortage", "staff_shortage", "combined_crisis"]
    p10_summary = {k: summary[k] for k in shortage_labels}
    (curated_dir / "phase10_scenarios.json").write_text(json.dumps(p10_summary, indent=2), encoding="utf-8")
    (curated_dir / "marl_evaluation.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Write Markdown reports
    _write_md_report(
        docs_dir / "phase10_scenarios.md",
        f"Phase 10: Shortage Scenario Benchmark ({n_streams} Held-Out Evaluation Streams)",
        p10_summary,
    )
    _write_md_report(
        docs_dir / "marl_evaluation.md",
        f"3-Agent MARL Evaluation ({n_streams} Held-Out Evaluation Streams)",
        summary,
    )
    print("\nWrote phase10_scenarios and marl_evaluation reports to docs/results/ and experiments/results/curated/")
~~~

</details>

**[_write_md_report](../rl/marl/evaluate_marl.py#L283)**

~~~python
_write_md_report(path: Path, title: str, data: Dict[str, Any]) -> None
~~~

Format the scenario metrics and paired policy comparisons as Markdown tables.

<details><summary>Follow the implementation</summary>

~~~python
def _write_md_report(path: Path, title: str, data: Dict[str, Any]) -> None:
    lines = [f"# {title}", ""]
    for sc, sc_data in data.items():
        lines.append(f"## Scenario: `{sc}`")
        lines.append("")
        lines.append("| Policy | Weighted Wait (min) | Avg Wait (min) | Critical Wait (min) | Still Waiting | ICU Util | Violations |")
        lines.append("|---|---:|---:|---:|---:|---:|---:|")
        for p in ("b1", "h1", "h3", "dqn_safe", "marl_3agent_safe"):
            r = sc_data[p]
            lines.append(
                f"| `{p}` | {r['acuity_weighted_avg_wait_min']} | {r['avg_wait_incl_unadmitted_min']} | "
                f"{r['critical_avg_wait_min']} | {r['patients_still_waiting']} | {r['icu_utilization']} | {r['violations']} |"
            )
        boot_b1 = sc_data["bootstrap_marl_vs_b1"]
        boot_dqn = sc_data["bootstrap_marl_vs_dqn"]
        lines.append("")
        lines.append(
            f"- **MARL vs B1 (`acuity_weighted_avg_wait_min`)**: diff = `{boot_b1['mean']:.2f}` min "
            f"(95% CI `[{boot_b1['ci_low']:.2f}, {boot_b1['ci_high']:.2f}]`, win rate `{boot_b1['win_rate']*100:.1f}%`)"
        )
        lines.append(
            f"- **MARL vs DQN+Safety (`acuity_weighted_avg_wait_min`)**: diff = `{boot_dqn['mean']:.2f}` min "
            f"(95% CI `[{boot_dqn['ci_low']:.2f}, {boot_dqn['ci_high']:.2f}]`, win rate `{boot_dqn['win_rate']*100:.1f}%`)"
        )
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")
~~~

</details>

<a id="rl-marl-multi-agent-env-py"></a>

## [rl/marl/multi_agent_env.py](../rl/marl/multi_agent_env.py)

Schedules macro decisions, applies resource changes and executes micro decisions.

<details><summary>Module constants and configured values</summary>

~~~python
MODE_NORMAL = 0
MODE_SURGE = 1
~~~

</details>

### [CareGridMAEnv](../rl/marl/multi_agent_env.py#L37)

Three-agent hierarchical coordination environment.

Fields and defaults

~~~python
metadata = {"render_modes": ["human"]}
~~~

**[CareGridMAEnv.__init__](../rl/marl/multi_agent_env.py#L42)**

~~~python
CareGridMAEnv.__init__(self, base_env: Optional[CareGridHospitalEnv]=None, bed_policy: Optional[Any]=None, macro_interval: int=10, icu_reserve_ratio: float=0.2, resource_intervention_cost: float=0.05) -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def __init__(
    self,
    base_env: Optional[CareGridHospitalEnv] = None,
    bed_policy: Optional[Any] = None,
    macro_interval: int = 10,
    icu_reserve_ratio: float = 0.20,
    resource_intervention_cost: float = 0.05,
) -> None:
    super().__init__()
    self.env = base_env or CareGridHospitalEnv(observation_version=2)
    self.macro_interval = int(macro_interval)
    if self.macro_interval < 1:
        raise ValueError("macro_interval must be positive")
    self.icu_reserve_ratio = float(icu_reserve_ratio)
    self.resource_intervention_cost = float(resource_intervention_cost)

    # Bed policy (NumpyQPolicy or fallback)
    self.bed_policy = bed_policy
    if self.bed_policy is None:
        from rl.serving.service import DEFAULT_MODEL_PATH
        if DEFAULT_MODEL_PATH.exists():
            try:
                self.bed_policy = NumpyQPolicy(DEFAULT_MODEL_PATH)
            except Exception:
                self.bed_policy = None

    # Surge agent observation & action spaces
    # [icu_avail, step_down_avail, queue_log_norm, critical_share, tod_sin, tod_cos]
    self.observation_space = spaces.Box(
        low=0.0, high=1.0, shape=(6,), dtype=np.float32
    )
    self.action_space = spaces.Discrete(2)

    # Resource Manager observation & action spaces
    self.resource_observation_space = spaces.Box(
        low=0.0, high=1.0, shape=(8,), dtype=np.float32
    )
    self.resource_action_space = spaces.Discrete(4)

    self.current_mode = MODE_NORMAL
    self.episode_decisions = 0
    self.mode_history: list[int] = []
    self.resource_history: list[int] = []
~~~

</details>

**[CareGridMAEnv._get_surge_obs](../rl/marl/multi_agent_env.py#L86)**

~~~python
CareGridMAEnv._get_surge_obs(self) -> np.ndarray
~~~

Compute tier availability, log queue, critical share and cyclic time features.

<details><summary>Follow the implementation</summary>

~~~python
def _get_surge_obs(self) -> np.ndarray:
    state: HospitalState = self.env.state
    if state is None:
        return np.zeros(6, dtype=np.float32)

    icu_beds = state.beds_by_type("ICU")
    icu_avail = sum(b.status == "AVAILABLE" for b in icu_beds) / len(icu_beds) if icu_beds else 0.0

    sd_beds = state.beds_by_type("STEP_DOWN")
    sd_avail = sum(b.status == "AVAILABLE" for b in sd_beds) / len(sd_beds) if sd_beds else 0.0

    q_len = len(state.waiting_queue)
    q_norm = min(float(np.log1p(q_len)) / np.log1p(QUEUE_LOG_CAP), 1.0)

    waiting = state.waiting_queue
    if waiting and hasattr(self.env, "_patients"):
        crit = sum(self.env._patients[pid].acuity >= 4 for pid in waiting if pid in self.env._patients)
        crit_share = crit / len(waiting)
    else:
        crit_share = 0.0

    if state.current_time:
        hour = state.current_time.hour + state.current_time.minute / 60.0
        tod_sin = (np.sin(2.0 * np.pi * hour / 24.0) + 1.0) / 2.0
        tod_cos = (np.cos(2.0 * np.pi * hour / 24.0) + 1.0) / 2.0
    else:
        tod_sin, tod_cos = 0.5, 0.5

    return np.asarray(
        [icu_avail, sd_avail, q_norm, crit_share, tod_sin, tod_cos],
        dtype=np.float32,
    )
~~~

</details>

**[CareGridMAEnv.get_resource_obs](../rl/marl/multi_agent_env.py#L119)**

~~~python
CareGridMAEnv.get_resource_obs(self) -> np.ndarray
~~~

Build 8-feature observation vector for the Resource Manager Agent.

<details><summary>Follow the implementation</summary>

~~~python
def get_resource_obs(self) -> np.ndarray:
    """Build 8-feature observation vector for the Resource Manager Agent."""
    state: HospitalState = self.env.state
    if state is None:
        return np.zeros(8, dtype=np.float32)

    icu_beds = state.beds_by_type("ICU")
    icu_cleaning = len(state.cleaning_beds_by_type("ICU")) / len(icu_beds) if icu_beds else 0.0

    sd_beds = state.beds_by_type("STEP_DOWN")
    sd_cleaning = len(state.cleaning_beds_by_type("STEP_DOWN")) / len(sd_beds) if sd_beds else 0.0

    vents = [e for e in state.equipment.values() if e.type == "VENTILATOR"]
    vent_maint = len(state.maintenance_ventilators()) / len(vents) if vents else 0.0
    vent_avail = len(state.available_ventilators()) / len(vents) if vents else 0.0

    total_staff = len(state.staff)
    crit_staff = len(state.staff_by_skill("Critical-care")) / total_staff if total_staff else 0.0

    q_len = len(state.waiting_queue)
    q_norm = min(float(np.log1p(q_len)) / np.log1p(QUEUE_LOG_CAP), 1.0)

    waiting = state.waiting_queue
    if waiting and hasattr(self.env, "_patients"):
        crit = sum(self.env._patients[pid].acuity >= 4 for pid in waiting if pid in self.env._patients)
        crit_share = crit / len(waiting)
    else:
        crit_share = 0.0

    surge_flag = 1.0 if self.current_mode == MODE_SURGE else 0.0

    return np.asarray(
        [icu_cleaning, sd_cleaning, vent_maint, vent_avail, crit_staff, q_norm, crit_share, surge_flag],
        dtype=np.float32,
    )
~~~

</details>

**[CareGridMAEnv.valid_resource_actions](../rl/marl/multi_agent_env.py#L155)**

~~~python
CareGridMAEnv.valid_resource_actions(self) -> np.ndarray
~~~

Boolean mask over the 4 Resource Manager actions.

<details><summary>Follow the implementation</summary>

~~~python
def valid_resource_actions(self) -> np.ndarray:
    """Boolean mask over the 4 Resource Manager actions."""
    mask = np.zeros(4, dtype=bool)
    mask[RESOURCE_HOLD] = True
    state = self.env.state
    if state is None:
        return mask
    mask[RESOURCE_EXPEDITE_CLEANING] = bool(
        state.cleaning_beds_by_type("ICU") or state.cleaning_beds_by_type("STEP_DOWN")
    )
    mask[RESOURCE_EXPEDITE_CLEANING] &= state.turnaround_overtime_minutes < 300
    mask[RESOURCE_MOBILIZE_VENT] = bool(state.maintenance_ventilators())
    mask[RESOURCE_FLOAT_STAFF] = bool(
        state.staff_by_skill("General") or state.staff_by_skill("Step-down")
    )
    if state.nurse_fatigue_index > 0.7 and self.current_mode == MODE_NORMAL:
        mask[RESOURCE_FLOAT_STAFF] &= self._check_macro_interrupt(state, self.env.current_patient)
    return mask
~~~

</details>

**[CareGridMAEnv._apply_resource_action](../rl/marl/multi_agent_env.py#L174)**

~~~python
CareGridMAEnv._apply_resource_action(self, action: int) -> Tuple[bool, float]
~~~

Execute a Resource Manager intervention on the underlying engine.

<details><summary>Follow the implementation</summary>

~~~python
def _apply_resource_action(self, action: int) -> Tuple[bool, float]:
    """Execute a Resource Manager intervention on the underlying engine."""
    engine = self.env.engine
    if engine is None:
        return False, 0.0
    engine.denied_overtime = 0.0
    if action == RESOURCE_HOLD:
        return False, 0.0
    applied = False
    if action == RESOURCE_EXPEDITE_CLEANING:
        acc_icu = engine.expedite_cleaning("ICU", minutes=10)
        acc_sd = engine.expedite_cleaning("STEP_DOWN", minutes=12)
        applied = (acc_icu + acc_sd) > 0
    elif action == RESOURCE_MOBILIZE_VENT:
        applied = engine.mobilize_ventilator() is not None
    elif action == RESOURCE_FLOAT_STAFF:
        moved = engine.float_staff("General", "Critical-care")
        if moved is None:
            moved = engine.float_staff("Step-down", "Critical-care")
        applied = moved is not None

    cost = self.resource_intervention_cost if applied else 0.0
    return applied, cost
~~~

</details>

**[CareGridMAEnv.reset](../rl/marl/multi_agent_env.py#L198)**

~~~python
CareGridMAEnv.reset(self, *, seed: Optional[int]=None, options: Optional[dict]=None) -> Tuple[np.ndarray, Dict[str, Any]]
~~~

Reset the underlying episode with deterioration enabled by default, clear mode and action history, and build the two upper observations.

<details><summary>Follow the implementation</summary>

~~~python
def reset(
    self, *, seed: Optional[int] = None, options: Optional[dict] = None
) -> Tuple[np.ndarray, Dict[str, Any]]:
    super().reset(seed=seed)
    obs, info = self.env.reset(seed=seed, options={"deterioration": True, **(options or {})})
    self.current_mode = MODE_NORMAL
    self.episode_decisions = 0
    self.mode_history = []
    self.resource_history = []
    return self._get_surge_obs(), {
        "micro_info": info,
        "resource_obs": self.get_resource_obs(),
    }
~~~

</details>

**[CareGridMAEnv._select_bed_action](../rl/marl/multi_agent_env.py#L212)**

~~~python
CareGridMAEnv._select_bed_action(self, micro_obs: np.ndarray) -> int
~~~

Apply the reserve restriction to the base mask, call the bed policy and use lowest feasible tier if it is unavailable.

<details><summary>Follow the implementation</summary>

~~~python
def _select_bed_action(self, micro_obs: np.ndarray) -> int:
    patient = self.env.current_patient
    if patient is None or self.env.state is None:
        return WAIT_ACTION

    valid_mask = self.env.valid_actions()

    if self.current_mode == MODE_SURGE and patient.acuity < 5:
        icu_beds = self.env.state.beds_by_type("ICU")
        total_icu = len(icu_beds)
        free_icu = sum(b.status == "AVAILABLE" for b in icu_beds)
        if free_icu <= max(1, int(total_icu * self.icu_reserve_ratio)):
            valid_mask[0] = False

    if self.bed_policy is not None:
        try:
            return self.bed_policy.best_action(micro_obs, valid_mask=valid_mask)
        except Exception:
            pass

    for tier_idx in (2, 1, 0):
        if valid_mask[tier_idx]:
            return tier_idx
    return WAIT_ACTION
~~~

</details>

**[CareGridMAEnv._check_macro_interrupt](../rl/marl/multi_agent_env.py#L237)**

~~~python
CareGridMAEnv._check_macro_interrupt(self, state, current_patient) -> bool
~~~

Test the pending critical patient, occupancy and mode, then count queued high-need patients.

<details><summary>Follow the implementation</summary>

~~~python
def _check_macro_interrupt(self, state, current_patient) -> bool:
    if current_patient is None:
        return False
    if current_patient.acuity == 5 and len(state.available_beds_by_type("ICU")) <= 1:
        return True
    occupied = sum(b.status == "OCCUPIED" for b in state.beds.values())
    if state.beds and occupied / len(state.beds) >= 0.90 and self.current_mode == MODE_NORMAL:
        return True
    waiting = (self.env._patients[key] for key in state.waiting_queue)
    return sum(p.acuity >= 4 or p.ventilator_required for p in waiting) >= 5
~~~

</details>

**[CareGridMAEnv.step](../rl/marl/multi_agent_env.py#L248)**

~~~python
CareGridMAEnv.step(self, action: Union[int, Tuple[int, int], Dict[str, int]]) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]
~~~

Unpack the two upper actions, apply the resource intervention, run up to K micro decisions with early interrupts and return summed reward less intervention cost.

<details><summary>Follow the implementation</summary>

~~~python
def step(
    self,
    action: Union[int, Tuple[int, int], Dict[str, int]],
) -> Tuple[np.ndarray, float, bool, bool, Dict[str, Any]]:
    if isinstance(action, dict):
        surge_action = int(action.get("surge", MODE_NORMAL))
        resource_action = int(action.get("resource", RESOURCE_HOLD))
    elif isinstance(action, (tuple, list)):
        surge_action = int(action[0])
        resource_action = int(action[1])
    else:
        surge_action = int(action)
        resource_action = RESOURCE_HOLD

    self.current_mode = surge_action
    self.mode_history.append(self.current_mode)
    self.resource_history.append(resource_action)

    intervened, res_cost = self._apply_resource_action(resource_action)

    total_micro_reward = 0.0
    decisions_executed = 0
    terminated = False
    truncated = False
    last_micro_info = {}

    interrupted = False
    fatigue = self.env.state.nurse_fatigue_index
    overtime = self.env.state.turnaround_overtime_minutes + self.env.engine.denied_overtime
    for _ in range(self.macro_interval):
        if self.env._done:
            break

        # Return control to both external policies before allocating the pending arrival.
        if decisions_executed and self._check_macro_interrupt(self.env.state, self.env.current_patient):
            interrupted = True
            break
        micro_obs = self.env._observation()
        bed_action = self._select_bed_action(micro_obs)
        next_obs, r, term, trunc, info = self.env.step(bed_action)

        total_micro_reward += r
        decisions_executed += 1
        last_micro_info = info

        if term or trunc:
            terminated = term
            truncated = trunc
            break

    self.episode_decisions += decisions_executed
    surge_obs = self._get_surge_obs()
    resource_obs = self.get_resource_obs()

    total_reward = float(total_micro_reward) - float(res_cost)

    surge_info = {
        "mode": "SURGE" if self.current_mode == MODE_SURGE else "NORMAL",
        "resource_action": RESOURCE_ACTION_NAMES[resource_action]
        if 0 <= resource_action < len(RESOURCE_ACTION_NAMES)
        else "HOLD",
        "resource_intervened": intervened,
        "resource_obs": resource_obs,
        "decisions_in_macro_step": decisions_executed,
        "macro_interrupt": interrupted,
        "fatigue": fatigue,
        "overtime": overtime,
        "total_decisions": self.episode_decisions,
        "micro_info": last_micro_info,
    }

    is_done = self.env._done or terminated or truncated
    return surge_obs, total_reward, bool(terminated or is_done), bool(truncated), surge_info
~~~

</details>

<a id="rl-marl-resource-agent-py"></a>

## [rl/marl/resource_agent.py](../rl/marl/resource_agent.py)

Implements the supply-side linear Q function, feasible selection and TD update.

<details><summary>Module constants and configured values</summary>

~~~python
RESOURCE_HOLD = 0
RESOURCE_EXPEDITE_CLEANING = 1
RESOURCE_MOBILIZE_VENT = 2
RESOURCE_FLOAT_STAFF = 3
RESOURCE_ACTION_NAMES = (
    "HOLD",
    "EXPEDITE_CLEANING",
    "MOBILIZE_VENTILATOR",
    "FLOAT_STAFF",
)
~~~

</details>

### [ResourceManagerAgent](../rl/marl/resource_agent.py#L30)

Supply-side Resource Manager policy.

**[ResourceManagerAgent.__init__](../rl/marl/resource_agent.py#L39)**

~~~python
ResourceManagerAgent.__init__(self, weights: Optional[np.ndarray]=None, bias: Optional[np.ndarray]=None) -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def __init__(
    self,
    weights: Optional[np.ndarray] = None,
    bias: Optional[np.ndarray] = None,
) -> None:
    if weights is not None:
        self.W = np.asarray(weights, dtype=np.float32)
        self.b = (
            np.asarray(bias, dtype=np.float32)
            if bias is not None
            else np.zeros(4, dtype=np.float32)
        )
    else:
        # Clinically calibrated prior over 8 features -> 4 actions
        # Columns: [HOLD, EXPEDITE_CLEANING, MOBILIZE_VENT, FLOAT_STAFF]
        self.W = np.array([
            [-0.5,  3.0,  0.0,  0.0],  # icu_cleaning_ratio
            [-0.3,  1.8,  0.0,  0.0],  # sd_cleaning_ratio
            [-0.2,  0.0,  3.5,  0.0],  # vent_maint_ratio
            [ 0.8,  0.0, -2.5,  0.0],  # vent_avail_ratio (low avail -> mobilize)
            [ 0.5,  0.0,  0.0, -2.0],  # crit_staff_ratio (low crit staff -> float)
            [-0.8,  1.2,  1.0,  1.0],  # queue_log_norm
            [-0.5,  1.0,  1.2,  1.2],  # critical_share
            [-0.4,  0.8,  0.8,  0.8],  # surge_mode_flag
        ], dtype=np.float32)
        self.b = np.array([1.2, -0.2, -0.3, -0.4], dtype=np.float32)
~~~

</details>

**[ResourceManagerAgent.q_values](../rl/marl/resource_agent.py#L66)**

~~~python
ResourceManagerAgent.q_values(self, obs: np.ndarray) -> np.ndarray
~~~

<details><summary>Follow the implementation</summary>

~~~python
def q_values(self, obs: np.ndarray) -> np.ndarray:
    x = np.asarray(obs, dtype=np.float32).ravel()
    return x @ self.W + self.b
~~~

</details>

**[ResourceManagerAgent.predict](../rl/marl/resource_agent.py#L70)**

~~~python
ResourceManagerAgent.predict(self, obs: np.ndarray, valid_mask: Optional[np.ndarray]=None, deterministic: bool=True) -> int
~~~

<details><summary>Follow the implementation</summary>

~~~python
def predict(
    self,
    obs: np.ndarray,
    valid_mask: Optional[np.ndarray] = None,
    deterministic: bool = True,
) -> int:
    q = self.q_values(obs)
    if valid_mask is not None:
        mask = np.asarray(valid_mask, dtype=bool)
        if mask.any():
            q = np.where(mask, q, -np.inf)
    return int(np.argmax(q))
~~~

</details>

**[ResourceManagerAgent.update](../rl/marl/resource_agent.py#L83)**

~~~python
ResourceManagerAgent.update(self, obs: np.ndarray, action: int, reward: float, next_obs: np.ndarray, done: bool, lr: float=0.01, gamma: float=0.95, *, fatigue: float=0.0, overtime: float=0.0) -> float
~~~

Adjust the action-specific reward for fatigue or overtime, compute the clipped TD error and update one column and bias.

<details><summary>Follow the implementation</summary>

~~~python
def update(
    self,
    obs: np.ndarray,
    action: int,
    reward: float,
    next_obs: np.ndarray,
    done: bool,
    lr: float = 0.01,
    gamma: float = 0.95,
    *, fatigue: float = 0.0, overtime: float = 0.0,
) -> float:
    if action == RESOURCE_FLOAT_STAFF:
        reward -= 10.0 * max(0.0, fatigue - 0.7) ** 2
    elif action == RESOURCE_EXPEDITE_CLEANING:
        reward -= 0.05 * max(0.0, overtime - 300.0)
    target = reward + (0.0 if done else gamma * float(np.max(self.q_values(next_obs))))
    curr_q = float(self.q_values(obs)[action])
    error = float(np.clip(target - curr_q, -10.0, 10.0))
    x = np.asarray(obs, dtype=np.float32).ravel()
    self.W[:, action] += lr * error * x
    self.b[action] += lr * error
    return error
~~~

</details>

**[ResourceManagerAgent.save](../rl/marl/resource_agent.py#L106)**

~~~python
ResourceManagerAgent.save(self, path: str | Path) -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def save(self, path: str | Path) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    np.savez(p, W=self.W, b=self.b)
~~~

</details>

**[ResourceManagerAgent.load](../rl/marl/resource_agent.py#L112)**

~~~python
ResourceManagerAgent.load(cls, path: str | Path) -> 'ResourceManagerAgent'
~~~

<details><summary>Follow the implementation</summary>

~~~python
@classmethod
def load(cls, path: str | Path) -> "ResourceManagerAgent":
    data = np.load(Path(path))
    return cls(weights=data["W"], bias=data["b"])
~~~

</details>

<a id="rl-marl-surge-agent-py"></a>

## [rl/marl/surge_agent.py](../rl/marl/surge_agent.py)

Implements a linear NORMAL/SURGE Q function and its persistence and learning routines.

### [SurgeAgent](../rl/marl/surge_agent.py#L12)

Macro-level surge coordination policy.

**[SurgeAgent.__init__](../rl/marl/surge_agent.py#L20)**

~~~python
SurgeAgent.__init__(self, weights: Optional[np.ndarray]=None, bias: Optional[np.ndarray]=None) -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self, weights: Optional[np.ndarray] = None, bias: Optional[np.ndarray] = None) -> None:
    # Default linear weights mapping 6 features -> 2 Q-values
    if weights is not None:
        self.W = np.asarray(weights, dtype=np.float32)
        self.b = np.asarray(bias, dtype=np.float32) if bias is not None else np.zeros(2, dtype=np.float32)
    else:
        # Calibrated heuristic initialization:
        # High queue or high critical share with low ICU/step-down increases SURGE Q-value
        self.W = np.array([
            [-1.0, -2.5],  # icu_avail (low icu promotes surge)
            [-0.5, -1.5],  # step_down_avail
            [ 0.0,  3.0],  # queue_log_norm (high queue strongly promotes surge)
            [ 0.0,  2.0],  # critical_share (critical patients promote surge mode)
            [ 0.0,  0.2],  # tod_sin
            [ 0.0,  0.2],  # tod_cos
        ], dtype=np.float32)
        self.b = np.array([1.0, 0.0], dtype=np.float32)
~~~

</details>

**[SurgeAgent.q_values](../rl/marl/surge_agent.py#L38)**

~~~python
SurgeAgent.q_values(self, obs: np.ndarray) -> np.ndarray
~~~

<details><summary>Follow the implementation</summary>

~~~python
def q_values(self, obs: np.ndarray) -> np.ndarray:
    x = np.asarray(obs, dtype=np.float32).ravel()
    return x @ self.W + self.b
~~~

</details>

**[SurgeAgent.predict](../rl/marl/surge_agent.py#L42)**

~~~python
SurgeAgent.predict(self, obs: np.ndarray, deterministic: bool=True) -> int
~~~

<details><summary>Follow the implementation</summary>

~~~python
def predict(self, obs: np.ndarray, deterministic: bool = True) -> int:
    q = self.q_values(obs)
    return int(np.argmax(q))
~~~

</details>

**[SurgeAgent.save](../rl/marl/surge_agent.py#L46)**

~~~python
SurgeAgent.save(self, path: str | Path) -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def save(self, path: str | Path) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    np.savez(p, W=self.W, b=self.b)
~~~

</details>

**[SurgeAgent.load](../rl/marl/surge_agent.py#L52)**

~~~python
SurgeAgent.load(cls, path: str | Path) -> 'SurgeAgent'
~~~

<details><summary>Follow the implementation</summary>

~~~python
@classmethod
def load(cls, path: str | Path) -> "SurgeAgent":
    p = Path(path)
    data = np.load(p)
    return cls(weights=data["W"], bias=data["b"])
~~~

</details>

**[SurgeAgent.train](../rl/marl/surge_agent.py#L57)**

~~~python
SurgeAgent.train(self, env, total_episodes: int=30, lr: float=0.02, gamma: float=0.95, epsilon_start: float=0.5, epsilon_end: float=0.05) -> list[float]
~~~

Simple SARSA/Q-learning training on CareGridMAEnv.

<details><summary>Follow the implementation</summary>

~~~python
def train(
    self,
    env,
    total_episodes: int = 30,
    lr: float = 0.02,
    gamma: float = 0.95,
    epsilon_start: float = 0.5,
    epsilon_end: float = 0.05,
) -> list[float]:
    """Simple SARSA/Q-learning training on CareGridMAEnv."""
    episode_rewards = []
    rng = np.random.default_rng(42)

    for ep in range(total_episodes):
        obs, _ = env.reset(seed=ep)
        done = False
        ep_reward = 0.0
        eps = max(epsilon_end, epsilon_start * (1.0 - ep / total_episodes))

        while not done:
            if rng.random() < eps:
                action = int(rng.integers(2))
            else:
                action = self.predict(obs)

            next_obs, reward, terminated, truncated, _ = env.step(action)
            done = terminated or truncated
            ep_reward += reward

            # Q-learning gradient update
            target = reward + (0.0 if done else gamma * np.max(self.q_values(next_obs)))
            curr_q = self.q_values(obs)[action]
            error = target - curr_q

            # Gradient step: dQ/dW = obs, dQ/db = 1
            self.W[:, action] += lr * error * obs
            self.b[action] += lr * error

            obs = next_obs

        episode_rewards.append(ep_reward)

    return episode_rewards
~~~

</details>

<a id="rl-marl-train-marl-py"></a>

## [rl/marl/train_marl.py](../rl/marl/train_marl.py)

Updates the two upper policies against the frozen bed policy across six configurations.

**[train_marl](../rl/marl/train_marl.py#L29)**

~~~python
train_marl(bed_model_path: str='models/serving/dqn_x6_obs_v2.npz', out_dir: str='models/serving', episodes: int=40, lr: float=0.015, gamma: float=0.95, seed: int=0) -> Dict[str, Any]
~~~

Cycle scenarios, sample both upper actions, accumulate micro rewards, update the two linear policies and save the weights.

<details><summary>Follow the implementation</summary>

~~~python
def train_marl(
    bed_model_path: str = "models/serving/dqn_x6_obs_v2.npz",
    out_dir: str = "models/serving",
    episodes: int = 40,
    lr: float = 0.015,
    gamma: float = 0.95,
    seed: int = 0,
) -> Dict[str, Any]:
    rng = np.random.default_rng(seed)
    bed_policy = NumpyQPolicy(bed_model_path) if Path(bed_model_path).exists() else None

    base_env = CareGridHospitalEnv(
        observation_version=2,
        reward_mode="queue_cost",
        reward_scale=10.0,
        max_episode_days=30.0,
    )
    ma_env = CareGridMAEnv(base_env=base_env, bed_policy=bed_policy, macro_interval=10)

    surge_agent = SurgeAgent()
    resource_agent = ResourceManagerAgent()

    # Mix normal, moderate surge, and shortage conditions during training
    train_configs = [
        ("normal", None),
        ("moderate_surge", None),
        ("normal", "icu_shortage"),
        ("normal", "equipment_shortage"),
        ("normal", "staff_shortage"),
        ("moderate_surge", "combined_crisis"),
    ]

    history = []
    for ep in range(episodes):
        mode, shortage = train_configs[ep % len(train_configs)]
        stream_seed = int(TRAIN_SEEDS[ep % len(TRAIN_SEEDS)])
        patients = generate_stream(stream_seed, days=30.0, mode=mode)

        surge_obs, info = ma_env.reset(
            seed=stream_seed,
            options={"patients": patients, "shortage_scenario": shortage},
        )
        res_obs = info["resource_obs"]

        done = False
        ep_reward = 0.0
        eps = max(0.05, 0.4 * (1.0 - ep / max(1, episodes)))

        while not done:
            # 1. Surge Agent action
            if rng.random() < eps:
                s_act = int(rng.integers(2))
            else:
                s_act = surge_agent.predict(surge_obs)

            # 2. Resource Manager action (masked to valid interventions)
            ma_env.current_mode = s_act
            res_obs = ma_env.get_resource_obs()
            res_mask = ma_env.valid_resource_actions()
            if rng.random() < eps:
                valid_idx = np.flatnonzero(res_mask)
                r_act = int(rng.choice(valid_idx))
            else:
                r_act = resource_agent.predict(res_obs, valid_mask=res_mask)

            next_surge_obs, reward, term, trunc, step_info = ma_env.step((s_act, r_act))
            next_res_obs = step_info["resource_obs"]
            done = term or trunc
            ep_reward += reward

            # Q-learning update for SurgeAgent (clipped TD error for stability)
            target_s = reward + (
                0.0 if done else gamma * float(np.max(surge_agent.q_values(next_surge_obs)))
            )
            err_s = float(np.clip(target_s - float(surge_agent.q_values(surge_obs)[s_act]), -10.0, 10.0))
            surge_agent.W[:, s_act] += lr * err_s * surge_obs
            surge_agent.b[s_act] += lr * err_s

            # Q-learning update for ResourceManagerAgent
            resource_agent.update(
                res_obs, r_act, reward, next_res_obs, done, lr=lr, gamma=gamma,
                fatigue=step_info["fatigue"], overtime=step_info["overtime"],
            )

            surge_obs = next_surge_obs
            res_obs = next_res_obs

        history.append(
            {
                "episode": ep,
                "mode": mode,
                "shortage": shortage or "none",
                "reward": round(float(ep_reward), 3),
                "surge_steps": sum(1 for m in ma_env.mode_history if m == 1),
                "resource_interventions": sum(1 for r in ma_env.resource_history if r != 0),
            }
        )
        if (ep + 1) % 10 == 0 or ep == 0:
            print(
                f"Episode {ep + 1:3d}/{episodes} | {mode:14s} | "
                f"shortage={str(shortage):18s} | reward={ep_reward:8.2f}"
            )

    out_path = Path(out_dir)
    out_path.mkdir(parents=True, exist_ok=True)
    surge_path = out_path / "surge_agent.npz"
    res_path = out_path / "resource_agent.npz"
    surge_agent.save(surge_path)
    resource_agent.save(res_path)

    meta = {
        "episodes": episodes,
        "bed_model": bed_model_path,
        "surge_agent": str(surge_path),
        "resource_agent": str(res_path),
        "mean_reward_last_10": float(np.mean([h["reward"] for h in history[-10:]])),
    }
    (out_path / "marl_agents.metadata.json").write_text(
        json.dumps(meta, indent=2), encoding="utf-8"
    )
    print(f"Saved MARL agents to {surge_path} and {res_path}")
    return meta
~~~

</details>

**[main](../rl/marl/train_marl.py#L153)**

~~~python
main() -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def main() -> None:
    parser = argparse.ArgumentParser(description="Train 3-agent CareGrid MARL")
    parser.add_argument("--bed-model", default="models/serving/dqn_x6_obs_v2.npz")
    parser.add_argument("--out-dir", default="models/serving")
    parser.add_argument("--episodes", type=int, default=40)
    parser.add_argument("--seed", type=int, default=0)
    args = parser.parse_args()
    train_marl(
        bed_model_path=args.bed_model,
        out_dir=args.out_dir,
        episodes=args.episodes,
        seed=args.seed,
    )
~~~

</details>

<a id="rl-serving---init---py"></a>

## [rl/serving/__init__.py](../rl/serving/__init__.py)

Package initializer. Empty package marker.

<a id="rl-serving-explainability-py"></a>

## [rl/serving/explainability.py](../rl/serving/explainability.py)

Compares the final recommendation with a specific alternative and formats clinician-facing reasons.

<details><summary>Module constants and configured values</summary>

~~~python
ACTIONS = ("ICU", "STEP_DOWN", "WARD", "WAIT")
~~~

</details>

### [ClinicalExplanation](../rl/serving/explainability.py#L9)

Fields and defaults

~~~python
summary: str
chosen_reason: str
counterfactual: str
safety_guarantee: str
confidence_margin: float | None
~~~

**[explain](../rl/serving/explainability.py#L17)**

~~~python
explain(patient, state, proposed_action, final_action, q_values, safety_block)
~~~

Identify the competing raw action, check its feasibility, substitute the original proposal on override and format the clinical comparison.

Return expressions

~~~python
ClinicalExplanation(f'Recommended action: {chosen}.', rationale, comparison, safety, margin)
~~~

<details><summary>Follow the implementation</summary>

~~~python
def explain(patient, state, proposed_action, final_action, q_values, safety_block):
    chosen = ACTIONS[final_action]
    alternatives = [i for i in range(4) if i != final_action]
    margin = None
    if q_values is not None:
        alternative = max(alternatives, key=lambda i: q_values[i])
        margin = round(q_values[final_action] - q_values[alternative], 4)
    else:
        order = [ACTIONS.index(t) for t in candidate_bed_types(patient.acuity)]
        alternative = next(i for i in dict.fromkeys(order + alternatives) if i != final_action)
    override = safety_block and safety_block.get("overridden")
    if override:
        alternative = proposed_action
        margin = None
    other = ACTIONS[alternative]
    reason = None if other == "WAIT" else allocation_for_bed_type(patient, state, other)[1]
    rule = (safety_block or {}).get("rule_triggered") or (safety_block or {}).get("reason")
    rule_text = {
        "G1_CRITICAL_WAIT": "A critical patient is waiting despite a feasible bed.",
        "G2_MAX_WAIT": "Waiting exceeds the configured limit for this acuity.",
        "TIER_NOT_ALLOWED": "The proposed bed tier is incompatible with the recorded acuity.",
        "NO_FREE_BED": "The proposed tier has no free bed.",
        "ISOLATION_BED_REQUIRED": "The patient requires an isolation-capable bed.",
        "NO_VENTILATOR": "The required ventilator is unavailable.",
    }
    if rule in rule_text:
        rule = f"{rule}: {rule_text[rule]}"
    if override:
        comparison = f"{other} triggered the safety review: {rule}."
    elif reason:
        comparison = f"{other} was excluded: {reason.replace('_', ' ')}."
    elif q_values is not None:
        comparison = f"{other} scored {q_values[alternative]:.3f}; {chosen} scored {q_values[final_action]:.3f}."
    else:
        comparison = f"The allocation rules selected {chosen} ahead of {other}."
    if chosen == "WAIT":
        rationale = "The patient remains in the admission queue."
    else:
        rationale = f"A compatible {chosen} bed is available for acuity {patient.acuity} and the recorded resource needs."
    safety = rule or "Bed compatibility and resource availability were checked."
    return ClinicalExplanation(f"Recommended action: {chosen}.", rationale, comparison, safety, margin)
~~~

</details>

<a id="rl-serving-export-policy-py"></a>

## [rl/serving/export_policy.py](../rl/serving/export_policy.py)

Extracts the affine layers and generates serving weights, metadata and optional parity fixtures.

**[_git_head](../rl/serving/export_policy.py#L27)**

~~~python
_git_head() -> str
~~~

Read the repository revision for the export metadata.

<details><summary>Follow the implementation</summary>

~~~python
def _git_head() -> str:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            capture_output=True, text=True, check=True
        )
        return result.stdout.strip()
    except Exception:
        return "unknown"
~~~

</details>

**[export_dqn](../rl/serving/export_policy.py#L38)**

~~~python
export_dqn(model_path: str, out_prefix: str, write_parity: str | None=None) -> None
~~~

Extract Q-network weights from a Stable-Baselines3 DQN best.zip and
write a pure-NumPy .npz that NumpyQPolicy can load without torch/SB3.

<details><summary>Follow the implementation</summary>

~~~python
def export_dqn(model_path: str, out_prefix: str, write_parity: str | None = None) -> None:
    """Extract Q-network weights from a Stable-Baselines3 DQN best.zip and
    write a pure-NumPy .npz that NumpyQPolicy can load without torch/SB3."""
    # Import SB3 only here — never from backend/ or rl/serving/
    from stable_baselines3 import DQN  # type: ignore
    import torch  # type: ignore

    model_path = Path(model_path)
    out_prefix = Path(out_prefix)
    out_prefix.parent.mkdir(parents=True, exist_ok=True)

    print(f"Loading model from {model_path} …")
    model = DQN.load(str(model_path))

    # SB3 DQN q_net is a Sequential: Linear-ReLU-Linear-ReLU-Linear
    layers = list(model.policy.q_net.q_net.children())
    linear_layers = [l for l in layers if hasattr(l, "weight")]
    if len(linear_layers) != 3:
        raise RuntimeError(
            f"Expected 3 Linear layers in q_net, found {len(linear_layers)}. "
            "Check SB3 net_arch or model architecture."
        )

    weights: dict[str, np.ndarray] = {}
    for i, layer in enumerate(linear_layers):
        # SB3 stores W as [out, in]; we transpose to [in, out] for matmul(obs, W)
        w = layer.weight.detach().cpu().numpy().T.astype(np.float32)
        b = layer.bias.detach().cpu().numpy().astype(np.float32)
        weights[f"w{i}"] = w
        weights[f"b{i}"] = b
        print(f"  Layer {i}: W {w.shape}, b {b.shape}")

    npz_path = out_prefix.with_suffix(".npz")
    np.savez(npz_path, **weights)

    # SHA-256 of the npz
    sha256 = hashlib.sha256(npz_path.read_bytes()).hexdigest()

    # Load agent metadata
    meta_src = model_path.parent / "metadata.json"
    agent_meta: dict = {}
    if meta_src.exists():
        agent_meta = json.loads(meta_src.read_text(encoding="utf-8"))

    n_inputs = weights["w0"].shape[0]
    n_actions = weights["w2"].shape[1]

    serving_meta = {
        "algorithm": "masked_dqn",
        "obs_version": int(agent_meta.get("config", {}).get("observation_version", 2)),
        "n_inputs": n_inputs,
        "n_actions": n_actions,
        "action_names": ["ICU", "STEP_DOWN", "WARD", "WAIT"],
        "net_arch": [int(weights["w0"].shape[1]), int(weights["w1"].shape[1])],
        "val_score": float(agent_meta.get("best_checkpoint_validation", {}).get("val_score", 0.0)),
        "git_commit_model": str(agent_meta.get("git_commit", "unknown")),
        "git_commit_export": _git_head(),
        "source_model": str(model_path),
        "npz_sha256": sha256,
    }

    meta_path = out_prefix.parent / (out_prefix.name + ".metadata.json")
    meta_path.write_text(json.dumps(serving_meta, indent=2), encoding="utf-8")
    print(f"Wrote {npz_path} ({npz_path.stat().st_size} bytes)")
    print(f"Wrote {meta_path}")
    print(f"  n_inputs={n_inputs}, n_actions={n_actions}, val_score={serving_meta['val_score']:.4f}")

    # Optional parity fixture
    if write_parity:
        _write_parity_fixture(model, weights, n_inputs, n_actions, write_parity)
~~~

</details>

**[_write_parity_fixture](../rl/serving/export_policy.py#L110)**

~~~python
_write_parity_fixture(model, weights: dict[str, np.ndarray], n_inputs: int, n_actions: int, fixture_path: str) -> None
~~~

Generate 64 random observations and record both torch and numpy Q-values.

<details><summary>Follow the implementation</summary>

~~~python
def _write_parity_fixture(
    model,
    weights: dict[str, np.ndarray],
    n_inputs: int,
    n_actions: int,
    fixture_path: str,
) -> None:
    """Generate 64 random observations and record both torch and numpy Q-values."""
    import torch  # type: ignore

    rng = np.random.default_rng(42)
    fixture_path = Path(fixture_path)
    fixture_path.parent.mkdir(parents=True, exist_ok=True)

    records = []
    for _ in range(64):
        obs = rng.random(n_inputs).astype(np.float32)
        # Torch forward pass
        with torch.no_grad():
            t_obs = torch.tensor(obs, dtype=torch.float32).unsqueeze(0)
            t_q = model.policy.q_net.q_net(t_obs).squeeze(0).numpy().tolist()

        # NumPy forward pass (must match NumpyQPolicy._forward)
        x = obs.copy()
        for i in range(2):
            x = x @ weights[f"w{i}"] + weights[f"b{i}"]
            x = np.maximum(x, 0.0)  # ReLU
        q_np = (x @ weights["w2"] + weights["b2"]).tolist()

        records.append({"obs": obs.tolist(), "q_values_torch": t_q, "q_values_numpy": q_np})

    fixture_path.write_text(json.dumps(records, indent=2), encoding="utf-8")
    print(f"Wrote parity fixture with {len(records)} records → {fixture_path}")

    # Quick sanity
    max_err = max(
        max(abs(a - b) for a, b in zip(r["q_values_torch"], r["q_values_numpy"]))
        for r in records
    )
    print(f"  Max Q-value absolute error (torch vs numpy): {max_err:.6e}")
    if max_err > 1e-4:
        print("  WARNING: error > 1e-4 — check dtype or weight transposition")
~~~

</details>

**[main](../rl/serving/export_policy.py#L154)**

~~~python
main() -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def main() -> None:
    parser = argparse.ArgumentParser(description="Export DQN Q-network to NumPy")
    parser.add_argument("--model", required=True, help="Path to SB3 best.zip")
    parser.add_argument("--out", required=True, help="Output prefix (no extension)")
    parser.add_argument("--write-parity-fixture", default=None,
                        help="Write parity JSON for unit tests")
    args = parser.parse_args()
    export_dqn(args.model, args.out, args.write_parity_fixture)
~~~

</details>

<a id="rl-serving-numpy-policy-py"></a>

## [rl/serving/numpy_policy.py](../rl/serving/numpy_policy.py)

Computes the frozen bed policy and masked action from a NumPy archive.

### [NumpyQPolicy](../rl/serving/numpy_policy.py#L16)

Forward-pass-only DQN Q-network backed by a .npz weight archive.

**[NumpyQPolicy.__init__](../rl/serving/numpy_policy.py#L26)**

~~~python
NumpyQPolicy.__init__(self, npz_path: str | Path) -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def __init__(self, npz_path: str | Path) -> None:
    npz_path = Path(npz_path)
    if not npz_path.exists():
        raise FileNotFoundError(f"Model weights not found: {npz_path}")
    data = np.load(npz_path)
    required = {"w0", "b0", "w1", "b1", "w2", "b2"}
    missing = required - set(data.files)
    if missing:
        raise ValueError(f"Missing keys in {npz_path}: {missing}")
    self._w = [data["w0"], data["w1"], data["w2"]]
    self._b = [data["b0"], data["b1"], data["b2"]]
    self.n_inputs: int = int(self._w[0].shape[0])
    self.n_actions: int = int(self._w[2].shape[1])
~~~

</details>

**[NumpyQPolicy.q_values](../rl/serving/numpy_policy.py#L40)**

~~~python
NumpyQPolicy.q_values(self, obs: np.ndarray) -> np.ndarray
~~~

Return Q-value vector of shape (n_actions,) for a single observation.

<details><summary>Follow the implementation</summary>

~~~python
def q_values(self, obs: np.ndarray) -> np.ndarray:
    """Return Q-value vector of shape (n_actions,) for a single observation."""
    x = np.asarray(obs, dtype=np.float32).ravel()
    if x.shape[0] != self.n_inputs:
        raise ValueError(
            f"Observation has {x.shape[0]} features; model expects {self.n_inputs}"
        )
    for i in range(2):
        x = x @ self._w[i] + self._b[i]
        x = np.maximum(x, 0.0)  # ReLU
    return x @ self._w[2] + self._b[2]  # shape (n_actions,)
~~~

</details>

**[NumpyQPolicy.best_action](../rl/serving/numpy_policy.py#L52)**

~~~python
NumpyQPolicy.best_action(self, obs: np.ndarray, valid_mask: Optional[np.ndarray]=None) -> int
~~~

Evaluate four Q values, mask infeasible entries and take the index of the maximum.

<details><summary>Follow the implementation</summary>

~~~python
def best_action(self, obs: np.ndarray, valid_mask: Optional[np.ndarray] = None) -> int:
    """Return the action with the highest Q-value among valid actions.

    Parameters
    ----------
    obs:       Float32 observation vector.
    valid_mask: Boolean array of length n_actions; True = valid.
               If None, all actions are valid.
    """
    q = self.q_values(obs)
    if valid_mask is not None:
        mask = np.asarray(valid_mask, dtype=bool)
        if not mask.any():
            raise ValueError("valid_mask has no valid actions")
        q = np.where(mask, q, -np.inf)
    return int(np.argmax(q))
~~~

</details>

<a id="rl-serving-service-py"></a>

## [rl/serving/service.py](../rl/serving/service.py)

Combines LOS, live resource feasibility, bed scores, safety review and concrete ID selection.

<details><summary>Module constants and configured values</summary>

~~~python
BED_ACTIONS = ("ICU", "STEP_DOWN", "WARD")
WAIT_ACTION = 3
logger = logging.getLogger(__name__)
DEFAULT_MODEL_PATH = (
    Path(__file__).resolve().parents[2] / "models" / "serving" / "dqn_x6_obs_v2.npz"
)
~~~

</details>

### [SafetyBlock](../rl/serving/service.py#L39)

Fields and defaults

~~~python
overridden: bool
rule_triggered: Optional[str] = None
original_action: int = WAIT_ACTION
reason: Optional[str] = None
~~~

**[SafetyBlock.to_dict](../rl/serving/service.py#L45)**

~~~python
SafetyBlock.to_dict(self) -> Dict[str, Any]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def to_dict(self) -> Dict[str, Any]:
    return asdict(self)
~~~

</details>

### [ServingResult](../rl/serving/service.py#L50)

Fields and defaults

~~~python
patient_id: str
proposed_action: int
final_action: int
proposed_bed_type: Optional[str]
final_bed_type: Optional[str]
recommended_bed_id: Optional[str]
algorithm: str
safety: SafetyBlock
q_values: Optional[List[float]] = None
los_estimate_days: float | None = None
status: str = "RECOMMENDED"
reasons: List[str] = field(default_factory=list)
los_model_status: str | None = None
~~~

**[ServingResult.to_dict](../rl/serving/service.py#L65)**

~~~python
ServingResult.to_dict(self) -> Dict[str, Any]
~~~

<details><summary>Follow the implementation</summary>

~~~python
def to_dict(self) -> Dict[str, Any]:
    return asdict(self)
~~~

</details>

### [AllocationService](../rl/serving/service.py#L69)

Combines NumpyQPolicy with SafetyLayer for live or testbed recommendations.

**[AllocationService.__init__](../rl/serving/service.py#L72)**

~~~python
AllocationService.__init__(self, model_path: Optional[str | Path]=None, safety_config: Optional[SafetyConfig]=None, los_predictor: Optional[Any]=None) -> None
~~~

<details><summary>Follow the implementation</summary>

~~~python
def __init__(
    self,
    model_path: Optional[str | Path] = None,
    safety_config: Optional[SafetyConfig] = None,
    los_predictor: Optional[Any] = None,
) -> None:
    self.model_path = Path(model_path) if model_path else DEFAULT_MODEL_PATH
    self.policy: Optional[NumpyQPolicy] = None
    self.fallback_reason: Optional[str] = None

    if self.model_path.exists():
        try:
            self.policy = NumpyQPolicy(self.model_path)
        except Exception as e:
            self.fallback_reason = f"Failed to load model from {self.model_path}: {e}"
    else:
        self.fallback_reason = f"Model file not found at {self.model_path}"

    self.safety_layer = SafetyLayer(safety_config or SafetyConfig())
    self.los_predictor = los_predictor
~~~

</details>

**[AllocationService._get_los_estimate](../rl/serving/service.py#L93)**

~~~python
AllocationService._get_los_estimate(self, patient: Patient) -> float | None
~~~

Resolve the predictor, validate the numeric estimate and return rounded days or a missing estimate.

<details><summary>Follow the implementation</summary>

~~~python
def _get_los_estimate(self, patient: Patient) -> float | None:
    try:
        from ml.los.predictor import get_los_predictor

        predictor = self.los_predictor if self.los_predictor is not None else get_los_predictor()
        estimate = float(predictor.predict(patient))
        if isfinite(estimate) and estimate > 0:
            return round(estimate, 2)
        logger.warning("Allocation LOS estimate unavailable: model returned an invalid estimate")
    except LOSModelError:
        # The shared loader logs initialization failures once per process.
        return None
    except Exception:
        logger.warning("Allocation LOS estimate unavailable: prediction failed")
    return None
~~~

</details>

**[AllocationService.recommend](../rl/serving/service.py#L109)**

~~~python
AllocationService.recommend(self, patient: Patient, state: HospitalState, now: Optional[datetime]=None, patients_by_id: Optional[Dict[str, Patient]]=None) -> ServingResult
~~~

Resolve LOS, fall back if the bed archive failed to load, otherwise score feasible tiers, review the proposal and resolve a concrete bed.

<details><summary>Follow the implementation</summary>

~~~python
def recommend(
    self,
    patient: Patient,
    state: HospitalState,
    now: Optional[datetime] = None,
    patients_by_id: Optional[Dict[str, Patient]] = None,
) -> ServingResult:
    los_days = self._get_los_estimate(patient)
    effective_now = now or state.current_time

    # If policy cannot be loaded, fallback to safe rule-based decision
    if self.policy is None:
        decision = decide_bed(patient, state)
        bed_id = decision.bed_id if decision else None
        bed_type = state.beds[bed_id].bed_type if bed_id and bed_id in state.beds else None
        action = BED_ACTIONS.index(bed_type) if bed_type in BED_ACTIONS else WAIT_ACTION
        status = "RECOMMENDED" if bed_id else "NO_SUITABLE_BED"
        reasons = [self.fallback_reason or "Policy unavailable; rule-based fallback used"]
        return ServingResult(
            patient_id=patient.patient_id,
            proposed_action=action,
            final_action=action,
            proposed_bed_type=bed_type or "WAIT",
            final_bed_type=bed_type or "WAIT",
            recommended_bed_id=bed_id,
            algorithm="rule_based_fallback",
            safety=SafetyBlock(
                overridden=False,
                original_action=action,
                reason="Model fallback active",
            ),
            q_values=None,
            los_estimate_days=los_days,
            los_model_status="trained" if los_days is not None else "unavailable",
            status=status,
            reasons=reasons,
        )

    # 1. Compute valid action mask
    valid_mask = np.zeros(4, dtype=bool)
    valid_mask[WAIT_ACTION] = True
    for idx, tier in enumerate(BED_ACTIONS):
        alloc, _ = allocation_for_bed_type(patient, state, tier)
        valid_mask[idx] = alloc is not None

    # 2. Build observation vector
    obs = build_observation(
        patient=patient,
        state=state,
        los_estimate=los_days if los_days is not None else DEFAULT_LOS_DAYS,
        now=effective_now,
        version=2,
        patients_by_id=patients_by_id,
    )

    # 3. Model forward pass & masked action selection
    q_vals = self.policy.q_values(obs)
    proposed_action = self.policy.best_action(obs, valid_mask=valid_mask)
    proposed_bed_type = (
        BED_ACTIONS[proposed_action] if proposed_action < len(BED_ACTIONS) else "WAIT"
    )

    # 4. SafetyLayer review
    safety_decision = self.safety_layer.review(patient, state, proposed_action)
    final_action = safety_decision.final_action
    final_bed_type = (
        BED_ACTIONS[final_action] if final_action < len(BED_ACTIONS) else "WAIT"
    )

    # 5. Resolve actual bed assignment
    recommended_bed_id: Optional[str] = None
    reasons: List[str] = list(safety_decision.reason_codes)

    if final_action == WAIT_ACTION:
        has_feasible_bed = any(valid_mask[:3])
        status = "WAIT" if has_feasible_bed else "NO_SUITABLE_BED"
        if not has_feasible_bed:
            reasons.append("No clinically compatible and free bed available")
        else:
            reasons.append("Policy or safety layer selected WAIT")
    else:
        alloc, err = allocation_for_bed_type(patient, state, final_bed_type)
        if alloc is not None:
            recommended_bed_id = alloc.bed_id
            status = "RECOMMENDED"
        else:
            status = "NO_SUITABLE_BED"
            if err:
                reasons.append(err)

    safety_block = SafetyBlock(
        overridden=safety_decision.was_overridden,
        rule_triggered=safety_decision.guardrail_triggered,
        original_action=safety_decision.proposed_action,
        reason="; ".join(safety_decision.reason_codes) if safety_decision.reason_codes else None,
    )

    return ServingResult(
        patient_id=patient.patient_id,
        proposed_action=proposed_action,
        final_action=final_action,
        proposed_bed_type=proposed_bed_type,
        final_bed_type=final_bed_type,
        recommended_bed_id=recommended_bed_id,
        algorithm="dqn_safe",
        safety=safety_block,
        q_values=[round(float(v), 4) for v in q_vals],
        los_estimate_days=los_days,
        los_model_status="trained" if los_days is not None else "fallback",
        status=status,
        reasons=reasons,
    )
~~~

</details>

<a id="backend-services-hospital-state-py"></a>

## [backend/services/hospital_state.py](../backend/services/hospital_state.py)

Constructs the simulator view of live patient, bed and equipment records.

**[build_hospital_state](../backend/services/hospital_state.py#L30)**

~~~python
build_hospital_state(db: Session) -> HospitalState
~~~

Snapshot of current beds, equipment, waiting queue, admitted patients, and time.

<details><summary>Follow the implementation</summary>

~~~python
def build_hospital_state(db: Session) -> HospitalState:
    """Snapshot of current beds, equipment, waiting queue, admitted patients, and time.

    Simulated clock
    ~~~~~~~~~~~~~~~
    ``state.current_time`` is set to the **maximum patient arrival_time** in the
    database so that all wait-time computations operate on the simulated timeline
    rather than wall-clock UTC.  When the DB is empty, falls back to UTC now.

    Queue membership
    ~~~~~~~~~~~~~~~~
    Patients with ``current_status == "WAITING"`` are authoritative for the queue.
    ``patients.current_status`` is kept in sync by ``patient_lifecycle.py``; it
    is denormalized from (and must agree with) the corresponding ``Encounter.status``.

    Admitted-patient map
    ~~~~~~~~~~~~~~~~~~~~
    ``state.admitted_patients`` is populated from active ``BedAssignment`` rows
    (those without a ``released_at``).  Legacy OCCUPIED beds without a matching
    BedAssignment are intentionally excluded (see migration c41a7d9e2b60).
    """
    state = HospitalState()

    # --- Beds ---
    for b in db.query(Bed).all():
        state.beds[b.bed_id] = SimBed(
            bed_id=b.bed_id, bed_type=b.bed_type, ward=b.ward,
            status=b.status.upper(), isolation_capable=b.isolation_capable,
        )

    # --- Equipment ---
    for e in db.query(Equipment).all():
        state.equipment[e.equipment_id] = SimEquipment(
            equipment_id=e.equipment_id, type=e.type,
            status=e.status.upper(), location=e.location,
        )

    # --- Waiting queue (ordered by arrival time — longest wait first) ---
    waiting_patients = (
        db.query(PatientRow)
        .filter(PatientRow.current_status == "WAITING")
        .order_by(PatientRow.arrival_time)
        .all()
    )
    state.waiting_queue = [p.patient_id for p in waiting_patients]

    # --- Admitted-patient map (patient_id -> bed_id) from active BedAssignments ---
    active_assignments = (
        db.query(BedAssignment.bed_id, Encounter.patient_id)
        .join(Encounter, Encounter.encounter_id == BedAssignment.encounter_id)
        .filter(BedAssignment.released_at.is_(None))
        .all()
    )
    state.admitted_patients = {patient_id: bed_id for bed_id, patient_id in active_assignments}

    # --- Simulated clock: use max(arrival_time) so G2 / wait_so_far work correctly ---
    latest_arrival: datetime | None = db.query(func.max(PatientRow.arrival_time)).scalar()
    if latest_arrival is not None:
        # arrival_time is stored without tzinfo; ensure it stays naive
        state.current_time = (
            latest_arrival.replace(tzinfo=None)
            if latest_arrival.tzinfo is not None
            else latest_arrival
        )
    else:
        # Empty DB — fall back to wall-clock UTC (naive)
        state.current_time = datetime.now(timezone.utc).replace(tzinfo=None)

    return state
~~~

</details>

**[to_simulator_patient](../backend/services/hospital_state.py#L101)**

~~~python
to_simulator_patient(row: PatientRow) -> SimPatient
~~~

<details><summary>Follow the implementation</summary>

~~~python
def to_simulator_patient(row: PatientRow) -> SimPatient:
    return SimPatient(
        patient_id=row.patient_id, age_group=row.age_group, acuity=row.acuity,
        specialty=row.specialty, predicted_los=row.predicted_los,
        isolation_required=row.isolation_required,
        ventilator_required=row.ventilator_required,
        arrival_time=row.arrival_time,
    )
~~~

</details>

<a id="backend-services-length-of-stay-py"></a>

## [backend/services/length_of_stay.py](../backend/services/length_of_stay.py)

Reuses stored admission estimates and batches inference for older encounters.

<details><summary>Module constants and configured values</summary>

~~~python
logger = logging.getLogger(__name__)
~~~

</details>

**[admission_los_estimates](../backend/services/length_of_stay.py#L10)**

~~~python
admission_los_estimates(rows: list[tuple[Encounter, str]]) -> dict[int, float]
~~~

Return saved predictions and estimate older admissions in a single model batch.

<details><summary>Follow the implementation</summary>

~~~python
def admission_los_estimates(rows: list[tuple[Encounter, str]]) -> dict[int, float]:
    """Return saved predictions and estimate older admissions in a single model batch."""
    estimates = {}
    missing = {}
    for encounter, age_group in rows:
        if encounter.los_estimate_days is not None:
            estimates[encounter.encounter_id] = encounter.los_estimate_days
        else:
            missing[encounter.encounter_id] = {
                "age_group": age_group,
                "acuity": encounter.acuity,
                "specialty": encounter.specialty,
                "isolation_required": encounter.isolation_required,
                "ventilator_required": encounter.ventilator_required,
            }
    if missing:
        try:
            from ml.los.predictor import get_los_predictor

            predictions = get_los_predictor().predict_many(missing.values())
        except LOSModelError:
            return estimates
        except Exception:
            logger.warning("Admission LOS estimates unavailable: prediction failed")
            return estimates
        estimates.update(
            (encounter_id, days)
            for encounter_id, days in zip(missing, predictions, strict=True)
            if isfinite(days) and days > 0
        )
    return estimates
~~~

</details>

<a id="backend-services-surge-py"></a>

## [backend/services/surge.py](../backend/services/surge.py)

Runs the adaptive planner and returns its engine and interrupt count.

**[run_adaptive](../backend/services/surge.py#L11)**

~~~python
run_adaptive(state, patients, hours, collector, *, models=None, seed=0, predictor=None)
~~~

Return expressions

~~~python
(env.env.engine, interrupts)
~~~

<details><summary>Follow the implementation</summary>

~~~python
def run_adaptive(state, patients, hours, collector, *, models=None, seed=0, predictor=None):
    if models is None:
        models = Path(__file__).resolve().parents[2] / "models" / "serving"
    surge = SurgeAgent.load(models / "surge_agent.npz")
    resource = ResourceManagerAgent.load(models / "resource_agent.npz")
    if predictor is None:
        try:
            predictor = get_los_predictor()
        except LOSModelError:
            predictor = FallbackLOSPredictor()
    base = CareGridHospitalEnv(max_episode_days=hours / 24, observation_version=2, los_predictor=predictor)
    env = CareGridMAEnv(base_env=base)
    obs, _ = env.reset(seed=seed, options={"initial_state": state, "patients": patients, "on_tick": collector.on_tick})
    interrupts = 0
    while not env.env._done:
        mode = surge.predict(obs)
        env.current_mode = mode
        action = resource.predict(env.get_resource_obs(), valid_mask=env.valid_resource_actions())
        obs, _, terminated, truncated, info = env.step((mode, action))
        interrupts += int(info["macro_interrupt"])
        if terminated or truncated:
            break
    return env.env.engine, interrupts
~~~

</details>

<a id="backend-api-main-py"></a>

## [backend/api/main.py](../backend/api/main.py)

Provides the recommendation, operator decision, health and surge HTTP entry points.

**[get_allocation_service](../backend/api/main.py#L75)**

~~~python
get_allocation_service() -> AllocationService
~~~

<details><summary>Follow the implementation</summary>

~~~python
def get_allocation_service() -> AllocationService:
    global _allocation_service
    if _allocation_service is None:
        model_path = os.getenv("ALLOCATION_MODEL_PATH")
        _allocation_service = AllocationService(model_path=model_path)
    return _allocation_service
~~~

</details>

**[los_health](../backend/api/main.py#L126)**

~~~python
los_health(response: Response) -> LOSModelStatus
~~~

<details><summary>Follow the implementation</summary>

~~~python
@app.get("/health/los", responses={503: {"model": LOSModelStatus}})
def los_health(response: Response) -> LOSModelStatus:
    status = get_los_model_status()
    if status.status == "fallback":
        response.status_code = 503
    return status
~~~

</details>

**[_persist_recommendation](../backend/api/main.py#L133)**

~~~python
_persist_recommendation(db: Session, *, patient: Patient, response: dict, current_user: User) -> dict
~~~

Save the displayed result before returning it to the caller.

<details><summary>Follow the implementation</summary>

~~~python
def _persist_recommendation(
    db: Session,
    *,
    patient: Patient,
    response: dict,
    current_user: User,
) -> dict:
    """Save the displayed result before returning it to the caller.

    The request contract supplies a patient ID, not an Encounter ID. Associate
    history only when there is exactly one matching WAITING Encounter; otherwise
    keep encounter_id NULL rather than guessing which admission it belongs to.
    """
    try:
        waiting_encounters = (
            db.query(Encounter.encounter_id)
            .filter(
                Encounter.patient_id == patient.patient_id,
                Encounter.status == "WAITING",
            )
            .all()
        )
        encounter_id = waiting_encounters[0][0] if len(waiting_encounters) == 1 else None
        safety = response.get("safety") or {}
        row = AllocationRecommendation(
            patient_id=patient.patient_id,
            encounter_id=encounter_id,
            algorithm=response["algorithm"],
            status=response["status"],
            recommended_bed_id=response.get("recommended_bed_id"),
            proposed_action=response.get("proposed_action"),
            final_action=response.get("final_action"),
            proposed_bed_type=response.get("proposed_bed_type"),
            final_bed_type=response.get("final_bed_type"),
            safety_overridden=safety.get("overridden"),
            safety_rule_triggered=safety.get("rule_triggered"),
            safety_original_action=safety.get("original_action"),
            safety_reason=safety.get("reason"),
            explanation=response.get("explanation"),
            q_values=response.get("q_values"),
            los_estimate_days=response.get("los_estimate_days"),
            # ServingResult currently exposes no model version, so this remains NULL.
            model_version=None,
            reason=response["reason"],
            requested_by=current_user.id,
        )
        db.add(row)
        db.flush()
        response["recommendation_id"] = row.recommendation_id
        db.commit()
        return response
    except Exception:
        db.rollback()
        raise
~~~

</details>

**[recommend_allocation](../backend/api/main.py#L820)**

~~~python
recommend_allocation(request: AllocationRecommendRequest, db: Session=Depends(get_db), current_user: User=Depends(require_permission('allocation:recommend')))
~~~

Return expressions

~~~python
_persist_recommendation(db, patient=patient, response=response, current_user=current_user)
~~~

<details><summary>Follow the implementation</summary>

~~~python
@app.post("/allocation/recommend", response_model=AllocationRecommendResponse | DQNAllocationRecommendResponse, response_model_exclude_unset=True,)
def recommend_allocation(
    request: AllocationRecommendRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("allocation:recommend")),
):
    # 1. Find the patient
    patient = db.query(Patient).filter(
        Patient.patient_id == request.patient_id
    ).first()

    if patient is None:
        raise HTTPException(
            status_code=404,
            detail="Patient not found",
        )

    # 2. Only waiting patients can receive recommendations
    if patient.current_status.upper() != "WAITING":
        raise HTTPException(
            status_code=409,
            detail="Patient is not waiting for allocation",
        )

    # 3. Validate acuity (the shared rules only accept 1-5)
    try:
        candidate_bed_types(patient.acuity)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid patient acuity",
        )

    sim_patient = to_simulator_patient(patient)
    sim_state = build_hospital_state(db)
    # 4. Handle requested algorithm
    algo = getattr(request, "algorithm", "rule_based") or "rule_based"
    if algo == "dqn_safe":
        service = get_allocation_service()
        all_waiting = db.query(Patient).filter(Patient.current_status == "WAITING").all()
        patients_by_id = {p.patient_id: to_simulator_patient(p) for p in all_waiting}
        res = service.recommend(sim_patient, sim_state, patients_by_id=patients_by_id)
        response = {
            "patient_id": patient.patient_id,
            "recommended_bed_id": res.recommended_bed_id,
            "algorithm": res.algorithm,
            "reason": "; ".join(res.reasons) if res.reasons else "",
            "status": res.status,
            "explanation": asdict(explain(sim_patient, sim_state, res.proposed_action, res.final_action,
                                          res.q_values, res.safety.to_dict())),
            "safety": res.safety.to_dict(),
            "q_values": res.q_values,
            "los_estimate_days": res.los_estimate_days,
            "los_model_status": res.los_model_status,
            "proposed_action": res.proposed_action,
            "final_action": res.final_action,
            "proposed_bed_type": res.proposed_bed_type,
            "final_bed_type": res.final_bed_type,
        }
        return _persist_recommendation(
            db, patient=patient, response=response, current_user=current_user
        )

    # Legacy requests without an explicit algorithm retain their original response shape.
    # Default: rule-based allocation (same code the simulator uses)
    result = recommend(
        sim_patient, sim_state, DEFAULT_ALGORITHM,
    )

    action = ACTIONS.index(sim_state.beds[result.decision.bed_id].bed_type) if result.decision else 3
    explanation = asdict(explain(sim_patient, sim_state, action, action, None, None))
    if result.decision is None:
        response = {
            "patient_id": patient.patient_id,
            "recommended_bed_id": None,
            **({"explanation": explanation} if "algorithm" in request.model_fields_set else {}),
            "algorithm": DEFAULT_ALGORITHM,
            "reason": result.reason,
            "status": "NO_SUITABLE_BED",
        }
        return _persist_recommendation(
            db, patient=patient, response=response, current_user=current_user
        )

    response = {
        "patient_id": patient.patient_id,
        "recommended_bed_id": result.decision.bed_id,
        **({"explanation": explanation} if "algorithm" in request.model_fields_set else {}),
        "algorithm": DEFAULT_ALGORITHM,
        "reason": result.reason,
        "status": "RECOMMENDED",
    }
    return _persist_recommendation(
        db, patient=patient, response=response, current_user=current_user
    )
~~~

</details>

**[reject_allocation](../backend/api/main.py#L917)**

~~~python
reject_allocation(request: AllocationRejectRequest, db: Session=Depends(get_db), current_user: User=Depends(require_permission('allocation:reject')))
~~~

Return expressions

~~~python
{'recommendation_id': recommendation.recommendation_id, 'patient_id': patient.patient_id, 'status': 'REJECTED', 'reason': request.reason}
~~~

<details><summary>Follow the implementation</summary>

~~~python
@app.post("/allocation/reject")
def reject_allocation(
    request: AllocationRejectRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("allocation:reject")),
):
    try:
        recommendation_id = request.recommendation_id
        if recommendation_id is None:
            # Legacy patient-only requests are accepted only when there is exactly
            # one eligible recommendation to identify. Keep lookup order aligned
            # with ID-based requests: recommendation first, then patient.
            patient = db.get(Patient, request.patient_id)
            if patient is None:
                raise HTTPException(status_code=404, detail="Patient not found")
            if patient.current_status.upper() != "WAITING":
                raise HTTPException(
                    status_code=409,
                    detail="Patient is not waiting for allocation",
                )
            candidate_ids = db.query(AllocationRecommendation.recommendation_id).filter(
                AllocationRecommendation.patient_id == request.patient_id,
                AllocationRecommendation.status == "RECOMMENDED",
                AllocationRecommendation.recommended_bed_id.is_not(None),
                AllocationRecommendation.decision_status.is_(None),
                AllocationRecommendation.decision_reason.is_(None),
                AllocationRecommendation.decided_by.is_(None),
                AllocationRecommendation.decided_at.is_(None),
                AllocationRecommendation.consumed_at.is_(None),
            ).all()
            if len(candidate_ids) != 1:
                raise HTTPException(
                    status_code=409,
                    detail="A unique recommendation_id is required to reject this recommendation",
                )
            recommendation_id = candidate_ids[0][0]

        recommendation = (
            db.query(AllocationRecommendation)
            .filter(AllocationRecommendation.recommendation_id == recommendation_id)
            .with_for_update()
            .populate_existing()
            .first()
        )
        if recommendation is None:
            raise HTTPException(status_code=404, detail="Recommendation not found")

        if request.patient_id is not None and request.patient_id != recommendation.patient_id:
            raise HTTPException(
                status_code=409,
                detail="Recommendation does not belong to the specified patient",
            )

        patient = (
            db.query(Patient)
            .filter(Patient.patient_id == recommendation.patient_id)
            .with_for_update()
            .populate_existing()
            .first()
        )
        if patient is None:
            raise HTTPException(status_code=404, detail="Patient not found")
        if patient.current_status.upper() != "WAITING":
            raise HTTPException(
                status_code=409,
                detail="Patient is not waiting for allocation",
            )

        if any((
            recommendation.decision_status is not None,
            recommendation.decision_reason is not None,
            recommendation.decided_by is not None,
            recommendation.decided_at is not None,
        )) or recommendation.consumed_at is not None:
            raise HTTPException(status_code=409, detail="Recommendation has already been decided")

        if (
            recommendation.status.upper() != "RECOMMENDED"
            or recommendation.recommended_bed_id is None
        ):
            raise HTTPException(status_code=409, detail="Recommendation is not eligible for rejection")

        if recommendation.encounter_id is not None:
            encounter = (
                db.query(Encounter)
                .filter(Encounter.encounter_id == recommendation.encounter_id)
                .with_for_update()
                .populate_existing()
                .first()
            )
            if (
                encounter is None
                or encounter.patient_id != recommendation.patient_id
                or encounter.status.upper() != "WAITING"
            ):
                raise HTTPException(
                    status_code=409,
                    detail="Recommendation Encounter is no longer waiting",
                )

        now = datetime.now(timezone.utc)
        recommendation.decision_status = "REJECTED"
        recommendation.decision_reason = request.reason
        recommendation.decided_by = current_user.id
        recommendation.decided_at = now
        # consumed_at has no defined use in the current workflow; leave it unchanged.
        db.add(AuditLog(
            patient_id=patient.patient_id,
            bed_id=recommendation.recommended_bed_id,
            action="REJECTED",
            algorithm="operator_override",
            timestamp=now,
        ))
        db.commit()
    except HTTPException:
        db.rollback()
        raise
    except Exception:
        db.rollback()
        raise

    return {
        "recommendation_id": recommendation.recommendation_id,
        "patient_id": patient.patient_id,
        "status": "REJECTED",
        "reason": request.reason,
    }
~~~

</details>

**[approve_allocation](../backend/api/main.py#L1046)**

~~~python
approve_allocation(request: AllocationApproveRequest, db: Session=Depends(get_db), current_user: User=Depends(require_permission('allocation:approve')))
~~~

Return expressions

~~~python
{'patient_id': admitted_encounter.patient_id, 'bed_id': recommendation.recommended_bed_id, 'status': 'APPROVED'}
~~~

<details><summary>Follow the implementation</summary>

~~~python
@app.post("/allocation/approve", response_model=AllocationApproveResponse)
def approve_allocation(
    request: AllocationApproveRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("allocation:approve")),
):
    try:
        legacy_operator_override = request.recommendation_id is None
        if legacy_operator_override:
            # Preserve the old patient_id + bed_id request safely by turning it
            # into an explicit, persisted operator override. The lifecycle service
            # still validates availability, acuity, isolation, and equipment.
            patient = (
                db.query(Patient)
                .filter(Patient.patient_id == request.patient_id)
                .with_for_update()
                .populate_existing()
                .first()
            )
            if patient is None:
                raise HTTPException(status_code=404, detail="Patient not found")
            if patient.current_status.upper() != "WAITING":
                raise HTTPException(status_code=409, detail="Patient is not waiting for allocation")

            if request.encounter_id is not None:
                encounter = (
                    db.query(Encounter)
                    .filter(Encounter.encounter_id == request.encounter_id)
                    .with_for_update()
                    .populate_existing()
                    .first()
                )
                if encounter is None:
                    raise LifecycleNotFound("Encounter not found")
                if encounter.patient_id != patient.patient_id:
                    raise LifecycleValidationError(
                        "Encounter does not belong to the specified patient"
                    )
                if encounter.status.upper() != "WAITING":
                    raise LifecycleConflict("Encounter is no longer waiting for allocation")
            else:
                encounter = (
                    db.query(Encounter)
                    .filter(
                        Encounter.patient_id == patient.patient_id,
                        Encounter.status == "WAITING",
                    )
                    .order_by(Encounter.encounter_id.desc())
                    .with_for_update()
                    .first()
                )
                if encounter is None:
                    encounter = create_encounter(db, patient.patient_id)

            recommendation = AllocationRecommendation(
                patient_id=patient.patient_id,
                encounter_id=encounter.encounter_id,
                algorithm="operator_override",
                status="RECOMMENDED",
                recommended_bed_id=request.bed_id,
                reason="Operator-selected bed through the legacy approval request",
                requested_by=current_user.id,
            )
            db.add(recommendation)
            db.flush()
        else:
            recommendation = (
                db.query(AllocationRecommendation)
                .filter(
                    AllocationRecommendation.recommendation_id == request.recommendation_id
                )
                .with_for_update()
                .populate_existing()
                .first()
            )
            if recommendation is None:
                raise HTTPException(status_code=404, detail="Recommendation not found")

        if request.patient_id is not None and request.patient_id != recommendation.patient_id:
            raise HTTPException(
                status_code=409,
                detail="Recommendation does not belong to the specified patient",
            )
        if request.bed_id is not None and request.bed_id != recommendation.recommended_bed_id:
            raise HTTPException(
                status_code=409,
                detail="Requested bed does not match the persisted recommendation",
            )
        if (
            request.encounter_id is not None
            and request.encounter_id != recommendation.encounter_id
        ):
            raise HTTPException(
                status_code=409,
                detail="Requested Encounter does not match the persisted recommendation",
            )

        if (
            recommendation.decision_status is not None
            or recommendation.decision_reason is not None
            or recommendation.decided_by is not None
            or recommendation.decided_at is not None
        ):
            raise HTTPException(
                status_code=409,
                detail="Recommendation has already been decided",
            )
        if recommendation.consumed_at is not None:
            raise HTTPException(
                status_code=409,
                detail="Recommendation has already been consumed",
            )
        if recommendation.status.upper() != "RECOMMENDED":
            raise HTTPException(status_code=409, detail="Recommendation is not successful")
        if recommendation.recommended_bed_id is None:
            raise HTTPException(status_code=409, detail="Recommendation has no bed to approve")
        if recommendation.encounter_id is None:
            raise HTTPException(
                status_code=409,
                detail="Recommendation is not linked to an Encounter; request a new recommendation",
            )
        if recommendation.algorithm not in {
            "rule_based",
            "dqn_safe",
            "rule_based_fallback",
            "operator_override",
        }:
            raise HTTPException(
                status_code=409,
                detail="Recommendation algorithm is not supported for approval",
            )

        patient = (
            db.query(Patient)
            .filter(Patient.patient_id == recommendation.patient_id)
            .with_for_update()
            .populate_existing()
            .first()
        )
        encounter = (
            db.query(Encounter)
            .filter(Encounter.encounter_id == recommendation.encounter_id)
            .with_for_update()
            .populate_existing()
            .first()
        )
        if patient is None:
            raise HTTPException(status_code=404, detail="Patient not found")
        if encounter is None:
            raise HTTPException(
                status_code=409,
                detail="Recommendation Encounter no longer exists",
            )
        if encounter.patient_id != recommendation.patient_id:
            raise HTTPException(status_code=409, detail="Encounter belongs to a different patient")
        if encounter.status.upper() != "WAITING":
            raise HTTPException(status_code=409, detail="Encounter is no longer waiting for allocation")
        if patient.current_status.upper() != "WAITING":
            raise HTTPException(status_code=409, detail="Patient is not waiting for allocation")

        if recommendation.algorithm == "dqn_safe":
            if (
                recommendation.proposed_action is None
                or recommendation.final_action is None
                or recommendation.safety_overridden is None
                or recommendation.safety_original_action != recommendation.proposed_action
            ):
                raise HTTPException(
                    status_code=409,
                    detail="DQN recommendation safety metadata is incomplete",
                )

            arrival_time = encounter.arrival_time
            if arrival_time.tzinfo is not None:
                arrival_time = arrival_time.astimezone(timezone.utc).replace(tzinfo=None)
            sim_patient = SimulatorPatient(
                patient_id=patient.patient_id,
                age_group=patient.age_group,
                acuity=encounter.acuity,
                specialty=encounter.specialty,
                predicted_los=encounter.predicted_los,
                isolation_required=encounter.isolation_required,
                ventilator_required=encounter.ventilator_required,
                arrival_time=arrival_time,
            )
            safety_decision = get_allocation_service().safety_layer.review(
                sim_patient,
                build_hospital_state(db),
                recommendation.proposed_action,
            )
            current_safety_reason = "; ".join(safety_decision.reason_codes) or None
            if (
                safety_decision.final_action != recommendation.final_action
                or safety_decision.was_overridden != recommendation.safety_overridden
                or safety_decision.guardrail_triggered != recommendation.safety_rule_triggered
                or current_safety_reason != recommendation.safety_reason
            ):
                raise HTTPException(
                    status_code=409,
                    detail="DQN recommendation failed current safety validation",
                )
            if not 0 <= safety_decision.final_action < len(BED_ACTIONS):
                raise HTTPException(
                    status_code=409,
                    detail="DQN recommendation does not resolve to a bed",
                )
            expected_bed_type = BED_ACTIONS[safety_decision.final_action]
            current_bed_type = db.query(Bed.bed_type).filter(
                Bed.bed_id == recommendation.recommended_bed_id
            ).scalar()
            if current_bed_type is None:
                raise HTTPException(status_code=404, detail="Recommended bed not found")
            if (
                recommendation.final_bed_type != expected_bed_type
                or current_bed_type != expected_bed_type
            ):
                raise HTTPException(
                    status_code=409,
                    detail="DQN recommendation bed no longer matches its safe action",
                )

        now = datetime.now(timezone.utc)
        admitted_encounter = approve_encounter(
            db,
            encounter.encounter_id,
            recommendation.recommended_bed_id,
            actor_id=current_user.id,
            equipment_id=request.equipment_id if legacy_operator_override else None,
            algorithm=recommendation.algorithm,
            los_estimate_days=recommendation.los_estimate_days,
        )
        claimed = db.execute(
            update(AllocationRecommendation)
            .where(
                AllocationRecommendation.recommendation_id == recommendation.recommendation_id,
                AllocationRecommendation.decision_status.is_(None),
                AllocationRecommendation.decision_reason.is_(None),
                AllocationRecommendation.decided_by.is_(None),
                AllocationRecommendation.decided_at.is_(None),
                AllocationRecommendation.consumed_at.is_(None),
                AllocationRecommendation.status == "RECOMMENDED",
                AllocationRecommendation.recommended_bed_id == recommendation.recommended_bed_id,
                AllocationRecommendation.encounter_id == admitted_encounter.encounter_id,
            )
            .values(
                decision_status="APPROVED",
                decided_by=current_user.id,
                decided_at=now,
            )
        )
        if claimed.rowcount != 1:
            raise LifecycleConflict("Recommendation has already been decided or consumed")

        db.add(AuditLog(
            patient_id=admitted_encounter.patient_id,
            bed_id=recommendation.recommended_bed_id,
            action="APPROVED",
            algorithm=recommendation.algorithm,
            timestamp=now,
        ))
        db.commit()
    except LifecycleError as exc:
        db.rollback()
        _raise_lifecycle_http_error(exc)
    except HTTPException:
        db.rollback()
        raise
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Approval conflicts with current resource assignments",
        ) from exc
    except Exception as exc:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Allocation failed; changes were rolled back",
        ) from exc

    return {
        "patient_id": admitted_encounter.patient_id,
        "bed_id": recommendation.recommended_bed_id,
        "status": "APPROVED",
    }
~~~

</details>

**[simulate_surge](../backend/api/main.py#L1333)**

~~~python
simulate_surge(request: SurgeSimulationRequest, db: Session=Depends(get_db), current_user: User=Depends(require_permission('surge:simulate')))
~~~

See the structured return fields in the implementation.

<details><summary>Follow the implementation</summary>

~~~python
@app.post("/surge/simulate", response_model=SurgeSimulationResponse, response_model_exclude_unset=True)
def simulate_surge(
    request: SurgeSimulationRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_permission("surge:simulate")),
):
    try:
        # Resolve the dataset directory from the project root.
        data_dir = Path(__file__).resolve().parents[2] / "data" / "synthetic"

        # Load fresh in-memory state and patient objects.
        state = load_hospital_state(data_dir)
        patients = load_patients(data_dir)

        if not patients:
            raise HTTPException(
                status_code=500,
                detail="No patients were loaded for simulation.",
            )

        # Start the simulation at the earliest patient arrival.
        original_start = min(p.arrival_time for p in patients)
        window_start = original_start
        window_end = window_start + timedelta(hours=request.duration_hours)

        # Compress or expand arrival offsets around the original start.
        multiplier = request.arrival_rate_multiplier
        for patient in patients:
            offset = patient.arrival_time - original_start
            patient.arrival_time = original_start + offset / multiplier

        # Collect measurements across the requested simulation window.
        collector = MetricsCollector(window_start, window_end)
        operations = None
        if request.adaptive:
            from backend.services.surge import run_adaptive
            engine, interrupts = run_adaptive(state, patients, request.duration_hours, collector)
            operations = {
                "macro_interrupts": interrupts,
                "fatigue": engine.state.nurse_fatigue_index,
                "overtime_minutes": engine.state.turnaround_overtime_minutes,
                "transfer_requests": len(engine.transfer_requests),
            }
        else:
            engine = SimulationEngine(state, patients)
            engine.seed_arrivals()
            engine.run(max_time=window_end, on_tick=collector.on_tick)

        # Account for the interval between the last event and window end.
        engine._advance_clock(window_end)
        collector.on_tick(state)

        patients_arrived = sum(
        1 for patient in patients
        if patient.arrival_time <= window_end
    )

        metrics = compute_metrics(engine, collector)
        waiting_patients = [
        patient
        for patient in engine.patients.values()
        if patient.status == "WAITING"
        and patient.arrival_time <= window_end
    ]

        elapsed_waits = [
            (window_end - patient.arrival_time).total_seconds() / 60
            for patient in waiting_patients
        ]

        metrics["waiting_patients_elapsed_wait_min"] = {
            "avg": round(sum(elapsed_waits) / len(elapsed_waits), 2)
            if elapsed_waits else 0.0,
            "max": round(max(elapsed_waits), 2)
            if elapsed_waits else 0.0,
        }

        if operations is not None:
            from backend.models import SurgeSimulationRun
            operations.update(fatigue=state.nurse_fatigue_index, overtime_minutes=state.turnaround_overtime_minutes)
            run = SurgeSimulationRun(requested_by=current_user.id, parameters=request.model_dump(),
                                     operations=operations)
            db.add(run)
            db.commit()
        return {
            "status": "COMPLETED",
            **({
                "operations": operations,
                "los_model_status": get_los_model_status().status,
            } if operations is not None else {}),
            "arrival_rate_multiplier": multiplier,
            "duration_hours": request.duration_hours,
            "patients_arrived": patients_arrived,
            "simulation_start": window_start.isoformat(),
            "simulation_end": window_end.isoformat(),
            "metrics": metrics,
        }

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail=f"Surge simulation failed: {exc}",
        ) from exc
~~~

</details>

<a id="backend-api-telemetry-py"></a>

## [backend/api/telemetry.py](../backend/api/telemetry.py)

Validates live observations, records NEWS2/SOFA assessments and returns clinical activity.

<details><summary>Module constants and configured values</summary>

~~~python
router = APIRouter()
~~~

</details>

### [ClassicSofaAssessment](../backend/api/telemetry.py#L16)

Worst daily inputs. Catecholamines are in micrograms/kg/min for at least one hour.

Fields and defaults

~~~python
pao2_fio2_mmhg: float = Field(gt=0, allow_inf_nan=False)
respiratory_support: bool
platelets_10e9_l: float = Field(ge=0, allow_inf_nan=False)
bilirubin_mg_dl: float = Field(ge=0, allow_inf_nan=False)
map_mmhg: float = Field(ge=0, le=400)
dopamine: float = Field(ge=0, allow_inf_nan=False)
dobutamine: float = Field(ge=0, allow_inf_nan=False)
epinephrine: float = Field(ge=0, allow_inf_nan=False)
norepinephrine: float = Field(ge=0, allow_inf_nan=False)
glasgow_coma_scale: int = Field(ge=3, le=15)
creatinine_mg_dl: float = Field(ge=0, allow_inf_nan=False)
urine_ml_24h: float = Field(ge=0, allow_inf_nan=False)
~~~

### [TelemetryRecordRequest](../backend/api/telemetry.py#L32)

Fields and defaults

~~~python
sofa: ClassicSofaAssessment | None = None
respiratory_rate: int = Field(ge=0, le=150)
spo2: float = Field(ge=0, le=100)
systolic_bp: int = Field(ge=0, le=400)
pulse: int = Field(ge=0, le=400)
temperature: float = Field(ge=20, le=50, multiple_of=0.1)
consciousness: Literal["A", "C", "V", "P", "U"]
supplemental_oxygen: bool
oxygen_scale: Literal[1, 2] = 1
~~~

**[TelemetryRecordRequest.normalize_consciousness](../backend/api/telemetry.py#L45)**

~~~python
TelemetryRecordRequest.normalize_consciousness(cls, value)
~~~

Return expressions

~~~python
names.get(value, value) if isinstance(value, str) else value
~~~

<details><summary>Follow the implementation</summary>

~~~python
@field_validator("consciousness", mode="before")
@classmethod
def normalize_consciousness(cls, value):
    names = {"ALERT": "A", "NEW CONFUSION": "C", "VOICE": "V", "PAIN": "P", "UNRESPONSIVE": "U"}
    value = value.strip().upper() if isinstance(value, str) else value
    return names.get(value, value) if isinstance(value, str) else value
~~~

</details>

**[record_telemetry](../backend/api/telemetry.py#L52)**

~~~python
record_telemetry(patient_id: str, request: TelemetryRecordRequest, db: Session=Depends(get_db), user=Depends(require_permission('patients:intake')))
~~~

Return expressions

~~~python
{'encounter_id': encounter.encounter_id, 'news2': score, 'risk': risk, 'transfer_requested': transfer, 'classic_sofa': sofa}
~~~

<details><summary>Follow the implementation</summary>

~~~python
@router.post("/patients/{patient_id}/telemetry", status_code=201)
def record_telemetry(patient_id: str, request: TelemetryRecordRequest,
                     db: Session = Depends(get_db), user=Depends(require_permission("patients:intake"))):
    patient = db.get(Patient, patient_id, with_for_update=True)
    if patient is None:
        raise HTTPException(404, "Patient not found")
    if patient.age_group == "0-17":
        raise HTTPException(422, "This intake profile requires an adult patient for NEWS2")
    encounter = db.scalar(select(Encounter).where(Encounter.patient_id == patient_id,
                          Encounter.status == "ADMITTED").with_for_update())
    if encounter is None:
        raise HTTPException(409, "Telemetry requires an admitted encounter")
    bed = db.scalar(select(Bed).join(BedAssignment).where(
        BedAssignment.encounter_id == encounter.encounter_id, BedAssignment.released_at.is_(None)))
    if bed is None:
        raise HTTPException(409, "Active bed assignment is missing")
    observations = request.model_dump(exclude={"sofa"})
    score, risk = news2(**observations)
    sofa = None
    if request.sofa:
        inputs = request.sofa.model_dump()
        sofa = classic_sofa(**inputs)
        observations["classic_sofa"] = {"inputs": inputs, **sofa}
    encounter.clinical_risk = risk
    transfer = score >= 7 and bed.bed_type in ("WARD", "STEP_DOWN")
    if score >= 7:
        patient.acuity = encounter.acuity = 5
        db.add(AuditLog(patient_id=patient_id, bed_id=bed.bed_id, action="NEWS2_EMERGENCY", algorithm="news2"))
    if transfer:
        db.add(AuditLog(patient_id=patient_id, bed_id=bed.bed_id, action="ICU_TRANSFER_REQUEST", algorithm="news2"))
    db.add(TelemetryRecord(encounter_id=encounter.encounter_id, observations=observations,
                           score=score, risk=risk, transfer_requested=transfer))
    db.commit()
    return {"encounter_id": encounter.encounter_id, "news2": score, "risk": risk, "transfer_requested": transfer, "classic_sofa": sofa}
~~~

</details>

**[clinical_activity](../backend/api/telemetry.py#L88)**

~~~python
clinical_activity(db: Session=Depends(get_db), user=Depends(require_permission('patients:read')))
~~~

See the structured return fields in the implementation.

<details><summary>Follow the implementation</summary>

~~~python
@router.get("/clinical/activity")
def clinical_activity(db: Session = Depends(get_db), user=Depends(require_permission("patients:read"))):
    from backend.models import FhirResource
    rows = db.execute(select(TelemetryRecord, Encounter.patient_id).join(Encounter)
                      .order_by(TelemetryRecord.id.desc()).limit(20))
    return {
        "telemetry": [{"patient_id": pid, "observed_at": record.observed_at, "news2": record.score,
                       "risk": record.risk, "transfer_requested": record.transfer_requested,
                       "sofa": record.observations.get("classic_sofa", {}).get("score")}
                      for record, pid in rows],
        "fhir_encounters": db.scalars(select(FhirResource.reference).where(
            FhirResource.reference.like("Encounter/%")).order_by(FhirResource.reference).limit(20)).all(),
    }
~~~

</details>

<a id="artifact-ledger"></a>

## Artifact ledger

* [ml/los/models/los_rf_v1.joblib](../ml/los/models/los_rf_v1.joblib) / 1,580,429 bytes / SHA-256 33652adb700a7bf3adee2bff7709adf43d019bd8ed9cd042bd4dff7dc76ff24e
* [ml/los/models/los_rf_v1.metadata.json](../ml/los/models/los_rf_v1.metadata.json) / 3,220 bytes / SHA-256 94327967fe25b44d8d5f2ceca3312753386969e16079a4d92acfb64d51afffbe
* [models/candidates/adaptive_marl_v1/marl_agents.metadata.json](../models/candidates/adaptive_marl_v1/marl_agents.metadata.json) / 573 bytes / SHA-256 ba511c89cd9145af6e98327e39a9dc4100dd37ba1cd7e5cee0728e99ae16ebd0
* [models/candidates/adaptive_marl_v1/resource_agent.npz](../models/candidates/adaptive_marl_v1/resource_agent.npz) / 634 bytes / SHA-256 9722e7e4b399b4b3ecf076a754dc2e7693c78209990d009e3c32060fc7ece950
* [models/candidates/adaptive_marl_v1/surge_agent.npz](../models/candidates/adaptive_marl_v1/surge_agent.npz) / 546 bytes / SHA-256 d436a2989d05acf09d4c6e0d88e146234b77a1571e603b734e23af1a82bc79ba
* [models/serving/dqn_x6_obs_v2.metadata.json](../models/serving/dqn_x6_obs_v2.metadata.json) / 525 bytes / SHA-256 6b80dcb0fdbebba0e1a8736b84875c6a217a6d4a9cf27fb64ccda34840373fea
* [models/serving/dqn_x6_obs_v2.npz](../models/serving/dqn_x6_obs_v2.npz) / 78,766 bytes / SHA-256 9d680c9ef713c8bccfd636f8a42885613879d8bd05183fc308c6f5b4a675ad6f
* [models/serving/marl_agents.metadata.json](../models/serving/marl_agents.metadata.json) / 225 bytes / SHA-256 ae2995e93704b682ffe7150efd4ca521557e100262631b082741a9752d9bf4aa
* [models/serving/resource_agent.npz](../models/serving/resource_agent.npz) / 634 bytes / SHA-256 4bdd6f5b34af6d0bd41180d3d65a0457bb15d328d038f309c2bfe1a614a966ea
* [models/serving/surge_agent.npz](../models/serving/surge_agent.npz) / 546 bytes / SHA-256 e65d9c9ad3552336dbcf69397ae949c759224b9d38b2f190fdab372a1e8a4489

### Retained DQN runs

The minimum logged row and final row are observed values. Checkpoint eligibility can depend on burn-in. Smoke and early DQN runs use their own settings.

| Run and metadata | Log | Selected step | Selected-checkpoint validation | Minimum logged score @ step | Final logged score @ step |
|---|---|---:|---:|---|---|
| [dqn_v1_s0](../rl/agents/models/dqn_v1_s0/metadata.json) | [CSV](../rl/agents/models/dqn_v1_s0/val_log.csv) | 300000 | 1661.2744 | 1218.5569 @ 250000 | 2359.4047 @ 1000000 |
| [dqn_v1_s1](../rl/agents/models/dqn_v1_s1/metadata.json) | [CSV](../rl/agents/models/dqn_v1_s1/val_log.csv) | 300000 | 1414.6245 | 1272.7074 @ 50000 | 2320.1871 @ 1000000 |
| [smoke](../rl/agents/models/smoke/metadata.json) | [CSV](../rl/agents/models/smoke/val_log.csv) | 20000 | 1675.637 | 1675.637 @ 20000 | 1675.637 @ 20000 |
| [x1_double_dqn](../rl/agents/models/x1_double_dqn/metadata.json) | [CSV](../rl/agents/models/x1_double_dqn/val_log.csv) | 200000 | 1313.3914 | 1313.3914 @ 200000 | 1731.6424 @ 300000 |
| [x6_obs_v2](../rl/agents/models/x6_obs_v2/metadata.json) | [CSV](../rl/agents/models/x6_obs_v2/val_log.csv) | 125000 | 1231.4331 | 1231.4331 @ 125000 | 2200.6149 @ 300000 |
| [x7_combo](../rl/agents/models/x7_combo/metadata.json) | [CSV](../rl/agents/models/x7_combo/val_log.csv) | 225000 | 1694.1983 | 1694.1983 @ 225000 | 5407.4902 @ 300000 |

### Curated benchmark records

* [experiments/results/curated/adaptive_marl_v1.json](../experiments/results/curated/adaptive_marl_v1.json) / days, initial_state, sha256, summary, pairs
* [experiments/results/curated/marl_evaluation.json](../experiments/results/curated/marl_evaluation.json) / normal, moderate_surge, severe_surge, icu_shortage, equipment_shortage, staff_shortage, combined_crisis
* [experiments/results/curated/phase10_scenarios.json](../experiments/results/curated/phase10_scenarios.json) / icu_shortage, equipment_shortage, staff_shortage, combined_crisis
* [experiments/results/curated/phase8_baselines_val.json](../experiments/results/curated/phase8_baselines_val.json) / meta, summary, action_distribution, runs
* [experiments/results/curated/phase8_final_evaluation.json](../experiments/results/curated/phase8_final_evaluation.json) / meta, summary, action_distribution, runs
