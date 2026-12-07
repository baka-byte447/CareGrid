# CareGrid | ML, reinforcement learning and simulation

**B.Tech presentation and viva guide · ML / RL & Simulation Lead**

**Opening answer.** “An acuity-4 patient can use ICU or step-down. If both beds are free, assigning ICU is legal. It can still make the next acuity-5 patient wait, because that patient can only use ICU. CareGrid lets us replay this choice across identical patient streams, measure who waited, and show an operator which bed the policy recommends and why.”

Use sections 1, 3 and 4 for a presentation. Use section 2 and the [file-by-file function reference](ml_rl_source_reference.md) for a code viva. Section 5 gives short oral answers. All clinical thresholds below describe the repository’s simulated or configured behavior.

## 1. From patient arrivals to a served recommendation

1. **Create comparable demand.** A single CSV lets a policy memorize arrivals. Generate patients from a known seed, vary the load and replay the same stream for each competing policy. A normal base rate of 0.8/hour gives 19.2 arrivals/day before hourly modulation. Moderate and severe use 1.3 and 2.2/hour. The generator samples exponential interarrival times using the current hour’s modifier and clamps the interval to at least half a minute. This calibration makes a 100-bed hospital with roughly four-day stays a meaningful capacity experiment. [Generator](../data/synthetic/generate_synthetic_data.py) · [Streams](../simulator/patients/streams.py)
2. **Build a clock and a record of consequences.** Admission occupies a bed and possibly a ventilator. Discharge releases equipment immediately and starts 25 minutes of bed cleaning. A bed release can make an older queued patient feasible. A discrete-event engine jumps between these changes, so six hours with no event still count as six hours of waiting. Occupancy, patient outcomes and an independently coded audit make unlike policies comparable. [Engine](../simulator/hospital/engine.py) · [Metrics](../simulator/metrics/collector.py) · [Audit](../simulator/metrics/audit.py)
3. **Make the simple alternatives competitive.** B1 tries the preferred feasible tier in rule-table order. H1 reverses that order to conserve high-tier capacity. H2 reserves ward isolation capacity by restricting acuity-3 isolation patients to step-down. H3 combines H1 and H2. Each can return WAIT. These are executable controls. H1 remains the strongest normal-demand comparator in the held-out table. [Policies](../rl/evaluation/policies.py) · [Phase 8 final](results/phase8_final_evaluation.md)
4. **Estimate duration using information available at arrival.** The simulator’s misleadingly named `Patient.predicted_los` supplies the sampled duration to its discharge clock. A policy that receives that value would know the future. A Random Forest estimates days from five intake attributes. It supplies one network input. Choosing who uses a scarce bed still requires an assessment of the consequences for other patients. [LOS data](../ml/los/data.py) · [Observation](../rl/environment/observation.py)
5. **Turn allocation into a sequential decision.** At each pending decision the environment supplies a patient/resource vector. The agent selects a tier or WAIT, time advances, and the reward charges the urgency-weighted queue during that interval. The tier mask incorporates live feasibility, including equipment availability. [Environment](../rl/environment/hospital_env.py) · [Reward](../rl/environment/rewards.py)
6. **Diagnose before adding complexity.** On normal validation streams the earlier agent waited despite feasibility at a rate of 0.0185, versus 0 for B1 and H1. The experiment ladder varied the target, learning rate, reward scale, discount, demonstration replay and observation. The selected X6 checkpoint uses **MaskedDQN with observation v2**. X1 and X7 use the separate DoubleDQN class. [Diagnosis](results/phase8_diagnosis.md) · [Experiment configurations](../rl/training/run_experiments.py) · [X6 record](../rl/agents/models/x6_obs_v2/metadata.json)
7. **Check a proposal independently.** The safety layer has its own tier table, checks resource constraints and can override an avoidable WAIT. It records the original and final action. The database admission path subsequently validates the operator’s decision against current resources. [Safety review](../safety/layer.py) · [Admission lifecycle](../backend/services/patient_lifecycle.py)
8. **Give a policy control over supply.** A bed agent cannot select an unavailable ventilator. The resource agent can mobilize a maintenance ventilator in the model. A surge agent can preserve ICU capacity, and the frozen bed network can act on the resulting state. Separate action spaces let us ask whether changing supply helps beyond ranking beds. [Coordinator](../rl/marl/multi_agent_env.py) · [Held-out comparison](results/marl_evaluation.md)
9. **Serve the decision in operator terms.** Export the network’s affine layers to NumPy, build the same features from a database snapshot, score four actions, resolve a physical bed ID, explain the alternative and store the recommendation. An operator can inspect and approve or reject it. [Export](../rl/serving/export_policy.py) · [API](../backend/api/main.py) · [Drawer](../frontend/src/pages/RecommendationDrawer.tsx)

## 2. Implementation and design reference

