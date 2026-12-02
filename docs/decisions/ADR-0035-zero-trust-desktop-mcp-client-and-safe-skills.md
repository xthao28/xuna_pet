# ADR-0035 — Zero-Trust Desktop MCP Client & Safe Declarative `SKILL.md` (`W7-2`)

- **Date:** 2026-12-02
- **Status:** Approved (`W7-D5`, `S13`, `S6`, `H1–H8`, 2026-12-02 via `/grill-me`); Contract Locked for Phase `W7-2`
- **Extends:** [ADR-0012](ADR-0012-host-actions.md), [ADR-0013](ADR-0013-host-identity-and-sessions.md), [ADR-0015](ADR-0015-commit-gated-control-and-trusted-scopes.md), [ADR-0018](ADR-0018-power-user-shell-and-direct-fs.md), [ADR-0021](ADR-0021-declarative-capability-adapters-and-foundry.md), [ADR-0034b](ADR-0034b-local-markdown-vault-two-way-sync.md)
- **Related rules:** [XUNA_HONEST_CODE_RULES.md](../architecture/XUNA_HONEST_CODE_RULES.md) (`H1–H10`), [XUNA_CODE_STANDARDS.md](../architecture/XUNA_CODE_STANDARDS.md), [XUNA_SECURITY_AND_TEAMWORK_RULES.md](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) (`S6`, `S13`, `T1–T6`), [XUNA_XTP_V1_CONTRACT.md](../architecture/XUNA_XTP_V1_CONTRACT.md), [XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](../roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md)

---

## 1. Context

Owners want XUNA to interoperate with external Model Context Protocol (MCP) servers (via local `stdio` subprocesses or Streamable `HTTP`) and load user-authored Markdown skill playbooks from `~/XunaVault/Skills/*.md` without exposing OAuth tokens, bearer secrets, or local launch commands to the cloud backend, and without turning Markdown skill files into a remote code execution vector (*ClawHavoc*-style embedded install commands).

Phase `W7-2` introduces a **Zero-Trust Desktop MCP Client** and **Safe Declarative `SKILL.md` Loader** while preserving XUNA's core security and architectural invariants:
- **`S13` (Zero-Trust Desktop MCP Client & Safe Declarative `SKILL.md`):** MCP server configs and credentials live strictly on local Desktop storage (`0600` POSIX / current-user Windows ACL); the backend remains blind to MCP secrets, env vars, commands, and OAuth tokens; `readOnlyHint: true` from external MCP servers is never trusted blindly for destructive or external-send actions; `stdio` subprocesses run without a shell using a minimal scrubbed env allowlist; and `SKILL.md` files are strictly semantic guidance with zero script execution.
- **`S6` (Untrusted-Data Boundary):** All external MCP outputs and `SKILL.md` playbooks entering LLM prompts are wrapped in `<untrusted_mcp_output>` and `<untrusted_skill>` delimiters with XML attribute and closing-tag escaping.
- **`H5` (Generic Layer Purity):** Zero vendor/app names or literal OS paths appear anywhere in `backend/src/...`, `desktop/lib/...`, or `mobile/lib/...` (including comments and docstrings). Vendor configuration examples live exclusively in `docs/examples/mcp/`.

---

## 2. Scope Boundaries (`W7-2`)

- **Database migration:** `0` new migrations (Alembic head remains at `0032`).
- **Dependencies:** `0` new packages or lockfile changes in `backend/pyproject.toml`, `desktop/pubspec.yaml`, `desktop/pubspec.lock`, `desktop/packages/xuna_xtp/pubspec.yaml`, `mobile/pubspec.yaml`, `mobile/pubspec.lock`, or `firmware/platformio.ini`.
- **Submodules touched:** `desktop/` (`packages/xuna_xtp` + Desktop app), `backend/`, `mobile/`, and root `docs/`.
- **Submodules untouched (`0` diff):** `firmware/`.
- **Backward compatibility:** Existing `AW2-M1` tools (`mcp.list_servers`, `mcp.call`, `mcp.task_result`, `mcp.task_cancel`), `AutoMcpBridge`, `capability.*`, and `vault.*` remain 100% intact.
- **Frozen backend agent files (`0` diff):** `workflows.py`, `prompts.py`, `chat_turn.py`, `action_summary.py`, `autopilot_policy.py` (`orchestrator.py` `< 50` net LOC, prefer `0` diff).

