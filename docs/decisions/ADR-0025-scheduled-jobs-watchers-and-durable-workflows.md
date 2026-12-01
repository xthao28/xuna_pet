# ADR-0025 — Scheduled Jobs, Conditional Watchers & Durable Workflow Stores

Date: 2026-11-28. **Status: Approved (owner-approved 2026-11-27: `D6`, `D7`, `D9` in [Wave 5 Plan](../roadmap/XUNA_WAVE5_UTILITY_PLAN_2026-11-27.md)); Stage 0 Contract Lock (2026-11-28).** Extends [ADR-0012](ADR-0012-host-actions.md), [ADR-0015](ADR-0015-commit-gated-control-and-trusted-scopes.md), [ADR-0017](ADR-0017-async-watch-and-wake.md), [ADR-0019](ADR-0019-draft-workspace-and-effect-bound-approval.md), [ADR-0020](ADR-0020-pet-cryptographic-cosigning-and-signed-estop.md), and [ADR-0022](ADR-0022-away-from-desk-push-and-ephemeral-artifacts.md).

## Context

- XUNA already supports composite workflows, board-button workflow slots, owner-taught custom workflows, `AutonomousJobRunner`, `WatchCoordinator`, `WakeInboxService`, `DraftWorkspace`, and content-free FCM push (`S1`), but two gaps prevent safe, durable background automation ([Wave 5 Plan](../roadmap/XUNA_WAVE5_UTILITY_PLAN_2026-11-27.md) §2 Phase W5-4):
  1. `InMemoryBoardWorkflowSlotStore` and `InMemoryCustomWorkflowStore` in [workflow_models.py](../../backend/src/xuna_backend/modules/actions/application/workflow_models.py) lose owner-configured board button slots and custom routines across backend restarts or multi-worker deployments ([Security Rule S5](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md#s5-scheduled-jobs-conditional-watchers--durable-state-no-inmemory-in-production)).
  2. Owners cannot schedule recurring tasks (`scheduled_job`) or state-change monitors (`conditional_watcher`) without risking unbounded token loops, noisy duplicate alerts, late-night push spam, or silent unattended `R3` execution when `autopilot` / standing approvals are enabled (`S5`, `D6`).
- Additionally, [workflows.py](../../backend/src/xuna_backend/modules/actions/application/workflows.py) MUST remain at `0` diff, while [actions/api/routes.py](../../backend/src/xuna_backend/modules/actions/api/routes.py) and [actions/wiring.py](../../backend/src/xuna_backend/modules/actions/wiring.py) are frozen at `+0` growth in [code_budget_baseline.json](../../backend/tests/code_budget_baseline.json).
- All contracts in this ADR enforce [Honest-Code Rules `H1–H10`](../architecture/XUNA_HONEST_CODE_RULES.md), [XUNA Code Standards](../architecture/XUNA_CODE_STANDARDS.md), [Security Rules `S1` and `S5`](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md), and serial Contract Lock `T2` before Phase W5-4 Stage 1 parallel fan-out.

## Decision

### 1. Database Schema (`Migration 0027`)

- **Linear revision ([0027_durable_workflows_and_schedules.py](../../backend/migrations/versions/0027_durable_workflows_and_schedules.py)):** `revision = "0027"`, `down_revision = "0026"`, with full `upgrade()` and reversible `downgrade()` dropping indexes and tables in reverse order:
  1. **`board_workflow_slots`:**
     - `owner_id` (`UUID`, FK `owners.owner_id` `ON DELETE CASCADE`, `NOT NULL`), `slot` (`SmallInteger`, `NOT NULL`, check `slot IN (1, 2)`), `host_alias` (`String(24)`, `NOT NULL`), `workflow_id` (`String(64)`, `NOT NULL`), `workflow_name` (`String(80)`, `NOT NULL`), `risk` (`String(8)`, `NOT NULL`, check `risk IN ('r0', 'r1', 'r2')`), `updated_at` (`DateTime(timezone=True)`, `NOT NULL`).
     - Primary key `(owner_id, slot)`.
  2. **`custom_workflows`:**
     - `owner_id` (`UUID`, FK `owners.owner_id` `ON DELETE CASCADE`, `NOT NULL`), `name` (`String(64)`, `NOT NULL`), `trigger_phrase` (`String(120)`, `NOT NULL`), `host_alias` (`String(32)`, nullable), `steps_json` (`JSONB`, `NOT NULL`, server default `'[]'::jsonb`), `created_at` (`DateTime(timezone=True)`, `NOT NULL`), `updated_at` (`DateTime(timezone=True)`, `NOT NULL`).
     - Primary key `(owner_id, name)`, index `ix_custom_workflows_owner_trigger` on `(owner_id, trigger_phrase)`, and unique functional index `uq_custom_workflows_owner_lower_name` on `(owner_id, lower(name))`.
  3. **`scheduled_jobs`:**
     - `id` (`UUID` PK), `owner_id` (`UUID`, FK `owners.owner_id` `ON DELETE CASCADE`, `NOT NULL`), `pet_id` (`String(64)`, nullable — matching `wake_inbox_items` and `autonomous_jobs` `String(64)` convention so schedules work with or without a bound hardware pet), `host_id` (`UUID`, FK `hosts.host_id` `ON DELETE SET NULL`, nullable), `name` (`String(120)`, `NOT NULL`), `kind` (`String(24)`, `NOT NULL`, check `kind IN ('scheduled_job', 'conditional_watcher')`), `cron_expr` (`String(128)`, `NOT NULL`), `timezone` (`String(64)`, `NOT NULL`), `goal` (`Text`, `NOT NULL`), `workflow_ref` (`String(64)`, nullable), `payload_json` (`JSONB`, `NOT NULL`, server default `'{}'::jsonb`), `max_steps` (`Integer`, `NOT NULL`, server default `10`, check `1 <= max_steps <= 15`), `enabled` (`Boolean`, `NOT NULL`, server default `true`), `unattended` (`Boolean`, `NOT NULL`, server default `true`, check `unattended = true`), `consecutive_failures` (`Integer`, `NOT NULL`, server default `0`, check `consecutive_failures >= 0`), `disabled_reason` (`String(64)`, nullable), `last_dedupe_hash` (`String(64)`, nullable), `last_run_at` (`DateTime(timezone=True)`, nullable), `next_run_at` (`DateTime(timezone=True)`, `NOT NULL`), `created_at` (`DateTime(timezone=True)`, `NOT NULL`), `updated_at` (`DateTime(timezone=True)`, `NOT NULL`).
     - Indexes: `ix_scheduled_jobs_enabled_next_run_at` on `(enabled, next_run_at)`, `ix_scheduled_jobs_owner_created_at` on `(owner_id, created_at)`, and `ix_scheduled_jobs_host_id` on `(host_id)`.
  4. **`schedule_runs`:**
     - `id` (`UUID` PK), `job_id` (`UUID`, FK `scheduled_jobs.id` `ON DELETE CASCADE`, `NOT NULL`), `owner_id` (`UUID`, FK `owners.owner_id` `ON DELETE CASCADE`, `NOT NULL`), `status` (`String(32)`, `NOT NULL`, check `status IN ('succeeded', 'unchanged_suppressed', 'awaiting_r3_checkpoint', 'failed', 'circuit_opened')`), `started_at` (`DateTime(timezone=True)`, `NOT NULL`), `finished_at` (`DateTime(timezone=True)`, nullable), `steps_used` (`Integer`, `NOT NULL`, server default `0`), `outcome_summary` (`String(500)`, nullable), `dedupe_hash` (`String(64)`, nullable), `wake_inbox_id` (`UUID`, FK `wake_inbox_items.item_id` `ON DELETE SET NULL`, nullable), `autonomous_job_id` (`UUID`, FK `autonomous_jobs.job_id` `ON DELETE SET NULL`, nullable), `error_code` (`String(64)`, nullable), `error_detail` (`Text`, nullable).
     - Indexes: `ix_schedule_runs_job_started_at` on `(job_id, started_at)` and `ix_schedule_runs_owner_started_at` on `(owner_id, started_at)`.

### 2. Durable Workflow Stores (`S5`, Zero Diff on `workflows.py`)

- **Repository implementation:** Add `SqlBoardWorkflowSlotRepository` and `SqlCustomWorkflowRepository` in `backend/src/xuna_backend/modules/actions/infrastructure/workflow_repository.py` (with ORM models imported in `backend/migrations/env.py`), using short-lived `AsyncSession` per call (`sessions: Callable[[], AsyncSession]`, matching [SqlApprovalScopeStore](../../backend/src/xuna_backend/modules/actions/infrastructure/approval_scope_store.py)).
- **Production wiring (`S5`):** `main.py` wires `app.state.workflow_slot_store = SqlBoardWorkflowSlotRepository(...)` and `app.state.custom_workflow_store = SqlCustomWorkflowRepository(...)` after `wire_actions(app)` (or via a dedicated sibling helper called by `main.py`), ensuring `InMemoryBoardWorkflowSlotStore` and `InMemoryCustomWorkflowStore` are used strictly in unit tests (`H7`) and never as production defaults.
- **Zero-diff & zero-baseline-growth bridge:**
  - `workflows.py` stays at **`0` diff** (`backend/AGENTS.md` §9).
  - Callers ([workflow_board_trigger.py](../../backend/src/xuna_backend/modules/actions/application/workflow_board_trigger.py), [workflow_custom.py](../../backend/src/xuna_backend/modules/actions/application/workflow_custom.py), and the slot-assignment route helper) use an `inspect.isawaitable(...)` bridge (matching `HostCallApprovalGate._has_15m_scope`) so both synchronous `InMemory*` test stores and async `Sql*` repositories work transparently.
  - [actions/api/routes.py](../../backend/src/xuna_backend/modules/actions/api/routes.py) and [actions/wiring.py](../../backend/src/xuna_backend/modules/actions/wiring.py) keep `+0` LOC and `+0` complexity growth against `code_budget_baseline.json` by placing slot/custom-workflow adapter helpers in sibling modules.
- **Case-insensitive custom workflow semantics:** `SqlCustomWorkflowRepository` performs case-insensitive lookup on `lower(name)` and `lower(trigger_phrase)` (matching `InMemoryCustomWorkflowStore`), validates `1 <= len(steps) <= 5`, enforces `risk.level < RiskTier.R3.level`, and upserts cleanly on `(owner_id, lower(name))`.

### 3. Pure Domain Cron & Policy Validator (`modules/schedules/domain/`)

- **Zero new dependencies:** Implemented strictly in Python stdlib (`zoneinfo`, `datetime`, `re`, `hashlib`, `dataclasses`, `enum`); `backend/pyproject.toml` stays unchanged.
- **Standard 5-field cron (`minute hour dom month dow`):**
  - Supports `*`, `*/step`, `N`, `A-B`, `A-B/step`, comma-separated lists, and standard DOM/DOW OR-semantics when both DOM and DOW are restricted (AND-semantics when either is `*`).
  - Rejects malformed syntax or unsatisfiable schedules (e.g. invalid calendar combinations) with `422 validation_failed`.
- **Hard `S5` bounds:**
  - **Minimum interval `>= 15` minutes (`900` s):** Evaluating consecutive occurrences in the job's `ZoneInfo` MUST verify that every consecutive delta is `>= 15` minutes (`MIN_SCHEDULE_INTERVAL_MINUTES = 15`). Any expression capable of firing `< 15` minutes apart fails closed with **`422` (`code: "schedule_interval_too_short"`)**.
  - **Bounded steps:** `1 <= max_steps <= 15` (`MAX_SCHEDULE_STEPS = 15`, default `10`; booleans and out-of-range values fail with `422 validation_failed`).
  - **Valid IANA timezone:** Validated via `zoneinfo.ZoneInfo(timezone)` (`ZoneInfoNotFoundError` / `ValueError` -> `422 validation_failed`).
  - **Per-owner caps:** `MAX_DAILY_RUNS_PER_OWNER = 48` runs per rolling 24-hour window (`429 schedule_daily_cap_reached` on manual `run-now`; skipped with audit/run guard in background loop) and `MAX_ACTIVE_JOBS_PER_OWNER = 20` / `MAX_TOTAL_JOBS_PER_OWNER = 50` (`422 schedule_limit_exceeded`).

### 4. Background Scheduler Loop & Multi-Worker Concurrency (`S5`)

- **Lifespan background loop:** Wired in `main.py` via `start_scheduler_loop(app)` / `stop_scheduler_loop(app)` in `modules/schedules/wiring.py` (mirroring `start_artifact_sweep` / `start_meeting_sweep`), polling every `Settings.scheduler_poll_seconds` (default `15.0` s).
- **Atomic PostgreSQL claim (`FOR UPDATE SKIP LOCKED`):** Each tick opens a short DB transaction and executes:
  `SELECT ... FROM scheduled_jobs WHERE enabled = true AND next_run_at <= :now ORDER BY next_run_at ASC FOR UPDATE SKIP LOCKED LIMIT :batch_size`.
- **Pre-execution advance:** Within the claim transaction, `next_run_at` is advanced to the next valid cron occurrence strictly `> now` in the job's IANA `ZoneInfo` (DST-safe) and `last_run_at = now` is persisted **before** releasing row locks and executing the job, preventing duplicate triggers across concurrent backend workers.

### 5. Unattended `R3` Execution Ban (`S5`)

- **Mandatory `unattended=True` flag:** Every scheduled or conditional-watcher execution propagates `unattended=True` onto `AutonomousJob` and `ActionContext` ([action_context.py](../../backend/src/xuna_backend/modules/actions/application/action_context.py)).
- **Absolute ban on auto-executing `R3`:** In [HostCallApprovalGate](../../backend/src/xuna_backend/modules/actions/application/host_call_approval_gate.py) and `Orchestrator`, whenever `ctx.unattended` is `True`:
  - `trustPreset == "autopilot"`, `StandingApprovalRepository`, `15m` `ApprovalScopeStore`, and active `ComputerUseSessionState` exemptions **MUST NOT** bypass approval for `R3` (nor for non-`DraftWorkspace` `R2` side-effect mutations).
  - Only `R0`/`R1` read-only observation steps or sandboxed `DraftWorkspace` `R2` preparation steps (`draft.create`, `draft.manifest`, `draft.discard`, or `fs.*` staged inside an explicit `draftId`) may execute unattended.
- **Immediate checkpoint parking (`AWAITING_R3_CHECKPOINT`):** When an unattended run encounters `R3` (or non-draft `R2` requiring human approval), it MUST NOT wait 60 s on `approval_broker.wait()` or execute the action. Instead it creates a pending `ApprovalRequest`, transitions the `AutonomousJob` immediately to `AWAITING_R3_CHECKPOINT`, records `schedule_runs.status = "awaiting_r3_checkpoint"`, persists a `WakeInboxItem` (`WakeInboxKind.JOB_NEEDS_DECISION`), and dispatches a content-free `r3_approval_pending` Push (`S1`) awaiting explicit human P-256 signature.

### 6. Quiet Hours (`22:00–07:00`), `dedupe_hash` & 3-Error Circuit Breaker (`S5`)

- **Quiet hours (`22:00–07:00` local):** Evaluated in the job's IANA `timezone` (default `22:00–07:00`, configurable per job via `payloadJson.quietHours`). During quiet hours, non-urgent scheduled push notifications are suppressed (`push_suppressed_quiet_hours`), while `WakeInboxItem` and `schedule_runs` records remain persisted for owner review upon opening the app.
- **Output deduplication (`dedupe_hash`):** Normalized watcher/job output is hashed deterministically with `sha256` (64 lowercase hex chars). When `dedupe_hash == scheduled_jobs.last_dedupe_hash`, the run is recorded with `status = "unchanged_suppressed"` and emits **0** `WakeInbox` items and **0** Push notifications. When changed (or on initial state), `last_dedupe_hash` is updated and the alert/report is emitted.
- **3-Error Circuit Breaker:** Consecutive execution errors increment `consecutive_failures`. When `consecutive_failures >= 3`:
  - Atomically set `enabled = False` and `disabled_reason = "circuit_breaker_tripped"`.
  - Record `schedule_runs.status = "circuit_opened"`.
  - Emit **exactly 1** `WakeInboxItem` (`WATCH_ALERT` / `JOB_FAILED`) and **1** content-free Push (`S1`, `categoryKey: "job_failed"`).
  - Further ticks skip the disabled job until the owner explicitly re-enables it via `PATCH /v1/schedules/{id}` (which resets `consecutive_failures = 0`, `disabled_reason = None`, and recomputes `next_run_at > now`).

### 7. HTTP Endpoints Contract (`/v1/schedules/...`)

All JSON bodies use Pydantic `ConfigDict(extra="forbid", frozen=True, strict=True)` with `StrictSchemaVersion = Annotated[Literal[1], BeforeValidator(_require_int_schema_version)]` and camelCase keys. All errors return RFC 9457 `application/problem+json` (`core.errors.AppError`); unknown or other-owner IDs always return `404 not_found`.

- **`POST /v1/schedules` (`201 Created`):** Requires Firebase Auth + `Idempotency-Key`.
  - Request (`CreateScheduleRequest`): `{schemaVersion: 1, name, kind: "scheduled_job" | "conditional_watcher", cronExpr, timezone, goal, petId?, hostId?, workflowRef?, payloadJson?, maxSteps?: 1..15 (default 10), enabled?: bool (default true)}`.
  - Response (`ScheduleResponse`): `{schemaVersion: 1, id, ownerId, petId, hostId, name, kind, cronExpr, timezone, goal, workflowRef, payloadJson, maxSteps, enabled, unattended: true, consecutiveFailures, disabledReason, lastDedupeHash, lastRunAt, nextRunAt, createdAt, updatedAt}` (all timestamps ISO-8601 UTC `Z`).
- **`GET /v1/schedules` (`200 OK`):** Lists owner schedules (`limit` `1..100`, `offset >= 0`, optional `kind` / `enabled` filters) -> `{schemaVersion: 1, items: ScheduleResponse[], total, limit, offset}`.
- **`PATCH /v1/schedules/{id}` (`200 OK`):** Optional `Idempotency-Key`. Updates any subset of `{schemaVersion: 1, name?, cronExpr?, timezone?, goal?, workflowRef?, payloadJson?, maxSteps?, hostId?, enabled?}`; re-validates cron `>= 15m`, `maxSteps <= 15`, and `ZoneInfo`; re-enabling resets `consecutiveFailures = 0`, `disabledReason = null`, and recomputes `nextRunAt`. Returns `ScheduleResponse`.
- **`POST /v1/schedules/{id}/run-now` (`200 OK`):** Optional `Idempotency-Key`. Request `{schemaVersion: 1}` (optional body defaulting to `{schemaVersion: 1}`). Executes one bounded `unattended=True` run immediately (respecting daily owner cap and `R3` checkpoint ban) without altering the regular `cronExpr` cadence, and returns `ScheduleRunResponse`.
- **`GET /v1/schedules/{id}/runs` (`200 OK`):** Lists run history (`limit` `1..100`, `offset >= 0`, ordered `startedAt DESC`) -> `{schemaVersion: 1, items: ScheduleRunResponse[], total, limit, offset}` where `ScheduleRunResponse` has `{schemaVersion: 1, id, jobId, status, startedAt, finishedAt, stepsUsed, outcomeSummary, dedupeHash, wakeInboxId, autonomousJobId, errorCode, errorDetail}`.
- **`DELETE /v1/schedules/{id}` (`204 No Content`):** Optional `Idempotency-Key`. Owner-scoped delete (`404 not_found` otherwise).

| HTTP | `code` (`application/problem+json`) | Trigger |
|---|---|---|
| `404` | `not_found` | Unknown `id`, other owner's schedule, or unknown/unowned `hostId` / `petId` |
| `409` | `idempotency_key_reused` | Reused `Idempotency-Key` with different payload |
| `422` | `schedule_interval_too_short` | Cron expression has consecutive occurrences `< 15` minutes apart |
| `422` | `schedule_limit_exceeded` | Owner active/total schedule limit exceeded |
| `422` | `validation_failed` | Invalid schema, `maxSteps` outside `1..15`, bad `timezone`, or malformed/unsatisfiable cron |
| `429` | `schedule_daily_cap_reached` | Owner reached rolling 24h execution cap (`48` runs) |

### 8. Mobile UX (`mobile/lib/features/schedules/` & `D6` Chat Confirmation Card)

- **Clean Architecture & budgets (`mobile/AGENTS.md`, `XUNA_CODE_STANDARDS.md`):**
  - `domain/` pure Dart (`ScheduleItem`, `ScheduleRun`, `ScheduleDraftProposal`, repository contract, use cases); `data/` REST data source + models/mappers + repository impl; `presentation/` controller + widgets (`<= 250 LOC` per UI file, zero direct `data/` imports).
- **"Lịch & Canh tự động" management screen:**
  - Lists active/paused schedules with kind tag, cron & timezone summary, next run time, and `disabledReason` circuit-breaker warning when paused after 3 errors.
  - Inline `AppToggle` (`PATCH /v1/schedules/{id}`), **"Chạy thử ngay"** button (`POST /v1/schedules/{id}/run-now`), recent run history viewer (`GET /v1/schedules/{id}/runs`), and Delete guarded unconditionally by `nav.showConfirmDialog`.
- **`D6` Chat Confirmation Card & Internal `schedule__propose` Tool (Amendment 2026-12-01):**
  - **Backend internal tool (`modules/schedules/domain/proposal.py`, `modules/schedules/application/proposal_tool.py`):** Exposes `schedule__propose` on chat SSE turns (`/v1/conversations/{petId}/turns`, `/v1/conversations/{petId}/multimodal-turns`) and voice WebSocket (`/v1/voice`) with or without an online desktop host, advertised via `GET /v1/conversations/capabilities` (`scheduleProposals: true`).
  - **Never-write-DB invariant (`D6`):** `schedule__propose` validates untrusted model arguments strictly against the schedules domain rules (`cronExpr` interval `>= 15` minutes, valid IANA `timezone`, `1 <= maxSteps <= 15`, valid optional UUID `hostId`), computes up to 3 UTC `nextRunPreview` timestamps, and emits a typed `schedule_proposal` frame (`{schemaVersion: 1, proposalId, name, kind, cronExpr, timezone, goal, maxSteps, hostId?, nextRunPreview[], humanSummary}`). It **never** writes to `scheduled_jobs`; invalid arguments return a structured error to the model and emit nothing (`H1`/`H4`).
  - **Mobile strict parsing & explicit confirmation:** `ScheduleProposalEventMapper` fail-closed validates `schedule_proposal` frames (dropping malformed frames so no card appears) and surfaces `HomeScheduleProposalSlot` / `ScheduleProposalCard` in Chat; only tapping Confirm invokes `POST /v1/schedules` with an `Idempotency-Key` (`D6`).

### 9. Rule H5 Generic Layer Compliance

- `modules/schedules/`, `mobile/lib/features/schedules/`, and this ADR MUST contain zero vendor/app/OS-specific names or literal example filesystem paths (even in docstrings and comments), verified by `TestRuleH5GenericLayerCompliance`.

## Honest Limitations (`Rule H6 / H8`)

1. Live push delivery during/outside quiet hours and physical-device `R3` P-256 checkpoint signing from a scheduled run require physical phone/board validation beyond host/PostgreSQL integration tests (`H8`).
2. Natural-language schedule proposals are wired end-to-end on text SSE chat turns (`/v1/conversations/{petId}/turns`) and multimodal SSE turns (`/v1/conversations/{petId}/multimodal-turns`); backend also emits `schedule_proposal` frames on `/v1/voice` WebSocket, while mobile voice-WS client parsing remains deferred because `VoiceWebSocketDataSourceImpl._handleIncoming` is frozen at `0` budget headroom (`H8`).
3. End-to-end LLM tool-calling accuracy for Vietnamese/English natural-language schedule requests depends on the configured production model and has been verified with deterministic fake tool-calling providers on host/PostgreSQL rather than a live paid LLM (`H8`).

## Consequences

- `backend/` advances Alembic single linear head from `0026` to `0027` with four new tables (`board_workflow_slots`, `custom_workflows`, `scheduled_jobs`, `schedule_runs`), zero changes to `pyproject.toml`, and `0` diff on `workflows.py`.
- `mobile/` adds `features/schedules/` without adding dependencies to `pubspec.yaml` / `pubspec.lock`.
- `desktop/` and `firmware/` require zero changes in Phase W5-4.
