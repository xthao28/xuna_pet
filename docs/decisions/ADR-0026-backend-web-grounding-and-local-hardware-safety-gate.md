# ADR-0026 — Backend Live Web Grounding & Local Hardware Safety Gate

Date: 2026-11-28. **Status: Approved (owner-approved 2026-11-27: `D7`, `D8`, `D9` in [Wave 5 Plan](../roadmap/XUNA_WAVE5_UTILITY_PLAN_2026-11-27.md)); Stage 0 Contract Lock (2026-11-28).** Extends [ADR-0012](ADR-0012-host-actions.md), [ADR-0013](ADR-0013-host-identity-and-sessions.md), [ADR-0018](ADR-0018-power-user-shell-and-direct-fs.md), [ADR-0019](ADR-0019-draft-workspace-and-effect-bound-approval.md), [ADR-0020](ADR-0020-pet-cryptographic-cosigning-and-signed-estop.md), and [ADR-0022](ADR-0022-away-from-desk-push-and-ephemeral-artifacts.md).

## Context

- Phase W5-5 closes two practical utility gaps ([Wave 5 Plan](../roadmap/XUNA_WAVE5_UTILITY_PLAN_2026-11-27.md) §2 Phase W5-5):
  1. **Backend Live Web Grounding (`S6`, `D8`):** XUNA turns currently cannot search the live web or fetch public HTTPS documentation when no desktop host is paired, or combine live web facts cleanly with local workspace actions without exposing the backend to Server-Side Request Forgery (SSRF), DNS rebinding, or indirect prompt injection.
  2. **Local Hardware Safety Gate (`S7`, `F3`):** Owners using external local CLI/coding agents on their workstation lack a fail-closed, local-only approval gate that evaluates proposed commands/paths via `ExecCommandClassifier` + `FsPathGuard` and escalates `R2`/`R3` operations to the owner's phone and ESP32-S3 hardware co-signer (`F3` ECDSA P-256 + 6-digit anti-blind-signing code).
- Existing codebase size/complexity ratchets leave **zero LOC headroom** on several key hubs:
  - Backend: [orchestrator.py](../../backend/src/xuna_backend/modules/actions/application/orchestrator.py) is at `450 / 450` LOC (`fileMaxLoc`), while [catalog.py](../../backend/src/xuna_backend/modules/actions/application/catalog.py) (`build_tool_catalog` `118`, CC `34`), [tool_discovery.py](../../backend/src/xuna_backend/modules/actions/application/tool_discovery.py) (`610`), [chat_turn.py](../../backend/src/xuna_backend/modules/conversation/application/chat_turn.py) (`1088`), [mesh_turn_helper.py](../../backend/src/xuna_backend/modules/conversation/application/mesh_turn_helper.py) (`633`), [conversation/api/routes.py](../../backend/src/xuna_backend/modules/conversation/api/routes.py) (`955`, `turn` `577`), [conversation/api/websocket.py](../../backend/src/xuna_backend/modules/conversation/api/websocket.py) (`1274`), and [actions/api/routes.py](../../backend/src/xuna_backend/modules/actions/api/routes.py) (`1184`) are frozen in [backend/tests/code_budget_baseline.json](../../backend/tests/code_budget_baseline.json).
  - Desktop & `xuna_xtp`: [policy_models.dart](../../desktop/packages/xuna_xtp/lib/src/policy/policy_models.dart) (`769`, `HostPolicy` `370`, `HostPolicy.fromJson` `154`/CC `25`) is frozen in [xuna_xtp code_budget_baseline.json](../../desktop/packages/xuna_xtp/test/code_budget_baseline.json); [policy_tab_view.dart](../../desktop/lib/features/ui/widgets/policy_tab_view.dart) (`550`), `desktop_agent_controller.dart` (`587`), and `host_tool_dispatcher.dart` (`1404`) are frozen in [desktop code_budget_baseline.json](../../desktop/test/code_budget_baseline.json).
  - Mobile: [home_action_approval_sheet.dart](../../mobile/lib/features/home/presentation/widgets/home_action_approval_sheet.dart) (`606`, `HomeActionApprovalSheet` `351`, `build` `256`/CC `17`) has zero headroom and [action_event_mapper.dart](../../mobile/lib/features/actions/data/mapper/action_event_mapper.dart) is capped at `809` (`parsePendingAction` `136`/CC `33`) in [mobile code_budget_baseline.json](../../mobile/test/code_budget_baseline.json).
