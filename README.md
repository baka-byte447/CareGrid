# CareGrid RL

**Hospital bed allocation, clinical operations and surge simulation**

Final B.Tech project · December 2026

An acuity-4 patient can use either ICU or step-down. If the team assigns the last ICU bed, the next acuity-5 patient may have to wait. CareGrid makes that tradeoff visible: it estimates length of stay, checks the available beds and equipment, ranks feasible choices, and shows a clinician or operator why a particular bed was proposed. An authorized user makes the admission decision.

[Panel walkthrough](#panel-walkthrough) · [Evaluation results](#evaluation-results) · [Run locally](#run-locally) · [Technical guide](docs/ml_rl_master_guide.md)

See the [clinical workflow guide](docs/clinical_workflows.md) for FHIR permissions, audit history, ICU reviews, dashboard time, model eligibility, migrations and isolated tests.

## Panel walkthrough

The seeded demo contains **1,000 synthetic patients, 100 beds, 45 staff records and 80 equipment records**. Sign in as the local administrator to present all four screens.

| Screen | What to show the panel |
|---|---|
| **1. Command Centre** `/command-centre` | Start with occupancy, the admission queue and ventilator availability. A free bed alone cannot admit a patient who also needs isolation or a ventilator. |
| **2. Admission Queue** `/queue` | Open a waiting patient. Compare **Rule-Based** with **DQN Safe**. The recommendation drawer shows the proposed tier, final tier, bed ID or WAIT, estimated stay, action scores and the reason a competing option was excluded or scored lower. |
| **3. Bed Management and Audit Log** `/beds` · `/audit` | Approve a feasible recommendation and find the occupied bed. The persisted recommendation and audit trail link the decision to its operator. To demonstrate rejection, open another recommendation and enter a reason. |
| **4. Surge Planner** `/surge` | Run a baseline, then select **Simulate adaptive surge and resource decisions** with the same duration and arrival multiplier. Compare waiting and utilization. The adaptive run also exposes event-driven decisions, staff fatigue and cleaning overtime. |

**Allocations Made** (`GET /metrics` field `approved_allocations`) counts completed admissions cumulatively. Each lifecycle `ADMITTED` event adds one, including FHIR admissions, legacy approvals and later visits by the same patient. Recommendations, rejections, transfers and discharges leave the count unchanged. The separate `APPROVED` event preserves decision history. Older records with only `APPROVED` are excluded because they cannot establish a completed admission.

The planner runs a fresh in-memory hospital from synthetic CSVs. Changing its arrival rate leaves the admissions board available for the rest of the demonstration.

## How CareGrid makes a decision

```mermaid
flowchart TD
    A["Waiting patient and current hospital inventory"] --> B["FastAPI builds a hospital snapshot"]
    B --> C["Random Forest estimates length of stay"]
    B --> D["Check tier, isolation, bed and ventilator availability"]
    C --> E["Masked DQN scores ICU, step-down, ward and WAIT"]
    D --> E
    E --> F["Independent safety review"]
    F --> G["Save bed recommendation, scores and explanation"]
    G --> H{"Operator decision"}
    H -->|Approve| I["Recheck resources and record admission"]
    H -->|Reject| J["Record reason and decision history"]
```

**Live bed recommendations.** The serving model is X6 Masked DQN. A shared 17-feature observation builder keeps training and inference aligned. The API runs the exported network with NumPy. An independent safety review can override a proposal, including an avoidable WAIT for a critical patient. The drawer explains the alternative using the model scores and resource checks. If the bed policy fails to load, the service labels its rule-based fallback. [Serving implementation](rl/serving/service.py) · [Safety layer](safety/layer.py)

**Adaptive surge simulation.** The bed agent chooses a tier for each pending patient. The surge agent selects NORMAL or SURGE mode, which can reserve ICU capacity. The resource manager can expedite cleaning, mobilize a maintenance ventilator, float staff or hold. The upper agents normally act every ten bed decisions and can wake earlier during critical events. The adaptive planner and safe MARL evaluator both refresh the 17 inputs after the intervention, mask proposals and independently review each bed decision before execution. Training retains its original behavior. [Coordinator](rl/marl/multi_agent_env.py) · [Benchmark implementation](rl/marl/evaluate_marl.py)

**Clinical and operational workflows.** Encounter and assignment history covers intake, transfers, discharge, bed cleaning and equipment release. The dashboard includes the staff roster, equipment inventory, reports and role-based administration. FHIR R4 intake accepts supported Encounter resources and transaction Bundles. Adult inpatient telemetry computes NEWS2, accepts an optional classic SOFA assessment and records an ICU transfer request when its escalation criteria are met. [Lifecycle service](backend/services/patient_lifecycle.py) · [FHIR profile](backend/api/fhir.py) · [Telemetry](backend/api/telemetry.py)

See [Model serving and simulation](docs/model_execution.md) for decision status, model fingerprints, replay limits and API examples. Staff floating changes a simulated skill label and fatigue. It cannot reopen beds or demonstrate a validated staffing benefit.

## Evaluation results

The following results describe the historical evaluation. The updated safe execution paths need a separate comparative evaluation after G13.

**The largest measured gain came during equipment shortage.** Across 50 paired synthetic streams, the three-agent policy reduced mean acuity-weighted waiting from **674.42 to 252.39 minutes** versus the bed DQN with safety. In this simulator the resource manager can return a ventilator to service, expanding the set of feasible admissions. Under normal demand the two learned policies were effectively tied, and the lowest-feasible-tier heuristic achieved the shortest wait.

![Paired change in acuity-weighted wait across seven scenarios. Equipment shortage shows a 422-minute reduction and combined crisis a 182-minute reduction. Normal demand and the staff shortage bed-closure proxy are close to zero.](docs/results/marl_wait_difference.png)

Mean acuity-weighted wait in minutes, including elapsed waits for patients still queued at the evaluation horizon. Lower is better. Each policy faced the same 50 streams within each scenario.

| Scenario | Rules (B1) | Lowest feasible tier (H1) | Bed DQN + safety | Three agents + safety |
|---|---:|---:|---:|---:|
| Normal demand | 419.43 | **180.84** | 253.27 | 253.32 |
| Moderate surge | 3,488.41 | **3,143.98** | 3,287.03 | 3,272.45 |
| Severe surge | 14,532.16 | 14,473.73 | 14,468.45 | **14,455.83** |
| ICU shortage | 2,225.31 | **1,591.13** | 1,675.51 | 1,671.39 |
| Equipment shortage | 771.73 | 553.99 | 674.42 | **252.39** |
| Staff shortage (simulated bed closures) | 568.51 | **298.12** | 359.60 | 359.53 |
| Combined crisis | 7,184.47 | **6,687.42** | 6,950.41 | 6,768.73 |

The equipment-shortage reduction was **422.03 minutes**, with a paired 95% bootstrap interval of **303.85–551.48 minutes**. The benchmark recorded zero allocation-audit violations for the displayed policies. These results measure operations in the synthetic hospital. [Full benchmark and intervals](docs/results/marl_evaluation.md) · [Chart and table data](experiments/results/curated/marl_evaluation.json) · [Audit checks](simulator/metrics/audit.py)

The **length-of-stay predictor** achieved **0.7242 days MAE**, **0.9622 days RMSE** and **0.8259 R²** on 5,000 held-out synthetic patients. It uses five intake attributes: age group, specialty, acuity, isolation requirement and ventilator requirement. The simulator’s realized stay is reserved for scheduling discharge. [LOS model metadata](ml/los/models/los_rf_v1.metadata.json)

### Reading simulator audit results

The audit checks admission acuity against the standard tiers (1 and 2 ward, 3 ward or step-down, 4 step-down or ICU, 5 ICU), isolation capability and required ventilators. Later deterioration leaves the admission check unchanged. With isolation overflow enabled and no available isolation ward bed, the environment records effective admission acuity 3 for a low-acuity isolation placement in isolation step-down. Older traces without admission acuity fall back to patient acuity and cannot reliably establish overflow or earlier acuity.

`double_booking` counts each later overlapping stay once per bed or assigned device, even inside a longer stay. Sharing both adds two. Stays run from admission up to but excluding discharge, capped at the evaluation time (otherwise the simulator clock). An exact handoff adds zero. `total` sums the four categories. The historical benchmark above predates full tier and device checks. Reevaluate its zero-violation results before relying on them under these rules.

## Run locally

### Requirements

| Component | Local setup |
|---|---|
| API and simulation | Python 3.13 with a virtual environment for the commands below. The deployment Dockerfile uses Python 3.11. Runtime requirements pin scikit-learn 1.9.1 to match the bundled LOS model. |
| Dashboard | Node.js 22.14 and npm work with the checked-in frontend. Install from its lockfile with `npm ci`. |
| Database | SQLite for a local demonstration. Production uses PostgreSQL with Alembic migrations. |
| Models | The repository includes the fitted LOS pipeline and the NumPy bed, surge and resource policies. The demo runs directly from these artifacts. |

### 1. Start the API from the repository root

These commands use **PowerShell** and an empty local demo database. The explicit development settings keep the demo separate from any PostgreSQL settings in a deployment environment file.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-runtime.txt

$env:APP_ENV = "development"
$env:DATABASE_URL = "sqlite:///./caregrid-demo.db"
$env:JWT_SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
$env:CORS_ORIGINS = "http://localhost:5173"

python -m alembic upgrade head
python -m backend.import_data
python -m backend.create_admin
python -m uvicorn backend.api.main:app --reload
```

Fresh demo imports start with **zero occupancy** and 1,000 waiting encounters. The bundled CSV snapshot has no patient links for 73 occupied beds and 42 devices in use, so the demo makes those resources available. Nine beds remain in cleaning and ten devices remain in maintenance. The importer refuses populated tables and leaves existing databases untouched. Reconciliation cannot infer missing patient links. The simulator still reads the original CSVs.

The import and interactive administrator creation are **first-run steps**. On later starts, reuse the database, set the environment variables and launch Uvicorn. A newly generated JWT secret requires signing in again. Check the fitted model at [LOS health](http://localhost:8000/health/los) and inspect the endpoints at [API docs](http://localhost:8000/docs).

### 2. Start the dashboard in a second terminal

```powershell
cd frontend
npm ci
npm run dev
```

Open [CareGrid on localhost](http://localhost:5173) and sign in with the administrator account you created. Leave `VITE_API_BASE_URL` unset for this setup so Vite proxies `/api` requests to port 8000.

### 3. Run the simulator or tests

From the repository root with the virtual environment active:

```powershell
python -m simulator.hospital.run
python -m pip install -r requirements-dev.txt
python -m pytest tests -q
```

For DQN training, additionally install `rl/requirements-train.txt`. To inspect the configured experiments, run `python -m rl.training.run_experiments --list`. From `frontend/`, use `npm test` for component tests and `npm run build` for the TypeScript check and production bundle.

### Authenticated browser tests

Activate the Python environment with the backend dependencies installed. Run these commands from `frontend/` with that environment still active.

```powershell
npm ci
npx playwright install chromium --only-shell
npm run test:e2e -- --retries=0
```

Each test starts its own Vite and FastAPI servers on loopback, migrates a new temporary SQLite database and signs in with a generated password for a synthetic account. The fixture closes both servers and removes the database on teardown. No running development server, demo import or local credentials are needed.

## Deployment and project reference

The deployment configuration targets a Vercel frontend, a Render Docker API and Supabase PostgreSQL. Set `VITE_API_BASE_URL` for the frontend. Configure `APP_ENV=production`, `DATABASE_URL`, the database CA path in `POSTGRES_SSLROOTCERT`, `JWT_SECRET_KEY` and the exact frontend origin in `CORS_ORIGINS` for the API. Apply `alembic upgrade head` using a direct or session database connection. The API health check is `/health/los`. [Deployment guide](docs/deployment.md) · [Dockerfile](Dockerfile) · [Render configuration](render.yaml)

| Panel question | Where to look |
|---|---|
| How do arrivals, cleaning and shortages change hospital capacity? | [Discrete-event simulator](simulator/hospital/engine.py) · [Shortage scenarios](simulator/hospital/scenarios.py) |
| How were the models trained, selected and exported? | [ML/RL presentation guide](docs/ml_rl_master_guide.md) · [Function reference](docs/ml_rl_source_reference.md) |
| Why keep the current serving agents? | [Held-out DQN evaluation](docs/results/phase8_final_evaluation.md) · [Adaptive candidate comparison](docs/results/adaptive_marl_v1.md) |
| How does a recommendation reach the operator? | [FastAPI routes](backend/api/main.py) · [Recommendation drawer](frontend/src/pages/RecommendationDrawer.tsx) |
