# XUNA Security, Privacy & Teamwork Execution Rules (`S1–S17`, `T1–T6`)

Status: **`S1–S7` & `T1–T6` Approved by the owner on 2026-11-27 (`D9`); `S8–S12` Approved by the owner on 2026-12-01 (`W6-D1..W6-D13`); `S13–S17` Approved by the owner on 2026-12-02 (`W7-D1..W7-D10`).** Applies to every coding agent (Claude Code, Codex, Cursor, Copilot, Antigravity, Gemini, …) and every engineer across `xuna_pet`, `backend/`, `desktop/` (`packages/xuna_xtp`), `mobile/`, and `firmware/`.

Companion mandatory rules (MUST be read alongside this file before coding):
- [Root AGENTS.md](../../AGENTS.md)
- [XUNA Honest-Code Rules (`H1–H10`)](XUNA_HONEST_CODE_RULES.md)
- [XUNA Code Standards & Modularity Guardrails](XUNA_CODE_STANDARDS.md)
- Target submodule `AGENTS.md`: [backend](../../backend/AGENTS.md) · [desktop](../../desktop/AGENTS.md) · [mobile](../../mobile/AGENTS.md) · [firmware](../../firmware/AGENTS.md)

---

## Part 1 — Security, Privacy & Reliability Guardrails (`S1–S7`)

These rules close specific gaps introduced by remote operation, push notifications, file transfer, multimodal inputs, long audio capture, scheduled background jobs, live web retrieval, and local external-agent approval gates.

### S1. Content-Free Push Notifications (FCM / APNs)

Push payloads pass through third-party push relays and appear on locked phone screens.
- Push payloads MUST be **100% opaque & content-free**: allowed fields are strictly `{type, eventId, petId?, hostAlias?, riskTier?, expiresAt?}` plus a localized generic category key.
- **NEVER** include command strings, file paths, file names, diff previews, chat text, URLs, transcripts, error bodies, or secrets inside FCM/APNs notification payloads.
- The mobile app fetches actual details/previews **only** over authenticated HTTPS after app open/unlock.
- Push device tokens are scoped to `(ownerId, deviceId)`, revoked immediately on logout or invalid-token feedback, and never logged.

### S2. Ephemeral Artifact Transfer (`PC <-> Phone`)

Moving real files between Desktop and Mobile MUST remain bounded, fail-closed, and non-retaining:
- **Hard-Deny first:** Desktop runs `FsPathGuard` + Hard-Deny secret refusal (`.env*`, `*.pem`, `*.key`, `~/.ssh`, Keychains, password stores, OS credential hives) BEFORE opening or reading any byte. Even an explicit user request never bypasses Hard-Deny.
- **Strict caps & integrity:** Hard file size limit (`<= 20 MiB` unless raised by ADR), mandatory SHA-256 digest checked end-to-end, symlink escape blocked via real-path resolution.
- **Ephemeral relay only:** Backend holds transfer blobs only in short-lived encrypted/access-controlled temporary storage with strict **`TTL <= 15 minutes`**, deleted immediately after first confirmed download or on expiry/startup sweep. Zero permanent cloud file storage.
- **Mobile sandbox safety:** Save downloads strictly inside app-private temp/cache using a sanitized basename (strip path separators, `..`, control chars, reserved OS names) before handing off to OS preview/Share Sheet.

### S3. Multimodal Inputs (Images, PDF, Office Docs) — Privacy & Parser Hardening

- **Zero raw media retention:** Uploaded images, PDFs, DOCX, and XLSX files are processed in RAM or immediately-wiped temp files and **NEVER persisted on backend disk or DB** (consistent with `U0`/`U3`/`U4` privacy).
- **Client-side metadata stripping:** Mobile MUST strip EXIF/GPS/camera metadata from photos before upload.
- **Hardened document parsing (Zip-bomb / XXE / Macro defense):**
  - Enforce hard limits: compressed upload `<= 10 MiB`, decompressed XML/text stream `<= 32 MiB`, bounded page/sheet/cell counts, hard per-file parse timeout (`<= 10 s`).
  - Disable XML External Entities (XXE) and external DTD/network resolution in all Office/XML parsers.
  - **NEVER** execute macros, embedded JavaScript, OLE objects, or external formula links.
  - Reject encrypted/corrupted/oversized files fail-closed with stable `errorCode` (`H1`/`H4`); never fall back to fake text (`H2`).

