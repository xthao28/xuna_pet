# ADR-0049: Dots-Style Rolling 5h/7d Token Budget, Stuck-Loop Detector, Sustained-Activity Cooldown & Expanded Step Safety Fuses (`W9-0`)

- **Date:** 2026-12-04
- **Status:** **Approved** (owner-approved 2026-12-04 in [Wave 9 Plan](../roadmap/XUNA_WAVE9_DOTS_PARITY_AND_PROACTIVE_OS_PLAN_2026-12-04.md): `W9-D1`, `W9-D2`, `W9-D3`, `S5`, `S16`, `H1–H10`, `T1–T6`)
- **Amends:** [XUNA Security & Teamwork Rules](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) `S5` (bounded steps per scheduled run `<= 15` → `<= 50` safety fuse), [ADR-0025](ADR-0025-scheduled-jobs-watchers-and-durable-workflows.md), [ADR-0041](ADR-0041-ai-cost-quota-console-and-encrypted-backup-v2.md), [ADR-0046](ADR-0046-omnichannel-messaging-v2-and-cross-os-autonomous-workflows.md)
- **Extends:** [ADR-0033](ADR-0033-local-llm-private-mode-eval-and-bootstrap.md), [ADR-0042](ADR-0042-desktop-owner-session-quick-bar-and-local-r2-hud.md)
- **Database Migration:** Linear Alembic `0039_rolling_quota_cooldown_and_step_fuses.py` (`0038 -> 0039 (head)`)
- **ADR Numbering Note:** `ADR-0048` is explicitly reserved for Wave 8 real-Mac seal (`W8-6`).

---

## 1. Context

`ADR-0041` (`W7-7`) introduced UTC daily token/cost caps and auto-downgrade, while earlier phases placed conservative hard step caps (`MAX_TOOL_ROUNDS = 12`, `MAX_SCHEDULE_STEPS = 15`, `MAX_CROSS_OS_WORKFLOW_STEPS = 15`, `MAX_SESSION_STEPS = 40`, autonomous job `maxSteps <= 100`) to guard against runaway tool loops.

Two operational realities motivated `W9-0`:
1. **Rigid low step caps cut off legitimate multi-step agent tasks** before completion, while **daily UTC resets** do not reflect rolling burst/weekly provider budgets (5-hour rolling window + 7-day rolling window).
2. **Owners running internal or local LLMs** should not be blocked by Cloud/API token quotas (`unmetered_internal_llm`), yet **every provider (including internal/local LLMs)** still needs protection against runaway sustained loops via both a deterministic **Stuck-Loop Detector** and a durable **Sustained-Activity Cooldown**.

---

## 2. Hard Invariants Locked Before Fan-Out (`T2`)

1. **Linear Alembic Migration `0039` (`0038 -> 0039 (head)`) with clean `downgrade()`:**
   - Extend `ai_quota_policies` additively:
     - `rolling_5h_token_limit` (`BigInteger`, nullable, check `IS NULL OR (1000..1000000000)`)
     - `weekly_token_limit` (`BigInteger`, nullable, check `IS NULL OR (1000..10000000000)`)
     - `unmetered_internal_llm` (`Boolean`, NOT NULL, `server_default=true`)
     - `cooldown_enabled` (`Boolean`, NOT NULL, `server_default=true`)
     - `cooldown_window_minutes` (`SmallInteger`, NOT NULL, `server_default=30`, check `5..240`)
     - `cooldown_max_calls` (`SmallInteger`, NOT NULL, `server_default=120`, check `10..2000`)
     - `cooldown_duration_seconds` (`SmallInteger`, NOT NULL, `server_default=180`, check `30..3600`)
   - Create durable PostgreSQL table **`ai_cooldown_states`**:
     - `owner_id` (`UUID` PK FK `owners.owner_id ON DELETE CASCADE`)
     - `resting_until` (`timestamptz` NOT NULL)
     - `reason` (`varchar(64)` NOT NULL, `char_length(reason) >= 1`)
     - `triggered_at` (`timestamptz` NOT NULL)
     - `consecutive_triggers` (`smallint` NOT NULL, `server_default=1`, `>= 1`)
     - `updated_at` (`timestamptz` NOT NULL)
     - Index `ix_ai_cooldown_states_resting_until` (`resting_until`)
     - Zero `InMemory*` production wiring (`S5`).
   - Expand step safety-fuse check constraints:
     - `scheduled_jobs.ck_scheduled_jobs_max_steps`: `max_steps >= 1 AND max_steps <= 50`
     - `cross_os_workflow_runs.ck_cross_os_workflow_runs_step_count`: `step_count >= 1 AND step_count <= 50`
     - `cross_os_workflow_runs.ck_cross_os_workflow_runs_completed_steps`: `completed_steps >= 0 AND completed_steps <= 50`
     - `cross_os_workflow_steps.ck_cross_os_workflow_steps_order`: `step_order >= 0 AND step_order <= 49`
   - `downgrade()` restores `0038` cleanly (clamping `scheduled_jobs.max_steps` and removing `> 15`-step workflow rows before restoring `<= 15`/`<= 14` checks).
