# ADR-0043: Sandboxed Live Canvas (`canvas.*`), Opt-In Camera & Screen Clip (`camera.*`, `screen.record`) & Dynamic Tool Scoping (`W8-1`, `S19`)

- **Date:** 2026-12-03
- **Status:** Approved (`W8-D2`, `W8-D5`, `W8-D6`, `S3`, `S4`, `S19`, `H1–H10`, `T1–T6`) — Stage 0 Contract Lock
- **Extends:** [ADR-0012](ADR-0012-host-actions.md), [ADR-0013](ADR-0013-host-identity-and-sessions.md), [ADR-0019](ADR-0019-draft-workspace-and-effect-bound-approval.md), [ADR-0023](ADR-0023-multimodal-chat-and-hardened-document-parsing.md), [ADR-0032](ADR-0032-sota-hybrid-control-engine-and-local-bridges.md), [ADR-0035](ADR-0035-zero-trust-desktop-mcp-client-and-safe-skills.md), [ADR-0038](ADR-0038-control-os-v2-windows-hardening-and-presence-wol.md)
- **Plan reference:** [XUNA Wave 8 Plan — Phase `W8-1`](../roadmap/XUNA_WAVE8_APEX_OS_PLAN_2026-12-03.md)

---

## 1. Context

Phase `W8-1` closes Gaps #2 and #3 in the Wave 8 Apex OS roadmap while preserving XUNA's Zero-Trust, privacy-first, and honest-code guarantees (`H1–H10`, `S3`, `S4`, `S19`):

1. **Sandboxed Live Canvas (`canvas.*`):** Owners need rich interactive visual surfaces (Markdown briefs, structured tables, charts, interactive checklists that feed selections back to XUNA, and two-column `DraftWorkspace` diffs with Apply/Undo actions) without embedding an arbitrary web runtime, executing untrusted JavaScript, or making outbound network calls (`S19`).
2. **Opt-In Camera & Screen Clip (`camera.*`, `screen.record`):** Owners who explicitly opt in at the physical computer should be able to let XUNA inspect a single camera snapshot (`camera.snap`) or a short bounded clip (`camera.clip`, `screen.record`, `<= 15 s`) strictly in RAM (`U3M`, `S3`), with a non-hideable active Recording Pill (`S4`), while keeping camera and screen recording **OFF by default** and impossible to turn on remotely (`S19`).
3. **Dynamic Tool Scoping (`W8-D6`, `S19`):** To prevent LLM tool bloat and avoid tempting the model with disabled privacy tools, `camera.*` and `screen.record` MUST be completely hidden from the LLM catalog (`build_tool_catalog` and `tool_search`/`tool_describe`/`tool_invoke`) whenever `HostPolicy.mediaCapture` disables them locally on the target host.

---

## 2. Scope & Freeze Invariants (`T2`, `H9`)

- **Database migration:** `0` new Alembic migrations (Alembic HEAD remains at `0037_desktop_delegated_sessions.py`).
- **Zero new dependencies (`W8-D5`, `H9`):** `0` changes to `backend/pyproject.toml`, `desktop/pubspec.*`, `desktop/packages/xuna_xtp/pubspec.*`, `mobile/pubspec.*`, and `firmware/platformio.ini`. Windows camera/screen capture uses existing OS Win32/GDI + Media Foundation (`mfplat.lib`, `mf.lib`, `mfreadwrite.lib`, `mfuuid.lib`) headers already linked/available in the Windows SDK.
- **Zero-Diff guards:** `firmware/` (`0` diff), `backend/src/xuna_backend/modules/actions/application/workflows.py` (`0` diff), `orchestrator.py` (`< 50` net LOC; target `0` diff), and `+0` baseline growth across every `code_budget_baseline.json` (including `desktop/windows/runner/xuna_host_plugin.cpp` `<= 798` LOC).
- **XTP fixture parity:** `12/12` files byte-identical (SHA-256 `0` mismatch) between `backend/tests/fixtures/xtp/` and `desktop/packages/xuna_xtp/test/fixtures/xtp/` (adds `canvas_media_frames.json` and extends `policy_frames.json`).
- **Code budgets:** File `<= 450` LOC (Flutter UI `<= 250` LOC), Class `<= 350` LOC, Function `<= 75` LOC, CC `<= 12`.

---

## 3. Contract Decisions

### 3.1 Local-Only `HostPolicy.mediaCapture` (`W8-D2`, `S19`)
- Stored strictly in local `host-policy.json` under `"mediaCapture"`:
  ```json
  {
    "cameraEnabled": false,
    "screenRecordEnabled": false,
    "maxClipSeconds": 15
  }
  ```