### S4. Long Audio / Meeting Capture — Anti-Covert & Zero Audio Retention

- **Consent & visibility:** Requires active `U3V` (`conversation_voice`) consent. Mobile and Desktop MUST display an unambiguous, always-visible active recording indicator (plus a brief consent reminder before meeting capture). Covert or hidden background recording is strictly forbidden.
- **Chunked zero-retention streaming:** Audio is uploaded in bounded chunks (`<= 60 s` / chunk). Backend transcribes each chunk and **immediately deletes/zeroes raw audio bytes** (with crash-safe startup sweep). Full meeting audio is NEVER persisted on backend storage.
- **Hard bounds:** Enforce maximum session duration (`<= 90 min` default) and instant user cancel/stop that aborts in-flight uploads and discards partial buffers.

### S5. Scheduled Jobs, Conditional Watchers & Durable State (No `InMemory` in Production)

- **Zero unattended `R3` execution:** A scheduled job or background watcher MUST **NEVER** auto-execute `R3` or destructive/external-mutation actions — even if `autopilot` is enabled. Read-only (`R1`) or sandboxed `DraftWorkspace` preparation (`R2`) may run unattended, then MUST park in `AWAITING_R3_CHECKPOINT` + `WakeInbox` + Push Notification waiting for explicit human P-256 signature.
- **Mandatory cost & runaway guards:**
  - Minimum schedule interval (`>= 15 minutes`), bounded steps per run (`<= 50` safety fuse per `ADR-0049` [default `10`; expanded from `<= 15` on 2026-12-04 alongside `StuckLoopDetector` & sustained-activity cooldown]), per-owner daily/rolling run & token caps.
  - **Circuit breaker:** automatically pause a schedule after `3` consecutive failures and notify the owner once (quota/cooldown throttles do not increment `consecutive_failures`).
  - **Quiet hours & deduplication:** default quiet hours (`22:00–07:00` local, configurable) suppress non-urgent pushes; conditional watchers MUST deduplicate (`alert only when state changes`).
- **No `InMemory*` production wiring for durable user state:** User-created schedules, watchers, custom workflows, board workflow slots, push tokens, and job states MUST be persisted in PostgreSQL via Alembic migrations with working `downgrade()`. `InMemory*` repositories are strictly for unit tests (`H7`), never wired as production defaults in `main.py`.

### S6. Backend Web Retrieval (`SSRF` Fail-Closed) & Untrusted-Data Boundary

- **Fail-Closed SSRF Defense (`web.fetch`):**
  - `https://` scheme only (reject `http`, `file`, `ftp`, `gopher`, custom schemes, `userinfo@`).
  - Resolve DNS and **reject ANY resolved IP** in loopback (`127.0.0.0/8`, `::1`), RFC1918 private (`10/8`, `172.16/12`, `192.168/16`), link-local / cloud metadata (`169.254.0.0/16`, `fe80::/10`), ULA (`fc00::/7`), CGNAT (`100.64.0.0/10`), multicast, or reserved ranges.
  - Pin the validated IP for the HTTP request (anti-DNS-rebinding) and **re-validate every redirect hop** (max `3` redirects).
  - Hard timeout (`<= 10 s`), capped download (`<= 2 MiB` raw, `<= 256 KiB` cleaned text), never forward XUNA auth headers/cookies/internal secrets.
- **Universal Indirect Prompt-Injection Boundary:** ALL content from `web.search`, `web.fetch`, OCR/vision, parsed PDF/DOCX/XLSX, meeting transcripts, and external-agent hooks is **untrusted data** (`backend/AGENTS.md §1.3`, `H4`). Wrap in explicit untrusted delimiters; it MUST NEVER auto-approve actions, lower risk tiers, modify `HostPolicy`/`shellControl`, or fabricate owner confirmation (`D6`).

### S7. Local Hardware Safety Gate (External Agent Hook / MCP on Desktop)

