# ADR-0044: Zero-Trust Native Apple Suite (`apple.*`) & Curated Capabilities Pack (`W8-2`, `S19`)

- **Date:** 2026-12-03
- **Status:** Approved (`W8-D3`, `W8-D5`, `W8-D6`, `S19`, `H1–H10`, `T1–T6`) — Stage 0 Contract Lock
- **Extends:** [ADR-0012](ADR-0012-host-actions.md), [ADR-0013](ADR-0013-host-identity-and-sessions.md), [ADR-0018](ADR-0018-power-user-shell-and-direct-fs.md), [ADR-0019](ADR-0019-draft-workspace-and-effect-bound-approval.md), [ADR-0021](ADR-0021-declarative-capability-adapters-and-foundry.md), [ADR-0035](ADR-0035-zero-trust-desktop-mcp-client-and-safe-skills.md), [ADR-0043](ADR-0043-sandboxed-live-canvas-and-opt-in-media-capture.md)
- **Plan reference:** [XUNA Wave 8 Plan — Phase `W8-2`](../roadmap/XUNA_WAVE8_APEX_OS_PLAN_2026-12-03.md)

---

## 1. Context

Phase `W8-2` closes Gap #1 in the Wave 8 Apex OS roadmap with two complementary, Zero-Trust pillars:

1. **Zero-Trust Native Apple Suite (`apple.*`, macOS-only):** Owners on macOS want XUNA to read and manage personal notes, reminders, calendar events, local mail, Spotlight search, and Messages without falling back to brittle GUI scraping or arbitrary shell scripts. Because these personal surfaces contain untrusted external content (incoming emails, messages, shared notes) and irreversible outbound channels (Mail send, iMessage send), every read MUST be isolated inside `<untrusted_apple_data>`, every module MUST default **OFF** in local-only `HostPolicy.appleSuite`, non-macOS hosts MUST fail closed honestly (`platform_unsupported`) while keeping `apple.*` completely hidden from LLM prompts via Dynamic Tool Scoping (`W8-D6`), and outbound sends MUST be permanently hard-locked at **`R3`**.
2. **Curated Capabilities Pack (`desktop/assets/capabilities/`, Cross-OS Windows & macOS):** Extends `ADR-0021` purely with 5 declarative, argv-only JSON manifests (`pdf_extract_summary.json`, `archive_pack_draft.json`, `csv_stats_draft.json`, `markdown_export_draft.json`, `media_probe_info.json`) that stage outputs inside `DraftWorkspace` with zero shell invocation, zero per-app hardcoding in generic engine/backend layers (`H5`), and zero new package dependencies (`H9`).

---

## 2. Scope & Freeze Invariants (`T2`, `H9`)

- **Database migration:** `0` new Alembic migrations (Alembic HEAD remains at `0037_desktop_delegated_sessions.py`).
- **Zero new dependencies (`W8-D5`, `H9`):** `0` changes to `backend/pyproject.toml`, `desktop/pubspec.*`, `desktop/packages/xuna_xtp/pubspec.*`, `mobile/pubspec.*`, and `firmware/platformio.ini`. (`desktop/pubspec.yaml` already bundles `assets/capabilities/`.)
- **Zero-Diff guards:** `firmware/` (`0` diff), `backend/src/xuna_backend/modules/actions/application/workflows.py` (`0` diff), `orchestrator.py` (`< 50` net LOC; target `0` diff), and `+0` baseline growth across every `code_budget_baseline.json` (including `desktop/macos/Runner/XunaHostPlugin.swift` and `desktop/packages/xuna_xtp/lib/src/schemas/core_types.dart`).
- **XTP fixture parity:** `13/13` files byte-identical (SHA-256 `0` mismatch) between `backend/tests/fixtures/xtp/` and `desktop/packages/xuna_xtp/test/fixtures/xtp/` (adds `apple_suite_frames.json` and extends `policy_frames.json`).
- **Code budgets:** File `<= 450` LOC (Flutter UI `<= 250` LOC), Class `<= 350` LOC, Function `<= 75` LOC, CC `<= 12` (including Swift files scanned by `desktop/test/code_budget_cli.dart`).
- **Honest platform boundary (`H8`):** Swift macOS implementation (`XunaHostPlugin+AppleSuite.swift` + `RunnerAppleSuiteTests.swift`) is authored and statically checked against code budgets during `W8-2` on Windows 11; real Xcode compilation and macOS execution occur on real Mac hardware in `W8-6`.

---

## 3. Contract Decisions

### 3.1 Three-Segment `apple.<module>.<action>` Tool Naming (`ToolFamily.app`)
- XTP v1 tool name syntax extends backward-compatibly from `^[a-z]+\.[a-z_]+$` to:
  `^(?:apple\.[a-z_]+\.[a-z_]+|(?!apple\.)[a-z]+\.[a-z_]+)$`
