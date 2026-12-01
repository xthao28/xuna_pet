# ADR-0030 — Semantic Watchers, Visual Schedule Studio & Quiet-Hours Morning Digest (`W6-4`)

Date: 2026-12-01. **Status: Approved (owner-approved 2026-12-01 in [Wave 6 Plan](../roadmap/XUNA_WAVE6_UPGRADE_PLAN_2026-12-01.md)); Stage 0 Contract Lock (2026-12-01).** Extends [ADR-0025](ADR-0025-scheduled-jobs-watchers-and-durable-workflows.md) and [ADR-0022](ADR-0022-away-from-desk-push-and-ephemeral-artifacts.md).

## Context

- Phase W5-4 ([ADR-0025](ADR-0025-scheduled-jobs-watchers-and-durable-workflows.md)) delivered durable PostgreSQL schedules (`scheduled_jobs`, `schedule_runs`), `FOR UPDATE SKIP LOCKED` multi-worker claiming, unattended `R3` checkpoint parking (`S5`), `>= 15m` cron validation, 3-error circuit breaker, and `D6` chat `schedule_proposal` cards.
- Five product & reliability gaps remain for unattended background automation (`W6-4`):
  1. **LLM-prose deduplication noise:** `_compute_run_dedupe_hash` currently hashes raw `outcome_summary` prose or `output_payload` containing volatile fields such as `stepsUsed`, causing repeated notifications when the underlying structured state has not changed. Owners also cannot see a structured **Before -> After** delta (`state_diff_json`).
  2. **No declarative trigger conditions or safe dry-run:** Conditional watchers lack a deterministic, `eval`-free condition AST (`condition_json`) and a read-only `POST /v1/schedules/{id}/dry-run` endpoint to test conditions/diffs without mutating DB state, sending pushes, or executing `R3`.
  3. **Dropped quiet-hours updates & unbudgeted tokens:** Quiet hours (`22:00–07:00` local) currently drop non-urgent push notifications permanently instead of durably queuing them in PostgreSQL (`S5`) for a single `S1` content-free `morning_digest_ready` push when quiet hours end (`07:00` local), and schedules lack per-job `daily_token_budget` / `tokens_used` tracking.
  4. **Mobile schedule studio & `R3` review linkage:** Mobile lacks visual create/edit (`ScheduleEditorSheet`), cadence/quiet-hours picker (`ScheduleCadencePicker`), delta card (`ScheduleDiffCard`), stats/budget strip (`ScheduleStatsStrip`), and direct `ScheduleRunsSheet` -> `DraftWorkspace` / `R3` approval review.
  5. **Voice WS `schedule_proposal` client gap:** Backend `/v1/voice` already emits `{"type": "schedule_proposal", ...payload}`, but Mobile `VoiceWebSocketDataSourceImpl._handleIncoming` is frozen at `124` LOC / `52` CC in `code_budget_baseline.json` (`+0` growth) and needs an extracted parser helper (`VoiceWsFrameParser`) that strips `'type'` before `ScheduleProposalEventMapper.parse(...)`.
- All contracts in this ADR enforce [Honest-Code Rules `H1–H10`](../architecture/XUNA_HONEST_CODE_RULES.md), [Code Standards](../architecture/XUNA_CODE_STANDARDS.md) (`<= 450/250/350/75/12`, `+0` baseline growth), and [Security & Teamwork Rules `S1–S12`, `T1–T6`](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md).

## Decision (`W6-4`, `S1`, `S5`, `D6`)

### 0. Zero-Diff, Dependency & Code Budget Invariants

