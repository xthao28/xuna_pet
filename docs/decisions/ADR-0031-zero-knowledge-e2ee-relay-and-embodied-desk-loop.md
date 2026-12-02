# ADR-0031 — Zero-Knowledge E2EE Bidirectional Relay & Embodied Desk Loop (`W6-5`)

Date: 2026-12-01. **Status: Approved (owner-approved 2026-12-01: `W6-D4`, `W6-D6`, `S8–S10` in [Wave 6 Plan](../roadmap/XUNA_WAVE6_UPGRADE_PLAN_2026-12-01.md)); Stage 0 Contract Lock (2026-12-01).** Extends [ADR-0019](ADR-0019-draft-workspace-and-effect-bound-approval.md), [ADR-0022](ADR-0022-away-from-desk-push-and-ephemeral-artifacts.md), and [ADR-0027](ADR-0027-hardware-safety-gate-v2-and-deep-web-research.md).

## Context

- Phase W5-1 ([ADR-0022](ADR-0022-away-from-desk-push-and-ephemeral-artifacts.md)) introduced ephemeral `PC -> Phone` artifact transfer (`fs.export_artifact`, `<= 20 MiB`, `TTL <= 15m`, `S2`) encrypted only at rest on the backend (`LocalEncryptedEphemeralBlobStore`), meaning the backend briefly observed plaintext bytes during stream ingestion and download.
- Five remaining capability, privacy, and embodied-UX gaps close Wave 6 (`W6-5`):
  1. **Zero-Knowledge Bidirectional E2EE (`S8`, `W6-D6`):** Neither `PC -> Phone` nor `Phone -> PC` should expose plaintext file bytes or decryption keys to the backend relay (`ecdh_p256_aes256gcm_v1`), while existing hardware ECDSA P-256 keys (`Windows CNG export_policy=0`, `macOS Keychain`, `Android KeyStore PURPOSE_SIGN`, `iOS Secure Enclave Signing.PrivateKey`) are non-exportable signing-only keys that cannot perform raw ECDH scalar agreement.
  2. **Reverse Transfer Guardrail (`fs.import_artifact`, `Phone -> PC`, `S8`):** Pushing a file/minutes/report from Phone to PC must consume `0` LLM tokens, enforce `FsPathGuard` + Hard-Deny secret refusal BEFORE decrypting or writing any byte, and stage exclusively into an isolated `DraftWorkspace` awaiting explicit approval (`never` overwriting live workspace or OS files directly).
  3. **Mobile Quick Preview & Local Chat Search (`D1`, `S2`):** Mobile currently deletes downloaded artifact temp files immediately after `SharePlus`, losing single-use downloads if the user backs out of Share Sheet; Mobile also lacks local-only search, pinning, and Markdown export over `chat_history_v1` (`D1`, `U0`).
  4. **Honest Evolution / Experience Journal Hooks (`D6`, `H2`, `U2`):** Backend needs event hooks that record Evolution Journal entries strictly from owner-confirmed real events with zero fabricated XP or level bars.
  5. **Embodied Desk Ambient Loop (`W6-D4`, `S10`):** Desktop needs a fail-graceful USB-Serial bridge (`DeskAmbientBridge`) driving a RAM-only `AmbientOverlay` (`REC`, `!`, badge) on the ESP32-S3 LCD with `0` Flash/NVS writes and automatic clear after `30 s` heartbeat loss or USB disconnect.
- All contracts in this ADR enforce [Honest-Code Rules `H1–H10`](../architecture/XUNA_HONEST_CODE_RULES.md), [Code Standards](../architecture/XUNA_CODE_STANDARDS.md) (`<= 450/250/350/75/12`, `+0` baseline growth), and [Security & Teamwork Rules `S1–S12`, `T1–T6`](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md).

---

## Decision (`W6-5`, `W6-D4`, `W6-D6`, `S2`, `S8`, `S10`, `D1`, `D6`)

