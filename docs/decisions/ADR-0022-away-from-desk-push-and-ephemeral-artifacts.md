# ADR-0022 — Away-from-Desk Loop: Remote Chat, Opt-In Local History, Content-Free Push & Ephemeral Artifact Transfer

Date: 2026-11-27. **Status: Approved (owner-approved 2026-11-27: D1, D3, D6, D9 in `docs/roadmap/XUNA_WAVE5_UTILITY_PLAN_2026-11-27.md`).** Extends [ADR-0012](ADR-0012-host-actions.md), [ADR-0013](ADR-0013-host-identity-and-sessions.md), [ADR-0018](ADR-0018-power-user-shell-and-direct-fs.md) and [ADR-0020](ADR-0020-pet-cryptographic-cosigning-and-signed-estop.md).

## Context

- XUNA's Wave 3–4 and F3/P4 execution stack supports host actions, `DraftWorkspace`, `FsUndoJournal`, pet P-256 co-signing, and declarative capabilities, but four practical gaps prevent reliable everyday use when the owner leaves their desk (`docs/roadmap/XUNA_WAVE5_UTILITY_PLAN_2026-11-27.md` §2 Phase W5-1):
  1. Mobile conversation gating previously coupled cloud chat turns and remote PC host actions to active BLE `device.connected`, blocking remote chat whenever the physical board is out of BLE range.
  2. Mobile held conversation messages only in volatile controller memory (`mobile/AGENTS.md` §4.4), losing chat context across app restarts even when the owner wanted an on-device transcript.
  3. Long-running jobs (`WakeInbox`) and `AWAITING_R3_CHECKPOINT` approvals lacked push notifications, forcing the owner to keep the app open to notice completed work or pending `R3` signatures (`Rule S1`).
  4. Generated files on the desktop host could not be transferred to the owner's phone safely without stuffing large binaries into XTP JSON-RPC frames (`512 KiB` frame cap) or creating permanent cloud storage (`Rule S2`, `D6`).
- All contracts in this ADR enforce Honest-Code Rules `H1` (real side effects / fail closed) and `H6` (docs/copy match implemented behaviour), Security Rules `S1`–`S2`, and `T2` serial Contract Lock before parallel implementation.

## Decision (Owner-Approved 2026-11-27: D1, D3, D6, D9)

### 1. Remote Chat BLE Decoupling (`H1`, `H6`)

- **Pet identity fallback:** Mobile resolves `boundPet` via `_device.identity.value?.petId` when BLE has an active device identity, and falls back to the signed-in owner's active/remembered `petId` in `_cloudAccount.cloudPets` when `device.identity` is null.
- **BLE-independent cloud turns:** `cloudChatReady` requires an active signed-in session, `boundPet != null`, and `ConsentClass.CONVERSATION_TEXT` (`U3`), independent of BLE `device.connected`.
- **Fail-closed board gate (`H1`, `H6`):** Board-exclusive intents (`play`, `quiet`, `statePreference`, `askWhy`, `poke`, and `board.*`) remain strictly gated on `device.connected` and fail closed with `board_offline` when the board is disconnected; mobile never fakes board state or board actuation.

### 2. Opt-In Local Chat History (`D1`)

- **Intentional exception (`mobile/AGENTS.md` §4.4):** On-device chat persistence is allowed strictly as an **opt-in** local preference (`optIn = false` by default).
- **Bounded local storage:** Stored exclusively in `AppHive` box `chat_history_v1`, capped at **100 messages** (FIFO eviction above 100), with a 1-tap clear action protected by `nav.showConfirmDialog`.
- **Zero cloud leakage (`U0`):** Local chat history never syncs to or uploads to the backend when `U3` is off or under `U0`.

### 3. Content-Free Push Notifications (`S1`, `D3`)

- **Token registration (`POST /v1/push/tokens`):** Requires Firebase Auth + `Idempotency-Key` and request JSON `{schemaVersion: 1, platform: "ios" | "android", deviceId, fcmToken, deviceLabel?}`. Returns `200` / `201` with `{tokenId, platform, deviceId, deviceLabel, updatedAt}` (`updatedAt` formatted as ISO-8601 UTC `Z`).
- **Token revocation (`DELETE /v1/push/tokens`):** Owner-scoped revocation with no JSON body on `DELETE`:
  - `DELETE /v1/push/tokens/{tokenId}` -> `204 No Content` (`404 not_found` if missing or owned by another owner).
  - `DELETE /v1/push/tokens?deviceId=<deviceId>` -> `204 No Content` (query parameter only; if `deviceId` is omitted, revokes all active push tokens for `owner_id`).
