# ADR-0039b — Full-Duplex Voice `barge_in`, Owner Voiceprint & Tiered Voice Approval (`W7-6b`, `S17`)

- **Date:** 2026-12-03
- **Status:** Approved (`W7-D9`, `W7-D10`, `S4`, `S9`, `S17`, `H1–H10`, `T1–T6`, 2026-12-02); Contract Locked for Phase `W7-6b`
- **Extends:** [ADR-0008](ADR-0008-cloud-brain-authority-and-identity.md), [ADR-0009](ADR-0009-cloud-platform-sequencing-and-privacy.md), [ADR-0012](ADR-0012-host-actions.md), [ADR-0020](ADR-0020-pet-cryptographic-cosigning-and-signed-estop.md), [ADR-0027](ADR-0027-hardware-safety-gate-v2-and-deep-web-research.md), [ADR-0031](ADR-0031-zero-knowledge-e2ee-relay-and-embodied-desk-loop.md), [ADR-0039a](ADR-0039a-evolution-m06-and-teachable-tricks.md)
- **Related rules:** [XUNA_HONEST_CODE_RULES.md](../architecture/XUNA_HONEST_CODE_RULES.md) (`H1–H10`), [XUNA_CODE_STANDARDS.md](../architecture/XUNA_CODE_STANDARDS.md), [XUNA_SECURITY_AND_TEAMWORK_RULES.md](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) (`S4`, `S9`, `S17`, `T1–T6`), [XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](../roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md)

---

## 1. Context

Phase `W7-6b` delivers full-duplex voice interruption (`barge_in`), owner speaker verification (Voiceprint), and tiered voice approval (`S17`) across Backend, Mobile, Firmware (RAM-only LCD overlay), and Desktop (USB-Serial LCD bridge), ahead of Desktop offline wake-word/VAD (`W7-6c`) and standalone ESP32-S3 hardware voice (`W7-8`).

Per owner approval (`H9`, 2026-12-02), this phase introduces **zero new dependencies** across all repositories (`pyproject.toml`, `pubspec.yaml`, `pubspec.lock`, `platformio.ini` stay at `0` diff) by defining a pluggable `VoiceprintVerifierPort` backed by a pure-Python/stdlib spectral/MFCC speaker embedding verifier (`spectral_mfcc_v1`) with AES-256-GCM encrypted embedding storage and zero raw audio retention (`S4`).

---

## 2. Scope & Zero-Diff Boundaries (`W7-6b`)

- **Database migration:** Linear Alembic revision `0035_owner_voiceprints.py` (`down_revision = "0034"`), creating `owner_voiceprints` with clean `downgrade()` back to `0034`.
- **Dependencies:** `0` new dependencies across `backend/`, `mobile/`, `desktop/`, and `firmware/`.
- **Zero XTP v1 contract diff:** `docs/architecture/XUNA_XTP_V1_CONTRACT.md`, `desktop/packages/xuna_xtp/`, `backend/tests/fixtures/xtp/`, and `desktop/packages/xuna_xtp/test/fixtures/xtp/` remain untouched (`0` diff).
- **Zero `xuna_core` / `main.cpp` diff:** `firmware/lib/xuna_core/` and `firmware/src/main.cpp` stay at `0` diff.
- **Deferred:** Offline Desktop wake-word/VAD (`W7-6c`), standalone `INMP441 + MAX98357A` I2S audio (`W7-8`), and ONNX speaker embedding swap (`VoiceprintVerifierPort` adapter slot only).

---

## 3. Contract Decisions

### 3.1 Encrypted Owner Voiceprint Storage (`0035_owner_voiceprints.py`, `S4`)
1. **Table `owner_voiceprints`:**
   - `voiceprint_id` (`UUID` PK), `owner_id` (`UUID` FK `owners.owner_id` `CASCADE`, `UNIQUE` — Phase 1: one active voiceprint per owner), `engine_id` (`varchar(48)`), `embedding_dim` (`integer`, `16..512`), `embedding_ciphertext` (`text`), `sample_count` (`integer`, `1..10`), `quality_score` (`double precision`, `0.0..1.0`), `handsfree_r3_enabled` (`boolean`, `server_default=false`), `schema_version` (`integer`, `= 1`), `created_at` (`timestamptz`), `updated_at` (`timestamptz`), plus index `ix_owner_voiceprints_owner_updated`.
   - Zero raw audio columns anywhere in PostgreSQL (`S4`).
