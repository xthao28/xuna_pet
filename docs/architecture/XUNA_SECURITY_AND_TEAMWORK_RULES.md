# XUNA Security, Privacy & Teamwork Execution Rules (`S1–S7`, `T1–T6`)

Status: **Approved by the owner on 2026-11-27 (`D9`).** Applies to every coding agent (Claude Code, Codex, Cursor, Copilot, Antigravity, Gemini, …) and every engineer across `xuna_pet`, `backend/`, `desktop/` (`packages/xuna_xtp`), `mobile/`, and `firmware/`.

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
  - Minimum schedule interval (`>= 15 minutes`), bounded steps per run (`<= 15`), per-owner daily run/token cap.
  - **Circuit breaker:** automatically pause a schedule after `3` consecutive failures and notify the owner once.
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

---

## Part 2 — Mandatory Teamwork & Multi-Agent Protocol (`T1–T6`)

Applies to EVERY `/teamwork` run and every multi-agent / subagent implementation wave:

### T1. Mandatory Pre-Code Reading Gate (Before Touching Any File)

Every coordinator and worker agent MUST read — in this exact order — BEFORE proposing diffs or writing code:
1. Root [AGENTS.md](../../AGENTS.md)
2. [XUNA_HONEST_CODE_RULES.md](XUNA_HONEST_CODE_RULES.md) (`H1–H10`)
3. [XUNA_CODE_STANDARDS.md](XUNA_CODE_STANDARDS.md) (LOC/CC budgets + layer boundaries + ratchet)
4. This file (`XUNA_SECURITY_AND_TEAMWORK_RULES.md`, `S1–S7`, `T1–T6`)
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

### T5. Bounded Challenger Loops & Sequential Verification Gate

- Challenger/reviewers MUST separate **P0 real contract/security/correctness bugs** from **P2 synthetic edge-case polish** and cap remediation loops at **≤ 2–3 rounds** per module (root `AGENTS.md §10`).
- Run heavy final test suites **sequentially** (never in parallel across repos) to avoid CPU contention flakes:
  1. `backend`: `ruff format --check`, `ruff check`, `mypy src`, `alembic upgrade head`, PostgreSQL `pytest` (including `test_architecture.py`, `test_code_budget.py`, `test_prompt_catalog_drift.py`).
  2. `xuna_xtp`: `fvm dart format --output=none --set-exit-if-changed .`, `fvm dart analyze --fatal-infos`, `fvm dart test`.
  3. `desktop`: `fvm flutter analyze --no-pub`, `fvm flutter test --no-pub`.
  4. `mobile`: `fvm flutter analyze --no-pub`, `fvm flutter test --no-pub`, confirm `pubspec.lock` diff matches approved deps only.
  5. `firmware` (if touched): `check_core_purity.py`, `check_code_budget.py`, `pio test -e native`, `pio run -e xuna_t_display_s3`, `pio run -e xuna_ams`.
  6. Cross-repo: `python scripts/check_code_health.py --check`.

### T6. Submodule Commit & Honest Reporting Discipline (`H8`, `H9`)

- Never commit or push unless the owner explicitly asks.
- When committing, commit inside each modified child submodule first, then update the root `xuna_pet` submodule pointer + handoff docs (`PROCESS.md`, `PLAN.md`, `CHANGELOG.md`).
- Report in Vietnamese with exact commands run, real pass/fail counts, and an explicit **"Chưa kiểm chứng (`H8`)"** section (e.g., real iPhone/Android push delivery, real ESP32 board flash, macOS `RunnerTests`, live LLM call).