When Desktop exposes a local approval gate for external AI coding agents (Claude Code, Cursor, Codex, CLI):
- **Loopback / Local IPC strictly:** Bind ONLY to `127.0.0.1` or a user-scoped Unix domain socket / Windows named pipe — **NEVER** `0.0.0.0` or LAN interfaces.
- **Per-install secret auth:** Require a randomly generated bearer token stored with owner-only ACL (`0600` POSIX / current-user ACL Windows), verified with constant-time comparison, never logged.
- **Fail-closed default-deny:** If E-Stop is active, board/phone approval times out (`<= 60 s`), connection drops, or payload is malformed → return explicit `deny`. Never silently `allow`.
- **Policy supremacy & zero shell eval:** Evaluate the proposed command/path independently through `ExecCommandClassifier` and `FsPathGuard`. Hard-Deny items fail immediately without prompting. Never execute or interpolate hook strings in a shell.

### S8. Zero-Knowledge E2EE Artifact Relay & Bidirectional `DraftWorkspace` Guard (Wave 6)

- **End-to-end ciphertext relay:** When E2EE (`ecdh_p256_aes256gcm_v1`) is active for `PC <-> Phone` artifact transfer, the backend MUST ONLY verify the ticket signature, `ciphertext_sha256`, and `TTL <= 15m`; it MUST NEVER hold decryption keys or observe plaintext file bytes.
- **Reverse direction (`Phone -> PC`, `fs.import_artifact`):** MUST run `FsPathGuard` + Hard-Deny refusal before decrypting or writing any byte, and MUST stage imported files exclusively into a PC `DraftWorkspace` awaiting explicit `R2` approval (never overwriting live workspace/OS files directly).

### S9. Direct USB Hardware Co-Sign Anti-Blind-Signing & Fail-Closed `R2` Lease (Wave 6)

- **Physical human presence required:** Direct `Desktop <-> ESP32-S3` USB-Serial co-signing (`XUNA_USB_SIGN_V1`) MUST use a framed CRC-16 protocol with a single-use 32-byte nonce and MUST display the 6-digit anti-blind-signing code + risk class on the LCD before `GPIO0` signs with P-256 (`GPIO14` denies and triggers E-Stop). Silent auto-signing is strictly forbidden.
- **Workspace-scoped `R2`-only session leases:** Temporary approval leases MUST be scoped to one specific workspace directory, capped at `<= 15 minutes`, restricted strictly to `R2` commands/writes (NEVER `R3` or Hard-Deny), and revoked immediately when E-Stop fires.

### S10. Dual-Track Loopback Transparency & Bounded Scanned-PDF Vision Cap (Wave 6)

- **Visible desktop loopback capture:** System-audio + microphone loopback recording on Desktop MUST show an unambiguous, non-dismissible Always-On-Top recording indicator (and optional RAM-only `REC` indicator on a connected ESP32-S3) plus a pre-capture consent reminder, and MUST purge every audio chunk immediately after ack, cancel, or app exit (`S4`).
- **Bounded RAM-only scanned-PDF vision:** Opt-in vision fallback for image-only PDFs (`allowScannedPdfVision`) MUST enforce `U3M` + `visionAvailable == true`, hard-cap rasterization at `<= 8` pages / `<= 150 DPI` / `<= 10s` in RAM with mandatory `finally:` buffer wipe, and honestly report how many pages were processed vs skipped (`H1`/`H6`).

### S11. Human-Priority GUI Takeover, Bounded Speculative Batching & Browser HITL (Wave 6 `W6-6`)

- **Human-Priority Takeover (`< 100 ms`):** Every foreground Desktop pointer/keyboard action MUST display a visible control HUD and MUST immediately abort and yield control when the human presses `Esc`, moves the physical mouse beyond a small deadzone, or triggers Hardware E-Stop (`GPIO14`).
- **Bounded speculative batching (`cu.act_batch`):** Batches are strictly capped at `<= 5` `R1`/`R2` steps bound to one verified `snapshotId`, MUST NEVER include `R3` steps, and MUST abort immediately on unexpected foreground window change, focus drift, or Hard-Deny surface (`H1`).
- **Honest HITL browser hand-off:** When browser automation hits login, 2FA, payment confirmation, or CAPTCHA/anti-bot gates, it MUST park at `needs_human_handoff` and wait for the owner in the visible browser window — NEVER attempt to bypass CAPTCHAs or anti-bot checks.

### S12. Local-Only Smart-Home Credentials & Android `FLAG_SECURE` Respect (Wave 6 `W6-6`)

