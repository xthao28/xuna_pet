# ADR-0047: Zero-Trust `XunaBridge`, 24/7 Daemon/Tunnel Ops & Touch ID Secure Enclave `xuna.approval.v3` (`W8-5`)

- **Date:** 2026-12-03
- **Status:** **Approved** (owner-approved 2026-12-03 in [Wave 8 Plan](../roadmap/XUNA_WAVE8_APEX_OS_PLAN_2026-12-03.md): `W8-D1`, `W8-D4`, `W8-D5`, `W8-D6`, `S7`, `S18`, `S19`, `H1–H10`, `T1–T6`)
- **Extends:** [ADR-0012](ADR-0012-host-actions.md), [ADR-0013](ADR-0013-host-identity-and-sessions.md), [ADR-0018](ADR-0018-power-user-shell-and-direct-fs.md), [ADR-0019](ADR-0019-draft-workspace-and-effect-bound-approval.md), [ADR-0020](ADR-0020-pet-cryptographic-cosigning-and-signed-estop.md), [ADR-0026](ADR-0026-backend-web-grounding-and-local-hardware-safety-gate.md), [ADR-0042](ADR-0042-desktop-owner-session-quick-bar-and-local-r2-hud.md), [ADR-0044](ADR-0044-zero-trust-native-apple-suite-and-curated-capabilities.md)
- **Normative Wire Contract:** [XUNA_XTP_V1_CONTRACT.md](../architecture/XUNA_XTP_V1_CONTRACT.md) §3.5, §4.2.2, §11

---

## 1. Context

Phases `W8-0..W8-4` delivered Desktop Delegated Owner Sessions (`desktop_owner_sessions`), Live Quick Bar, Local `R2` Approval HUD, Sandboxed Live Canvas, opt-in Camera/Screen Clip, Zero-Trust Native Apple Suite, production audio AEC / `ScreenCaptureKit` / neural voice adapters, and Omnichannel v2 + Cross-OS Autonomous Workflows.

Two remaining Wave 8 gaps block seamless, 24/7 Apex OS readiness across macOS and Windows:

1. **Gap #5 — Hardware-grade local `R3` approval on macOS without degrading `S18`:** Local Desktop HUD approves `R2` (`POST /v1/actions/approvals/{id}/local-r2`) while strictly rejecting unsigned `R3` (`403 r3_hardware_signature_required`). When seated at a Mac, the owner should be able to co-sign `R3` actions via **Touch ID Secure Enclave ECDSA P-256 (`SecAccessControl .biometryCurrentSet`)** registered to the owner's account and revocable in one tap from the Mobile App — with cryptographic parity to Phone P-256 (`v1`/`v2`) and ESP32-S3 `GPIO0`.
2. **Gap #7 — Zero-Trust `XunaBridge` IPC, 24/7 User-Session Daemon Ops & Tunnel Diagnostics:** External local agents (coding agents, local scripts, CLI tools) need an audited local bridge (`XunaBridge`) to borrow XUNA Desktop capabilities strictly through `HostPolicyEvaluator`, `Hard-Deny`, `E-Stop`, and content-free `AuditLog` without ever granting direct OS/TCC/shell bypasses. Meanwhile, Desktop Ops requires non-elevated user-session persistence (`launchd` `LaunchAgent` on macOS, current-user Scheduled Task on Windows) and honest remote tunnel diagnostics (Tailscale, Cloudflare Tunnel, Direct WSS).

---

## 2. Hard Invariants Locked Before Fan-Out (`T2`)

1. **Zero new DB migrations (`0038 (head)` unchanged):**
   - Alembic stays strictly linear at `0038_cross_os_workflows_and_channels.py`.
   - Durable PostgreSQL storage of per-host Touch ID Secure Enclave public keys (`touchIdPublicKey`, `keyFingerprint`, `registeredAt`, `revokedAt`, `status`, `label`, `revokedReason`) is implemented in `SqlHostTouchIdKeyRepository` backed by the existing `hosts` module table `host_enrollments` (`HostEnrollmentModel`) using a structurally disjoint record key (`pending_id = uuid5(TOUCHID_NS, str(host_id))`, `code_sha256 = "touchid:" + host_id.value.hex`, `platform = "touchid_se"`, `os_version = str(host_id)`, `agent_version = "active" | "revoked"`, `public_key = 65B uncompressed P-256`, `created_at = registered_at`, `expires_at = revoked_at or registered_at`). `SqlEnrollmentRepository` explicitly ignores `touchid_se` rows. No `InMemory*` production storage (`S5`).
2. **Zero new dependencies (`H9`, `W8-D5`):**
   - `0` changes to `backend/pyproject.toml`, `desktop/pubspec.*`, `desktop/packages/xuna_xtp/pubspec.*`, `mobile/pubspec.*`, or `firmware/platformio.ini`.