- Defaults to fail-closed disabled: `cameraEnabled = false`, `screenRecordEnabled = false`, `maxClipSeconds = 15` (integer bounded strictly to `1..15`).
- **Remote write rejection (`-32602` / HTTP `422`):** Both XTP `xuna/set_policy` and backend `PUT /v1/hosts/{hostId}/policy` strictly reject `mediaCapture`, `media_capture`, `mediaCaptureStatus`, `media_capture_status`, `cameraEnabled`, `camera_enabled`, `screenRecordEnabled`, `screen_record_enabled`, `maxClipSeconds`, and `max_clip_seconds`.
- **Sanitized read-only status projection:** `xuna/get_policy` NEVER emits the raw local key `mediaCapture` (rejected with `-32602` if leaked). It MAY emit an optional read-only object `mediaCaptureStatus` with exact keys `{cameraEnabled: bool, screenRecordEnabled: bool, maxClipSeconds: int (1..15)}` — zero camera device IDs, paths, or secrets — so Mobile `HostPolicySection` can render an honest read-only status card and Backend can verify scoping.
- Desktop `HostPolicyStore` / `XtpSessionClient` preserves local `mediaCapture` across remote `xuna/set_policy` writes and emits `notifications/tools/list_changed` whenever `cameraEnabled`, `screenRecordEnabled`, or `maxClipSeconds` changes locally.

### 3.2 Sandboxed Live Canvas (`canvas.*`, `ToolFamily.host`, `R1`, `S19`)
- Prefix `canvas.` maps to `ToolFamily.host` (covered by the default desktop `host` `R1` grant).
- Four tools (all `R1`, `observes: false`, `reversible: true`, `additionalProperties: false` on both `inputSchema` and `outputSchema`, strictly compliant with `SchemaValidator`):
  1. `canvas.present` (`idempotent: false`): required `title` (`1..120`), `surfaceKind` (`markdown|table|chart|diff|checklist`), `payloadJson` (`2..24576`); optional `canvasId` (`^[a-zA-Z0-9_-]{1,64}$`), `draftId` (`^draft_[a-zA-Z0-9_-]{1,48}$`, allowed only when `surfaceKind == "diff"`). Returns `{canvasId, surfaceKind, revision, visible}`.
  2. `canvas.update` (`idempotent: false`): required `canvasId`, `surfaceKind`, `payloadJson`; optional `title`, `draftId`, `replace` (`bool`). Returns `{canvasId, surfaceKind, revision, visible}`.
  3. `canvas.close` (`idempotent: true`): optional `canvasId`. Returns `{closed, canvasId?}`.
  4. `canvas.snapshot` (`idempotent: true`): optional `canvasId`. Returns `{visible, revision, canvasId?, title?, surfaceKind?, stateJson? (<= 12288)}` within the `16 KiB` ordinary `structuredContent` cap.
- **Declarative payload schemas & fail-closed sanitization (`S19`):**
  - `markdown`: `{"markdown": string (1..16384)}`
  - `table`: `{"columns": [string] (1..20), "rows": [[string]] (0..200)}`
  - `chart`: `{"chartType": "bar"|"line"|"pie", "labels": [string] (1..32), "values": [number] (same length), "unit"?: string (1..24)}`
  - `diff`: `{"filePath": string (1..260), "beforeText": string (0..10000), "afterText": string (0..10000), "canApply"?: bool, "canUndo"?: bool}`
  - `checklist`: `{"items": [{"id": "^[a-zA-Z0-9_-]{1,32}$", "label": string (1..160), "checked": bool}] (1..100)}`
  - **Strict injection & external-network refusal (`invalid_args` / `canvas_payload_rejected`):** Every string field in `title` and decoded `payloadJson` is recursively checked and rejected if it contains raw dangerous HTML/embed tags (`<script`, `</script`, `<iframe`, `<object`, `<embed`, `<applet`, `<svg`, `<math`, `<style`, `<link`, `<meta`, `<base`, `<form`, `<img`, `<video`, `<audio`, `<source`), dangerous URI schemes (`javascript:`, `vbscript:`, `data:text/html`, `data:image/svg`, `blob:`), inline HTML event handlers (`\bon[a-z]{2,20}\s*=`), external/network URLs (`http://`, `https://`, `ws://`, `wss://`, `ftp://`, `file://`, or protocol-relative `//`), CSS `expression(` / `url(` / `@import`, or NUL bytes (`\x00`).
  - Desktop renders Canvas purely with native Flutter widgets (zero WebView, zero JS runtime, zero network image loaders).

