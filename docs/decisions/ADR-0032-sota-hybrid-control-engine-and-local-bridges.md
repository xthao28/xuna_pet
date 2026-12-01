# ADR-0032 — SOTA Hybrid Control Engine (`ControlOS`) & Local Bridges (`W6-6`)

Date: 2026-12-01. **Status: Approved (owner-approved 2026-12-01: `W6-D9..W6-D13`, `S11–S12` in [Wave 6 Plan](../roadmap/XUNA_WAVE6_UPGRADE_PLAN_2026-12-01.md)); Stage 0 Contract Lock (2026-12-01).** Extends [ADR-0012](ADR-0012-host-actions.md), [ADR-0015](ADR-0015-commit-gated-control-and-trusted-scopes.md), [ADR-0018](ADR-0018-power-user-shell-and-direct-fs.md), [ADR-0021](ADR-0021-declarative-capability-adapters-and-foundry.md), and [ADR-0026](ADR-0026-backend-web-grounding-and-local-hardware-safety-gate.md); amends `UDC-T36` smart-home domain policy.

## Context

- Phase W6-1 ([ADR-0027](ADR-0027-hardware-safety-gate-v2-and-deep-web-research.md)) sealed offline USB co-signing (`XUNA_USB_SIGN_V1`), `R2` workspace leases, PG-backed external gate coordination (Migration `0028`), and deep web research.
- Five capability gaps remain in cross-device control (`ControlOS` — Wave 6 `W6-6`, executed immediately after `W6-1` per `W6-D9`):
  1. **Windows Desktop Computer-Use Parity & Human-Priority Takeover (`W6-D10`, `S11`):** `xuna_host_plugin.cpp` returns `NotImplemented` for `captureScreen`, lacks `bounds`/`windowBounds`/`devicePixelRatio` in `inspectWindowUiTree`, lacks full Win32 `SendInput` (`click_point`, `drag_points`, Unicode Vietnamese typing), and has no `< 100 ms` human-priority takeover HUD/hook.
  2. **Speculative Multi-Action Latency (`cu.act_batch`, `S11`):** Single-step `input.*` round-trips add `2–3x` LLM latency for deterministic sequences (`click -> type -> Enter`) on a single verified snapshot.
  3. **Playwright-Grade Browser CDP (`W6-D11`, `S11`):** `CdpBrowserEngineProvider` relies on JS DOM scraping rather than CDP `Accessibility.getFullAXTree`, lacks multi-tab enumeration/switching (`web.tabs_list`, `web.tab_switch`), and lacks structured `needs_human_handoff` parking on login/2FA/payment/CAPTCHA barriers.
  4. **Local Smart-Home Bridge & `UDC-T36` Reconciliation (`W6-D12`, `S12`):** `AutoSmartHomeBridge` has no live Home Assistant REST/WS adapter wired, and legacy `hardDeniedSmartHomeDomains` (`UDC-T36`) hard-denies `lock` and `alarm_control_panel` unconditionally instead of allowing owner-opt-in conditional `R3`.
  5. **Mobile Hybrid Grounding & Declarative Capability Promotion (`W6-D13`, `S3`, `S12`, `D6`):** Android `dev` (`API >= 30`) lacks `ui.observe_hybrid` (`AccessibilityService.takeScreenshot()` + RAM-only SoM + `FLAG_SECURE` fail-closed + post-`ui.act` UI-Diff), iOS lacks an honest owner-managed Shortcuts Registry (`foregroundOnly: true`), and `CapabilityEngine` lacks semantic recipe promotion (`D6`).
- All contracts below enforce [Honest-Code Rules `H1–H10`](../architecture/XUNA_HONEST_CODE_RULES.md), [Code Standards](../architecture/XUNA_CODE_STANDARDS.md) (`<= 450/250/350/75/12`, `+0` baseline growth), and [Security & Teamwork Rules `S1–S12`, `T1–T6`](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md).

## Decision

**Zero DB migrations & zero new heavy dependencies:** Backend Alembic stays at linear head **`0028`** (`0` new migrations). `backend/pyproject.toml`, `desktop/pubspec.yaml`, `desktop/pubspec.lock`, `desktop/packages/xuna_xtp/pubspec.yaml`, `mobile/pubspec.yaml`, and `mobile/pubspec.lock` remain **unchanged** (zero Node.js, Playwright, PyTorch, or YOLO dependencies).

---

## Part A — Windows Native Capture, SoM `[1][2]`, Win32 `SendInput` & Human-Priority Takeover (`W6-D10`, `S11`)