2. **AES-256-GCM Envelope & Key Handling:**
   - Key derivation: `SHA-256(b"xuna.voiceprint.v1\x00" + secret.encode("utf-8"))`.
   - In `PRODUCTION`, missing `XUNA_VOICEPRINT_ENCRYPTION_KEY` fails closed (`voiceprint_encryption_not_configured`); in `LOCAL`/`TEST`, falls back to `database_url`.
   - Plaintext: packed IEEE-754 little-endian `float32` vector (`struct.pack(f"<{dim}f", *vec)`).
   - AAD: `f"xuna.voiceprint.v1:{owner_id}:{engine_id}".encode("utf-8")`.
   - Envelope: `v1:{b64_nonce_12}:{b64_ciphertext_and_tag}`.
3. **Consent & Audit:**
   - Reuses `ConsentClass.CONVERSATION_VOICE` (`U3V`) on REST (`/v1/voice/voiceprint*`) and `/v1/voice` WS.
   - `AuditAction` members: `VOICEPRINT_ENROLLED`, `VOICEPRINT_DELETED`, `VOICE_R3_OPTIN_CHANGED`, `VOICE_APPROVAL_GRANTED`, `VOICE_APPROVAL_REJECTED`.

### 3.2 Pluggable `VoiceprintVerifierPort` & Quality Gates (`H1`/`H6`/`S4`)
- `VoiceprintVerifierPort(Protocol)` (`engine_id = "spectral_mfcc_v1"`, `embedding_dim = 40`, `default_threshold = 0.78`):
  - `extract_embedding(pcm16_bytes, *, sample_rate=16000) -> VoiceprintExtractionResult`
  - `verify_speaker(enrolled_embedding, probe_pcm16, *, sample_rate=16000, threshold=None) -> VoiceprintVerifyResult`
- Fail-closed audio bounds & quality checks (never returns fake embeddings `H1`/`H2`):
  - Pre-decode base64 cap: `MAX_VOICEPRINT_SAMPLE_B64_CHARS = 1_920_000` (`voiceprint_audio_too_large`).
  - Mono PCM16 (even length, `8000 <= sample_rate <= 48000`; valid RIFF/WAVE header accepted & stripped) (`voiceprint_invalid_audio`).
  - Minimum duration `>= 1.2 s` (`voiceprint_audio_too_short`), max `<= 15 s` (`48000 * 2 * 15 = 1_440_000` B).
  - Energy VAD (`25 ms` frame, `10 ms` hop, RMS `>= 200.0`): requires `voiced_frames >= 8` and `voiced_ratio >= 0.15` (`voiceprint_audio_silent`).
  - MFCC pipeline (`math`/`cmath`/`struct`): pre-emphasis `0.97`, Hamming window, 24 Mel filterbanks (`100 Hz..Nyquist`), log energy, DCT-II retaining `c1..c20` (excluding `c0`), `[mean(20) || std(20)]` L2-normalized. Zero-norm fails closed (`voiceprint_audio_silent`).
  - Raw PCM `bytearray` buffers are zeroed in `finally:` immediately after extraction (`S4`).

### 3.3 `/v1/voice` WebSocket `barge_in` & Tiered Voice Approval (`S17`)
1. **Full-Duplex `barge_in` & `turnGeneration` (`< 200 ms`):**
   - Server assigns monotonic `turnGeneration` (`1, 2, ...`) in `turn.started` and on stream frames (`reply.delta`, `detail.delta`, `tts.start`, `tts.end`, `gesture`, `reply.finished`).
   - Client `{"type": "barge_in", "turnGeneration": <int?>, "startListening": <bool=true>}` (and `abort` with `reason="barge_in"`) immediately bumps `turn_generation`, aborts the active turn, emits `{"type": "barge_in.ack", "cancelledGeneration": <old>, "turnGeneration": <new>}` **before** awaiting slow task/CU cleanup, and drops late frames from `cancelledGeneration`.
2. **Negation/Hesitation Veto & Server-Side Timing:**
   - Veto set: `{"no", "don't", "dont", "stop", "cancel", "wait", "never", "abort", "deny", "reject", "nope", "không", "khong", "đừng", "dung", "khoan", "thôi", "thoi", "hủy", "huy", "ngừng", "ngung", "chờ", "từ chối", "tu choi"}` (`"cho"` is explicitly excluded; `"chờ"` remains vetoed; multi-word phrases checked before affirmative tokens).
   - Server records `prompted_at` in RAM; client carries no `promptedAtMs` timestamp (`prompt_not_found`, `voice_approval_expired`).
