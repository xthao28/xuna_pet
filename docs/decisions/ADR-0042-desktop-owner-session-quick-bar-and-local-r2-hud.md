# ADR-0042: Desktop Owner Session, Live Quick Command Bar & Local `R2` Approval HUD (`W8-0`, `S18`)

- **Date:** 2026-12-03
- **Status:** Approved (`W8-D1`, `W8-D4`, `W8-D5`, `S18`, `H1–H10`, `T1–T6`) — Stage 0 Contract Lock
- **Extends:** [ADR-0012](ADR-0012-host-actions.md), [ADR-0013](ADR-0013-host-identity-and-sessions.md), [ADR-0018](ADR-0018-power-user-shell-and-direct-fs.md), [ADR-0019](ADR-0019-draft-workspace-and-effect-bound-approval.md), [ADR-0038](ADR-0038-control-os-v2-windows-hardening-and-presence-wol.md), [ADR-0039c](ADR-0039c-hands-free-desk-voice-engine.md)
- **Plan reference:** [XUNA Wave 8 Plan — Phase `W8-0`](../roadmap/XUNA_WAVE8_APEX_OS_PLAN_2026-12-03.md)

---

## 1. Context

After Wave 7 (`02bb7d4`), two practical desktop UX gaps remain:

1. **Hotkey Quick Bar (`Ctrl+Shift+X` / `⌥Space`, `ADR-0038`) and Desk Voice (`ADR-0039c`) lack an owner-delegated session token:** `hotkey_copilot_runtime.dart` currently fails closed with `copilot_submit_not_configured`, and `DeskVoiceCredentialStore` requires manually populating `desk-voice.json`. Putting raw Firebase passwords or master OIDC refresh tokens on a Desktop machine violates least-privilege security (`S18`).
2. **Seated `R2` approvals require unlocking the phone every time:** While seated at the computer, the owner should be able to approve bounded `R2` host actions targeting that computer in one keystroke (`Enter` / `⌘↩`) with a clear preview/diff, while `R3+` and effect-bound `v2` (`draft.apply`) actions remain strictly hardware-signed (Mobile P-256, ESP32-S3 `GPIO0`, or Touch ID Secure Enclave in `W8-5`).

---

## 2. Scope & Freeze Invariants (`T2`, `H9`)

- **Zero new dependencies (`W8-D5`, `H9`):** `0` changes to `backend/pyproject.toml`, `desktop/pubspec.*`, `desktop/packages/xuna_xtp/pubspec.*`, `mobile/pubspec.*`, and `firmware/platformio.ini`.
- **Zero-Diff guards:** `firmware/`, `desktop/packages/xuna_xtp/`, `docs/architecture/XUNA_XTP_V1_CONTRACT.md`, both XTP fixture directories (`11/11` SHA-256 parity), `backend/src/xuna_backend/modules/actions/application/workflows.py`, and all `code_budget_baseline.json` files (`+0` baseline growth).
- **`orchestrator.py`:** `< 50` net LOC (target `0` diff via dedicated sibling service).
- **Code budgets:** File `<= 450` LOC (Flutter UI `<= 250` LOC), Class `<= 350` LOC, Function `<= 75` LOC, CC `<= 12`.

---

## 3. Database Schema — Migration `0037_desktop_delegated_sessions.py`

Linear Alembic revision `0037` (parent `0036`) creates table `desktop_owner_sessions` with a clean `downgrade()` back to `0036`:

| Column | Type | Constraints | Notes |
|---|---|---|---|
| `session_id` | `UUID` | `PRIMARY KEY` (`pk_desktop_owner_sessions`) | Session identifier |
| `owner_id` | `UUID` | `NOT NULL`, `FK -> owners.owner_id ON DELETE CASCADE` | Owning account |
| `host_id` | `UUID` | `NOT NULL`, `FK -> hosts.host_id ON DELETE CASCADE` | Bound desktop host |
| `token_hash` | `VARCHAR(64)` | `NOT NULL`, `UNIQUE` (`uq_desktop_owner_sessions_token_hash`), `CHECK (char_length(token_hash) = 64)` | Lowercase hex SHA-256 of raw bearer token; raw token NEVER stored in DB |
| `scopes_json` | `JSONB` | `NOT NULL` | JSON array of granted `DesktopSessionScope` strings |
| `label` | `VARCHAR(64)` | `NULL` | Optional short display label (sanitized, no control chars) |
| `created_at` | `TIMESTAMPTZ` | `NOT NULL` | UTC creation timestamp |
| `expires_at` | `TIMESTAMPTZ` | `NOT NULL`, `CHECK (expires_at > created_at)` | UTC expiry (`300s .. 2592000s`; default `604800s` = 7 days) |
| `last_used_at` | `TIMESTAMPTZ` | `NULL` | Best-effort UTC timestamp of last verified use |
| `revoked_at` | `TIMESTAMPTZ` | `NULL` | UTC revocation timestamp (`NULL` = not revoked) |
| `revoked_reason` | `VARCHAR(32)` | `NULL` | Short code (`owner_revoked`, `host_revoked`, `emergency_stop`) |

Indexes:
- `ix_desktop_owner_sessions_owner_host` on `(owner_id, host_id)`
- `ix_desktop_owner_sessions_host_active` partial index on `(host_id) WHERE revoked_at IS NULL`

---

## 4. Delegated Token, Scopes & Security Model (`S18`)

### 4.1 Token Format & Storage
- **Format:** `xds_` + 32 CSPRNG bytes encoded as URL-safe base64 without padding (`47` ASCII chars total).
- **Database:** Only `SHA-256(token)` hex is persisted (`token_hash`). Constant-time comparison (`hmac.compare_digest`) is used when verifying hashes.
- **Idempotency safety:** `POST /v1/hosts/{host_id}/desktop-sessions` requires `Idempotency-Key`, but stores ONLY a redacted body (`"token": null, "tokenRedacted": true`) in `idempotency_keys` so the raw bearer token is NEVER persisted in PostgreSQL and is returned **at most once** in the initial HTTP `201` response.
- **Logs & Audit:** Raw tokens are never logged. Every create/revoke/reject/local-R2 outcome records an append-only `AuditEvent` using:
  - `DESKTOP_SESSION_CREATED = "desktop_session.created"`
  - `DESKTOP_SESSION_REVOKED = "desktop_session.revoked"`
  - `DESKTOP_SESSION_REJECTED = "desktop_session.rejected"`
  - `LOCAL_R2_APPROVED = "action.local_r2_approved"`
  - `LOCAL_R2_REJECTED = "action.local_r2_rejected"`
  - `LOCAL_R2_R3_BLOCKED = "action.local_r2_r3_blocked"`

### 4.2 Allowed Scopes (`DesktopSessionScope`)
- `conversation_turns` — `POST /v1/conversations/{pet_id}/turns` (still enforces `RequireConsent(ConsentClass.CONVERSATION_TEXT)` `U3` and pet ownership)
- `voice` — `GET /v1/voice` WebSocket `hello.auth.token` (still enforces `ConsentClass.CONVERSATION_VOICE` `U3V` and pet ownership)
- `local_r2_approval` — `POST /v1/actions/approvals/{approval_id}/local-r2`

Default scopes when omitted on creation: `["conversation_turns", "voice", "local_r2_approval"]`.
Maximum active sessions per host: `10` (`409 desktop_session_limit_reached`).

### 4.3 Strict Privilege Isolation & Immediate Revocation (`S18`)
- Any `xds_` bearer token presented to an owner management endpoint (e.g., `/v1/hosts`, `/v1/hosts/{id}/desktop-sessions`, `/v1/consents`, `/v1/actions/approvals/{id}`, `/v1/actions/stop`, `/v1/me`) MUST be rejected with HTTP `401 unauthorized`.
- Every delegated verification MUST confirm all of:
  1. Matching `token_hash` exists in `desktop_owner_sessions`.
  2. `revoked_at IS NULL` and `now < expires_at`.
  3. Required scope is present in `scopes_json`.
  4. Bound `Host` exists, belongs to `session.owner_id`, and `host.status == HostStatus.ACTIVE`.
  5. Bound host is not under active Emergency Stop.