3. **Zero unrelated diffs (`H9`, `T3`):**
   - `firmware/` stays at `0` diff (`0bf5262`).
   - `backend/.../workflows.py` stays at `0` diff; `orchestrator.py` `< 50` net LOC.
   - `13/13` XTP fixture files in `backend/tests/fixtures/xtp/` and `desktop/packages/xuna_xtp/test/fixtures/xtp/` stay byte-identical (`SHA-256` `0` mismatch).
   - Code budgets strictly enforced (`File <= 450 LOC`, `Flutter UI <= 250 LOC`, `Class <= 350 LOC`, `Func <= 75 LOC`, `CC <= 12`, `+0` baseline growth across all 5 `code_budget_baseline.json`).

---

## 3. Contract Specifications

### 3.1 `xuna.approval.v3` — Touch ID Secure Enclave Approval (`S18`)

- **Backward compatibility:** `xuna.approval.v1` (phone P-256 `argsSha256`) and `xuna.approval.v2` (phone P-256 `effectSha256` for `draft.apply`) remain 100% unchanged.
- **Canonical domain-separated message (UTF-8):**
  ```text
  b"xuna.approval.v3\x00" || approvalId || "|" || argsSha256 || "|" || (effectSha256 or "-") || "|" || hostId || "|" || expiresAt || "|" || signerType
  ```
  - `approvalId`: canonical lowercase UUID of `ApprovalRequest`.
  - `argsSha256`: 64 lowercase hex chars (`sha256(canonical_json(arguments))`).
  - `effectSha256`: 64 lowercase hex chars when approving an effect-bound `draft.apply`, otherwise literal `"-"`.
  - `hostId`: canonical lowercase UUID of the target macOS Host.
  - `expiresAt`: exact UTC ISO-8601 expiry timestamp string from the approval.
  - `signerType`: closed wire value `"host_touchid_se"`.
- **Signature & Key Requirements:**
  - ECDSA P-256 over `SHA-256(message)`, 64-byte raw `r || s` on wire (Swift converts Secure Enclave X9.62 DER output to raw 64-byte `r || s`).
  - Public key: 65-byte uncompressed SEC1 point (`0x04 || X[32] || Y[32]`) validated on NIST P-256 curve.
  - **Distinct key invariant:** `touchIdPublicKey` MUST NOT equal `host.public_key` (prevents registering a non-biometric Keychain/file host identity key as a Secure Enclave biometric key).
  - **Scope & Replay:** `version == 3` ALWAYS requires `scope == "once"` (never `conversation_15m`), non-expired `expiresAt`, target host `platform == "macos"`, `status == "active"`, not E-Stopped, and an active non-revoked Touch ID key owned by the same owner bound to that exact `host_id`. Re-submitting an already-decided approval fails closed (`approval_replayed` / `approval_already_decided`).
- **macOS Secure Enclave Enforcement (`H1`, `S18`):**
  - `XunaHostPlugin+TouchId.swift` uses `LocalAuthentication` (`LAContext`) + `Security` (`SecAccessControlCreateWithFlags(..., .biometryCurrentSet, ...)` + `kSecAttrTokenIDSecureEnclave`, `SecKeyCreateRandomKey`, `SecKeyCreateSignature` `.ecdsaSignatureMessageX962SHA256`).
  - **Fail-closed honesty (`H1`):** If Secure Enclave or Touch ID biometry is unavailable, denied, cancelled, or fails, Swift MUST fail closed with stable error codes (`touch_id_unavailable`, `biometry_failed`, `user_cancelled`, `touch_id_key_not_found`) and **MUST NEVER fall back to a non-biometric software or file key**.
- **REST Endpoints:**
  - `GET /v1/hosts/{host_id}/touchid-key` (`CurrentOwner`): read-only registration status (`supported`, `registered`, `status`, `keyFingerprint`, `label`, `registeredAt`, `revokedAt`, `revokedReason`).
  - `POST /v1/hosts/{host_id}/touchid-key` (`CurrentOwner` + `Idempotency-Key`): registers or rotates a macOS host's Secure Enclave P-256 public key after owner confirmation on the Mobile App. Audits `AuditAction.HOST_TOUCHID_KEY_REGISTERED`.
  - `DELETE /v1/hosts/{host_id}/touchid-key` (`CurrentOwner`): 1-tap immediate revocation from Mobile App (also triggered automatically on `revoke_host`). Audits `AuditAction.HOST_TOUCHID_KEY_REVOKED`.
  - `POST /v1/actions/approvals/{approval_id}` (`CurrentOwner`): accepts optional `approvalVersion: 1|2|3` and `signerType: "host_touchid_se"`.
  - `POST /v1/actions/approvals/{approval_id}/touchid-r3` (`DesktopSessionR2` scoped `xds_` token): allows macOS Local Approval HUD to submit a verified `xuna.approval.v3` signature for its own `host_id` without holding Firebase credentials on Desktop. Unsigned `R3` on `/local-r2` continues returning `403 r3_hardware_signature_required`.
  - Audits: `AuditAction.APPROVAL_TOUCHID_V3_VERIFIED` and `AuditAction.APPROVAL_TOUCHID_V3_REJECTED`.

