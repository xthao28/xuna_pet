# ADR-0037 — Bounded Subagents & Disposable Docker Sandbox (`W7-4`)

- **Date:** 2026-12-02
- **Status:** Approved (`W7-D7`, `S16`, `H1–H10`, 2026-12-02 via `/grill-me`); Contract Locked for Phase `W7-4`
- **Extends:** [ADR-0012](ADR-0012-host-actions.md), [ADR-0013](ADR-0013-host-identity-and-sessions.md), [ADR-0015](ADR-0015-commit-gated-control-and-trusted-scopes.md), [ADR-0018](ADR-0018-power-user-shell-and-direct-fs.md), [ADR-0019](ADR-0019-draft-workspace-and-effect-bound-approval.md), [ADR-0022](ADR-0022-away-from-desk-push-and-ephemeral-artifacts.md), [ADR-0033](ADR-0033-local-llm-private-mode-eval-and-bootstrap.md), [ADR-0036](ADR-0036-omnichannel-messaging-gateways-telegram-first.md)
- **Related rules:** [XUNA_HONEST_CODE_RULES.md](../architecture/XUNA_HONEST_CODE_RULES.md) (`H1–H10`), [XUNA_CODE_STANDARDS.md](../architecture/XUNA_CODE_STANDARDS.md), [XUNA_SECURITY_AND_TEAMWORK_RULES.md](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) (`S6`, `S15`, `S16`, `T1–T6`), [XUNA_XTP_V1_CONTRACT.md](../architecture/XUNA_XTP_V1_CONTRACT.md), [XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](../roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md)

---

## 1. Context

Phase `W7-4` upgrades XUNA with two complementary execution capabilities while upholding strict safety, zero-shell-fallback, and bounded-autonomy guarantees:
1. **Bounded Subagent Orchestrator (`subagents__run`):** Decomposes complex research/inspection goals into at most `3` concurrent read-only (`R1`) worker branches at `max_depth = 1` with strict step, token, and wall-clock caps, live SSE/WebSocket/Telegram progress streaming, and instant cancellation on owner abort or Emergency Stop (`xuna/stop`).
2. **Disposable No-Network Docker Sandbox (`sandbox.run_python`):** Allows the agent to run generated Python 3 scripts over read-only host inputs inside an isolated, ephemeral Docker container (`--network=none`, `--read-only`, non-root `65534:65534`, CPU/RAM/PID/timeout caps `<= 30 s`) whose outputs are staged exclusively into a `DraftWorkspace` (`R2` with mandatory `xuna/preflight` and NO `TrustPreset.autopilot` auto-bypass).

Without strict architectural boundaries, subagents could spawn unbounded recursive trees, trigger `R2`/`R3` side effects without approval, or leak `privateLocalOnly` turns to cloud models; similarly, a naive Python runner could fall back to host shell execution when Docker is unavailable or expose Hard-Deny secrets (`S16`, `H1`).

---

## 2. Scope Boundaries (`W7-4`)

- **Database migration:** `0` new Alembic migrations (Alembic HEAD remains at `0033_channel_bindings_and_deliveries.py`).
- **Dependencies:** `0` new packages or lockfile changes in `backend/pyproject.toml`, `desktop/pubspec.yaml`, `desktop/pubspec.lock`, `desktop/packages/xuna_xtp/pubspec.yaml`, `mobile/pubspec.yaml`, `mobile/pubspec.lock`, or `firmware/platformio.ini`.
- **Submodules touched:** `desktop/` (`packages/xuna_xtp` + Desktop app), `backend/`, `mobile/`, and root `docs/`.
- **Submodules untouched (`0` diff):** `firmware/`.
- **Frozen backend files:** `modules/actions/application/workflows.py` (`0` diff), `modules/actions/application/orchestrator.py` (`0` diff, `< 50` net LOC cap), `modules/actions/application/host_call_pipeline.py` (net `<= 0` LOC, stays `<= 450` LOC).

---

## 3. Contract Decisions

### 3.1 Bounded Subagents (`subagents__run`)
1. **Hard bounds (`S16` / `W7-D7`):**
   - `SUBAGENT_MAX_BRANCHES = 3` (`1..3` tasks per call; `> 3` fails closed with `subagent_branch_limit_exceeded`).
   - `SUBAGENT_MAX_DEPTH = 1` (if `depth >= 1`, returns denied `subagent_max_depth_exceeded`; child contexts strip `subagents__run`, `autonomous_job`, `workflow_template`, `schedule__propose`, `web__research`, `board__media_key`, `tool_search`, `tool_describe`, `tool_invoke`).
   - `SUBAGENT_MAX_STEPS_PER_BRANCH = 4`, `SUBAGENT_MAX_TOKENS_PER_BRANCH = 4096`, `SUBAGENT_MAX_WALL_SECONDS = 60` (`timeoutSeconds` `5..60`, default `30`).