The [companion reference](ml_rl_source_reference.md) follows every scoped Python module and its definitions, including initializers, evaluation utilities, CLI entry points, parameters, return expressions and data fields. The following walkthrough connects those definitions across files.

### Simulator and independent measurement

`generate_stream(seed, days, mode)` imports the shared generator, reseeds after import, generates `int(days*24*3)+50` candidate patients from 1 January 2026 at 08:00 and filters to the horizon. `StreamSampler` draws a seed from its pool on reset. `MixedStreamSampler` also samples the mode from normalized positive weights. Seed 42 belongs to the demo, 1001/2002 to LOS. Training uses 10000–10499, checkpoint validation 80000–80019, confirmation 81000–81019 and final evaluation 90000–90049. The existence of a confirmation pool does not establish that a reported run used it. [Streams](../simulator/patients/streams.py)

`Patient.from_csv_row` parses YES flags, numeric acuity/LOS and the arrival timestamp. `wait_minutes` is undefined until admission. `admission_acuity` preserves the decision-time severity if a patient later deteriorates. `HospitalState` holds indexed beds, staff and equipment, ordered waiting IDs, admitted assignments, the clock, fatigue and overtime. The CSV loader can initialize an empty hospital for controlled episodes. [Patient](../simulator/patients/patient.py) · [State](../simulator/hospital/state.py) · [Loader](../simulator/hospital/loader.py)

| Acuity | B1 tier search order | Implication |
|---|---|---|
| 5 | ICU | A free ward bed cannot admit this patient. |
| 4 | ICU, STEP_DOWN | H1 tries step-down first. |
| 3 | STEP_DOWN, WARD | H2/H3 restrict an isolation patient to step-down. |
| 1–2 | WARD | Standard allocation can queue a patient while a higher tier is free. |

A candidate needs an AVAILABLE bed, isolation capability when required and an AVAILABLE ventilator when required. The allocator resolves a concrete ID deterministically, using the minimum bed ID among eligible candidates. That makes replay independent of incidental row ordering. A SQL SELECT builds the snapshot, while the allocator resolves the tie. The environment’s optional `isolation_overflow` lets acuity 1–2 isolation patients try STEP_DOWN when no ward isolation bed is free. It temporarily uses acuity 3 for the check/admission and restores the patient’s acuity. The independent safety table still encodes the standard tiers. [Allocation rules](../simulator/hospital/allocation_rules.py) · [Environment](../rl/environment/hospital_env.py) · [Safety rules](../safety/rules.py)

`EventQueue` orders by (timestamp, insertion sequence), excluding type and payload from comparisons. Scheduling and popping cost O(log n), peeking O(1). `SimulationEngine.run` applies the baseline internally. External mode pauses at a pending patient, lets the caller admit or defer, then processes intervening events. Deferred-waiter bookkeeping prevents an immediate loop on the same infeasible patient. The two interfaces share admission, discharge and bed-release mechanics. [Event queue](../simulator/events/event_queue.py) · [Engine](../simulator/hospital/engine.py)

`apply_shortage` picks resources without replacement from ID-sorted lists with a seeded RNG. ICU shortage removes floor(half the ICU beds). Equipment shortage marks floor(half the ventilators) MAINTENANCE. Staff shortage takes 20% of ward/step-down beds out of service, at least one for a nonempty pool. Combined crisis uses both half-cuts with moderate arrival demand supplied by the caller. Floating staff changes the modeled skill mix; the staff-shortage proxy itself removes beds. [Scenarios](../simulator/hospital/scenarios.py) · [Benchmark driver](../rl/marl/evaluate_marl.py)

On non-ICU admission the deterioration probability is `0.015*acuity + 0.04*older_group`, multiplied by 1.5 for step-down. The engine draws an event between 10% and 90% of the stay. NEWS2 sums respiratory rate, saturation, systolic pressure, pulse, temperature, consciousness and supplemental oxygen components. A score ≥7 escalates acuity to 5 and schedules a TRANSFER_REQUEST. The engine records the request. The separate classic SOFA function sums respiration, coagulation, liver, cardiovascular, neurological and renal components using specified assessment inputs. Telemetry can record both scores. SOFA does not drive the engine’s stochastic trigger. [Scoring thresholds](../simulator/hospital/deterioration.py) · [Event handling](../simulator/hospital/engine.py) · [Telemetry](../backend/api/telemetry.py)

`MetricsCollector.on_tick` intersects consecutive timestamps with the measurement window and multiplies elapsed minutes by the **previous** occupied count. Tier utilization is occupied bed-minutes divided by total tier beds × window minutes. An admission-only wait statistic drops patients left in the queue, so evaluation also charges their elapsed wait at the common horizon. The primary metric is Σ(weight × wait minutes)/Σ(weight). `audit_violations` independently counts tier, isolation, ventilator and overlapping bed-stay violations. Its explicit tier table covers acuities 4–5. Its ventilator check tests assigned equipment type. Zero there has a narrower meaning than checking every clinical or staffing outcome. [Summary](../simulator/metrics/summary.py) · [Evaluation](../rl/evaluation/evaluate.py) · [Audit](../simulator/metrics/audit.py)

