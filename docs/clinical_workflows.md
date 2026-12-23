# Clinical workflows in the synthetic demo

Use synthetic records only. The dashboard assists a human reviewer. The discrete-event simulator has its own timeline and policies.

## Access and FHIR intake

| Action | Permission | Admin | Doctor | Nurse | Operator |
| --- | --- | --- | --- | --- | --- |
| Read patients and ICU requests | patients:read | Yes | Yes | Yes | Yes |
| Intake, waiting encounter, telemetry | patients:intake | Yes | Yes | Yes | No |
| Admit | allocation:approve | Yes | Yes | No | No |
| Change bed, acknowledge or close ICU request | patients:transfer | Yes | Yes | No | No |
| Close waiting visit or discharge | patients:discharge | Yes | Yes | No | No |
| Change existing clinical values via FHIR | fhir:clinical-update | Yes | Yes | No | No |
| Import Device via FHIR | fhir:device | Yes | Yes | No | No |
| Read audit history | audit:read | Yes | No | No | Yes |

Both `POST /fhir/Encounter` and `POST /fhir/Bundle` require intake access. Previously that was the only route check. The server now also checks the change from the locked visit and current assignment. The two FHIR-specific permissions apply only to this import profile. Ordinary equipment permissions are unchanged.

Send FHIR R4 JSON with a stable resource ID for replay. A transaction Bundle supports Patient, Condition, Device and Encounter, including fullUrl references. A new Patient needs Condition severity coding with system `urn:caregrid:acuity` and code 1 through 5. The profile uses General for new patients and Unknown for missing birth dates. Boolean Patient extensions `urn:caregrid:isolation-required` and `urn:caregrid:ventilator-required` describe resource needs. Authorized changes update waiting requirements. Changes to an admitted clinical profile and edits to assigned devices require separate review.

Planned or arrived visits wait. In-progress requires one active Location reference identifying the bed. An unchanged assignment can be replayed. Finished closes the visit. FHIR admissions carry the authenticated actor and source `fhir` and create no model decision. A failed entry rolls back the transaction. Expect HTTP 201 on success and OperationOutcome for authentication (401), permission (403) or validation (422) errors.

## Decisions and review history

`GET /audit` retains the latest 100 events and original keys. `GET /audit/events?limit=50` returns `audit` and `next_cursor`. Pass the URL-encoded cursor unchanged as `cursor` until it is null. Limits range from 1 to 100. Invalid cursors return 422. Events descend by timestamp, then ID. Refresh from the first page for newer events. Dashboard search, filters and CSV cover loaded rows only.

Events add `id`, `encounter_id`, `actor_id`, `source`, `recommendation_id` and `reason`. Sources include api, legacy, fhir and telemetry. Match visits by encounter ID. Missing historical attribution stays null. Bed-only events can lack a patient. For a reviewed admission, ADMITTED and APPROVED share the recommendation link. Only ADMITTED increases approved_allocations.

`GET /clinical/activity` keeps the latest 20 observations. `GET /clinical/requests` lists outstanding requests independently. Add `?history=true` to include closed requests. Each row links the triggering observation and encounter and records requester, acknowledgement and closure actors and times, status, resolution and reason. A partial unique index allows one unclosed request per encounter. Further qualifying observations retain their own history.

Send `{"action":"acknowledge"}` to `POST /encounters/{encounter_id}/requests/{request_id}` to move OPEN to ACKNOWLEDGED. Then send `{"action":"close","reason":"Reviewed at bedside"}` to close manually with a nonblank reason of at most 500 characters. Invalid input returns 422 and stale or mismatched reviews return 409. Reviews leave the bed, acuity and admission intact. An actual ICU transfer or discharge closes outstanding work in the same transaction, including FHIR transitions. Resolutions are MANUAL, ICU_TRANSFER and DISCHARGE. A later signal can start a new episode. Readmission has a distinct encounter.

## Dashboard time and model scope