- All contracts in this ADR enforce [Honest-Code Rules `H1–H10`](../architecture/XUNA_HONEST_CODE_RULES.md), [XUNA Code Standards](../architecture/XUNA_CODE_STANDARDS.md), [Security & Teamwork Rules `S1`, `S6`, `S7`, `T1–T6`](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md), zero DB migrations (Alembic stays at `0027`), zero new package dependencies, and zero XTP fixture changes.

## Decision

---

## Part A — Backend Live Web Grounding (`modules/web_grounding/`, `S6`, `D8`)

### A.1 Module Layout & Zero-Bloat Seam Registration

- **Dedicated module:** Create `backend/src/xuna_backend/modules/web_grounding/` following `backend/AGENTS.md` §2:
  - `domain/ssrf_guard.py` (stdlib only: URL validation, IP classification, redirect & size/timeout bounds)
  - `domain/untrusted_web.py` (stdlib only: `<untrusted_web_content>` delimiter framing, closing-tag escaping, citation normalization)
  - `application/ports.py` (`DnsResolver`, `WebSearchProvider`, `WebPageFetcher`)
  - `application/schemas.py` (`WEB_SEARCH_FUNCTION = "web__search"`, `WEB_FETCH_FUNCTION = "web__fetch"`, strict JSON tool schemas with `additionalProperties: False`)
  - `application/use_cases.py` (`WebSearchUseCase`, `WebFetchUseCase`)
  - `application/internal_tools.py` (`build_internal_web_tool_specs`, `dispatch_internal_web_tool`, `merge_turn_tools` — pure application bridge)
  - `infrastructure/safe_fetcher.py` (explicit `socket.getaddrinfo` + IP-pinned TLS connection + manual redirect loop using `httpx==0.28.1` / stdlib `ssl`)
  - `infrastructure/search_provider.py` (provider adapter supporting `"brave"` and `"searxng"` per `D8`)
  - `wiring.py` (`wire_web_grounding(app)` sets `app.state.web_grounding_dispatcher`)
- **Tool Availability Without Paired Desktop Host & Zero Baseline Growth:**
  - `web__search` and `web__fetch` are **backend-owned read-only (`R1`) internal tools**. They MUST be available in chat and voice tool turns even when **no desktop host is paired** (`client_caps` is empty or `CAP_HOST_ACTIONS_V1` is absent).
  - Do **NOT** grow `orchestrator.py` above `450` LOC and do **NOT** increase LOC or cyclomatic complexity on `catalog.py::build_tool_catalog`, `tool_discovery.py`, `chat_turn.py`, `mesh_turn_helper.py`, `conversation/api/routes.py`, or `conversation/api/websocket.py`.
  - **Wiring mechanism:**
    - `modules/web_grounding/application/internal_tools.py` exposes `merge_internal_web_tools(host_tools, *, web_dispatcher)` (appending `web__search` and `web__fetch` while respecting `MAX_CATALOG_TOOLS = 36`) and `wrap_internal_tool_runner(base_runner, *, web_dispatcher, action_ctx_factory)`.
    - When `call.name in {"web__search", "web__fetch"}`, `wrap_internal_tool_runner` (and `Orchestrator.handle_call` if routed via `unattended_guard` / sibling internal bridge with net `<= 0` LOC on `orchestrator.py`) dispatches directly to `web_dispatcher` without entering `HostCallPipeline` or checking `CAP_HOST_ACTIONS_V1`.
    - Integrating into `conversation/api/routes.py` (`turn`) and `conversation/api/websocket.py` (`voice_websocket_endpoint`) replaces/extracts an equivalent block into a sibling helper so net LOC and CC on every frozen baseline entry remain `<= 0`.
    - Register `web__search` and `web__fetch` in `backend/tests/modules/actions/test_prompt_catalog_drift.py` (`_backend_builtin_schemas()`).

### A.2 Configuration (`core/config.py`, `D8`)

- Add `_WebGroundingEnvConfig` (`TypedDict`) and `_web_grounding_settings_from_env(source)` in [config.py](../../backend/src/xuna_backend/core/config.py) unpacked into `Settings.from_env` (`**_web_grounding_settings_from_env(source)`), matching `_push_settings_from_env` / `_artifact_settings_from_env` / `_scheduler_settings_from_env` so `Settings.from_env` stays `<= 75` LOC:
  - `XUNA_WEB_SEARCH_PROVIDER` -> `web_search_provider: str = ""` (`""`, `"brave"`, or `"searxng"`; any other non-empty value fails fast in `Settings.__post_init__`)
  - `XUNA_WEB_SEARCH_API_KEY` -> `web_search_api_key: str = ""` (never logged, never in `Settings.__repr__`)
  - `XUNA_WEB_SEARCH_BASE_URL` -> `web_search_base_url: str = ""` (SearXNG instance base URL; validated via `SsrfGuard` before outbound calls)
  - `XUNA_WEB_GROUNDING_TIMEOUT_S` -> `web_grounding_timeout_s: float = 10.0` (must satisfy `0 < timeout <= 10.0`)
