# ADR-0046: Omnichannel Messaging v2 (`Discord`, `Slack`, `iMessage` Relay) & Cross-OS Autonomous Workflows (`W8-4`)

- **Date:** 2026-12-03
- **Status:** Approved (owner-approved 2026-12-03 in [XUNA Wave 8 Plan](../roadmap/XUNA_WAVE8_APEX_OS_PLAN_2026-12-03.md); Stage 0 Contract Locked)
- **Extends:** [ADR-0012](ADR-0012-host-actions.md), [ADR-0013](ADR-0013-host-identity-and-sessions.md), [ADR-0016](ADR-0016-spatial-device-mesh.md), [ADR-0019](ADR-0019-draft-workspace-and-effect-bound-approval.md), [ADR-0020](ADR-0020-pet-cryptographic-cosigning-and-signed-estop.md), [ADR-0025](ADR-0025-scheduled-jobs-watchers-and-durable-workflows.md), [ADR-0036](ADR-0036-omnichannel-messaging-gateways-telegram-first.md), [ADR-0044](ADR-0044-zero-trust-native-apple-suite-and-curated-capabilities.md)
- **Guardrails:** `H1–H10`, `S1`, `S5`, `S6`, `S15`, `S19`, `W8-D5`, `W8-D6`, `T1–T6`, `ADR-0008`

---

## 1. Context

Phase `W7-3` ([ADR-0036](ADR-0036-omnichannel-messaging-gateways-telegram-first.md)) established the vendor-neutral `ChannelAdapter` architecture, OTP pairing (`channel_bindings`), idempotent delivery tracking (`channel_deliveries`), inbound deduplication (`channel_inbound_dedup`), parked `R3` checkpoints (`channel_pending_actions`), and the first concrete adapter (`telegram`).

Phase `W8-4` completes two Wave 8 Stage C capabilities without adding any third-party dependency (`W8-D5`, `H9`) or altering XTP wire contracts (`0` diff on `firmware/`, `desktop/packages/xuna_xtp/`, `XUNA_XTP_V1_CONTRACT.md`, and all `13/13` XTP fixtures):

1. **Omnichannel Messaging v2:** Add `discord`, `slack`, and `imessage_relay` adapters alongside `telegram`, preserving `H5` vendor neutrality in `modules/channels/{domain,application}` and strictly enforcing **`S15`** across every channel.
2. **Cross-OS Autonomous Workflows:** Enable bounded, DAG-ordered multi-host workflows across an owner's heterogeneous devices (e.g., macOS host -> Windows host -> Live Canvas -> parked `R3` checkpoint), backed 100% by durable PostgreSQL state (`S5`) with instantaneous E-Stop cancellation across every participating host.

---

## 2. Hard Invariants & Scope Locks

1. **Zero New Dependencies (`W8-D5`, `H9`):** `0` changes to `backend/pyproject.toml`, `desktop/pubspec.*`, `desktop/packages/xuna_xtp/pubspec.*`, `mobile/pubspec.*`, or `firmware/platformio.ini`. Backend reuses pinned `httpx==0.28.1` and `cryptography==44.0.0` (Ed25519 + ECDSA P-256).
2. **Zero-Diff Frozen Surfaces:**
   - `firmware/`: `0` diff.
   - `desktop/packages/xuna_xtp/`, `docs/architecture/XUNA_XTP_V1_CONTRACT.md`, `13/13` XTP fixtures: `0` diff.
   - `backend/src/xuna_backend/modules/actions/application/workflows.py`: `0` diff.
   - `backend/src/xuna_backend/modules/actions/application/orchestrator.py`: `< 50` net LOC (target `0` diff via `orchestrator_wiring.py` E-Stop hook).
   - `backend/src/xuna_backend/main.py`: `<= 450` LOC (target `0` diff — wire inside `modules/channels/wiring.py` and `modules/actions/wiring.py`).
   - All `code_budget_baseline.json` files: `+0` baseline growth.