- **Zero new dependencies:** `backend/pyproject.toml`, `mobile/pubspec.yaml`, and `mobile/pubspec.lock` remain **`0` diff**.
- **Zero diff in untouched repos:** `desktop/`, `desktop/packages/xuna_xtp/`, `firmware/`, and XTP contract/fixtures remain **`0` diff**.
- **Protected backend files:** `backend/src/xuna_backend/modules/actions/application/workflows.py` and `backend/src/xuna_backend/modules/actions/application/orchestrator.py` remain **`0` diff**.
- **Strict `+0` baseline growth across all 5 `code_budget_baseline.json` files:**
  - `backend`: `main.py::create_app` (`92` LOC) and `modules/conversation/api/websocket.py` (`1274` LOC / `988` fn LOC / `111` CC) keep `+0` growth; new W6-4 logic lives in cohesive sibling modules (`semantic_diff.py`, `trigger_conditions.py`, `dry_run_use_case.py`, `briefing_digest.py`, `quiet_hours_digest.py`).
  - `mobile`: `home_binding.dart` (`414` LOC) keeps `+0` growth; `VoiceWebSocketDataSourceImpl._handleIncoming` MUST shrink from `124` LOC / `52` CC to `<= 75` LOC / `<= 12` CC by extracting `VoiceWsFrameParser` (and shrinking/removing its baseline entries in `mobile/test/code_budget_baseline.json`). Every new Flutter UI file (`*_sheet.dart`, `*_card.dart`, `*_picker.dart`, `*_strip.dart`) MUST stay `<= 250` LOC.
- **Rule `H5` compliance:** `modules/schedules/`, `mobile/lib/features/schedules/`, and this ADR remain 100% `H5`-clean (zero app/product names or literal filesystem paths).

---

### 1. Database Schema (`Migration 0029_schedule_semantic_state.py`)

- **Linear revision ([0029_schedule_semantic_state.py](../../backend/migrations/versions/0029_schedule_semantic_state.py)):** `revision = "0029"`, `down_revision = "0028"`, using `jsonb_type = sa.JSON().with_variant(postgresql.JSONB(astext_type=sa.Text()), "postgresql")`, with full `downgrade()` reversing every index, constraint, table, and column back to `0028`:
  1. **`scheduled_jobs` alterations:**
     - `last_state_json`: `jsonb_type`, `nullable=True`
     - `condition_json`: `jsonb_type`, `nullable=True`
     - `daily_token_budget`: `sa.Integer()`, `nullable=True`, check `ck_scheduled_jobs_daily_token_budget`: `daily_token_budget IS NULL OR (daily_token_budget >= 1 AND daily_token_budget <= 1000000)`
  2. **`schedule_runs` alterations:**
     - `state_diff_json`: `jsonb_type`, `nullable=True`
     - `tokens_used`: `sa.Integer()`, `nullable=False`, `server_default="0"`, check `ck_schedule_runs_tokens_used_nonneg`: `tokens_used >= 0`
  3. **`quiet_digest_batches` (durable PostgreSQL quiet-hours batch state, `S5`):**
     - `id`: `UUID` PK (`pk_quiet_digest_batches`)
     - `owner_id`: `UUID` FK `owners.owner_id` `ON DELETE CASCADE`, `NOT NULL`
     - `window_key`: `String(64)`, `NOT NULL`
     - `timezone`: `String(64)`, `NOT NULL`
     - `flush_after_utc`: `DateTime(timezone=True)`, `NOT NULL`
     - `status`: `String(24)`, `NOT NULL`, `server_default='pending'`, check `ck_quiet_digest_batches_status`: `status IN ('pending', 'dispatched', 'skipped')`
     - `item_count`: `Integer`, `NOT NULL`, `server_default='0'`, check `ck_quiet_digest_batches_item_count_nonneg`: `item_count >= 0`
     - `push_event_id`: `UUID`, `nullable=True`
     - `created_at`: `DateTime(timezone=True)`, `NOT NULL`
     - `dispatched_at`: `DateTime(timezone=True)`, `nullable=True`
     - Unique constraint `uq_quiet_digest_batches_owner_window` on `(owner_id, window_key)`
     - Index `ix_quiet_digest_batches_status_flush` on `(status, flush_after_utc)`
  4. **`quiet_digest_items` (durable PostgreSQL quiet-hours queued updates, `S5`):**
     - `id`: `UUID` PK (`pk_quiet_digest_items`)
     - `batch_id`: `UUID` FK `quiet_digest_batches.id` `ON DELETE CASCADE`, `NOT NULL`
     - `owner_id`: `UUID` FK `owners.owner_id` `ON DELETE CASCADE`, `NOT NULL`
     - `job_id`: `UUID` FK `scheduled_jobs.id` `ON DELETE CASCADE`, `NOT NULL`
     - `run_id`: `UUID` FK `schedule_runs.id` `ON DELETE SET NULL`, `nullable=True`
     - `wake_inbox_id`: `UUID` FK `wake_inbox_items.item_id` `ON DELETE SET NULL`, `nullable=True`
     - `category_key`: `String(64)`, `NOT NULL`
     - `summary_line`: `String(300)`, `nullable=True`
     - `created_at`: `DateTime(timezone=True)`, `NOT NULL`
     - Indexes: `ix_quiet_digest_items_batch_created` on `(batch_id, created_at)`, `ix_quiet_digest_items_owner_created` on `(owner_id, created_at)`
