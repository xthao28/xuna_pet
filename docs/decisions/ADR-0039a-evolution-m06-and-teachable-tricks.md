# ADR-0039a — Evolution `M06` & Teachable Tricks (`L-D3`) (`W7-6a`)

- **Date:** 2026-12-03
- **Status:** Approved (`W7-D9`, `D6`, `H1–H10`, `S1–S17`, `L-D3`, `ADR-0008`, 2026-12-02); Contract Locked for Phase `W7-6a`
- **Extends:** [ADR-0008](ADR-0008-cloud-brain-authority-and-identity.md), [ADR-0009](ADR-0009-cloud-platform-sequencing-and-privacy.md), [ADR-0010](ADR-0010-device-direct-websocket-transport.md), [ADR-0031](ADR-0031-zero-knowledge-e2ee-relay-and-embodied-desk-loop.md), [ADR-0034a](ADR-0034a-temporal-memory-and-nightly-consolidation.md), [ADR-0034b](ADR-0034b-local-markdown-vault-two-way-sync.md)
- **Related rules:** [XUNA_HONEST_CODE_RULES.md](../architecture/XUNA_HONEST_CODE_RULES.md) (`H1–H10`), [XUNA_CODE_STANDARDS.md](../architecture/XUNA_CODE_STANDARDS.md), [XUNA_SECURITY_AND_TEAMWORK_RULES.md](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) (`S1–S17`, `T1–T6`), [XUNA_DIGITAL_LIFE_SPEC.md](../product/XUNA_DIGITAL_LIFE_SPEC.md) (§10.4), [XUNA_LEARNING_COMPETITIVE_UPGRADE.md](../architecture/XUNA_LEARNING_COMPETITIVE_UPGRADE.md) (§5 Phase 3), [XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](../roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md)

---

## 1. Context

Phase `W7-6a` cleanly separates Digital Life **Evolution (`M06`)** and **Teachable Tricks (`L-D3`)** from the voice/USB-LCD workstream (`W7-6b`/`W7-6c`/`W7-8`, per `W7-D9`):

1. **Firmware (`xuna_core`, pure C++11):** Needs a bounded, hardware-free cue-to-action delta-rule learner and FSRS-inspired integer retention tracker (`TeachableTricks.h`) gated strictly by `ActionId` allowlists (`ActionGate`) and explicit `ownerConfirmed` evidence (`D6`, `L-D3`).
2. **Backend (`modules/memory`):** Needs durable PostgreSQL storage and strict API endpoints for owner-confirmed **evolution milestones** and **teachable tricks**, wired into the read-only `EvolutionJournal.md` Vault projection (`ADR-0034b`) without introducing fake XP counters, level bars, or visual growth stages (`H2`, owner decision 2026-10-27).
3. **Mobile (`features/memory` & `home` Journal tab):** Needs an **Evolution Journal & Teachable Tricks** UI showing real experience causes (`reasonCodes`, `evidenceEventIds`, `clockQuality`), trick practice accuracy/retention, and explicit owner-confirmed teaching/practice/forget flows.

---

## 2. Scope Boundaries (`W7-6a`)

- **Database migration:** Linear Alembic revision `0034_evolution_milestones_and_tricks.py` (`down_revision = "0033"`), creating `evolution_milestones` and `teachable_tricks` with clean `downgrade()` back to `0033`.
- **Dependencies:** `0` new third-party packages (`backend/pyproject.toml`, `mobile/pubspec.yaml`, `mobile/pubspec.lock`, `firmware/platformio.ini` remain at `0` diff).
- **XTP & Desktop (`0` diff):** `docs/architecture/XUNA_XTP_V1_CONTRACT.md`, `desktop/`, `desktop/packages/xuna_xtp/`, and `backend/tests/fixtures/xtp/` remain completely untouched (`0` diff).
- **Protected files (`0` diff):**
  - Backend: `main.py`, `modules/actions/application/workflows.py`, `modules/actions/application/orchestrator.py`, `tests/code_budget_baseline.json`.
  - Firmware: `src/`, `include/`, `lib/xuna_core/include/xuna/persist/SnapshotCodec.h`, `lib/xuna_core/include/xuna/life/LifeCore.h`, `tools/code_budget_baseline.json`.
  - Mobile: `lib/features/home/presentation/binding/home_binding.dart`, `lib/features/home/presentation/controller/home_controller_cloud_knowledge_mixin.dart`, `test/code_budget_baseline.json`.

---

## 3. Contract Decisions