### LOS prediction

The input order is `age_group, specialty, acuity, isolation_required, ventilator_required`. The first two go through `OneHotEncoder(handle_unknown="ignore")`. Acuity and binary flags pass through. `GridSearchCV` uses five folds on 20,000 training rows, negative MAE, 100-tree fits and leaf sizes 1/5/20/50/100. Their CV MAEs were 0.7191/0.7177/0.7160/0.7178/0.7173 days. Final fit uses 200 trees, minimum leaf 20, unrestricted depth, seed 42 and all cores. The estimator, encoder and feature order travel together in the fitted pipeline. [Features](../ml/los/features.py) · [Pipeline](../ml/los/model.py) · [Training](../ml/los/train.py)

| Evaluation set | RF MAE (days) | RMSE (days) | R² | Global-mean MAE | Acuity-mean MAE |
|---|---:|---:|---:|---:|---:|
| 5,000 held-out generated patients, seed 2002 | 0.7242 | 0.9622 | 0.8259 | 1.8704 | 0.7962 |
| 1,000 simulator CSV patients | 0.7035 | 0.9400 | 0.8245 | 1.8124 | 0.7639 |

Training seed 1001, holdout seed 2002 and the simulator file are disjoint sources for fitting and scoring. The target is extracted separately from the generator’s duration field. The reported “noise floor” of **0.7199 days** uses holdout group means by acuity, senior status and ventilation. It is an empirical reference computed with known labels, not a mathematical MAE lower bound. The RF’s holdout MAE varies from 0.2664 at acuity 1 to 1.0928 at acuity 5. Those numbers quantify synthetic generalization. [Evaluation code](../ml/los/evaluate.py) · [Metrics and versions](../ml/los/models/los_rf_v1.metadata.json)

`LOSPredictor.load` compares supplied metadata feature order and sklearn version, treats pickle version warnings as errors, validates fitted state, fitted feature names and declared RF parameters, then makes a probe prediction. Metadata is optional in code. Recorded versions are sklearn 1.9.1 and NumPy 2.5.4; only sklearn gets this explicit version equality check. Prediction rejects nonfinite values, clips to the supported day range and rounds to two decimals. The cached loader distinguishes missing and incompatible artifacts. `/health/los` returns 503 in fallback. Live DQN can use a 3-day feature and disclose an unavailable estimate. Adaptive simulation can inject `FallbackLOSPredictor`. Historical admissions reuse saved estimates and batch-estimate missing ones, retaining existing values on failure. [Predictor](../ml/los/predictor.py) · [LOS defaults](../ml/los/__init__.py) · [History bridge](../backend/services/length_of_stay.py) · [Health route](../backend/api/main.py)

### The observation contract and reward

`build_observation(patient, state, los_estimate, now, version=2, patients_by_id=None)` returns float32. v1 uses indices 0–13. v2 appends 14–16. Missing patient gives all zeros. Fractions with empty resource denominators give zero. The same function in training and serving prevents index drift. Both callers must also supply equivalent time, patient mapping and prediction inputs. [Observation builder](../rl/environment/observation.py) · [Parity tests](../tests/test_serving/test_observation_parity.py)

| Index | Meaning | Encoding and range |
|---:|---|---|
| 0 | Acuity | acuity/5, 0.2–1 for supported patients |
| 1 | Senior | 1 for 65+, 65_PLUS, SENIOR or ELDERLY, else 0 |
| 2 | Isolation required | Boolean 0/1 |
| 3 | Ventilator required | Boolean 0/1 |
| 4 | Predicted stay | clip(estimate days,1,10)/10, range 0.1–1 |
| 5 | ICU availability | available/all ICU, 0–1 |
| 6 | Step-down availability | available/all step-down, 0–1 |
| 7 | Ward availability | available/all ward, 0–1 |
| 8 | Ventilator availability | available/all ventilators, 0–1 |
| 9 | Queue length q | min(log(1+q)/log(201),1), 0–1 |
| 10 | ICU isolation availability | free isolation ICU/all isolation ICU, 0–1 |
| 11 | Step-down isolation availability | same fraction within step-down, 0–1 |
| 12 | Ward isolation availability | same fraction within ward, 0–1 |
| 13 | Critical share | known queued acuity ≥4 / all queued IDs, 0–1, zero without mapping |
| 14 | Patient’s elapsed wait | clip((now−arrival) in days/7,0,1), zero if missing |
| 15 | Hour of day, sine | (sin(2πh/24)+1)/2, 0–1 |
| 16 | Hour of day, cosine | (cos(2πh/24)+1)/2, 0–1 |

Here h = hour + minute/60. If neither supplied time nor state clock exists, both cyclic features are 0.5. Elapsed wait distinguishes new arrivals from return decisions. Two clock coordinates distinguish phases of the daily demand cycle while keeping midnight continuous. The experiment tested these three features together.

