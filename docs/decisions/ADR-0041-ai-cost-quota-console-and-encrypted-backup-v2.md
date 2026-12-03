# ADR-0041 — AI Cost/Quota Console & Encrypted Brain Backup/Restore v2 (`W7-7`, `CLD-20`)

- **Date:** 2026-12-03
- **Status:** Approved (`W7-D9`, `H1–H10`, `S2`, `S5`, `S8`, `S12–S16`, `D23`, `ADR-0008`, 2026-12-02); Stage 0 Contract Locked for Phase `W7-7`
- **Extends:** [ADR-0008](ADR-0008-cloud-brain-authority-and-identity.md), [ADR-0009](ADR-0009-cloud-platform-sequencing-and-privacy.md), [ADR-0031](ADR-0031-zero-knowledge-e2ee-relay-and-embodied-desk-loop.md), [ADR-0033](ADR-0033-local-llm-private-mode-eval-and-bootstrap.md), [ADR-0034b](ADR-0034b-local-markdown-vault-two-way-sync.md), [ADR-0035](ADR-0035-zero-trust-desktop-mcp-client-and-safe-skills.md)
- **Related rules:** [XUNA_HONEST_CODE_RULES.md](../architecture/XUNA_HONEST_CODE_RULES.md) (`H1–H10`), [XUNA_CODE_STANDARDS.md](../architecture/XUNA_CODE_STANDARDS.md), [XUNA_SECURITY_AND_TEAMWORK_RULES.md](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) (`S2`, `S5`, `S8`, `S12–S16`, `T1–T6`), [XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](../roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md)

---

## 1. Context

Phase `W7-7` concludes the Wave 7 software roadmap with two capabilities built directly onto existing backend, desktop, and mobile modules without adding third-party dependencies or touching firmware/XTP protocols:

1. **AI Cost, Token, Latency & Quota Console:** Owners need transparent, content-free accounting of AI usage (tokens, latency, and honest cost estimates) across models and channels (`app_chat`, `app_voice`, `telegram`, `desk_voice`, `scheduler`, `watcher`, `subagent`, `meeting`, `knowledge`, `other`), plus configurable UTC daily token/cost caps with deterministic auto-downgrade or fail-closed `429 daily_quota_exceeded` enforcement while preserving `S16` Private Local-Only supremacy.
2. **Encrypted Brain Backup/Restore v2 (`xuna.backup.v2`, `CLD-20`):** Extends the existing `modules/backups/` storage and endpoints backward-compatibly so clients can back up `PetId`/`BrainId`/`LifeSnapshot` together with an optional Desktop bundle (`xuna.desktop.bundle.v1`: `~/XunaVault/` notes, `Capabilities`, `Recipes`, and caller-supplied `Schedules` digest) encrypted client-side with AES-256-GCM (`pbkdf2_hkdf_sha256_v1`) so the backend remains content-blind (`S8`), preserves `ADR-0008` `DeviceId` rebinding and `manifestBrainId` vs `activeBrainId` semantics across `forgetAll`, and refuses all local secret files (`S2`, `S12`, `S13`, `S14`).

---

## 2. Scope & Zero-Diff Boundaries (`W7-7`)

- **Database migration:** Linear Alembic revision `0036_ai_usage_ledger_and_backup_v2.py` (`down_revision = "0035"`), creating `ai_usage_ledger` and `ai_quota_policies` and extending `backup_manifests` backward-compatibly with a clean `downgrade()` back to `0035`.
- **Zero new dependencies:** `backend/pyproject.toml`, `desktop/pubspec.*`, `desktop/packages/xuna_xtp/pubspec.*`, `mobile/pubspec.*`, and `firmware/platformio.ini` stay at `0` diff.
- **Zero-diff protected paths:**
  - `firmware/` (entire submodule): `0` diff.
  - `desktop/packages/xuna_xtp/` & `docs/architecture/XUNA_XTP_V1_CONTRACT.md` & `xtp/` fixtures (`11/11` SHA-256 parity): `0` diff.
  - `backend/src/xuna_backend/modules/actions/application/workflows.py`, `orchestrator.py`, and `modules/backups/api/routes.py`: `0` diff.
  - All 5 `code_budget_baseline.json` files: `+0` baseline growth; all new/refactored units strictly within `XUNA_CODE_STANDARDS.md` (`<= 450` LOC file, `<= 250` LOC Flutter UI file, `<= 350` LOC class, `<= 75` LOC function, `<= 12` McCabe CC).