- **Local-only Home Assistant / TV bridge secrets:** Local bridge URLs and bearer tokens live strictly in local Desktop storage (owner-only `0600` / Windows ACL, never readable/writable via remote `xuna/set_policy`, never logged or included in LLM prompts), restricted to owner-allowlisted entity domains, with mandatory `R3` confirmation for locks, alarms, or physical-security entities.
- **Android `dev` hybrid capture privacy:** `AccessibilityService.takeScreenshot()` images for `ui.observe_hybrid` MUST remain strictly RAM-only (zero disk persistence `S3`), respect Android `FLAG_SECURE` protections, and fail closed on lock-screen or protected surfaces (`H1`).

### S13. Zero-Trust Desktop MCP Client & Safe Declarative `SKILL.md` (Wave 7 `W7-2`)

- **Local-only MCP server registry & secrets:** `mcp-servers.json` and any OAuth tokens/secrets for external MCP servers live strictly on local Desktop storage (owner-only `0600` POSIX / current-user Windows ACL; NEVER readable or writable via remote `xuna/set_policy` or `PUT /v1/hosts/{id}/policy`; backend remains blind to MCP credentials).
- **Untrusted external tool boundary:** Every external MCP tool requires an owner-assigned server `maxRiskTier`, MUST NOT blindly trust third-party `readOnlyHint` annotations for destructive/external-send actions (Draft-first `R2`, external sends/deletes `R3`), and MUST wrap all returned payloads in `<untrusted_mcp_output>` (`S6`). Spawned `stdio` MCP subprocesses MUST receive an explicit minimal env allowlist (never inheriting host secrets).
- **No executable `SKILL.md` (Anti-*ClawHavoc*):** User playbooks loaded from `~/XunaVault/Skills/*.md` are strictly declarative semantic guidance; XUNA MUST NEVER auto-execute embedded shell commands, install scripts, or package downloads referenced inside skill files.

### S14. Local Markdown Vault (`~/XunaVault/`) Boundary & Anti-Injection (Wave 7 `W7-1b`)

- **Scoped & conflict-safe 2-way sync:** Vault read/write/watch operations MUST stay strictly inside the single owner-configured vault root (`FsPathGuard` + symlink escape block + Hard-Deny secret refusal). Concurrent edits MUST create a non-destructive conflict copy rather than silently overwriting human edits.
- **Prompt-injection isolation & `ADR-0008` authority:** Markdown notes read from the Vault into LLM prompts MUST be wrapped in `<untrusted_vault_note>` (`S6`) and MUST NEVER modify `HostPolicy`, lower risk tiers, or bypass `D6`/`R3`. ESP32-S3 remains sole authority for core `LifeState` and personality (`ADR-0008`).

### S15. Omnichannel Messaging Gateways — Hardware-Only `R3` Separation (Wave 7 `W7-3`)

- **OTP-bound owner channels only:** External chat gateways (Telegram, Discord, Slack) MUST bind strictly to an owner-verified external chat ID via a single-use short-lived OTP generated inside the authenticated XUNA Mobile App; unverified senders are dropped silently.
- **Zero `R3` approvals via third-party chat:** External chat channels are capped at `R1` and `R2 DraftWorkspace` execution. Any `R3` approval callback originating from Telegram/Discord/Slack MUST be rejected fail-closed; `R3` ALWAYS requires cryptographic ECDSA P-256 signing via the XUNA Mobile App or physical `GPIO0` on ESP32-S3.

### S16. Disposable No-Network Code/Data Sandbox & Private Local LLM Honesty (Wave 7 `W7-0`, `W7-4`)

- **Isolated container-only code execution:** Agent-generated scripts (`sandbox.run_python`) MUST execute exclusively inside a disposable container with `--network=none`, `--read-only`, non-root user, strict CPU/RAM/PID/time caps (`<= 30 s`), read-only input mounts vetted by `FsPathGuard` + Hard-Deny, and output restricted to `DraftWorkspace`. If Docker/container runtime is unavailable, fail closed (`sandbox_unavailable`, `H1`) — NEVER fall back to executing untrusted generated code on the host OS shell.
- **Private Local LLM fail-closed guarantee:** When the owner enables *"Private Local-Only Mode"* (Ollama / loopback OpenAI-compatible provider), XUNA MUST restrict calls to loopback (`127.0.0.1`/`::1`/`localhost`) and fail closed (`local_llm_unavailable`, `H1`) if unavailable — NEVER silently leak private turns to a cloud provider.

