# XUNA Tool Protocol (XTP) v1 — Normative Wire Contract

Date: 2026-10-30. **Status: Approved (owner 2026-10-30, R3/R4/UDC-D10).** Amended 2026-11-12: `xuna/preflight` (§4.2.8, ADR-0015 / UDC-17 S17.1), implemented in `xuna_xtp`, the Desktop Agent and the backend. Amended 2026-11-13: tool `ui.find` and the `changes` field of `input.*` results (UDC-17 S17.4). Amended 2026-11-15: `xuna/get_policy` and `xuna/set_policy` (§4.2.9, UDC-18 Wave E), `512 KiB` frame ceiling / `448 KiB` media payload ceiling (UDC-20 M4), `ToolFamily` `cu`, `xuna/lanPeer`, optional `xuna/policy.idempotent` & `xuna/approval.{scope,signature,publicKey}`. **Proposed amendment 2026-11-20 ([ADR-0016](../decisions/ADR-0016-spatial-device-mesh.md) / [XUNA_SPATIAL_DEVICE_MESH.md](XUNA_SPATIAL_DEVICE_MESH.md) M1):** `"linux"` in `xuna/hello.platform`, plus §4.2.10 `xuna/presence`, §4.2.11 `xuna/resources`, and §4.2.12 `xuna/focusRequest`. **Proposed amendment 2026-11-22 ([ADR-0017](../decisions/ADR-0017-async-watch-and-wake.md) / [XUNA_ASYNC_WATCH_AND_WAKE.md](XUNA_ASYNC_WATCH_AND_WAKE.md) AW-M1):** §4.2.14 `xuna/watchRegister`, §4.2.15 `xuna/watchCancel`, and §4.2.16 `xuna/watchEvent`. **Amendment 2026-11-25 ([ADR-0018](../decisions/ADR-0018-power-user-shell-and-direct-fs.md) / [XUNA_WAVE3_POWER_SHELL_AND_BRAIN_FLUENCY.md](XUNA_WAVE3_POWER_SHELL_AND_BRAIN_FLUENCY.md) W3-M0, implemented W3-M0–W3-M4, live macOS validation pending W3-M5):** `ToolFamily` `exec`, the `fs.*` and `exec.*` tools (§8), mandatory host preflight for `exec.run` / `exec.write_stdin` / `fs.write_file` / `fs.patch_file` (§4.2.8), local-only `shellControl` and `shellEnabled` (§4.2.9), watch mode/signal `exec_async` with `target.execTaskId` (§4.2.14–§4.2.16), and `mcp.list_servers` `includeTools` / `serverId` (§7). Golden frames: `exec_fs_frames.json`, `policy_frames.json`, and the `exec_async` entries of `watch_frames.json`. **Amendment 2026-11-26 ([XUNA_UPGRADE_PLAN_2026-11-26.md](../roadmap/XUNA_UPGRADE_PLAN_2026-11-26.md) §3 P1.1, P1.2 & [ADR-0019](../decisions/ADR-0019-draft-workspace-and-effect-bound-approval.md) W4-M2–W4-M4):** `exec.run` `expectFiles` output postconditions (§8 rule 6), optional `toolchains` in `xuna/resources` (§4.2.11), optional `structuredContent.remediation` on tool errors (§5.1), optional `preview` and `effectSha256` on `ok` `xuna/preflight` (§4.2.8), `draft.*` workspace tools & optional `draftId` on `fs.*`/`exec.run` (§8 rule 7), and effect-bound `xuna.approval.v2` coexisting with `xuna.approval.v1` (§3.4, §4.2.2). **Amendment 2026-11-27 ([ADR-0022](../decisions/ADR-0022-away-from-desk-push-and-ephemeral-artifacts.md) / W5-1 M0):** `fs.export_artifact` (`ToolFamily` `files`, `R2`, `observes: false`, `reversible: true`, §8 rule 9) for out-of-band ephemeral artifact export via signed backend upload tickets (never embedding binary bytes in JSON-RPC frames). Golden frames: `toolsListFsArtifactResponse`, `toolsCallFsExportArtifactRequest`, `toolsCallFsExportArtifactResponse` in `exec_fs_frames.json`. **Amendment 2026-12-01 ([ADR-0032](../decisions/ADR-0032-sota-hybrid-control-engine-and-local-bridges.md) / W6-6 Stage 0):** `cu.act_batch`, `web.tabs_list`, `web.tab_switch`, Android `dev` `ui.observe_hybrid` (§9), and local-only `homeAssistant` policy + conditional `R3` on `lock`/`alarm_control_panel`/`alarm` (§4.2.9). Golden frames: `control_os_frames.json` and `policy_frames.json`. **Amendment 2026-12-01 ([ADR-0031](../decisions/ADR-0031-zero-knowledge-e2ee-relay-and-embodied-desk-loop.md) / W6-5 Stage 0):** `fs.import_artifact` (`ToolFamily` `files`, `R2`, `observes: false`, `reversible: true`, §8 rule 10) for Zero-Knowledge E2EE `Phone -> PC` artifact import staged strictly into `DraftWorkspace` (`0` LLM tokens, Hard-Deny + `FsPathGuard` before decryption). Golden frames: `toolsListFsImportArtifactResponse`, `toolsCallFsImportArtifactRequest`, `toolsCallFsImportArtifactResponse` in `exec_fs_frames.json`. **Amendment 2026-12-02 ([ADR-0035](../decisions/ADR-0035-zero-trust-desktop-mcp-client-and-safe-skills.md) / W7-2 Stage 0):** `mcp.list_tools` and `mcp.call_tool` (`ToolFamily` `app`, §7.1), local-only `HostPolicy.mcpServers` + `mcp-servers.json` (`0600`/ACL) remote write rejection (`-32602`/`422`), and `xuna/get_policy` secret blindness + optional sanitized `mcpServersStatus` (§4.2.9). Golden frames: `mcp_tools_frames.json` and `policy_frames.json`. **Amendment 2026-12-02 ([ADR-0037](../decisions/ADR-0037-bounded-subagents-and-docker-sandbox.md) / W7-4 Stage 0):** `sandbox.run_python` (`ToolFamily` `files`, `R2`, `observes: false`, `reversible: false`, `idempotent: false`, excluded from `TrustPreset.autopilot` auto-bypass, mandatory `xuna/preflight` §4.2.8, §8 rule 12) for disposable no-network Docker container execution staged into `DraftWorkspace` (`S16`). Golden frames: `sandbox_frames.json`. **Amendment 2026-12-02 ([ADR-0038](../decisions/ADR-0038-control-os-v2-windows-hardening-and-presence-wol.md) / W7-5 Stage 0):** `host.wake_lan` (`ToolFamily` `host`, `R2`, `observes: false`, `reversible: false`, `idempotent: true`, §6) for local-LAN Wake-on-LAN Magic Packet dispatch, local-only `HostPolicy.wakeLan` remote-write rejection (`-32602`/`422`, §4.2.9), and Windows UIPI/hard-deny error codes `elevated_window_uipi_blocked` / `protected_window_blocked` (§5.1). Golden frames: `wake_lan_frames.json` and `policy_frames.json` (`853..861`).
Normative contract for [UDC-3](../roadmap/device-control/UDC-3-desktop-agent.md) onward; referenced by [ADR-0012](../decisions/ADR-0012-host-actions.md), [ADR-0013](../decisions/ADR-0013-host-identity-and-sessions.md), [ADR-0016](../decisions/ADR-0016-spatial-device-mesh.md), [ADR-0017](../decisions/ADR-0017-async-watch-and-wake.md) and [XUNA_UNIVERSAL_DEVICE_CONTROL_ARCHITECTURE.md](XUNA_UNIVERSAL_DEVICE_CONTROL_ARCHITECTURE.md) §5.

---

## 1. Transport, Framing and Size Limits

- **Endpoint:** `GET /v1/hosts/connect` (WebSocket over TLS, outbound from the Host Agent to the XUNA Brain). The host opens no inbound listening port in the MVP.
- **Subprotocol:** `xtp/1` (negotiated in `Sec-WebSocket-Protocol: xtp/1` and verified in `xuna/hello.protocols`).
- **Framing:** UTF-8 JSON text frames, one JSON-RPC 2.0 message per WebSocket frame. Binary frames are refused (`1002 unsupported_protocol`).
- **Envelope:** [JSON-RPC 2.0](https://www.jsonrpc.org/specification) (`"jsonrpc": "2.0"`). Method names follow the [Model Context Protocol (MCP 2026-07-28)](https://modelcontextprotocol.io/specification/latest) where an MCP equivalent exists (`tools/list`, `tools/call`, `notifications/cancelled`, `notifications/progress`, `notifications/tools/list_changed`, `ping`), plus XUNA namespace methods (`xuna/*`) for enrollment, cryptographic session proof, preflight, policy sync, LAN peer advertisement, spatial mesh telemetry, and emergency stop.
- **Strict schemas:** unknown top-level fields, unknown methods, or unknown fields inside `params` / `result` are rejected (`-32600` / `-32601` / `-32602`, or session close during handshake).
- **Size limits:**
  - Maximum WebSocket frame size: **≤ 512 KiB** (`524,288` bytes UTF-8). Exceeding this closes the connection with `1009 frame_too_large`.
  - Maximum `structuredContent` payload in `tools/call` results: **≤ 16 KiB** (`16,384` bytes UTF-8) for ordinary tools; **≤ 448 KiB** (`458,752` bytes UTF-8, `maxMediaStructuredContentBytes`) for media/screenshot payloads (under consent U5), leaving framing headroom inside the 512 KiB frame limit.
  - Forbidden tool names (`shell.*`, `powershell.*`, `osascript.*`, `eval.*`, `script.*`, `keyboard.*`, `pointer.*`, `cmd.*`, `bash.*`, or any family outside `ToolFamily`: `media`, `app`, `url`, `workflow`, `host`, `cu`, `screen`, `ui`, `input`, `files`, `exec`) are rejected at manifest validation. The prefixes `finder`, `fs`, `draft`, `vault`, and `sandbox` map to family `files`; `exec` is its own family (ADR-0018). Command execution exists only as the schema-validated, host-preflighted `exec.*` tools (§8); the raw-shell prefixes above stay forbidden.

---

## 2. Timeouts, Heartbeat and Session Lifecycle

| Parameter | Normative value | Rule |
| --- | --- | --- |
| Handshake timeout | **10 s** | `xuna/hello` must arrive within 10 s of WebSocket upgrade; `xuna/proof` must arrive within 10 s of `xuna/challenge` (and before the challenge `expiresIn = 60 s`). |
| Enrollment pending window | **300 s (5 min)** | Pending enrollment created by `xuna/hello {enroll}` expires after 5 minutes if unclaimed/unconfirmed by the owner. |
| Default `tools/call` deadline | **10,000 ms (10 s)** | Passed in `_meta["xuna/deadlineMs"]` (computer-use steps in UDC-8 may specify up to `30,000 ms`). On timeout the backend sends `notifications/cancelled`. |
| Approval TTL | **≤ 60 s** | Owner approvals (`_meta["xuna/approval"].expiresAt`) expire at most 60 s after creation and are single-use. |
| Heartbeat interval (`heartbeatS`) | **30 s** | Sent in `xuna/ready`. Either peer sends `ping` every `30 s` when idle. |
| Missed heartbeats | **2 missed `ping`/`pong` (60 s)** | Missing 2 consecutive heartbeats closes the WebSocket session (`1001 idle_timeout`) and aborts any active session/invocation. |
| Single live session per `HostId` | **1** | Per [ADR-0013](../decisions/ADR-0013-host-identity-and-sessions.md): a second concurrent authenticated session for the same `HostId` immediately closes **both** sessions with `4001 duplicate_session` and audits `host.rejected` (`duplicate_session`). |
| Reconnect backoff | **1 s, 2 s, 4 s … max 60 s + jitter** | On `unauthorized` for a known `HostId` (revoked/unknown), the agent wipes local `hostId`/grants and returns to enrollment state instead of retrying. |

---

## 3. Cryptographic Proof, Enrollment and SAS ([ADR-0013](../decisions/ADR-0013-host-identity-and-sessions.md))

### 3.1 Host Proof Message (`b"xuna.host.proof.v1\x00"`)

Host Agents hold a non-exportable **ECDSA P-256** key pair (uncompressed SEC1 public key = 65 bytes `0x04 || X[32] || Y[32]`). Signatures are 64-byte raw `r || s` (big-endian 32 B + 32 B) over `SHA-256(message)`:

```text
domain         = b"xuna.host.proof.v1\x00"   (19 bytes)
nonce          = challenge nonce             (32 bytes raw, from base64 in xuna/challenge)
hostId         = HostId UUID bytes           (16 bytes raw; 16 zero bytes 0x00*16 when purpose == 1)
purpose        = u8                          (1 = enroll, 2 = session)
payloadSha256  = SHA-256(payload)            (32 bytes raw)
  - purpose 1 (enroll):  payload = raw 16-byte enrollment code
  - purpose 2 (session): payload = raw 65-byte uncompressed SEC1 public key

message = domain || nonce || hostId || purpose || payloadSha256   (100 bytes total)
```

### 3.2 Enrollment URI and 6-Digit SAS

- **Enrollment QR URI:**
  ```text
  xuna-host://enroll?v=1&c=<code b64url 16 B>&k=<pubkey fingerprint b64url 16 B>&n=<hostname, <= 32 chars URL-encoded>
  ```
  - `c`: 16 cryptographically random bytes, base64url without padding (22 chars).
  - `k`: first 16 bytes of `SHA-256(publicKey_65B)`, base64url without padding (22 chars).
  - `n`: display hostname truncated to ≤ 32 UTF-8 characters.
- **Short Authentication String (SAS):**
  ```python
  sas = f"{int.from_bytes(sha256(b'xuna.host.sas.v1' + code_16b + pubkey_65b)[:4], 'big') % 1_000_000:06d}"
  ```
  Displayed on the Desktop Agent alongside the QR and returned by `POST /v1/hosts` (`202 Accepted`) so the owner compares the 6 digits in the mobile app before calling `POST /v1/hosts/{hostId}/confirm`.
- **Enrollment HTTP endpoints (called by the mobile app with Firebase ID token + `Idempotency-Key`):**
  - `POST /v1/hosts` `{ "schemaVersion": 1, "enrollmentCode": "<b64url 16B>", "keyFingerprint": "<b64url 16B>", "alias": "Mac của Thảo" }` → `202 { "hostId": "<uuid>", "sas": "123456", "platform": "macos", "hostname": "MacBook-Pro" }` (expired/unknown code → `404 not_found`; fingerprint mismatch → `409 conflict` + audit `host.enroll_rejected`; > 5 claims/min/owner → `429 rate_limited`).
  - `POST /v1/hosts/{hostId}/confirm` `{ "schemaVersion": 1 }` → `200 { "hostId": "<uuid>", "alias": "Mac của Thảo", "platform": "macos", "status": "active", "grants": [...] }` (pins key, grants initial `R0` + `R1 media`, audits `host.enrolled`, and pushes `xuna/enrolled` + session `xuna/challenge` on the waiting WSS socket).

### 3.3 Canonical JSON and `argsSha256`

Every owner approval (`_meta["xuna/approval"]`) binds the invocation to `argsSha256 = hex(sha256(canonical_json(arguments)))`:

1. UTF-8 encoding, no BOM.
2. Object keys sorted lexicographically by Unicode code point.
3. No insignificant whitespace (`","` and `":"` separators).
4. Integers formatted in base 10 without leading zeros or exponent; finite floating-point numbers (introduced in UDC-18 Wave C for `[0.0, 1.0]` normalized coordinates) follow RFC 8785 (JCS / ECMA-262) deterministic formatting (`-0.0`/`0.0` → `0`, `1.0` → `1`); `NaN` and `±Infinity` are rejected.
5. The Host Agent recomputes `argsSha256` over `params.arguments` before executing any `R2+` tool; on mismatch it refuses execution with `_meta["xuna/status"] = "denied"` and `errorCode = "approval_mismatch"`.

### 3.4 Effect-Bound Approval (`xuna.approval.v2`, `ADR-0019` §4 / `W4-M4`)

For `draft.apply`, the owner's phone signs a domain-separated `xuna.approval.v2` message bound to `effectSha256 = sha256(canonical_json(effectManifest))` (coexisting with `xuna.approval.v1` for all non-draft `R3` calls):

```text
b"xuna.approval.v2\x00" || approvalId || "|" || effectSha256 || "|" || hostId || "|" || expiresAt
```

- `_meta["xuna/approval"]` adds optional `version` (`1 | 2 | 3`, default `1` when omitted) and optional `effectSha256` (`^[0-9a-f]{64}$`, required iff `version == 2`, forbidden when `version == 1`, optional when `version == 3`). `version >= 2` requires `scope == "once"`.
- `xuna/preflight` for `draft.apply` returns `effectiveRisk: "R3"`, `reasonCode: "draft_apply"`, `effectSha256` (optional on `ok`, forbidden on refused preflight), and a bounded `preview` (`kind: "paths"`).
- A `v1` signature is strictly rejected for `draft.apply` (`approval_version_mismatch` / `approval_signature_invalid`), and a `v2` signature is strictly rejected for non-draft `R3` tools. Cross-repo golden vector: `approvalV2` in `golden_vectors.json`.

### 3.5 Touch ID Secure Enclave Approval (`xuna.approval.v3`, `ADR-0047` / `W8-5`, `Rule S18`)

On macOS hosts with an owner-registered, non-revoked Touch ID Secure Enclave ECDSA P-256 public key (`SecAccessControl .biometryCurrentSet`), the owner may co-sign `R3` approvals (ordinary `R3` or effect-bound `draft.apply`) directly via Touch ID using a domain-separated `xuna.approval.v3` message (coexisting with `v1` and `v2`):

```text
b"xuna.approval.v3\x00" || approvalId || "|" || argsSha256 || "|" || (effectSha256 or "-") || "|" || hostId || "|" || expiresAt || "|" || signerType
```

- `_meta["xuna/approval"]` for `version == 3`:
  - `version`: `3` (integer).
  - `signerType`: required, closed value `"host_touchid_se"` (forbidden when `version` is `1` or `2`).
  - `scope`: MUST be `"once"` (`r3_requires_once_scope` otherwise).
  - `signature`: required base64 64-byte raw `r || s` ECDSA P-256 over `SHA-256(message)`.
  - `publicKey`: required base64 65-byte uncompressed SEC1 P-256 point (`0x04 || X || Y`), MUST match the active registered Touch ID Secure Enclave key for `hostId` and MUST be distinct from the host's non-biometric session `public_key`.
  - `effectSha256`: optional 64 lowercase hex chars (required when approving `draft.apply`, omitted/`null` otherwise, serialized as literal `"-"` in slot 3 when absent).
- Cross-repo golden vectors: `approvalV3` in `golden_vectors.json` (`argsOnly` & `draftApply`) and `toolsCallTouchIdApprovalV3Request` in `sample_frames.json`.

---

## 4. Wire Messages and JSON Examples

### 4.1 Handshake Messages (Before `xuna/ready`)

#### 4.1.1 `xuna/hello` (Agent → Backend, Request)

Allowed `platform` values: `"windows" | "macos" | "linux"` for enrollment (`enroll`); `"windows" | "macos" | "android" | "ios" | "linux"` for reconnect (`hostId`). *(Note: `xuna_xtp` already accepts `"linux"`; `backend` `xtp_frames.py` aligns `"linux"` in Mesh Milestone M2.)*

**Mode A — Enrollment (`enroll` present, `hostId` omitted):**

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "xuna/hello",
  "params": {
    "protocols": ["xtp/1"],
    "enroll": {
      "code": "t8p5rV0xM2nQ9kL1wZ4yCg",
      "publicKey": "BIl5c2...base64-65-bytes...",
      "platform": "windows",
      "osVersion": "10.0.22631",
      "agentVersion": "0.1.0",
      "hostname": "PC-PHONG-LAM-VIEC"
    }
  }
}
```

**Mode B — Reconnect (`hostId` present, `enroll` omitted):**

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "xuna/hello",
  "params": {
    "protocols": ["xtp/1"],
    "hostId": "9b2f7e4a-5c11-4d8e-9a30-1f6d8c2e4b10",
    "platform": "windows",
    "osVersion": "10.0.22631",
    "agentVersion": "0.1.0"
  }
}
```