Set `CAREGRID_CLOCK_MODE` before API startup. The default `demo` freezes snapshots at the latest patient arrival, using UTC now for an empty database. Choose `operational` for current UTC on every snapshot. Other values fail validation. Tests can inject a clock into `build_hospital_state`. Naive times represent UTC and offsets convert to UTC. Operational waits clamp at zero for future arrivals. Snapshot time drives observation and safety calculations and explanations. Approval rechecks DQN safety with a fresh snapshot. Event timestamps keep their real clock.

The saved synthetic vocabulary for LOS and DQN intake is the combination of these two lists.

* Age bands are `18-35`, `36-50`, `51-65` and `65+`. FHIR uses completed years. Age 65 belongs to `51-65`. The trained label `65+` starts at age 66.
* Specialties are General, Cardiology, Pulmonology, Neurology and Trauma.

Add `?include_eligibility=true` to `GET /patients` or `GET /beds` for `eligibility` on patient or occupied encounter rows. The fields are booleans `los`, `dqn`, `adult_telemetry` and a nullable `reason` of `unsupported_age_group` or `unsupported_specialty`. Historical estimates remain readable. Unsupported inputs get no new fitted estimate. Unsupported DQN requests return 422 with `detail.code` equal to `manual_review_required`. A stale approval can return 409. Staff can explicitly choose a separate permitted manual workflow. Model availability is independent of eligibility. Use the [execution status returned for the decision or simulation](model_execution.md). The health endpoint reports loader readiness only.

Adult telemetry also accepts legacy adult bands 18-30, 31-50, 51-70 and 71+ regardless of specialty. Unknown and pediatric ages are excluded. Overlapping ranges and General Medicine stay as recorded and are outside the learned vocabulary.

## Migration and verification

Run `python -m alembic upgrade head` only after verifying the intended disposable database. Current revision `d17f230ce681` adds nullable execution evidence to recommendations and adaptive runs. Downgrading loses this evidence. Revision `c592a16d304e` follows `b8a1e4d620f3`. It adds nullable audit links, source, reason, an ordering index and the ICU request table. Historical telemetry flags remain readable without creating open work. Downgrading removes request history and new audit metadata permanently. Exercise downgrade only on disposable fixtures.

Use the repository's pinned Python environment and a clean PowerShell session in the checkout root. Keep real environment files out of test copies. The following uses process-local settings and checks both URL resolvers before testing.

```powershell
$env:APP_ENV = 'test'
$env:PYTHON_DOTENV_DISABLED = '1'
$env:JWT_SECRET_KEY = [guid]::NewGuid().ToString('N')
$env:DATABASE_URL = 'sqlite://'
$env:CAREGRID_CLOCK_MODE = 'demo'
$env:CORS_ORIGINS = 'http://localhost:5173'
python -c "from backend.db.config import resolve_database_settings as settings; from backend.db.database import engine; assert str(engine.url) == str(settings().url) == 'sqlite://'"
if ($LASTEXITCODE) { throw 'Unexpected test settings' }
python -m pytest tests --import-mode=importlib -q -ra
```

Run PostgreSQL separately as a non-root user. Set the example path to a trusted local bin directory containing initdb, pg_ctl and postgres. The harness rejects application URLs, generates credentials and a temporary cluster, binds loopback, verifies its data directory, migrates it and stops it after testing. Each race runs twice with separate users and a fresh verification session.

```powershell
Remove-Item Env:DATABASE_URL -ErrorAction SilentlyContinue
$env:CAREGRID_TEST_PG_BIN = 'C:\Program Files\PostgreSQL\18\bin'
python -m pytest tests/postgres/races.py --import-mode=importlib -q -s -ra
```

With the Python environment still active, use a separate frontend test copy with the repository root layout, alembic.ini and supporting Python modules available. Playwright starts a temporary SQLite API and logs in using synthetic users.

```powershell
Set-Location frontend
npm ci
npx playwright install chromium --only-shell
npm run typecheck
npm test
npm run lint
npm run build
npm run test:e2e -- --retries=0
npm run test:e2e -- --retries=0
```