### S17. Hands-Free Offline Wake-Word Privacy & Tiered Voice Approval (Wave 7 `W7-6b`/`W7-6c`/`W7-8`, opt-in extension of `S9`)

- **Offline-only wake-word detection (zero 24/7 cloud mic streaming):** Both Desktop (`W7-6c`) and standalone ESP32-S3 (`W7-8`, Arduino `2.0.14` + `microWakeWord`) MUST run wake-word detection strictly offline/locally before transmitting any audio over the network (`S4`), displaying an unambiguous active-listening indicator on the LCD/HUD whenever the mic stream or follow-up window (`<= 12 s`) is open.
- **Natural voice approval for `R2` & `D6`:** Natural spoken confirmation is allowed ONLY for `R2` / `D6` actions inside a bounded post-prompt window (`<= 15 s`), and MUST reject fail-closed any utterance containing negation/hesitation tokens (`no`, `don't`, `stop`, `cancel`, `wait`, `không`, `đừng`, `khoan`, `thôi`, `hủy`).
- **Opt-in hands-free `R3` Spoken LCD Challenge + Owner Voiceprint:** Hands-free `R3` voice approval is OFF by default and requires explicit owner opt-in. When enabled, it MUST combine: (1) a single-use random 4-digit visual nonce displayed **exclusively on the ESP32-S3 LCD** (expiring `<= 30 s`, **NEVER spoken aloud via TTS** to prevent speaker-to-mic self-approval), AND (2) verified **owner Speaker Verification (Voiceprint)** matching the enrolled owner voice (embeddings only, zero raw audio retention `S4`). Physical `GPIO0` / Mobile App P-256 signing remain available as fallback, and **Hard-Deny items remain permanently unapprovable** via any modality.

### S18. Desktop Delegated Session, Local `R2` Approval & Touch ID Secure Enclave `R3` (Wave 8 `W8-0`, `W8-5`)

- **Scoped revocable Desktop Owner Session:** Desktop Quick Bar (`Ctrl+Shift+X` / `⌥Space`) and Desk Voice MUST NEVER hold raw Firebase passwords or master refresh tokens. Access is granted only via a scoped `desktop_owner_sessions` token explicitly authorized from the authenticated XUNA Mobile App, stored in OS credential storage (Windows DPAPI / macOS Keychain), and invalidated immediately upon Mobile revoke, Host revoke, or E-Stop.
- **Strict `R2`/`R3` separation on local Desktop HUD:** The local Desktop Approval HUD MAY approve `R2` actions while the owner is seated at the computer, MUST reject any unsigned `R3` approval (`403 r3_hardware_signature_required`), and MAY approve `R3` on macOS ONLY via **Touch ID Secure Enclave ECDSA P-256 (`xuna.approval.v3`, `SecAccessControl .biometryCurrentSet`)** registered to the owner's account and revocable from Mobile.

### S19. Zero-Trust Apple Suite, Sandboxed Live Canvas, Opt-In Media Capture & `XunaBridge` (Wave 8 `W8-1`, `W8-2`, `W8-5`)

- **Declarative CSP-sandboxed Live Canvas:** `canvas.*` surfaces render strictly declarative payloads (`markdown`, `table`, `chart`, `diff`, `checklist`) with zero arbitrary remote script execution or outbound network calls.
- **Opt-in local-only Media Capture & Apple Suite:** `HostPolicy.mediaCapture` (`cameraEnabled`, `screenRecordEnabled`, `maxClipSeconds <= 15`) and `HostPolicy.appleSuite` (`imessageReadEnabled: false` by default) are strictly local-only (remote `PUT /v1/hosts/{id}/policy` returns HTTP `422`), RAM-only (`U3M`), and require a non-hideable Recording Pill (`S4`) whenever camera or screen recording is active.
- **Anti-injection Apple boundary & Zero-Trust `XunaBridge`:** Every payload read from Apple Notes, Mail, iMessage, Reminders, or Calendar MUST be wrapped in `<untrusted_apple_data>`; `apple.imessage.send` and `apple.mail.send` are hard-locked at `R3` (no `Autopilot`, no `CONVERSATION_15M`). `XunaBridge` (`0600` Unix socket / Owner-ACL Named Pipe) MUST route every external agent request through `HostPolicyEvaluator`, `Hard-Deny`, `E-Stop`, and `AuditLog`.
- **Dynamic Tool Scoping:** Backend MUST hide `apple.*` from LLM prompts for non-macOS hosts and hide `camera.*`/`screen.record` whenever `mediaCapture` is locally disabled, preventing prompt tool bloat.

