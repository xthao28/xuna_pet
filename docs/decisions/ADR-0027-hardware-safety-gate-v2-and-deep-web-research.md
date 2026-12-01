# ADR-0027 — Hardware Safety Gate v2 (`XUNA_USB_SIGN_V1`, MCP Proxy, `R2` Lease, PG Coordination) & Deep Web Research

Date: 2026-12-01. **Status: Approved (owner-approved 2026-12-01: `W6-D4`, `W6-D5`, `W6-D7`, `S9` in [Wave 6 Plan](../roadmap/XUNA_WAVE6_UPGRADE_PLAN_2026-12-01.md)); Stage 0 Contract Lock (2026-12-01).** Extends [ADR-0020](ADR-0020-pet-cryptographic-cosigning-and-signed-estop.md) and [ADR-0026](ADR-0026-backend-web-grounding-and-local-hardware-safety-gate.md).

## Context

- Phase W5-5 ([ADR-0026](ADR-0026-backend-web-grounding-and-local-hardware-safety-gate.md)) delivered the baseline loopback Local Safety Gate (`127.0.0.1`), single-process volatile `InMemoryExternalGateStore`, and HTML/plain-text `web__search`/`web__fetch`.
- Four architectural gaps remain for daily desk and away-from-desk use:
  1. **Offline/low-latency USB co-signing (`W6-D4`, `S9`):** When the ESP32-S3 is plugged into the workstation via USB CDC, `R2`/`R3` approvals still require cloud/phone round-trips and fail if the workstation or phone is offline.
  2. **Multi-worker PG external gate & `R2` workflow friction (`W6-D5`, `S9`):** `InMemoryExternalGateStore` breaks across multi-worker backend deployments (`S5`), `Mobile` lacks colored Unified Diff `+`/`-` rendering, and repetitive `R2` edits inside one workspace lack a bounded temporary lease (`<= 15 minutes`).
  3. **Universal MCP interception (`W6-D7`, `S7`, `H5`):** External MCP stdio tool servers need a vendor-neutral, stdlib-only proxy that gates `tools/call` through `LocalGateServer`.
  4. **Deep Web Research (`S3`, `S6`):** `web__fetch` rejects `application/pdf`, lacks heuristic article extraction (`readability`), and lacks parallel multi-source research (`web__research`) with structured citations.
- All contracts below enforce [Honest-Code Rules `H1–H10`](../architecture/XUNA_HONEST_CODE_RULES.md), [Code Standards](../architecture/XUNA_CODE_STANDARDS.md) (`<= 450/250/350/75/12`, `+0` baseline growth), and [Security & Teamwork Rules `S1–S12`, `T1–T6`](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md).

## Decision

---

## Part A — `XUNA_USB_SIGN_V1` Binary USB CDC Co-Sign Protocol (`W6-D4`, `S9`)

### A.1 Framing & Checksum (`firmware/include/usb/UsbSignProtocol.h`, `desktop/.../usb_cosign_transport.dart`)

USB CDC (`Serial`, `115200` baud on ESP32-S3) carries both diagnostic text lines and binary `XUNA_USB_SIGN_V1` frames. Every frame uses an explicit magic preamble, bounded length, and CRC-16-CCITT so both sides ignore unrelated log lines deterministically:

```text
Offset  Size  Field        Notes
0..3    4     magic        ASCII "XUS1" (0x58, 0x55, 0x53, 0x31)
4       1     version      0x01
5       1     msgType      0x01..0x05 (see §A.2)
6..7    2     payloadLen   uint16 LE (0 <= payloadLen <= 512)
8..N    len   payload      msgType-specific binary payload
N..N+1  2     crc16        uint16 LE CRC-16-CCITT over Header[0..7] + Payload[0..len-1]
```

- **CRC-16-CCITT parameters:** polynomial `0x1021`, initial value `0xFFFF`, `refIn = false`, `refOut = false`, `xorOut = 0x0000` (golden test vector: ASCII `"123456789"` -> `0x29B1`).
- **RAM budget (`firmware/`):** `payloadLen <= 512` (max frame `522` bytes). Fixed-size static/member buffers in `UsbSignProtocol.h` + `UsbSignHandler.h` MUST stay `<= 4096` bytes total RAM with zero dynamic heap churn in `loop()` and zero hardware/Arduino dependencies in `lib/xuna_core/`.

