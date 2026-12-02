# ADR-0034b — Local Markdown Vault (`~/XunaVault/`) 2-Way Sync (`W7-1b`)

- **Date:** 2026-12-02
- **Status:** Approved (`W7-D3`, `S14`, `D6`, `ADR-0008`, 2026-12-02 via `/grill-me`); Contract Locked for Phase `W7-1b`
- **Extends:** [ADR-0008](ADR-0008-cloud-brain-authority-and-identity.md), [ADR-0009](ADR-0009-cloud-platform-sequencing-and-privacy.md), [ADR-0012](ADR-0012-host-actions.md), [ADR-0018](ADR-0018-power-user-shell-and-direct-fs.md), [ADR-0034a](ADR-0034a-temporal-memory-and-nightly-consolidation.md)
- **Related rules:** [XUNA_HONEST_CODE_RULES.md](../architecture/XUNA_HONEST_CODE_RULES.md) (`H1–H10`), [XUNA_SECURITY_AND_TEAMWORK_RULES.md](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) (`S2`, `S6`, `S14`, `T1–T6`), [XUNA_XTP_V1_CONTRACT.md](../architecture/XUNA_XTP_V1_CONTRACT.md), [XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](../roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md)

---

## 1. Context

Owners want XUNA's memory, project notes, meeting summaries, research briefs, and Evolution Journal to live in a transparent, human-editable local Markdown folder (`~/XunaVault/` by default, editable directly with any text editor or Markdown knowledge app) while staying synchronized with the Cloud Brain PostgreSQL projection so the mobile companion works away from the desk.

Phase `W7-1b` introduces a **Local-first Markdown Vault with controlled, conflict-safe 2-way sync** while preserving XUNA's core invariants:
- **`ADR-0008` (ESP32-S3 Device Authority):** The physical ESP32-S3 device remains the sole authority for `LifeState`, `temperament`/personality, and learned `preferences`. Syncing `EvolutionJournal.md`, `Preferences.md`, or `Profile.md` from `~/XunaVault/` MUST never mutate `LifeState` or auto-commit device personality/preferences.
- **`D6` (Zero Auto-Commit):** Any fact, preference, or knowledge item staged from local Markdown edits MUST enter `memory_candidates` with `source = "vault"` and `status = "awaiting_owner_confirmation"`, requiring explicit owner confirmation on mobile before becoming active memory or device-committed state.
- **`S14` (Local Markdown Vault Boundary & Anti-Injection):** Vault access is strictly confined to the single owner-configured vault root, rejects symlink escapes and Hard-Deny secret paths before any disk I/O, preserves concurrent edits non-destructively via `*.conflict-<ts>.md`, isolates note content inside `<untrusted_vault_note>` delimiters before LLM prompt assembly, and keeps `HostPolicy.vault` strictly local-only.

---

## 2. Scope Boundaries (`W7-1b`)

- **Database migration:** Linear Alembic revision `0032_vault_sync_entries.py` (`down_revision = "0031"`), with clean `downgrade()` back to `0031`.
- **Dependencies:** `0` new third-party packages (`backend/pyproject.toml`, `desktop/pubspec.yaml`, `desktop/pubspec.lock`, `desktop/packages/xuna_xtp/pubspec.yaml`, `mobile/pubspec.yaml`, `mobile/pubspec.lock`, `firmware/platformio.ini` remain at `0` diff). Frontmatter parsing/serialization uses deterministic stdlib Python and Dart.
- **Submodules touched:** `desktop/` (`packages/xuna_xtp` + Desktop app), `backend/`, `mobile/`, and root `docs/`.
- **Submodules untouched (`0` diff):** `firmware/`.
- **Frozen backend agent files (`0` diff):** `workflows.py`; `orchestrator.py` untouched for vault tool wiring (`prompts.py` <= baseline `681`).

---

## 3. Contract Decisions