### 3.1 Non-Negotiable Product & Security Invariants (`D6`, `H2`, `ADR-0008`, `U2`)
1. **`D6` Owner-Confirmed Events Only:** Every evolution milestone and every trick creation/practice mutation MUST carry explicit `ownerConfirmed == True` (`422 unconfirmed_event_rejected` on backend; `TrickResult::GateRejected` in `xuna_core`). Silence or unconfirmed LLM output teaches nothing.
2. **`H2` Zero Fake XP / Levels / Visual Growth Stages:**
   - Zero numeric XP counters, zero level/rank/tier/score/points fields, and zero visual growth stages.
   - Domain and schema validators reject forbidden progression tokens matching `(?:^|[\s_.-])(?:xp|exp|level|lvl|rank|tier|score|points?|visual_stage|evolution_stage|stage_unlock)(?:$|[\s_.-])` (case-insensitive) across `reasonCodes`, `milestoneKind`, `title`, `summary`, `cueLabel`, and `actionLabel` (`422 fake_progression_forbidden`).
   - Control characters (`\r`, `\n`, ASCII `< 32` or `127`) are rejected in `title`, `summary`, `cueLabel`, and `actionLabel` (`422 validation_failed`) to block Markdown header injection in `EvolutionJournal.md`.
3. **`ADR-0008` Device Authority:** Cloud stores read/sync projections of owner-confirmed milestones and trick definitions/practice records. Cloud never fabricates device `LifeState`, `Personality`, or `TrickState`. `EvolutionJournal.md` remains `writable_by: "device_projection"` (`409 device_authority_readonly` on local Vault edits).
4. **`U2` Consent & Audit:** All milestone and trick mutations require active `ConsentClass.EXPERIENCE_EVENTS` (`403 consent_required`), `Idempotency-Key` (`run_once`), `schemaVersion: 1`, and append a content-free `AuditEvent` (`EVOLUTION_MILESTONE_RECORDED`, `TEACHABLE_TRICK_CREATED`, `TEACHABLE_TRICK_PRACTICED`, `TEACHABLE_TRICK_FORGOTTEN`).

### 3.2 Database Schema (`0034_evolution_milestones_and_tricks.py`)
1. **`evolution_milestones`:**
   - Keyed by `milestone_id` (UUID PK), FK `owner_id -> owners.owner_id` (`CASCADE`), FK `pet_id -> pets.pet_id` (`CASCADE`), unique `(pet_id, entry_id)`.
   - `milestone_kind` in `('preference_learned', 'routine_formed', 'trick_acquired', 'knowledge_bond', 'memory_consolidated', 'experience_milestone')`.
   - `title` (`varchar(160)`), `summary` (`varchar(500)`), `reason_codes_json` (`JSONB`), `evidence_event_ids_json` (`JSONB`).
   - `clock_quality` in `('synced', 'approximate', 'unknown')`; `source_origin` in `('device_confirmed', 'owner_confirmed', 'cloud_projection')`; DB `CheckConstraint` `owner_confirmed = true` (`D6`), `schema_version = 1`.
   - Indexed on `(pet_id, occurred_at)` and `(owner_id, created_at)`.
2. **`teachable_tricks`:**
   - Keyed by `trick_id` (UUID PK), FK `owner_id -> owners.owner_id` (`CASCADE`), FK `pet_id -> pets.pet_id` (`CASCADE`).
   - `cue_id` (`0..7`), `cue_label` (`varchar(80)`), `action_id` (`0..7`), `action_label` (`varchar(80)`).
   - `status` in `('practicing', 'learned', 'fading', 'forgotten')`, default `'practicing'`.
   - Bounded integer metrics: `total_trials >= 0`, `0 <= positive_trials <= total_trials`, `0 <= recent_mask <= 1023` (10-bit sliding window), `0 <= recent_count <= 10`, `1 <= stability_days <= 3650`, `0 <= readiness_q16 <= 65535`, `0 <= weight_q16 <= 65536`, `schema_version = 1`.
   - Partial unique index `uq_teachable_tricks_active_cue` on `(pet_id, cue_id)` `WHERE status <> 'forgotten'` enforces `<= 1` active trick per cue slot while permitting re-teaching after forgetting.
   - Indexed on `(pet_id, status, updated_at)` and `(owner_id, updated_at)`.