`CareGridHospitalEnv.step` decodes 0 ICU, 1 STEP_DOWN, 2 WARD, 3 WAIT. It validates a concrete allocation, admits or defers the pending patient, increments the decision count, advances to another pending patient or the horizon, and returns (observation, reward, terminated, truncated, info). `valid_actions()` is boolean shape (4,), with WAIT always true. Invalid decisions defer plus a penalty. Shortage is applied at reset. Queue-cost training replaces the legacy admission/wait reward with **r = −ΔC/scale − penalty × I(invalid)**. Over each constant-queue interval, ΔC = elapsed days × sum of waiting acuity weights (1,1,2,4,8). The tick hook accumulates, `close` charges to the end and `pop` consumes the delta. One acuity-5 patient waiting six hours adds 2 weighted patient-days, giving −0.2 at scale 10 before any invalid penalty. Log scaling applies to the queue-length input. The linear time integral preserves the cost of letting a queue wait twice as long. A utilization reward alone could reward filling the last ICU bed with a patient eligible for step-down. [Environment](../rl/environment/hospital_env.py) · [Tracker](../rl/environment/rewards.py)

### DQN, selection and evaluation

For X6 the network is Linear(17,128) → ReLU → Linear(128,128) → ReLU → Linear(128,4). Each output estimates discounted future reward for a tier or WAIT. Replay stores the next-state mask alongside each transition. In a minibatch, Q arrays are (128,4) and the selected-action values/targets are (128,1). Evaluation and serving take argmax after setting invalid entries to −∞. Ordinary training exploration remains unmasked, so the policy experiences invalid decisions as deferred admissions with penalties. An unconstrained Bellman maximum can repeatedly bootstrap from a physically impossible action whose value has little supporting experience. [Masked training](../rl/agents/masked_dqn.py) · [Evaluation policy](../rl/evaluation/policies.py)

* **MaskedDQN (X6)** uses y = r + (1−done)γ max over valid a′ of Q_target(s′,a′).
* **DoubleDQN (X1/X7)** chooses a* = masked argmax Q_online(s′,a′) and uses y = r + (1−done)γ Q_target(s′,a*). Decoupling selection and evaluation reduces the incentive to select an action because its estimate is noisy. Both gather the current chosen-action Q, optimize smooth L1 loss and clip gradient norm. [Double target](../rl/agents/double_dqn.py)

| Factor | Configured change |
|---|---|
| X0 | Masked control, 300k steps, 20 validation streams, burn-in off |
| X1 | Double DQN |
| X2a / X2b | Learning rate 0.0001 / 0.001 |
| X3 | Reward divisor 50, invalid penalty 0.5 |
| X4 | γ = 0.99 |
| X5 | Preload 50,000 H3 transitions |
| X6 | Observation v2, zero demonstration steps |
| X7 | Double DQN + v2 + 25,000 H3 transitions + divisor 50 and penalty 0.5 |

X6 uses LR 0.0003, replay 500,000, learning starts 10,000, batch 128, γ 0.995, one gradient step every four steps, hard target copy every 2,000 (τ=1), gradient norm cap 10. Epsilon goes from 1 to 0.05 over the first 30% of 300,000 steps. Training samples normal/moderate streams 70/30, with 30 days of arrivals and seven days to drain. H3 warmup writes transitions and their next masks before learning. It supplies experience, without requiring supervised action labels. [Configuration](../rl/training/config.py) · [Runner](../rl/training/run_experiments.py) · [Warmup](../rl/training/warmup.py) · [X6 metadata](../rl/agents/models/x6_obs_v2/metadata.json)

`ValidationCallback` scores masked greedy play every 25,000 steps on the same validation seeds. X6 best = 0.7×268.435 + 0.3×3478.4285 = **1231.4331** at step 125,000. Its last score at step 300,000 is **2200.6149**. X1’s best checkpoint scored 1313.3914, X7’s 1694.1983. X6 beats B1’s validation aggregate 1326.2917 but trails H1 1064.0103 and H3 1082.8878. A checkpoint win does not isolate the causal contribution of each added feature. Only some configured factors have retained results. [Callback](../rl/training/callbacks.py) · [X6 curve](../rl/agents/models/x6_obs_v2/val_log.csv) · [X1](../rl/agents/models/x1_double_dqn/metadata.json) · [X7](../rl/agents/models/x7_combo/metadata.json) · [Baseline report](results/phase8_baselines_val.md)

### Safety decisions

Hard reason codes are H1 ACTION_OUT_OF_RANGE, H2 TIER_NOT_ALLOWED, H3 NO_FREE_BED, H4 ISOLATION_BED_REQUIRED and H5 NO_VENTILATOR. The rule function short-circuits when later checks would have no meaning. WAIT passes hard checks. H6 DOUBLE_BOOKING appears in the module description, without a corresponding branch in that function. Occupancy checks, admission validation and the retrospective overlap audit address related risks. Rule number H3 and the H3 fallback heuristic refer to different things. [Rules](../safety/rules.py) · [Overlap audit](../simulator/metrics/audit.py)