**Response to `xuna/hello`:**

```json
{
  "jsonrpc": "2.0",
  "id": 1,
  "result": {
    "protocol": "xtp/1"
  }
}
```

#### 4.1.2 `xuna/challenge` (Backend → Agent, Notification)

Sent immediately after `xuna/hello` (for purpose 1 or purpose 2), and again right after `xuna/enrolled` to upgrade an enrolled connection into a live session (purpose 2):

```json
{
  "jsonrpc": "2.0",
  "method": "xuna/challenge",
  "params": {
    "purpose": 2,
    "nonce": "3q2+7w==...base64-32-bytes...",
    "expiresIn": 60
  }
}
```

#### 4.1.3 `xuna/proof` (Agent → Backend, Request)

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "xuna/proof",
  "params": {
    "purpose": 2,
    "signature": "r9s8...base64-64-bytes-raw-r-s..."
  }
}
```

**Response to `xuna/proof`:**

```json
{
  "jsonrpc": "2.0",
  "id": 2,
  "result": {
    "verified": true
  }
}
```

#### 4.1.4 `xuna/enrollPending` (Backend → Agent, Notification)

Sent after a valid `purpose = 1` proof while waiting for the owner to scan the QR and confirm the 6-digit SAS:

```json
{
  "jsonrpc": "2.0",
  "method": "xuna/enrollPending",
  "params": {
    "expiresIn": 300
  }
}
```

#### 4.1.5 `xuna/enrolled` (Backend → Agent, Notification)

Sent when the owner confirms the SAS via `POST /v1/hosts/{hostId}/confirm` (followed immediately by a `purpose = 2` `xuna/challenge`):

```json
{
  "jsonrpc": "2.0",
  "method": "xuna/enrolled",
  "params": {
    "hostId": "9b2f7e4a-5c11-4d8e-9a30-1f6d8c2e4b10",
    "alias": "PC phòng làm việc"
  }
}
```

#### 4.1.6 `xuna/ready` (Backend → Agent, Notification)

Sent after a valid `purpose = 2` session proof. Transitions the connection to the `ready` state:

```json
{
  "jsonrpc": "2.0",
  "method": "xuna/ready",
  "params": {
    "serverTime": "2026-10-30T07:00:00Z",
    "heartbeatS": 30
  }
}
```

---

### 4.2 Session Messages (After `xuna/ready`)

#### 4.2.1 `tools/list` (Backend → Agent, Request)

```json
{
  "jsonrpc": "2.0",
  "id": 10,
  "method": "tools/list",
  "params": {}
}
```

**Response (`tools/list` result):**

```json
{
  "jsonrpc": "2.0",
  "id": 10,
  "result": {
    "tools": [
      {
        "name": "media.play_pause",
        "description": "Toggle playback of the active media session.",
        "inputSchema": {
          "type": "object",
          "properties": {},
          "additionalProperties": false
        },
        "outputSchema": {
          "type": "object",
          "properties": {
            "state": {
              "type": "string",
              "enum": ["playing", "paused", "unknown"]
            }
          },
          "required": ["state"],
          "additionalProperties": false
        },
        "_meta": {
          "xuna/policy": {
            "version": 1,
            "family": "media",
            "risk": "R1",
            "observes": false,
            "reversible": true,
            "permission": "granted"
          }
        }
      }
    ]
  }
}
```

- `permission` is `"granted" | "denied" | "not_determined"` (backend domain also models `"unsupported"` internally).
- Optional `_meta["xuna/policy"]` fields:
  - `idempotent` (`bool`, optional): when `false` (e.g., a media play/pause toggle), repeating a successful call changes state again; read by the backend orchestrator per [H5](XUNA_HONEST_CODE_RULES.md).
  - `platform` (`HostPlatform`, optional, backend-internal descriptor metadata).

#### 4.2.2 `tools/call` (Backend → Agent, Request)

`_meta["xuna/approval"]` (required on `R2+` calls unless exempted by host policy/session): required keys `approvalId`, `argsSha256`, `expiresAt`; optional keys `scope` (`"once" | "conversation_15m"`), `signature` (base64 64-byte raw P-256 `r||s`, mandatory on `R3`), and `publicKey` (base64 65-byte uncompressed SEC1 P-256).

```json
{
  "jsonrpc": "2.0",
  "id": 17,
  "method": "tools/call",
  "params": {
    "name": "app.launch",
    "arguments": {
      "id": "vscode"
    },
    "_meta": {
      "xuna/invocationId": "5f3c2d10-8a4e-4b71-9c12-0e4f6a8b9c01",
      "xuna/deadlineMs": 10000,
      "xuna/approval": {
        "approvalId": "a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d",
        "argsSha256": "9f86d081884c7d659a2feaa0c55ad015a3bf4f1b2b0b822cd15d6c15b0f00a08",
        "expiresAt": "2026-10-30T07:01:00Z"
      }
    }
  }
}
```

**Success response (`tools/call` result):**

```json
{
  "jsonrpc": "2.0",
  "id": 17,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "opened"
      }
    ],
    "structuredContent": {
      "id": "vscode"
    },
    "isError": false,
    "_meta": {
      "xuna/status": "ok",
      "xuna/durationMs": 420
    }
  }
}
```

**Refusal / failure response (`tools/call` result with `isError: true`):**

```json
{
  "jsonrpc": "2.0",
  "id": 17,
  "result": {
    "content": [
      {
        "type": "text",
        "text": "needs_permission: accessibility"
      }
    ],
    "structuredContent": {},
    "isError": true,
    "_meta": {
      "xuna/status": "needs_permission",
      "xuna/errorCode": "accessibility",
      "xuna/durationMs": 12
    }
  }
}
```

#### 4.2.3 `notifications/cancelled` (Backend → Agent, Notification)

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/cancelled",
  "params": {
    "requestId": 17,
    "reason": "timeout"
  }
}
```

#### 4.2.4 `notifications/progress` (Agent → Backend, Notification)

