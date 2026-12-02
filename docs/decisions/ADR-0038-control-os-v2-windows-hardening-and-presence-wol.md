# ADR-0038 — ControlOS v2: Windows Live Hardening, Hotkey Copilot & Multi-PC Presence / Wake-on-LAN (`W7-5`)

- **Date:** 2026-12-02
- **Status:** Approved (`W7-D8`, `H1–H10`, `S1–S17`, 2026-12-02); Contract Locked for Phase `W7-5`
- **Extends:** [ADR-0015](ADR-0015-commit-gated-control-and-trusted-scopes.md), [ADR-0018](ADR-0018-power-user-shell-and-direct-fs.md), [ADR-0031](ADR-0031-zero-knowledge-e2ee-relay-and-embodied-desk-loop.md), [ADR-0032](ADR-0032-sota-hybrid-control-engine-and-local-bridges.md), [ADR-0034b](ADR-0034b-local-markdown-vault-two-way-sync.md), [ADR-0035](ADR-0035-zero-trust-desktop-mcp-client-and-safe-skills.md)
- **Related rules:** [XUNA_HONEST_CODE_RULES.md](../architecture/XUNA_HONEST_CODE_RULES.md) (`H1–H10`), [XUNA_CODE_STANDARDS.md](../architecture/XUNA_CODE_STANDARDS.md), [XUNA_SECURITY_AND_TEAMWORK_RULES.md](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) (`S1–S17`, `T1–T6`), [XUNA_XTP_V1_CONTRACT.md](../architecture/XUNA_XTP_V1_CONTRACT.md), [XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](../roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md)

---

## 1. Context

Phase `W7-5` delivers a pragmatic, Windows-first **ControlOS v2** upgrade (`W7-D8`) across four complementary capabilities while keeping macOS `W6-3b` (`ScreenCaptureKit`) and Linux GUI verification separated into OS-native sub-phases:

1. **Windows Live Hardening (`User-Session Only`):** Real desktop usage on Windows faces three live failure modes: elevated/UAC Admin windows blocked by User Interface Privilege Isolation (UIPI), Vietnamese IME composition corruption under UniKey/EVKey during `KEYEVENTF_UNICODE` injection, and coordinate drift on multi-monitor setups with mixed per-monitor DPI scaling and negative secondary monitor coordinates.
2. **One-Shot Hotkey Screen Copilot (`Ctrl+Shift+X`):** Owners want an explicit, single-press hotkey to ask XUNA about the current window without background screen recording (`S4`, `S11`), reusing the already-pinned `hotkey_manager: ^0.2.3` package cleanly alongside `DesktopTrayService`.
3. **Multi-PC Presence Smart Router:** When an owner has multiple enrolled PCs, XUNA needs deterministic host selection from live `xuna/presence` signals (`online_active` > `online_idle` > `offline_wakeable` > `no_host_available`), failing closed to explicit disambiguation (`H3`) when multiple online PCs tie within threshold rather than guessing.
4. **Local-Only Wake-on-LAN (`host.wake_lan` & `HostPolicy.wakeLan`):** Sleeping LAN PCs can be woken via UDP Magic Packet (`102` bytes) sent through an online LAN peer host only when explicitly allowlisted in local `host-policy.json` (`wakeLan.enabled == true` and MAC in `wakeLan.allowedMacs`).

---

## 2. Scope Boundaries (`W7-5`)

- **Database migration:** `0` new Alembic migrations (Alembic HEAD remains at `0033_channel_bindings_and_deliveries.py`; `Host.wol_mac` already exists in the `hosts` table/model).
- **Dependencies:** `0` new packages or lockfile changes in `desktop/pubspec.yaml`, `desktop/pubspec.lock`, `desktop/packages/xuna_xtp/pubspec.yaml`, `mobile/pubspec.yaml`, `mobile/pubspec.lock`, `backend/pyproject.toml`, or `firmware/platformio.ini`. Reuses already-pinned `hotkey_manager: ^0.2.3` on Desktop and existing Win32/DWM/UIA headers in Windows C++.
- **Submodules touched:** `desktop/` (`packages/xuna_xtp` + Desktop Dart/C++ runner), `backend/`, `mobile/`, and root `docs/`.
- **Submodules untouched (`0` diff):** `firmware/`.
- **Frozen backend files:** `modules/actions/application/workflows.py` (`0` diff), `modules/actions/application/orchestrator.py` (`0` diff preferred, `< 50` net LOC cap), `modules/hosts/api/routes.py` (`0` net growth; new routes mounted in `hosts/wiring.py`).

---

## 3. Contract Decisions

### 3.1 Windows Live Hardening (User-Session Only, `S12`, `H1`, `H6`)
1. **UIPI & Integrity-Level Detection (`elevated_window_uipi_blocked`):**
   - Desktop Agent MUST stay an ordinary user-session process (`desktop/AGENTS.md` §3.7) and MUST NEVER request UAC elevation or attempt UIPI bypass.
   - `InspectWindowElevation(HWND)` checks the hard-denied sensitive app/process list first (`kHardDeniedApp` -> `protected_window_blocked`), then checks `OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, ...)` (`ERROR_ACCESS_DENIED` -> `kElevatedUipi`) and process token elevation/integrity (`TokenElevation` or `>= SECURITY_MANDATORY_HIGH_RID` -> `kElevatedUipi`).
   - All capture and input paths (`click`, `drag`, `type_text`, `key`, `scroll`, `screen.capture`, `ui.observe`) fail closed with `XtpStatus.denied` and `errorCode: "elevated_window_uipi_blocked"` (`"protected_window_blocked"` for hard-denied apps) rather than reporting `ok` or generic `failed` (`H1`, `H4`).