2. **Strict `R1`-only defense in depth:**
   - Child tool catalog retains ONLY `web__search`/`web__fetch` and connected host tools whose descriptor `risk == R1` (and passing `host_screen_consent` if `observes == true`). All `R2` (including `sandbox__run_python`, `fs__write_file`, `exec__run`, `draft__apply`, `draft__create`) and all `R3` tools are excluded from child catalogs and rejected fail-closed (`subagent_r1_only_violation`) inside the child runner.
   - Child emit sinks suppress `ActionPendingEvent`, `BoardHidRequestEvent`, and `LocalActionRequestEvent`.
3. **Private Local LLM & Channel Parity (`S15`, `S16`):**
   - Child branches inherit the turn's resolved `TextGenerator` (so `privateLocalOnly=true` turns stay 100% on loopback local LLM with zero cloud leakage).
   - Live progress streams over SSE and Voice WebSocket as `subagent_progress` (`SubagentProgressEvent`), throttled (`>= 5 s`) on Telegram/external channels, and `POST /v1/actions/subagents/{run_id}/cancel` or Emergency Stop (`xuna/stop`) cancels all active child tasks immediately.

### 3.2 Disposable Docker Sandbox (`sandbox.run_python`)
1. **Tool Family & Approval Policy (`ToolFamily.files`, `RiskTier.r2`):**
   - `sandbox.run_python` belongs to `ToolFamily.files` (wire prefixes `finder`, `fs`, `draft`, `vault`, `sandbox`) rather than `ToolFamily.exec` so bounded container execution does NOT require enabling raw host `shellControl.enabled`.
   - `ToolPolicyMeta` declares `{version: 1, family: "files", risk: "R2", observes: false, reversible: false, permission: "granted", idempotent: false}` (no `requiresApproval` wire field).
   - **Autopilot & unattended exclusion (`S16`):** Excluded from `TrustPreset.autopilot` R2 auto-bypass in both `xuna_xtp` (`policy.dart`) and Backend (`unattended_guard.py::can_autopilot_r2`), and NOT added to `DRAFT_R2_ALLOWED_TOOLS`.
2. **Fail-Closed Docker Requirement (`S16`, `H1`):**
   - `DockerProbe` probes `docker version --format {{.Server.Version}}` with `runInShell: false` (`3 s` timeout). If Docker is missing or stopped, both `xuna/preflight` and `tools/call` fail closed with `XtpStatus.unsupported` / `errorCode: "sandbox_unavailable"`. **NEVER** fall back to host `python3`, `sh`, `cmd`, or `powershell`.
3. **Container Isolation & Host Path Validation:**
   - Mandatory container flags (`runInShell: false`): `--rm`, `--network=none`, `--read-only`, `--tmpfs /tmp:rw,noexec,nosuid,size=64m`, `--user 65534:65534`, `--cpus=1`, `--memory=512m`, `--pids-limit=64`, `--cap-drop=ALL`, `--security-opt=no-new-privileges`.
   - Every `readOnlyFiles[i]` (`<= 16` items) is validated via `normalizeHostPath` + `resolveHostRealPath` + `classifyFsPath(..., access: FsAccessKind.read)` BEFORE `DockerProbe` or container creation; Hard-Deny paths and secret files (`.env*`, `*.pem`, `*.key`, `id_*`, `mcp-servers.json`, `ha-bridge.token`, etc.) fail closed (`fs_path_forbidden` / `fs_secret_file_forbidden`).
   - `timeoutSeconds` is bounded `1..30` (default `15`); exceeding timeout or E-Stop triggers `Process.kill` + `docker rm -f` (`sandbox_timeout` / `cancelled`).
4. **DraftWorkspace-Only Output Staging:**
   - `/workspace/out` mounts an active `DraftWorkspace` (`draftId` or newly created from `workspacePath` within `workspaceRoots` -> `draftMode: "workspace_draft"` with canonical `effectSha256` for `draft.apply`), or an isolated ephemeral `${draftsDir}/sandbox_<runId>` directory (`draftMode: "ephemeral_sandbox_draft"`).
   - Post-run audit rejects symlinks inside `/workspace/out` and enforces `<= 64` staged files and `<= 32 MiB` total (`sandbox_output_limit_exceeded`). Non-zero Python exit codes from a valid container run return `status: "ok"` with `exitCode != 0` and bounded `stderrTail` (`<= 4096` chars) so the model receives honest tracebacks (`H1`).
   - Emits `sandbox_draft` (`SandboxDraftNotice`) on SSE and Voice WebSocket with bounded `stdoutTail`/`stderrTail` (`<= 1024` chars) and `<= 16` staged file summaries.

---

## 4. Consequences

- **Zero Host Shell Fallback:** Missing Docker produces an honest `sandbox_unavailable` failure rather than silently weakening isolation.
- **Zero Unbounded Autonomy:** Parallel worker recursion (`depth > 1`), `R2`/`R3` subagent elevation, and unattended `sandbox.run_python` execution are structurally impossible across both Backend and `xuna_xtp`.
- **Clean Integration:** Reuses `DraftWorkspaceManager`, `FsPathGuard`, `xuna/preflight`, and existing `xuna.approval.v2` apply flows with zero DB migrations and zero new package dependencies.