1. **Pure C++ Native Windows Providers (`desktop/windows/runner/`):**
   - `xuna_win_capture_som.h`: DPI-aware (`PerMonitorV2`) window/screen capture via Windows graphics/GDI/WIC APIs in RAM, downscaling longest edge to `<= requested maxEdge` (XTP wire `320..1280`; internal ceiling `<= 1600px`), encoding JPEG (`image/jpeg`) within the `448 KiB` XTP media payload ceiling, and drawing Set-of-Mark `[1][2]` bounding boxes + labels from `somMarks` strictly in RAM (`0` external binaries, `0` GPU/YOLO). Refuses hard-denied windows fail-closed (`policy_blocked` / `denylisted_target_forbidden`).
   - `xuna_win_send_input.h`: Win32 `SendInput` supporting `click_point`, double/right/middle click, hover, `drag_points`, `scroll_*`, `key_combo`, and full Vietnamese Unicode via `KEYEVENTF_UNICODE`, with cursor-position restore and immediate cancellation on E-Stop or takeover.
   - `xuna_win_uia_engine.h` / `xuna_host_plugin.cpp` (Integration Pass): emits `bounds`, `windowBounds`, and `devicePixelRatio` alongside UIA nodes without growing `xuna_host_plugin.cpp` (`798` LOC) or `xuna_win_uia_engine.h` (`1353` LOC) beyond their frozen baselines.
   - `desktop/lib/main.dart` (Integration Pass): enables `enableNativePointerAndCapture: Platform.isMacOS || Platform.isWindows`.
2. **Human-Priority Takeover (`< 100 ms`, `S11`):**
   - Any active foreground GUI automation displays a visible, non-blocking Desktop Control HUD (`control_hud_overlay.dart`, `<= 250` LOC).
   - Pressing `Esc`, moving the physical mouse beyond a small deadzone, or triggering Hardware E-Stop (`GPIO14` / `xuna/stop`) cancels in-flight GUI steps and yields pointer/keyboard control within **`< 100 ms`**, returning `xuna/status: "cancelled"` (`errorCode: "human_takeover"` or `"stopped"`).
   - **OS-API/CDP first:** Agent routing continues preferring OS-API and CDP tools before GUI `input.*` / `cu.act_batch`.

---

## Part B — Speculative Batching (`cu.act_batch`, `S11`)

1. **Tool Descriptor (`desktop/packages/xuna_xtp/lib/src/schemas/cu_batch_catalog.dart`):**
   - **Name:** `cu.act_batch` · **Family:** `ToolFamily.cu` · **Default risk:** `RiskTier.r2` · **`observes`:** `false` · **`reversible`:** `false` · **`idempotent`:** `false`.
   - **`inputSchema` (`additionalProperties: false`, `SchemaValidator`-compatible):**
     - `snapshotId` (required `string`, `1..64` chars): single verified observation snapshot ID binding the entire batch.
     - `steps` (required `array`, `minItems: 1`, `maxItems: 5`): ordered items `{tool, argumentsJson}` (`additionalProperties: false`), where `tool` is restricted to `{"input.click", "input.drag", "input.type_text", "input.key", "input.scroll"}` and `argumentsJson` (`string`, `2..4096`) serializes the target `input.*` JSON object.
   - **`outputSchema` (`additionalProperties: false`):**
     - Required: `snapshotId`, `completedSteps` (`0..5`), `totalSteps` (`1..5`), `uiDiff` (`object`).
     - Optional: `abortedAtStep` (`0..4`), `abortReason` (`string <= 64`), `settled` (`bool`).
2. **Fail-Closed `R3` Prohibition & Session Semantics:**
   - **Requires active approved CU session:** Outside an active CU session, fails closed with `denied` / `cu_session_required`.
   - **Permitted inside active CU session (`HostPolicyEvaluator`):** Inside an active approved CU session (`isInApprovedCuSession == true`), `cu.act_batch` runs at `R2` without an extra per-batch R2 prompt, while `cu.session_start` and `cu.session_extend` remain mandatory `R3` phone-signed calls.
   - **Absolute `R3` sub-step ban:** Any step that statically or dynamically evaluates to `>= R3` (e.g., consequential/high-impact click target, password target, `headed: true` typing, modifier+Enter/Space, or non-search/non-draft activation key at live focus, or any `cu.*`/`exec.*`/`fs.*`/`draft.*`/`workflow.*` tool) MUST be rejected fail-closed with `denied` / `batch_r3_step_forbidden` across **all three layers**: `xuna_xtp` (`CuBatchValidator`), Backend (`cu_batch_policy.py`), and Desktop (`CuBatchExecutor`).
   - **Pre-step runtime guards (`CuBatchExecutor` + `cu_ui_diff.dart`):** Before each step `0..N-1`, Desktop verifies E-Stop inactive, Human-Priority Takeover inactive, foreground app/window unchanged and still within session allowlist, and live `classifyInputStepRisk(...) < R3`. On mismatch, focus drift, takeover, Hard-Deny surface, or step error, execution aborts immediately at the first failing step (`H1`) and returns honest `completedSteps`, `abortedAtStep`, `abortReason`, and real `uiDiff` (`added`, `removed`, `changed`, `windowChanged`).