- **Fail-closed unconfigured behavior (`H1`):**
  - If `web_search_provider == ""` (or `"brave"` with empty `web_search_api_key`, or `"searxng"` with empty/invalid `web_search_base_url`), `web__search` MUST return `status: "unsupported"`, `errorCode: "web_search_not_configured"` — **never** fabricated or cached sample results (`H1`, `H2`).

### A.3 `SsrfGuard` & IP-Pinned Safe Fetcher (`S6`, Fail-Closed)

Every URL processed by `web__fetch` (including every redirect `Location` target) and configured SearXNG base URLs MUST pass `SsrfGuard` + IP pinning before any TCP/TLS byte is sent:

1. **URL & Scheme Parsing:**
   - Maximum URL length `2048` chars; reject ASCII control characters (`< 0x20`, `0x7f`) and invalid surrogates.
   - **`https://` scheme ONLY** (case-insensitive). Reject `http://`, `file://`, `ftp://`, `data://`, `gopher://`, `javascript:`, or unknown schemes fail-closed (`ssrf_scheme_forbidden` / `422`).
   - Reject embedded `userinfo` (`user:pass@host`) (`ssrf_userinfo_forbidden`).
   - Enforce **strict port `443` only** by default (reject explicit non-443 ports such as `:80`, `:8080`, `:22`, `:6379` with `ssrf_port_forbidden`).
   - Normalize IDN hostnames to ASCII punycode and reject empty labels, trailing dots, single-label hosts (`localhost`, `metadata`), and local/internal suffixes (`.localhost`, `.local`, `.internal`, `.localdomain`, `.lan`, `.home.arpa`, `metadata.google.internal`, `metadata.goog`, `instance-data`).
   - Reject raw IPv4/IPv6 literals in URLs unless resolved & verified public (policy recommendation: reject literal IPs in `web__fetch` input as `ssrf_ip_literal_forbidden`, AND validate every resolved IP after DNS!).