3. **`S15` Hardware-Only `R3` Separation (Universal Across All 4 Channels):**
   - `telegram`, `discord`, `slack`, and `imessage_relay` MUST ONLY bind to an owner-verified external chat/sender via single-use short-lived OTP (`60..300s`) generated inside the authenticated XUNA Mobile App.
   - Unpaired senders / strangers are dropped silently with zero side effects and zero existence leakage.
   - External channels are capped at `R1` and `R2 DraftWorkspace`. Every `R3` approval callback or slash-command originating from `telegram`, `discord`, `slack`, or `imessage_relay` MUST be rejected fail-closed (`CHANNEL_R3_APPROVAL_REJECTED` audit event); `R3` ALWAYS parks for cryptographic ECDSA P-256 approval via Mobile App, ESP32-S3 `GPIO0`, or Touch ID Secure Enclave (`W8-5`).
4. **Rule `H5` Neutrality:** Zero vendor/app names or literal OS paths in `modules/channels/{domain,application}` and `modules/actions/{domain,application}` (including docstrings).

---

## 3. Omnichannel v2 Cryptographic & Webhook Contracts

### 3.1 Discord Adapter (`channel_type = "discord"`)
- **Env Config (`core/channel_config.py`, fail-closed empty defaults):**
  - `XUNA_DISCORD_BOT_TOKEN` (outbound REST bearer `Bot <token>`)
  - `XUNA_DISCORD_PUBLIC_KEY` (64 hex chars = 32-byte Ed25519 public key)
  - `XUNA_DISCORD_API_BASE_URL` (default `https://discord.com/api/v10`; HTTPS only, loopback HTTP in `test` only)
  - `XUNA_DISCORD_REQUEST_TIMEOUT_S` (`(0, 30]`, default `15.0`)
- **Webhook (`POST /v1/channels/webhooks/discord`):**
  - Requires `X-Signature-Ed25519` (128 hex chars = 64 bytes) and `X-Signature-Timestamp` (Unix integer seconds).
  - Enforces timestamp anti-replay window `|now - ts| <= 300s`.
  - Verifies Ed25519 signature over `timestamp.encode("ascii") + raw_body_bytes` using `cryptography.hazmat.primitives.asymmetric.ed25519.Ed25519PublicKey`. Missing/invalid/expired/unconfigured -> fail-closed `401 webhook_unauthorized` (or `503 channel_unconfigured` if unconfigured).
  - Handles Discord Interaction `PING` (`type == 1`) ONLY AFTER signature verification -> returns `{"type": 1}`.
  - Component/button callbacks or slash commands attempting `R3`/approval (`is_r3_approval_attempt`) are rejected fail-closed (`S15`).
  - Uses `httpx.AsyncClient` with explicit timeout for REST replies (`POST /channels/{channel_id}/messages`).

### 3.2 Slack Adapter (`channel_type = "slack"`)
- **Env Config (`core/channel_config.py`, fail-closed empty defaults):**
  - `XUNA_SLACK_BOT_TOKEN` (outbound `Bearer <token>`)
  - `XUNA_SLACK_SIGNING_SECRET` (HMAC-SHA256 signing secret)
  - `XUNA_SLACK_API_BASE_URL` (default `https://slack.com/api`; HTTPS only, loopback HTTP in `test` only)
  - `XUNA_SLACK_REQUEST_TIMEOUT_S` (`(0, 30]`, default `15.0`)
- **Webhook (`POST /v1/channels/webhooks/slack`):**
  - Requires `X-Slack-Signature` (`v0=<64 lowercase hex>`) and `X-Slack-Request-Timestamp` (Unix integer seconds).
  - Enforces anti-replay window `|now - ts| <= 300s`.
  - Computes `v0=` + `HMAC-SHA256(signing_secret, b"v0:" + ts.encode("ascii") + b":" + raw_body_bytes)` verified via `hmac.compare_digest`. Missing/invalid/expired -> fail-closed `401 webhook_unauthorized`.
  - Handles `type == "url_verification"` ONLY AFTER valid signature verification -> returns `{"challenge": challenge}`.
  - Rejects bot self-messages (`bot_id` / `subtype == "bot_message"`).
  - Rejects any block-action/interactive approval callback or approval command fail-closed (`S15`).
  - Uses `httpx.AsyncClient` with explicit timeout for `POST /chat.postMessage`.