---

## 3. Contract Decisions

### 3.1 Database Schema (`0036_ai_usage_ledger_and_backup_v2.py`)

1. **`ai_usage_ledger` (content-free metering, `D23`):**
   - `usage_id` (`UUID` PK), `owner_id` (`UUID` FK `owners.owner_id` `CASCADE`), `pet_id` (`varchar(32)` nullable), `channel` (`varchar(32)` in `('app_chat', 'app_voice', 'telegram', 'desk_voice', 'scheduler', 'watcher', 'subagent', 'meeting', 'knowledge', 'other')`), `source_id` (`varchar(64)` nullable), `provider` (`varchar(64)`), `model` (`varchar(128)`), `capability` (`varchar(32)` in `('text', 'vision', 'speech_recognition', 'speech_synthesis', 'embedding')`), `input_tokens` (`integer >= 0`), `output_tokens` (`integer >= 0`), `latency_ms` (`integer >= 0`), `estimated_cost_microusd` (`bigint >= 0`), `cost_known` (`boolean`, `server_default=false`), `downgraded_from_model` (`varchar(128)` nullable), `created_at` (`timestamptz`).
   - Indexes: `ix_ai_usage_ledger_owner_created` `(owner_id, created_at)`, `ix_ai_usage_ledger_owner_model_created` `(owner_id, model, created_at)`, `ix_ai_usage_ledger_owner_channel_created` `(owner_id, channel, created_at)`.
   - NEVER stores prompt text, reply text, tool arguments, vault notes, or transcripts.

2. **`ai_quota_policies`:**
   - `owner_id` (`UUID` PK, FK `owners.owner_id` `CASCADE`), `daily_token_limit` (`integer`, `NULL` or `1000..100000000`), `daily_cost_microusd_limit` (`bigint`, `NULL` or `>= 1000`), `auto_downgrade_enabled` (`boolean`, `server_default=true`), `prefer_local_llm_on_cap` (`boolean`, `server_default=true`), `downgrade_model` (`varchar(128)` nullable), `updated_at` (`timestamptz`).

3. **`backup_manifests` backward-compatible extensions (`CLD-20`):**
   - Preserves all existing v1 columns untouched; adds `format_version` (`varchar(32)`, default `'xuna.backup.v1'`), `ciphertext_sha256` (`varchar(64)` nullable), `bundle_summary_json` (`JSONB` nullable), and `client_encrypted` (`boolean`, default `false`).
   - Enforces `ck_backup_manifests_format_version` (`IN ('xuna.backup.v1', 'xuna.backup.v2')`), `ck_backup_manifests_schema_version` (`IN (1, 2)`), and `ck_backup_manifests_v2_integrity`:
     - v1: `schema_version = 1 AND format_version = 'xuna.backup.v1' AND client_encrypted = false`
     - v2: `schema_version = 2 AND format_version = 'xuna.backup.v2' AND client_encrypted = true AND ciphertext_sha256 IS NOT NULL AND char_length(ciphertext_sha256) = 64`.
   - `downgrade()` removes `schema_version = 2` rows before dropping v2 constraints/columns and `ai_quota_policies` / `ai_usage_ledger`, keeping `0036 -> 0035 -> 0036` round-trip clean.

### 3.2 Honest Cost Estimation, Attribution, Quota Routing & Metering (`H1–H6`, `S5`, `S16`)

1. **Honest Cost Estimation (`H2`, `H6`):**
   - Rates are configured solely via `XUNA_MODEL_PRICING_JSON`.
   - Local/echo adapters (`local_llm`, `echo`, `piper`) report `estimated_cost_microusd = 0, cost_known = True`.
   - Models matching configured pricing entries compute exact integer micro-USD with `cost_known = True`.
   - Unconfigured or unknown models report `estimated_cost_microusd = 0, cost_known = False` — vendor prices are never fabricated.