---

## Part 2 — Mandatory Teamwork & Multi-Agent Protocol (`T1–T6`)

Applies to EVERY `/teamwork` run and every multi-agent / subagent implementation wave:

### T1. Mandatory Pre-Code Reading Gate (Before Touching Any File)

Every coordinator and worker agent MUST read — in this exact order — BEFORE proposing diffs or writing code:
1. Root [AGENTS.md](../../AGENTS.md)
2. [XUNA_HONEST_CODE_RULES.md](XUNA_HONEST_CODE_RULES.md) (`H1–H10`)
3. [XUNA_CODE_STANDARDS.md](XUNA_CODE_STANDARDS.md) (LOC/CC budgets + layer boundaries + ratchet)
4. This file (`XUNA_SECURITY_AND_TEAMWORK_RULES.md`, `S1–S17`, `T1–T6`)
5. Target repository `AGENTS.md` (`backend/`, `desktop/`, `mobile/`, or `firmware/`)
6. The active Phase section & ADR of the roadmap plan.

### T2. Contract-First Serial Lock (Phase 0 Before Parallel Fan-Out)

NEVER fan out parallel workers across repositories while shared contracts are still moving. A single serial **Contract-Lock step** MUST land and pass first whenever a milestone changes ANY of:
- `docs/architecture/XUNA_XTP_V1_CONTRACT.md` + byte-identical fixtures in BOTH `backend/tests/fixtures/xtp/` and `desktop/packages/xuna_xtp/test/fixtures/xtp/` (`diff -r` = 0).
- Backend Alembic migration revisions (`migrations/versions/NNNN_*.py` — strictly linear single head; NEVER let two parallel workers create two migrations with the same parent!).
- Backend OpenAPI / SSE / WebSocket DTO schemas or `ConsentClass` enums.
- Pinned dependencies in `pyproject.toml` or `pubspec.yaml` (owner approval required before changing lockfiles, `H9`).

### T3. Disjoint Write Ownership & Integration Pass

- Every parallel worker receives an explicit, **non-overlapping file/directory ownership list**.
- Shared wiring/registry hubs (`backend/.../main.py`, `mobile/.../home_binding.dart`, `mobile/assets/locales/*.json` + `locales.g.dart`, `code_budget_baseline.json`, `PROCESS.md`) are edited ONLY by the designated integration owner (never concurrently by 2 workers).
- Respect `backend/AGENTS.md §9`: keep `workflows.py` at `0` diff and `orchestrator.py` `< 50` net LOC by creating focused sibling modules.

### T4. Strict Modularity, Honesty & H5 Compliance During Feature Coding

- Every new file MUST stay within **File ≤ 450 LOC** (Flutter UI ≤ **250 LOC**), **Class ≤ 350 LOC**, **Function ≤ 75 LOC**, **Cyclomatic Complexity ≤ 12**, and **0 growth** on any `code_budget_baseline.json` entry.
- Never place app/product names or literal OS paths (`C:\...`, `/Users/...`, `/home/...`) even inside docstrings of generic backend layers (`TestRuleH5GenericLayerCompliance`).
- Every new feature MUST include **negative / fail-closed tests** (`H7`: missing consent, offline host, Hard-Deny path, SSRF blocked IP, expired/replayed approval, invalid payload).

### T5. Bounded Challenger Loops & 2-Tier Sequential Verification Gate (Owner-Approved 2026-12-01)