- **Confidential token storage:** Tokens are persisted in `push_device_tokens` with SHA-256 `token_hash` (for lookup/uniqueness) and encrypted `token_ciphertext_or_ref`, scoped to `(owner_id, device_id)`, never logged, and revoked immediately on sign-out or invalid-token relay feedback.
- **FCM HTTP v1 without new Python SDKs:** Backend dispatches FCM HTTP v1 requests using existing `httpx` and `cryptography` (service-account JWT signing), triggered by `WakeInboxService.emit_item` and `AWAITING_R3_CHECKPOINT` transitions.
- **Strict opaque allowlist & stringification (`S1`):** In FCM HTTP v1 `message.data`, every entry MUST be stringified (`map<string, string>`). Allowed keys are strictly:
  - `type`: `"r3_approval_pending"` | `"wake_inbox_item"` (required)
  - `eventId`: UUID string (required)
  - `petId`: UUID string (optional)
  - `hostAlias`: short non-path alias string (optional)
  - `riskTier`: `"R3"` (optional)
  - `expiresAt`: RFC3339 UTC string `YYYY-MM-DDTHH:MM:SSZ` (optional)
  - `categoryKey`: `"approval_required"` | `"job_needs_decision"` | `"job_completed"` | `"job_failed"` (optional)
  Filenames, file paths, command strings, diff previews, chat text, URLs, transcripts, and secrets are strictly forbidden in push payloads. Mobile fetches full details solely over authenticated HTTPS after app open/unlock and deep-links to the `R3` approval sheet or `WakeInbox`.

### 4. Ephemeral Artifact Transfer (`S2`, `D6`, `fs.export_artifact`)

- **XTP v1 tool slot:** Desktop exposes `fs.export_artifact` (`ToolFamily.files`, `R2`, `observes: false`, `reversible: true`; `XUNA_XTP_V1_CONTRACT.md` §8 rule 9). JSON-RPC frames carry only metadata and never embed raw binary file bytes.
- **Host Hard-Deny & size enforcement (`S2`):** Before opening or reading 1 byte, Desktop resolves symlinks (`realPath`) and runs `FsPathGuard` + Hard-Deny secret refusal (`.env*`, `*.pem`, `*.key`, `~/.ssh/*`, keychains, credential stores). Desktop enforces `1 <= sizeBytes <= min(maxBytes ?? 20_971_520, 20_971_520)` (`20 MiB`):
  - `0`-byte regular files fail closed **before** signing or uploading with `xuna/status: "invalid_args"`, `xuna/errorCode: "artifact_empty"` (never `artifact_too_large`).
  - Files exceeding `min(maxBytes ?? 20_971_520, 20_971_520)` fail closed **before** reading/signing/uploading with `artifact_too_large`.
  - Desktop computes SHA-256 and logs zero file paths or file contents (`desktop/AGENTS.md` §3.6).
- **Host-signed one-time upload ticket (`POST /v1/artifacts/tickets`):**
  - Request JSON keys:
    - `schemaVersion`: `1` (integer)
    - `hostId`: UUID string
    - `fileName`: `1..255` char sanitized basename (no path separators, `..`, control chars, or reserved OS filenames)
    - `mimeType`: `1..128` char MIME type string
    - `sizeBytes`: integer `1..20971520`
    - `sha256`: 64 lowercase hex string (`^[0-9a-f]{64}$`)
    - `timestamp`: strict RFC3339 UTC string matching `^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$`
    - `signature`: standard `base64` encoding (matching `XTP §4.1.3`) of the 64-byte raw ECDSA P-256 `r || s` signature
  - Canonical signing preimage (signed with `XunaHostChannel.keySign`, verified on backend against `host.public_key`):
    `b"xuna.artifact.ticket.v1\x00" || hostId_16B (UUID.bytes) || sha256_32B (bytes.fromhex(sha256)) || sizeBytes_u64_be (8B unsigned big-endian) || timestamp.encode("utf-8")`
    Backend MUST verify the signature against the request's verbatim `timestamp` string (NOT a re-serialized `datetime`).
  - Clock-skew & replay guard: Backend requires `timestamp` within `±300` seconds of UTC `now` and rejects replayed `(host_id, signature_sha256)` within the skew window (`403` on signature/skew failure, `409` on replay).
  - Response `201`: `{artifactId, uploadUrl: "/v1/artifacts/{artifactId}/upload", uploadToken, expiresAt}` with `TTL <= 15 minutes` (`900 s`) and `expiresAt` in RFC3339 UTC `Z`. `uploadUrl` is a relative path resolved by Desktop against the HTTP base derived from `wsUri`.