2. **Explicit DNS Resolution (`socket.getaddrinfo`) + Non-Public IP Blocking:**
   - Resolve `(ascii_host, 443)` explicitly via `socket.getaddrinfo(..., type=socket.SOCK_STREAM)`. Fail closed (`web_fetch_dns_failed`) if resolution returns zero addresses or raises `OSError`.
   - Validate **ALL** returned IP addresses (`ipaddress.ip_address`); if **any** returned address is non-public, reject the entire target (`ssrf_private_ip_blocked`).
   - **Blocked ranges (IPv4 & IPv6, including IPv4-mapped IPv6 `::ffff:0:0/96`, IPv4-compatible `::/96`, NAT64 `64:ff9b::/96`, 6to4 `2002::/16`, Teredo `2001::/32`):**
     - Loopback (`127.0.0.0/8`, `::1/128`)
     - RFC1918 Private (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`)
     - Link-local & Cloud Metadata (`169.254.0.0/16`, `fe80::/10`)
     - CGNAT (`100.64.0.0/10`)
     - IPv6 ULA (`fc00::/7`)
     - Unspecified (`0.0.0.0/8`, `::/128`)
     - Multicast (`224.0.0.0/4`, `ff00::/8`), Reserved / Benchmarking / Documentation / Broadcast (`192.0.0.0/24`, `192.0.2.0/24`, `198.18.0.0/15`, `198.51.100.0/24`, `203.0.113.0/24`, `240.0.0.0/4`, `255.255.255.255/32`, `2001:db8::/32`).
     - For IPv6, permit global unicast (`2000::/3`) only when not matching any special-purpose prefix above (and recursively validate embedded IPv4 addresses).
3. **IP Pinning (Anti-DNS-Rebinding) & Outbound Hygiene:**
   - Connect directly to the first validated resolved IP address on port `443` while configuring TLS `server_hostname = ascii_host` (SNI + certificate hostname verification) and setting HTTP `Host: <ascii_host>` header. The HTTP client MUST NOT perform a second unpinned DNS lookup.
   - **Never** forward XUNA owner auth headers, cookies, device keys, or internal secrets (`Authorization`, `Cookie`, `X-Forwarded-*`).
4. **Manual Redirect Validation (`follow_redirects=False`):**
   - Execute outbound requests with `follow_redirects=False`.
   - On `301`, `302`, `303`, `307`, `308`, resolve `Location` against the current hop URL, enforce max **`<= 3` redirect hops** (`web_fetch_too_many_redirects` on hop 4), and re-run the complete `SsrfGuard` + DNS + IP-pinning check on every hop before connecting.
5. **Hard Time & Size Caps:**
   - Total request timeout: `<= 10.0` seconds (`web_fetch_timeout` on expiry).
   - Raw downloaded payload: stream chunks and abort immediately if bytes exceed **`2_097_152` bytes (2 MiB)** (`web_fetch_too_large`).
   - Cleaned extracted text: strip scripts/styles/markup deterministically via Python stdlib `html.parser`, normalize whitespace, and truncate to **`<= 262_144` characters/bytes (256 KiB)** (and bounded per tool turn output).

### A.4 Search Provider Adapters (`D8`) & Untrusted Framing (`S6`)

- **Provider adapters (`infrastructure/search_provider.py`):**
  - `"brave"`: HTTPS `GET https://api.search.brave.com/res/v1/web/search` with header `X-Subscription-Token: <XUNA_WEB_SEARCH_API_KEY>`, timeout `<= 10.0s`, returning normalized `(title, url, snippet)` results.
  - `"searxng"`: HTTPS `GET <XUNA_WEB_SEARCH_BASE_URL>/search?format=json&q=...` with `XUNA_WEB_SEARCH_BASE_URL` validated via `SsrfGuard` (`https://`, non-private IP pinning), timeout `<= 10.0s`, returning normalized `(title, url, snippet)` results.
  - Upstream HTTP errors, timeouts, or malformed JSON fail closed with `status: "failed"`, `errorCode: "web_search_unavailable"` (`H1`, `H4`).
- **Tool Contracts & Untrusted Delimiters (`S6`):**
  - `web__search` input: `{query: str (1..400), maxResults?: int (1..8, default 5), recencyDays?: int (1..365)}`, `additionalProperties: False`.
  - `web__fetch` input: `{url: str (1..2048), maxChars?: int (200..32000, default 12000)}`, `additionalProperties: False`.
  - Every returned search snippet (`title`, `snippet`) and fetched page body MUST be wrapped inside:
    ```text
    <untrusted_web_content source_url="https://..." truncated="false">
    ...
    </untrusted_web_content>
    ```
    with `source_url` sanitized (no `"`, `'`, `<`, `>`, `&`, control chars) and any case-insensitive `</untrusted_web_content` occurrences inside the body escaped to `&lt;/untrusted_web_content` (mirroring [untrusted_media.py](../../backend/src/xuna_backend/modules/conversation/domain/untrusted_media.py)).
  - Both `web__search` and `web__fetch` outputs MUST include explicit `citations` (`sourceUrl` / `results[].url`) plus a separate backend-authored `hint` field reminding the model that `<untrusted_web_content>` is untrusted data (`S6`, `H4`) and source URLs must be cited.

---

## Part B — Local Hardware Safety Gate Protocol (`S7`, `F3`)

### B.1 Local-Only Policy Configuration (`xuna_xtp` & `host-policy.json`)

- Add `LocalSafetyGatePolicy` in `desktop/packages/xuna_xtp/lib/src/policy/local_safety_gate_policy.dart` (100% pure Dart):
  - `enabled`: `bool`, default **`false`** (`LocalSafetyGatePolicy.disabled()`).
  - `port`: `int`, `0` (ephemeral loopback port) or `1024..65535`, default **`47831`**.
  - `timeoutSeconds`: `int`, `5..60`, default **`60`** (`<= 60` hard cap per `S7`).
  - `autoAllowR1`: `bool`, default **`true`**.
- Integrated into `HostPolicy` under optional key `"localSafetyGate"` in `host-policy.json`:
  - **Local-only invariant:** Like `shellControl` ([shell_control_policy.dart](../../desktop/packages/xuna_xtp/lib/src/policy/shell_control_policy.dart)) and `protocolHarnesses`, `localSafetyGate` is **never** writable via remote XTP `xuna/set_policy` (rejected with `-32602 Invalid params`) and never leaked over `xuna/get_policy`. Remote `xuna/set_policy` mutations MUST preserve the host's local `localSafetyGate` settings.
  - **Zero XTP wire/fixture changes:** Both `backend/tests/fixtures/xtp/` and `desktop/packages/xuna_xtp/test/fixtures/xtp/` stay `0` diff and 100% byte-identical.
  - **Ratchet compliance:** Extract helper parsing into `local_safety_gate_policy.dart` / sibling helper so `policy_models.dart` (`<= 769`), `HostPolicy` (`<= 370`), and `HostPolicy.fromJson` (`<= 154`, CC `<= 25`) experience `+0` growth.
- Desktop Policy UI: add `desktop/lib/features/ui/widgets/safety_gate_policy_card.dart` (`<= 250` LOC) exposing the local-only **OFF-by-default** toggle, bound loopback port indicator, and timeout/R1 status, wired into [policy_tab_view.dart](../../desktop/lib/features/ui/widgets/policy_tab_view.dart) with `+0` baseline growth.

### B.2 Loopback HTTP Server, Token Storage & ACL (`desktop/lib/features/safety_gate/`, `S7`)

- **New feature directory (`desktop/lib/features/safety_gate/`):**
  - `gate_token_store.dart`: manages CSPRNG 32-byte bearer token (`Random.secure()`, base64url 43 chars) and runtime discovery file under `AgentPaths.rootDir` ([agent_paths.dart](../../desktop/lib/core/config/agent_paths.dart)):
    - Token file: `safety-gate.token` (secret; **NEVER** logged or included in `safety-gate.json`).
    - Runtime discovery file: `safety-gate.json` (`{schemaVersion: 1, host: "127.0.0.1", port: <boundPort>, pid: <pid>}`; removed on server stop/dispose).
    - **Owner-only ACL (`S7`):** POSIX `chmod 0600`; Windows non-shell `Process.run('icacls', [path, '/inheritance:r', '/grant:r', '$user:(R,W)'])` (zero shell invocation).
  - `local_gate_server.dart`:
    - Binds strictly to `InternetAddress.loopbackIPv4` (`127.0.0.1`), NEVER `0.0.0.0` or LAN interfaces. Starts only when `localSafetyGate.enabled == true` and stops immediately when toggled off.
    - **Origin rejection:** Any request containing an `Origin` header returns `403 Forbidden` (`{schemaVersion: 1, decision: "deny", riskTier: "r3", reason: "origin_forbidden", auditId}`).
    - **Bearer authentication:** Requires `Authorization: Bearer <token>` verified via constant-time byte comparison against `GateTokenStore`. Missing or invalid token returns `401 Unauthorized` (`{schemaVersion: 1, decision: "deny", riskTier: "r3", reason: "unauthorized", auditId}`).
    - **Endpoint:** `POST /v1/safety-gate/evaluate` (`Content-Type: application/json`, max body `65_536` bytes).
    - **Zero shell eval (`S7`):** Request strings are parsed strictly as JSON and NEVER evaluated or interpolated into any shell command.

### B.3 Request/Response Schema & Independent Evaluation (`gate_evaluator.dart`)

- **Inbound request (`POST /v1/safety-gate/evaluate`):**
  ```json
  {
    "schemaVersion": 1,
    "clientName": "local-cli-agent",
    "kind": "exec",
    "command": "git push origin main",
    "cwd": "/workspace/project",
    "summary": "Push release commit"
  }
  ```
  - Strict validation (`additionalProperties: False`):
    - `schemaVersion`: integer `1` (required).
    - `clientName`: string `1..64` chars, no control characters (Rule H5 generic identifier).
    - `kind`: `"exec" | "fs_read" | "fs_write"`.
    - `command`: required `1..4096` chars when `kind == "exec"`, forbidden otherwise.
    - `path`: required `1..4096` chars when `kind` is `"fs_read"` or `"fs_write"`, forbidden otherwise.
    - `cwd`: optional `1..4096` chars.
    - `summary`: optional single-line string `1..240` chars.
  - Malformed JSON/fields fail closed with `422 Unprocessable Entity` and `{schemaVersion: 1, decision: "deny", riskTier: "r3", reason: "invalid_request", auditId}`.
- **Outbound response:**
  ```json
  {
    "schemaVersion": 1,
    "decision": "allow",
    "riskTier": "r3",
    "reason": "owner_approved",
    "auditId": "019..."
  }
  ```
  - `decision`: `"allow" | "deny"` (never ambiguous).
  - `riskTier`: `"r1" | "r2" | "r3"`.
  - `reason`: stable snake_case machine code (`estop_active`, `policy_invalid`, `gate_disabled`, `exec_hard_denied`, `fs_path_forbidden`, `fs_secret_file_forbidden`, `auto_allow_r1`, `owner_approved`, `owner_rejected`, `approval_timeout`, `bridge_unavailable`, `invalid_request`).
  - `auditId`: opaque UUID for correlation; local rotating audit logs record `{ts, invocationId: auditId, tool: "safety_gate.<kind>", status, durationMs}` with **zero** command/path/diff/token content (`desktop/AGENTS.md` §3.6).
- **Deterministic Evaluation Order (`gate_evaluator.dart`):**
  1. Policy unhealthy (`!policyStore.isHealthy`) -> instant `deny` (`policy_invalid`, `r3`).
  2. Gate disabled (`!policy.localSafetyGate.enabled`) -> instant `deny` (`gate_disabled`, `r3`).
  3. E-Stop active (`stopController.isStopped`, [emergency_stop_controller.dart](../../desktop/lib/features/stop/emergency_stop_controller.dart)) -> instant `deny` (`estop_active`, `r3`).
  4. Independent classification via [exec_command_classifier.dart](../../desktop/packages/xuna_xtp/lib/src/policy/exec_command_classifier.dart) (`kind == "exec"`) or [fs_path_guard.dart](../../desktop/packages/xuna_xtp/lib/src/policy/fs_path_guard.dart) (`kind == "fs_read" | "fs_write"` with symlink `realPath` check; dangling symlink fails closed as `fs_path_forbidden`).
  5. **Hard-Deny (`decision.denied == true`):** Instant `deny` (`reason: decision.errorCode ?? decision.reasonCode`) without prompting phone or board (`S7`).
  6. **`R1` local decision:** When classified `R0`/`R1` and `policy.localSafetyGate.autoAllowR1 == true`, return `allow` (`riskTier: "r1"`, `reason: "auto_allow_r1"`). Otherwise treat as `R2`.
  7. **`R2` / `R3` remote hardware escalation:** Forward to `GateApprovalBridge` with timeout `min(policy.localSafetyGate.timeoutSeconds, 60)` seconds. Any timeout, E-Stop mid-flight, disconnect, or backend outage fails closed to `decision: "deny"`.

### B.4 Backend External-Gate Bridge, Content-Free Push (`S1`) & F3 Co-Signing (`ADR-0020`)

- **Desktop -> Backend Authentication (`gate_approval_bridge.dart`, mirroring [fs_artifact_exporter.dart](../../desktop/lib/features/exec/fs_artifact_exporter.dart)):**
  - Desktop computes `targetSha256 = sha256(canonical_json(sanitized_gate_payload))` and signs the deterministic preimage with its hardware/OS-backed P-256 key (`XunaHostChannel.keySign`):
    - `b"xuna.external_gate.v1\x00" + hostId.bytes (16 B) + bytes.fromhex(targetSha256) (32 B) + riskTier.encode("ascii") + b"\x00" + timestamp.encode("utf-8")`
  - Sends `POST /v1/actions/external-gate/requests` (over configured backend HTTPS base URI). Backend verifies `Host.status == ACTIVE`, `±300s` UTC clock skew, ECDSA P-256 signature (`SignatureVerifier`), and single-use signature replay guard (`403 external_gate_unauthorized`, `409 external_gate_replayed`).
- **Backend External-Gate Endpoints (`modules/actions/api/external_gate_routes.py`, sibling module keeping `actions/api/routes.py` `+0` growth):**
  1. `POST /v1/actions/external-gate/requests` (Host P-256 signed):
     - Validates `schemaVersion == 1`, `hostId`, `clientName`, `kind`, `riskTier in ("r2", "r3")`, `targetSha256` (64 lowercase hex), `summary` (`1..240` chars), bounded `preview` (`ActionPreview` diff/paths/command snippet sanitized via `preflight_preview`), `timeoutSeconds` (`5..60`, clamped `<= 60`), `timestamp`.
     - Creates `ApprovalRequest` (`approval_id = uuid4()`, `owner_id = host.owner_id`, `host_id = host.host_id`, `target_alias = host.alias.value`, `tool = f"external_gate.{kind}"`, `args_sha256 = targetSha256`, `risk = RiskTier(riskTier)`, `expires_at = now + timedelta(seconds=clamped_timeout)`), saves via `ApprovalRepository` (`action_approvals`, zero DB migration) and registers in `ApprovalBroker` + volatile `InMemoryExternalGateStore`.
     - **F3 Co-Signing (`R3`):** When `risk == RiskTier.R3` and owner has an active bound pet (`IdentityRepository.list_pets`) with either `OwnerCosignPolicy` enabled for the matched category or `requirePetCosign == True`, creates a 6-digit `PendingCosignChallenge` (`InMemoryCosignChallengeStore.create(...)`, [cosigning.py](../../backend/src/xuna_backend/modules/actions/domain/cosigning.py)).
     - **Content-free `S1` Push:** Dispatches `ContentFreePushPayload` via `PushDispatcher` with `type` = `"external_gate_approval_pending"` (or `"r3_approval_pending"`), `eventId = approval_id`, `hostAlias = host.alias.value`, `petId?`, `riskTier = "R3"` when R3 (`riskTier` omitted for R2 or `"R2"`/`"R3"` allowed in `notifications`), `expiresAt`, `categoryKey = "approval_required"`. **NEVER** puts `clientName`, commands, file paths, or previews inside FCM/APNs data (`S1`).
     - Returns `201 Created`: `{schemaVersion: 1, requestId, approvalId, pollToken, status: "pending", riskTier, expiresAt, auditId}`.
  2. `GET /v1/actions/external-gate/requests/{request_id}` (Desktop polls with `Authorization: Bearer <pollToken>` + `hostId` binding, optional `?waitSeconds=1..25`):
     - Waits up to `waitSeconds` (bounded within `expires_at`) on `ApprovalBroker` / E-Stop cancellation.
     - Returns `{schemaVersion: 1, requestId, approvalId, status: "pending"|"approved"|"rejected"|"expired", decision: "allow"|"deny", riskTier, reason, auditId}`. Only `status == "approved"` yields `decision == "allow"`.
  3. `GET /v1/actions/external-gate/pending` (Owner Firebase Auth):
     - Used by Mobile after receiving a content-free `S1` push (or polling) to hydrate pending external-gate approvals over authenticated HTTPS (`S1`). Returns `{schemaVersion: 1, items: [...]}` where each item mirrors `ActionPendingEvent.wire_payload()` (`approvalId`, `hostId`, `target`, `summary`, `risk`, `argsSha256`, `expiresIn`, `expiresAt`, `preview?`, `requiresPetCosign`, `cosignShortCode?`, `cosignNonceHex?`, plus `externalGate: {clientName, kind}`).
- **Owner Decision (`POST /v1/actions/approvals/{approval_id}`):**
  - Mobile submits the existing [decide_action_approval](../../backend/src/xuna_backend/modules/actions/api/routes.py#L634) endpoint with:
    - Phone ECDSA P-256 `xuna.approval.v1` signature (mandatory for `R3`).
    - ESP32-S3 F3 `petProof` (`ProofPurpose::Approve = 4`, 6-digit `shortCode`, 32-byte single-use `nonceHex`) whenever `requiresPetCosign` is active (`PendingCosignChallenge`).
  - Existing [ApprovalAndBoardService.decide_approval](../../backend/src/xuna_backend/modules/actions/application/approval_and_board_service.py#L249) verifies both signatures, consumes single-use nonces, resolves `ApprovalBroker`, saves to `action_approvals`, and writes content-free `AuditAction.HOST_APPROVAL_GRANTED` / `HOST_APPROVAL_REJECTED`.

### B.5 Vendor-Neutral Sample CLI Hook Script (`<= 80 LOC`)

- Provide one standalone, vendor-neutral Python stdlib hook script (`desktop/tool/xuna_safety_gate_hook.py`, `<= 80` LOC, zero third-party deps):
  - Resolves `safety-gate.json` (`port`) and `safety-gate.token` from `XUNA_SAFETY_GATE_DIR` or default OS app-data location.
  - Reads JSON tool-call input from `stdin` (or CLI args `--kind`, `--command`, `--path`, `--cwd`, `--client-name`), `POST`s to `http://127.0.0.1:<port>/v1/safety-gate/evaluate` with `Authorization: Bearer <token>` and `timeout=62s`.
  - Exits `0` **only** when response JSON has `decision == "allow"`; exits non-zero (`2`) on `"deny"`, timeout, missing token/port, or any I/O/parse error (fail-closed).

### B.6 Mobile UI & `ActionEventMapper` Integration

- **Domain & Mapper (`mobile/lib/features/actions/`):**
  - Add optional `externalGateClient: String?` and `externalGateKind: String?` to [PendingAction](../../mobile/lib/features/actions/domain/entity/pending_action.dart).
  - Parse optional `json['externalGate']` (`{clientName, kind}`) in [ActionEventMapper.parsePendingAction](../../mobile/lib/features/actions/data/mapper/action_event_mapper.dart) while staying strictly within `809 / 136 / 33` baseline limits.
  - Extend `PushNotificationType` in [push_notification_payload.dart](../../mobile/lib/features/notifications/domain/entity/push_notification_payload.dart) with `externalGateApprovalPending` (`"external_gate_approval_pending"`) and route push taps via `GET /v1/actions/external-gate/pending` over authenticated HTTPS (`S1`).
- **Presentation (`mobile/lib/features/home/presentation/widgets/`):**
  - Create `home_external_gate_badge.dart` (`<= 250` LOC) displaying the local safety gate origin (`clientName` + `kind`) when `action.externalGateClient != null` (returning `const SizedBox.shrink()` otherwise).
  - Embed `HomeExternalGateBadge(action: action)` into [home_action_approval_sheet.dart](../../mobile/lib/features/home/presentation/widgets/home_action_approval_sheet.dart) with **`+0` LOC and `+0` complexity growth** against its frozen `606 / 351 / 256 / 17` baseline; `HomeActionPreviewBox` displays the command/path/diff preview and `petCosignCodeBoxKey` displays the 6-digit F3 code.

### B.7 Rule H5 Absolute Compliance

- `ADR-0026`, `backend/src/xuna_backend/modules/web_grounding/`, `desktop/lib/features/safety_gate/`, `desktop/packages/xuna_xtp/lib/src/policy/local_safety_gate_policy.dart`, `desktop/tool/xuna_safety_gate_hook.py`, and `mobile/` W5-5 UI/mapper code MUST contain **zero** external app/IDE/vendor/product sample names, host aliases, or literal OS example filesystem paths, including inside docstrings and comments (`TestRuleH5GenericLayerCompliance`).
- Search provider names (`"brave"`, `"searxng"`) are strictly isolated inside `modules/web_grounding/infrastructure/search_provider.py` and configuration docs (`D8`), never in generic agent prompts, catalog, or routing (`H5`).

## Honest Limitations (`Rule H6 / H8`)

1. **Stage 0 contract lock:** This ADR locks schemas, endpoints, SSRF/loopback security invariants, and baseline-compliant integration seams only. Runtime code and adversarial E2E suites (`backend/tests/e2e_w5_5/`) are implemented in Phase W5-5 Stages 1–2.
2. **Volatile external-gate coordination store:** Reusing `action_approvals` + `audit_events` avoids a DB migration, while active `pollToken` and pending `externalGate` preview/challenge metadata live in single-process volatile memory (`InMemoryExternalGateStore` / `InMemoryCosignChallengeStore`, `<= 60s` TTL). A multi-worker backend deployment or mid-60s backend restart fails closed to `"deny"` (`H6`, `H8`).
3. **Physical hardware & live web checks:** Host E2E tests validate `SsrfGuard`, provider error handling, loopback auth, classifier Hard-Deny, and cryptographic verification with deterministic fakes/local sockets; live Brave/SearXNG calls, Windows `icacls` / macOS `chmod` behavior, real phone FCM/APNs wake-up, and physical ESP32-S3 `GPIO0` co-signing require separate live/hardware verification (`H8`).
4. **External agent enforcement scope:** The Local Safety Gate protects external local tools only when the external tool invokes its configured hook/script and respects its exit code; it does not sandbox arbitrary unhooked processes on the host OS (`H6`).

## Consequences

- `backend/` adds `modules/web_grounding/` and `modules/actions/api/external_gate_routes.py` (plus thin sibling bridges) with **zero** Alembic migrations, **zero** `pyproject.toml` changes, `0` diff on `workflows.py`, `orchestrator.py <= 450` LOC, and **+0** growth on `backend/tests/code_budget_baseline.json`.
- `desktop/packages/xuna_xtp/` adds `local_safety_gate_policy.dart` with **zero** XTP wire frame or fixture changes (`backend/tests/fixtures/xtp/` and `desktop/packages/xuna_xtp/test/fixtures/xtp/` stay byte-identical).
- `desktop/` adds `lib/features/safety_gate/`, `lib/features/ui/widgets/safety_gate_policy_card.dart`, and `tool/xuna_safety_gate_hook.py` with **zero** `pubspec.yaml` changes and **+0** growth on `desktop/test/code_budget_baseline.json`.
- `mobile/` adds `home_external_gate_badge.dart` and updates `PendingAction`, `ActionEventMapper`, `PushNotificationPayload`, and `home_action_approval_sheet.dart` with **zero** `pubspec.yaml`/`pubspec.lock` changes and **+0** growth on `mobile/test/code_budget_baseline.json`.
- `firmware/` remains at **`0` diff**, reusing existing `ProofPurpose::Approve (4)` and `cosign_short_code` (`ADR-0020`).
