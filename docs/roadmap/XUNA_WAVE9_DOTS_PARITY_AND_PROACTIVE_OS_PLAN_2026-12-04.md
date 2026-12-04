# XUNA Wave 9 — Dots-Style Dynamic Rolling Quota, Safety Fuses & Proactive OS Plan (`2026-12-04`)

Status:
- **Phase `W9-0` (`ADR-0049`, Migration `0039`):** **Approved** by owner on **2026-12-04** (`W9-D1`, `W9-D2`, `W9-D3`).
- **Phases `W9-1`, `W9-2`, `W9-3`:** **Proposed** — NOT approved, NOT authorized for implementation until explicit owner sign-off.
- **Note on ADR numbering:** `ADR-0048` remains strictly reserved for Wave 8 real-Mac seal (`W8-6`).

---

## 1. Owner Decisions Approved on 2026-12-04 (`W9-0`)

| Decision ID | Scope | Approved Direction |
| --- | --- | --- |
| **`W9-D1`** | Dynamic Rolling Token Budget, Stuck-Loop Detector & Expanded Step Safety Fuses | Adopt Dots-style rolling **5-hour (`rolling_5h_token_limit`)** and **7-day (`weekly_token_limit`)** Cloud/API token windows alongside existing UTC daily limits; add a pure-domain **`StuckLoopDetector`** (threshold `3` consecutive identical or same-tool/same-error-code failing steps) to abort unproductive loops early in `chat_turn` and `job_loop_driver`; expand step safety fuses (`MAX_TOOL_ROUNDS = 30`, `TURN_BUDGET_SECONDS = 300.0`, `MAX_SCHEDULE_STEPS = 50`, `MAX_CROSS_OS_WORKFLOW_STEPS = 50`, `MAX_SESSION_STEPS = 100`, Autonomous Job `maxSteps` default `50`, range `1..250`) while preserving **100%** of `S5` / `S16` / `R3` / `Hard-Deny` / `E-Stop` invariants. |
| **`W9-D2`** | Internal/Local LLM Separation vs Universal Sustained-Activity Cooldown | Distinguish **Internal/Local LLM** (`local_llm`, `echo`, `piper`, explicitly configured `XUNA_INTERNAL_UNMETERED_PROVIDERS` and `XUNA_TEXT_PROVIDER_IS_INTERNAL=true` — honest `H6`, never guessed) from **Cloud/API** providers: when `unmetered_internal_llm = true` (default), internal/local calls are still recorded in `ai_usage_ledger` for transparent accounting and activity counting, do **not** count against or get blocked by Cloud token caps (`rolling_5h`, `weekly`, `daily`), **but ALWAYS count toward and are gated by Sustained-Activity Cooldown (`ai_cooldown_states`)** across ALL providers (including `privateLocalOnly`). |
| **`W9-D3`** | Durable Cooldown State & Owner Manual Wake-Up | Persist active cooldown state in PostgreSQL `ai_cooldown_states` (Migration `0039`; zero `InMemory*` production state per `S5`), fail closed with RFC 9457 `429 agent_cooldown_active` (`retryAfterSeconds`, `restingUntil`), expose `POST /v1/cognition/cooldown/clear` (and alias `POST /v1/ai/cooldown/clear`) gated by `CurrentOwner` (rejecting delegated `xds_` tokens) + `Idempotency-Key` + `AuditAction.AI_COOLDOWN_CLEARED`, and render rolling 5h/7d progress bars + internal/local badge + "Đánh thức XUNA ngay" banner in Mobile AI Cost Console. |

---

## 2. Phase `W9-0` Scope & Invariants (`Approved`)

- **Normative ADR:** [ADR-0049](../decisions/ADR-0049-dynamic-rolling-quota-cooldown-and-expanded-step-fuses.md)
- **Database Migration:** Linear Alembic `0039_rolling_quota_cooldown_and_step_fuses.py` (`0038 -> 0039 (head)`) with clean `downgrade()` back to `0038`.
- **Hard Guardrails:**
  - `0` new dependencies across all manifests/lockfiles (`H9`).
  - `firmware/` `0` diff; `desktop/` `0` diff (already handles generic HTTP `429` + RFC 9457 in `DesktopChatClient`); `desktop/packages/xuna_xtp/` `0` diff; `XUNA_XTP_V1_CONTRACT.md` & `13/13` XTP fixtures `0` diff.
  - `backend/.../workflows.py` `0` diff; `orchestrator.py` `0` diff; `backend/.../main.py` `<= 450` LOC (`0` diff preferred; all wiring in `modules/*/wiring.py`).
  - Code Budgets strictly enforced (`File <= 450 LOC`, `Flutter UI <= 250 LOC`, `Class <= 350 LOC`, `Func <= 75 LOC`, `CC <= 12`, `+0` growth on every `code_budget_baseline.json`).
  - Targeted `S5` amendment: scheduled-job & cross-OS workflow step ceiling expanded from `<= 15` to `<= 50` safety fuse (`default = 10` preserved); zero unattended `R3` execution, `>= 15m` minimum interval, 3-failure circuit breaker (throttle errors do not increment `consecutive_failures`), durable PostgreSQL state, quiet hours, and deduplication remain 100% intact.

---

## 3. Proposed Future Phases (NOT Approved — Do NOT Implement Yet)

The following phases are captured as **Proposed** backlog items for future owner review after `W9-0` and `W8-6`:

### Phase `W9-1` — Live Activity & Instant Human Takeover (`Proposed`)
- **Status:** `Proposed` (requires separate ADR & owner sign-off).
- **Concept:** Rich real-time execution timeline on Mobile/Desktop showing active multi-step progress, step-level narration, and one-tap pause/steer/takeover handoff without losing context.

### Phase `W9-2` — Proactive `R1` Routine Library (`Proposed`)
- **Status:** `Proposed` (requires separate ADR & owner sign-off).
- **Concept:** Curated, owner-opt-in library of safe read-only (`R1`) recurring routines and semantic watchers (built on `modules/schedules/` and `Morning Digest`) with transparent token budgets and zero unattended `R3` actuation.

### Phase `W9-3` — Custom Rules, Blind Local Autofill & Self-Hosted Headless Host (`Proposed`)
- **Status:** `Proposed` (requires separate ADR & owner sign-off).
- **Concept:** Owner-authored declarative behavioral rules, local-only blind credential/form autofill boundaries (preserving Hard-Deny and zero cloud secret exposure), and an optional self-hosted headless XUNA host runner.