2. **Attribution & Short-Lived Sessions (`S5`):**
   - Framework-free `contextvars.ContextVar[UsageAttribution | None]` binds `(owner_id, pet_id, channel, source_id, capability, private_local_only)` at channel entrypoints while keeping `TextGenerator.stream(ChatRequest)` unchanged.
   - `UsageLedgerService` opens short-lived sessions from `session_factory()` before streaming (UTC day `[00:00:00Z .. now]` quota check) and after streaming (ledger insert), never holding open DB transactions across LLM streams or sharing `AsyncSession` across concurrent subagents.
   - Mid-stream cancellation/error wraps iteration in `try ... finally:` to persist elapsed `latency_ms` with `input_tokens = 0, output_tokens = 0` (`cost_known = False`, or `(0, True)` for local/echo) and always re-raises (`H4`).
3. **Routing Chain & `S16` Local-Only Supremacy:**
   - **Rule 1 (`S16`):** When `private_local_only == True`, route strictly to `LocalLlmProvider` (`local_llm_unavailable` if absent) and NEVER fall back to cloud providers.
   - **Rule 2:** Within UTC daily limits -> normally selected generator (`downgraded_from_model = None`).
   - **Rule 3:** Quota hit & `auto_downgrade_enabled == False` -> fail closed `DailyQuotaExceededError("daily_quota_exceeded")` (`429`).
   - **Rule 4:** Quota hit & `auto_downgrade_enabled == True`:
     1. If `prefer_local_llm_on_cap == True` and `await local_llm_provider.probe()` is available -> route to `local_llm_provider` with `downgraded_from_model = intended_model` and `AuditAction.AI_QUOTA_DOWNGRADED`.
     2. Else if a validated cheaper `downgrade_model` / distinct configured fallback model is available -> route there with `downgraded_from_model = intended_model` and `AuditAction.AI_QUOTA_DOWNGRADED`.
     3. Else -> fail closed `429 daily_quota_exceeded` (never route back to the exceeded primary model).
   - Scheduled/watcher runs stopped by `daily_quota_exceeded` do NOT increment `consecutive_failures` (`S5` circuit-breaker honesty).
4. **Non-Text Capabilities:** `vision_text_generator` uses `MeteredTextGenerator(capability="vision")`; `SpeechRecognizer`, `SpeechSynthesizer`, and `Embedder` use thin wrappers recording latency and `cost_known = False` (or `(0, True)` for `piper`/`echo`) honestly without modifying vendor adapters.

### 3.3 Client-Side Encrypted Backup v2 (`xuna.backup.v2`) & `xuna.desktop.bundle.v1` (`S8`, `ADR-0008`)

1. **Client-Side Envelope & Key Derivation (`pbkdf2_hkdf_sha256_v1`):**
   - Plaintext UTF-8 JSON (`xuna.backup.v2`, `schemaVersion: 2`, max `20_971_504` B = `20 MiB - 16 B` tag) carries `identity`, `lifeSnapshot`, optional `desktopBundle` (`xuna.desktop.bundle.v1`), and `digests`; `payloadSha256 = lowercase_hex(SHA-256(plaintextUtf8Bytes))`.
   - Single canonical KDF mode `pbkdf2_hkdf_sha256_v1` (`passphrase >= 8` UTF-8 chars, `16`-byte CSPRNG `salt16`, `PBKDF2-HMAC-SHA256` `100_000` iterations in `Isolate.run` on UI paths -> `HKDF-SHA256` with `hkdfSalt = SHA-256(utf8(petId.lower()) || salt16)` and `hkdfInfo = b"xuna.backup.v2\x00" + utf8(manifestBrainId.lower()) + b"|" + utf8(str(snapshotGeneration))`).
   - AES-256-GCM with `12`-byte CSPRNG `nonce`, `aad = utf8("xuna.backup.v2|" + petId.lower() + "|" + manifestBrainId.lower() + "|" + str(snapshotGeneration) + "|" + payloadSha256)`, and `ciphertextSha256 = lowercase_hex(SHA-256(ciphertext || tag16))`.
