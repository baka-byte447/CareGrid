# Model serving and simulation

CareGrid uses synthetic patients. The decision-support interface requires human approval. Its model results and resource simulations have no validated clinical or staffing benefit.

## Which paths apply safety review?

| Path | Decision and review |
| --- | --- |
| Operational rules | Use SQL-backed state and compatibility rules. No learned policy requested. |
| Operational DQN | Score a masked X6 proposal, apply independent safety once and persist the reviewed recommendation. Each request shares the cached weights and gets a fresh reviewer. Approval separately rebuilds current state and rechecks DQN safety. |
| Planner baseline | Run the existing rules engine in a new synthetic hospital. No adaptive agents requested. |
| Adaptive planner and safe MARL evaluation | Use the shared `CareGridMAEnv.micro_step` with independent safety. |
| Standard upper-agent training | Keep the original masked bed policy and reward dynamics with `safe=False`. |

At each macro decision the surge policy chooses a mode, then the resource policy selects HOLD or one intervention. Cleaning schedules release events. Mobilization can make a ventilator available immediately. The coordinator rebuilds the observation and mask from the same pending patient, clock, queue and inventory before scoring. X6 version 2 keeps 17 features and action order ICU, STEP_DOWN, WARD, WAIT. The existing SURGE reserve for patients below acuity 5 applies only to proposals. A G1 or G2 override can use a reserved bed. Only the final action goes to the engine.

**Isolation overflow needs a separate product decision.** The evaluator can allow a low-acuity isolation patient to propose step-down when isolation wards are unavailable. Independent tier rules still reject that proposal with `TIER_NOT_ALLOWED`. The reviewer can choose a compatible fallback or WAIT. This change preserves that stricter behavior. The planner default keeps overflow off. The evaluator default keeps it on.

The planner uses a fixed window, empty initial occupancy, seed 0, deterioration enabled, reserve ratio 0.20 and ten decisions per macro step with early interrupts. A finished safe episode rejects further steps before applying any intervention. The evaluator retains its arrival window, drain time and reward accounting. Matching decisions require matching settings, arrivals, policies and inventory. Published comparisons predate these fixes. Regenerate comparative evidence separately after G13.

## Reading an API response

For an eligible waiting synthetic patient, send `POST /allocation/recommend` with `{"patient_id":"TEST01","algorithm":"dqn_safe"}`. An example response excerpt for missing LOS is

```json
{"algorithm":"dqn_safe","los_model_status":"fallback","los_estimate_days":null}
```

The DQN received a three-day assumption in place of a fitted estimate. A missing, incompatible or failing bed network produces `rule_based_fallback`. In that case an unavailable LOS model reports `unavailable` and no default is presented as a prediction. A fitted LOS estimate can still be available alongside a bed fallback. Unsupported learned inputs keep the existing 422 `manual_review_required` response. See [eligibility and permissions](clinical_workflows.md).

Send `POST /surge/simulate` with `{"adaptive":true,"duration_hours":12,"arrival_rate_multiplier":2}`. An illustrative mixed-run response excerpt is

```json
{
  "los_model_status": "fallback",
  "policy_status": {"los":"fallback","bed":"mixed","surge":"trained","resource":"trained"},
  "assumed_los_days": 3,
  "bed_fallback_count": 1
}
```

* `trained` identifies a successful loaded model. A supplied predictor with no artifact identity reports `injected`. Missing or null legacy fields leave status unknown.
* Invalid, incomplete or nonfinite LOS batches use the fixed assumption for the batch. A failed bed decision uses the lowest feasible tier or WAIT, still subject to review. Bed status distinguishes `lowest_feasible`, `mixed` and successful scoring. The assumption is reported only when used for successful bed scoring.
* Required surge and resource agents have no substitute. Failure returns 503 and leaves no completed run. The rules-only baseline retains its previous shape. The LOS health check cannot establish which models a past request used.
* `run_adaptive` still returns the engine and interrupt count. Optional `diagnostics={}` receives private run evidence. Optional `trace=[]` on either safe path captures at most 256 decisions for tests. The research comparison uses `strict=True` and fails on degraded scoring. Its `models` argument selects the upper policies independently of the bed checkpoint.

## Private execution evidence and replay

Revision `d17f230ce681` follows `c592a16d304e`. Upgrade with Alembic as described in the [isolated test instructions](clinical_workflows.md). The nullable JSON column `execution` on each recommendation and adaptive simulation preserves existing rows as unknown. Downgrading drops both columns and their contents. Existing decision links, reasons and audit history remain intact. New recommendation `model_version` values identify a policy version, executed algorithm and loaded model identities. The compact ID is a digest prefix. Use full stored SHA-256 values for artifact comparisons.

The `caregrid-policy-v1` record separates requested and executed policies. Model fingerprints cover the bytes actually deserialized. Replacing a file does not change a cached model's identity. The serving application requires neither Git nor training libraries. An injected model without a verified digest cannot be reconstructed from the record alone.

For a DQN decision, compare the artifact identities, then score the stored normalized features with the stored mask. Verify the proposal, hard-constraint results, wait time, safety configuration, disposition and final action. The evidence omits raw notes and patient identifiers. Vectors stay private. The record cannot reconstruct unrelated hospital activity or guarantee that approval will still succeed.

For an adaptive run, verify the four input CSV digests and each loaded model digest before rerunning the saved parameters with matching seed, clock, resource assumptions and software versions. Compare the ordered proposal, final action and reason digest, aggregate counts, operations and outcome metrics. An aggregate digest detects changes and cannot recover individual decisions. Transient scoring errors require separate fault reproduction.

The small synthetic replay tests in `tests/test_backend/test_execution.py` allow absolute Q-value error 0.000051 for four-decimal persistence. They compare returned metrics exactly. `tests/test_rl_training/test_safe_execution.py` compares fixed policies and shipped NumPy weights in both loops. These are regression fixtures only.

## Staffing proxy and counters

The stable `staff_shortage` scenario closes a seeded sample of the combined WARD and STEP_DOWN inventory. For N eligible beds the count is zero when N is zero, otherwise `max(1, int(N * 0.20))`. These beds stay OUT_OF_SERVICE. Placement feasibility does not use staffing ratios.

A float chooses the lowest numeric workload among General staff, then tries Step-down if no General staff remain. Any role can be selected. The skill becomes Critical-care and the fatigue index increases by 0.15 capped at 1. Time can reduce fatigue. The staff-only action leaves bed capacity unchanged.

Run counts prefixed `selected_` include attempted choices. Counts prefixed `applied_` record successful interventions. HOLD has no effect. Engine `float_staff` and `mobilize_ventilator` totals count successes. Engine `expedite_cleaning` counts tier calls, including unsuccessful calls, so use the applied count for effective actions. All are cumulative over a run. Planner fatigue is an end-of-window value and overtime is the current simulated day's total. The comparison script separately reports observed peak fatigue, maximum daily overtime and cumulative successful floats.