### 3.1 Vault Root & Canonical Folder Layout
1. **Default root path:** `~/XunaVault/` (resolved locally on Desktop only when the owner explicitly enables `HostPolicy.vault` in local settings; disabled by default with `enabled = false`, `rootPath = ""`).
2. **Root files:**
   - `Profile.md` (`folder_kind = "root_profile"`): owner-editable profile/context notes (staged as `D6` candidates when modified).
   - `Preferences.md` (`folder_kind = "root_preferences"`): read-only projection (`writable_by: "device_projection"`) mirrored from confirmed device/cloud preferences (`ADR-0008`).
   - `EvolutionJournal.md` (`folder_kind = "root_evolution_journal"`): read-only projection (`writable_by: "device_projection"`) mirrored from authoritative device/cloud Evolution Journal records (`ADR-0008`).
3. **Subdirectories:**
   - `Projects/` (`projects`), `Meetings/` (`meetings`), `Research/` (`research`), `Daily/` (`daily`), `Recipes/` (`recipes`), `Skills/` (`skills`).
4. **File extension constraint:** Only relative POSIX `.md` paths (`1..256` chars) are synced or accessible via `vault.*` tools.

### 3.2 YAML Frontmatter Schema & Canonical Content Hash
1. Normalized Markdown notes carry deterministic YAML frontmatter (`--- ... ---\n<body>`) with scalar keys:
   - `xuna_entry_id`, `pet_id`, `source`, `category`, `sync_status`, `base_sha256`, `updated_at`, `valid_from`, `valid_until`, `read_only`, `writable_by`, and `tags: [...]`.
2. Files created manually without frontmatter are parsed gracefully (preserving body verbatim) and normalized upon sync push.
3. `content_sha256` is computed deterministically over normalized **body + semantic frontmatter fields** (`category`, `tags`, `valid_from`, `valid_until`, `read_only`), **excluding volatile sync metadata keys** (`sync_status`, `base_sha256`, `updated_at`, `xuna_entry_id`) so stamping sync status/hashes back to disk never mutates `content_sha256` or triggers self-conflict loops.

### 3.3 Two-Way SHA-256 Sync State Machine & Non-Destructive Conflict Handling
1. **States (`VaultSyncStatus`):** `synced`, `pending_local`, `pending_cloud`, `conflict`, `rejected`.
2. **3-way hash reconciliation (`classify_vault_sync_state(local_sha256, cloud_sha256, base_sha256)`):**
   - `local == cloud`: `unchanged`.
   - `local != base && cloud == base`: `fast_forward_local` (stage `D6` `MemoryCandidate` if user-authored; **if `is_device_projection_only(folder_kind)` i.e. `EvolutionJournal.md` or `Preferences.md`, treat local modification as `conflict` / `409 device_authority_readonly`**).
   - `local == base && cloud != base`: `fast_forward_cloud`.
   - `local != base && cloud != base` OR `(base is None && local is not None && cloud is not None && local != cloud)`: deterministic `conflict`.
3. **Non-destructive conflict copy (`S14`):** When a conflict occurs (during 2-way sync or `vault.write_note` `expectedSha256` mismatch), Desktop atomically preserves the conflicting local Markdown file as `<stem>.conflict-<YYYYMMDDTHHMMSSZ>.md` in the same folder, records `conflict_copy_path` and `sync_status = "conflict"` in `vault_sync_entries`, emits `AuditAction.VAULT_CONFLICT_DETECTED`, and surfaces conflict resolution on Mobile (`keep_local`, `keep_cloud`, `merge_manual`).
4. **Local deletion safety (`D6`/`S14`):** Deleting a local `.md` file updates the host's `vault_sync_entries` tracking without deleting confirmed cloud `MemoryCandidate` rows or device `LifeState`.
5. **Read-only device projection enforcement (`ADR-0008`):** `POST /v1/pets/{pet_id}/vault/entries/{entry_id}/resolve` rejects `keep_local` and `merge_manual` on `root_evolution_journal` and `root_preferences` with HTTP `409 Conflict` (`device_authority_readonly`); only `keep_cloud` is accepted to restore the authoritative projection.