### A.2 Message Types & Exact Payloads

| `msgType` | Name | Direction | Payload Layout (all multi-byte integers little-endian) |
|---|---|---|---|
| `0x01` | `HELLO_REQ` | Desktop -> Firmware | `0` bytes (probes USB co-signer availability; Desktop probe timeout budget `<= 150 ms`) |
| `0x02` | `HELLO_RESP` | Firmware -> Desktop | `86` bytes: `ready u8 (0|1)` \| `petId[16]` \| `generation u32 LE` \| `publicKey[65]` (zeroed if `!ready`) |
| `0x03` | `SIGN_REQUEST` | Desktop -> Firmware | `80 + summaryLen` bytes (`81..176` B): `requestId u32 LE (!= 0)` \| `nonce[32]` \| `argsSha256[32]` \| `expectedCode[6]` (6 ASCII digits `'0'..'9'`) \| `riskTier u8 (2=R2, 3=R3)` \| `ttlMs u32 LE (5000..60000)` \| `summaryLen u8 (1..96)` \| `summaryAscii[summaryLen]` (printable `0x20..0x7E`, zero secrets) |
| `0x04` | `SIGN_DECISION` | Firmware -> Desktop | `187` bytes: `requestId u32 LE` \| `decisionStatus u8 (1=APPROVED, 2=DENIED_ESTOP, 3=TIMEOUT)` \| `purpose u8 (4=Approve, 5=Stop, 0=none)` \| `nonce[32]` \| `petId[16]` \| `generation u32 LE` \| `publicKey[65]` \| `signature[64]` |
| `0x05` | `ERROR` | Firmware -> Desktop | `6 + detailLen` bytes (`6..70` B): `requestId u32 LE` \| `errorCode u8 (1=INVALID_FRAME, 2=INVALID_REQUEST, 3=INVALID_CODE, 4=BUSY, 5=NOT_READY, 6=CRYPTO_FAILED)` \| `detailLen u8 (0..64)` \| `detailAscii[detailLen]` |

### A.3 Physical Presence, Anti-Blind-Signing & Cryptographic Verification (`S9`)

1. **Firmware verification & LCD display gate (`UsbSignHandler.h`):**
   - Reject `SIGN_REQUEST` with `ERROR` (`INVALID_REQUEST` / `INVALID_CODE` / `NOT_READY` / `BUSY`) if `requestId == 0`, `riskTier not in {2, 3}`, `ttlMs` out of `[5000, 60000]`, `summaryLen` out of `[1, 96]`, non-printable ASCII in `summaryAscii`, `!identityReady` or `!signer.ready()`, another request is already `AwaitingConfirm`, OR `expectedCode != DeviceProof::cosignShortCode(nonce, argsSha256)`.
   - Reuses `DeviceProof::cosignShortCode(nonce, argsSha256)`: `be32(SHA-256("xuna.cosign.code.v1\0" | nonce[32] | argsSha256[32])[0..3]) % 1000000`.
   - Before accepting `GPIO0` / `GPIO14`, firmware MUST wake the LCD and render the 6-digit code (`XXX XXX`), risk class (`R2`/`R3`), and `summaryAscii` via `DisplayManager` / existing `F3` prompt renderer. **Silent auto-signing is strictly forbidden.**
2. **Physical button transitions:**
   - **`GPIO0` (`happy` press):** Signs `DeviceProof::message(nonce, petId, ProofPurpose::Approve, generation, DeviceProof::approvePayload(argsSha256, shortCode), 38)` via `DeviceKey` (`IDeviceSigner`) and sends `SIGN_DECISION(status=0x01 APPROVED, purpose=4, ...)`.
   - **`GPIO14` (`idle` press):** Triggers immediate E-Stop (`ProofPurpose::Stop`), signs `DeviceProof::message(nonce, petId, ProofPurpose::Stop, generation, DeviceProof::stopPayload(), 13)`, and sends `SIGN_DECISION(status=0x02 DENIED_ESTOP, purpose=5, ...)`.
   - **Expiry (`ttlMs` elapsed):** Clears pending state and sends `SIGN_DECISION(status=0x03 TIMEOUT, purpose=0, ..., publicKey=0x00*65, signature=0x00*64)` with **0 signature bytes**.