`message` must be a short status code (`^[a-z0-9_.-]{1,64}$`), never screen or user content:

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/progress",
  "params": {
    "progressToken": "5f3c2d10-8a4e-4b71-9c12-0e4f6a8b9c01",
    "progress": 1,
    "total": 3,
    "message": "launching_app"
  }
}
```

#### 4.2.5 `notifications/tools/list_changed` (Agent → Backend, Notification)

Sent when the owner edits `host-policy.json` or OS permissions change; the backend immediately issues a new `tools/list` request:

```json
{
  "jsonrpc": "2.0",
  "method": "notifications/tools/list_changed",
  "params": {}
}
```

#### 4.2.6 `xuna/stop` (Either Direction, Notification)

Emergency stop: cancels all in-flight invocations, releases any held keys/buttons, ends any active computer-use session, and suspends `R2+` execution until re-enabled:

```json
{
  "jsonrpc": "2.0",
  "method": "xuna/stop",
  "params": {
    "reason": "owner_app"
  }
}
```

Allowed `reason` values: `"owner_app" | "owner_host" | "owner_board" | "revoked"`.

#### 4.2.7 `ping` (Either Direction, Request & Response)

```json
{
  "jsonrpc": "2.0",
  "id": 42,
  "method": "ping",
  "params": {}
}
```

```json
{
  "jsonrpc": "2.0",
  "id": 42,
  "result": {}
}
```

#### 4.2.8 `xuna/preflight` (Backend → Agent, Request)

Added 2026-11-12 by [ADR-0015](../decisions/ADR-0015-commit-gated-control-and-trusted-scopes.md) and [UDC-17](../roadmap/device-control/UDC-17-smart-control-plan.md) S17.1. Before asking the owner to approve an `input.click`, `input.type_text` or `input.key` call on a desktop host (`windows`, `macos`), the backend asks the host which risk the host would enforce for that exact call. The host executes nothing and changes no state: it does not mint a snapshot, count a step, record the action for duplicate detection or end the session.

The method is in the `xuna/` namespace because MCP has no equivalent. It is a separate method, not a flag on `tools/call`, so a host that does not know it cannot execute the call by mistake.

```json
{
  "jsonrpc": "2.0",
  "id": 18,
  "method": "xuna/preflight",
  "params": {
    "name": "input.click",
    "arguments": { "elementId": "@s00000001:e2", "elementName": "Mở" }
  }
}
```

`params` has exactly `name` and `arguments`, the same values the following `tools/call` will carry.

**Response.** `result` has exactly one key, `preflight`:

```json
{
  "jsonrpc": "2.0",
  "id": 18,
  "result": {
    "preflight": {
      "status": "ok",
      "effectiveRisk": "R3",
      "reasonCode": "consequential_target",
      "element": { "role": "button", "name": "Gửi báo cáo" }
    }
  }
}
```

```json
{
  "jsonrpc": "2.0",
  "id": 19,
  "result": {
    "preflight": { "status": "denied", "errorCode": "password_field_forbidden" }
  }
}
```

| Field | Rule |
| --- | --- |
| `status` | Required. An `xuna/status` value (§5.1). `ok` means the call would be allowed at `effectiveRisk` once approved. Anything else means the host would refuse it. |
| `effectiveRisk` | Required when `status` is `ok`, absent otherwise. `R0`–`R3`. |
| `reasonCode` | Optional, `^[a-z0-9_.-]{1,64}$`. Desktop values: `policy`, `navigation_target`, `consequential_target`, `unclassified_target`, `draft_text`, `draft_budget_exceeded`, `activation_key`, `search_submit`, `text_space`, `navigation_key`, `scroll`. |
| `errorCode` | Required when `status` is not `ok`, absent otherwise. The same code the `tools/call` would return, for example `cu_session_required`, `stale_ref`, `ambiguous_target`, `password_field_forbidden`, `target_outside_allowlist`, `stopped`. |
| `element` | Optional, only with `ok`. Exactly `{role, name}`: `role` matches `^[a-z0-9_.-]{1,64}$`; `name` is the live label of the target, 1–80 characters, no control characters. Never sent for a password field. |
| `preview` | Optional, only with `ok` (Wave 4 `ADR-0019` §2, `W4-M2`). Bounded read-only approval preview (`kind: "diff" \| "paths"`, `summary`, `truncated`, plus kind-specific fields below). Absent on refused preflight and never generated for secret or Hard-Deny paths. Strictly ephemeral: never logged, audited, or persisted in PostgreSQL (`desktop/AGENTS.md` §3.6, Consent U5). |

**Host rules (Desktop Agent).**
1. Evaluate the local policy without an approval. `approval_required` means "allowed at this risk once approved"; any other refusal is returned as a refusal.
2. For `input.*`, read the live window and resolve the target in the same way as the real call, then classify the step with the same function the real call uses (`classifyInputStepRisk` in `xuna_xtp`). Typing is R2 only as a draft (ADR-0015 D1): the live target is an editable `textfield`, `searchfield`, `searchbox` or `textarea` that is not a password field (a Windows UIA `Document` is not one), the text has no line break (`\n`, `\r`), it is not sent as real keystrokes (`headed: true`), and it fits in the session's draft budget (2,000 characters, spent only by unsigned typing at execution, never by preflight); otherwise R3. While unsigned draft text has been typed since the last signed click or key, a click on an element with no name is R3. Bare Enter or Return is R2 only when the element holding focus is a `searchfield`, and bare Space only when it is one of the draft roles (ADR-0015 D2); with any modifier, or when focus is not known exactly, they are R3. Focus is read again at execution. A click whose target is not found in the live tree is R3. A click is R3 when either the live label or the model-declared `elementName` reads as a commit. The policy evaluator gives `input.type_text` and `input.key` only an R2 floor from the arguments; the classifier is the gate.
3. When the live window cannot be read, answer `ok` with `R3` (`unclassified_target`).
4. At execution, accept any attached approval that is bound to the arguments, unexpired, scoped `once` and phone-signed, even when the risk derived from the arguments alone is lower. A step raised to R3 by the live screen can then run once the owner has signed it.

**Backend rules.**
1. The effective risk is the highest of the descriptor risk, the host's `effectiveRisk` and the risk implied by the arguments (a consequential `elementName`). Activation keys are not raised by the backend on this path, since only the host sees focus (ADR-0015 D2); hosts without preflight keep the legacy rule (Enter, Return, Space are R3). The backend never lowers a risk the host reported.
6. Text typed in a session since the last commit (signed or not, including calls that timed out) is kept in memory with the session (at most 5 entries; lost if the backend restarts) and appended to the summary of the next R3 `input.click` / `input.key` card, so the owner sees what a Send or Enter will commit (ADR-0015 D1). The list is cleared when that commit runs, when the session ends and on E-Stop. It is never logged or audited.
2. If the host refuses, the backend returns the refusal to the model with its `errorCode` and does not ask the owner. A refusal code that means the host has no session (`cu_session_required`, budget codes, `stopped`) also ends the backend's copy of the session.
3. The approval card shows `element.name`. The approval stays bound to the call's real arguments. The label is screen content: it is never logged or audited.
4. If the host answers JSON-RPC `-32601` (method not found), it predates preflight and the backend's previous estimate applies. Any other failure is R3 with no label: a timeout (2 s), an offline host, a JSON-RPC error or a result that fails the rules above.
5. Hosts that are not `windows` or `macos`, and the in-process self-host path, are not asked.

The LAN offline server (UDC-7 S7.4) answers `-32601`: it executes only `media.*`.

**Wave 3 (ADR-0018) & Wave 7 (`ADR-0037`): mandatory preflight for `exec.run`, `exec.write_stdin`, `fs.write_file`, `fs.patch_file`, and `sandbox.run_python`.**
1. The host classifies the call with the same evaluator it runs again at `tools/call` (`ExecCommandClassifier`, `FsPathGuard`, `validateSandboxArguments` in `xuna_xtp`), after resolving symlinks of every path it can resolve. A refusal is `status: "denied"` with `errorCode` `shell_not_enabled`, `exec_hard_denied`, `exec_env_dump_forbidden`, `fs_path_forbidden`, `fs_secret_file_forbidden`, `fs_outside_workspace` or `pty_not_allowed`; `invalid_args` carries `schema_mismatch`, `path_not_absolute`, `line_window_invalid` or `timeout_exceeds_policy`. For `sandbox.run_python`, the host additionally probes Docker (`DockerProbe`, `runInShell: false`) and checks `draftId` if provided (`unsupported` / `sandbox_unavailable` when Docker is absent or stopped; `failed` / `draft_not_found` or `draft_expired` if invalid).
2. `ok` carries `effectiveRisk` `R1`–`R3` and a `reasonCode` from: `local_command`, `workspace_write`, `workspace`, `read`, `observe`, `stdin`, `network_command`, `destructive_command`, `unclassified_command`, `inline_code`, `pipe_to_interpreter`, `dynamic_subshell`, `dynamic_executable`, `dynamic_execution`, `dynamic_write_target`, `package_install`, `unparseable`, `outside_workspace`, `dotfile_target`, `system_target`, `secret_file`, `parent_task_r3`, `policy`, `sandbox_python`.
3. The backend sends these mandatory-preflight tools only after a preflight answer. A host that answers `-32601`, a platform other than `windows`/`macos`, and the in-process self host are refused with `preflight_required`; the backend never substitutes its own estimate and never lowers the host's risk.

**Wave 4 (`ADR-0019` §2, `W4-M2`): bounded read-only `preview` on `ok` preflight.**
1. `preview` is strictly optional, permitted only when `status == "ok"`, and carries no extra keys:
   - `kind`: `"diff"` or `"paths"`.
   - `summary`: required single-line printable string (`1..160` characters, no ASCII control characters, secrets redacted).
   - `truncated`: required boolean.
   - When `kind == "diff"` (e.g., `fs.patch_file`, `fs.write_file`): requires `snippet` (`1..2048` UTF-8 bytes, at most `40` lines; `\n` and `\t` allowed, no other control characters; redacted for sensitive tokens; when `truncated == true`, `snippet` must end with `"…"`). `paths` and `totalCount` must be absent. Never generated for secret files (`.env*`, `*.pem`, `*.key`, etc.), Hard-Deny paths, home dotfiles, system paths, binary files, or files exceeding `2 MiB`.
   - When `kind == "paths"` (e.g., destructive file-deletion `exec.run` with globs inside `workspaceRoots`): requires `paths` (`0..20` workspace-relative strings, `1..260` characters each, single-line printable, no leading `/`/`\`/`~`/drive prefix, no `..` traversal segment, no secret or Hard-Deny path) and `totalCount` (integer `>= paths.length`). `snippet` must be absent. Fail-closed: if the command cannot be cleanly parsed as a single workspace-scoped deletion segment or any target/match touches outside `workspaceRoots`, Hard-Deny, or a secret file, the host omits `preview` (`null`) while preserving the normal `R3` preflight classification.
2. Backend forwards `preview` ephemerally on `action_pending` (SSE / Voice WS) without persisting it in `ApprovalRequest` or `AuditLog`; mobile displays `preview` above the approve/sign button on the approval card. The signature still binds `argsSha256` (`xuna.approval.v1`).

#### 4.2.9 `xuna/get_policy` and `xuna/set_policy` (Backend → Agent, Request)

Added 2026-11-15 by [UDC-18 Wave E](../roadmap/device-control/UDC-18-wave-e-results-2026-11-15.md) so the owner can inspect and update the desktop host's local trust preset and app/domain boundaries from the phone (`GET` / `PUT /v1/hosts/{host_id}/policy`). The LAN offline server refuses both with `-32601`.

**`xuna/get_policy`** takes `{}` and returns:

```json
{
  "jsonrpc": "2.0",
  "id": 20,
  "result": {
    "schemaVersion": 1,
    "trustPreset": "standard",
    "allowApps": ["vscode", "notes"],
    "denyApps": ["discord"],
    "allowDomains": ["github.com"],
    "denyDomains": ["evil.example.com"],
    "discoveredApps": ["vscode", "notes", "chrome"],
    "shellEnabled": false
  }
}
```

`shellEnabled` (optional `bool`, Wave 3) is the only part of the local `shellControl` section that leaves the host.

**`xuna/set_policy`** updates `host-policy.json` atomically via `HostPolicyStore`:

```json
{
  "jsonrpc": "2.0",
  "id": 21,
  "method": "xuna/set_policy",
  "params": {
    "schemaVersion": 1,
    "trustPreset": "autopilot",
    "allowApps": ["vscode"],
    "denyApps": ["discord"],
    "allowDomains": ["github.com"],
    "denyDomains": ["evil.example.com"]
  }
}
```

- **Hard safety gates:** Any empty/whitespace entry or any of the hard-denied Terminal GUIs (`isHardDeniedAppOrProcess`) in `allowApps` is rejected immediately with JSON-RPC `-32602` (`policy_blocked`). Entries in `denyApps` and `denyDomains` always override `allowApps` / zero-config app discovery / public HTTPS domains at runtime (`policy_blocked` / `domain_not_allowed`), and phone-signed single-use `R3` approvals remain mandatory even under `autopilot`.
- **Local-only `protocolHarnesses` isolation (Wave 2, AW2-M1):** `host-policy.json` may declare an optional local-only `protocolHarnesses` list (`ProtocolHarnessConfig`: `id`, `name`, `protocol` in `{"mcp_stdio", "acp_stdio"}`, `executable`, `args`, `risk` in `{"R2", "R3"}`). Shells, script launchers, privilege-escalation binaries, and inline eval arguments (`-c`, `-e`, `--eval`, `/c`, `-Command`, `-EncodedCommand`, `-enc`) are rejected fail-closed (`isForbiddenProtocolHarnessExecutable`, `hasForbiddenHarnessInlineEvalArg`). `protocolHarnesses` is strictly local-file-only: `xuna/set_policy` rejects `protocolHarnesses` with `-32602 Invalid params`, desktop policy updates preserve local `protocolHarnesses`, and `xuna/get_policy` / `mcp.list_servers` never expose `executable`, `args`, `workingDir`, or `env`.
- **Local-only `shellControl` (Wave 3, ADR-0018):** `host-policy.json` may declare `shellControl` (`enabled` default `false`, `allowPty` default `true`, `defaultTimeoutSeconds` 5–120 default 30, `maxTimeoutSeconds` 30–900 default 300 and `>= defaultTimeoutSeconds`, `maxConcurrentTasks` 1–4 default 4, `workspaceRoots` up to 16 absolute local paths; unknown keys make the policy invalid). Only the desktop UI or a local file edit changes it. `xuna/set_policy` rejects `shellControl`, `shell_control` and `shellEnabled` with `-32602`; the backend `PUT /v1/hosts/{host_id}/policy` rejects them with HTTP `422` before contacting the host; a desktop policy update keeps the local `shellControl` verbatim. `workspaceRoots` and paths never leave the host.
- **Local-only `homeAssistant` (Wave 6 `W6-6`, ADR-0032, Rule S12):** `host-policy.json` may declare an optional local-only `homeAssistant` object (`enabled` default `false`, `baseUrl` default `""` restricted to `http://`/`https://` LAN/loopback hosts without `userinfo@`, query, or fragment; `allowedDomains` default `[]`, up to 16 unique domains from safe `allowedSmartHomeDomains` plus conditional `R3` domains `{"lock", "alarm_control_panel", "alarm"}`; permanently hard-denied domains `{"camera", "garage_door", "siren"}` are rejected even in `allowedDomains`; unknown keys make the policy invalid). Long-lived Home Assistant bearer tokens live in a separate owner-only file (`ha-bridge.token`, `0600` POSIX / current-user ACL Windows), never inside `host-policy.json`. `xuna/set_policy` rejects `homeAssistant`, `home_assistant`, `homeAssistantToken`, and `home_assistant_token` with `-32602 Invalid params`; backend `PUT /v1/hosts/{host_id}/policy` rejects them with HTTP `422`; `xuna/get_policy` never exposes `homeAssistant`, `baseUrl`, or tokens. Golden invalid frames: `control_os_frames.json`.
- **Local-only `vault` (Wave 7 `W7-1b`, ADR-0034b, Rule S14):** `host-policy.json` may declare an optional local-only `vault` object (`enabled` default `false`, `rootPath` default `""` restricted to valid local root paths when configured, `syncFolders` default `["Projects", "Meetings", "Research", "Daily", "Recipes", "Skills"]`, `autoSyncEnabled` default `true`; unknown keys make the policy invalid). Only the local Desktop host UI or a local `host-policy.json` edit changes `vault`; enabling `vault` never enables `shellControl` and never unlocks `fs.*`, `draft.*`, or `exec.*`. `xuna/set_policy` rejects `vault`, `vault_policy`, `vaultPolicy`, `vaultEnabled`, `vault_enabled`, `vaultRoot`, and `vault_root` with `-32602 Invalid params`; backend `PUT /v1/hosts/{host_id}/policy` rejects all 7 keys with HTTP `422`; `xuna/get_policy` omits `vault` completely. Golden invalid frames: `policy_frames.json`.
- **Local-only `mcpServers` & sanitized `mcpServersStatus` (Wave 7 `W7-2`, ADR-0035, Rule S13):**
  - `host-policy.json` may declare an optional local-only `mcpServers` object (`enabled` default `false`, `servers`: list of non-secret `McpServerPolicyRule` items `{alias, transport ("stdio"|"http"), enabled, riskFloor ("R1"|"R2"|"R3"), maxRiskTier ("R1"|"R2"|"R3")}`). Any secret or launch key (`env`, `headers`, `token`, `secret`, `secrets`, `oauth`, `oauthToken`, `password`, `apiKey`, `command`, `args`, `url`) inside `HostPolicy.mcpServers` is rejected fail-closed with `FormatException`.
  - Full MCP server launch/connection settings and credentials (`command`, `args`, `env`, `url`, `headers`, `oauthToken`, `toolRiskOverrides`) live exclusively in local Desktop `mcp-servers.json` (`0600` POSIX / current-user Windows ACL); `HostPolicyStore.reload()` / `setPolicy()` never modifies `mcp-servers.json`. When both `mcp-servers.json` and `HostPolicy.mcpServers` define a rule for `alias`, Desktop enforces the strictest intersection (`enabled &&`, `min(maxRiskTier)`, `max(riskFloor)`).
  - `xuna/set_policy` rejects all MCP keys with `-32602 Invalid params`; backend `PUT /v1/hosts/{host_id}/policy` rejects `"mcpServers"`, `"mcp_servers"`, `"mcpServersStatus"`, `"mcp_servers_status"`, `"mcpPolicy"`, `"mcp_policy"`, `"mcpSecret"`, `"mcp_secret"`, `"mcpSecrets"`, `"mcp_secrets"`, `"mcpOAuth"`, `"mcp_oauth"`, `"mcpOAuthToken"`, and `"mcp_oauth_token"` with HTTP `422` before contacting the host.
  - `xuna/get_policy` never reads or transmits `command`, `args`, `env`, `url`, `headers`, `token`, or `secret`. When `McpServerRegistry` is healthy, it may include an optional read-only `mcpServersStatus` array where each item has **exactly** `{"alias": str (^[a-zA-Z0-9_-]{1,64}$), "transport": "stdio"|"http", "maxRiskTier": "R1"|"R2"|"R3", "enabled": bool}` (omitted if `mcp-servers.json` is in fail-closed `corrupted` state so `xuna/get_policy` stays operational). Any extra or secret key inside `mcpServersStatus` is rejected by `xtp_result_validator` with `-32602`. Mobile never echoes `mcpServersStatus` on `PUT /policy`. Golden frames: `policy_frames.json`.
- **Local-only `wakeLan` (Wave 7 `W7-5`, ADR-0038):**
  - `host-policy.json` may declare an optional local-only `wakeLan` object (`enabled` default `false`, `allowedMacs` default `[]` up to `16` unique canonical uppercase MAC addresses matching `^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$` normalized to `AA:BB:CC:DD:EE:FF`, `broadcastIp` default `"255.255.255.255"` validated by the deterministic broadcast IP guard: `255.255.255.255` or RFC1918 directed broadcast `10.*.*.255`, `172.16-31.*.255`, `192.168.*.255`; unknown keys make the policy invalid).
  - Only the local Desktop host UI or a local `host-policy.json` edit changes `wakeLan`; remote `HostToolDispatcher.setPolicy()` preserves the existing local `wakeLan` section verbatim.
  - `xuna/set_policy` rejects `wakeLan`, `wake_lan`, `wakeLanEnabled`, `wake_lan_enabled`, `wakeLanAllowedMacs`, `wake_lan_allowed_macs`, `wakeLanBroadcastIp`, and `wake_lan_broadcast_ip` with `-32602 Invalid params`; backend `PUT /v1/hosts/{host_id}/policy` rejects all 8 keys with HTTP `422` before contacting the host; `xuna/get_policy` never exposes `wakeLan` or MAC addresses (leaked keys fail `xtp_result_validator` with `-32602`). Golden frames: `policy_frames.json` (`853..861`).
- **Success response:** `{"schemaVersion": 1, "status": "ok"}`.

#### 4.2.10 `xuna/presence` (Agent → Backend, Notification — Proposed M1)

Sent after `xuna/ready` on heartbeat / state delta (e.g. lock/unlock, media start/stop, active app change, or ≥ 30 s cadence) to populate the backend's ephemeral, RAM-only `HostTwin` ([XUNA_SPATIAL_DEVICE_MESH.md](XUNA_SPATIAL_DEVICE_MESH.md)). Strictly `additionalProperties: false`.

```json
{
  "jsonrpc": "2.0",
  "method": "xuna/presence",
  "params": {
    "schemaVersion": 1,
    "idleSeconds": 12,
    "screenLocked": false,
    "mediaPlaying": true,
    "batteryPercent": 78,
    "isCharging": true,
    "subnetHash": "a1b2c3d4e5f60718293a4b5c6d7e8f90",
    "foregroundAppId": "vscode",
    "updatedAt": "2026-11-20T16:00:00Z"
  }
}
```

| Field | Rule |
| --- | --- |
| `schemaVersion` | Required, literal `1`. |
| `idleSeconds` | Required, integer `>= 0`. Seconds since last local input event. |
| `screenLocked` | Required, boolean. |
| `mediaPlaying` | Required, boolean. Active OS media playback flag (fast non-blocking probe). |
| `batteryPercent` | Optional (`int | null`, `0..100`). **Must be omitted or `null` on battery-less desktops or when unmeasurable** (H1/H2; never fabricated). |
| `isCharging` | Optional (`bool | null`). **Must be omitted or `null` when no battery / unmeasurable**. |
| `subnetHash` | Optional (`str | null`, `^[0-9a-f]{16,64}$`). Privacy-preserving truncated HMAC/SHA-256 of the active local subnet prefix (zero raw IP/SSID). |
| `foregroundAppId` | Optional (`str | null`, `^[a-z0-9_.-]{1,64}$`). Normalized short app ID only — **zero window titles or file paths**. |
| `updatedAt` | Required, ISO-8601 UTC timestamp string. |

#### 4.2.11 `xuna/resources` (Agent → Backend, Notification — Proposed M1, Amended P1.2)

Sent after `xuna/ready` (at session connect and when discovered apps, workspaces, or probed host toolchains change) so the backend can match targets against real capabilities without hardcoding app or toolchain lists (H5). Strictly `additionalProperties: false`.

```json
{
  "jsonrpc": "2.0",
  "method": "xuna/resources",
  "params": {
    "schemaVersion": 1,
    "installedApps": ["vscode", "obsidian"],
    "workspaces": ["xuna_pet", "Notes_Vault"],
    "capabilitiesVersion": "r1_0001"
  }
}
```

With optional `toolchains` (upgrade plan P1.2 / U4; golden frame `resourcesWithToolchainsNotification` in `mesh_frames.json`):

```json
{
  "jsonrpc": "2.0",
  "method": "xuna/resources",
  "params": {
    "schemaVersion": 1,
    "installedApps": ["vscode", "obsidian"],
    "workspaces": ["xuna_pet", "Notes_Vault"],
    "capabilitiesVersion": "r1_0002",
    "toolchains": [
      { "id": "git", "version": "2.47.1" },
      { "id": "node", "version": "22.11.0" }
    ]
  }
}
```

