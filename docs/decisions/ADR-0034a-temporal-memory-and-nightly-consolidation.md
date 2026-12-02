# ADR-0034a — Temporal Memory Validity & Nightly "Dreaming" Consolidation (`W7-1a`)

- **Date:** 2026-12-02
- **Status:** Approved (`W7-D4`, `S1`, `S5`, `D6`, `ADR-0008`, 2026-12-02 via `/grill-me`); Contract Locked for Phase `W7-1a`
- **Extends:** [ADR-0008](ADR-0008-cloud-brain-authority-and-identity.md), [ADR-0009](ADR-0009-cloud-platform-sequencing-and-privacy.md), [ADR-0022](ADR-0022-away-from-desk-push-and-ephemeral-artifacts.md), [ADR-0025](ADR-0025-scheduled-jobs-watchers-and-durable-workflows.md), [ADR-0030](ADR-0030-semantic-watchers-visual-schedule-studio-and-morning-digest.md)
- **Related rules:** [XUNA_HONEST_CODE_RULES.md](../architecture/XUNA_HONEST_CODE_RULES.md) (`H1–H10`), [XUNA_SECURITY_AND_TEAMWORK_RULES.md](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) (`S1`, `S5`, `T1–T6`), [XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](../roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md)

---

## 1. Context

XUNA currently stores both memory candidates and confirmed facts/preferences/knowledge in `memory_candidates` without temporal validity bounds or a supersession link. When an owner's preference, context, or factual situation changes over time (e.g., changing workplace or schedule), older confirmed facts remain active alongside newer facts in LLM prompt context, creating contradictions. Additionally, daytime chat and observations accumulate `awaiting_owner_confirmation` candidates that either interrupt the flow with repeated prompts or pile up unreviewed.

Phase `W7-1a` introduces **Temporal Fact Validity** and **Nightly "Dreaming" Consolidation** while preserving XUNA's core invariants:
- **`D6` (Zero Auto-Commit):** Nightly consolidation may group and analyze candidates, detect temporal updates/conflicts, and stage a morning review batch, but it **never** confirms facts or modifies `memory_candidates.status` / `superseded_by` / `valid_until` without explicit owner approval.
- **`ADR-0008` (Device Authority):** Facts requiring device write-back (`STATED_PREFERENCE`, `KNOWLEDGE`) remain `awaiting_device_commit` after owner approval until committed on the device (`committedGeneration` attested via BLE).

---

## 2. Scope Boundaries (`W7-1a`)

- **Database migration:** Linear Alembic revision `0031_memory_temporal_and_dreaming.py` (`down_revision = "0030"`), with clean `downgrade()` back to `0030`.
- **Dependencies:** `0` new third-party packages (`backend/pyproject.toml`, `mobile/pubspec.yaml`, `mobile/pubspec.lock` unchanged).
- **Submodules touched:** `backend/`, `mobile/`, and root `docs/`.
- **Submodules untouched (`0` diff):** `desktop/`, `desktop/packages/xuna_xtp/`, `firmware/`.
- **Frozen backend agent files (`0` diff):** `workflows.py` and `orchestrator.py`.

---

## 3. Contract Decisions

### 3.1 Temporal Validity & Supersession on `memory_candidates`
1. `memory_candidates` remains the single store for candidates and confirmed memories (`valid_from TIMESTAMPTZ NULL`, `valid_until TIMESTAMPTZ NULL`, `superseded_by UUID NULL` referencing `memory_candidates.candidate_id` with `ON DELETE SET NULL`).
2. Database constraints enforce `valid_until IS NULL OR valid_from IS NULL OR valid_until >= valid_from` (`ck_memory_candidates_valid_window`) and `superseded_by IS NULL OR superseded_by <> candidate_id` (`ck_memory_candidates_not_self_superseded`), supported by indexes `ix_memory_candidates_pet_active_temporal` and `ix_memory_candidates_superseded_by`.
3. A fact is active at timestamp `at` (`is_candidate_active_at(candidate, at)`) iff `status == CONFIRMED`, `superseded_by is None`, `(valid_from is None or valid_from <= at)`, and `(valid_until is None or at < valid_until)`.
4. Conversation turn preparation and Knowledge owner context filter confirmed memories through `is_candidate_active_at(cand, now)` so superseded and expired facts are excluded from LLM prompts.