### 3.3 iMessage Relay Adapter (`channel_type = "imessage_relay"`)
- **Env Config:** `XUNA_IMESSAGE_RELAY_ENABLED` (default `true`; disabling fails closed `503 channel_unconfigured`).
- **Cryptographic Host Authentication (`POST /v1/channels/webhooks/imessage_relay`):**
  - Required headers:
    - `X-Xuna-Host-Id`: enrolled Host UUID
    - `X-Xuna-Timestamp`: strict ISO-8601 UTC timestamp (`|now - ts| <= 300s`)
    - `X-Xuna-Nonce`: `^[A-Za-z0-9_-]{16,64}$`
    - `X-Xuna-Signature`: standard base64 of 64-byte raw `r || s` ECDSA P-256 signature
  - Canonical signing preimage (`xuna.channel.relay.v1`):
    ```text
    b"xuna.channel.relay.v1\x00"
      || host_uuid_bytes (16 B)
      || UPPER(METHOD) || b"\x00"
      || url_path      || b"\x00"
      || timestamp_utf8 || b"\x00"
      || nonce_utf8    || b"\x00"
      || sha256(raw_body_bytes) (32 B)
    ```
  - Backend verification checks (all fail-closed; audited with `CHANNEL_RELAY_REJECTED` when host is known):
    1. Host exists in `hosts`, `status == ACTIVE`, `platform == MACOS`.
    2. Host is NOT under Emergency Stop (`host_session_hub.is_host_stopped(host_id)` is `False`).
    3. ECDSA P-256 signature verifies against `host.public_key`.
    4. Replay guard consumes `(host_id, nonce)` and `(host_id, sig_sha256)` within the skew window (`401`/`409` on replay).
    5. Owner/binding scoping:
       - OTP pairing event MUST match a `pending_otp` binding owned by `host.owner_id` (and matching `relay_host_id` if pinned); activates binding and records `relay_host_id = host.host_id`.
       - Inbound message MUST match an `active` `imessage_relay` binding with `binding.owner_id == host.owner_id` (and `binding.relay_host_id in (None, host.host_id)`). Strangers or cross-owner senders are dropped silently (`status: "ignored"`).
       - Any `R3` approval attempt (`is_r3_approval_attempt` or `kind == "r3_approval_callback"`) is rejected fail-closed (`S15`).
  - Outbound replies produced during the inbound turn are returned synchronously in the webhook response (`outboundReplies: [{externalChatId, text, replyToMessageId}]`) for the Desktop Mac relay; out-of-band `send_text()` with no active relay sink fails closed (`H1`, never claims fake delivery).
- **Desktop Mac Relay (`desktop/lib/features/channels/`):**
  - Strictly macOS-only (`!isMacOs` fails closed with `unsupported_platform`, `H1`).
  - Opt-in local policy guard: requires `HostPolicy.appleSuite.imessageReadEnabled == true` AND local relay toggle enabled (default `false`).
  - Allowlist enforcement: forwards ONLY messages whose sender/handle is in the owner's OTP-paired allowlist; strangers are dropped silently before signing or network I/O.
  - Immediate stop/refusal when `EmergencyStopController.isStopped == true`.
  - Zero message content in logs (`desktop/AGENTS.md §3.6`).
  - Safe outbound reply delivery refuses any `R3` approval directive (`S15`) and delegates actual sending only through an explicit safe reply callback/guard.

---

## 4. Cross-OS Autonomous Workflows Contract (`S5`, `W8-D6`)

### 4.1 Durable PostgreSQL Schema (Migration `0038`)
- `channel_bindings`: additive nullable `relay_host_id UUID REFERENCES hosts(host_id) ON DELETE SET NULL` + partial index `ix_channel_bindings_relay_host_id`.
- `cross_os_workflow_runs`: durable run header (`run_id`, `owner_id`, `pet_id`, `title`, `status`, `current_step_id`, `pending_approval_id`, `cancel_reason`, `error_code`, `step_count` `1..15`, `completed_steps` `0..15`, `created_at`, `updated_at`, `finished_at`).
- `cross_os_workflow_steps`: durable DAG step records (`run_id`, `step_id`, `step_order`, `target_host_id`, `tool_name`, `arguments_json`, `depends_on_json`, `status`, `risk_tier`, `approval_id`, `output_json`, `error_code`, `started_at`, `finished_at`).
- Clean `downgrade()` reverts to `0037` without leaving orphan tables, columns, or indexes.