`SafetyLayer.review` checks the proposal, then checks soft guardrails for an approved WAIT with a feasible alternative. G1 has priority when acuity ≥4. G2 triggers at or beyond the acuity-specific wait limit (1→72 h, 2→72 h, 3→24 h, 4→6 h, 5→2 h). It tries the configured fallback (default H3, alternative B1), hard-checks it and uses WAIT if infeasible. A soft override requires a different non-WAIT result. The decision carries proposed/final action, status, reason codes, fallback flag and guardrail ID. The audit adds simulated time, patient ID and acuity. These checks apply to represented state and configured rules. They cannot certify a real clinical outcome. [Rules and configuration](../safety/layer.py) · [Record types](../safety/events.py)

### Hierarchical MARL

| Policy | Observation in exact order | Action |
|---|---|---|
| Surge | ICU free fraction, step-down free fraction, log queue, critical share, shifted sine, shifted cosine | 0 NORMAL, 1 SURGE |
| Resource manager | ICU cleaning/all ICU, step-down cleaning/all step-down, maintenance/all vents, available/all vents, critical-care staff/all staff, log queue, critical share, SURGE flag | 0 HOLD, 1 EXPEDITE_CLEANING, 2 MOBILIZE_VENTILATOR, 3 FLOAT_STAFF |
| Bed | The 17 features above | ICU, STEP_DOWN, WARD or WAIT |

The upper two policies use Q(x)=xW+b. Shapes are (6,2)/(2,) and (8,4)/(4,). Their initial coefficients encode operational priors. For example, log queue adds 3 to the SURGE score per unit, maintenance-vent fraction adds 3.5 to mobilization and available-vent fraction subtracts 2.5. The resource prior favors HOLD at baseline (bias 1.2). The full initial matrices appear in the source reference. When SURGE is active and acuity <5, ICU is masked if free ICU ≤ max(1,floor(0.20×total ICU)). [Surge policy](../rl/marl/surge_agent.py) · [Resource policy](../rl/marl/resource_agent.py) · [Masks](../rl/marl/multi_agent_env.py)

One macro step applies a resource action, then executes up to K=10 pending bed decisions. After at least one micro decision, the pending patient can wake the upper agents early if acuity 5 faces ≤1 free ICU, total occupancy ≥90% in NORMAL, or at least five queued patients have acuity ≥4 or require a ventilator. HOLD is always available. Cleaning accelerates eligible current releases to now+10 minutes for ICU or +12 for step-down. The budget is 300 saved minutes/day. Vent mobilization restores the first maintenance unit by ID. Floating selects lowest workload in General, then tries Step-down if needed, and changes the skill to Critical-care. Each float adds 0.15 fatigue capped at 1, with recovery 0.02/hour. Above 0.7 in NORMAL, float feasibility requires an interrupt condition. [Coordinator](../rl/marl/multi_agent_env.py) · [Engine hooks](../simulator/hospital/engine.py)

Training cycles six combinations (normal, moderate, ICU shortage, equipment shortage, staff shortage, moderate+combined). The bed network is frozen. Upper agents share R = sum of micro rewards − 0.05 for a successful intervention. Default joint LR=0.015, γ=0.95, ε=max(0.05,0.4(1−episode/episodes)). For action a, δ=clip(R+γ(1−done)max Q(x′)−Q(x,a),−10,10), W[:,a]+=LR·δ·x, b[a]+=LR·δ. The resource agent subtracts 10·max(0,fatigue−0.7)² for floats or 0.05·max(0,overtime−300) for cleaning. Overtime includes denied minutes for this signal. Resource choice is masked; its update takes the maximum over next Q values without a next-resource mask. [Joint trainer](../rl/marl/train_marl.py) · [Resource update](../rl/marl/resource_agent.py)

### Export, explanation and failure handling

`export_dqn` extracts three affine layers from the SB3 online Q network, transposes PyTorch [out,in] weights to [in,out] and stores float32 w0/b0 through w2/b2. The NumPy pass is h₁=ReLU(xW₀+b₀), h₂=ReLU(h₁W₁+b₁), q=h₂W₂+b₂. This removes training dependencies from inference and retains the four raw scores for explanation. I checked all 64 fixture vectors against the bundled archive: maximum absolute Q error **0.0000190735**, below the test threshold **0.0001**. A local warm single-vector timing (median of five batches of 1,000 calls) was **11.7 μs per forward pass**. This excludes LOS, database work, safety, explanation and HTTP. The repo fixture tests numerical parity; these observations establish neither a universal latency bound nor agreement on every possible input. [Export](../rl/serving/export_policy.py) · [Forward pass](../rl/serving/numpy_policy.py) · [Fixture](../tests/fixtures/dqn_parity.json) · [Test](../tests/test_serving/test_numpy_policy.py)