### 3.2 Zero-Trust `XunaBridge` Local IPC (`W8-D6`, `S7`, `S19`)

- **Transport honesty (`H1`, `H6`, `W8-D5`):**
  - **macOS / Linux:** user-scoped POSIX Unix Domain Socket (`<appData>/xuna-bridge.sock`, `chmod 0600`) serving HTTP/1.1 (`HttpServer.listenOn` over `ServerSocket.bind(InternetAddress(path, type: InternetAddressType.unix), 0)`), protected additionally by a 32-byte CSPRNG Bearer token (`xuna-bridge.token`, `chmod 0600`).
  - **Windows:** strictly `127.0.0.1` loopback HTTP/1.1 (`InternetAddress.loopbackIPv4`, **NEVER** `0.0.0.0` or LAN interfaces) protected by a 32-byte CSPRNG Bearer token (`%APPDATA%\XUNA\xuna-bridge.token` locked with non-shell `icacls /inheritance:r /grant:r <principal>:(R,W)`) + non-secret discovery file `xuna-bridge.json` (`{schemaVersion: 1, transport: "loopback_http", host: "127.0.0.1", port, pid}`). Native Windows Named Pipe ACL transport is deferred to future C++ runner work to honor `W8-D5` (`0` new FFI/native dependencies).
- **Security Invariants:**
  - Constant-time Bearer token comparison (`401 unauthorized` on failure); rejects any `Origin` header (`403 origin_forbidden`); body capped at `<= 65,536` bytes.
  - Endpoints: `GET /v1/bridge/status` (read-only sanitized status) and `POST /v1/bridge/call` (`{schemaVersion: 1, tool, arguments, approval?, callerId?}`).
  - 100% of calls pass through `XunaBridgeRouter` → E-Stop check (`stopped`) → `HostPolicyEvaluator` health (`policy_invalid`) → `FORBIDDEN_TOOLS` & Hard-Deny app/path/command refusal (`hard_denied`/`policy_blocked`) → `HostPolicyEvaluator.evaluateInvocation(...)` (enforcing `R2`/`R3` approvals; external agents can never bypass policy or risk tiers) → content-free `AuditLogStore` (`{ts, invocationId, tool, status, durationMs}`, `0` argument/output logging).
  - Companion CLI: `desktop/tool/xuna_bridge_cli.py` (Python stdlib `0` dep, supports `--status` and `--call`, works across both Unix Domain Socket and Windows loopback discovery).

### 3.3 24/7 User-Session Daemon Ops & Remote Tunnel Health Probe (`desktop/AGENTS.md §3.7`)

- **macOS `launchd` LaunchAgent (`ai.xuna.desktop.agent.plist`):**
  - Installed strictly under user `~/Library/LaunchAgents/ai.xuna.desktop.agent.plist` (`KeepAlive: true`, `RunAtLoad: true`, `ProcessType: Interactive`, `LimitLoadToSessionType: Aqua`).
  - Strictly forbids root elevation, `/Library/LaunchDaemons`, `UserName: root`, or `sudo`.
  - XML-escapes all values and rejects control chars / NUL bytes / non-absolute paths.
- **Windows User-Session Scheduled Task (`XunaDesktopAgent`):**
  - Strictly current-user interactive logon (`LogonTrigger`, `RunLevel: LeastPrivilege`, `LogonType: InteractiveToken`).
  - Strictly forbids `HighestAvailable`, `SYSTEM`, Administrator elevation, or Windows Service Session 0.
- **Remote Tunnel Health Probe (`RemoteTunnelProbe`):**
  - Honestly checks `tailscale`, `cloudflare_tunnel`, and `direct_wss` via bounded-timeout injectable probes (`<= 3 s`), reporting `reachable` / `unreachable` / `unconfigured` / `unsupported` without fabricating connectivity (`H1`, `H2`, `H6`).

---

## 4. Consequences & Verification Plan (`T5`, `H8`)

- **Windows 11 (`W8-5` — `T5 Tier 2 Wave Full Gate`):** Full sequential verification across all 5 repos (`backend` full PostgreSQL `pytest` + `live_agent_eval.py --dry-run` with +12 Wave 8/Red-Team scenarios + `xuna_bootstrap.py --check`, `xuna_xtp` full tests + `13/13` SHA-256 parity, `desktop` full tests + `tool/tests` + `xuna_desktop.exe`, `mobile` full tests + `app-dev-debug.apk`, `firmware` budget + native tests + S3/AMS builds, cross-repo `check_code_health.py --check`).
- **Real Mac (`W8-6` — deferred & reported honestly per `H8`):** Xcode compilation and live execution of `XunaHostPlugin+TouchId.swift` & `RunnerTouchIdTests.swift`, Secure Enclave Touch ID prompt, `launchd` user-session self-heal, and real macOS TCC checks remain explicitly unverified on Windows 11 and are sealed in `W8-6`.