### 3.2 `D6` Confirm-Only Nightly Batch Staging
1. New durable tables `nightly_consolidation_batches` (unique per `(pet_id, digest_date)`) and `nightly_consolidation_items` (unique per `(batch_id, candidate_id)`) stage daily consolidation proposals (`new_fact`, `temporal_update`, `supersede_conflict`, `dedupe_merge`).
2. Batch generation and the background scheduler tick inspect `awaiting_owner_confirmation` candidates against active `CONFIRMED` memories without mutating `memory_candidates.status`, `superseded_by`, or `valid_until`.
3. Expired batches (`expires_at <= now`) transition unresolved items to `expired` while leaving all `memory_candidates` untouched.

### 3.3 `ADR-0008` Commit-Triggered Supersession & `SELECT ... FOR UPDATE`
1. `POST /v1/pets/{petId}/memory/consolidation-batches/{batchId}/decide` acquires `SELECT ... FOR UPDATE` on `NightlyConsolidationBatchRow` inside the transaction before applying decisions, returning `409 consolidation_batch_already_resolved` on concurrent second decides.
2. Approving items with `committedGeneration is None` moves `FACT`, `STATED_PREFERENCE`, and `KNOWLEDGE` to `awaiting_device_commit` without running supersession.
3. Passing `committedGeneration` directly to `/decide` is permitted **only** for `FACT` (transitioning to `CONFIRMED` and running atomic supersession); passing `committedGeneration` on `/decide` for `STATED_PREFERENCE` or `KNOWLEDGE` fails closed with `409 device_commit_required`. Those types MUST transition via `PATCH /v1/memory-candidates/{id}` (`action="commit"`) with device-attested `committedGeneration`.
4. `SupersessionService.apply_supersession_on_confirm` runs on `PATCH .../commit` and `FACT` one-step `/decide` commit, locking the target and active conflicting `CONFIRMED` candidates of `(pet_id, candidate_type)` in deterministic `candidate_id` order via `SELECT ... FOR UPDATE`, preventing mutual supersession cycles (`409 candidate_supersession_conflict`).

### 3.4 Consent, `S5` Quiet Hours & `S1` Content-Free Push Reuse
1. The nightly scheduler tick (`nightly_consolidation_tick_hook` invoked from `schedules/wiring.py::run_scheduler_tick_once`) enforces per-owner consent: skips pets lacking `U2` (`EXPERIENCE_EVENTS`) and filters out `conversation`-sourced candidates unless `U3` (`CONVERSATION_TEXT`) is active.
2. Batches are inserted idempotently per `(pet_id, digest_date)` (`ON CONFLICT DO NOTHING`), respecting `S5` quiet hours (`22:00–07:00` local). Outside quiet hours when `candidate_count > 0`, an atomic `UPDATE ... WHERE notified_at IS NULL RETURNING batch_id` claim ensures `PushNotificationType.MORNING_DIGEST_READY` (`PushCategoryKey.MORNING_DIGEST`) dispatches at most once using strictly `ALLOWED_PUSH_DATA_KEYS` (`S1` content-free).

### 3.5 `GET /v1/schedules/digest` Decoupling & Error / Audit Contracts
1. `GET /v1/schedules/digest` exposes optional `consolidationBatches` via the `ConsolidationDigestProvider` protocol in `modules/schedules/domain/ports.py` so `modules/schedules` never imports `modules/memory`.
2. Three `AuditAction` entries (`memory.consolidation_generated`, `memory.consolidation_decided`, `memory.candidate_superseded`) record short metadata codes only (zero PII/free text).
3. Mobile defines 5 `AccountExceptionKind` cases (`consolidationBatchNotFound`, `consolidationBatchAlreadyResolved`, `consolidationBatchExpired`, `invalidTemporalWindow`, `deviceCommitRequired`) and 22 symmetric VI/EN locale keys (`memory_*`, `account_error*`).

---

## 4. Consequences

- **Privacy & Authority Preserved:** Zero unattended fact confirmation (`D6`), zero BLE commit bypass (`ADR-0008`), zero PII in push payloads (`S1`) or audit metadata, and strict cross-owner `404` existence hiding.
- **Backward Compatibility:** `GET /v1/memory-candidates` defaults `includeSuperseded=True` and `MorningDigestResponse.consolidationBatches` defaults to `[]`, keeping existing callers compatible.
- **Zero Lockfile / Firmware / Desktop Churn:** Preserves `0` diff on `desktop/`, `xuna_xtp/`, `firmware/`, `pyproject.toml`, and `pubspec.*`.