---

## Part C — Browser CDP `Accessibility.getFullAXTree`, Multi-Tab & HITL (`W6-D11`, `S11`)

1. **CDP `Accessibility.getFullAXTree`:**
   - `CdpBrowserEngineProvider` delegates snapshot extraction to CDP `Accessibility.getFullAXTree` (`cdp_ax_tree_snapshot.dart`), emitting compact `@s<id>:e<N>` refs across Shadow DOM / iframes, redacting password values and sensitive tokens (`redactBrowserSnapshot`), and preserving `maxBytes <= 6144` without Node.js or Playwright.
2. **Multi-Tab Tools (`desktop/packages/xuna_xtp/lib/src/schemas/browser_tabs_catalog.dart`):**
   - **`web.tabs_list`**: `ToolFamily.url`, `RiskTier.r1`, `observes: true`, `reversible: true`, `idempotent: true`. Empty `{}` input; returns `{tabs: [{tabId, title, url, active}], activeTabId?}` from live CDP `Target.getTargets` (`cdp_tab_manager.dart`).
   - **`web.tab_switch`**: `ToolFamily.url`, `RiskTier.r2`, `observes: false`, `reversible: true`, `idempotent: true`. Requires real observed `tabId` (`1..128` chars); never guesses a default/first tab (`H3`), failing closed (`failed` / `tab_not_found`) if `tabId` is absent or no longer open.
3. **Honest HITL Barrier (`needs_human_handoff`, `S11`):**
   - `cdp_hitl_detector.dart` inspects live AX/DOM signals for login forms, 2FA/OTP prompts, payment confirmation gates, and CAPTCHA/anti-bot challenges.
   - On detection, browser tools park cleanly with structured status/code `needs_human_handoff` (never attempting automated CAPTCHA solving or anti-bot bypass) and backend emits a clean `needs_human_handoff` notification/event to Mobile inviting the owner to complete verification in the visible browser window and tap Continue.
   - Temporary automation browser profiles remain strictly isolated from optional opt-in owner profiles.

---

## Part D — Home Assistant Local Bridge, `UDC-T36` Reconciliation & Local-Only Policy (`W6-D12`, `S12`)

1. **Reconciliation of `UDC-T36` Smart-Home Domains with `W6-D12` / `S12`:**
   - **Permanently Hard-Denied (`permanentlyDeniedSmartHomeDomains`):** `camera`, `garage_door`, `siren` remain **permanently forbidden** (`denied` / `smarthome_domain_forbidden`) in all policies and tools (`smarthome.list_entities`, `smarthome.control`, `HomeAssistantPolicy`).
   - **Conditional `R3` Domains (`conditionalR3SmartHomeDomains`):** `lock`, `alarm_control_panel`, and `alarm` are **denied by default** (`smarthome_domain_forbidden`), preserving `UDC-T36` fail-closed behavior whenever `HostPolicy.homeAssistant.allowedDomains` does not explicitly include them.
   - **Opt-In Elevation Rule:** When (and ONLY when) the owner explicitly adds `"lock"`, `"alarm_control_panel"`, or `"alarm"` to local `HostPolicy.homeAssistant.allowedDomains`:
     1. `smarthome.list_entities` may list entities in that domain (`R1`).
     2. `smarthome.control` on `<domain>.<entity>` is **ALWAYS elevated to `RiskTier.r3`** (requiring a phone-signed single-use ECDSA P-256 `xuna.approval.v1` approval even under `TrustPreset.autopilot`).
   - **Unconfigured Bridge (`H1`):** When `homeAssistant.enabled == false` or no live `HaLocalBridge` service invoker is configured, `smarthome.control` still fails closed with `unsupported` / `smarthome_bridge_not_configured` (never updating in-memory state to fake success).