2. **Audit Actions (`modules/audit/domain/event.py`):**
   - `AI_COOLDOWN_TRIGGERED = "cognition.cooldown_triggered"`
   - `AI_COOLDOWN_CLEARED = "cognition.cooldown_cleared"`
   - `STUCK_LOOP_ABORTED = "conversation.stuck_loop_aborted"`
3. **Zero New Dependencies & Zero Unrelated Diffs (`H9`, `T3`):**
   - `0` changes to `backend/pyproject.toml`, `mobile/pubspec.*`, `desktop/pubspec.*`, `desktop/packages/xuna_xtp/pubspec.*`, `firmware/platformio.ini`.
   - `firmware/` `0` diff; `desktop/` `0` diff (verified `DesktopChatClient` already parses generic HTTP `429` & RFC 9457); `desktop/packages/xuna_xtp/` `0` diff; `XUNA_XTP_V1_CONTRACT.md` & `13/13` XTP fixtures `0` diff; `workflows.py` `0` diff; `orchestrator.py` `0` diff; `main.py` `<= 450` LOC (`0` diff preferred); `+0` baseline growth across all `code_budget_baseline.json`.

---

## 3. Contract Specifications

### 3.1 Rolling `5h` / `7d` Token Budget & Internal/Local LLM Separation (`W9-D1`, `W9-D2`)

- **Rolling Windows:**
  - `rolling5h`: sums metered Cloud/API `input_tokens + output_tokens` over `[now - 5 hours, now]`. `resetAt = oldest_counted_record.created_at + 5 hours` (UTC ISO-8601), or `null` when zero counted records exist in the window.
  - `weekly`: sums metered Cloud/API `input_tokens + output_tokens` over `[now - 7 days, now]`. `resetAt = oldest_counted_record.created_at + 7 days` (UTC ISO-8601), or `null` when zero counted records exist in the window.
- **Unmetered Internal/Local Providers (`H6` Honest Explicit Config):**
  - Always includes `LOCAL_ZERO_COST_PROVIDERS` (`local_llm`, `echo`, `piper`).
  - Configured via `XUNA_INTERNAL_UNMETERED_PROVIDERS` (comma-separated lowercase names; default `local_llm,echo,piper,openai_compatible_internal`) plus explicit boolean `XUNA_TEXT_PROVIDER_IS_INTERNAL` (default `false`; when `true`, adds `settings.text_provider` to the unmetered set — never inferred blindly from URLs).
  - When `policy.unmetered_internal_llm == true`:
    - Calls routed to an unmetered provider are **still recorded** in `ai_usage_ledger` (transparent telemetry + cooldown activity counting).
    - Their tokens are **excluded** from Cloud/API quota calculations (`rolling5h`, `weekly`, `daily`), and calls targeting an unmetered provider are **not blocked** by Cloud token caps.
    - When `policy.unmetered_internal_llm == false`, all providers count toward Cloud caps (while `S16` `privateLocalOnly` still never leaks to cloud).
- **Enforcement & RFC 9457 `429` Errors (`H4`):**
  - When a Cloud/API call exceeds `rolling_5h_token_limit` or `weekly_token_limit` (or `daily_token_limit`/`daily_cost_microusd_limit`):
    - If `auto_downgrade_enabled == true` and downgrade is allowed: prefer local LLM (`prefer_local_llm_on_cap`, honoring `S16`) or configured fallback `downgrade_model`.
    - Otherwise fail closed with HTTP `429 Too Many Requests` (`application/problem+json`) and `Retry-After` header:
      - Rolling cap hit → `code: "rolling_quota_exceeded"`, additive `retryAfterSeconds`, `resetAt` (UTC ISO-8601).
      - Daily cap hit only → `code: "daily_quota_exceeded"` (100% backward compatible with `ADR-0041`).

### 3.2 Durable Sustained-Activity Cooldown (`W9-D2`, `W9-D3`, `S5`)

- **Universal Coverage:** Evaluates call count in `ai_usage_ledger` across **ALL providers** (Cloud, Internal, and Local LLM — including `privateLocalOnly = true`).
- **Effective Window Baseline:**
  - If `ai_cooldown_states` has `resting_until > now` → immediately fail closed with HTTP `429` `code: "agent_cooldown_active"`, `retryAfterSeconds`, `restingUntil`, and `Retry-After` header.
  - Otherwise, if `policy.cooldown_enabled == true`, count calls with `created_at >= max(now - cooldown_window_minutes, prior_state.resting_until)` (ensuring both natural rest expiry and manual wake-up start a fresh burst cleanly instead of re-triggering on the very next call).
  - If `calls_in_window >= policy.cooldown_max_calls`: upsert `ai_cooldown_states` (`resting_until = now + cooldown_duration_seconds`, `reason = "sustained_activity_limit"`), record `AuditAction.AI_COOLDOWN_TRIGGERED`, and fail closed with `429 agent_cooldown_active`.