- **Migration registration & `S5` production wiring:** All new ORM models MUST be imported in `backend/migrations/env.py`. Production wiring uses PostgreSQL repositories exclusively; `InMemory*` repositories stay test-only (`H7`).

---

### 2. Backend Contracts (`modules/schedules/` & `modules/notifications/`)

All JSON schemas use Pydantic `ConfigDict(extra="forbid", frozen=True, strict=True)` with `StrictSchemaVersion = 1` and camelCase wire keys.

#### 2.1 Backward-Compatible Schedule & Run Wire Schemas
- **`CreateScheduleRequest`:** Adds optional:
  - `conditionJson: dict[str, Any] | None = None`
  - `dailyTokenBudget: int | None = Field(default=None, ge=1, le=1_000_000)`
- **`UpdateScheduleRequest`:** Adds optional:
  - `conditionJson: dict[str, Any] | None = None`
  - `dailyTokenBudget: int | None = Field(default=None, ge=1, le=1_000_000)`
  - Explicit `null` when key is in `model_fields_set` clears `condition_json` / `daily_token_budget` back to `None`.
- **`ScheduleResponse`:** Adds:
  - `lastStateJson: dict[str, Any] | None = None`
  - `conditionJson: dict[str, Any] | None = None`
  - `dailyTokenBudget: int | None = None`
- **`ScheduleRunResponse`:** Adds:
  - `stateDiffJson: dict[str, Any] | None = None`
  - `tokensUsed: int = 0`
- **Compatibility:** Existing W5-4 request shapes omitting the new fields remain 100% valid.

#### 2.2 Semantic State Extraction & Delta Diff (`semantic_diff.py`, stdlib-only)
- **Stripped prose & volatile keys (case/variant normalized):**
  - LLM wording/prose keys: `summary`, `outcomeSummary`, `outcome_summary`, `prose`, `narrative`, `llmText`, `llm_text`, `message`, `text`.
  - Volatile operational keys: `stepsUsed`, `steps_used`, `tokensUsed`, `tokens_used`, `timestamp`, `ts`, `startedAt`, `started_at`, `finishedAt`, `finished_at`, `durationMs`, `duration_ms`, `runId`, `run_id`, `autonomousJobId`, `autonomous_job_id`.
- **Extraction precedence (never fabricates state, `H2`):**
  1. If `output_payload` is a mapping containing a dict under `"semanticState"`, `"semantic_state"`, `"state"`, or `"data"`, extract and recursively strip prose/volatile keys from that dict.
  2. Else if `output_payload` is a mapping, recursively strip prose/volatile keys. If semantic fields remain (excluding pure wrapper metadata such as `"goal"` when paired with a text summary containing a JSON state block), canonicalize those fields.
  3. Else if text (`outcome_summary` or string `output_payload`) contains a valid JSON object block (raw JSON or fenced ````json ... ````), parse it cleanly and recursively strip prose/volatile keys.
  4. Else `semantic_state = None` (never invent state `H2`).
- **Canonical `dedupe_hash`:**
  - When `semantic_state` is present, normalize values (trim string whitespace, normalize finite whole-number floats such as `10.0 -> 10` only when non-bool numeric equivalence holds, sort keys recursively) and serialize with `json.dumps(..., sort_keys=True, separators=(",", ":"), ensure_ascii=False)` -> lowercase 64-hex `sha256`.
  - Identical semantic data with different LLM prose and different `stepsUsed` / `tokensUsed` / timestamps produces the exact same `dedupe_hash` -> `status = "unchanged_suppressed"` (`0` WakeInbox items, `0` Push notifications, `0` digest items).
  - When `semantic_state is None` (e.g., unstructured plain-text outcomes), `dedupe_hash` falls back to `compute_dedupe_hash(normalized_summary)` so W5-4 plain-text deduplication continues working unchanged.