- **Single-use ephemeral relay (`D6`, `S2`):**
  - `PUT /v1/artifacts/{id}/upload`: Requires `Authorization: Bearer <uploadToken>` and `Content-Type: application/octet-stream`, enforces exact `sizeBytes` and `sha256`, transitions ticket state `awaiting_upload` -> `ready`, invalidates `uploadToken`, and returns `200 {artifactId, state: "ready", sha256, sizeBytes}`. Error status/codes (RFC 9457 `problem+json` `code`): `401` / `403` (`artifact_upload_unauthorized`), `410` (`artifact_expired`), `413` (`artifact_too_large`), `422` (`artifact_integrity_mismatch`, partial blob deleted immediately).
  - `GET /v1/artifacts/{id}/download`: Requires owner Firebase Auth Bearer, verifies `owner_id`, `state == "ready"`, and `now < expires_at`, streams bytes with `X-Artifact-Sha256` and a sanitized `Content-Disposition` filename, and **immediately deletes the ephemeral blob** and sets `state = "consumed"`. Error status/codes: `404` (`artifact_not_found`), `410` (`artifact_consumed` or `artifact_expired`). An expiry and startup sweep deletes any expired unconsumed blobs.
- **Mobile sandbox verification (`S2`):** Mobile downloads authenticated artifact bytes strictly into an app-private temp directory under a sanitized basename (stripping path separators, `..`, control characters, and reserved OS filenames) and verifies `sha256` matches the ticket metadata before handing off to `share_plus`.

### 5. Database Schema & Pinned Dependencies (`D3`)

- **Migration `0025`:** `backend/migrations/versions/0025_push_tokens_and_artifact_tickets.py` (`revision = "0025"`, `down_revision = "0024"`) creates `push_device_tokens` and `ephemeral_artifact_tickets` with full indexes and reversible `downgrade()`.
- **Mobile dependency pins (`D3`):** `mobile/pubspec.yaml` adds exact versions (no `^`) compatible with Flutter `3.47.9`, `firebase_core: 3.13.0`, `firebase_auth: 5.5.2`, and `intl: 0.20.3`:
  - `firebase_messaging: 15.2.5`
  - `flutter_local_notifications: 19.5.0`
  - `share_plus: 12.0.2`

## Honest Limitations (Rule H6 / H8)

1. Real iOS APNs / Android FCM push delivery, lock-screen deep-linking, OS Share Sheet handoff, and live cross-host desktop-to-phone artifact transfer require physical devices and cannot be claimed from host unit/contract tests (`H8`).
2. `flutter_local_notifications: 19.5.0` enables `coreLibraryDesugaringEnabled` in its Android plugin Gradle script; Android APK build verification of `mobile/android/app/build.gradle` desugaring configuration remains deferred to M3/M5 (`H8`).
3. Stage 0 locks contracts, migration `0025`, and dependency pins only; runtime modules (`notifications`, `artifacts`, desktop exporter, mobile coordinators) are implemented in M1–M3 and wired in M5.

## Consequences

- `docs/architecture/XUNA_XTP_V1_CONTRACT.md` §8 rule 9 and byte-identical `exec_fs_frames.json` in `backend/tests/fixtures/xtp/` and `desktop/packages/xuna_xtp/test/fixtures/xtp/` (`diff -r` exit `0`) add `toolsListFsArtifactResponse`, `toolsCallFsExportArtifactRequest`, and `toolsCallFsExportArtifactResponse` while leaving `toolsListExecFsResponse` untouched at the 9 Wave 3 tools.
- `backend/pyproject.toml` requires zero new dependencies; `firmware/` has zero changes.