3. **Desktop verification (`usb_cosign_transport.dart`):**
   - Validates magic `"XUS1"`, version `0x01`, `payloadLen == 187`, CRC-16, exact `requestId` match, and constant-time `nonce` match.
   - When `decisionStatus == 0x01 (APPROVED)`: validates `purpose == 4`, reconstructs the 99-byte `DeviceProof` preimage (`b"xuna.proof.v1\x00" | nonce[32] | petId[16] | 0x04 | generation_u32_le | sha256(argsSha256[32] | expectedCode[6])`), verifies ECDSA P-256 `signature` against `publicKey` using `verifyP256Signature` from `package:xuna_xtp`, and verifies pinned `petId` / `publicKey` when configured. Any mismatch fails closed to `deny` (`usb_signature_invalid`).
   - When `decisionStatus == 0x02 (DENIED_ESTOP)`: triggers `EmergencyStopController` immediately (which revokes all active `R2` leases) and returns `deny` (`estop_active`) **without** falling back to Cloud/Push.
   - When `decisionStatus == 0x03 (TIMEOUT)`: returns `deny` (`approval_timeout`) **without** falling back to Cloud/Push.
   - Dual-path fallback: **ONLY** when USB serial port discovery or `HELLO_REQ`/`HELLO_RESP` fails/times out (`<= 150 ms`, no physical co-signer attached) does Desktop fall back to `GateApprovalBridge` (Cloud/Push).

---

## Part B — Desktop Safety Gate v2, `R2` Lease, Activity Console & MCP Proxy (`W6-D5`, `W6-D7`, `S7`, `S9`)

### B.1 Extended `POST /v1/safety-gate/evaluate` Contract (`gate_models.dart`)

Loopback-only (`127.0.0.1`), owner-ACL Bearer token (`safety-gate.token`), `Origin` header rejected (`403`), backward-compatible with `xuna_safety_gate_hook.py`:

- **Request (`schemaVersion: 1`, `additionalProperties: false`):**
  - Existing fields (preserved): `schemaVersion`, `clientName` (`1..64`), `kind` (`"exec" | "fs_read" | "fs_write"`, required unless `actionKind` maps cleanly to one of these), `command` (`1..4096`, required when `kind == "exec"`), `path` (`1..4096`, required when `kind in {"fs_read", "fs_write"}`), `cwd` (`1..4096`, optional), `summary` (`1..240`, optional).
  - New optional fields:
    - `requestId`: string (`1..64`, single-line)
    - `tool`: string (`1..128`)
    - `actionKind`: string (`1..32`)
    - `toolFamily`: string (`1..64`)
    - `arguments`: JSON object (serialized UTF-8 `<= 16384` bytes)
    - `workspaceRoot`: string (`1..4096`, canonicalized before `R2` lease matching)
    - `diffPreview`: optional object (`{kind: "diff", summary, snippet, truncated}`) or raw string; always sanitized by `gate_diff_builder.dart` (redacted of sensitive tokens, bounded to `<= 40` lines and `<= 2048` UTF-8 bytes with `"…"` truncation marker).
- **Response (`schemaVersion: 1`):**
  - Existing fields (preserved): `schemaVersion`, `decision` (`"allow" | "deny"`), `riskTier` (`"r1" | "r2" | "r3"`), `reason` (machine code), `auditId` (UUID).
  - New additive fields:
    - `decisionSource`: `"auto_r1" | "usb_offline" | "cloud_push" | "r2_lease" | "hard_deny" | "estop" | "error"`
    - `reasonCode`: mirrors `reason`
    - `leaseId`: optional UUID string (present when allowed by or granting an `R2` workspace lease)
    - `leaseExpiresAt`: optional RFC 3339 UTC timestamp string (present when `leaseId` is present)