2. **Local-Only `HomeAssistantPolicy` & ACL Token Storage (`S12`):**
   - `lib/src/policy/home_assistant_policy.dart`: `HomeAssistantPolicy(enabled: false, baseUrl: '', allowedDomains: const <String>[])`. `baseUrl` permits only `http://` or `https://` LAN/loopback hosts (`localhost`, `127.0.0.1`, `::1`, `*.local`, `*.lan`, `*.home.arpa`, single-label local hostname, RFC1918 IPv4, IPv6 ULA/link-local) with **no `userinfo@`**, query, or fragment.
   - **Remote Isolation (`§4.2.9`):** `xuna/set_policy` rejects `homeAssistant`, `home_assistant`, `homeAssistantToken`, and `home_assistant_token` with JSON-RPC `-32602` (`Invalid params`); backend `PUT /v1/hosts/{host_id}/policy` rejects them with HTTP `422`. `xuna/get_policy` NEVER exposes `homeAssistant`, `baseUrl`, or tokens.
   - **Separate Secret File (`ha_token_store.dart`):** Long-lived Home Assistant bearer token is stored in a dedicated file (`ha-bridge.token`) with owner-only `0600` POSIX permissions / current-user `icacls` Windows ACL, separate from `host-policy.json`, never logged, and never included in LLM prompts.
   - **Readback & Undo (`H1`):** `HaLocalBridge` verifies entity state after service calls via real Home Assistant REST/WS readback and records pre-action state for `action.undo`.

---

## Part E — Android `dev` `ui.observe_hybrid`, iOS Shortcuts Registry & Semantic Recipe Promotion (`W6-D13`, `D6`, `S3`, `S12`)

1. **Android `dev` `ui.observe_hybrid` & UI-Diff (`S3`, `S12`, `H1`):**
   - Advertised in Android `dev` host manifest **only** when `API >= 30` AND `AccessibilityService` is active (`play` flavor retains `0` AccessibilityService and never advertises `ui.*`).
   - Uses `AccessibilityService.takeScreenshot()` + draws SoM `[1][2]` labels strictly in RAM (`0` bytes persisted to disk, `S3`).
   - Respects Android `FLAG_SECURE` and lock-screen/keyguard protections: fails closed (`denied` / `secure_surface_forbidden` or `screen_locked`, `H1`, `S12`) whenever the active window is secure or locked.
   - `ui.act` computes and returns real post-action UI-Diff verification (`H1`).
2. **iOS Shortcuts Registry (`W6-D13`, `H5`, `H6`):**
   - Owner-managed list of real Apple Shortcuts (`name`, optional short `description`) stored locally on iOS and surfaced into the `ios` host manifest with explicit `foregroundOnly: true` metadata (`H5`, `H6`). Never fabricates unlisted shortcuts or claims background UI control outside Apple sandbox limits.
3. **Semantic Recipe Promotion (`D6`, `CapabilityEngine`):**
   - After a multi-step sequence completes cleanly and the owner explicitly confirms saving it (`D6`), `recipe_learner_service.py` promotes a declarative recipe anchored on semantic UIA/AX role+name targets (never raw pixel coordinates) for `CapabilityEngine`, falling back to Hybrid Vision if UI structure drifts.

## Honest Limitations (`Rule H6 / H8`)

1. **iOS foreground sandbox:** Even with an explicit Shortcuts Registry, XUNA on iOS cannot inspect or tap inside third-party background apps.
2. **No CAPTCHA/2FA/lockscreen bypass:** Login, 2FA, payment, and CAPTCHA barriers always stop honestly at `needs_human_handoff` for the owner; protected Android `FLAG_SECURE` or locked screens always fail closed.
3. **Canvas/game UIs without UIA/AX nodes:** Set-of-Mark `[1][2]` relies on UIA/AX bounding boxes; pure custom-drawn Canvas surfaces without accessibility nodes still depend on VLM coordinate grounding.
4. **XTP `maxEdge` compatibility:** Wire schema `screen.capture` and `ui.observe_hybrid` keep `maxEdge` in `320..1280` (`image/jpeg`) for backward compatibility with Wave C E2E gates and `448 KiB` frame headroom; internal native Windows scaling clamps longest edge `<= 1600px`.
5. **Stage 0 scope:** Stage 0 locks contracts, ADR, fixtures, and `xuna_xtp` models/validators only; runtime C++/Dart/Python/Kotlin/Swift implementations are delivered in Stage 1 and verified in Tier 2 Wave Full Gate.

## Consequences

- `backend/` stays at Migration `0028` (`0` migrations) and `pyproject.toml` unchanged; `desktop/` and `mobile/` `pubspec.yaml` / `pubspec.lock` stay unchanged.
- `desktop/packages/xuna_xtp/` adds clean sibling modules (`home_assistant_policy.dart`, `smart_home_policy_rules.dart`, `cu_batch_catalog.dart`, `browser_tabs_catalog.dart`, `cu_batch_validator.dart`, `browser_tabs_validator.dart`) with `+0` growth on `code_budget_baseline.json`.
- Both XTP fixture directories gain byte-identical `control_os_frames.json` and updated `policy_frames.json` (`diff = 0`).