- **Immediate cascade revocation:**
  - `DELETE /v1/hosts/{host_id}/desktop-sessions/{session_id}` sets `revoked_at = now, revoked_reason = "owner_revoked"` and closes any live delegated `/v1/voice` WebSocket for that `session_id`.
  - `DELETE /v1/hosts/{host_id}` (`revoke_host`) revokes all active `desktop_owner_sessions` for `host_id` (`revoked_reason = "host_revoked"`) and closes their live delegated `/v1/voice` WebSockets.
  - `POST /v1/actions/stop` (`emergency_stop`, single-host or all-hosts) revokes all active `desktop_owner_sessions` for the affected host(s) (`revoked_reason = "emergency_stop"`) and closes their live delegated `/v1/voice` WebSockets.

---

## 5. REST API Contract

### 5.1 `POST /v1/hosts/{host_id}/desktop-sessions` (`201 Created`)
- **Auth:** Owner OIDC/Firebase `CurrentOwner` ONLY (`xds_` rejected `401`).
- **Headers:** `Idempotency-Key: <uuid>` (required).
- **Request body (`extra="forbid"`):**
  ```json
  {
    "schemaVersion": 1,
    "scopes": ["conversation_turns", "voice", "local_r2_approval"],
    "ttlSeconds": 604800,
    "label": "Workstation"
  }
  ```
  (`scopes`, `ttlSeconds`, `label` optional; only active desktop/server hosts owned by caller are allowed; non-desktop/mobile host returns `422 desktop_host_required`; unknown/foreign/revoked host returns `404 not_found`.)
- **Response (`201 Created`):**
  ```json
  {
    "sessionId": "<uuid>",
    "hostId": "<uuid>",
    "label": "Workstation",
    "scopes": ["conversation_turns", "voice", "local_r2_approval"],
    "status": "active",
    "createdAt": "2026-12-03T04:00:00+00:00",
    "expiresAt": "2026-12-10T04:00:00+00:00",
    "lastUsedAt": null,
    "revokedAt": null,
    "revokedReason": null,
    "token": "xds_<43-char-base64url>",
    "tokenRedacted": false
  }
  ```
  (On idempotent replay of the same `Idempotency-Key`, returns `token: null, tokenRedacted: true`.)

### 5.2 `GET /v1/hosts/{host_id}/desktop-sessions` (`200 OK`)
- **Auth:** Owner OIDC/Firebase `CurrentOwner` ONLY (`xds_` rejected `401`).
- **Response (`200 OK`):** `{"hostId": "<uuid>", "items": [...]}` — each item has `sessionId`, `hostId`, `label`, `scopes`, `status` (`"active" | "revoked" | "expired"`), `createdAt`, `expiresAt`, `lastUsedAt`, `revokedAt`, `revokedReason`. Never returns `token` or `tokenHash`.

### 5.3 `DELETE /v1/hosts/{host_id}/desktop-sessions/{session_id}` (`200 OK`)
- **Auth:** Owner OIDC/Firebase `CurrentOwner` ONLY (`xds_` rejected `401`).
- **Response (`200 OK`):** `{"sessionId": "<uuid>", "hostId": "<uuid>", "revoked": true, "revokedAt": "<iso8601>"}`.
- Unknown or another owner's/host's session returns `404 not_found`. Idempotent if already revoked.

### 5.4 `POST /v1/actions/approvals/{approval_id}/local-r2` (`200 OK`)
- **Auth:** Delegated Desktop Session bearer token (`xds_...`) with scope `local_r2_approval` ONLY (`401 unauthorized` if missing/invalid/expired/revoked/host-revoked/E-Stopped/wrong-token-type).
- **Request body (`extra="forbid"`):**
  ```json
  {
    "schemaVersion": 1,
    "decision": "approve" | "reject"
  }
  ```
- **Invariants (`S18`):**
  1. Approval must exist and belong to `session.owner_id` (else `404 not_found`).
  2. `approval.host_id` MUST equal `session.host_id` (else `403 desktop_session_host_mismatch`).
  3. **Strict `R2`-only guard:** If `approval.risk.level >= RiskTier.R3.level` OR `approval.approval_version >= 2` OR a pet co-sign challenge is active for `approval_id`, return **HTTP `403`** with RFC 9457 error code **`r3_hardware_signature_required`** and record `AuditAction.LOCAL_R2_R3_BLOCKED`.
  4. Scope is always forced to `ApprovalScope.ONCE`.
  5. Resolves via `ApprovalBroker` + `ApprovalRepository` + `job_runner.on_approval_resolved` and records `AuditAction.LOCAL_R2_APPROVED` or `LOCAL_R2_REJECTED`.