### B.2 Workspace-Scoped `R2` Session Lease (`gate_session_lease.dart`, `W6-D5`, `S9`)

- **Hard bounds:**
  - `ttlSeconds`: `1..900` (`<= 15` minutes max; default `900` when granted).
  - `maxActiveLeases`: `4` (expired evicted first; oldest evicted if full).
  - **Strictly `R2`-only:** `ExecCommandClassifier` / `FsPathGuard` MUST run BEFORE lease lookup. Hard-Deny (`decision.denied == true`) and `R3` NEVER match or grant a lease.
  - **Canonicalized single `workspaceRoot`:** Resolved via `normalizeHostPath` + `realPath` at grant and lookup. Symlinks escaping `workspaceRoot`, dangling symlinks, relative paths, `..` traversal, or missing `cwd`/`workspaceRoot` fail closed.
  - **Immediate revocation:** E-Stop (`EmergencyStopController`, `GPIO14`, tray stop, or policy disable) calls `revokeAll()` synchronously.
  - **Content-free logging:** Log only `leaseId`, `ttlSeconds`, and status — never `workspaceRoot`, file paths, or commands.

### B.3 Content-Free Activity Console (`gate_activity_stream.dart`, `safety_gate_console_card.dart`)

- Bounded in-memory ring buffer (`maxEntries = 100`) emitting immutable `GateActivityEntry` records:
  `{ts: DateTime (UTC), decision: "allow"|"deny", riskTier: "r1"|"r2"|"r3", source: GateDecisionSource, durationMs: int, errorCode?: String}`.
- **Zero** command strings, file paths, workspace roots, diff snippets, arguments, or bearer tokens in memory stream or UI card (`<= 250` LOC).

### B.4 Universal MCP Safety Proxy (`desktop/tool/mcp_safety_proxy.py`, `W6-D7`, `S7`, `H5`)

- **Pure Python stdlib** (`0` third-party packages, `0` vendor/app names `H5`), newline-delimited JSON-RPC 2.0 over `stdin`/`stdout` wrapping child process `-- <cmd> [args...]`.
- Forwards non-call JSON-RPC messages (`initialize`, `tools/list`, notifications) transparently.
- Intercepts `method == "tools/call"`:
  1. Maps `params.name` and `params.arguments` into `SafetyGateRequest` (`clientName: "mcp-safety-proxy"`, `tool`, `kind` inferred from args/action without vendor names, `command`/`path`/`cwd`/`workspaceRoot`).
  2. When edit/write arguments exist (`old_string`/`new_string`, `content`, `patch`, `diff`, `edits`), builds a redacted unified diff (`<= 40` lines / `<= 2048` UTF-8 bytes) via `difflib.unified_diff` + token redaction into `diffPreview`.
  3. Calls `xuna_safety_gate_client.evaluate(payload)` (`POST http://127.0.0.1:<port>/v1/safety-gate/evaluate`).
  4. Forwards to child MCP server **ONLY** when response JSON has `decision == "allow"`.
  5. On `"deny"`, timeout, invalid JSON, missing discovery file/token, or error: **fail-closed** — returns JSON-RPC error `{"jsonrpc":"2.0","id":req_id,"error":{"code":-32001,"message":"Denied by XUNA Local Safety Gate","data":{"decision":"deny","reasonCode":...}}}` without invoking the child tool.

---

## Part C — Backend PG-Backed External Gate Coordination & `R2` Lease (`0028`, `S5`)

### C.1 Migration `0028_external_gate_coordination.py` & `ExternalGateRequestModel`

