# XUNA Local Zero-Trust MCP & Safe `SKILL.md` Configuration Examples

> **Architecture:** `ADR-0035` · **Security Rule:** `S13` (`XUNA_SECURITY_AND_TEAMWORK_RULES.md`) · **Honest-Code Rule:** `H5`

These examples show how owners configure external **Model Context Protocol (MCP)** servers and declarative **`SKILL.md`** playbooks locally on the Desktop Agent without exposing credentials to the cloud backend or allowing hidden script execution.

---

## 1. Security Model (`Rule S13`)

1. **Two-File Local Separation (`mcp-servers.json` vs `host-policy.json`):**
   - **Secrets & launch configs live ONLY in `mcp-servers.json`** inside the Desktop Agent config directory (`%APPDATA%\XUNA\mcp-servers.json` on Windows, `~/Library/Application Support/XUNA/mcp-servers.json` on macOS, `~/.config/xuna/mcp-servers.json` on Linux).
   - Desktop enforces owner-only permissions (`0600` POSIX `chmod` / Windows non-shell `icacls` for `USERDOMAIN\USERNAME`).
   - **The backend is blind** to `command`, `args`, `env`, `url`, `headers`, and `oauthToken`. Remote `xuna/set_policy` and `PUT /v1/hosts/{id}/policy` reject any MCP policy/secret keys (`-32602` / `422`).
   - Optional non-secret policy ceilings in `host-policy.json` (`HostPolicy.mcpServers`) can further restrict `enabled`, `riskFloor`, and `maxRiskTier` via strictest intersection, and strictly reject any secret/launch key.
   - Missing `mcp-servers.json` is healthy and empty (`[]`). A symlink, invalid JSON, duplicate alias, or ACL failure transitions the registry into fail-closed **`corrupted`** (`policy_invalid`).

2. **Minimal Subprocess Environment & Dynamic Risk Floors (`R1`/`R2`/`R3`):**
   - `stdio` MCP servers run with `runInShell: false` and receive ONLY a scrubbed minimal OS env allowlist plus the explicit per-server `env` map from `mcp-servers.json` (never inheriting host secrets or shell profiles).
   - External `readOnlyHint: true` annotations are **never trusted blindly**:
     - Read/list/search operations stay **`R1`** only when `readOnlyHint == true`, no write/destructive/external-send verbs appear, and `riskFloor == "R1"`.
     - Draft, create, and update operations floor at **`R2`** (per-call `once` approval).
     - Destructive (`delete`, `remove`, `purge`, `drop`) and external-send (`send`, `post`, `publish`, `reply`, `forward`, `transfer`, `pay`) operations floor at **`R3`** (ECDSA P-256 phone approval; `15m` conversation scope is forbidden on `mcp.call_tool`).
   - All returned MCP payloads are wrapped inside `<untrusted_mcp_output>` (`S6`).

3. **Safe Declarative `SKILL.md` (`~/XunaVault/Skills/`):**
   - Requires `VaultPolicy.enabled == true` (fail-closed `[]` when Vault is disabled).
   - Loads deterministically from flat `Skills/*.md` and 1-level `Skills/<name>/SKILL.md` (symlinks/junctions blocked via `followLinks: false` + `VaultPathGuard`, max `32` files, `<= 16 KB`/file).
   - **Anti-*ClawHavoc* Sanitization:** Normalizes CRLF, strips hidden zero-width/bidi/Unicode-tag characters, strips all fenced/tilde/indented code blocks, HTML comments/tags, Markdown auto-fetch images (`![...](...)`), `javascript:`/`data:` links, install one-liners (`curl | sh`, `pip install`, `npm install`, `npx`, `uvx`, `sudo`, etc.), and restricts YAML frontmatter strictly to `name`, `description`, `triggers`, `preferredMcpAliases`, and `version` (single-line scalars or flat string lists).
   - XUNA **never executes** commands or scripts from `SKILL.md`. Playbooks enter LLM context exclusively as `<untrusted_skill>` semantic guidance.

---

## 2. Example Guides

- [Gmail & Google Calendar (`gmail-calendar.md`)](gmail-calendar.md) — Draft-first email triage and calendar scheduling (`R1` read, `R2` drafts, `R3` external sends/invites).
- [GitHub (`github.md`)](github.md) — Repository read (`R1`), draft comments/PRs (`R2`), and merge/delete (`R3`).
- [Notion (`notion.md`)](notion.md) — Workspace search/read (`R1`), draft pages/notes (`R2`), and delete/external share (`R3`).

---

## 3. Minimal `mcp-servers.json` Skeleton

```json
{
  "schemaVersion": 1,
  "servers": [
    {
      "alias": "workspace_docs",
      "transport": "stdio",
      "enabled": false,
      "riskFloor": "R1",
      "maxRiskTier": "R2",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/allowed-folder"],
      "env": {},
      "toolRiskOverrides": {
        "write_file": "R2"
      }
    }
  ]
}
```

Set `"enabled": true` only after reviewing the server binary/URL, scoping credentials to minimum required permissions, and choosing an appropriate `maxRiskTier`.