2. **Content-Blind Backend (`S8`) & `ADR-0008` Restore Semantics:**
   - Backend validates `EncryptedDataV2Schema` (`nonce` 12 B, `tag` 16 B, `saltB64` 16 B, `iterations == 100000`, `1 <= len(ciphertext) + 16 <= 20_971_520`) and verifies `SHA-256(ciphertext || tag) == ciphertextSha256` (`422 ciphertext_sha256_mismatch` / `422 corrupt_backup`); backend NEVER holds client passphrases or decrypts v2 ciphertext.
   - `POST /v1/pets/{petId}/backups/{backupId}/restore-v2`:
     - Optional `deviceProof` (`ProofPurpose.BIND`, `snapshotGeneration = manifest.snapshot_generation`) triggers `identity_repo.rebind_device(...)`, preserving `PetId` and `BrainId` and binding the new `DeviceId`.
     - Returns both `manifestBrainId` (`str(manifest.brain_id)`, required by client for HKDF/AAD decryption even after `forgetAll` rotated `activeBrainId`) and `activeBrainId` (`str(pet.active_brain_id)`), plus active `deletion_tombstones` (`tombstones`, `tombstonesApplied`).
     - Client strips ALL `memories` from `lifeSnapshot` when any tombstone has `itemType IN ("memory", "candidate") AND itemId == "*"` (master `forgetAll` tombstone), or filters matching `context`/`action`/`candidateId` entries.
   - Existing v1 `restore_backup` remains untouched and fails closed (`422 corrupt_backup`) if called on a v2 manifest (`H1`).
3. **Desktop Bundle (`xuna.desktop.bundle.v1`) & Secret Exclusion (`S2`, `S12`, `S13`, `S14`):**
   - `VaultBackupBundler` enforces `hardDeniedPathReason`, `isSecretFileName`, symlink-escape checks, and explicit exclusion of `*.token`, `mcp-servers*.json`, `.env*`, `ha-bridge.token`, `safety-gate.*`, `host-state.json`, `desk-voice-credentials*`, `agent.lock`, and dotfiles/dotdirs BEFORE reading any byte.
   - Missing or disabled `~/XunaVault/` produces zero fabricated files (`H2`); `Schedules` come strictly from caller-supplied PG state or `[]` offline.
   - Restore creates `*.conflict-<ts>.md` on concurrent edits and never overwrites `host-policy.json` or secret files.

### 3.4 REST API Contracts, Audit & Error Codes

- **Cognition Usage & Quota (`modules/cognition/api/usage_routes.py`):**
  - `GET /v1/cognition/usage?days=7` (`1..30`) -> `UsageSummaryResponse`
  - `GET /v1/cognition/quota` -> `QuotaPolicyResponse`
  - `PUT /v1/cognition/quota` (`Idempotency-Key`, `UpdateQuotaPolicyRequest`, validates `downgradeModel` against configured allowed models else `422 validation_failed`, records `AuditAction.AI_QUOTA_POLICY_UPDATED`) -> `QuotaPolicyResponse`
- **Backup v2 (`modules/backups/api/backup_v2_routes.py`):**
  - `POST /v1/pets/{pet_id}/backups/v2` (`Idempotency-Key`, `schemaVersion: 2`) -> `201 BackupManifestV2Response`
  - `GET /v1/pets/{pet_id}/backups/v2` -> `ListBackupsV2Response` (v1 + v2 manifests)
  - `POST /v1/pets/{pet_id}/backups/{backup_id}/restore-v2` (`Idempotency-Key`, `schemaVersion: 2`) -> `200 RestoreBackupV2Response`
- **Problem codes:** `429 daily_quota_exceeded`, `422 invalid_input`, `422 validation_failed`, `422 ciphertext_sha256_mismatch`, `422 corrupt_backup`, `404 not_found`, `409 challenge_invalid`, `403 invalid_signature`, `422 invalid_public_key`.

---

## 4. Consequences

- **Full Cost Transparency & Guardrails:** Every AI call across text, vision, voice, schedules, watchers, subagents, meetings, and channels is metered without retaining user content, with honest `cost_known` reporting and fail-closed/downgrade quota enforcement.
- **Zero-Knowledge Multi-Surface Backup:** Owners gain client-encrypted backup and cross-device/replacement-hardware restore covering both pet brain state and Desktop Vault/Capabilities/Schedules while preserving `ADR-0008` authority and `S8` backend blindness.
- **Software Wave 7 Seal Readiness:** Zero new third-party dependencies and zero firmware/XTP churn keep the Wave 7 software seal clean ahead of the independent `W7-8` hardware branch.