- **`state_diff_json` schema:**
  ```json
  {
    "schemaVersion": 1,
    "hasChanges": true,
    "changed": {"<dot.path>": {"before": "<old>", "after": "<new>"}},
    "added": {"<dot.path>": "<value>"},
    "removed": {"<dot.path>": "<value>"}
  }
  ```
  - Bounded traversal depth (`<= 8`) and bounded entry count (`<= 64` per bucket) to prevent unbounded JSON growth.
  - When `semantic_state is None`, `state_diff_json` is `None`. When `previous_state is None` and `semantic_state` is non-empty, `added` lists the initial top-level/leaf paths (`hasChanges: true`).

#### 2.3 Declarative Trigger Conditions (`trigger_conditions.py`, stdlib-only)
- **Zero `eval` / `exec`:** Pure AST validator and evaluator with hard bounds:
  - Max AST depth `<= 5`, max AST nodes `<= 32`.
  - Field paths must match `^[a-zA-Z0-9_]+(\.[a-zA-Z0-9_]+)*$`.
- **Supported AST nodes:**
  - Combinators: `{"all": [<node>, ...]}`, `{"any": [<node>, ...]}`, `{"not": <node>}` (`all` and `any` require non-empty lists; `not` requires a single node dict).
  - Leaf predicate: `{"op": "<op>", "field": "<dot.path>", "value"?: <operand>}`:
    - Supported `op` values: `eq`, `neq`, `gt`, `gte`, `lt`, `lte`, `contains`, `in`, `exists`, `changed`.
    - `exists` and `changed` do not require `value` (optional `value` rejected if extraneous or validated cleanly per schema); all other ops require `"value"` (`in` requires a list/sequence; `gt`/`gte`/`lt`/`lte` require non-bool `int | float`; `contains` supports `str` in `str` or element in `list`).
- **Fail-closed semantics (`H1`):**
  - Validation time (`POST /v1/schedules`, `PATCH /v1/schedules/{id}`): malformed syntax, unknown `op`, invalid `field`, missing operand, or depth/node overflow fails closed with **`422 validation_failed`**.
  - Evaluation time: invalid AST or missing/incompatible field values (e.g., missing numeric field for `gt`) fail closed with `matched = False` (never raising into a false-positive alert). `changed` checks whether the resolved value at `field` differs between `previous_state` and `current_state` (including appeared/removed; `False` when `previous_state is None` unless field was newly populated vs empty, wait: on initial baseline when `previous_state is None`, `changed` evaluates `False` so only subsequent state transitions trigger, OR if `previous_state` exists and `prev_val != curr_val` it evaluates `True`).
  - When `condition_json` is set and evaluates to `matched = False` on a run, no `WakeInboxItem`, push, or digest item is emitted (`status = "unchanged_suppressed"`, updating `last_state_json` for future `changed` comparisons).

#### 2.4 `POST /v1/schedules/{id}/dry-run` (`dry_run_use_case.py`)
- **Auth & Isolation:** Firebase owner auth (`404 not_found` for unknown or other-owner `id`).
- **Request (`DryRunRequest`, optional body defaulting to `{schemaVersion: 1}`):**
  - `{schemaVersion: 1, candidateState?: dict[str, Any] | None = None}`
  - `candidateState` is strictly an explicit owner-supplied simulation payload for previewing `conditionJson` and `stateDiff` against `lastStateJson`. When omitted, the use case invokes the real `R0/R1` read-only runner (`dry_run=True`, `unattended=True`), strictly blocking `R2` mutations and `R3` steps (`S5`, `H1`).
- **Zero-side-effect invariant (`S5`):** Dry-run MUST NEVER insert/update rows in `scheduled_jobs`, `schedule_runs`, `wake_inbox_items`, `quiet_digest_batches`, or `quiet_digest_items`, MUST NEVER dispatch push notifications, and MUST NEVER execute `R3`.
- **Response `200 OK` (`ScheduleDryRunResponse`):**
  ```json
  {
    "schemaVersion": 1,
    "jobId": "<uuid>",
    "status": "succeeded",
    "semanticState": {"...": "..."},
    "stateDiff": {"schemaVersion": 1, "hasChanges": true, "changed": {}, "added": {}, "removed": {}},
    "dedupeHash": "<64-hex-or-null>",
    "conditionMatched": true,
    "suppressed": false,
    "suppressionReason": null,
    "wouldNotify": true,
    "tokensUsed": 0,
    "outcomeSummary": "...",
    "errorCode": null,
    "errorDetail": null
  }
  ```