- **Response (`200 OK`):** `{"approvalId": "<uuid>", "state": "approved"|"rejected"|"expired", "scope": "once", "decidedAt": "<iso8601>"}`.

---

## 6. Desktop Quick Bar, OS Credential Storage, Local `R2` HUD & Safe CLI Presets

1. **OS Credential Storage (`desktop_session_store.dart`, `S18`):**
   - **Windows:** Encrypts credentials with Windows DPAPI (`CurrentUser` scope via non-shell `powershell.exe` stdin pipeline — zero secret on CLI argv) stored in `%APPDATA%\XUNA\desktop-session.dpapi` with owner-only `icacls` ACL. Fails closed (`desktop_session_storage_failed`, `H1`) on DPAPI failure without plaintext downgrade.
   - **macOS:** Uses `/usr/bin/security -i` Keychain generic password (`service: ai.xuna.desktop.session`, `account: owner-session`) via stdin (`runInShell: false`).
   - **Auto-sync:** Saving a valid session with `voice` scope automatically updates `DeskVoiceCredentialStore` (`W7-6c`); clearing or receiving HTTP `401` immediately wipes both stores.
2. **Live Quick Bar SSE (`desktop_chat_client.dart`, `hotkey_copilot_runtime.dart`):**
   - Removes the legacy `copilot_submit_not_configured` placeholder default.
   - When no valid delegated session is configured, fails closed honestly with `errorCode: 'desktop_session_not_configured'` (`H1`).
   - Streams `POST /v1/conversations/{petId}/turns` SSE frames (`delta`, `detail`, `action_pending`, `action_result`, `finished`, `error`) directly onto the Quick Bar UI with live tool progress.
3. **Local `R2` Approval HUD (`local_approval_hud.dart` + `widgets/local_approval_hud_card.dart`):**
   - Displays `action_pending` target, summary, risk badge, and bounded preview/diff lines.
   - `Enter` / `⌘↩` approves `R2` via `POST /v1/actions/approvals/{id}/local-r2` (`H1`: succeeds only after backend `200`). `Esc` rejects/dismisses.
   - Hard-blocks `R3+` / `approvalVersion >= 2` locally with an unambiguous notice requiring Mobile P-256, ESP32 `GPIO0`, or Touch ID (`W8-5`).
4. **Safe CLI Presets (`safe_cli_presets.dart`):**
   - Curated fixed `argv` commands executed strictly with `runInShell: false` (zero shell interpolation, zero arbitrary flags), validated via `FsPathGuard` + Hard-Deny + `ShellControlPolicy.workspaceRoots` + E-Stop guard.
   - All output artifacts are written strictly into an isolated `DraftWorkspace` copy (`DraftWorkspaceManager`), never mutating live workspace files directly.

---

## 7. Mobile Companion UI Contract

- Under `mobile/lib/features/hosts/` (strict `domain -> data -> presentation` Clean Architecture):
  - Entities `DesktopOwnerSession`, `CreatedDesktopOwnerSession`; contract `DesktopSessionRepository`; use cases `ListDesktopSessionsUseCase`, `CreateDesktopSessionUseCase`, `RevokeDesktopSessionUseCase`.
  - `HostDetailSheet` (desktop hosts) displays `DesktopSessionsCard` (`<= 250` LOC) with:
    - CTA button: *"Cấp quyền Quick Bar & Voice cho máy tính này"* / *"Grant Quick Bar & Voice access"*
    - Active delegated sessions list (label, scopes, expiry, status) with 1-tap Revoke button
    - One-time token reveal box with Copy action right after creation (cleared from memory when dismissed/closed)
  - Full `1:1` VI/EN localization in `vi_VN.json`, `en_US.json`, and `locales.g.dart`.

---

## 8. Consequences

- Desktop Quick Bar and Hands-Free Desk Voice become genuinely usable end-to-end without storing Firebase credentials on the PC (`S18`).
- Compromising a Desktop session token is strictly bounded to chat turns, voice, and `R2` approvals on that single host; `R3+` hardware security boundaries (`ADR-0019`, `ADR-0020`, `S18`) remain unbroken and can be severed in one tap from Mobile or via E-Stop.
