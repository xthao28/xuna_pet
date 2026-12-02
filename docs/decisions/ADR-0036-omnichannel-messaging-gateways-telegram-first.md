# ADR-0036 — Omnichannel Messaging Gateways: Telegram First (`W7-3`)

- **Date:** 2026-12-02
- **Status:** Approved (`W7-D6`, `S15`, `S1`, `S3`, `S4`, `S5`, `H1–H9`, 2026-12-02 via `/grill-me`); Contract Locked for Phase `W7-3`
- **Extends:** [ADR-0008](ADR-0008-cloud-brain-authority-and-identity.md), [ADR-0009](ADR-0009-cloud-platform-sequencing-and-privacy.md), [ADR-0012](ADR-0012-host-actions.md), [ADR-0020](ADR-0020-pet-cryptographic-cosigning-and-signed-estop.md), [ADR-0022](ADR-0022-away-from-desk-push-and-ephemeral-artifacts.md), [ADR-0023](ADR-0023-multimodal-chat-and-hardened-document-parsing.md), [ADR-0025](ADR-0025-scheduled-jobs-watchers-and-durable-workflows.md), [ADR-0030](ADR-0030-semantic-watchers-visual-schedule-studio-and-morning-digest.md), [ADR-0034a](ADR-0034a-temporal-memory-and-nightly-consolidation.md)
- **Related rules:** [XUNA_HONEST_CODE_RULES.md](../architecture/XUNA_HONEST_CODE_RULES.md) (`H1–H10`), [XUNA_CODE_STANDARDS.md](../architecture/XUNA_CODE_STANDARDS.md), [XUNA_SECURITY_AND_TEAMWORK_RULES.md](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) (`S1`, `S3`, `S4`, `S5`, `S15`, `T1–T6`), [XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](../roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md)

---

## 1. Context

Owners want to interact with XUNA away from the XUNA Mobile App through familiar messaging gateways — starting with **Telegram Bot** (`W7-D6`) — for conversational turns, voice notes, images/documents, `Morning Digest` summaries, and watcher alerts, without creating a shadow authority or weakening XUNA's cryptographic approval guarantees.

Phase `W7-3` introduces a vendor-neutral **`modules/channels/`** architecture (`H5`) with a **Telegram Bot adapter** (`infrastructure/telegram_adapter.py`) while enforcing these invariants:
- **`S15` (OTP-Bound Owner Channels & Hardware-Only `R3` Separation):** External chats MUST pair via a single-use short-lived (`<= 300s`) OTP created inside the authenticated XUNA Mobile App. Unverified external senders are dropped silently. Channel turns are capped at `R1` and `R2 DraftWorkspace` execution; any `R3` (or non-Draft `R2`) action parks in `channel_pending_actions` (`900s` TTL) and emits an `S1` content-free push to the Mobile App. Any `R3` approval attempt via an external chat callback or text command is rejected fail-closed (`CHANNEL_R3_APPROVAL_REJECTED`); `R3` ALWAYS requires ECDSA P-256 signing on the Mobile App or physical `GPIO0` on ESP32-S3.
- **`S3` & `S4` (Zero Media/Audio Retention):** Inbound voice notes (`U3V`) and images/documents (`U3M`) are streamed strictly in RAM with bounded caps (`<= 256 KiB` voice, `<= 10 MiB` document), validated, processed, and wiped in `finally:` — zero disk or DB persistence.
- **`D6` & `D23` Enforcement:** Text turns require `U3`; voice notes require `U3 + U3V`; media/docs require `U3 + U3M`. Outbound `Morning Digest` deliveries are read-only with zero preference-teaching or feedback buttons (`D6`).
- **`H5` (Vendor Neutrality):** `modules/channels/domain/`, `modules/channels/application/`, `modules/actions/`, `modules/conversation/`, and `mobile/lib/features/channels/` contain zero vendor/platform names; Telegram Bot API specifics live strictly in `core/channel_config.py`, `modules/channels/infrastructure/telegram_adapter.py`, and `modules/channels/wiring.py`.

---

## 2. Scope Boundaries (`W7-3`)

- **Database migration:** Linear Alembic Revision **`0033_channel_bindings_and_deliveries.py`** (`0032 -> 0033`) with full `downgrade()` back to `0032`.
- **Dependencies (`0` new packages):** `backend/pyproject.toml`, `mobile/pubspec.yaml`, and `mobile/pubspec.lock` stay at `0` diff (reuses `httpx==0.28.1`, `cryptography==44.0.0`, `dio`, `equatable`, `get`).
- **Untouched repositories (`0` diff):** `desktop/` (including `desktop/packages/xuna_xtp/`), `firmware/`, and `packages/xuna_shared/`.
- **Protected backend files (`0` diff):** `backend/src/xuna_backend/modules/actions/application/workflows.py`, `backend/src/xuna_backend/modules/actions/application/orchestrator.py`, and `backend/src/xuna_backend/modules/actions/api/routes.py`.
- **Code budget (`+0` baseline growth):** All new backend/mobile files and functions stay within `File <= 450` (UI `<= 250`), `Class <= 350`, `Function <= 75`, `CC <= 12`.

---

## 3. Contract Decisions