### 0. Zero-Diff, Dependency & Code Budget Invariants

- **Zero new dependencies across all 5 repositories:**
  - `backend/pyproject.toml` (`cryptography==44.0.0` already pinned): **`0` diff**.
  - `desktop/pubspec.yaml`, `desktop/pubspec.lock`, `desktop/packages/xuna_xtp/pubspec.yaml`, `desktop/packages/xuna_xtp/pubspec.lock` (`crypto: 3.0.7` runtime, `pointycastle: ^3.9.1` dev-only in `xuna_xtp`): **`0` diff**.
  - `mobile/pubspec.yaml`, `mobile/pubspec.lock` (`crypto: 3.0.7` already pinned): **`0` diff**.
  - `firmware/platformio.ini` `lib_deps`: **`0` diff**.
- **Protected backend files:** `backend/src/xuna_backend/modules/actions/application/workflows.py` and `backend/src/xuna_backend/modules/actions/application/orchestrator.py` remain **`0` diff**; `main.py::create_app` (`92` LOC) keeps `+0` growth.
- **Strict `+0` baseline growth across all 5 `code_budget_baseline.json` files:**
  - `xuna_xtp/lib/src/crypto.dart` (`540` LOC) and `xuna_xtp/lib/src/policy/exec_fs_validators.dart` (`486` LOC) keep `+0` growth; `fs.import_artifact` uses dedicated sibling files (`fs_import_artifact_catalog.dart`, `fs_import_artifact_validator.dart`) routed from `tool_arg_validators.dart`.
  - `desktop/lib/features/exec/draft_workspace_manager.dart` (`993` LOC), `desktop/lib/features/tools/host_tool_dispatcher.dart` (`1404` cap), `mobile/lib/features/home/presentation/binding/home_binding.dart` (`414` cap), and `firmware/src/DisplayManager.cpp::DisplayManager::update` (`80` cap) keep `+0` growth.
  - All new source files `<= 450` LOC (Flutter UI `<= 250` LOC), classes `<= 350` LOC, functions `<= 75` LOC, McCabe CC `<= 12`.

---

### 1. Cryptographic Specification: `ecdh_p256_aes256gcm_v1` (`S8`, Zero New Deps)

#### 1.1 Key-Exchange Architecture (Non-Exportable ECDSA Hardware Keys)

Hardware/OS identity keys (`HostId` in Windows CNG `export_policy = 0` / macOS Keychain; `Phone` in Android KeyStore `PURPOSE_SIGN` / iOS Secure Enclave `Signing.PrivateKey`) are **non-exportable ECDSA signing keys** and MUST NOT be exported or abused for raw ECDH agreement. Instead:

1. **Session/Ephemeral ECDH P-256 Recipient Keypairs (RAM-only):**
   - Each Desktop Host Agent and Mobile client holds a RAM-only **ECDH P-256** recipient keypair `(d_recv, Q_recv)` generated via CSPRNG on session connect (or per-transfer). Private scalars `d_recv` never touch disk, NVS, or backend storage.
   - **Authenticated Key Distribution (Anti-MITM against Relay):**
     - **Desktop `Q_host_ecdh` (`Phone -> PC`):** Desktop signs `b"xuna.e2ee.key.v1\x00" || 0x01 || hostId_16B || Q_host_ecdh_65B || timestamp_utf8` using its hardware ECDSA `HostId` key (`XunaHostChannel.keySign`) and publishes `(hostId, publicKeyB64, timestamp, signature)` to the backend (`PUT /v1/artifacts/e2ee/host-key`). Mobile fetches it via `GET /v1/artifacts/e2ee/host-key/{hostId}` and verifies the ECDSA signature against the pinned `host.publicKey` (`Host` entity) BEFORE encrypting any byte.
     - **Mobile `Q_phone_ecdh` (`PC -> Phone`):** Mobile publishes `(publicKeyB64, timestamp, signature?)` over authenticated Firebase HTTPS (`PUT /v1/artifacts/e2ee/recipient-key`, signing `b"xuna.e2ee.key.v1\x00" || 0x02 || ownerId_16B || Q_phone_ecdh_65B || timestamp_utf8` when a phone ECDSA key is enrolled). Desktop fetches `Q_phone_ecdh` via `GET /v1/artifacts/e2ee/recipient-key` (and verifies against `pinnedPhonePublicKeys` when signature is present).
     - When no recipient E2EE key is registered on `pc_to_phone`, `fs.export_artifact` preserves W5-1 legacy transfer compatibility (`e2ee_alg = NULL`); when `e2ee_alg = "ecdh_p256_aes256gcm_v1"` is active, E2EE is strictly enforced end-to-end (`S8`). `phone_to_pc` (`fs.import_artifact`) ALWAYS requires `e2ee_alg = "ecdh_p256_aes256gcm_v1"`.