### 4.2 Execution & Safety Semantics
- **DAG & Bounds Validation (`S5`):**
  - `1 <= len(steps) <= 15`; unique `stepId` (`^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$`); every `dependsOn` reference must exist; topological cycle detection rejects any cycle (`422 workflow_cycle_detected`).
- **Ownership, Scoping & Policy Preflight (`W8-D6`, `S19`):**
  - Every `targetHostId` must exist, belong to the authenticated `owner_id` (cross-owner returns `404 not_found`), and be `status == ACTIVE`.
  - Before executing each step, verify Dynamic Tool Scoping and local policy constraints (e.g., OS-restricted tools blocked on incompatible OS, disabled media/suite tools blocked, forbidden tools rejected).
- **Untrusted Context Handoff (`S6`, `H4`):**
  - Prior step outputs passed into downstream step arguments/context are strictly wrapped as `<untrusted_workflow_step_output step_id="...">...</untrusted_workflow_step_output>` (neutralizing nested closing tags) and bounded in size; they can never lower risk tiers or auto-approve `R3`.
- **Mandatory `R3` Checkpoint Parking (`S5`, `S15`):**
  - Any step whose effective risk tier is `R3` MUST NOT auto-execute. The runner transitions the step and run to `awaiting_r3_checkpoint`, creates a durable `ApprovalRequest` (`approval_id` stored on both run and step), emits audit `CROSS_OS_WORKFLOW_PARKED_R3`, and stops advancing until the owner approves via cryptographic P-256 signing (Mobile App / ESP32-S3 `GPIO0` / Touch ID `W8-5`).
- **Instantaneous E-Stop & Cancel Fan-Out:**
  - `POST /v1/actions/cross-os-workflows/{run_id}/cancel` or global/host Emergency Stop (`POST /v1/actions/stop` or Desktop `xuna/stop`) cancels all in-flight and pending steps immediately, marks the run `cancelled` in PostgreSQL, records `CROSS_OS_WORKFLOW_CANCELLED`, and dispatches `stop_host` / cancel notifications to every participating host.

### 4.3 REST API Endpoints (`/v1/actions/cross-os-workflows`)
- `POST /v1/actions/cross-os-workflows` (requires `Idempotency-Key`, `schemaVersion: 1`, returns `201` with `CrossOsWorkflowRunDto`).
- `GET /v1/actions/cross-os-workflows` (owner-scoped list, newest first).
- `GET /v1/actions/cross-os-workflows/{run_id}` (owner-scoped detail with steps; `404` for other owners).
- `POST /v1/actions/cross-os-workflows/{run_id}/cancel` (immediate cancel + host stop fan-out; `404` for other owners).

---

## 5. Mobile Companion Surfaces

- **Omnichannel v2 (`ChannelsSettingsSheet`):** Channel selector supporting `telegram`, `discord`, `slack`, `imessage_relay` (OTP creation, per-channel command hints, active/pending/revoked status, digest toggle, 1-tap revoke with confirmation, explicit `S15` zero-`R3` notice).
- **Cross-OS Workflow Progress (`features/actions/`):** Clean Architecture `domain -> data -> presentation` entities (`CrossOsWorkflowRun`, `CrossOsWorkflowStep`), repository/use cases, `CrossOsWorkflowCard` and `CrossOsWorkflowProgressSheet` (`<= 250` LOC each) displaying multi-host step progression, `awaiting_r3_checkpoint` status, and immediate cancel / E-Stop control.

---

## 6. Consequences & Verification Gate

- **Tier 1 `Phase Gate` (`T5`):** Alembic `0038 -> 0037 -> 0038 (head)` round-trip on PostgreSQL `xuna_test`, backend `ruff`/`mypy`/`pytest` (architecture, code budget, `TestRuleH5`, channels v2, cross-OS workflows), desktop `dart format`/`flutter analyze`/`code_budget_cli`/`flutter test`, mobile `dart format`/`flutter analyze`/`code_budget_cli`/`flutter test` (including `locales_sync_test`), cross-repo `scripts/check_code_health.py --check`.
- **Unverified on Windows (`H8`):** Live Discord/Slack webhooks against public internet endpoints and live macOS `chat.db`/Messages execution remain unverified on Windows 11 and are covered by cryptographic/protocol unit & integration tests (macOS live execution gated to `W8-6`).