### 3.4 Security Rule `S14`, `HostPolicy.vault`, XTP Tools & Untrusted Boundary
1. **`HostPolicy.vault` is strictly local-only:**
   - Stored solely in Desktop local `host-policy.json` (`VaultPolicy`: `enabled`, `rootPath`, `syncFolders`, `autoSyncEnabled`; disabled by default).
   - `xuna/set_policy` rejects `vault`, `vault_policy`, `vaultPolicy`, `vaultEnabled`, `vault_enabled`, `vaultRoot`, `vault_root` with JSON-RPC `-32602` (`Invalid params`).
   - Backend `PUT /v1/hosts/{id}/policy` rejects all 7 keys with HTTP `422`.
   - `xuna/get_policy` never exposes `vault` or `rootPath`.
2. **Decoupled XTP evaluation (`ToolFamily.files` without `shellControl` unlock):**
   - `vault.list_notes` (`R1`), `vault.read_note` (`R1`), and `vault.write_note` (`R2`) map to `ToolFamily.files` so existing `files` family blocks still deny them, while enabling `HostPolicy.vault` does NOT require `shellControl.enabled` and NEVER unlocks `fs.*` / `draft.*` / `exec.*`.
   - When `vault.enabled == false` or `vault.rootPath` is empty, `vault.*` tools fail closed with `denied` / `vault_not_enabled`.
   - `vault.read_note` enforces `maxBytes: 1..12288` so `structuredContent` JSON always stays `<= 16,384` bytes; `vault.write_note` caps content at `262,144` bytes and rejects direct writes to `EvolutionJournal.md` and `Preferences.md` (`read_only_projection`).
3. **Path containment & Hard-Deny (`S14`):** Every `vault.*` call and watcher event resolves canonical real paths (including existing ancestor directories for new files), blocks symlinks escaping the vault root (`symlink_escape_forbidden` / `path_outside_vault`), rejects `..`, absolute/UNC/drive paths, and non-`.md` files, and refuses Hard-Deny secret paths/filenames (`.env*`, `.ssh`, `.gnupg`, `.pem`, `.key`, `id_rsa`, `credentials`, `.git`) before any disk read or write.
4. **Prompt injection isolation (`<untrusted_vault_note>`):** All vault note bodies and snippets entering backend tool outputs (`host_call_dispatch.py`) or conversation/knowledge prompts (`turn_preparation.py`, `owner_context.py`) are wrapped in `<untrusted_vault_note path="...">...</untrusted_vault_note>`, escaping embedded closing tags and truncating strictly *inside* the wrapper before `encode_tool_payload` limits.

### 3.5 Database Schema (`0032_vault_sync_entries.py`) & Audit Actions
1. Linear migration `0032` (`down_revision = "0031"`) adds `vault_sync_entries` keyed by `entry_id` (UUID PK), unique on `(pet_id, host_id, relative_path)`, with `owner_id` FK -> `owners.owner_id`, `pet_id` FK -> `pets.pet_id`, `candidate_id` nullable FK -> `memory_candidates.candidate_id` (`ON DELETE SET NULL`), `content_sha256` (`char_length = 64`), `base_sha256`, `sync_status` check constraint, `conflict_copy_path`, `source_origin`, timestamps in UTC, and clean `downgrade()` back to `0031`.
2. `AuditAction` adds `VAULT_SYNC_STAGED` (`"vault.sync_staged"`), `VAULT_CONFLICT_DETECTED` (`"vault.conflict_detected"`), and `VAULT_CONFLICT_RESOLVED` (`"vault.conflict_resolved"`), recording short codes/IDs only (zero note content or local paths in logs/audit, `S2`).

---

## 4. Consequences

- **Human-Readable Local Ownership:** Owners can browse and edit XUNA notes directly in `~/XunaVault/` offline, with deterministic conflict copies preventing silent data loss.
- **Authority & Privacy Preserved:** ESP32-S3 retains sole authority over `LifeState` and preferences (`ADR-0008`), `D6` prevents unconfirmed note edits from polluting confirmed memory, and `S14` prevents vault-based prompt injection or filesystem escape.
- **Zero Lockfile / Firmware Churn:** Keeps `0` diff on `firmware/` and all dependency manifests/lockfiles.