#### 1.2 Exact Wire Primitives & Key Derivation

| Parameter | Normative Specification |
|---|---|
| **Algorithm ID** | `"ecdh_p256_aes256gcm_v1"` |
| **Elliptic Curve** | NIST P-256 (`secp256r1` / `prime256v1`) |
| **Point Encoding (`ephemeralPubKeyB64`, `recipientPubKeyB64`)** | **65-byte uncompressed SEC1** (`0x04 \|\| X(32B big-endian) \|\| Y(32B big-endian)`) encoded with **standard RFC 4648 base64** (`88` chars with `=` padding). Reject off-curve points, infinity, wrong length, or non-`0x04` prefix. |
| **Ephemeral Sender Keypair** | Fresh CSPRNG P-256 scalar `d_eph` in `[1, n-1]` per artifact transfer; `Q_eph = d_eph * G` transmitted in `ephemeralPubKeyB64`. |
| **Shared Secret `Z`** | `Z = ECDH(d_eph, Q_recv)` = **32-byte big-endian X-coordinate** of `d_eph * Q_recv` (recipient computes identically `ECDH(d_recv, Q_eph)`). Reject point at infinity or all-zero `Z`. |
| **HKDF-SHA256 `salt`** | `SHA-256(utf8(artifactId))` (`32` bytes), where `artifactId` is canonical lowercase UUID (`xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx`). |
| **HKDF-SHA256 `info`** | `b"xuna.artifact.e2ee.v1\x00" + utf8(direction)`, where `direction` is `"pc_to_phone"` or `"phone_to_pc"`. |
| **Content Encryption Key (`cek`)** | `HKDF-SHA256(ikm=Z, salt=salt, info=info, length=32)` (`32` bytes / 256-bit AES key). |
| **Cipher & Nonce** | **AES-256-GCM** with `12`-byte CSPRNG `iv` (`ivB64`: standard RFC 4648 base64, `16` chars). |
| **AAD (`aad_utf8`)** | `utf8("xuna.artifact.e2ee.v1|" + artifactId + "|" + direction + "|" + fileName + "|" + mimeType)` where `fileName` is the sanitized basename and `mimeType` is lowercase validated `type/subtype`. |
| **Ciphertext Payload** | `ciphertext_with_tag = ciphertext || tag_16B` (`len(plaintext) + 16` bytes, <= `20_971_520` bytes on wire). |
| **Integrity Digest (`ciphertext_sha256`)** | `lowercase_hex(SHA-256(ciphertext_with_tag))` (`64` lowercase hex chars). Verified by backend on `PUT /upload` and by receiver BEFORE decryption. |

#### 1.3 Verified Cross-Repo Test Vectors (Computed & Verified with `cryptography==44.0.0`)

Desktop (`e2ee_box.dart`), Mobile (`e2ee_artifact_cipher.dart`), and Backend (`e2ee_envelope.py`) tests MUST assert exact byte-for-byte parity against both vectors below:

##### Vector A — `phone_to_pc` (`fs.import_artifact`)
- `artifactId`: `"b7e2f4a1-8c3d-4e9b-a123-456789abcdef"`
- `direction`: `"phone_to_pc"`
- `fileName`: `"meeting_notes.md"` · `mimeType`: `"text/markdown"`
- `d_sender_hex`: `"c9afa9d845ba75166b5c215767b1d6934e50c3db36e89b127b8a622b120f6721"`
- `q_sender_b64`: `"BGD+1LolWp0xyWHrdMY1bWjASbiSO2H6bOZpYi5g8p+2eQP+EAi4vJmkGunpVii8ZPLxsgwtfp9Rd6PClNRGIpk="`
- `d_recipient_hex`: `"df1dba3b7e9f94cda2c49843589ed15ed55fbbdada5d5c4f3a8b8c8060214719"`
- `q_recipient_b64`: `"BKr+HhsNxIIAfBt/g2F1/AkDjInvyPrDEdAXlguKKPA3JWprJbihEDhWHMiHpCsq3BYBXY36iATqeRFFANwsDz4="`
- `shared_secret_hex`: `"17611abf48b8883d35922fb800bcc34f5c7533f7ad015c1d2931383afaab9ca1"`
- `salt_hex`: `"5fc2fa915cfdf668125bc757fc8a10217ac40faf316778156626436f4481721e"`
- `info_hex`: `"78756e612e61727469666163742e653265652e76310070686f6e655f746f5f7063"`
- `aad_utf8`: `"xuna.artifact.e2ee.v1|b7e2f4a1-8c3d-4e9b-a123-456789abcdef|phone_to_pc|meeting_notes.md|text/markdown"`
- `cek_hex`: `"9e57e7c2222445d37bd025a8487c45f8c81adb2195abe41c61c89ace94745312"`
- `iv_b64`: `"AAECAwQFBgcICQoL"` (`12` bytes: `000102030405060708090a0b`)
- `plaintext_utf8`: `"# XUNA W6-5 E2EE Test\nXin chao from Phone!\n"` (`43` bytes, hex `232058554e412057362d35204532454520546573740a58696e206368616f2066726f6d2050686f6e65210a`)
- `ciphertext_with_tag_b64`: `"W9swisX+ovqof9NYTYL8X137JmJyu0UceS8Qcw4Io/G7/R1YcfMWXqLK9zdNTC/1DlhP1NlE3c4UKa8="` (`59` bytes)
- `ciphertext_sha256_hex`: `"928bbb08a582ec6d16234c300fd37270387ddd70e21cbf7bd1cdff978eda2084"`

##### Vector B — `pc_to_phone` (`fs.export_artifact`)
- `artifactId`: `"a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d"`
- `direction`: `"pc_to_phone"`
- `fileName`: `"report.pdf"` · `mimeType`: `"application/pdf"`
- `d_sender_hex`: `"df1dba3b7e9f94cda2c49843589ed15ed55fbbdada5d5c4f3a8b8c8060214719"`
- `q_sender_b64`: `"BKr+HhsNxIIAfBt/g2F1/AkDjInvyPrDEdAXlguKKPA3JWprJbihEDhWHMiHpCsq3BYBXY36iATqeRFFANwsDz4="`
- `d_recipient_hex`: `"c9afa9d845ba75166b5c215767b1d6934e50c3db36e89b127b8a622b120f6721"`
- `q_recipient_b64`: `"BGD+1LolWp0xyWHrdMY1bWjASbiSO2H6bOZpYi5g8p+2eQP+EAi4vJmkGunpVii8ZPLxsgwtfp9Rd6PClNRGIpk="`
- `shared_secret_hex`: `"17611abf48b8883d35922fb800bcc34f5c7533f7ad015c1d2931383afaab9ca1"`
- `salt_hex`: `"53cc8fd729d533ec200a36ab6c273ace47fca1a7967bbec8fdb349115f19e83b"`
- `info_hex`: `"78756e612e61727469666163742e653265652e76310070635f746f5f70686f6e65"`
- `aad_utf8`: `"xuna.artifact.e2ee.v1|a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c5d|pc_to_phone|report.pdf|application/pdf"`
- `cek_hex`: `"5912b1ea238d88065d6228915b99f41d6b4a4787a8873a922bbd249ba485d4d0"`
- `iv_b64`: `"EBESExQVFhcYGRob"` (`12` bytes: `101112131415161718191a1b`)
- `plaintext_utf8`: `"%PDF-1.4\n%XUNA-E2EE\n"` (`20` bytes, hex `255044462d312e340a2558554e412d453245450a`)
- `ciphertext_with_tag_b64`: `"5MnoBUo/YArxRhCBuYE7QLjyFhCkB6UWrMlUwh6kILmlQlM1"` (`36` bytes)
- `ciphertext_sha256_hex`: `"bf46da6d170db38fdf25e2cc83d39ca418f8333d0d54a85311f12a61acc77196"`