| Field | Rule |
| --- | --- |
| `schemaVersion` | Required, literal `1`. |
| `installedApps` | Required, `list[str]` (max 256 items), each `^[a-z0-9_.-]{1,64}$` (from `AutoAppScanner.normalizeId`, hard-denied apps filtered). |
| `workspaces` | Required, `list[str]` (max 128 items), each `^[a-zA-Z0-9_.-]{1,64}$` (from `AutoWorkspaceIndexer.sanitizeAlias`). **Zero real filesystem paths** (`/` and `\` strictly forbidden). |
| `capabilitiesVersion` | Optional, `str` (`^[a-zA-Z0-9_.-]{1,32}$`). |
| `toolchains` | Optional, `list[object]` (backward compatible when omitted; max 64 items; unique `id`). Each item enforces `additionalProperties: false` with required `id` and `version`:<br>- `id`: required `str`, `^[a-z0-9_.-]{1,32}$` (rejects `/`, `\`, `.`, `..`, whitespace, and ASCII control chars `[\x00-\x1f\x7f]`).<br>- `version`: required `str`, length `1..32`, `^[a-zA-Z0-9][a-zA-Z0-9._+-]{0,31}$` (trimmed, printable non-path/non-whitespace, explicitly rejecting `/`, `\`, `..`, `\n`, `\r`, and ASCII control chars). |

- **Zero paths / zero file contents:** `xuna/resources` never carries executable paths, working directories, or raw probe stdout/stderr.
- **Host-adapter ownership (Rule H5):** The list of toolchains to probe lives solely in the Desktop Host Agent adapter (never hardcoded in backend generic layers or LLM prompts).
- **Fail-closed probing (Rules H1/H2):** Missing/uninstalled binaries, non-zero exits, timed-out probes, or OS store execution aliases are omitted from `toolchains` and never fabricated.

#### 4.2.12 `xuna/focusRequest` (Agent → Backend, Notification — Proposed M1)

Sent after `xuna/ready` when the owner triggers the Desktop Agent's global focus hotkey or tray menu `"Gọi XUNA sang máy này"` / Follow Me toggle. Strictly `additionalProperties: false`.

```json
{
  "jsonrpc": "2.0",
  "method": "xuna/focusRequest",
  "params": {
    "schemaVersion": 1,
    "source": "hotkey",
    "followMe": true
  }
}
```

| Field | Rule |
| --- | --- |
| `schemaVersion` | Required, literal `1`. |
| `source` | Required, `"hotkey" | "tray"`. |
| `followMe` | Optional (`bool | null`). When present, sets Follow Me mode alongside focusing this `HostId`. |

#### 4.2.13 `xuna/lanPeer` (Either Direction, Notification — Existing UDC-7)

Bidirectional notification for local LAN offline media discovery (UDC-7 S7.4):
- **Agent → Backend:** `{"enabled": bool, "port"?: int (1024..65535), "certFingerprint"?: str (16..96)}`.
- **Backend → Agent:** `{"phonePublicKeys": list[str]}` (base64/base64url 65-byte SEC1 P-256 keys of owner phones).

#### 4.2.14 `xuna/watchRegister` (Backend → Agent, Request — Proposed AW-M1)

Sent strictly after `xuna/ready` (never during the handshake or injected before initial `tools/list`; pre-ready usage is rejected with `-32600` / `1008 unauthorized`, and legacy agents returning `-32601 Method not found` are treated fail-closed by the backend as `watch_unsupported`). Strictly `additionalProperties: false` on `params`, `params.target`, and `result`. Strictly content-free (Consent U5: zero window titles, screen text, raw OS paths, or base64 blobs).

```json
{
  "jsonrpc": "2.0",
  "id": 701,
  "method": "xuna/watchRegister",
  "params": {
    "schemaVersion": 1,
    "watchId": "f1111111-1111-4111-8111-111111111111",
    "jobId": "a2222222-2222-4222-8222-222222222222",
    "mode": "composite",
    "signals": ["ui_quiescence", "process_idle"],
    "target": {
      "pid": 48210,
      "windowId": 1042,
      "appId": "editor",
      "workspaceAlias": "xuna_pet"
    },
    "quiescenceSeconds": 8,
    "minWaitSeconds": 3,
    "maxWaitSeconds": 300,
    "requireInitialChange": true,
    "releaseFocus": true
  }
}
```

```json
{
  "jsonrpc": "2.0",
  "id": 701,
  "result": {
    "schemaVersion": 1,
    "accepted": true,
    "watchId": "f1111111-1111-4111-8111-111111111111",
    "activeSignals": ["ui_quiescence", "process_idle"],
    "eventDriven": true,
    "fallbackUsed": false
  }
}
```

```json
{
  "jsonrpc": "2.0",
  "id": 701,
  "result": {
    "schemaVersion": 1,
    "accepted": false,
    "watchId": "f1111111-1111-4111-8111-111111111111",
    "errorCode": "target_not_found"
  }
}
```

**`params` fields (`additionalProperties: false`):**

| Field | Rule |
| --- | --- |
| `schemaVersion` | Required, strict integer literal `1` (rejects `bool`, `float`, and `string`). |
| `watchId` | Required, canonical non-zero UUID string (`^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$`). |
| `jobId` | Required, canonical non-zero UUID string (same format). |
| `mode` | Required, enum: `"ui_quiescence" \| "ui_change" \| "process_idle" \| "fs_quiescence" \| "cdp_idle" \| "composite" \| "timer" \| "protocol_async" \| "exec_async"`. |
| `signals` | **Required iff `mode == "composite"`; strictly forbidden otherwise.** List of 2–3 distinct strings from `{"ui_quiescence", "process_idle", "fs_quiescence", "cdp_idle"}`. |
| `target` | Required object (`additionalProperties: false`; `{}` for `mode == "timer"`). Non-`timer` modes missing required target identifiers fail closed on the Host with `accepted: false` (never guessing default windows or workspaces per Rule H3). Optional normalized subfields: `pid` (strict `int`, `1..2147483647`), `windowId` (strict `int`, `0..2147483647`), `appId` (`str`, `^[a-z0-9_.-]{1,64}$`; hard-denied apps fail closed with `accepted: false, errorCode: "policy_blocked"`), `workspaceAlias` (`str`, `^[a-zA-Z0-9_.-]{1,64}$`, rejecting `/`, `\`, `.`, `..`, and any `..` substring), `tabId` (`str`, `1..128` chars, rejecting ASCII control chars `[\x00-\x1f\x7f]`), `mcpServerId` (`str`, `^[a-z0-9_.-]{1,64}$`), `protocolTaskId` (`str`, `1..128` chars, rejecting ASCII control chars `[\x00-\x1f\x7f]`), `execTaskId` (`str`, `^exec_[a-zA-Z0-9_-]{1,64}$`, Wave 3). |
| `quiescenceSeconds` | Required, strict `int`, `2..120`. |
| `minWaitSeconds` | Required, strict `int`, `0..60`. |
| `maxWaitSeconds` | Required, strict `int`, `5..900` (`minWaitSeconds <= maxWaitSeconds`; the LLM-facing `job__wait` tool enforces a stricter `10..900` subset). `quiescenceSeconds > maxWaitSeconds` is permitted on the wire for deterministic timeout behavior. |
| `requireInitialChange` | Required, `bool`. |
| `releaseFocus` | Required, `bool`. |

**`result` fields (`additionalProperties: false`):**

| Field | Rule |
| --- | --- |
| `schemaVersion` | Required, strict integer literal `1`. |
| `accepted` | Required, `bool`. |
| `watchId` | Required, canonical non-zero UUID matching request `watchId`. |
| `activeSignals` | **Required when `accepted == true`; strictly forbidden when `accepted == false`.** Non-empty `list[str]` (`1..3` distinct items) from `{"ui_quiescence", "ui_change", "process_idle", "fs_quiescence", "cdp_idle", "timer", "protocol_async", "exec_async"}`. |
| `eventDriven` | **Required when `accepted == true`; strictly forbidden when `accepted == false`.** `bool`. |
| `fallbackUsed` | **Required when `accepted == true`; strictly forbidden when `accepted == false`.** `bool`. |
| `errorCode` | **Required when `accepted == false`; strictly forbidden when `accepted == true`.** Enum: `"watch_unsupported" \| "target_not_found" \| "workspace_not_found" \| "watch_limit_reached" \| "needs_permission" \| "policy_blocked" \| "stopped" \| "invalid_args"`. |

- **Host capacity & fail-closed rules:** Maximum **4 concurrent active watches** per host (`watch_limit_reached` fail-closed). The host must never guess a missing or ambiguous target (Rule H3) and must never fabricate `accepted: true` when an observer, permission, or target is unavailable (Rule H1). Wire structural, type, or unknown-key violations return JSON-RPC `-32602 Invalid params`.
- **`protocol_async` runtime semantics (Wave 2, AW2-M1):** Requires both `target.mcpServerId` and `target.protocolTaskId` (else `accepted: false, errorCode: "watch_unsupported"` / `"target_not_found"`). Missing task in the host's RAM-only `ProtocolTaskRegistry` fails closed with `accepted: false, errorCode: "target_not_found"`. If the task has already terminated before `xuna/watchRegister` attaches, the host accepts and emits the terminal `xuna/watchEvent` (`settled`, `target_lost`, or `error`) without losing completion. While running, progress ticks (`notifications/progress` / `session/update`) keep the watch active without premature quiescence and never carry raw stdout/stderr/paths onto `xuna/watchEvent`. Unexpected stdio child termination emits `kind: "target_lost"`. Live registrations use `requireInitialChange: false`.
- **`exec_async` runtime semantics (Wave 3, ADR-0018):** Requires `target.execTaskId` from a detached `exec.run` (`watch_unsupported` when absent; `target_not_found` when the host's RAM-only `ExecProcessRegistry` does not know it). An exit with any code emits `changed` then `settled` (`observedSignals: ["exec_async"]`); a timeout or cancel, including E-Stop, emits `kind: "error"` with `exec_timed_out` / `exec_cancelled`. The event never carries output, command, path or exit code: the waking model reads them with `exec.status` (Rule H1). `exec_async` is not a composite signal; registrations use `requireInitialChange: false`.

#### 4.2.15 `xuna/watchCancel` (Backend → Agent, Request — Proposed AW-M1)

Sent strictly after `xuna/ready`. Strictly `additionalProperties: false` on `params` and `result`.

```json
{
  "jsonrpc": "2.0",
  "id": 710,
  "method": "xuna/watchCancel",
  "params": {
    "schemaVersion": 1,
    "watchId": "f1111111-1111-4111-8111-111111111111",
    "jobId": "a2222222-2222-4222-8222-222222222222",
    "reason": "owner_cancel"
  }
}
```

```json
{
  "jsonrpc": "2.0",
  "id": 712,
  "method": "xuna/watchCancel",
  "params": {
    "schemaVersion": 1,
    "reason": "estop"
  }
}
```

```json
{
  "jsonrpc": "2.0",
  "id": 710,
  "result": {
    "schemaVersion": 1,
    "cancelledCount": 1
  }
}
```

**`params` fields (`additionalProperties: false`):**

| Field | Rule |
| --- | --- |
| `schemaVersion` | Required, strict integer literal `1`. |
| `watchId` | Optional (`str \| null`, canonical non-zero UUID). |
| `jobId` | Optional (`str \| null`, canonical non-zero UUID). |
| `reason` | Required, enum: `"owner_cancel" \| "estop" \| "job_ended" \| "replaced" \| "expired"`. |

- **Cross-field rule:** At least one of `watchId` or `jobId` MUST be present and non-null **except** when `reason == "estop"`, where both may be omitted to cancel all active watches on the host.

**`result` fields (`additionalProperties: false`):**

| Field | Rule |
| --- | --- |
| `schemaVersion` | Required, strict integer literal `1`. |
| `cancelledCount` | Required, strict `int >= 0`. |

#### 4.2.16 `xuna/watchEvent` (Agent → Backend, Notification — Proposed AW-M1)

Sent strictly after `xuna/ready` as a JSON-RPC 2.0 notification (MUST omit JSON-RPC `id`; rejected if `id` is present). Strictly `additionalProperties: false` on `params`. Strictly content-free (Consent U5: zero window titles, screen text, raw OS paths, or base64 blobs).

```json
{
  "jsonrpc": "2.0",
  "method": "xuna/watchEvent",
  "params": {
    "schemaVersion": 1,
    "watchId": "f1111111-1111-4111-8111-111111111111",
    "jobId": "a2222222-2222-4222-8222-222222222222",
    "kind": "settled",
    "observedSignals": ["ui_quiescence", "process_idle"],
    "elapsedSeconds": 47,
    "changeCount": 14,
    "digestChanged": true,
    "occurredAt": "2026-11-22T12:45:00Z"
  }
}
```

```json
{
  "jsonrpc": "2.0",
  "method": "xuna/watchEvent",
  "params": {
    "schemaVersion": 1,
    "watchId": "f1111111-1111-4111-8111-111111111111",
    "jobId": "a2222222-2222-4222-8222-222222222222",
    "kind": "error",
    "observedSignals": [],
    "elapsedSeconds": 5,
    "changeCount": 0,
    "digestChanged": false,
    "occurredAt": "2026-11-22T12:45:05Z",
    "errorCode": "needs_permission"
  }
}
```

**`params` fields (`additionalProperties: false`):**

| Field | Rule |
| --- | --- |
| `schemaVersion` | Required, strict integer literal `1`. |
| `watchId` | Required, canonical non-zero UUID. |
| `jobId` | Required, canonical non-zero UUID. |
| `kind` | Required, enum: `"settled" \| "changed" \| "timeout" \| "target_lost" \| "error"`. |
| `observedSignals` | Required, `list[str]` (`0..3` distinct items) from `{"ui_quiescence", "ui_change", "process_idle", "fs_quiescence", "cdp_idle", "timer", "protocol_async", "exec_async"}`; MUST be non-empty when `kind` is `"settled"` or `"changed"`. |
| `elapsedSeconds` | Required, strict `int >= 0`. |
| `changeCount` | Required, strict `int >= 0`. |
| `digestChanged` | Required, `bool`. |
| `occurredAt` | Required, timezone-aware ISO-8601 UTC timestamp string (e.g. `"2026-11-22T12:45:00Z"`). |
| `errorCode` | `str` (`^[a-z0-9_.-]{1,64}$`), **required iff `kind == "error"` and strictly forbidden when `kind != "error"`** (since `timeout` and `target_lost` are already first-class `kind` values). |

- **Completion invariant:** `timeout`, `target_lost`, and `error` events NEVER mark an `AutonomousJob` or sub-goal `COMPLETED` (Rule H1).

---

## 5. Error Codes and Status Vocabulary

### 5.1 Tool Execution Status (`_meta["xuna/status"]`)

Application-level tool outcomes are always returned inside `result._meta["xuna/status"]` (never as JSON-RPC protocol errors). `result._meta` strictly allows only the 3 keys `xuna/status`, `xuna/errorCode`, and `xuna/durationMs` (`additionalProperties: false`):

| `xuna/status` | `isError` | Meaning | Optional `_meta["xuna/errorCode"]` |
| --- | --- | --- | --- |
| `ok` | `false` | Tool succeeded; `structuredContent` matches `outputSchema`. | — |
| `denied` | `true` | Blocked by local `host-policy.json`, missing/expired approval, `approval_mismatch`, or Windows UIPI/hard-deny surface guard. | `"policy_blocked"`, `"approval_required"`, `"approval_expired"`, `"approval_mismatch"`, `"stopped"`, `"elevated_window_uipi_blocked"`, `"protected_window_blocked"`, `"wake_lan_disabled"`, `"mac_not_allowlisted"` |
| `needs_permission` | `true` | Required OS permission not granted on the host. | `"accessibility"`, `"automation"`, `"screen_recording"`, `"notification_listener"` |
| `invalid_args` | `true` | Arguments failed schema or URL/domain/LAN-broadcast validation on the host. | `"schema_mismatch"`, `"url_invalid"`, `"domain_not_allowed"`, `"unknown_id"`, `"invalid_broadcast_ip"` |
| `unsupported` | `true` | Capability not supported on this OS/configuration. | `"platform_unsupported"`, `"ide_not_found"`, `"coding_agent_not_found"` |
| `failed` | `true` | Native provider call failed at runtime, dependency/toolchain missing, UDP send failed, or an `exec` task exited 0 but its `expectFiles` did not match (§8 rule 6; `structuredContent` is kept). | `"provider_error"`, `"target_not_found"`, `"toolchain_missing"`, `"exec_spawn_failed"`, `"expected_output_missing"`, `"expected_output_mismatch"`, `"udp_send_failed"` |
| `timeout` | `true` | Execution exceeded `xuna/deadlineMs`. | `"deadline_exceeded"` |
| `cancelled` | `true` | Aborted by `notifications/cancelled` or `xuna/stop`. | `"cancelled"`, `"stopped"` |

---

## 9. ControlOS Speculative Batching, Multi-Tab CDP, Android Hybrid & Smart-Home Rules (Wave 6 `W6-6`, [ADR-0032](../decisions/ADR-0032-sota-hybrid-control-engine-and-local-bridges.md))

All `W6-6` schemas enforce `"additionalProperties": false`, pass backend `SchemaValidator` (`backend/src/xuna_backend/modules/actions/domain/schema_validator.py`), and have byte-identical golden frames in `control_os_frames.json`.

| Tool | Family & Risk | `inputSchema` (exact keys) | `outputSchema` (`structuredContent`) |
| --- | --- | --- | --- |
| `cu.act_batch` | `cu`, `R2` (`observes: false`, `reversible: false`, `idempotent: false`) | `snapshotId` (req, `1..64`), `steps` (req, `array` `1..5` of `{tool, argumentsJson}`, `tool` in `{"input.click", "input.drag", "input.type_text", "input.key", "input.scroll"}`, `argumentsJson` `2..4096`) | `snapshotId`, `completedSteps` (`0..5`), `totalSteps` (`1..5`), `uiDiff` (`object`), optional `abortedAtStep` (`0..4`), `abortReason` (`1..64`), `settled` (`bool`) |
| `web.tabs_list` | `url`, `R1` (`observes: true`, `reversible: true`, `idempotent: true`) | `{}` | `tabs` (`array` of `{tabId, title, url, active}`), optional `activeTabId` |
| `web.tab_switch` | `url`, `R2` (`observes: false`, `reversible: true`, `idempotent: true`) | `tabId` (req, `1..128`) | `tabId`, `switched` (`bool`), optional `title`, `url` |
| `ui.observe_hybrid` (Android `dev` API `>= 30`) | `ui`, `R2` (`observes: true`, `reversible: true`) | `scope` (`"active_window"`), optional `maxNodes` (`1..300`), `maxEdge` (`320..1280`), `skeleton`, `interactiveOnly`, `rootElementId`, `collapseWebWrappers` | `appId`, `windowTitle`, `nodes`, optional `snapshotId`, `surfaces`, `collapsedWrappersCount`, `devicePixelRatio`, `windowBounds`, `screenshot` / `image` (`image/jpeg`, RAM-only) |

### Normative `W6-6` Behavioral Rules

1. **`cu.act_batch` fail-closed guards (`S11`, `H1`):**
   - Requires an active approved Computer Use session (`denied` / `cu_session_required` if absent). Inside an active approved CU session, `cu.act_batch` executes at `R2` without an extra per-batch prompt.
   - Any sub-step targeting a non-`input.*` tool or evaluating to `>= R3` (statically in `CuBatchValidator` / `cu_batch_policy.py` or dynamically via `classifyInputStepRisk` in `CuBatchExecutor`) is **strictly forbidden** (`denied` / `batch_r3_step_forbidden`), even under `autopilot`.
   - Before each sub-step, Desktop checks E-Stop, Human-Priority Takeover (`Esc` / mouse move / `GPIO14` `< 100 ms`), foreground app/window match, and focus stability. On any violation or first step failure, execution aborts immediately and returns honest `completedSteps`, `abortedAtStep`, `abortReason`, and live `uiDiff`.
2. **`web.tabs_list`, `web.tab_switch` & HITL (`W6-D11`, `S11`, `H3`):**
   - `web.tab_switch` never guesses a default or first tab (`H3`): `tabId` must come from a real `web.tabs_list` observation; missing/closed tabs fail closed (`failed` / `tab_not_found`).
   - When browser CDP encounters login, 2FA, payment, or CAPTCHA/anti-bot gates, tools return `needs_human_handoff` cleanly and never attempt automated CAPTCHA bypass.
3. **Android `dev` `ui.observe_hybrid` (`S3`, `S12`, `H1`):**
   - Advertised in Android `dev` `tools/list` **only** when OS `API >= 30` and `AccessibilityService` is enabled (`play` flavor keeps `0` `AccessibilityService` and omits `ui.*` tools).
   - Captured screenshots remain strictly RAM-only (`0` disk writes, `image/jpeg`, `maxEdge` `320..1280` within `448 KiB` payload limit). Active windows with `FLAG_SECURE` or locked keyguard fail closed (`denied` / `secure_surface_forbidden` or `screen_locked`).
4. **Smart-Home Conditional `R3` & Bridge Errors (`W6-D12`, `S12`, `H1`):**
   - `camera`, `garage_door`, and `siren` are permanently denied (`denied` / `smarthome_domain_forbidden`).
   - `lock`, `alarm_control_panel`, and `alarm` are denied by default (`smarthome_domain_forbidden`) unless explicitly listed in local `HostPolicy.homeAssistant.allowedDomains`, in which case `smarthome.control` is **always elevated to `RiskTier.r3`** (phone-signed single-use P-256 approval mandatory even under `autopilot`).
   - When the local Home Assistant bridge is disabled or unconfigured, `smarthome.control` fails closed with `unsupported` / `smarthome_bridge_not_configured`.
5. **iOS Shortcuts Registry (`W6-D13`, `H5`, `H6`):**
   - iOS `tools/list` advertises only owner-registered Shortcuts with explicit `foregroundOnly: true` capability metadata; never fabricates shortcuts or claims background execution.

#### Optional `structuredContent.remediation` (P1.2 / U4)

On non-`ok` tool results (`xuna/status` such as `failed` or `unsupported`, typically paired with an `errorCode` like `toolchain_missing`, `ide_not_found`, `coding_agent_not_found`, or `exec_spawn_failed`), the Host Agent may include an optional `structuredContent.remediation` object (`additionalProperties: false`) while keeping `_meta` strictly at its 3 keys (`xuna/status`, `xuna/errorCode`, `xuna/durationMs`). Forbidden when `xuna/status == "ok"`.

| Field | Rule |
| --- | --- |
| `summary` | Required `str` (`1..240` chars, trimmed single-line — zero `\n`, `\r`, or ASCII control chars, zero host filesystem paths or secrets). |
| `command` | Optional `str` (`1..240` chars, trimmed single-line — zero `\n`, `\r`, or ASCII control chars, zero host filesystem paths or secrets). **Display-only:** never auto-executed by the backend or mobile app. |
| `kind` | Required enum: `"install" \| "config" \| "manual"`. |

Golden frame (`toolsCallToolchainMissingRemediationResponse` in `exec_fs_frames.json`):

```json
{
  "jsonrpc": "2.0",
  "id": 818,
  "result": {
    "content": [{ "type": "text", "text": "toolchain_missing: node" }],
    "structuredContent": {
      "errorCode": "toolchain_missing",
      "remediation": {
        "summary": "Node.js runtime is required to run this command.",
        "command": "winget install OpenJS.NodeJS.LTS",
        "kind": "install"
      }
    },
    "isError": true,
    "_meta": {
      "xuna/status": "failed",
      "xuna/errorCode": "toolchain_missing",
      "xuna/durationMs": 8
    }
  }
}
```

### 5.2 JSON-RPC Protocol Errors (Protocol Faults Only)

| Code | Message | When used |
| --- | --- | --- |
| `-32700` | `Parse error` | Malformed UTF-8 or invalid JSON (closes socket with `1002 unsupported_protocol`). |
| `-32600` | `Invalid Request` | Missing `"jsonrpc": "2.0"`, unknown top-level field, or message sent out of handshake order. |
| `-32601` | `Method not found` | Unknown JSON-RPC `method`. |
| `-32602` | `Invalid params` | Missing or extra fields in `params` for a built-in XTP method. |

```json
{
  "jsonrpc": "2.0",
  "id": 99,
  "error": {
    "code": -32601,
    "message": "Method not found"
  }
}
```

### 5.3 WebSocket Close Codes

| Close code | Reason string | Meaning |
| --- | --- | --- |
| `1008` | `unauthorized` | Invalid signature, unknown/revoked `HostId`, expired challenge, or handshake step out of order. |
| `1008` | `rate_limited` | Connection or challenge rate limit exceeded. |
| `1002` | `unsupported_protocol` | Unsupported subprotocol, binary frame, or invalid JSON during handshake. |
| `1009` | `frame_too_large` | Frame > 512 KiB (`524,288` bytes UTF-8). |
| `1001` | `idle_timeout` / `going_away` | Missed 2 heartbeats (60 s) or server shutdown. |
| `4001` | `duplicate_session` | A second session authenticated for the same `HostId`; both sessions are closed and `host.rejected` (`duplicate_session`) is audited. |

---

## 6. Normative MVP Tool Schemas (`tools/list`)

All input and output schemas enforce `"additionalProperties": false`. Tool names match `^[a-z]+\.[a-z_]+$` (`ToolFamily`: `media`, `app`, `url`, `workflow`, `host`, `cu`, `screen`, `ui`, `input`, `files`, `exec`).

| Tool name | Family | Default risk | `inputSchema` | `outputSchema` (`structuredContent`) |
| --- | --- | --- | --- | --- |
| `media.play_pause` | `media` | `R1` | `{"type":"object","properties":{},"additionalProperties":false}` | `{"type":"object","properties":{"state":{"type":"string","enum":["playing","paused","unknown"]}},"required":["state"],"additionalProperties":false}` |
| `media.next` | `media` | `R1` | `{"type":"object","properties":{},"additionalProperties":false}` | `{"type":"object","properties":{},"additionalProperties":false}` |
| `media.previous` | `media` | `R1` | `{"type":"object","properties":{},"additionalProperties":false}` | `{"type":"object","properties":{},"additionalProperties":false}` |
| `media.volume_set` | `media` | `R1` | `{"type":"object","properties":{"level":{"type":"integer","minimum":0,"maximum":100}},"required":["level"],"additionalProperties":false}` | `{"type":"object","properties":{"level":{"type":"integer","minimum":0,"maximum":100}},"required":["level"],"additionalProperties":false}` |
| `media.now_playing` | `media` | `R0` | `{"type":"object","properties":{},"additionalProperties":false}` | `{"type":"object","properties":{"state":{"type":"string","enum":["playing","paused","stopped","unknown"]},"title":{"type":"string","maxLength":120},"artist":{"type":"string","maxLength":120},"app":{"type":"string","maxLength":120}},"required":["state"],"additionalProperties":false}` |
| `app.list_allowed` | `app` | `R0` | `{"type":"object","properties":{},"additionalProperties":false}` | `{"type":"object","properties":{"apps":{"type":"array","items":{"type":"object","properties":{"id":{"type":"string","pattern":"^[a-z0-9_.-]{1,64}$"},"name":{"type":"string","maxLength":80}},"required":["id","name"],"additionalProperties":false}}},"required":["apps"],"additionalProperties":false}` |
| `app.launch` | `app` | `R2` | `{"type":"object","properties":{"id":{"type":"string","pattern":"^[a-z0-9_.-]{1,64}$"}},"required":["id"],"additionalProperties":false}` | `{"type":"object","properties":{"id":{"type":"string","pattern":"^[a-z0-9_.-]{1,64}$"}},"required":["id"],"additionalProperties":false}` |
| `url.open` | `url` | `R2` | `{"type":"object","properties":{"url":{"type":"string","maxLength":2048}},"required":["url"],"additionalProperties":false}` | `{"type":"object","properties":{"host":{"type":"string","maxLength":255}},"required":["host"],"additionalProperties":false}` |
| `workflow.list` | `workflow` | `R0` | `{"type":"object","properties":{},"additionalProperties":false}` | `{"type":"object","properties":{"workflows":{"type":"array","items":{"type":"object","properties":{"id":{"type":"string","pattern":"^[a-z0-9_.-]{1,64}$"},"name":{"type":"string","maxLength":80},"risk":{"type":"string","enum":["R1","R2","R3"]}},"required":["id","name","risk"],"additionalProperties":false}}},"required":["workflows"],"additionalProperties":false}` |
| `workflow.run` | `workflow` | `R1`–`R3` (per workflow in `host-policy.json`) | `{"type":"object","properties":{"id":{"type":"string","pattern":"^[a-z0-9_.-]{1,64}$"}},"required":["id"],"additionalProperties":false}` | `{"type":"object","properties":{"id":{"type":"string","pattern":"^[a-z0-9_.-]{1,64}$"}},"required":["id"],"additionalProperties":false}` |
| `host.status` | `host` | `R0` | `{"type":"object","properties":{},"additionalProperties":false}` | `{"type":"object","properties":{"platform":{"type":"string","enum":["windows","macos","android","ios","linux"]},"osVersion":{"type":"string","maxLength":64},"agentVersion":{"type":"string","maxLength":32},"permissions":{"type":"object","additionalProperties":{"type":"string","enum":["granted","denied","not_determined"]}}},"required":["platform","osVersion","agentVersion","permissions"],"additionalProperties":false}` |
| `host.notify` | `host` | `R1` | `{"type":"object","properties":{"title":{"type":"string","maxLength":40},"body":{"type":"string","maxLength":120}},"required":["title","body"],"additionalProperties":false}` | `{"type":"object","properties":{},"additionalProperties":false}` |
| `host.wake_lan` | `host` | `R2` (`observes: false`, `reversible: false`, `idempotent: true`, `ADR-0038`) | `{"type":"object","properties":{"macAddress":{"type":"string","minLength":17,"maxLength":17,"pattern":"^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$"},"broadcastIp":{"type":"string","minLength":7,"maxLength":15,"pattern":"^((25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\\.){3}(25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)$"},"port":{"type":"integer","minimum":1,"maximum":65535},"targetAlias":{"type":"string","minLength":1,"maxLength":64,"pattern":"^[a-zA-Z0-9 _.-]{1,64}$"}},"required":["macAddress"],"additionalProperties":false}` | `{"type":"object","properties":{"sent":{"type":"boolean"},"macAddress":{"type":"string","minLength":17,"maxLength":17,"pattern":"^([0-9A-F]{2}:){5}[0-9A-F]{2}$"},"broadcastIp":{"type":"string","minLength":7,"maxLength":15},"port":{"type":"integer","minimum":1,"maximum":65535},"packetBytes":{"type":"integer","minimum":102,"maximum":102},"targetAlias":{"type":"string","minLength":1,"maxLength":64}},"required":["sent","macAddress","broadcastIp","port","packetBytes"],"additionalProperties":false}` |

### Normative `host.wake_lan` Behavioral & Security Rules (`W7-5`, [ADR-0038](../decisions/ADR-0038-control-os-v2-windows-hardening-and-presence-wol.md))

1. **Fail-closed local allowlist (`H1`):** `host.wake_lan` requires `HostPolicy.wakeLan.enabled == true` (otherwise `denied` / `wake_lan_disabled`) and the canonical uppercase `macAddress` (`AA:BB:CC:DD:EE:FF`) to be present in `HostPolicy.wakeLan.allowedMacs` (otherwise `denied` / `mac_not_allowlisted`).
2. **Deterministic LAN Broadcast IP Guard:** When `broadcastIp` is provided (or defaulted from `HostPolicy.wakeLan.broadcastIp`), it MUST be either `255.255.255.255` or an RFC1918 private directed broadcast whose 4th octet is `255` (`10.x.y.255`, `172.16-31.y.255`, `192.168.y.255`). Loopback (`127.*`), `0.0.0.0`, link-local (`169.254.*`), multicast (`224+` except `255.255.255.255`), public IPs, and unicast private IPs (`d != 255`) fail closed with `invalid_args` / `invalid_broadcast_ip`.
3. **UDP Magic Packet & Errors:** Sends the standard `102`-byte Wake-on-LAN Magic Packet (`6 * 0xFF` + `16 * 6`-byte MAC) over UDP (`port` defaults to `9`). Socket/send errors return `failed` / `udp_send_failed`. Golden frames: `wake_lan_frames.json`.

### Normative `url.open` Host Validation Rules

Before passing a URL to the OS (`ShellExecuteExW` / `NSWorkspace`), the Host Agent must verify:

1. Scheme is `https` (case-insensitive); all other schemes (`http`, `file`, `javascript`, custom schemes) are rejected with `invalid_args` (`url_invalid`).
2. No `userinfo` (`user:pass@`) component is present.
3. Hostname is converted from IDN to ASCII punycode before matching.
4. IPv4 literals, IPv6 literals and `localhost` (`.local`, `.localhost`) are rejected.
5. For direct `url.open`, any public HTTPS domain is permitted (after DNS non-private/loopback/link-local IP verification) unless listed in `host-policy.json` `denyDomains` (`allowPublicHttpsDomains: true`, UDC-18). For `workflow.batch_steps` or hosts with `allowPublicHttpsDomains: false`, the ASCII hostname must equal or be a subdomain of an entry in `host-policy.json` `urlDomains` (`.` boundary check); otherwise return `denied` (`domain_not_allowed`).

---

## 7. Protocol-First Async MCP & ACP Tool Contracts (Wave 2, AW2-M1)

All protocol tool schemas enforce `"additionalProperties": false` and `ToolFamily` `app`. Local harness `executable`, `args`, `workingDir`, and `env` never cross XTP.

| Tool name | Risk | Flags | `inputSchema` highlights | `outputSchema` (`structuredContent`) |
| --- | --- | --- | --- | --- |
| `mcp.list_servers` | `R1` | `observes: false`, `reversible: true` | Optional: `includeTools` (`bool`, default `true`), `serverId` (`^[a-z0-9_.-]{1,64}$`; unknown → `invalid_args` / `unknown_id`) | `{"servers": [{"id", "transport" ("stdio"\|"http"\|"acp_stdio"), "source", "supportsAsync"?, "tools"?: [{"name" (≤128), "description" (≤160, U5-redacted), "requiredArgs", "optionalArgs"}], "toolsTruncated"?: bool, "toolsError"?: "timeout"\|"spawn_failed"\|"protocol_error"\|"unsupported_transport"}]}` (never includes `executable`, `command`, `args`, `url`, `env`). Wave 3: real MCP `tools/list` per server, `2 s` timeout, `60 s` RAM cache keyed by id and launch fingerprint, whole response ≤ 16 KiB. |
| `mcp.call` | `R2` floor (`R3` if harness `risk == R3`) | `observes: false`, `reversible: false` | Required: `server`, `tool`; optional: `payloadJson` (`<= 1000`), `asyncMode` (`bool`), `yieldMs` (`int`, `500..15000`) | Required: `server`, `tool`, `summary` (`maxLength: 6144`); optional async handle: `status` (`"completed"\|"running"`), `mcpServerId`, `protocolTaskId` |
| `mcp.task_result` | `R1` | `observes: true` (Consent U5), `reversible: true` | Required: `server` (`^[a-z0-9_.-]{1,64}$`), `protocolTaskId` (`^[a-zA-Z0-9_.-]{1,128}$`) | Required: `server`, `protocolTaskId`, `status` (`"running"\|"completed"\|"failed"\|"cancelled"`), `summary` (`maxLength: 6144`, U5 redacted); optional: `progressPercent` (`0..100`), `errorCode` |
| `mcp.task_cancel` | `R1` | `observes: false`, `reversible: true` | Required: `server` (`^[a-z0-9_.-]{1,64}$`), `protocolTaskId` (`^[a-zA-Z0-9_.-]{1,128}$`) | Required: `server`, `protocolTaskId`, `cancelled` (`bool`) |

### 7.1 Zero-Trust Desktop MCP Client & Safe `SKILL.md` (`W7-2`, `ADR-0035`, `Rule S13`)

Zero-Trust local MCP client tools (`ToolFamily` `app`) keep `AW2-M1` (`mcp.list_servers` / `mcp.call` / `AutoMcpBridge`) intact and enforce strict local credential isolation (`mcp-servers.json`, `0600` / current-user Windows ACL) plus dynamic risk classification. Descriptors byte-match `mcp_tools_frames.json` (`toolsListMcpResponse`).

| Tool name | Baseline risk & flags | `inputSchema` (`additionalProperties: false`) | `outputSchema` (`structuredContent`, `additionalProperties: false`) |
| --- | --- | --- | --- |
| `mcp.list_tools` | `R1`, `observes: false`, `reversible: true`, `idempotent: true` | Optional: `alias` (`^[a-zA-Z0-9_-]{1,64}$`), `includeDisabled` (`bool`, default `false`) | Required: `servers` (`maxItems: 32` of `{alias, transport ("stdio"\|"http"), enabled, maxRiskTier ("R1"\|"R2"\|"R3"), status ("ready"\|"disabled"\|"unreachable"\|"error")}`), `tools` (`maxItems: 256` of `{alias, tool, description?, effectiveRisk, readOnlyHint?, destructiveHint?, openWorldHint?, inputSchemaJson? (<= 4096)}`); optional: `skills` (`maxItems: 32` of `{name, description?, preferredAliases?, guidance (<= 2000)}`), `truncated` (`bool`). Packed deterministically within `<= 14,336` bytes (`16,384` hard UTF-8 JSON cap). |
| `mcp.call_tool` | `R1` static descriptor baseline (`observes: false`, `reversible: false`, `idempotent: false`, **mandatory `xuna/preflight`**, **`once`-only** — `conversation_15m` forbidden) | Required: `alias` (`^[a-zA-Z0-9_-]{1,64}$`), `tool` (`^[a-zA-Z0-9_.:/-]{1,128}$`); optional: `argumentsJson` (`maxLength: 8192`, JSON-encoded object) | Required: `alias` (`1..64`), `tool` (`1..128`), `effectiveRisk` (`"R1"\|"R2"\|"R3"`), `isError` (`bool`), `contentText` (`maxLength: 12288`); optional: `truncated` (`bool`). Verified `<= 16,384` UTF-8 JSON bytes. |

**Security & Behavioral Invariants (`S6`, `S13`):**
1. **Dynamic risk floor & server ceiling:** External MCP `readOnlyHint: true` is NEVER blindly trusted. Destructive verbs (`delete`, `remove`, `drop`, `purge`, `erase`, `wipe`, `destroy`, `truncate`, `rm`, `kill`, `terminate`, `revoke`, `xoa`, `huy`) or `destructiveHint: true` floor at `R3`; external-send/financial/commit verbs (`send`, `post`, `publish`, `tweet`, `broadcast`, `reply`, `forward`, `transfer`, `pay`, `checkout`, `charge`, `submit`, `invite`, `share_externally`, `gui`, `dang`) floor at `R3`; draft/create/write/update verbs floor at `R2`; unclassified/unknown tools floor at `R2`; read-only verbs stay `R1` only when `readOnlyHint == true`, no write/destructive/send verb matches, and `server.riskFloor == "R1"`. If `effectiveRisk > effectiveMaxRiskTier`, Desktop refuses fail-closed (`denied` / `policy_blocked`, `reasonCode: "mcp_risk_exceeds_server_cap"`).
2. **Mandatory `xuna/preflight` & local approval gate:** Uncached `xuna/preflight` probes run at most one bounded `tools/list` (`<= 1500 ms` timeout), falling back deterministically to `R2` (`mcp_uncached_fallback`) or `R3` if classified destructive/external-send. Backend computes `max(base, preflight.effective_risk or R3, classify_mcp_call_risk(...))`, never lowers `preflight.effective_risk`, and forbids `ApprovalScope.CONVERSATION_15M` (`scope: "once"` only). Desktop `McpCallToolHandler.execute()` independently re-verifies `McpServerRegistry` health, ceiling, and `ToolExecutionContext` approval (`R2` unexpired `argsSha256`-bound `once`; `R3` verified P-256 signature + `once`).
3. **Fail-closed `mcp-servers.json` & `stdio` isolation:** Missing `mcp-servers.json` is a healthy empty state (`servers: []`; `mcp.call_tool` refuses `unknown_server`). Symlink (`Link`), invalid JSON, schema error, duplicate alias, or ACL failure transitions `McpServerRegistry` to `corrupted`, refusing both `mcp.list_tools` and `mcp.call_tool` with `denied` / `policy_invalid` (while healthy-config per-server connection errors emit `status: "error"` / `"unreachable"` in `servers[]`). `stdio` subprocesses spawn with `runInShell: false`, Hard-Deny executable blocking, and minimal sanitized env allowlist + per-server `env` (never inheriting host secrets).
4. **Untrusted-data boundary & safe declarative `SKILL.md`:** Backend wraps `mcp.call_tool` `contentText` inside `<untrusted_mcp_output alias="..." tool="..." untrusted="true">` and `mcp.list_tools` `skills` inside `<untrusted_skill name="..." untrusted="true">` with XML attribute and closing-tag escaping. `~/XunaVault/Skills/*.md` (and `Skills/<name>/SKILL.md`) loads only when `HostPolicy.vault.enabled == true` with `followLinks: false`, stripping CRLF anomalies, zero-width/bidi/tag Unicode, HTML/`![img]`/`javascript:` links, all fenced/tilde/untagged/indented code blocks, install one-liners, and dangerous YAML frontmatter keys/anchors/block scalars; skill files are never executed. Golden frames: `mcp_tools_frames.json`.

---

## 8. Power-User Shell (`exec.*`) & Direct File I/O (`fs.*`) Tool Contracts (Wave 3, ADR-0018)

All schemas enforce `"additionalProperties": false`. `fs.*` belongs to family `files`; `exec.*` to family `exec`. Every path argument is absolute (`/…`, `~/…`, `X:\…`); relative paths fail with `invalid_args` / `path_not_absolute` (Rule H3). Outputs pass U5 secret redaction and are bounded to 16 KiB per call. Descriptors byte-match `exec_fs_frames.json` (`toolsListExecFsResponse`).

| Tool | Risk (manifest → host preflight) | `inputSchema` (exact keys) | `outputSchema` (`structuredContent`) |
| --- | --- | --- | --- |
| `fs.list_files` | `R1`, `observes: true` | `path` (req, 1..512), `glob?` (1..128), `maxDepth?` (1..6, default 3), `maxEntries?` (1..200, default 100) | `entries` (`[{path, kind: "file"\|"dir", sizeBytes?}]`, paths relative to `path`), `truncated`, `totalReturned` |
| `fs.read_file` | `R1`, `observes: true` | `path` (req), `startLine?` (≥1), `endLine?` (window ≤ 400 lines) | `content`, `startLine`, `endLine`, `totalLines`, `truncated` |
| `fs.grep` | `R1`, `observes: true` | `path` (req), `pattern` (req, 1..256), `isRegex?`, `glob?`, `maxMatches?` (1..100, default 50) | `matches` (`[{path, line, text}]`), `truncated`, `totalReturned` |
| `fs.write_file` | `R2` → `R3` outside `workspaceRoots`, dotfiles in home, system locations, secret files | `path` (req), `content` (req, ≤ 262,144 B UTF-8), `createParents?` (default `true`), `overwrite?` (default `true`) | `bytesWritten`, `created`, `sha256` |
| `fs.patch_file` | same as `fs.write_file` | `path` (req), `target` (req, 1..65,536), `replacement` (req, 0..65,536), `replaceAll?` | `replacements`, `bytesWritten`, `sha256` |
| `exec.run` | `R2` → `R3` / refused (classifier) | `command` (req, 1..4096), `cwd?` (default: home), `timeoutMs?` (1000..300000, ≤ `maxTimeoutSeconds`), `yieldMs?` (500..60000, default 10000, detaches before the call deadline), `pty?`, `expectFiles?` (1..16 × `{path` (req, 1..512), `minBytes?` (≥ 0), `magic?` (1..16 bytes as hex), `sha256?` (64 hex)`}`, rule 6) | `status` (`completed`\|`running`\|`failed`\|`timed_out`\|`cancelled`), `execTaskId?` (when `running`), `exitCode?`, `output`, `truncated`, `durationMs`, `errorCode?` (`expected_output_missing`\|`expected_output_mismatch`), `artifacts?` (rule 6) |
| `exec.status` | `R1`, `observes: true` | `taskId` (req, `^exec_[a-zA-Z0-9_-]{1,64}$`), `tailBytes?` (256..16384, default 8192) | `taskId`, `status`, `exitCode?`, `output`, `truncated`, `elapsedMs`, `errorCode?`, `artifacts?` (rule 6) |
| `exec.write_stdin` | `R2` → `R3` when the task was started at `R3` | `taskId` (req), `input` (req, 0..2048), `appendNewline?`, `eof?` | `taskId`, `status`, `bytesWritten` |
| `exec.cancel` | `R1` | `taskId` (req) | `taskId`, `status` (`cancelled`\|`already_finished`), `signalSent` |

**Host rules (Desktop Agent).**
1. `exec.*` is refused with `denied` / `shell_not_enabled` and advertised `permission: "denied"` while the local `shellControl.enabled` is `false`; the `families` map cannot enable `exec`. The backend additionally needs an active `exec` grant covering the effective risk (`exec` is never granted by default).
2. Hard-Deny (unapprovable, also under `autopilot`): privilege escalation (`sudo`, `su`, `doas`, `pkexec`, `runas`, `osascript … administrator privileges`, setuid modes, root ownership), credential stores (`security find-*-password`/`dump-keychain`/`export`, password-manager CLIs), paths inside `.ssh`, `.gnupg`, `.aws`, `.kube`, `.password-store`, `Keychains`, password-manager data, `.netrc`, `.git-credentials`, `.docker/config.json`, `.git/config`, `/etc/shadow`, `/etc/sudoers*`, Windows `System32\config\*`; secret file names (`.env`, `.env.*`, `*.pem`, `*.key`, `*.p12`, `*.pfx`, `*.jks`, `id_rsa*`, `id_ed25519*`, `id_ecdsa*`, `id_dsa*`, `.npmrc`, `.pypirc`, `.pgpass`, `.htpasswd`) for reads and inside commands; environment dumps (`env`, `printenv`, `export -p`, bare `set`/`declare`); catastrophic commands (recursive delete of `/`, `~`, `$HOME`, the home directory or a drive root, `mkfs*`, `dd of=/dev/…`, `diskutil erase*`, `shutdown`/`reboot`/`halt`/`poweroff`/`format`, fork bombs). Symlinks are resolved and both the written and the real path are checked.
3. `R2` is a positive allowlist of local inspection/build/test commands; everything else, including network clients, destructive or system commands, package installs, inline interpreter code (`-c`, `-e`), pipes into a shell or interpreter, command substitution and writes outside `workspaceRoots`, is `R3` and needs a phone-signed `once` approval even under `autopilot`.
4. Children start with an environment allowlist (no `XUNA_*`, `GEMINI_*`, `OPENAI_*`, `GROQ_*`, `AWS_*`, `ANTHROPIC_*`, `FIREBASE_*`, `GOOGLE_*`, `AZURE_*`, `GITHUB_TOKEN`, `GH_TOKEN`, `NPM_TOKEN`, `BASH_ENV`, `ENV`, `ZDOTDIR`) in their own process group (macOS: `posix_spawn` + `POSIX_SPAWN_SETPGROUP`, shell `/bin/zsh -f`; Windows: `cmd.exe /d /s /c`, tree kill `taskkill /T /F`; other platforms `unsupported`). At most 4 run at once (`exec_task_limit_reached`); output stays in RAM (64 KiB rolling buffer, finished tasks kept 5 minutes, at most 16). E-Stop sends SIGTERM to every group, SIGKILL after 500 ms, and marks the tasks `cancelled`.
5. `fs.write_file` / `fs.patch_file` write a sibling temporary file and rename it; `fs.patch_file` fails with `patch_target_not_found` (0 matches) or `patch_target_ambiguous` (> 1 match without `replaceAll`). Other stable codes: `fs_not_found`, `fs_not_a_file`, `fs_not_a_directory`, `fs_file_too_large`, `fs_binary_file`, `fs_exists`, `fs_parent_missing`, `fs_write_failed`, `line_out_of_range`, `pattern_invalid`, `cwd_not_found`, `toolchain_missing`, `exec_spawn_failed`, `exec_task_not_found`, `exec_task_finished`, `exec_stdin_closed`, `pty_unsupported_on_platform`, `platform_unsupported`. When `exec.run` (or another tool) fails with a missing dependency/toolchain (`toolchain_missing`, `exec_spawn_failed`), the host may return `xuna/status: "failed"` (keeping `structuredContent`) with optional `structuredContent.remediation` (§5.1; `toolsCallToolchainMissingRemediationResponse` in `exec_fs_frames.json`).
6. **Output postconditions (`expectFiles`, upgrade plan P1.1 / U3, 2026-11-26).** Every `expectFiles[].path` passes `FsPathGuard` at preflight as a read: relative → `invalid_args` / `path_not_absolute`, Hard-Deny → `denied` / `fs_path_forbidden`, secret file → `denied` / `fs_secret_file_forbidden`; a malformed list → `invalid_args` / `schema_mismatch`. Naming expected files never raises the command's risk, and `expectFiles` is part of the arguments bound by `argsSha256`. Only when the process exits with code 0 does the host check each file (also for a task that detached, when it exits): it re-resolves the real path, stats it, reads up to 16 header bytes and hashes files up to 64 MiB. All match → `status: "completed"`, `xuna/status: "ok"`. Otherwise `status: "failed"`, `exitCode: 0`, `errorCode` set, and the `tools/call` result carries `xuna/status: "failed"` + `xuna/errorCode` with the same `structuredContent` (output and `artifacts` kept). `expected_output_missing` wins when any file is absent, not a regular file or smaller than `minBytes`; `expected_output_mismatch` covers a wrong `magic`/`sha256`, a `sha256` expectation on a file > 64 MiB, an unreadable file, a real path that now resolves into a Hard-Deny location or secret file, and a check that could not run. A non-zero exit, `timed_out` or `cancelled` is reported as before, without checking files. `artifacts[]` (one per entry, in order; **the shape the draft-workspace effect manifest (F1) reuses**): `path` (as sent), `exists`, `sizeBytes?`, `sha256?` (lowercase hex of the file on disk), `magicOk?` (only when `magic` was given), `problem?` (`missing`\|`not_a_file`\|`too_small`\|`magic_mismatch`\|`sha256_mismatch`\|`too_large_to_hash`\|`unreadable`\|`forbidden`); a `forbidden` entry reports no size, hash or magic. Frames: `toolsCallExecRunExpectFilesRequest`, `toolsCallExecRunExpectFilesCompletedResponse`, `toolsCallExecRunExpectedOutputMissingResponse`, `preflightExecRunExpectFilesSecretResponse` in `exec_fs_frames.json`. The backend schema subset accepts flat objects of scalar properties as array `items` for this (`actions.domain.schema_validator`).
7. **Draft Workspace & Effect-Bound Apply (`draft.*`, `draftId`, `ADR-0019` §3–§4 / `W4-M3`, `W4-M4`, 2026-11-26).** Prefix `draft.` maps to family `files`. Four tools (`toolsListDraftResponse` in `exec_fs_frames.json`): `draft.create` (`R2`, filtered copy of one configured workspace root, caps `2,000` files / `100 MiB` → `draft_workspace_too_large`, max `2` concurrent drafts → `draft_limit_reached`, TTL `30 min`, skipping build/VCS caches, symlinks, Hard-Deny and secret files), `draft.manifest` (`R1`, returns canonical `EffectManifest` summary + `effectSha256`, `scope: "workspace_files_only"`, `networkIsolated: false`), `draft.discard` (`R1`, deletes temporary copy), and `draft.apply` (`R3`, mandatory preflight returning `effectSha256` + `preview`, requires `xuna.approval.v2` signature bound to `effectSha256`, single-use `approvalId` replay check, live manifest recomputation, per-file TOCTOU `preSha256` gate → `toctou_mismatch`, and crash-safe WAL apply via `FsUndoJournal` so `action.undo` reverts the full apply in one step). All five `fs.*` tools and `exec.run` accept optional `draftId` (`^draft_[a-zA-Z0-9_-]{1,48}$`) to run inside the isolated copy without altering the original workspace; `R3` writes or `R3` commands with `draftId` are refused fail-closed (`draft_r3_forbidden`). Frames: `toolsListDraftResponse`, `preflightDraftApplyResponse`, `toolsCallDraftApplyV2Request` in `exec_fs_frames.json`.
8. **Declarative Capability Adapters (`capability.list`, `capability.run`, `ADR-0021` / `P4.1`, 2026-11-26).** Two fixed generic tool slots (`toolsListCapabilityResponse` in `exec_fs_frames.json`) replace per-application tools (Rule H5): `capability.list` (`ToolFamily.host`, `R1`, `observes: true`, optional `capability` / `format` filters) enumerates only approved local manifest adapters whose target binary is currently detected and whose `manifestSha256` / pinned `binarySha256` match; `capability.run` (`ToolFamily.exec`, `R2` floor, mandatory host `xuna/preflight`, gated by local `shellControl.enabled`, arguments `adapterId`, `inputsJson` [JSON object string ≤ 4096 B], optional `draftId`) validates typed inputs, checks path arguments through `FsPathGuard`, computes effective risk as `max(manifest.risk, classifyExecCommand(argv))`, executes the resolved binary directly without a shell (`runInShell: false`, scrubbed environment, timeout, E-Stop cancellation), and verifies declared `verifyFiles` outputs via Rule 6 (`artifacts[]` / `expected_output_missing` / `expected_output_mismatch`). Missing binaries fail closed with `toolchain_missing` and optional manifest-declared display-only `remediation` (§5.1). Manifests naming shell executables, inline eval flags, shell metacharacters, or untyped placeholders are rejected at load time. Frames: `toolsListCapabilityResponse`, `preflightCapabilityRunResponse`, `toolsCallCapabilityRunCompletedResponse` in `exec_fs_frames.json`.
9. **Ephemeral Artifact Export (`fs.export_artifact`, `ADR-0022` / `W5-1`, 2026-11-27).** Dedicated tool slot (`toolsListFsArtifactResponse` in `exec_fs_frames.json`, keeping `toolsListExecFsResponse` at the 9 Wave 3 tools): `fs.export_artifact` (`ToolFamily.files`, `R2`, `observes: false`, `reversible: true`). Exact `inputSchema` (`additionalProperties: false`): required `path` (string, `minLength: 1`, `maxLength: 512`), optional `maxBytes` (integer, `minimum: 1`, `maximum: 20971520`). Exact `outputSchema` (`structuredContent`, `additionalProperties: false`, all 6 fields required): `artifactId` (UUID string matching `^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$`), `fileName` (string `1..255`), `mimeType` (string `1..128`), `sizeBytes` (integer `1..20971520`), `sha256` (string `^[0-9a-f]{64}$`), `expiresAt` (ISO-8601 UTC string `1..64`). Host security invariants (`S2`, `D6`): (a) resolve symlinks (`realPath`) and enforce `FsPathGuard` + Hard-Deny secret refusal (`.env*`, `*.pem`, `*.key`, `~/.ssh/*`, keychains, credential stores) BEFORE opening or reading 1 byte; (b) enforce regular file size `1 <= sizeBytes <= min(maxBytes ?? 20971520, 20971520)` bytes (`20 MiB`): `0`-byte regular files fail closed before signing/uploading with `xuna/status: "invalid_args"`, `xuna/errorCode: "artifact_empty"` (never `artifact_too_large`), and oversized files fail closed with `artifact_too_large`; (c) compute SHA-256 digest of the file bytes (or `ciphertextSha256` when `ecdh_p256_aes256gcm_v1` E2EE is active per `ADR-0031`); (d) mint a short-lived (`TTL <= 15 min`) single-use upload ticket via `POST /v1/artifacts/tickets` with JSON `{schemaVersion: 1, hostId, fileName, mimeType, sizeBytes, sha256, timestamp (strict RFC3339 UTC ^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$ within +-300 s), signature (standard base64 of 64-byte raw ECDSA P-256 r||s)}` signed over `b"xuna.artifact.ticket.v1\x00" || hostId_16B (UUID.bytes) || sha256_32B (bytes.fromhex(sha256)) || sizeBytes_u64_be || timestamp.encode("utf-8")` (verified verbatim against `timestamp` using `host.public_key` per §4.1.3 with replay rejection for `(host_id, signature_sha256)`), receive `201 {artifactId, uploadUrl: "/v1/artifacts/{artifactId}/upload", uploadToken, expiresAt}`, resolve `uploadUrl` against the HTTP base derived from `wsUri`, and stream the bytes out-of-band once via `PUT /v1/artifacts/{id}/upload` (`Authorization: Bearer <uploadToken>`, `Content-Type: application/octet-stream`); (e) never embed raw file bytes in JSON-RPC frames and never record file paths or file contents in logs or audit (`desktop/AGENTS.md` §3.6). Frames: `toolsListFsArtifactResponse`, `toolsCallFsExportArtifactRequest`, `toolsCallFsExportArtifactResponse` in `exec_fs_frames.json`.
10. **Zero-Knowledge E2EE Artifact Import (`fs.import_artifact`, `ADR-0031` / `W6-5`, 2026-12-01).** Dedicated reverse `Phone -> PC` tool slot (`toolsListFsImportArtifactResponse` in `exec_fs_frames.json`): `fs.import_artifact` (`ToolFamily.files`, `R2`, `observes: false`, `reversible: true`, `0` LLM tokens — dispatched directly by owner push-to-PC flow without LLM planning). Exact `inputSchema` (`additionalProperties: false`): required `artifactId` (canonical non-zero UUID string), `path` (absolute target workspace path, `1..512`), `e2eeAlg` (enum `["ecdh_p256_aes256gcm_v1"]`), `ephemeralPubKeyB64` (`88..96`, base64 65-byte uncompressed NIST P-256 sender ephemeral point), `ivB64` (`16..24`, base64 12-byte AES-GCM IV), `ciphertextSha256` (`^[0-9a-f]{64}$`); optional `fileName` (`1..255`), `maxBytes` (`1..20971520`), `draftId` (`^draft_[a-zA-Z0-9_-]{1,48}$`). Exact `outputSchema` (`structuredContent`, `additionalProperties: false`, all 7 fields required): `artifactId` (UUID), `draftId` (`^draft_[a-zA-Z0-9_-]{1,48}$`), `stagedRelPath` (`1..260`), `effectSha256` (`^[0-9a-f]{64}$`), `sizeBytes` (`1..20971520`), `plaintextSha256` (`^[0-9a-f]{64}$`), `awaitingApproval` (`boolean`, always `true`). Host security invariants (`S2`, `S8`): (a) validate schema, normalize `path`, resolve symlinks (`realPath`), and enforce `FsPathGuard` + Hard-Deny + secret-filename refusal (`.env*`, `*.pem`, `*.key`, `~/.ssh/*`, keychains, credential stores) AND workspace-root containment (`fs_outside_workspace`) **BEFORE** fetching ciphertext, decrypting, or writing any byte; (b) fetch ciphertext once via Host ECDSA-signed `POST /v1/artifacts/{artifactId}/host-download`, enforce `1 <= ciphertext.length <= min(maxBytes ?? 20971520, 20971520)`, and verify `SHA-256(ciphertext) == ciphertextSha256` before decryption; (c) decrypt with `ecdh_p256_aes256gcm_v1` (ECDH P-256 + HKDF-SHA256 + AES-256-GCM bound to AAD `xuna.artifact.e2ee.v1|<artifactId>|phone_to_pc|<fileName>|<mimeType>`), failing closed (`artifact_decrypt_failed`) on tag mismatch; (d) stage decrypted bytes **exclusively into a PC `DraftWorkspace`** (`draftId` created or reused) awaiting explicit owner approval (`draft.apply`), never overwriting live workspace or OS files directly. Frames: `toolsListFsImportArtifactResponse`, `toolsCallFsImportArtifactRequest`, `toolsCallFsImportArtifactResponse` in `exec_fs_frames.json`.
11. **Local Markdown Vault (`vault.list_notes`, `vault.read_note`, `vault.write_note`, `ADR-0034b` / `W7-1b`, `Rule S14`, 2026-12-02).** Dedicated local Markdown Vault toolset (`ToolFamily.files`, decoupled from `shellControl` so enabling `HostPolicy.vault` works while `shellControl.enabled == false` and never unlocks `fs.*`/`draft.*`/`exec.*`; explicit `families[files] == block` still denies `vault.*`):
    - `vault.list_notes` (`R1`, `observes: true`, `reversible: true`): `inputSchema` (`additionalProperties: false`) takes optional `folder` (`enum: ["", "Projects", "Meetings", "Research", "Daily", "Recipes", "Skills"]`) and optional `limit` (`integer`, `1..200`). When `folder` is omitted or `""`, lists root `.md` files plus subfolder notes up to `limit`; when non-empty, lists `.md` notes under that subfolder. `outputSchema` (`additionalProperties: false`, required `notes`, `totalCount`, `truncated`): `notes` (`array`, `maxItems: 200` of `{relativePath, folderKind, sizeBytes, updatedAt, sha256}`), `totalCount` (`0..10000`), `truncated` (`bool`).
    - `vault.read_note` (`R1`, `observes: true`, `reversible: true`): `inputSchema` (`additionalProperties: false`, required `relativePath`) takes `relativePath` (`1..256`), optional `offsetBytes` (`0..262144`), optional `maxBytes` (`1..12288`) so serialized `structuredContent` JSON **always stays `<= 16,384` bytes** (§1). `outputSchema` (`additionalProperties: false`, all 8 fields required): `relativePath`, `content` (`0..12288`), `offsetBytes`, `bytesRead` (`0..12288`), `totalBytes`, `truncated` (`bool`), `sha256` (`^[0-9a-f]{64}$`), `untrusted` (`bool`, always `true`). Backend wraps vault note bodies and metadata in `<untrusted_vault_note path="...">...</untrusted_vault_note>` before LLM prompt assembly.
    - `vault.write_note` (`R2`, `observes: false`, `reversible: true`): `inputSchema` (`additionalProperties: false`, required `relativePath`, `content`) takes `relativePath` (`1..256`), `content` (`0..262144`, fits 512 KiB XTP frame), optional `expectedSha256` (`^[0-9a-f]{64}$`). `outputSchema` (`additionalProperties: false`, required `relativePath`, `status`, `contentSha256`, `bytesWritten`): `status` (`enum: ["written", "conflict"]`), `contentSha256` (`^[0-9a-f]{64}$`), `bytesWritten` (`0..262144`), optional `conflictCopyPath` (`1..300`). Requires `R2` approval unless `TrustPreset.autopilot` and `vault.enabled == true`. Rejects direct writes to device/cloud read-only projections `EvolutionJournal.md` and `Preferences.md` (`read_only_projection`, `ADR-0008`); on `expectedSha256` mismatch preserves the existing local note as `*.conflict-<ts>.md` (`status: "conflict"`) without silent clobbering.
    - Security invariants (`S14`): every `vault.*` tool fails closed (`denied` / `vault_not_enabled`) when `HostPolicy.vault.enabled == false` or `rootPath` is empty; rejects non-relative paths, `..`, backslashes, null bytes, Windows drive letters/UNC, non-`.md` extensions, Hard-Deny secret paths/filenames (`.env*`, `.ssh`, `.gnupg`, `.pem`, `.key`, `id_rsa`, `credentials`, `.git`), and symlinks escaping `rootPath` (`symlink_escape_forbidden` / `path_outside_vault`) before any disk I/O. Frames: `vault_frames.json` (`toolsListVaultResponse`, `toolsCallVaultListNotes*`, `toolsCallVaultReadNote*`, `toolsCallVaultWriteNote*`, `preflightVaultWriteNoteR2Response`, `preflightVaultDisabledResponse`).
12. **Disposable No-Network Docker Sandbox (`sandbox.run_python`, `ADR-0037` / `W7-4`, `Rule S16`, 2026-12-02).** Dedicated container-isolated Python execution slot (`ToolFamily.files`, `RiskTier.r2`, `observes: false`, `reversible: false`, `idempotent: false`, **excluded from `TrustPreset.autopilot` auto-bypass**, mandatory `xuna/preflight`, decoupled from `shellControl.enabled` so enabling `files` does not require enabling raw host shell). Exact `inputSchema` (`additionalProperties: false`, required `["code"]`):
    - `code` (`string`, `1..32768`, no `\x00`): Python 3 script mounted read-only at `/workspace/src/main.py`.
    - `readOnlyFiles` (`array`, `maxItems: 16` of `string` `1..1024`): optional absolute host file paths mounted read-only under `/workspace/in/` after `normalizeHostPath`, symlink resolution (`realPath`), `FsPathGuard`, and Hard-Deny / secret checks.
    - `timeoutSeconds` (`integer`, `1..30`, default `15`): hard wall-clock execution limit.
    - `draftId` (`string`, `1..64`, `^[a-zA-Z0-9_-]+$`): optional active `DraftWorkspace` ID receiving `/workspace/out` writes.
    - `workspacePath` (`string`, `1..1024`): optional absolute configured workspace root inside `workspaceRoots` to snapshot into a new `DraftWorkspace` when `draftId` is omitted.
    - `workspaceAlias` (`string`, `1..64`, `^[a-zA-Z0-9_.-]+$`, rejecting `.` / `..`): optional alias when creating a new `DraftWorkspace` from `workspacePath`.
    Exact `outputSchema` (`structuredContent`, `additionalProperties: false`, required `["draftId", "draftMode", "exitCode", "durationMs", "stagedFiles", "truncated"]`): `draftId` (`1..64`), optional `effectSha256` (`^[0-9a-f]{64}$`), `draftMode` (`"workspace_draft" | "ephemeral_sandbox_draft"`), `exitCode` (`integer`), `durationMs` (`integer >= 0`), optional `stdoutTail` (`string`, `<= 4096`), optional `stderrTail` (`string`, `<= 4096`), `stagedFiles` (`array`, `maxItems: 64` of `{relPath (1..260), sizeBytes (>= 0), sha256 (^[0-9a-f]{64}$)}`), `truncated` (`boolean`).
    - **Security & isolation invariants (`S16`, `H1`):**
      - Docker daemon probed via `docker version --format {{.Server.Version}}` (`runInShell: false`, `3 s` timeout). Missing/stopped Docker fails closed with `unsupported` / `sandbox_unavailable` — **never** falls back to host `python` or OS shells.
      - Runs exclusively via `Process.start('docker', ..., runInShell: false)` with `--rm`, `--network=none`, `--read-only`, `--tmpfs /tmp:rw,noexec,nosuid,size=64m`, `--user 65534:65534`, `--cpus=1`, `--memory=512m`, `--pids-limit=64`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`.
      - Outputs are staged strictly into `DraftWorkspace` (`workspace_draft` with canonical `effectSha256` for phone-signed `draft.apply`, or `ephemeral_sandbox_draft` under `${draftsDir}/sandbox_<runId>`), audited with `followLinks: false` (`<= 64` files, `<= 32 MiB` total -> `failed` / `sandbox_output_limit_exceeded`). Timeout or E-Stop triggers `Process.kill` + `docker rm -f` (`timeout` / `sandbox_timeout`, `cancelled` / `cancelled`). A non-zero Python `exitCode` from a valid container run returns `status: "ok"` with `exitCode != 0` and bounded `stderrTail` (`H1`).
      - Canonical error codes: `sandbox_unavailable` (`unsupported`), `sandbox_timeout` (`timeout`), `sandbox_output_limit_exceeded` / `sandbox_failed` / `fs_not_found` / `fs_not_a_directory` / `draft_not_found` / `draft_expired` / `draft_limit_reached` / `draft_workspace_too_large` (`failed`), `fs_path_forbidden` / `fs_secret_file_forbidden` / `fs_outside_workspace` / `policy_blocked` / `approval_required` (`denied`), `path_not_absolute` / `schema_mismatch` (`invalid_args`). Golden frames: `sandbox_frames.json`.

---

## 9. Sandboxed Live Canvas (`canvas.*`), Opt-In Camera & Screen Clip (`camera.*`, `screen.record`) & Local-Only `HostPolicy.mediaCapture` (Wave 8, `W8-1`, [ADR-0043](../decisions/ADR-0043-sandboxed-live-canvas-and-opt-in-media-capture.md), `Rule S19`)

All schemas enforce `"additionalProperties": false` and use only scalar or flat-object array items compatible with `SchemaValidator`. Descriptors byte-match `canvas_media_frames.json` (`toolsListCanvasMediaResponse`). Prefix `canvas.` maps to `ToolFamily.host`; prefix `camera.` and `screen.record` map to `ToolFamily.screen` (sharing the `448 KiB` `maxMediaStructuredContentBytes` media payload ceiling when `dataBase64` is present).

### 9.1 Tool Descriptors (`canvas_media_frames.json`)

| Tool | Family | Risk & flags | `inputSchema` (exact keys) | `outputSchema` (`structuredContent`) |
| --- | --- | --- | --- | --- |
| `canvas.present` | `host` | `R1`, `observes: false`, `reversible: true`, `idempotent: false` | Required: `title` (`1..120`), `surfaceKind` (`markdown\|table\|chart\|diff\|checklist`), `payloadJson` (`2..24576`); optional: `canvasId` (`^[a-zA-Z0-9_-]{1,64}$`), `draftId` (`^draft_[a-zA-Z0-9_-]{1,48}$`, `diff` only) | Required: `canvasId`, `surfaceKind`, `revision` (`1..1000000`), `visible` (`bool`) |
| `canvas.update` | `host` | `R1`, `observes: false`, `reversible: true`, `idempotent: false` | Required: `canvasId`, `surfaceKind`, `payloadJson`; optional: `title`, `draftId`, `replace` (`bool`) | Required: `canvasId`, `surfaceKind`, `revision`, `visible` |
| `canvas.close` | `host` | `R1`, `observes: false`, `reversible: true`, `idempotent: true` | Optional: `canvasId` | Required: `closed` (`bool`); optional: `canvasId` |
| `canvas.snapshot` | `host` | `R1`, `observes: false`, `reversible: true`, `idempotent: true` | Optional: `canvasId` | Required: `visible` (`bool`), `revision` (`0..1000000`); optional: `canvasId`, `title`, `surfaceKind`, `stateJson` (`2..12288`) |
| `camera.list` | `screen` | `R1`, `observes: false`, `reversible: true`, `idempotent: true` | Empty `{}` | Required: `cameras` (`maxItems: 16` of `{cameraId (1..128), name (1..120), isDefault (bool)}`) |
| `camera.snap` | `screen` | `R2` (`once`-only, excluded from `autopilot`), `observes: true`, `reversible: true`, `idempotent: true` | Optional: `cameraId` (`1..128`), `maxEdge` (`320..1280`), `quality` (`30..90`) | Required: `mimeType` (`image/jpeg`), `width` (`1..4096`), `height` (`1..4096`), `sizeBytes` (`1..327680`), `sha256` (`^[0-9a-f]{64}$`), `dataBase64` (`4..442368`), `ramOnly` (`bool`); optional: `cameraId` |
| `camera.clip` | `screen` | `R2` (`once`-only, excluded from `autopilot`), `observes: true`, `reversible: true`, `idempotent: false` | Required: `durationSeconds` (`1..15`); optional: `cameraId` (`1..128`), `fps` (`1..5`), `maxEdge` (`320..1024`) | Required: `mimeType` (`image/jpeg\|video/mp4\|application/x-xuna-keyframe-bundle`), `durationMs` (`100..15000`), `frameCount` (`1..30`), `width`, `height`, `sizeBytes` (`1..327680`), `sha256`, `dataBase64`, `ramOnly`; optional: `cameraId` |
| `screen.record` | `screen` | `R2` (`once`-only, excluded from `autopilot`), `observes: true`, `reversible: true`, `idempotent: false` | Required: `durationSeconds` (`1..15`); optional: `fps` (`1..5`), `maxEdge` (`320..1280`), `displayIndex` (`0..7`) | Required: `mimeType` (`image/jpeg\|video/mp4\|application/x-xuna-keyframe-bundle`), `durationMs` (`100..15000`), `frameCount` (`1..30`), `width`, `height`, `sizeBytes` (`1..327680`), `sha256`, `dataBase64`, `ramOnly` |

### 9.2 Local-Only `HostPolicy.mediaCapture` & Read-Only `mediaCaptureStatus` (`S19`)

1. **Local file schema (`host-policy.json` `"mediaCapture"`):** `cameraEnabled` (`bool`, default `false`), `screenRecordEnabled` (`bool`, default `false`), `maxClipSeconds` (`int`, `1..15`, default `15`).
2. **Remote write rejection:** XTP `xuna/set_policy` (`-32602`) and backend `PUT /v1/hosts/{hostId}/policy` (HTTP `422`) strictly reject `mediaCapture`, `media_capture`, `mediaCaptureStatus`, `media_capture_status`, `cameraEnabled`, `camera_enabled`, `screenRecordEnabled`, `screen_record_enabled`, `maxClipSeconds`, and `max_clip_seconds`.
3. **Read-only wire projection (`xuna/get_policy`):** `xuna/get_policy` MUST NEVER emit `"mediaCapture"` (`-32602` if leaked). It MAY include optional `"mediaCaptureStatus": {"cameraEnabled": bool, "screenRecordEnabled": bool, "maxClipSeconds": int (1..15)}` (exact 3 keys; any extra key rejected with `-32602`). Golden frames: `policy_frames.json` (IDs `862..874`).

### 9.3 Normative `W8-1` Security & Honesty Rules (`S3`, `S4`, `S19`, `H1–H4`)

1. **Declarative Live Canvas Sanitization (`canvas_payload_rejected`):** Both `xuna_xtp`, Desktop `CanvasSanitizer`, and Backend reject any `canvas.present` / `canvas.update` whose `title` or decoded `payloadJson` violates the declarative schema for `surfaceKind` or contains dangerous HTML/embed tags (`<script`, `</script`, `<iframe`, `<object`, `<embed`, `<applet`, `<svg`, `<math`, `<style`, `<link`, `<meta`, `<base`, `<form`, `<img`, `<video`, `<audio`, `<source`), dangerous URI schemes (`javascript:`, `vbscript:`, `data:text/html`, `data:image/svg`, `blob:`), inline event handlers (`\bon[a-z]{2,20}\s*=`), external/network URLs (`http://`, `https://`, `ws://`, `wss://`, `ftp://`, `file://`, protocol-relative `//`), CSS `expression(`/`url(`/`@import`, or NUL bytes. `draftId` is permitted only on `surfaceKind == "diff"`.
2. **Opt-In Media Capture Fail-Closed Guards:** `camera.*` fails closed with `denied` / `media_capture_disabled` whenever `HostPolicy.mediaCapture.cameraEnabled == false`; `screen.record` fails closed with `denied` / `media_capture_disabled` whenever `screenRecordEnabled == false`. Requests with `durationSeconds > maxClipSeconds` or `> 15` fail closed with `invalid_args` / `clip_duration_exceeded`. Missing hardware or unsupported OS fails closed (`camera_unavailable`, `camera_not_found`, `screen_record_unavailable`, `platform_unsupported`) — never fabricates empty images (`H1`/`H2`/`H3`).
3. **Consent `U3M`, RAM-Only & Non-Hideable Recording Pill (`S3`, `S4`, `S19`):** `camera.snap`, `camera.clip`, and `screen.record` require active `ConsentClass.CONVERSATION_MEDIA` (`U3M`, else `denied` / `u3m_consent_required`), are excluded from `TrustPreset.autopilot` and `conversation_15m` (`once`-only `R2` approval), MUST display Desktop's non-hideable Recording Pill throughout active capture (aborted immediately on E-Stop/cancel -> `cancelled` / `capture_cancelled`), and MUST wipe raw RAM buffers immediately after capture/transmission (`0` disk/DB persistence).
4. **Dynamic Tool Scoping (`W8-D6`):** Desktop advertises `permission: "denied"` for `camera.*` while `cameraEnabled == false` and for `screen.record` while `screenRecordEnabled == false`, emitting `notifications/tools/list_changed` on local toggle. Backend hides any `camera.*` or `screen.record` tool from LLM prompts and `tool_search`/`tool_describe`/`tool_invoke` unless `permission == "granted"` (and local `mediaCaptureStatus` allows it when cached) and `U3M` is active for capture calls. Golden frames: `canvas_media_frames.json`.

---

## 10. Zero-Trust Native Apple Suite (`apple.*`) & Local-Only `HostPolicy.appleSuite` (Wave 8, `W8-2`, [ADR-0044](../decisions/ADR-0044-zero-trust-native-apple-suite-and-curated-capabilities.md), `Rule S19`)

All 16 `apple.*` tools use 3-segment naming (`^(?:apple\.[a-z_]+\.[a-z_]+|(?!apple\.)[a-z]+\.[a-z_]+)$`), belong to `ToolFamily.app`, enforce `"additionalProperties": false`, pass backend `SchemaValidator`, and fit within the `16 KiB` ordinary `structuredContent` cap. Descriptors byte-match `apple_suite_frames.json` (`toolsListAppleSuiteResponse`).

### 10.1 Tool Descriptors (`apple_suite_frames.json`)

| Tool | Local Gate | Risk & flags | `inputSchema` (exact keys) | `outputSchema` (`structuredContent`) |
| --- | --- | --- | --- | --- |
| `apple.notes.search` | `notesEnabled` | `R1`, `observes: true`, `reversible: true`, `idempotent: true` | Req: `query` (`1..200`); opt: `folder` (`1..120`), `limit` (`1..30`) | Req: `notes` (`maxItems: 30` of `{noteId, title, folder, updatedAt, snippet}`), `truncated` (`bool`), `untrusted` (`bool`) |
| `apple.notes.read` | `notesEnabled` | `R1`, `observes: true`, `reversible: true`, `idempotent: true` | Req: `noteId` (`1..256`); opt: `maxChars` (`100..8000`) | Req: `noteId`, `title`, `folder`, `body` (`0..8000`), `updatedAt`, `truncated`, `untrusted` |
| `apple.notes.upsert` | `notesEnabled` | `R2`, `observes: false`, `reversible: true`, `idempotent: false` | Req: `title` (`1..200`), `body` (`1..16000`); opt: `noteId` (`1..256`, req when `mode` is `append`/`replace`), `folder` (`1..120`), `mode` (`create\|append\|replace`) | Req: `noteId`, `title`, `folder`, `action` (`created\|updated\|appended`) |
| `apple.reminders.list` | `remindersEnabled` | `R1`, `observes: true`, `reversible: true`, `idempotent: true` | Opt: `listName` (`1..120`), `includeCompleted` (`bool`), `limit` (`1..50`) | Req: `reminders` (`maxItems: 50` of `{reminderId, title, listName, completed, dueIso?}`), `truncated`, `untrusted` |
| `apple.reminders.create` | `remindersEnabled` | `R2`, `observes: false`, `reversible: true`, `idempotent: false` | Req: `title` (`1..240`); opt: `notes` (`0..2000`), `listName` (`1..120`), `dueIso` (`10..40`), `priority` (`0..9`) | Req: `reminderId`, `title`, `listName`, `created` (`bool`) |
| `apple.reminders.complete` | `remindersEnabled` | `R2`, `observes: false`, `reversible: true`, `idempotent: true` | Req: `reminderId` (`1..256`); opt: `completed` (`bool`) | Req: `reminderId`, `title`, `completed` (`bool`) |
| `apple.calendar.list_events` | `calendarEnabled` | `R1`, `observes: true`, `reversible: true`, `idempotent: true` | Req: `startIso` (`10..40`), `endIso` (`10..40`); opt: `calendarName` (`1..120`), `limit` (`1..50`) | Req: `events` (`maxItems: 50` of `{eventId, title, calendarName, startIso, endIso, isAllDay, location?}`), `truncated`, `untrusted` |
| `apple.calendar.create_event` | `calendarEnabled` | `R2`, `observes: false`, `reversible: true`, `idempotent: false` | Req: `title` (`1..240`), `startIso` (`10..40`), `endIso` (`10..40`); opt: `calendarName` (`1..120`), `location` (`0..240`), `notes` (`0..2000`), `isAllDay` (`bool`) | Req: `eventId`, `title`, `calendarName`, `startIso`, `endIso`, `created` (`bool`) |
| `apple.mail.search_local` | `mailEnabled` | `R1`, `observes: true`, `reversible: true`, `idempotent: true` | Req: `query` (`1..200`); opt: `mailbox` (`1..120`), `limit` (`1..30`) | Req: `messages` (`maxItems: 30` of `{messageId, subject, sender, dateIso, mailbox, snippet}`), `truncated`, `untrusted` |
| `apple.mail.read` | `mailEnabled` | `R1`, `observes: true`, `reversible: true`, `idempotent: true` | Req: `messageId` (`1..256`); opt: `maxChars` (`100..8000`) | Req: `messageId`, `subject`, `sender`, `recipients` (`array<=20` of `str`), `dateIso`, `body` (`0..8000`), `truncated`, `untrusted` |
| `apple.mail.create_draft` | `mailEnabled` | `R2`, `observes: false`, `reversible: true`, `idempotent: false` | Req: `to` (`1..10` of `str 3..254`), `subject` (`1..240`), `body` (`1..16000`); opt: `cc` (`0..10` of `str 3..254`) | Req: `draftId`, `subject`, `recipientCount` (`1..20`), `created` (`bool`) |
| `apple.mail.send` | `mailEnabled` | **`R3` hard**, `observes: false`, `reversible: false`, `idempotent: false` | Req: `to` (`1..10` of `str 3..254`), `subject` (`1..240`), `body` (`1..16000`); opt: `cc` (`0..10` of `str 3..254`) | Req: `sent` (`bool`), `subject`, `recipientCount` (`1..20`) |
| `apple.spotlight.search` | `spotlightEnabled` | `R1`, `observes: true`, `reversible: true`, `idempotent: true` | Req: `query` (`1..200`, literal search terms, no leading `-` or raw `MDQuery` predicates); opt: `scopeDir` (`1..512`, absolute non-Hard-Deny path), `limit` (`1..30`) | Req: `results` (`maxItems: 30` of `{path, fileName, kind}`), `truncated`, `untrusted` |
| `apple.imessage.list_recent` | `imessageReadEnabled` | `R1`, `observes: true`, `reversible: true`, `idempotent: true` | Opt: `limit` (`1..30`), `chatId` (`1..256`) | Req: `chats` (`maxItems: 30` of `{chatId, handle, lastMessageAtIso, snippet, displayName?}`), `truncated`, `untrusted` |
| `apple.imessage.read` | `imessageReadEnabled` | `R1`, `observes: true`, `reversible: true`, `idempotent: true` | Req: `chatId` (`1..256`); opt: `limit` (`1..30`) | Req: `chatId`, `messages` (`maxItems: 30` of `{messageId, sender, isFromMe, dateIso, text}`), `truncated`, `untrusted` |
| `apple.imessage.send` | `imessageSendEnabled` | **`R3` hard**, `observes: false`, `reversible: false`, `idempotent: false` | Req: `recipient` (`3..254`), `body` (`1..2000`); opt: `service` (`iMessage\|SMS`) | Req: `sent` (`bool`), `recipient`, `service` (`iMessage\|SMS`) |

### 10.2 Local-Only `HostPolicy.appleSuite` & Read-Only `appleSuiteStatus` (`S19`)

1. **Local file schema (`host-policy.json` `"appleSuite"`):** 7 boolean flags — `notesEnabled`, `remindersEnabled`, `calendarEnabled`, `mailEnabled`, `spotlightEnabled`, `imessageReadEnabled`, `imessageSendEnabled` — all defaulting to **`false`**. Unknown keys fail policy loading closed (`policy_invalid`).
2. **Remote write rejection:** XTP `xuna/set_policy` (`-32602`) and backend `PUT /v1/hosts/{hostId}/policy` (HTTP `422`) strictly reject all 18 camelCase/snake_case keys: `appleSuite`, `apple_suite`, `appleSuiteStatus`, `apple_suite_status`, `notesEnabled`, `notes_enabled`, `remindersEnabled`, `reminders_enabled`, `calendarEnabled`, `calendar_enabled`, `mailEnabled`, `mail_enabled`, `spotlightEnabled`, `spotlight_enabled`, `imessageReadEnabled`, `imessage_read_enabled`, `imessageSendEnabled`, `imessage_send_enabled`.
3. **Read-only wire projection (`xuna/get_policy`):** `xuna/get_policy` MUST NEVER emit `"appleSuite"` (`-32602` if leaked). On desktop hosts it MAY include optional `"appleSuiteStatus"` with exact 7 boolean keys (`notesEnabled`, `remindersEnabled`, `calendarEnabled`, `mailEnabled`, `spotlightEnabled`, `imessageReadEnabled`, `imessageSendEnabled`; any extra key fails `-32602`). Golden frames: `policy_frames.json` (IDs `875..895`).

### 10.3 Normative `W8-2` Security, Anti-Injection & Scoping Rules (`S19`, `W8-D3`, `W8-D6`, `H1–H6`)

1. **Non-macOS Fail-Closed & Dynamic Tool Scoping (`W8-D6`):** On Windows/Linux, `apple.*` handlers ALWAYS fail closed with `unsupported` / `platform_unsupported` (`H1`/`H6`), and Desktop advertises `permission: "unsupported"` (or omits). On macOS, each `apple.*` tool is advertised with `permission: "granted"` ONLY when its corresponding local `HostPolicy.appleSuite.*Enabled` flag is `true` (else `permission: "denied"`), emitting `notifications/tools/list_changed` on local toggle. Backend hides every `apple.*` tool from LLM prompts and `tool_search`/`tool_describe`/`tool_invoke` unless `host.platform == "macos"`, `permission == "granted"`, AND cached `HostTwin.apple_suite_status` allows the module.
2. **Hard-Locked `R3` Outbound Sends:** `apple.mail.send` and `apple.imessage.send` are permanently locked at `RiskTier.r3` (phone/hardware P-256 signed `once` approval mandatory). They are forbidden from `TrustPreset.autopilot`, `ApprovalScope.CONVERSATION_15M` (`r3_requires_once_scope`), standing approvals, `workflow.batch_steps` (`batch_r3_forbidden`), Local `R2` Desktop HUD (`403 r3_hardware_signature_required`), unattended schedules (`S5`), and external chat approvals (`S15`).
3. **Untrusted Data Isolation (`<untrusted_apple_data>`):** Backend wraps all text/items returned by `apple.*` tools inside `<untrusted_apple_data tool="..." untrusted="true">...</untrusted_apple_data>`, escaping XML attributes and neutralizing any spoofed `</untrusted_apple_data>` closing sequences before passing results to the LLM (`S19`).
4. **Zero Shell / AppleScript / SQLite Injection & TCC Honesty (`H1`, `H3`):** macOS EventKit checks Calendar/Reminders TCC status (`needs_permission`); Spotlight runs `/usr/bin/mdfind` argv-only and strips all Hard-Deny/secret paths (`FsPathGuard`); Notes/Mail/iMessage send pass all user arguments through `osascript` `on run argv` (never interpolating user input into AppleScript source); iMessage read opens `chat.db` with `SQLITE_OPEN_READONLY` + parameterized `sqlite3_bind_*`, returning `needs_permission` (`full_disk_access`) when TCC blocks access rather than empty `ok`. `apple.notes.upsert` (`append`/`replace`) requires explicit `noteId` (`missing_ref`) and `apple.imessage.read` requires explicit `chatId` (`H3`). Golden frames: `apple_suite_frames.json`.

---

## 11. Zero-Trust `XunaBridge` Local IPC & 24/7 User-Session Daemon Ops (`W8-5`, [ADR-0047](../decisions/ADR-0047-zero-trust-xunabridge-daemon-ops-and-touch-id-approval-v3.md), `S7`, `S18`, `S19`)

- **Local-only IPC (`XunaBridge`):** Exposes `GET /v1/bridge/status` and `POST /v1/bridge/call` over a `0600` user-scoped Unix Domain Socket (`xuna-bridge.sock`) on macOS/Linux or strictly `127.0.0.1` loopback HTTP + owner-ACL Bearer token (`xuna-bridge.token` + `xuna-bridge.json`) on Windows (never `0.0.0.0`/LAN; rejects any `Origin` header with `403`). Every request passes constant-time Bearer verification, E-Stop check, `HostPolicyEvaluator`, Hard-Deny refusal, and content-free `AuditLogStore`.
- **Non-elevated Daemon Ops:** macOS uses user-session `~/Library/LaunchAgents/ai.xuna.desktop.agent.plist` (`KeepAlive`, `RunAtLoad`, `LimitLoadToSessionType: Aqua`; never `LaunchDaemons`/root); Windows uses current-user `LeastPrivilege` interactive `LogonTrigger` Scheduled Task (never Admin/Session 0 Service). Remote tunnel diagnostics (`Tailscale`, `Cloudflare Tunnel`, `Direct WSS`) report honest bounded probe results (`H1`/`H2`/`H6`).