---

## 3. Contract Decisions

### 3.1 Strict Two-File Separation (`HostPolicy.mcpServers` vs `mcp-servers.json`)
1. **`mcp-servers.json` (`McpServerRegistry` at `AgentPaths.mcpServersPath`):**
   - Sole owner and source of truth for full server launch/connection settings and local secrets (`command`, `args`, `env`, `url`, `headers`, `oauthToken`, `toolRiskOverrides`, `enabled`, `riskFloor`, `maxRiskTier`).
   - Created and verified with `0600` POSIX permissions or non-shell Windows `icacls` current-user ACL (`USERDOMAIN\USERNAME`).
   - **Fail-closed states:** A missing file is a healthy empty state (`servers: []`). Any symlink (`Link`), unreadable file, invalid JSON, schema error, duplicate alias, or ACL failure transitions `McpServerRegistry` to **`corrupted`**, refusing both `mcp.list_tools` and `mcp.call_tool` with `XtpStatus.denied` (`errorCode: "policy_invalid"`) while `xuna/get_policy` omits `mcpServersStatus` without failing.
2. **`HostPolicy.mcpServers` (`McpServersPolicy` in `host-policy.json`):**
   - Optional local-only non-secret policy metadata (`enabled`, `servers: [{alias, transport, enabled, riskFloor, maxRiskTier}]`).
   - Strictly rejects all secret/launch keys (`env`, `headers`, `token`, `secret`, `secrets`, `oauth`, `oauthToken`, `password`, `apiKey`, `command`, `args`, `url`) with `FormatException`.
   - When both `mcp-servers.json` and `HostPolicy.mcpServers` define a rule for `alias`, Desktop applies the strictest intersection (`enabled &&`, `min(maxRiskTier)`, `max(riskFloor)`).
3. **Remote Policy Write Rejection & Secret Blindness:**
   - `xuna/set_policy` rejects any MCP policy/secret key with JSON-RPC `-32602 Invalid params`.
   - Backend `PUT /v1/hosts/{host_id}/policy` rejects all 14 MCP local-only keys (`mcpServers`, `mcp_servers`, `mcpServersStatus`, `mcp_servers_status`, `mcpPolicy`, `mcp_policy`, `mcpSecret`, `mcp_secret`, `mcpSecrets`, `mcp_secrets`, `mcpOAuth`, `mcp_oauth`, `mcpOAuthToken`, `mcp_oauth_token`) with HTTP `422` before contacting the host.
   - `xuna/get_policy` never reads or transmits `command`, `args`, `env`, `url`, `headers`, `token`, or `secret`. When `McpServerRegistry` is healthy, it may attach optional sanitized `mcpServersStatus` (`[{alias, transport, maxRiskTier, enabled}]`), strictly validated by `xtp_result_validator.dart` and rendered read-only on Mobile (never echoed back on `PUT /policy`).

### 3.2 XTP Tools (`mcp.list_tools` & `mcp.call_tool`) & Frame Budgets
1. **`mcp.list_tools` (`ToolFamily.app`, `R1`, `idempotent: true`, `observes: false`):**
   - Optional `alias` (`^[a-zA-Z0-9_-]{1,64}$`) and `includeDisabled` (`bool`).
   - Returns `servers[]`, `tools[]`, optional `skills[]`, and optional `truncated` (`bool`).
   - Packs `structuredContent` deterministically within `<= 14,336` bytes (hard cap `<= 16,384` UTF-8 JSON bytes) by emitting `servers`, then greedily appending `tools` and `skills` and setting `truncated: true` if trimmed.
2. **`mcp.call_tool` (`ToolFamily.app`, static baseline `R1`, `idempotent: false`, `observes: false`):**
   - Inputs: required `alias`, `tool` (`^[a-zA-Z0-9_.:/-]{1,128}$`), optional `argumentsJson` (`<= 8192` chars, valid JSON object).
   - Output: `alias`, `tool`, `effectiveRisk` (`R1|R2|R3`), `isError`, `contentText` (`maxLength: 12288`), optional `truncated`, packed within `<= 16,384` UTF-8 JSON bytes.