2. **Vietnamese IME Safe Input (UniKey / EVKey):**
   - When typing non-ASCII text (`wchar_t >= 0x80`) or when `IsVietnameseImeActive()` detects Vietnamese layout or running UniKey/EVKey processes, `SendUnicodeText` dispatches via `SendTextViaClipboardRestore`: inspects window elevation first, checks `IsAbortRequestedForEpoch(epoch)` before and after paste, preserves non-text clipboard formats without wiping user images/files (`clipboard_non_text_preserved` fail-closed when non-ASCII cannot safely type), pastes UTF-16 `CF_UNICODETEXT` with `Ctrl+V`, and restores the prior clipboard string (zeroed locally, never logged).
3. **Mixed-DPI Multi-Monitor Virtual Desktop Normalization:**
   - Window bounds use `DwmGetWindowAttribute(DWMWA_EXTENDED_FRAME_BOUNDS)` (fallback `GetWindowRect`) + `GetDpiForWindow` (`MonitorFromWindow` fallback).
   - Pointer normalization converts physical coordinates into `0..65535` virtual-desktop space using `SM_XVIRTUALSCREEN`, `SM_YVIRTUALSCREEN`, `SM_CXVIRTUALSCREEN`, `SM_CYVIRTUALSCREEN` and `MOUSEEVENTF_VIRTUALDESK`, preserving negative secondary-monitor coordinates (`x < 0` or `y < 0`) in both C++ and `NativeHostChannelHelpers`.

### 3.2 Hotkey Screen Copilot (`Ctrl+Shift+X`, `S4`, `S11`)
- Registers only the specific `Ctrl+Shift+X` system `HotKey` via the already-pinned `hotkey_manager: ^0.2.3` without calling `unregisterAll()`, coexisting with `DesktopTrayService` E-Stop hotkeys.
- On activation: checks `isEStopActive()`, performs a **one-shot** `readActiveWindowContext()` + single `captureScreen()` (zero continuous recording), reveals the Desktop window via `onRevealWindow` if hidden in tray, and enforces password-field (`protected_field_blocked`), hard-denied window (`protected_window_blocked`), and elevated UIPI (`elevated_window_uipi_blocked`) guards. Zero window text, titles, or screenshots are written to logs.

### 3.3 Multi-PC Presence Smart Router
- Deterministic ranking across owner-enrolled hosts: `online_active` > `online_idle` > `offline_wakeable` > `no_host_available`.
- When `>= 2` online PCs tie within the activity threshold (`H3`), routing returns `ambiguous` with bounded candidate summaries (`hostId`, `alias`, `platform`, `presenceState`) so the owner or model asks/chooses explicitly instead of guessing.
- Exposed via `GET /v1/hosts/presence-route` and `POST /v1/hosts/{hostId}/wake` (`0` DB migrations; uses existing `Host.wol_mac` and `HostTwin` presence).

### 3.4 XTP `host.wake_lan` & Local-Only `HostPolicy.wakeLan`
- **Tool Descriptor (`host.wake_lan`):** `ToolFamily.host`, `RiskTier.r2`, `observes: false`, `reversible: false`, `idempotent: true`.
  - Required argument: `macAddress` (`^([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$`, `17` chars).
  - Optional arguments: `broadcastIp` (IPv4 dotted quad validated by the deterministic broadcast IP guard), `port` (`1..65535`, default `9`), `targetAlias` (`^[a-zA-Z0-9 _.-]{1,64}$`).
  - Result (`structuredContent`): required `sent` (`bool`), `macAddress` (canonical uppercase `AA:BB:CC:DD:EE:FF`), `broadcastIp`, `port`, `packetBytes` (`102`); optional `targetAlias`.
- **Deterministic Broadcast IP Guard (enforced identically in Dart & Python without subnet masks):**
  - Accepts **ONLY** `255.255.255.255` or RFC1918 private directed broadcasts whose 4th octet is `255`: `10.x.y.255`, `172.16-31.y.255`, `192.168.y.255`.
  - Rejects `0.0.0.0`, loopback `127.*`, link-local `169.254.*`, multicast `224+` (other than `255.255.255.255`), public IPs, and private unicast IPs (`d != 255`) with `invalid_args` / `invalid_broadcast_ip`.
- **Local-Only `HostPolicy.wakeLan` (`S12`, `H1`):**
  - Local `host-policy.json` `"wakeLan"` object (`enabled` default `false`, `allowedMacs` default `[]` up to `16` unique uppercase MACs, `broadcastIp` default `"255.255.255.255"`).
  - Fails closed with `XtpStatus.denied`: `"wake_lan_disabled"` when `enabled == false`, and `"mac_not_allowlisted"` when normalized MAC is absent from `allowedMacs`.
  - Remote `xuna/set_policy` and backend `PUT /v1/hosts/{hostId}/policy` strictly reject all `wakeLan*` / `wake_lan*` keys (`-32602` / HTTP `422`), `xuna/get_policy` never emits `wakeLan` or MAC addresses (`-32602` if leaked), and Desktop policy updates preserve local `wakeLan`.

---

## 4. Consequences

- **Honest Windows Automation (`H1`/`H6`):** Elevated Admin windows fail clearly with `elevated_window_uipi_blocked` instead of silently failing `SendInput`; Vietnamese IME text avoids TELEX/VNI mangling without risking non-text clipboard data loss; mixed-DPI multi-monitor clicks target accurate physical coordinates.
- **Zero Remote WoL Tampering:** Even if cloud credentials or remote policy payloads are compromised, an attacker cannot add a MAC address to `HostPolicy.wakeLan` remotely.
- **Explicit Disambiguation (`H3`):** Ambiguous multi-PC online state prompts the owner/model instead of sending actions to the wrong PC.