### 3.3 Opt-In Camera & Screen Clip (`camera.*`, `screen.record`, `ToolFamily.screen`, `S3`, `S4`, `S19`)
- Prefix `camera.` maps to `ToolFamily.screen` (alongside `screen.record`), reusing `_MEDIA_SC_FAMILIES` (`448 KiB` `structuredContent` ceiling for `dataBase64` media responses).
- Four tools:
  1. `camera.list` (`R1`, `observes: false`, `reversible: true`, `idempotent: true`): empty input; returns `{cameras: [{cameraId, name, isDefault}] (max 16)}`. Denied with `media_capture_disabled` when `cameraEnabled == false`.
  2. `camera.snap` (`R2`, `observes: true`, `reversible: true`, `idempotent: true`): optional `cameraId` (`1..128`), `maxEdge` (`320..1280`), `quality` (`30..90`). Returns `{mimeType: "image/jpeg", width, height, sizeBytes (1..327680), sha256, dataBase64 (<= 442368), cameraId?, ramOnly: true}`.
  3. `camera.clip` (`R2`, `observes: true`, `reversible: true`, `idempotent: false`): required `durationSeconds` (`1..15`), optional `cameraId`, `fps` (`1..5`), `maxEdge` (`320..1024`). Returns `{mimeType, durationMs (100..15000), frameCount (1..30), width, height, sizeBytes (1..327680), sha256, dataBase64, cameraId?, ramOnly: true}`.
  4. `screen.record` (`R2`, `observes: true`, `reversible: true`, `idempotent: false`): required `durationSeconds` (`1..15`), optional `fps` (`1..5`), `maxEdge` (`320..1280`), `displayIndex` (`0..7`). Returns `{mimeType, durationMs (100..15000), frameCount (1..30), width, height, sizeBytes (1..327680), sha256, dataBase64, ramOnly: true}`.
- **Security, Consent & Privacy Invariants (`S3`, `S4`, `S19`, `H1`, `H2`, `H3`):**
  - **Excluded from `TrustPreset.autopilot` and `CONVERSATION_15M`:** `camera.snap`, `camera.clip`, and `screen.record` ALWAYS require explicit per-call `R2` `once` owner approval (`approval_required` / `r2_once_only`).
  - **Local policy supremacy:** When `cameraEnabled == false`, all `camera.*` calls fail closed (`denied` / `media_capture_disabled`). When `screenRecordEnabled == false`, `screen.record` fails closed (`denied` / `media_capture_disabled`). When `durationSeconds > mediaCapture.maxClipSeconds` or `> 15`, fails closed (`invalid_args` / `clip_duration_exceeded`).
  - **Consent `U3M` (`ConsentClass.CONVERSATION_MEDIA`) & RAM-only (`S3`):** Backend rejects `camera.snap`, `camera.clip`, and `screen.record` with `denied` / `u3m_consent_required` whenever the owner has not granted `U3M`, strips raw `dataBase64` from tool JSON history (never persisted to DB, disk, or logs), and wipes buffers after turn processing.
  - **Non-hideable Recording Pill (`S4`) & E-Stop:** Desktop MUST activate a non-dismissible Recording Pill before starting camera or screen capture and keep it visible until capture finishes or cancels; E-Stop or cancel immediately aborts capture (`capture_cancelled`) and wipes native/Dart RAM buffers (`SecureZeroMemory` / zero-fill).
  - **Honest Hardware Failures (`H1`, `H2`, `H3`):** Missing cameras, unavailable drivers, or non-Windows platforms without native media capture drivers fail closed (`camera_unavailable`, `camera_not_found`, `screen_record_unavailable`, `platform_unsupported`) — never return blank or synthetic images.

### 3.4 Dynamic Tool Scoping (`W8-D6`, `S19`)
- Desktop `buildHostToolManifest()` advertises `camera.*` with `permission: granted` ONLY when `HostPolicy.mediaCapture.cameraEnabled == true` (else `denied`) and `screen.record` with `permission: granted` ONLY when `HostPolicy.mediaCapture.screenRecordEnabled == true` (else `denied`).
- Backend `is_tool_granted()` / `collect_eligible_host_tools()` hides `camera.*` and `screen.record` completely from LLM catalogs (both direct specs and `tool_search`/`tool_describe`/`tool_invoke`) unless:
  1. The host descriptor declares `permission == ToolPermissionState.GRANTED`, AND
  2. If cached `HostTwin.media_capture_status` is known for that host, the corresponding flag (`camera_enabled` / `screen_record_enabled`) is `True`, AND
  3. For `camera.snap`, `camera.clip`, and `screen.record`, `U3M` (`conversation_media_consent`) is active.
- `canvas.*` remains available to any desktop host advertising it under the `host` `R1` grant.

---

## 4. Consequences

- **Zero-Script Interactive Surfaces:** Live Canvas provides rich tables, charts, checklists, Markdown, and 2-column `DraftWorkspace` diffs with zero WebView attack surface.
- **Zero Covert Capture:** Camera and screen recording default OFF locally, cannot be enabled remotely, stay hidden from the LLM when disabled, require per-call `R2` `once` approval + `U3M`, display a non-hideable Recording Pill, and wipe RAM immediately after capture.
- **Honest Cross-Platform Scope (`H8`):** Native MediaFoundation/GDI capture is implemented and compiled on Windows in `W8-1`; macOS native capture verification remains tracked under `W8-6`.