The API returns raw Qs in action order and a feasible proposed action. `explain` compares the final action’s raw Q against the highest raw alternative, including an infeasible tier. Its margin can therefore be negative. It explains a resource exclusion using the same tier-feasibility function, otherwise displays competing scores. On override it compares against the original proposal, reports the rule and omits the margin. Without Qs it uses tier order. This gives an operator a specific alternative to challenge. A Q difference is in model-return units and has no calibrated probability interpretation. [Explanation](../rl/serving/explainability.py) · [Service](../rl/serving/service.py)

## 3. Four end-to-end traces

### Offline bed-policy training

```text
MixedStreamSampler (seed, mode) → list[Patient] + fresh HospitalState
 → engine pauses at pending patient → LOSPredictor → estimated days (scalar)
 → build_observation → float32 (17,) → online network → four Q values
 → action → env.step → reward + next observation + next_valid_actions (4,)
 → MaskedReplayBuffer → minibatch → masked target maximum → smooth L1 update
 → ValidationCallback → best.zip → export_dqn → dqn_x6_obs_v2.npz
```

`make_training_env` supplies the sampler, predictor and experiment settings. `sb3_q_fn` bridges an SB3 model to the NumPy observation-based evaluation policy. X1/X7 replace the target maximum step with online selection and target evaluation. The winning source checkpoint and export commits are recorded beside the serving weights. [Training entry](../rl/training/train_dqn.py) · [Environment construction](../rl/training/envs.py) · [Adapter](../rl/agents/sb3_utils.py) · [Export metadata](../models/serving/dqn_x6_obs_v2.metadata.json)

### MARL training and benchmark inference

```text
HospitalState → surge obs (6,) → Q (2,) → operating mode
              → resource obs (8,) with mode → masked Q (4,) → intervention
updated resources + pending patient → bed obs (17,) → Q (4,) + ICU reserve mask
  training / adaptive planner → env.step → micro rewards → macro reward + telemetry
  safe benchmark → SafetyLayer.review → env.step → waits, audit, scenario comparison
```

The safe benchmark explicitly calls `safety.review` for its proposal. `CareGridMAEnv.step`, used in joint training and the adaptive API, calls the underlying bed environment directly after masking. The API still has feasibility checks. Claiming the identical G1/G2 wrapper runs in all three paths would misdescribe the executable code. [Benchmark loop](../rl/marl/evaluate_marl.py) · [Training/planner loop](../rl/marl/multi_agent_env.py) · [Adaptive service](../backend/services/surge.py)

### Live recommendation

```text
POST /allocation/recommend {patient_id, algorithm:"dqn_safe"}
 → load patient → validate WAITING and acuity → to_simulator_patient
 → build_hospital_state(db) + waiting patient map
 → AllocationService.recommend → LOS days or fallback feature
 → valid_mask (4,) + build_observation (17,) → raw Q (4,) → masked argmax
 → SafetyLayer.review → final tier → concrete available bed ID or WAIT
 → explain → _persist_recommendation → JSON + recommendation history
 → RecommendationDrawer → operator approve / reject
```

The database bridge uppercases bed/equipment statuses. It constructs the waiting queue from WAITING patient rows ordered by arrival time, and the admitted map from unreleased bed assignments joined to encounters. Its clock uses the maximum patient arrival timestamp, falling back to naive UTC now on an empty database. Using wall time against synthetic dates would corrupt elapsed wait. A second WAITING lookup supplies the patient map for observation 13. Persistence associates an encounter only if exactly one WAITING encounter matches. It stores proposed/final tiers, bed, algorithm, Q values, LOS, safety and explanation. Recommendation alone does not occupy a bed. Approve and reject have separate routes and decision history. Missing patient, nonwaiting status and invalid acuity produce 404, 409 and 400 respectively. [State bridge](../backend/services/hospital_state.py) · [API](../backend/api/main.py) · [Persistence model](../backend/models/allocation_recommendation.py) · [Drawer](../frontend/src/pages/RecommendationDrawer.tsx)

### Surge planning and clinical telemetry

```text
POST /surge/simulate {adaptive:true, duration_hours, arrival_rate_multiplier}
 → load fresh synthetic beds/equipment/staff/patients → scale arrival offsets
 → MetricsCollector(window_start,window_end) → run_adaptive
 → load serving agents → CareGridMAEnv → interrupts + engine
 → close measurement window → compute_metrics + waiting-patient elapsed waits
 → persist SurgeSimulationRun operations → response → SurgePlannerPage
```