---

### 2. Database Migration & Backend Contracts (`0030_artifact_e2ee_envelope.py`, `S8`, `H2`)

#### 2.1 Alembic Migration `0030` (`backend/migrations/versions/0030_artifact_e2ee_envelope.py`)
- **Linear single head:** `revision = "0030"`, `down_revision = "0029"`.
- **Table `ephemeral_artifact_tickets` alterations:**
  - `direction`: `String(24)`, `nullable=False`, `server_default="pc_to_phone"`, check `ck_ephemeral_artifact_tickets_direction`: `direction IN ('pc_to_phone', 'phone_to_pc')`.
  - `e2ee_alg`: `String(40)`, `nullable=True`, check `ck_ephemeral_artifact_tickets_e2ee_alg`: `e2ee_alg IS NULL OR e2ee_alg = 'ecdh_p256_aes256gcm_v1'`.
  - `ephemeral_pub_key_b64`: `Text()`, `nullable=True`.
  - `iv_b64`: `String(32)`, `nullable=True`.
  - `ciphertext_sha256`: `String(64)`, `nullable=True`.
- **Reversible `downgrade()`:** Drops `ck_ephemeral_artifact_tickets_e2ee_alg`, `ck_ephemeral_artifact_tickets_direction`, and the 5 columns cleanly back to `0029`.
- **Zero-Knowledge invariant (`S8`):** When `e2ee_alg == "ecdh_p256_aes256gcm_v1"`, `sha256` stores `ciphertext_sha256` (so the backend never learns even a plaintext hash), `e2ee_envelope.py` validates `ephemeral_pub_key_b64`, `iv_b64`, `ciphertext_sha256`, `size_bytes <= 20_971_520`, and `TTL <= 900 s`, and `LocalEncryptedEphemeralBlobStore` stores strictly opaque ciphertext deleted on first confirmed download, expiry, or startup sweep.

#### 2.2 Bidirectional Relay Endpoints (`modules/artifacts/`)
- **Existing `PC -> Phone` (`POST /v1/artifacts/tickets`, `PUT /v1/artifacts/{id}/upload`, `GET /v1/artifacts/{id}/download`):**
  - `CreateArtifactTicketRequest` accepts optional E2EE envelope fields (`direction: "pc_to_phone"`, `e2eeAlg`, `ephemeralPubKeyB64`, `ivB64`, `ciphertextSha256`); omitting them preserves W5-1 compatibility.
  - `GET /v1/artifacts/{id}/download` returns E2EE headers (`X-Artifact-E2ee-Alg`, `X-Artifact-Ephemeral-Pubkey`, `X-Artifact-Iv`, `X-Artifact-Direction`) when present alongside `X-Artifact-Sha256` and `Content-Disposition`.