- **Owner Manual Wake-Up (`W9-D3`):**
  - Canonical route: `POST /v1/cognition/cooldown/clear` (plus alias `POST /v1/ai/cooldown/clear`).
  - Requires `CurrentOwner` (rejects delegated Desktop `xds_` tokens with `401`) and `Idempotency-Key`.
  - Sets `resting_until = now`, `reason = "owner_cleared"`, `consecutive_triggers = 1`, `updated_at = now` when active, records `AuditAction.AI_COOLDOWN_CLEARED`, and returns `{schemaVersion: 1, cleared: bool, cooldown: AiCooldownStatusSchema}`.
- **Backward-Compatible REST Endpoints:**
  - `GET /v1/cognition/usage` (and alias `GET /v1/ai/usage/summary`): preserves 100% of `ADR-0041` fields; additively includes `rolling5h`, `weekly`, `cooldown`, `unmeteredInternalLlm`, and `quotaStatus.{rolling5hExceeded, weeklyExceeded, cooldownActive}`.
  - `GET /v1/cognition/quota` & `PUT /v1/cognition/quota` (and aliases `/v1/ai/quota`): preserve 100% of `ADR-0041` fields; additively accept/return `rolling5hTokenLimit`, `weeklyTokenLimit`, `unmeteredInternalLlm`, `cooldownEnabled`, `cooldownWindowMinutes`, `cooldownMaxCalls`, `cooldownDurationSeconds`. Omitted additive fields in legacy `PUT` payloads preserve existing persisted values.
- **Scheduler Safety (`S5`):** `daily_quota_exceeded`, `rolling_quota_exceeded`, and `agent_cooldown_active` MUST NOT increment `scheduled_jobs.consecutive_failures` or trip the 3-failure circuit breaker.

### 3.3 Expanded Step Safety Fuses & Pure-Domain `StuckLoopDetector` (`W9-D1`)

| Fuse Constant | Module | Previous | `ADR-0049` | Notes |
| --- | --- | ---: | ---: | --- |
| `MAX_TOOL_ROUNDS` | `actions/domain/entities.py` | 12 | **30** | `MAX_CALLS_PER_ROUND = 3` unchanged |
| `TURN_BUDGET_SECONDS` | `actions/domain/entities.py` | 150.0 | **300.0** | Hard wall-clock ceiling |
| `MAX_SCHEDULE_STEPS` | `schedules/domain/entities.py` & PG | 15 | **50** | `DEFAULT_SCHEDULE_STEPS = 10`, `MIN = 1`, `>= 15m`, zero unattended `R3` unchanged |
| `MAX_CROSS_OS_WORKFLOW_STEPS` | `actions/domain/cross_os_workflow.py` & PG | 15 | **50** | DAG `step_order 0..49`, `R3` checkpoint parking & E-Stop unchanged |
| `MAX_SESSION_STEPS` | `actions/application/computer_use.py` | 40 | **100** | Default `12` unchanged |
| `CreateAutonomousJobBody.maxSteps` | `actions/api/job_routes.py` | `1..100` | **`1..250`** | Default `50` unchanged |

- **`StuckLoopDetector` (`modules/conversation/domain/stuck_loop_detector.py`, stdlib-only, `<= 150` LOC, clean `H5`):**
  - Captures canonical `(tool_name, args_sha256, outcome_status, error_code)` per tool step.
  - Default threshold `STUCK_LOOP_REPEAT_THRESHOLD = 3`.
  - Triggers `stuck = True, reason = "stuck_loop_detected"` when:
    1. A non-progress/failing signature `(tool_name, args_sha256, outcome_status, error_code)` repeats `>= 3` consecutive steps, OR
    2. The same `tool_name` fails consecutively `>= 3` times with the same non-empty `error_code` even if arguments vary slightly.
  - Genuine progress (`outcome_status == "ok"`, different tools, or changing error/recovery) resets the streak so legitimate multi-step workflows (e.g., repeated successful stepping actions) are NOT falsely aborted.
  - Wired into `chat_turn.py` (immediately stops tool rounds, transitions to honest tool-free summary / reports `stuck_loop_detected` `H1`/`H4`) and `job_loop_driver.py` (terminates job cleanly with `stop_reason = "stuck_loop_detected"` rather than burning remaining step budget).

---

## 4. Consequences & Verification Plan (`T5`, `H8`)

- **Tier 1 `Phase Gate`:** Sequential static checks, Alembic round-trip (`0039 -> 0038 -> 0039 (head)`), architecture/budget/H5 guards, and full targeted tests on `backend/` (`cognition`, `schedules`, `conversation`, touched `actions`) and `mobile/` (`cognition_usage`, `locales_sync`, hub wiring), plus cross-repo `check_code_health.py --check`.
- **Unverified (`H8`):** Real live LLM runs, real Android/iOS UI interaction, and `W8-6` macOS Xcode suite remain explicitly outside this Phase's automated verification and will be reported honestly in `PROCESS.md`.