Baseline runs `SimulationEngine.seed_arrivals/run` over the same scaled CSV input. Adaptive runs report macro interrupts, end fatigue, daily cleaning overtime and transfer-request count. The planner displays operational telemetry alongside outcomes. This endpoint experiments on a fresh in-memory hospital. Separately, the registered telemetry router locks the live patient and admitted encounter, checks active bed assignment, stores NEWS2 and optional classic SOFA, and records a high-risk escalation/ICU transfer request under its threshold conditions. `GET /clinical/activity` reads recent telemetry and FHIR encounter references. [Surge endpoint](../backend/api/main.py) · [Planner bridge](../backend/services/surge.py) · [UI](../frontend/src/pages/SurgePlannerPage.tsx) · [Telemetry routes](../backend/api/telemetry.py)

## 4. What the operator gains, and where the models lose

**A recommendation answers three different questions.** The bed ID identifies an available resource. The four raw scores describe the network’s ranking. The safety block and counterfactual explain why the displayed final action was feasible, whether it differed from the proposal, and which competing tier or WAIT lost out. An acuity-5 patient with only a ward bed free illustrates the distinction: however large the ward Q is, the tier check excludes it, and WAIT may be the only feasible action. [Service](../rl/serving/service.py) · [Explanation](../rl/serving/explainability.py)

**Held-out comparison.** Each entry is mean acuity-weighted wait in minutes across 50 matched streams per scenario. Read across a row to compare policies under the same demand. Last column is the report’s paired mean MARL minus DQN+Safety, computed before rounding.

| Scenario | B1 | H1 | H3 | DQN+Safety | 3-agent+Safety | Paired Δ |
|---|---:|---:|---:|---:|---:|---:|
| Normal | 419.43 | 180.84 | 184.09 | 253.27 | 253.32 | +0.05 |
| Moderate surge | 3488.41 | 3143.98 | 3190.15 | 3287.03 | 3272.45 | −14.57 |
| Severe surge | 14532.16 | 14473.73 | 14492.64 | 14468.45 | 14455.83 | −12.62 |
| ICU shortage | 2225.31 | 1591.13 | 1641.14 | 1675.51 | 1671.39 | −4.12 |
| Equipment shortage | 771.73 | 553.99 | 557.24 | 674.42 | 252.39 | −422.03 |
| Staff shortage | 568.51 | 298.12 | 348.76 | 359.60 | 359.53 | −0.07 |
| Combined crisis | 7184.47 | 6687.42 | 6787.81 | 6950.41 | 6768.73 | −181.68 |

[MARL report](results/marl_evaluation.md) · [MARL JSON](../experiments/results/curated/marl_evaluation.json) · [Shortage report](results/phase10_scenarios.md) · [Shortage JSON](../experiments/results/curated/phase10_scenarios.json)

* **Normal.** Phase 8 reports 256.2 minutes for raw X6, 253.3 with safety, 419.4 for B1 and 180.8 for H1. H1 preserves ICU by construction. The later three-agent benchmark’s normal paired interval against safe DQN is [−2.64,+2.79]. There is no resolved normal-demand MARL gain. [Phase 8 report](results/phase8_final_evaluation.md) · [Phase 8 JSON](../experiments/results/curated/phase8_final_evaluation.json) · [MARL report](results/marl_evaluation.md)
* **Equipment shortage.** The 422.03-minute reduction has paired 95% CI [−551.48,−303.85] and a 96% stream win rate. Critical-patient wait fell from 802.21 to 173.73 minutes. Mobilization changes the set of feasible admissions by restoring a ventilator that the DQN alone cannot release. This is a mechanism supported by code and a whole-policy comparison. The experiment does not isolate a ventilator-only causal effect. [Scenario comparison](results/phase10_scenarios.md) · [Engine intervention](../simulator/hospital/engine.py)
* **Combined crisis.** MARL improves upon DQN by 181.68 minutes [−222.26,−142.73], yet H1 averages 6687.42 versus MARL’s 6768.73. Mobilization cannot undo a modeled ICU closure. Staff shortage’s interval [−2.27,+2.57] likewise spans zero. All displayed policies recorded zero measured audit violations in this benchmark. [Report](results/marl_evaluation.md)
* **Why the candidate stayed a candidate.** A separate adaptive-planner evaluation pairs 30-day runs in initially empty hospitals and counts unfinished waits at day 30. Candidate minus serving was +102.6 weighted minutes and +346.6 critical minutes under moderate surge. Severe surge improved weighted wait by 53.1 minutes while increasing critical wait by 288.2. Both sets used the same frozen bed policy. Serving and candidate metadata record 30 episodes and mean last-ten returns −267.6868 and −264.1473. Training return alone would have favored the candidate. The paired comparison supports retaining the serving files. Keep this experiment distinct from the 50-stream MARL benchmark above. [Candidate report](results/adaptive_marl_v1.md) · [Paired records and hashes](../experiments/results/curated/adaptive_marl_v1.json) · [Serving metadata](../models/serving/marl_agents.metadata.json) · [Candidate metadata](../models/candidates/adaptive_marl_v1/marl_agents.metadata.json)

## 5. Viva defense | 15 questions