### 3.3 Dynamic Risk Floor, Server Ceiling, Preflight & `once`-Only Approvals
1. **Never blindly trust `readOnlyHint: true`:**
   - Destructive verbs (`delete`, `remove`, `drop`, `purge`, `erase`, `wipe`, `destroy`, `truncate`, `rm`, `kill`, `terminate`, `revoke`, `xoa`, `huy`) or `destructiveHint == true` floor at **`R3`**.
   - External-send / financial / state-commit verbs (`send`, `post`, `publish`, `tweet`, `broadcast`, `reply`, `forward`, `transfer`, `pay`, `checkout`, `charge`, `submit`, `invite`, `share_externally`, `gui`, `dang`) floor at **`R3`**.
   - Draft / create / write / update verbs floor at **`R2`**.
   - Strictly read-only verbs stay **`R1`** ONLY when `readOnlyHint == true`, no write/destructive/external-send tokens appear, and `server.riskFloor == R1`.
   - Unknown/unclassified tools floor at **`R2`**.
2. **Mandatory `xuna/preflight` (`<= 1500 ms` uncached probe):**
   - `mcp.call_tool` requires `xuna/preflight` (`preflight_required` if unsupported/offline).
   - If server tool metadata is uncached, Desktop performs at most one bounded `tools/list` probe (`<= 1500 ms`), falling back to `R2` (`mcp_uncached_fallback`) or `R3` if classified destructive/external-send.
   - If `effectiveRisk > effectiveMaxRiskTier`, Desktop refuses fail-closed (`denied` / `policy_blocked`, `reasonCode: "mcp_risk_exceeds_server_cap"`).
3. **Combination Invariant & Local `execute()` Enforcement:**
   - Backend computes `max(base, preflight.effective_risk or R3, classify_mcp_call_risk(...))`, never lowers `preflight.effective_risk`, and forbids `ApprovalScope.CONVERSATION_15M` (`once`-only; hidden on Mobile when `mcpMeta != null`).
   - Desktop `McpCallToolHandler.execute()` independently re-verifies `McpServerRegistry` health, `effectiveRisk <= effectiveMaxRiskTier`, and `ToolExecutionContext` approval (`R2` unexpired `argsSha256`-bound `once`; `R3` verified P-256 signature + `once`).

### 3.4 `stdio` Subprocess Isolation & Safe Declarative `SKILL.md` (`S13`)
1. **`stdio` subprocess isolation:** Spawned with `runInShell: false`, Hard-Deny executable blocking, minimal sanitized environment (`sanitizeExecEnvironment` + explicit server `env` from `mcp-servers.json`, never host secrets), bounded `<= 64 KB` JSON-RPC framing.
2. **Anti-*ClawHavoc* `SKILL.md` (`~/XunaVault/Skills/*.md` & `Skills/<name>/SKILL.md`):**
   - Loaded only when `VaultPolicy.enabled == true` via `VaultPathGuard` with `followLinks: false`, max `32` files, `<= 16 KB`/file.
   - Normalizes CRLF, strips zero-width/bidi/tag Unicode, HTML comments/tags, Markdown `![img](...)` auto-fetches, `javascript:`/`data:` links, XML closing-tag injections, all fenced/tilde/untagged/indented code blocks, install one-liners, and dangerous YAML keys/anchors/block scalars.
   - Wrapped in `<untrusted_skill name="..." untrusted="true">` before LLM prompt assembly; **never executed**.

---

## 4. Consequences

- **Zero-Trust Credential Isolation:** OAuth tokens and local server secrets never cross XTP or touch PostgreSQL, while the phone still gets read-only visibility (`mcpServersStatus`) and per-call `MCP: <alias>` approval badges.
- **Defense Against Spoofed Hints & Skill RCE:** Both Desktop and Backend independently enforce destructive/external-send `R3` floors, `once`-only approvals, and declarative-only `SKILL.md` sanitization.
- **Clean Boundaries & Zero Migration Churn:** Preserves Alembic `0032`, `0` new dependencies, `0` `firmware/` diff, and `H5` vendor-free generic core.