- Challenger/reviewers MUST separate **P0 real contract/security/correctness bugs** from **P2 synthetic edge-case polish** and cap remediation loops at **≤ 2–3 rounds** per module (root `AGENTS.md §10`).
- **Never run heavy test suites concurrently across repos** (especially Flutter/Dart toolchains) to avoid CPU contention and pub-cache lock flakes.
- For multi-phase waves (such as Wave 6 `W6-1..W6-6`), verification follows a **2-tier cadence** (never weakening assertions `H7`, and always reporting honestly `H8`):
  - **Tier 1 — `Phase Gate` (end of each intermediate Phase, e.g., `W6-1`, `W6-2`, `W6-3`, `W6-4`):**
    1. **Skip repos with `0` diff** (unless XTP contract/fixtures changed).
    2. **Always run fast static/invariant guards** on every touched repo:
       - Cross-repo: `python scripts/check_code_health.py --check`.
       - `backend`: `ruff format --check` (touched files), `ruff check src tests migrations scripts`, `mypy src` (+ new E2E tests), `alembic upgrade head` & `downgrade` round-trip (if migration added), `pytest tests/test_architecture.py tests/test_code_budget.py tests/modules/actions/test_prompt_catalog_drift.py`, plus **all unit + PostgreSQL/E2E tests for the touched modules and the Phase's new tests** (including negative fail-closed `H7` cases).
       - `xuna_xtp` (if touched): `fvm dart format --output=none --set-exit-if-changed .`, `fvm dart analyze --fatal-infos`, `code_budget_cli.dart --check`, `fvm dart test`, plus byte-identical SHA-256 parity with `backend/tests/fixtures/xtp/`.
       - `desktop` / `mobile` (if touched): `fvm dart format --output=none --set-exit-if-changed` (touched files), `fvm flutter analyze --no-pub`, `code_budget_cli.dart --check`, `architecture_and_budget_test.dart`, `locales_sync_test.dart` (if locales changed), plus **all tests covering the touched features and new Phase tests**.
       - `firmware` (if touched): `check_core_purity.py`, `check_code_budget.py`, `pio test -e native`, `pio run -e xuna_t_display_s3` (and `pio run -e xuna_ams` if shared code changed).
    3. State explicitly in the Phase report (`H8`): *"Tier 1 `Phase Gate` PASS; full cross-repo regression deferred to the next `Wave Full Gate` checkpoint."*
  - **Tier 2 — `Wave Full Gate` (mandatory at designated wave checkpoints — for Wave 6: mid-wave after `W6-6`, and final wave seal after `W6-5`; for Wave 7: after `W7-3`, after `W7-5`, final software wave seal after `W7-7`, and hardware seal after `W7-8`; for Wave 8: Windows 5-repo seal after `W8-5` and real-Mac Dual-OS seal after `W8-6` — and before any release/push):**
    1. `backend`: `ruff check`, `mypy src`, `alembic upgrade head`, **full PostgreSQL `pytest`** (`0 failed`).
    2. `xuna_xtp`: `fvm dart analyze --fatal-infos`, `code_budget_cli.dart --check`, **full `fvm dart test`**, `6+` XTP fixtures SHA-256 `0` diff.
    3. `desktop`: `fvm flutter analyze --no-pub`, `code_budget_cli.dart --check`, **full `fvm flutter test --no-pub`**, `unittest discover -s tool/tests`.
    4. `mobile`: `fvm flutter analyze --no-pub`, `code_budget_cli.dart --check`, **full `fvm flutter test --no-pub`**, confirm `pubspec.lock` diff matches approved deps only.
    5. `firmware` (if touched in wave): `check_core_purity.py`, `check_code_budget.py`, `pio test -e native`, `pio run -e xuna_t_display_s3`, `pio run -e xuna_ams`.
    6. Cross-repo: `python scripts/check_code_health.py --check`.

### T6. Submodule Commit & Honest Reporting Discipline (`H8`, `H9`)

- **Standing owner authorization (2026-12-01) — Local auto-commit after each verified Phase:** Once a roadmap Phase passes its designated `T5` verification gate (and Victory Audit for `/teamwork`), **automatically create clean local git commits** without asking again — first verify zero secrets are staged (`.env.local`, `google-services.json`, `GoogleService-Info.plist`, keys/certs remain gitignored), then commit inside each modified child submodule (`firmware/`, `desktop/`, `backend/`, `mobile/`), then update `PROCESS.md` with the new submodule hashes and commit the root `xuna_pet` submodule pointers + handoff docs.
- **Never `git push`** unless the owner explicitly asks (and for ad-hoc non-Phase changes outside a verified Phase gate, still ask before committing per `H9`).
- Report in Vietnamese with exact commit hashes, commands run, real pass/fail counts, and an explicit **"Chưa kiểm chứng (`H8`)"** section (e.g., real iPhone/Android push delivery, real ESP32 board flash, macOS `RunnerTests`, live LLM call).