1. **Why simulate before training?** An allocation changes future bed and equipment availability. Replaying the same arrivals under different policies gives us a controlled comparison and lets us check the resulting assignments. [Engine](../simulator/hospital/engine.py)
2. **Why can a legal recommendation still be poor?** Both ICU and step-down may be legal for acuity 4. Taking ICU can delay an acuity-5 arrival. H1’s 180.84 versus B1’s 419.43 weighted minutes under normal demand demonstrates the operational consequence. [Evaluation](results/marl_evaluation.md)
3. **What would leak the answer to LOS?** Including the generated discharge duration in intake features, or fitting on the evaluation file. Five intake features, disjoint seeds, train-only CV and a separate simulator CSV evaluation prevent these specific paths. [Data](../ml/los/data.py) · [Training](../ml/los/train.py)
4. **Why use DQN over PPO?** Four discrete choices fit a network that scores every action in one pass. Replay can reuse rare transitions and accept H3 demonstrations. That is an architectural rationale; the repository comparison here establishes no empirical DQN advantage over PPO. [Agents](../rl/agents/masked_dqn.py) · [Warmup](../rl/training/warmup.py)
5. **Did you deploy Masked Double DQN?** X6 deploys MaskedDQN. DoubleDQN uses the online network for the next feasible argmax and the target network for its value. X1 and X7 tested that alternative. X6’s validation score was lower. [X6 metadata](../rl/agents/models/x6_obs_v2/metadata.json) · [Factors](../rl/training/run_experiments.py)
6. **Why mask the target if you already mask the action?** An impossible high-valued action can inflate a training target without ever being executed. The replayed next-state mask limits bootstrapping to feasible alternatives, including WAIT. [Masked target](../rl/agents/masked_dqn.py)
7. **Why charge elapsed queue cost?** Six hours waiting is costly even with no intervening decision. Integrating acuity-weighted queue size captures that cost, including time accrued by patients still queued at the horizon. [Tracker](../rl/environment/rewards.py)
8. **How can you defend the safety claim?** State its scope. Feasibility masks reject impossible choices, the live DQN review independently checks modeled rules, execution validates resources and the post-run audit checks recorded assignments. Zero audited violations is a measured simulation result. G1/G2 are configurable operational assumptions. [Safety](../safety/layer.py) · [Audit](../simulator/metrics/audit.py)
9. **How do you keep training and serving aligned?** Both call the same observation builder. The service reconstructs the simulated clock and waiting-patient map. The parity tests separately cover features and network outputs, since matching weights cannot repair a feature-order error. [Observation tests](../tests/test_serving/test_observation_parity.py) · [Numerical tests](../tests/test_serving/test_numpy_policy.py)
10. **Why export to NPZ?** Inference needs three weight matrices, their biases and two ReLUs. NumPy serves these directly without PyTorch/SB3. Repository fixtures verify the numerical conversion on 64 inputs. [Export](../rl/serving/export_policy.py) · [Runtime](../rl/serving/numpy_policy.py)
11. **What happens if either learned artifact fails to load?** LOS health reports fallback. The live DQN can consume 3 days internally while returning a missing estimate. If the bed archive is absent or fails at initialization, the service calls the rule allocator, labels the response rule_based_fallback and supplies no Q vector. This handling is for load failure; it is not a general catch-all around every inference operation. [Service](../rl/serving/service.py) · [Predictor](../ml/los/predictor.py)
12. **What does the counterfactual margin tell a doctor?** It compares the final tier with the highest-scoring other raw output. The explanation can identify that alternative as impossible. An override instead names the original proposal and rule, with no numeric margin. [Explanation](../rl/serving/explainability.py)
13. **Why does MARL help most under equipment shortage?** A supply intervention can make a waiting ventilated patient admissible. The safe bed DQN has only bed/WAIT actions. Normal demand offers less opportunity for this capability, and combined crisis retains a physical ICU bottleneck. [Benchmark](results/marl_evaluation.md) · [Hooks](../simulator/hospital/engine.py)
14. **Why can’t the final training step or the highest return choose the model?** X6’s validation score worsened from 1231.4331 at its selected checkpoint to 2200.6149 at the end. The adaptive candidate also increased critical waits under surge despite a better recent training return. [Validation curve](../rl/agents/models/x6_obs_v2/val_log.csv) · [Candidate evaluation](results/adaptive_marl_v1.md)
15. **What remains before claiming real hospital benefit?** Patient durations and demand are synthetic, staff shortage is modeled through closed beds, ventilator recovery is an immediate state change and modeled transfer requests do not complete clinical transfers. Clinical outcome validation, external calibration and operational validation of intervention costs would require new evidence. The demonstrated result is improved simulated waiting in specified scenarios. [Generator](../data/synthetic/generate_synthetic_data.py) · [Scenarios](../simulator/hospital/scenarios.py) · [Engine](../simulator/hospital/engine.py)