- All 16 `apple.*` tools belong to `ToolFamily.app` (`app`).
- OpenAI-compatible function-name conversion maps `.` ↔ `__` deterministically (`apple.notes.search` ↔ `apple__notes__search`, max 28 chars `<= 64`). Any non-`apple.` 3-segment name (e.g., `media.a.b`) or 2-segment `apple.foo` is rejected fail-closed.

### 3.2 Local-Only `HostPolicy.appleSuite` & Read-Only `appleSuiteStatus` (`W8-D3`, `S19`)
- Stored strictly in local `host-policy.json` under `"appleSuite"`:
  ```json
  {
    "notesEnabled": false,
    "remindersEnabled": false,
    "calendarEnabled": false,
    "mailEnabled": false,
    "spotlightEnabled": false,
    "imessageReadEnabled": false,
    "imessageSendEnabled": false
  }
  ```
- Every flag defaults to **`false`** (fail-closed, local opt-in only).
- **Remote write rejection (`-32602` / HTTP `422`):** Both XTP `xuna/set_policy` and backend `PUT /v1/hosts/{hostId}/policy` strictly reject all 18 camelCase/snake_case keys: `appleSuite`, `apple_suite`, `appleSuiteStatus`, `apple_suite_status`, `notesEnabled`, `notes_enabled`, `remindersEnabled`, `reminders_enabled`, `calendarEnabled`, `calendar_enabled`, `mailEnabled`, `mail_enabled`, `spotlightEnabled`, `spotlight_enabled`, `imessageReadEnabled`, `imessage_read_enabled`, `imessageSendEnabled`, `imessage_send_enabled`.
- **Sanitized read-only wire projection (`xuna/get_policy`):** `xuna/get_policy` MUST NEVER emit `"appleSuite"` or `"apple_suite"` (`-32602` / `policy_blocked` if leaked). It MAY emit an optional read-only `"appleSuiteStatus"` object containing **exact 7 boolean keys** (`notesEnabled`, `remindersEnabled`, `calendarEnabled`, `mailEnabled`, `spotlightEnabled`, `imessageReadEnabled`, `imessageSendEnabled`) — zero paths, email addresses, handles, or account secrets — so Mobile `HostPolicySection` can render a read-only status card for macOS hosts and Backend can enforce Dynamic Tool Scoping.
- Desktop preserves local `appleSuite` verbatim across remote `xuna/set_policy` writes and emits `notifications/tools/list_changed` whenever any local `appleSuite` toggle changes.

### 3.3 The 16 Native Apple Suite Tools (`apple_suite_frames.json`)

All schemas enforce `"additionalProperties": false`, pass backend `SchemaValidator`, and stay within the `16 KiB` ordinary `structuredContent` cap. All 9 read/list/search tools set `observes: true` (requiring active `U5` consent) and `untrusted: true` in `outputSchema`.

1. **Notes (`notesEnabled`):** `apple.notes.search` (`R1`), `apple.notes.read` (`R1`), `apple.notes.upsert` (`R2`; `append`/`replace` require explicit `noteId`, failing closed `missing_ref` if omitted per `H3`).
2. **Reminders (`remindersEnabled`):** `apple.reminders.list` (`R1`), `apple.reminders.create` (`R2`), `apple.reminders.complete` (`R2`).
3. **Calendar (`calendarEnabled`):** `apple.calendar.list_events` (`R1`), `apple.calendar.create_event` (`R2`).
4. **Mail (`mailEnabled`):** `apple.mail.search_local` (`R1`), `apple.mail.read` (`R1`), `apple.mail.create_draft` (`R2`), **`apple.mail.send` (`R3` hard-locked)**.
5. **Spotlight (`spotlightEnabled`):** `apple.spotlight.search` (`R1`, literal query validation rejecting raw `MDQuery` predicates/leading `-`, `scopeDir` vetted by `FsPathGuard` + Hard-Deny; every returned result path silently filtered against Hard-Deny in both Swift and Dart with zero match-count side channel).
6. **iMessage (`imessageReadEnabled` / `imessageSendEnabled`):** `apple.imessage.list_recent` (`R1`, SQLite `SQLITE_OPEN_READONLY` with TCC Full Disk Access check → `needs_permission` `H1`), `apple.imessage.read` (`R1`, requires explicit `chatId` `H3`), **`apple.imessage.send` (`R3` hard-locked)**.

### 3.4 Mandatory Security & Anti-Injection Invariants (`S19`, `W8-D3`, `W8-D6`, `H1–H6`)