### 3.1 Environment Configuration (`XUNA_*`, `core/channel_config.py`)
All channel settings use fail-closed empty/disabled defaults:
- `XUNA_TELEGRAM_BOT_TOKEN: str = ""` — Empty disables Telegram (`is_configured() == False`, `H1`). Never logged or surfaced in errors.
- `XUNA_TELEGRAM_WEBHOOK_SECRET: str = ""` — Checked via `hmac.compare_digest` against `X-Telegram-Bot-Api-Secret-Token`; empty or mismatch rejects fail-closed (`401`).
- `XUNA_TELEGRAM_API_BASE_URL: str = "https://api.telegram.org"` — Requires `https://` without userinfo, query, or fragment (`http://` loopback allowed ONLY in `Environment.TEST`).
- `XUNA_TELEGRAM_POLLING_ENABLED: bool = False` — Opt-in `getUpdates` background poller when token is configured.
- `XUNA_TELEGRAM_POLL_TIMEOUT_S: float = 25.0` — `(0, 60.0]`.
- `XUNA_TELEGRAM_REQUEST_TIMEOUT_S: float = 15.0` — `(0, 30.0]`.
- `XUNA_CHANNEL_OTP_TTL_SECONDS: int = 300` — `[60, 300]`.

### 3.2 PostgreSQL Schema (Migration `0033`)
1. **`channel_bindings`**: `binding_id` (PK), `owner_id` (FK `owners.owner_id` CASCADE), `pet_id` (nullable FK `pets.pet_id` SET NULL), `channel_type` (`^[a-z][a-z0-9_]{1,23}$`), `status` (`pending_otp | active | revoked | expired`), `otp_hash` (64-char SHA-256 hex), `otp_expires_at`, `external_chat_id`, `external_user_id`, `external_label`, `digest_enabled`, `last_inbound_at`, `created_at`, `updated_at`, `verified_at`, `revoked_at`, with partial unique indexes `uq_channel_bindings_active_external` and `uq_channel_bindings_pending_otp_hash`.
2. **`channel_deliveries`**: `delivery_id` (PK), `owner_id`, `binding_id`, `channel_type`, `delivery_kind` (`morning_digest | watch_alert | r3_notice | turn_reply`), `dedupe_key` (`UniqueConstraint(binding_id, dedupe_key)`), `external_message_id`, `status` (`pending | sent | skipped_disabled | failed`), `attempt_count` (`>= 1`), `error_code`, `created_at`, `sent_at`.
3. **`channel_inbound_dedup`**: `dedup_id` (PK), `channel_type`, `dedupe_key` (`UniqueConstraint(channel_type, dedupe_key)`), `created_at`.
4. **`channel_pending_actions`**: `approval_id` (PK), `owner_id`, `binding_id`, `pet_id`, `host_id`, `tool_name`, `args_json`, `args_sha256` (64 chars), `risk_tier` (`R2 | R3`), `status` (`pending | executing | executed | rejected | expired | failed`), `expires_at` (`created_at + 900s`), `created_at`, `resolved_at`.

### 3.3 `S15` Channel Risk Ceiling & Parked Approval Flow
1. `ActionContext` adds `channel_origin: str | None = None` and `verified_channel_approval_id: str | None = None`.
2. When `ctx.channel_origin is not None`:
   - `unattended_guard.evaluate_gate_exemptions` exempts ONLY `R1` and `R2 DraftWorkspace` (`draft.create`, `draft.manifest`, `draft.discard`, `fs.*` with `draftId`).
   - `HostCallPipeline` skips `_reuse_cu(...)` so CU scopes never bypass the approval gate.
   - `HostCallApprovalGate` skips standing approvals and `15m` scopes, and parks unverified `R2+`/`R3` calls immediately via `park_unattended_checkpoint(..., expires_at=now + 900s)`.
   - `CrossHostPipelineApproval.request_mission_approval` rejects fail-closed without blocking or autopilot exemption.
   - `channel_turn_router.py` excludes `MESH_PIPELINE_FUNCTION_NAMES`, `schedule__propose`, `board.media_key`, `workflow.template`, and `autonomous_job` from tool schemas and runner execution.
3. **Resume after Hardware/App Approval:** Mobile hydrates `GET /v1/channels/pending-approvals`, signs via ECDSA P-256 on Mobile (`POST /v1/actions/approvals/{approval_id}`) or `GPIO0` for `R2`, then triggers `POST /v1/channels/pending-approvals/{approval_id}/execute`. `HostCallApprovalGate` re-verifies `ApprovalRequest` in PostgreSQL (`owner_id`, `APPROVED`, unexpired, `tool`, `host_id`, `args_sha256`, `risk`) before single-use execution.

### 3.4 HTTP & Webhook Surface (`/v1/channels`)
- `POST /v1/channels/pairing-otp` (`201`, `CurrentOwner`, `Idempotency-Key`)
- `GET /v1/channels/bindings` (`200`, `CurrentOwner`)
- `PATCH /v1/channels/bindings/{binding_id}` (`200`, `CurrentOwner`, `Idempotency-Key`, `404` cross-owner)
- `DELETE /v1/channels/bindings/{binding_id}` (`204`, `CurrentOwner`, `404` cross-owner)
- `GET /v1/channels/pending-approvals` (`200`, `CurrentOwner`)
- `POST /v1/channels/pending-approvals/{approval_id}/execute` (`200`, `CurrentOwner`, `Idempotency-Key`)
- `POST /v1/channels/webhooks/{channel_type}` (`200`, secret header check, `<= 1 MiB` streaming body limit, DB session released before `process_channel_inbound`)

---

## 4. Consequences

- **Hardware-Only `R3` Integrity:** External messaging gateways become useful remote interfaces for queries, voice/doc analysis, `DraftWorkspace` preparation, and `Morning Digest` without ever delegating `R3` signing authority to third-party chat servers.
- **Extensible Neutral Core:** Adding future gateways requires only a new `infrastructure/*_adapter.py` implementing `ChannelAdapter`, leaving domain, application, actions, and mobile UI untouched.
- **Strict Resource Discipline:** Short-lived DB sessions are released before `httpx` and LLM/ASR calls, and inbound/outbound operations are idempotently deduplicated in PostgreSQL.