- Linear single head `0027 -> 0028` (`down_revision = "0027"`, working `downgrade()`).
- Table `external_gate_requests` (mirrored by `ExternalGateRequestModel` in `modules/actions/infrastructure/external_gate_model.py`, imported in `migrations/env.py`):
  - `request_id` (`UUID` PK), `approval_id` (`UUID` unique FK `action_approvals.approval_id` ON DELETE CASCADE), `owner_id` (`UUID` FK `owners.owner_id` ON DELETE CASCADE), `host_id` (`UUID` FK `hosts.host_id` ON DELETE CASCADE)
  - `client_name` (`String(64)`), `kind` (`String(16)`, `CK IN ('exec','fs_read','fs_write')`), `tool` (`String(128)`), `risk_tier` (`String(4)`, `CK IN ('r2','r3')`)
  - `summary_redacted` (`String(240)`), `diff_preview_json` (`JSONB` nullable), `args_sha256` (`String(64)`), `poll_token_hash` (`String(64)`)
  - `cosign_required` (`Boolean`), `cosign_nonce_hex` (`String(64)` nullable), `cosign_short_code` (`String(6)` nullable), `cosign_category` (`String(32)` nullable)
  - `status` (`String(16)`, `CK IN ('pending','approved','rejected','expired')`), `decision` (`String(8)`, `CK IN ('allow','deny')`), `reason_code` (`String(64)`), `decided_by` (`String(32)` nullable), `device_proof_json` (`JSONB` nullable)
  - `grant_r2_lease` (`Boolean`, `CK NOT grant_r2_lease OR risk_tier = 'r2'`), `lease_ttl_seconds` (`Integer` nullable, `CK NULL OR (1..900)`), `expires_at`, `created_at`, `decided_at` (`DateTime(timezone=True)`)
  - Indexes: `(owner_id, status, expires_at)`, `(host_id, status)`, `(expires_at)`.
- **PostgreSQL `LISTEN/NOTIFY`:** Channel `xuna_external_gate_events`, payload `{"requestId":"...","approvalId":"...","status":"..."}` (content-free). Long-poll (`GET /requests/{id}?waitSeconds=...`) awaits `LISTEN` wakeups (with bounded short-slice fallback) across worker processes.

### C.2 External-Gate API Extensions (Backward-Compatible)

- `POST /v1/actions/external-gate/requests`: adds optional `tool: str | None` (`1..128`) and `diffPreview: dict[str, object] | None` (sanitized via `sanitize_preflight_preview` `<= 40` lines / `<= 2048` B).
- `GET /v1/actions/external-gate/pending`: reads pending rows from PG (`external_gate_requests`), returning existing `ActionPendingEvent.wire_payload()` + `externalGate: {clientName, kind, tool?, requestId}` + `diffPreview?` (`preview` when `kind == "diff"`).
- `POST /v1/actions/external-gate/requests/{request_id}/resolve` (Owner Firebase Auth, idempotent):
  - Body (`extra="forbid", frozen=True, strict=True`): `{schemaVersion: 1, decision: "approve"|"reject", signature?, publicKey?, petProof?, grantR2Lease: bool = False, leaseTtlSeconds?: int (1..900)}`.
  - **Fail-closed `R2`-only check (`W6-D5`, `S9`):** If `grantR2Lease == True` and (`risk_tier != "r2"` or `decision != "approve"`), server MUST return **`422 Unprocessable Entity`** (`code = "r2_lease_forbidden_for_risk"` / `"validation_failed"`).
  - Resolves both `external_gate_requests` and `action_approvals`, emits `NOTIFY xuna_external_gate_events`, and writes `AuditEvent`. (Existing `POST /v1/actions/approvals/{approval_id}` also updates `external_gate_requests` + emits `NOTIFY` when linked.)
- `GET /v1/actions/external-gate/requests/{request_id}` (Desktop poll): adds `grantR2Lease: bool` and `leaseTtlSeconds: int | None` (true/non-null ONLY when `status == "approved" && riskTier == "r2" && grant_r2_lease == True`).

---

## Part D — Deep Web Research (`web__fetch` PDF + `web__research` + Mobile Citations, `S3`, `S6`)

### D.1 `web__fetch` PDF & Readability Support