### 3.3 Backend API & `EvolutionJournal.md` Projection
- **Routes (`/v1`, tag `memory`):**
  - `GET /v1/pets/{pet_id}/evolution/milestones`
  - `POST /v1/pets/{pet_id}/evolution/milestones`
  - `GET /v1/pets/{pet_id}/tricks` (`includeForgotten` bool query param, default `false`)
  - `POST /v1/pets/{pet_id}/tricks` (enforces `<= 8` active tricks cap -> `409 trick_limit_reached`, cue slot conflict -> `409 cue_already_in_use`)
  - `POST /v1/pets/{pet_id}/tricks/{trick_id}/practice` (rejects `FORGOTTEN` with `409 invalid_transition`; on first acquisition `prev.learned_at is None and updated.status == TrickStatus.LEARNED`, records deterministic `EvolutionMilestone` `evo_trick_<hex[:24]>` with `TRICK_ACQUIRED`)
  - `DELETE /v1/pets/{pet_id}/tricks/{trick_id}` (idempotent soft-forget setting `status = 'forgotten'`)
- **`EvolutionJournal.md` Projection (`build_vault_projection_specs(..., milestones=(), tricks=())`):**
  - When `milestones=()` and `tricks=()`, rendered Markdown is **100% byte-identical** to `W7-1b`.
  - When non-empty, appends `## Confirmed Evolution Milestones` (`- [<occurred_at_iso> | <clock_quality>] <milestone_kind>: <title> (reasons: ...; evidence: ...)`) and `## Teachable Tricks` (`- <cue_label> -> <action_label> [<status>] (<positive_trials>/<total_trials> rewarded, stability <stability_days>d, readiness <readiness_pct>%)`) with zero XP/level/stage text.

### 3.4 Pure C++11 Firmware Core (`xuna/tricks/TeachableTricks.h`)
- Pure C++11 header under `firmware/lib/xuna_core/include/xuna/tricks/TeachableTricks.h` including ONLY `<cstddef>`, `<cstdint>`, `<xuna/base/Fixed.h>`, `<xuna/life/ActionRegistry.h>`.
- Bounded `8 x 8` `Q16_16` weight matrix (`256` bytes) + `8` `TrickSlot` entries (`cueId` `0..7`, `ActionId` `0..7` / `Idle..Curious` in `ActionRegistry.h`).
- `selectActionForCue` masks strictly against the caller's `allowed[]` list (`ActionGate` invariant) and bounds-checks every candidate action index.
- `recordExplicitTrial` fails closed (`TrickResult::GateRejected`) when `!ownerConfirmed`, updates `Q16_16` weights via bounded delta-rule (`alpha = clamp(1/(2 + cueUpdates), 1/16, 1/2)`), updates 10-bit `recentMask` / `recentCount`, grows integer `stabilityDays` on hits, and transitions `Practicing`/`Fading -> Learned` ONLY when `hit && recentCount >= 5 && accuracyPct >= 80`.
- `onDayElapsed` applies FSRS-inspired integer readiness decay (`65535 - (elapsed * 65535) / (elapsed + 9 * stabilityDays)`) and transitions `Learned -> Fading` below `50%` (`readinessQ16 < 32768`) without deleting trial counters or `learnedEvidenceId`.

### 3.5 Mobile Journal & Trick UI (`features/memory` & `home` Journal Tab)
- Clean Architecture split under `mobile/lib/features/memory/{domain,data,presentation}/`: `EvolutionMilestone` & `TeachableTrick` entities, `EvolutionException` mapping all backend problem codes (`H4`), `EvolutionRepository`, 5 use cases, `Dio` remote data source with `Idempotency-Key` & `15 s` timeouts, `HomeEvolutionService`, and composable widgets (`<= 250` LOC each).
- Wired into `home` via `home_binding_w7_6a_evolution.dart`, `HomeControllerEvolutionMixin` (keeping `home_binding.dart` and `home_controller_cloud_knowledge_mixin.dart` at `0` diff), and unconditional helpers in `home_journal_section_helpers.dart` (keeping `_timeline` complexity and `home_journal_tab.dart` / `home_page.dart` within `code_budget_baseline.json`).

---

## 4. Consequences

- **Genuine Experience-Driven Evolution (`M06` & `L-D3`):** Every milestone and learned trick traces back to owner-confirmed evidence IDs and timestamps, projected honestly to `EvolutionJournal.md` and Mobile without fake XP or levels.
- **Zero Voice / XTP / Desktop Churn:** Keeping `desktop/`, `xuna_xtp/`, `XUNA_XTP_V1_CONTRACT.md`, `SnapshotCodec.h`, and `LifeCore.h` at `0` diff isolates `W7-6a` cleanly ahead of `W7-6b` voice integration.