- **New `Phone -> PC` (`import_ticket_use_case.py`):**
  - `PUT /v1/artifacts/e2ee/host-key` (Host ECDSA P-256 signed) & `GET /v1/artifacts/e2ee/host-key/{host_id}` (owner Firebase Auth).
  - `PUT /v1/artifacts/e2ee/recipient-key` (owner Firebase Auth) & `GET /v1/artifacts/e2ee/recipient-key` (Host or owner).
  - `POST /v1/artifacts/import-tickets` (owner Firebase Auth + `Idempotency-Key`, verifies `hostId` belongs to `owner_id` and is `active`, requires `e2eeAlg == "ecdh_p256_aes256gcm_v1"`, `TTL <= 900 s`, `sizeBytes <= 20_971_520`): mints `direction = "phone_to_pc"` ticket `{artifactId, uploadUrl, uploadToken, expiresAt}`.
  - Mobile uploads ciphertext once via `PUT /v1/artifacts/{artifactId}/upload` (`Bearer <uploadToken>`).
  - `POST /v1/artifacts/{artifactId}/dispatch-import` (owner Firebase Auth, **`0` LLM tokens**): sends `tools/call` `fs.import_artifact` directly to the online target Desktop host (`HostToolDispatcher` serial lane) with `{artifactId, path, e2eeAlg, ephemeralPubKeyB64, ivB64, ciphertextSha256, fileName, maxBytes?, draftId?}`.
  - `POST /v1/artifacts/{artifactId}/host-download` (Host ECDSA P-256 signed over `b"xuna.artifact.download.v1\x00" || hostId_16B || artifactId_16B || timestamp_utf8`, `±300 s` skew, replay guard, verifies `ticket.host_id == host.host_id` and `ticket.direction == "phone_to_pc"`): atomically marks `consumed` and streams ciphertext once, deleting the blob in `finally:`.