- **`web__fetch` PDF (`S3`, `S6`):**
  - `SafeHttpFetcher` accepts `application/pdf` on public HTTPS responses `<= 2 MiB` (`2_097_152` B) within the `<= 10.0s` timeout.
  - Reuses hardened `pdf_parser.parse_pdf` (`modules/knowledge/infrastructure/document_parsers/pdf_parser.py`) via `WebPageTextExtractor` port in `web_grounding/application/ports.py` + infrastructure adapter wired in `web_grounding/wiring.py` (preserving `test_architecture.py` boundaries).
  - Encrypted (`ENCRYPTED_PDF`), scanned/empty (`SCANNED_PDF_NO_TEXT`), malformed (`MALFORMED_DOCUMENT`), or oversized PDFs fail closed (`status: "failed"`, `errorCode: "web_fetch_pdf_encrypted" | "web_fetch_pdf_no_text" | "web_fetch_pdf_malformed" | "web_fetch_too_large"`).
- **Readability (`modules/web_grounding/domain/readability.py`):**
  - Pure stdlib deterministic `O(n)` article extractor stripping `<nav>`, `<header>`, `<footer>`, `<aside>`, `<form>`, `<script>`, `<style>`, `<noscript>`, `<svg>`, `<template>` and ranking `<article>`/`<main>`/`<p>` blocks.
  - Output capped and wrapped in `<untrusted_web_content source_url="..." truncated="...">` (`S6`).

### D.2 `web__research` & `web_citations` Stream Event

- **Tool schema (`WEB_RESEARCH_FUNCTION = "web__research"`, `R1` internal tool):**
  - Input (`additionalProperties: False`): `{query: str (1..400), maxSources?: int (1..3, default 3), recencyDays?: int (1..365)}`.
  - Registered in `WEB_TOOL_NAMES` (`internal_tools.py`), `test_prompt_catalog_drift.py`, and `web_grounding/application/schemas.py`.
- **Execution & Cache (`modules/web_grounding/application/research_use_case.py`):**
  - Searches via configured `WebSearchProvider` (fails closed `web_search_not_configured` if unconfigured).
  - Selects up to `maxSources` (`<= 3`) distinct valid `https://` URLs and fetches them in parallel within a hard **`<= 15.0s`** wall-clock budget (`RESEARCH_WALL_CLOCK_SECONDS = 15.0`).
  - Partial source failures do not discard successful sources; all sources failing fails closed (`status: "failed"`, `errorCode: "web_research_no_sources"`).
  - **RAM-only public cache:** `InMemoryWebResearchCache` (`ttl_seconds = 300.0`, `max_entries = 128`) caches **only** keyless/unauthenticated public HTTPS results in RAM (never auth/cookie traffic, never errors, never written to disk/DB).
  - Every source excerpt is wrapped inside `<untrusted_web_content source_url="..." truncated="...">` (`S6`).
- **Structured `web_citations` Frame (`stream_frames.py` -> Mobile `home_web_citations_strip.dart`):**
  - `WebCitationsEvent` emitted via `EventSink` -> `named_frame` (`"web_citations"`) / `named_ws_frame` (`{"type": "web_citations", "citations": [...]}`):
    - Each citation item: `{title: str (<= 160), url: str (https://, <= 2048), domain: str (<= 128)}` (1..6 items).
  - Mobile renders `HomeWebCitationsStrip` (`<= 250` LOC) below replies with tap-to-open confirmation; `HomeDiffPreviewBox` (`<= 250` LOC) renders `+`/`-` lines for Unified Diffs; `HomeExternalGateBadge` exposes a 1-tap `R2` Workspace Lease (`<= 15m`) toggle that is **completely hidden** for `R3` actions (`W6-D5`, `S9`).

## Honest Limitations (`Rule H6 / H8`)

1. Stage 0 locks wire frames, HTTP/SSE/WS schemas, DB schema `0028`, and invariants only; runtime modules and tests are implemented in Stage 1.
2. Live hardware (`ESP32-S3` USB CDC `GPIO0`/`GPIO14` physical press) and live external web/PDF fetches require separate live verification beyond unit/PostgreSQL tests (`H8`).

## Consequences

- `backend/` adds Migration `0028` (`0027 -> 0028` single head) and `ExternalGateRequestModel` in `external_gate_model.py` (`actions/infrastructure/models.py` stays `<= 395` LOC, `+0` baseline growth).
- `desktop/`, `mobile/`, and `firmware/` stay `0` diff in Stage 0, ready for disjoint parallel Stage 1 fan-out.