1. **Hard-Locked `R3` Outbound Sends & Single-Use Replay Protection:** `apple.mail.send` and `apple.imessage.send` ALWAYS evaluate to `RiskTier.R3`, NEVER bypass under `TrustPreset.autopilot`, NEVER allow `ApprovalScope.CONVERSATION_15M` (`r3_requires_once_scope`), NEVER qualify for standing approval, NEVER execute inside `workflow.batch_steps` (`batch_r3_forbidden`), NEVER approve via Local `R2` Desktop HUD (`403 r3_hardware_signature_required`), and NEVER auto-run unattended or via external chat channels (`S5`, `S15`). Desktop independently tracks consumed single-use `R3`/`once` `approvalId`s and rejects replays with fresh `invocationId`s (`approval_replayed`).
2. **Indirect Prompt-Injection Boundary (`<untrusted_apple_data>`):** Backend wraps all user-data text returned by every `apple.*` tool inside `<untrusted_apple_data tool="..." untrusted="true">...</untrusted_apple_data>`, escaping XML attributes and breaking any spoofed closing tags (`</untrusted_apple_data>`, case-insensitive and whitespace-padded variants) before the result reaches the LLM.
3. **Dynamic Tool Scoping (`W8-D6`, `S19`):**
   - Desktop advertises `apple.*` with `permission: granted` ONLY when running on macOS AND the corresponding `HostPolicy.appleSuite.*Enabled` flag is `true` (on Windows/Linux `permission: unsupported` or omitted; when disabled on macOS `permission: denied`).
   - Backend hides every `apple.*` tool completely from LLM catalogs (`build_tool_catalog` and `tool_search`/`tool_describe`/`tool_invoke`) unless: (a) `host.platform == HostPlatform.MACOS`, (b) `descriptor.permission == ToolPermissionState.GRANTED`, AND (c) when `HostTwin.apple_suite_status` is cached, the module's boolean flag is `True`.
4. **Native macOS Zero-Injection Implementation (`H1`):**
   - EventKit (`EKEventStore`) checks TCC authorization status explicitly for Calendar and Reminders (`needs_permission` when denied/restricted/not determined).
   - Spotlight runs `/usr/bin/mdfind` strictly argv-only (`Process.arguments`, zero shell) and filters all Hard-Deny/secret paths before returning.
   - Notes, Mail, and iMessage send execute `/usr/bin/osascript` via `on run argv` passing every user argument solely through `Process.arguments` — **zero** string interpolation of user input into AppleScript source.
   - iMessage read opens `~/Library/Messages/chat.db` with `sqlite3_open_v2(..., SQLITE_OPEN_READONLY, nil)` and parameterized `sqlite3_bind_*` queries; unreadable/TCC-denied databases fail closed with `needs_permission` (`full_disk_access`) — never returning empty `ok` (`H1`/`H2`).
5. **Rule H5 Compliance:** Backend generic layers avoid hardcoded banned app names and OS literal paths (including inside docstrings) and rely on protocol/policy metadata (`HostPlatform.MACOS`, `AppleSuiteStatus`, `apple.*` module mapping).

### 3.5 Curated Capabilities Pack (`ADR-0021`, `desktop/assets/capabilities/`)
Five declarative JSON seed manifests (`schemaVersion: 1`, `risk: "R2"`, `requireDraftWorkspace: true`, `provenance: {kind: "seed", approved: true}`, `argv`-only, `0` shells/eval flags, strictly scoped to sanitized `DraftWorkspace` copies):
1. `pdf_extract_summary.json` (`pdftotext`)
2. `archive_pack_draft.json` (`tar`, gzip magic `1f8b`, `sourceDir` workspace-scoped inside `DraftWorkspace`)
3. `csv_stats_draft.json` (`qsv`)
4. `markdown_export_draft.json` (`pandoc --sandbox`, HTML/DOCX only — no LaTeX/PDF arbitrary file include)
5. `media_probe_info.json` (`ffprobe -protocol_whitelist file` — blocks network/concat SSRF)

---

## 4. Consequences

- **Mac Mastery with Zero-Trust Defaults:** Every macOS personal surface stays disabled until opted in locally on the Mac, stays invisible to the LLM on Windows/Linux hosts or when disabled, isolates untrusted text inside `<untrusted_apple_data>`, and enforces cryptographic `R3` approval on outbound Mail/iMessage sends.
- **Cross-OS Draft Capabilities:** Windows and macOS hosts immediately inherit 5 validated declarative capability adapters without adding dependencies or touching generic engine/backend code.
- **Honest Verification Boundary (`H8`):** Pure-Dart XTP contracts, Desktop Dart policy/handlers/UI/manifests, Backend policy/scoping/sanitization, and Mobile UI are verified on Windows 11 in `W8-2`; macOS Swift compilation and `RunnerAppleSuiteTests` execute on real Mac hardware in `W8-6`.