3. **`R2` / `D6` Natural Voice Confirmation (`<= 15 s`):**
   - Resolves `ApprovalRequest` (`R2`) via `ApprovalAndBoardService.decide_approval`, `MemoryCandidate` (`d6`) via `patch_candidate`, or `NightlyConsolidationBatch` item (`d6_batch`) via `decide_consolidation_batch`.
4. **`R3` Opt-In Spoken LCD Challenge + Owner Voiceprint (`<= 30 s`):**
   - Strictly OFF by default (`handsfree_r3_enabled = false` -> `r3_voice_approval_disabled`).
   - Hard-Deny supremacy (`is_hard_denied_target`, `is_hard_denied_smarthome_entity`, forbidden tools, `R4`) -> `hard_deny_forbidden`.
   - Pet co-sign required or active co-sign challenge -> `pet_cosign_required`; Host `R3` requires pinned P-256 phone key (`p256_key_unavailable`).
   - Desktop -> ESP32-S3 LCD delivery (`xuna/voiceApprovalCode` -> USB `XUS1` `0x07` -> `0x87` ACK) MUST succeed (`{"displayed": true}`) before arming challenge; otherwise fail closed `lcd_unavailable`.
   - `voice_approval.challenge` sent to Mobile NEVER includes `"lcdCode"`.
   - Owner-wide `TtsNonceGuard` blocks/scrubs any active 4-digit code (contiguous, punctuated, or spelled EN/VI digits) across `/v1/voice` WS, SSE `/turns`, and `/v1/speech/synthesis` and permanently invalidates the challenge (`nonce_tts_exposed`).
   - **Single-attempt burn:** any failure on gates 4–6 (`negation_veto`, `invalid_lcd_code`, `voiceprint_mismatch`, or audio quality error) immediately consumes/invalidates the challenge (`challenge_already_used` on retry).
   - Host XTP `R3` emits `requiresPhoneSignature: true` so Mobile completes ECDSA P-256 signing via `HomeActionSigner` before `ApprovalBroker` releases; backend-only `R3` resolves directly.

### 3.4 Voiceprint REST API (`/v1/voice/voiceprint*`)
- `GET /v1/voice/voiceprint` (`U3V`) -> `VoiceprintStatusResponse`
- `POST /v1/voice/voiceprint/enroll` (`U3V` + `Idempotency-Key` + `schemaVersion=1`)
- `PUT /v1/voice/voiceprint/settings` (`U3V` + `Idempotency-Key` + `schemaVersion=1`, fails `409 voiceprint_not_enrolled` if enabling without enrolled voiceprint)
- `DELETE /v1/voice/voiceprint` (`Idempotency-Key`, deletes row & resets opt-in)

### 3.5 USB-Serial `"XUS1"` Extension (`Firmware` & `Desktop`, RAM-Only)
- Additive `AmbientBadgeCode`: `VoiceListening = 0x05` (`"LST"`/`"!LST"`), `VoiceSpeaking = 0x06` (`"SPK"`/`"!SPK"`).
- `kVoiceApprovalMsgType = 0x07` (20 B fixed: `"XUS1"` + `ver=0x01` + `0x07` + `len=10` + `action` + `digits[4]` + `reserved` + `ttlMs` u32 LE + CRC-16-CCITT) and `kVoiceApprovalAckMsgType = 0x87` (12 B fixed: `status` `Displayed=0x00 | Cleared=0x01 | Rejected=0x02`).
- Desktop `Esp32VoiceFaceBridge` delegates through `DeskAmbientBridge`'s single shared COM handle and suppresses `0x06` heartbeats while a `0x07` code is active.
- Firmware `AmbientOverlay` stores the code strictly in RAM (`0` Flash/NVS writes), preserves `sizeof <= 64u`, wakes `screenSleeping_`, renders over speech bubble when active, auto-clears on `ttlMs` or USB disconnect, and yields unconditionally when `UsbSignHandler.awaitingConfirm()` or `ble.proofAwaitingConfirm()` is true.

---

## 4. Consequences

- **Zero Dependency & Zero XTP Churn:** Existing wire packages and lockfiles stay untouched while delivering full-duplex interruption and `S17` voice approval end-to-end.
- **Cryptographic Clarity (`H6`):** Opt-in `R3` voice approval combines visual LCD nonce + speaker embedding verification, remains disabled by default, leaves `GPIO0`/Mobile P-256 fallback intact, and never relaxes Hard-Deny boundaries.