#### 2.5 Quiet-Hours Morning Digest (`morning_digest_ready`, `S1`) & Daily Token Budget
- **Notifications `S1` extension (`modules/notifications/domain/entities.py`):**
  - `PushNotificationType.MORNING_DIGEST_READY = "morning_digest_ready"`
  - `PushCategoryKey.MORNING_DIGEST = "morning_digest"`
  - **Strict `S1` payload:** `{type: "morning_digest_ready", eventId: "<batch_uuid>", categoryKey: "morning_digest"}` (optional `petId` only if safely validated; **ZERO** item counts, **ZERO** job names, **ZERO** summaries/diffs/secrets).
- **Quiet-hours accumulation & `07:00` local flush (`briefing_digest.py`, `quiet_hours_digest.py`):**
  - During local quiet hours (default `22:00–07:00` in job's `ZoneInfo`, or `payloadJson.quietHours`), non-urgent `succeeded` runs persist `WakeInboxItem` AND atomically enqueue a `quiet_digest_items` entry into the owner's `pending` `quiet_digest_batches` row keyed by `(owner_id, window_key)`, with `flush_after_utc` computed DST-safely for the end of the active quiet-hours window (e.g., `07:00` local).
  - Urgent `awaiting_r3_checkpoint` runs retain W5-4 behavior (`WakeInboxItem` persisted, push suppressed during quiet hours, zero non-urgent digest mixing).
  - On scheduler ticks where `now >= flush_after_utc`, `quiet_hours_digest.py` atomically claims due `pending` batches in PostgreSQL (`FOR UPDATE SKIP LOCKED`), marks each batch `dispatched` (`dispatched_at = now`, `push_event_id = batch.id`), and dispatches **exactly 1** `morning_digest_ready` S1 push per `(owner_id, window_key)` (marking empty batches `skipped` with 0 pushes).
- **`GET /v1/schedules/digest` (`200 OK`, authenticated HTTPS):**
  - Declared before `/{schedule_id}` routes so `"digest"` never collides with UUID path params.
  - Returns `{schemaVersion: 1, batches: [...], totalItems: int}` containing pending and recently dispatched owner digest batches and their `QuietDigestItem` summaries (`id`, `jobId`, `jobName`, `runId`, `wakeInboxId`, `categoryKey`, `summaryLine`, `createdAt`, `batchStatus`, `flushAfterUtc`) for post-open display (`S1`).
- **Daily Token Budget (`daily_token_budget` & `tokens_used`):**
  - Each run records `tokens_used >= 0` from LLM usage / runner outcome.
  - When `job.daily_token_budget is not None`, rolling 24-hour `SUM(schedule_runs.tokens_used)` for `job.id` is checked before invoking the runner:
    - Background tick: if `used_24h >= daily_token_budget`, skip LLM execution and record a `failed` run with `error_code = "schedule_token_budget_exceeded"` and `tokens_used = 0` without incrementing `consecutive_failures`.
    - Manual `POST /v1/schedules/{id}/run-now`: fail closed with **`429 schedule_token_budget_exceeded`** before invoking the runner.

---

### 3. Mobile Contracts (`mobile/lib/features/schedules/`, `voice/`, `notifications/`, `home/`)

- **Domain & Data (`mobile/lib/features/schedules/`):**
  - Backward-compatible optional fields on `ScheduleItem` / `ScheduleItemModel` (`lastStateJson`, `conditionJson`, `dailyTokenBudget`) and `ScheduleRun` / `ScheduleRunModel` (`stateDiffJson`, `tokensUsed` defaulting to `0` when omitted).
  - Extend `ScheduleRepository` and `ScheduleRemoteDataSource` with `updateSchedule(...)` (`PATCH /v1/schedules/{id}`) and `dryRunSchedule(...)` (`POST /v1/schedules/{id}/dry-run` -> `ScheduleDryRunResult`), plus `getMorningDigest()` (`GET /v1/schedules/digest`) if surfaced on schedules/home.
- **Visual Schedule Studio UI (`<= 250` LOC per file):**
  - `schedule_editor_sheet.dart`: visual create/edit bottom sheet supporting kind, goal, cadence, quiet hours, trigger condition AST, `maxSteps` (`1..15`), and `dailyTokenBudget`.
  - `schedule_cadence_picker.dart`: enforces `>= 15` minutes (`S5`) and configures local quiet-hours window.
  - `schedule_diff_card.dart`: renders Before -> After delta (`changed`, `added`, `removed`).
  - `schedule_stats_strip.dart`: shows run count, token usage vs `dailyTokenBudget`, and circuit-breaker state.
- **`ScheduleRunsSheet` -> `R3` / `DraftWorkspace` & Dry-Run:**
  - `ScheduleRunsSheet` adds a **"Dry-Run"** button and, for `awaitingR3Checkpoint` runs with `autonomousJobId != null`, a **"Review R3 / Draft"** button.
  - Layer boundary (`mobile/AGENTS.md` §1): `features/schedules/presentation/` NEVER imports `HomeController`, `HomeActionsService`, or `data/`. `SchedulesPage` returns the selected `autonomousJobId` via `nav.back(result: ...)` (or a binding-wired callback) so Home switches to `HomeTab.chat` and invokes `fetchAndActivateJob(autonomousJobId)` + `resumeActiveJob(...)`, opening `HomeActionApprovalSheet` / `DraftWorkspace`.
- **Voice WebSocket `schedule_proposal` (`+0` Baseline Growth):**
  - Extract `VoiceWsFrameParser` (`mobile/lib/features/voice/data/mapper/voice_ws_frame_parser.dart`) out of `VoiceWebSocketDataSourceImpl._handleIncoming`, shrinking `_handleIncoming` below `75` LOC and `12` CC (`+0` baseline growth; shrink/remove its entry in `code_budget_baseline.json`).
  - Strip `'type'` from decoded WS map before passing to `ScheduleProposalEventMapper.parse(...)`.
  - Add `VoiceWsScheduleProposal` to `VoiceWebSocketEvent` and forward in `HomeVoiceWsTurnHandler` to `offerScheduleProposalToHome(proposal)` -> `ScheduleProposalCard` (`D6` confirm-only, never auto-creating a schedule).
- **Notifications `morning_digest_ready` (`S1`) & Locales Sync:**
  - Add `PushNotificationType.morningDigestReady` (`'morning_digest_ready'`) and `PushCategoryKey.morningDigest` (`'morning_digest'`) in `push_notification_payload.dart`.
  - Update exhaustive switches in `push_messaging_data_source.dart`, `home_notifications_service.dart`, and `home_remote_chat_helper.dart` (`dispatchPushDeepLink` switches to `HomeTab.chat` and refreshes wake inbox / digest).
  - Keep all new locale keys synced 1:1 across `vi_VN.json`, `en_US.json`, and `locales.g.dart`.

## Honest Limitations (`Rule H6 / H8`)

1. Live FCM/APNs delivery of `morning_digest_ready` at `07:00` local on physical Android/iOS lock screens and real LLM structured-output adherence for semantic state extraction require physical device / live model validation beyond host and PostgreSQL CI suites (`H8`).
2. `POST /v1/schedules/{id}/dry-run` verifies `conditionJson` and `stateDiff` against `lastStateJson` using either real `R0/R1` read-only execution or explicit owner-supplied `candidateState` simulation input; it never fabricates live host state (`H1`, `H2`).

## Consequences

- `backend/` advances Alembic single linear head from `0028` to `0029` with semantic state/diff/budget columns on `scheduled_jobs` and `schedule_runs` plus durable `quiet_digest_batches` and `quiet_digest_items` tables, zero changes to `pyproject.toml`, `workflows.py`, or `orchestrator.py`.
- `mobile/` adds the Visual Schedule Studio, `ScheduleRunsSheet` -> `R3` review routing, `morning_digest_ready` S1 handling, and Voice WS `schedule_proposal` parsing while shrinking `VoiceWebSocketDataSourceImpl._handleIncoming` within budget and keeping `pubspec.yaml` / `pubspec.lock` unchanged.
- `desktop/`, `desktop/packages/xuna_xtp/`, and `firmware/` remain at `0` diff.