#### 2.3 Evolution / Experience Journal Hooks (`experience_journal_hooks.py`, `D6`, `H2`, `U2`)
- **Pure confirmed-event recording (`0` new DB tables, `0` fake XP, `0` fake levels):**
  - Consumes only real, owner-confirmed events (`D6`: confirmed `MemoryCandidate`, confirmed `TeachKnowledge` / `ProposeKnowledgeCase`, confirmed artifact/workflow milestones) gated by `ConsentClass.EXPERIENCE_EVENTS` (`U2`).
  - Produces bounded `ExperienceJournalEntry` projections aligned with [Digital Life Spec §10.4](../product/XUNA_DIGITAL_LIFE_SPEC.md#104-evolution-journal-format) (`entryId`, `petId`, `kind`, `reasonCodes`, `evidenceEventIds`, `createdAtUtcMs`, `clockQuality`, `contentVersion: 1`).
  - **Strict `H2` ban:** Zero numeric XP points, zero artificial level bars, zero unconfirmed LLM guesses.

---

### 3. XTP Contract & `fs.import_artifact` (`XUNA_XTP_V1_CONTRACT.md` §8 rule 10, `S8`)

- **Tool descriptor (`desktop/packages/xuna_xtp/lib/src/schemas/fs_import_artifact_catalog.dart`):**
  - Name: `fs.import_artifact` · Family: `ToolFamily.files` · Risk: `RiskTier.r2` · `observes: false` · `reversible: true` · **`0` LLM tokens** (never required to pass through LLM).
  - `inputSchema` (`additionalProperties: false`, `SchemaValidator`-compatible literal ints & inline maps):
    - Required: `artifactId` (UUID pattern), `path` (`1..512`, destination path inside a configured workspace root), `e2eeAlg` (`enum: ["ecdh_p256_aes256gcm_v1"]`), `ephemeralPubKeyB64` (`88..96`), `ivB64` (`16..24`), `ciphertextSha256` (`^[0-9a-f]{64}$`).
    - Optional: `fileName` (`1..255`), `maxBytes` (`1..20971520`), `draftId` (`^draft_[a-zA-Z0-9_-]{1,48}$`).
  - `outputSchema` (`additionalProperties: false`, all 7 fields required):
    - `artifactId` (UUID), `draftId` (`^draft_[a-zA-Z0-9_-]{1,48}$`), `stagedRelPath` (`1..260`), `effectSha256` (`^[0-9a-f]{64}$`), `sizeBytes` (`1..20971520`), `plaintextSha256` (`^[0-9a-f]{64}$`), `awaitingApproval` (`boolean`, always `true`).
- **Desktop execution invariants (`fs_import_artifact_validator.dart` & `fs_artifact_importer.dart`):**
  1. **Hard-Deny & `FsPathGuard` BEFORE decrypting or downloading 1 byte (`S2`, `S8`):** Validate schema, normalize `path`, resolve `realPath` (reject dangling symlinks / symlink escapes), enforce `FsPathGuard` + Hard-Deny (`.ssh`, `Keychains`, `.git/config`, `System32\config`, etc.) AND secret filenames (`.env*`, `*.pem`, `*.key`, `id_rsa*`, `.npmrc`, etc., on both `path` and `fileName`) -> `denied` (`fs_path_forbidden` / `fs_secret_file_forbidden`), AND require `path` inside configured `shellControl.workspaceRoots` -> `denied` (`fs_outside_workspace`).
  2. **Ciphertext verification before decryption:** Download ciphertext via `POST /v1/artifacts/{id}/host-download`, enforce `1 <= ciphertext.length <= min(maxBytes ?? 20_971_520, 20_971_520)`, verify `SHA-256(ciphertext) == ciphertextSha256` BEFORE decrypting.
  3. **AES-256-GCM decryption (`e2ee_box.dart`):** Derive `cek` via ECDH + HKDF-SHA256 using `d_host_ecdh`, `ephemeralPubKeyB64`, `artifactId`, `direction = "phone_to_pc"`, and authenticate `aad`. Tag failure fails closed (`artifact_decrypt_failed`).
  4. **Mandatory `DraftWorkspace` staging (`S8`):** Stage decrypted bytes strictly inside `DraftWorkspace` (`draftId` created or reused), **NEVER** writing directly to live workspace or OS files. Returns `awaitingApproval: true` + `effectSha256` for explicit owner approval (`draft.apply`).
- **Byte-identical fixtures:** Both `backend/tests/fixtures/xtp/exec_fs_frames.json` and `desktop/packages/xuna_xtp/test/fixtures/xtp/exec_fs_frames.json` hold `toolsListFsImportArtifactResponse`, `toolsCallFsImportArtifactRequest`, and `toolsCallFsImportArtifactResponse` with `SHA-256` diff = `0`.

---

### 4. Mobile Contracts (`mobile/lib/features/`, `D1`, `S2`, `S8`)

1. **`e2ee_artifact_cipher.dart`:** Pure-Dart `ecdh_p256_aes256gcm_v1` matching Vector A & Vector B byte-for-byte with `0` new dependencies.
2. **`artifact_preview_sheet.dart` (`<= 250` LOC UI):** In-app Quick Preview (text/Markdown/image) + retained app-private cache handle with sanitized basename (`ArtifactSanitizer.sanitize`, `S2`), capped at **`TTL <= 15 minutes`**, preventing single-use download loss if the Share Sheet is cancelled; sweeps handles on expiry, explicit close, and logout.
3. **`push_file_to_pc_use_case.dart`:** One-tap `Phone -> PC` transfer using `e2ee_artifact_cipher.dart`, `POST /v1/artifacts/import-tickets`, `PUT /upload`, and `POST /dispatch-import` (`0` LLM tokens, always lands in PC `DraftWorkspace`).
4. **`local_chat_search.dart` (`D1`, `U0`):** 100% local search, pin/unpin, and Markdown export over `chat_history_v1` with zero network transmission.

---

### 5. Embodied Desk Loop: `AmbientActivityCue` RAM-Only Frame & `AmbientOverlay` (`W6-D4`, `S10`)

Extends `"XUS1"` (`UsbSignProtocol.h` / `usb_sign_protocol.dart`) without breaking `XUNA_USB_SIGN_V1` or exceeding `sizeof(UsbSignFrameDecoder) + sizeof(UsbSignHandler) <= 4096u`:

- **Frame Header:** Standard `"XUS1"` (`magic[4] = "XUS1"`, `ver = 0x01`, **`msgType = 0x06` (`AmbientCue`)**, `payloadLen = 8` (`0x08, 0x00`), `payload[8]`, `crc16_ccitt_le[2]`). Total wire frame = **`18` bytes**.
- **Binary Payload (`kAmbientCuePayloadSize = 8` bytes):**

| Offset | Size | Field | Allowed Values / Rules |
|---:|---:|---|---|
| `0` | `1` B | `cueType` | `0x00 = Off` (clear immediately), `0x01 = Rec` (`REC` indicator), `0x02 = Alert` (`!` alert badge), `0x03 = Badge` (generic activity badge). Any `> 0x03` rejected fail-closed. |
| `1` | `1` B | `badgeCode` | `0x00 = none`, `0x01 = mic_loopback`, `0x02 = approval_r3`, `0x03 = file_transfer`, `0x04 = task_busy`. |
| `2` | `1` B | `flags` | Bit `0` (`0x01`): `blink` · Bit `1` (`0x02`): `heartbeatOnly` · Bits `2..7`: must be `0` (reserved). |
| `3` | `1` B | `reserved` | `0x00`. |
| `4` | `4` B | `ttlMs` (`u32` LE) | `0` allowed only when `cueType == 0x00 (Off)`; for `cueType != 0`, MUST be `1000..30000` (`1 s..30 s`; values outside range rejected fail-closed). |

- **Firmware `AmbientOverlay.h` (`0` Flash/NVS writes):**
  - Stores active cue strictly in RAM; **never** writes NVS/Preferences/LittleFS.
  - Ignores invalid CRC / invalid payload frames fail-closed.
  - Auto-clears cleanly when `uint32_t(nowMs - lastUpdateMs) >= ttlMs` (max `30 s`) OR on USB CDC disconnect (`!Serial`) OR when `cueType == 0x00 (Off)`.
  - Hardware co-sign prompts (`UsbSignHandler::awaitingConfirm()`) take visual priority over the ambient overlay.

## Honest Limitations (`Rule H6 / H8`)

1. Pure-Dart `ECDH P-256 + HKDF-SHA256 + AES-256-GCM` runs identically across Desktop, Mobile, and host tests with zero new dependencies; physical iPhone/Android Share Sheet preview, live Desktop-to-Phone E2EE round-trip over TLS, and physical ESP32-S3 LCD `AmbientOverlay` visual rendering remain unverified until hardware acceptance (`H8`).
2. Stage 0 locks `ADR-0031`, Migration `0030`, XTP contract/fixtures, `xuna_xtp` catalog/validator, and `AmbientActivityCue` wire layout only; runtime implementations are built in Stage 1 and verified under Tier 2 Wave Full Gate (`T5`).

## Consequences

- `backend/` advances Alembic single linear head from `0029` to `0030` with E2EE envelope columns on `ephemeral_artifact_tickets`, zero new dependencies, and zero diff on `workflows.py` / `orchestrator.py`.
- `docs/architecture/XUNA_XTP_V1_CONTRACT.md` §8 rule 10 and byte-identical `exec_fs_frames.json` in both fixture directories (`SHA-256` diff = `0`) lock `fs.import_artifact` alongside `fs_import_artifact_catalog.dart` and `fs_import_artifact_validator.dart` in `desktop/packages/xuna_xtp/`.
- `firmware/include/usb/UsbSignProtocol.h` and `desktop/lib/features/safety_gate/usb_sign_protocol.dart` share the 18-byte RAM-only `AmbientActivityCue` (`msgType = 0x06`, `30 s` max TTL) contract for Stage 1.
