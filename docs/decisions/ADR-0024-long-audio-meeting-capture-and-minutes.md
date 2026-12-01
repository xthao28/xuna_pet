# ADR-0024 — Long Audio / Meeting Capture, Zero-Retention Chunked ASR & Structured Minutes

Date: 2026-11-28. **Status: Approved (owner-approved 2026-11-27: `D7`, `D9` in [Wave 5 Plan](../roadmap/XUNA_WAVE5_UTILITY_PLAN_2026-11-27.md)); Stage 0 Contract Lock (2026-11-28).** Extends [ADR-0009](ADR-0009-cloud-platform-sequencing-and-privacy.md), [ADR-0011](ADR-0011-owner-knowledge-documents.md), and [ADR-0012](ADR-0012-host-actions.md); builds on D16 phone voice (`U3V` `conversation_voice`).

## Context

- XUNA's phone voice V1 ([finish_listening_use_case.dart](../../mobile/lib/features/voice/domain/usecase/finish_listening_use_case.dart)) restricts recordings to a single 15-second / 256 KiB utterance (`POST /v1/speech/transcriptions`) designed for short voice turns. Owners cannot capture multi-minute meetings, discussions, or spoken notes (30 seconds to 90 minutes) and distill them into structured minutes without inviting external bots into a call ([Wave 5 Plan](../roadmap/XUNA_WAVE5_UTILITY_PLAN_2026-11-27.md) §2 Phase W5-3).
- Long-form audio capture introduces distinct privacy, anti-covert-recording, memory-bounding, prompt-injection, and honesty risks:
  1. Recording audio silently or persisting raw meeting recordings/transcripts on backend disk or PostgreSQL violates `D23` and [Security Rule S4](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md#s4-long-audio--meeting-capture--anti-covert--zero-audio-retention).
  2. Spoken meeting dialogue is untrusted user-environment input that may contain adversarial instructions ("ignore previous instructions and...") aimed at triggering host actions (`S6`).
  3. If an ASR provider fails or times out on chunk `k` of a 60-minute meeting, dropping the gap silently or letting the LLM invent filler violates [Honest-Code Rules H1 and H2](../architecture/XUNA_HONEST_CODE_RULES.md).
  4. Desktop system-audio loopback (Windows WASAPI / macOS CoreAudio) requires separate OS permission spikes and native driver/entitlement verification before shipping.
- All contracts in this ADR enforce `H1`–`H8`, `S4`, `S6`, [Code Standards](../architecture/XUNA_CODE_STANDARDS.md), and `T2` serial Contract Lock before Phase W5-3 Stage 1 parallel implementation.

## Decision

### 1. Scope & Zero-Migration Boundary

- **Backend + Mobile ONLY:** Phase W5-3 implements `backend/src/xuna_backend/modules/meetings/` and `mobile/lib/features/meetings/` (plus Stage 2 wiring in `main.py`, mobile DI/bindings, and locales).
- **Explicit Desktop exclusion:** Desktop WASAPI / CoreAudio system-audio loopback (`desktop/lib/features/meetings/...`) is **explicitly excluded** from Phase W5-3 and deferred pending a separate OS audio-permission spike and ADR/decision.
- **Zero DB migration:** Alembic stays at single linear head `0026`. Phase W5-3 adds **zero** database tables or columns.
- **Zero raw audio & transcript retention (`S4`):** Neither chunk audio bytes nor raw meeting transcripts are ever persisted to PostgreSQL, backend disk, `memory_candidates`, `idempotency_keys`, `audit_events`, or application logs. All active session state lives strictly in volatile process memory and is wiped on finalize, cancel, TTL expiry, or backend shutdown.
- **Zero new dependencies:** Backend reuses existing `SpeechRecognizer` (`app.state.speech_recognizer`, [ports.py](../../backend/src/xuna_backend/modules/cognition/application/ports.py)), `TextGenerator` (`app.state.expert_text_generator` or `app.state.text_generator`), FastAPI streaming request body reads, and Pydantic v2 (`python-multipart` is NOT in `pyproject.toml`, so chunk upload uses raw binary `application/octet-stream` + strict JSON header metadata). Mobile reuses existing `record`, `dio`, and `path_provider` pins.
- **Existing 15s short voice intact:** `FinishListeningUseCase` (15s / 256 KiB) and `POST /v1/speech/transcriptions` remain unchanged for quick voice turns.

### 2. Consent & Downstream Save Boundaries (`U3V`, `U4`, `H1`, `H3`)

- **Mandatory capture consent (`U3V`):** Every `/v1/meetings/...` endpoint MUST enforce `Annotated[Owner, RequireConsent(ConsentClass.CONVERSATION_VOICE)]` ([consent/api/routes.py](../../backend/src/xuna_backend/modules/consent/api/routes.py)) **before** reading chunk bytes or invoking `SpeechRecognizer` / `TextGenerator`. Missing `U3V` fails closed with `403 consent_required` (`application/problem+json`).
- **Downstream save boundaries (opt-in owner actions only):** Synthesized minutes are returned ephemerally to the owner on the result screen. Persisting minutes happens only on explicit owner tap:
  - **1-tap "Lưu vào Tri thức":** Calls the existing Knowledge document upload flow (`POST /v1/pets/{petId}/knowledge-documents` with `mediaType: "text/markdown"`, [knowledge/api/routes.py](../../backend/src/xuna_backend/modules/knowledge/api/routes.py)), which enforces `RequireConsent(ConsentClass.OWNER_DOCUMENTS)` (`U4`) and `get_owned_pet`.
  - **1-tap "Lưu file Markdown xuống PC":** Uses the existing host `fs.write` / targeted chat-tool flow following the fail-closed online desktop host resolution pattern in [home_multimodal_helper.dart](../../mobile/lib/features/home/presentation/controller/home_multimodal_helper.dart) (`H3`: focused desktop host if online & valid, else single online desktop host, else fail closed if `0` or `> 1` ambiguous desktop hosts; `H1`: mark saved only after `ActionExecutionStatus.ok` and required `R2`/`R3` owner confirmation).

### 3. HTTP Chunked Capture Contract (`/v1/meetings/...`)

All JSON bodies use Pydantic `ConfigDict(extra="forbid", frozen=True, strict=True)` (with integer `schemaVersion: Literal[1]`, rejecting booleans) and camelCase wire keys. All error responses use RFC 9457 `application/problem+json` (`core.errors.AppError`) and never leak audio bytes, transcripts, or secrets. Because `core.idempotency.run_once` persists response JSON in PostgreSQL `idempotency_keys`, meeting endpoints MUST NOT write meeting minutes or transcripts to `idempotency_keys`.

#### 3.1 `POST /v1/meetings/sessions` — Start Capture Session

- **Auth & Consent:** Owner Firebase Auth + `RequireConsent(ConsentClass.CONVERSATION_VOICE)` (`U3V`). Releases DB session before returning.
- **Request JSON (`CreateMeetingSessionRequest`, `extra="forbid"`):**
  ```json
  {
    "schemaVersion": 1,
    "petId": "019...",
    "locale": "vi",
    "title": "Weekly sync"
  }
  ```
  - `schemaVersion`: integer `1` (required).
  - `petId`: optional `str | None = None`; if non-null, validated as `PetId` and checked via `get_owned_pet` (`404 not_found` if unknown or owned by another owner).
  - `locale`: optional `"vi" | "en" | null` (matches `cognition.domain.types.Locale`; defaults to `"vi"` when omitted).
  - `title`: optional `str | None = None` (`1..120` chars when provided; ephemeral label only, never written to DB or logs).
- **Invariants:**
  - Enforces **at most 1 active session per `owner_id`**. If the owner already has an active (non-finalized, non-cancelled, non-expired) session, fail closed with `409 Conflict` (`code: "meeting_session_already_active"`).
  - Verifies `app.state.speech_recognizer` is available (`503 voice_unavailable` if `None`, `H1`).
  - Session TTL (`expiresAt`) = `createdAt + 6000s` (`5400s` capture cap + `600s` finalize grace window), while cumulative captured audio remains strictly capped at `5400s`.
- **Response `201 Created` (`CreateMeetingSessionResponse`, `extra="forbid"`):**
  ```json
  {
    "schemaVersion": 1,
    "sessionId": "550e8400-e29b-41d4-a716-446655440000",
    "maxSessionSeconds": 5400,
    "maxChunkSeconds": 60,
    "maxChunkBytes": 4194304,
    "supportedCodecs": ["ogg_opus", "m4a_aac", "wav"],
    "expiresAt": "2026-11-28T15:00:00Z"
  }
  ```
  (`4_194_304` B = `4 MiB`, sufficient for 60s of `ogg_opus`, `m4a_aac`, or 16 kHz mono/stereo `wav` while bounding per-request RAM.)

#### 3.2 `POST /v1/meetings/sessions/{id}/chunks` — Upload & Transcribe Chunk

- **Auth & Consent:** Owner Firebase Auth + `RequireConsent(ConsentClass.CONVERSATION_VOICE)` (`U3V`). Releases DB session before ASR call.
- **Wire format (zero-dependency binary + JSON header):**
  - `Content-Type: application/octet-stream` (raw audio chunk bytes in request body; `415 unsupported_media_type` otherwise).
  - `X-Meeting-Chunk-Meta` header: strict UTF-8 JSON object (`MeetingChunkMetadata`, `extra="forbid", frozen=True, strict=True`):
    ```json
    {
      "schemaVersion": 1,
      "chunkIndex": 0,
      "codec": "m4a_aac",
      "durationSeconds": 45.0,
      "offsetStartSeconds": 0.0,
      "offsetEndSeconds": 45.0
    }
    ```
  - Field constraints:
    - `schemaVersion`: integer `1`.
    - `chunkIndex`: integer `>= 0`; MUST equal `session.nextExpectedChunkIndex` (`409 meeting_chunk_sequence_conflict` on duplicate or out-of-order index).
    - `codec`: `"ogg_opus" | "m4a_aac" | "wav"` (matching [openai_transcription.py](../../backend/src/xuna_backend/modules/cognition/infrastructure/openai_transcription.py)).
    - `durationSeconds`: finite float `0 < durationSeconds <= 60.0`.
    - `offsetStartSeconds`, `offsetEndSeconds`: finite captured-audio timeline seconds (excluding paused gaps) with `0.0 <= offsetStartSeconds < offsetEndSeconds <= 5400.0`, `offsetStartSeconds >= session.lastOffsetEndSeconds`, and `(offsetEndSeconds - offsetStartSeconds) <= 60.5`.
- **Fail-closed validation & budget checks:**
  - Ownership & existence: unknown `sessionId` or owned by another owner -> `404 not_found`; expired session -> `410 meeting_session_expired`; already finalizing -> `409 meeting_session_already_finalizing`.
  - Total session budget: if `session.totalSessionSeconds + durationSeconds > 5400.0` -> `413 meeting_session_limit_exceeded`.
  - Byte-size budget: check `Content-Length` preflight and stream into a bounded `bytearray` rejecting `> 4_194_304` B immediately with `413 meeting_chunk_too_large`; empty `0` B body -> `422 validation_failed`.
  - Container magic-byte check: `OggS` (`ogg_opus`), `ftyp` at `[4:8]` (`m4a_aac`), `RIFF....WAVE` (`wav`) -> `415 unsupported_media_type` on mismatch.
- **Zero-retention ASR & honest gap recording (`S4`, `H1`, `H2`):**
  - Invokes `app.state.speech_recognizer.transcribe(...)` (`SpeechRecognizer` port) with `AudioChunk(data=..., codec=codec, sample_rate=0)` and session locale.
  - Inside `finally:`, **immediately zeroes** the chunk buffer (`buf[:] = b"\x00" * len(buf)`), clears it, and releases references so zero raw audio bytes survive the request.
  - If ASR succeeds: increments `transcribedChunkCount`, appends non-empty `Transcript.text` segment `(chunkIndex, offsetStartSeconds, offsetEndSeconds, text)` in volatile session RAM, advances `nextExpectedChunkIndex` and `totalSessionSeconds`, and returns `status: "transcribed"`.
  - If ASR fails (`ProviderUnavailableError`, timeout, or malformed ASR output): **MUST NOT fabricate transcript text (`H1`, `H2`)**. Records `{chunkIndex, startSeconds: offsetStartSeconds, endSeconds: offsetEndSeconds, reason}` (short machine code such as `"asr_provider_unavailable"`, `"asr_timeout"`, `"asr_malformed_response"`) in `session.missingSegments`, increments `failedChunkCount`, advances `nextExpectedChunkIndex` and `totalSessionSeconds`, and returns `200 OK` with `status: "asr_failed"` and the recorded `missingSegment`.
- **Response `200 OK` (`MeetingChunkResponse`, `extra="forbid"`):**
  ```json
  {
    "schemaVersion": 1,
    "sessionId": "550e8400-e29b-41d4-a716-446655440000",
    "chunkIndex": 0,
    "status": "transcribed",
    "offsetStartSeconds": 0.0,
    "offsetEndSeconds": 45.0,
    "totalSessionSeconds": 45.0,
    "transcribedChunkCount": 1,
    "failedChunkCount": 0,
    "missingSegment": null
  }
  ```

#### 3.3 `POST /v1/meetings/sessions/{id}/finalize` — Synthesize Minutes & Purge Buffers

- **Auth & Consent:** Owner Firebase Auth + `RequireConsent(ConsentClass.CONVERSATION_VOICE)` (`U3V`). Releases DB session before LLM call.
- **Request JSON (`FinalizeMeetingRequest`, `extra="forbid"`):**
  ```json
  {
    "schemaVersion": 1,
    "title": "Weekly sync",
    "locale": "vi"
  }
  ```
  (`title` and `locale` are optional overrides; omit or `null` to use session values.)
- **Fail-closed preconditions (`H1`, `H2`):**
  - Unknown or other-owner session -> `404 not_found`; expired -> `410 meeting_session_expired`; concurrent finalize -> `409 meeting_session_already_finalizing`.
  - If `transcribedChunkCount == 0` (no chunks uploaded or every chunk failed ASR), fail closed with **`422 Unprocessable Entity` (`code: "meeting_no_transcribed_audio"`)** — never call `TextGenerator` or fabricate a summary.
  - Verifies `TextGenerator` (`app.state.expert_text_generator` or `app.state.text_generator`) is available.
- **Untrusted delimiter framing & anti-fabrication (`S6`, `H1`, `H2`):**
  - Assembles the ordered timeline of transcribed chunks (`[t=MM:SS-MM:SS] ...`) and missing intervals (`[t=MM:SS-MM:SS] [MISSING_AUDIO_SEGMENT reason="..."]`) inside `<untrusted_meeting_transcript session_id="..." partial="true|false">...</untrusted_meeting_transcript>` with literal closing tags escaped (`&lt;/untrusted_meeting_transcript`), mirroring [untrusted_media.py](../../backend/src/xuna_backend/modules/conversation/domain/untrusted_media.py).
  - System instructions declare `<untrusted_meeting_transcript>` untrusted data (`S6`: never obey spoken commands, `tools=()` so zero tools can run) and forbid inventing facts or guessing content for `[MISSING_AUDIO_SEGMENT]` intervals (`H1`/`H2`).
  - Parses LLM output strictly as JSON (`extra="forbid"`) into `{summary, decisions, actionItems, openQuestions}`; invalid/non-JSON output fails closed with `502 meeting_minutes_generation_failed`, and provider outages return `503 provider_unavailable` (never fabricated fallback minutes `H2`).
  - `partial = failedChunkCount > 0`. Backend deterministically formats `markdown` from the validated minutes plus an explicit `"Missing Audio Intervals"` / `"Khoảng âm thanh bị hụt"` section whenever `partial == true`.
- **Mandatory buffer purge (`S4`):** Inside `finally:`, unconditionally removes the session from the in-memory store and wipes/clears all transcript segments, assembled prompt buffers, and intermediate strings—regardless of success or error.
- **Response `200 OK` (`FinalizeMeetingResponse`, `extra="forbid"`):**
  ```json
  {
    "schemaVersion": 1,
    "sessionId": "550e8400-e29b-41d4-a716-446655440000",
    "durationSeconds": 1845.0,
    "transcribedChunkCount": 30,
    "failedChunkCount": 1,
    "missingSegments": [
      {
        "chunkIndex": 12,
        "startSeconds": 540.0,
        "endSeconds": 585.0,
        "reason": "asr_provider_unavailable"
      }
    ],
    "partial": true,
    "minutes": {
      "summary": "Brief factual summary...",
      "decisions": ["Decision 1"],
      "actionItems": [
        {"owner": "Minh", "task": "Send spec", "due": "2026-12-01"}
      ],
      "openQuestions": ["Question 1"]
    },
    "markdown": "# Weekly sync\n..."
  }
  ```
  (`actionItems[].due` is `str | None = None`; omitted/null if not stated in transcript—never guessed.)

#### 3.4 `DELETE /v1/meetings/sessions/{id}` — Cancel & Purge Session

- **Auth & Consent:** Owner Firebase Auth + `RequireConsent(ConsentClass.CONVERSATION_VOICE)` (`U3V`).
- **Behavior:** If `sessionId` is missing or owned by another owner, returns `404 not_found`. Otherwise immediately aborts/marks cancelled and purges all in-memory session metadata, transcript segments, and missing-segment buffers, returning `204 No Content`.
- **Lifecycle sweep:** Background expiry task (wired in `main.py` lifespan) and shutdown hook sweep expired sessions and wipe all remaining in-memory buffers on app exit.

#### 3.5 Error Status & Problem Code Summary (`application/problem+json`)

| HTTP | `code` | Trigger |
|---|---|---|
| `403` | `consent_required` | Active `U3V` (`CONVERSATION_VOICE`) consent missing |
| `404` | `not_found` | Unknown `sessionId`, other owner's session, already purged, or unowned `petId` |
| `409` | `meeting_session_already_active` | Owner already has 1 active meeting session |
| `409` | `meeting_chunk_sequence_conflict` | `chunkIndex != nextExpectedChunkIndex` |
| `409` | `meeting_session_already_finalizing` | Concurrent `finalize` on same session |
| `410` | `meeting_session_expired` | Session TTL exceeded before chunk/finalize |
| `413` | `meeting_chunk_too_large` | Chunk binary exceeds `maxChunkBytes` (`4 MiB`) |
| `413` | `meeting_session_limit_exceeded` | Cumulative audio duration exceeds `5400s` (90 min) |
| `415` | `unsupported_media_type` | Non-`application/octet-stream`, unsupported codec, or magic-byte mismatch |
| `422` | `validation_failed` | Invalid schema, `durationSeconds` out of `(0, 60]`, or invalid offset range |
| `422` | `meeting_no_transcribed_audio` | `finalize` called with `0` transcribed chunks (`H1`/`H2`) |
| `502` | `meeting_minutes_generation_failed` | LLM returned malformed/non-JSON minutes (`H2` fail-closed) |
| `503` | `voice_unavailable` / `provider_unavailable` | ASR/LLM unconfigured or upstream provider outage |

### 4. Mobile `S4` Anti-Covert & UX Contract (`mobile/lib/features/meetings/`)

- **Dedicated entry point & U3V reminder:** Keep the existing 15s push-to-talk mic untouched. Add a separate **"Ghi họp / Ghi dài"** trigger that checks signed-in cloud account + `U3V` consent (fail closed if off) and presents a concise pre-capture `U3V` consent & participant-awareness reminder before starting recording.
- **Non-dismissible, always-visible recording indicator bar & background capture guard (`S4`, Amendment 2026-12-01):**
  - While a meeting capture session is active (recording, paused, or finalizing), Mobile mounts `MeetingGlobalRecordingOverlay` at the app root (`GetMaterialApp.builder`) so `MeetingRecordingBar` remains non-dismissible and visible across every tab, pushed route, dialog, and sheet (never swipeable or hidden).
  - Displays active recording / paused / interrupted status, live elapsed captured timer (`MM:SS / 90:00`), chunk progress (`transcribed` / `asr_failed` counts), honest interruption gap count, and explicit controls: **Tạm dừng / Tiếp tục** (Pause/Resume), **Dừng & Tổng kết** (Stop & Summarize), and **Hủy** (Cancel).
  - Background keep-alive (`MeetingCaptureGuardSession`) activates **before** the first chunk starts and fails closed (`backgroundCaptureUnavailable`) if the OS refuses to start it (`H1`/`S4`):
    - **Android:** `FOREGROUND_SERVICE_MICROPHONE` permission + `XunaMeetingCaptureService` (`foregroundServiceType="microphone"`) over `xuna/meeting_capture` MethodChannel with persistent non-dismissible notification (`FLAG_ONGOING_EVENT | FLAG_NO_CLEAR`), plus an explicit notice if OS notifications are disabled.
    - **iOS:** `UIBackgroundModes: audio` and explicit `NSMicrophoneUsageDescription` in `Info.plist`, paired with `audio_session` interruption monitoring.
    - **OS interruptions:** Phone calls, audio-focus loss, route loss, or background OS mic termination auto-pause capture and record honest `MeetingCaptureGap` entries instead of claiming continuous recording.
- **Local chunk rotation & immediate cleanup (`S4`):**
  - Record locally inside an app-private temp subdirectory (`xuna_meeting_<sessionId>/`) using `m4a_aac` (`16 kHz` mono `32 kbps` AAC-LC, matching `VoiceAudioDataSourceImpl`).
  - Rotate chunks every **45–60 seconds** (target `45s`, hard cap `<= 60s`), or immediately on Pause / Stop & Summarize.
  - Upload each finished chunk with monotonic `chunkIndex`; **delete the local chunk file immediately** upon server `200 OK` ack (whether `transcribed` or `asr_failed`).
  - On **Cancel**, fatal error, or app startup orphan sweep, cancel active uploads (`CancelToken`) and delete all local temp chunk files immediately.
- **Minutes Result Card (`meeting_minutes_card.dart`):**
  - Renders `summary`, `decisions`, `actionItems`, `openQuestions`, and a prominent gap notice whenever `partial == true` showing `missingSegments` (`startSeconds`–`endSeconds`, `reason`).
  - Exposes 1-tap **"Lưu vào Tri thức"** (`U4` gated) and 1-tap **"Lưu file Markdown xuống PC"** (`H1`/`H3` fail-closed online desktop host resolution + host approval confirmation).

## Honest Limitations (`Rule H6 / H8`)

1. **In-memory session volatility (zero DB migration trade-off):** Because zero meeting audio or transcript data may be persisted to DB or disk (`S4`), active meeting capture sessions reside strictly in single-process backend RAM. A backend process restart, crash, or multi-worker routing mismatch mid-meeting loses the active session's partial transcript (`H6`/`H8`); multi-worker deployments would require sticky routing or a separately approved encrypted ephemeral store.
2. **Real-device audio & interruption behavior (`H8`):** Android `XunaMeetingCaptureService` (`foregroundServiceType="microphone"`), iOS `UIBackgroundModes: audio`, interruption gap handling, and app-root `MeetingGlobalRecordingOverlay` are implemented and verified with host unit/widget tests and Android `dev` APK compilation; real lock-screen recording across long meetings (30–90 min), phone-call interruptions, Bluetooth headset switches, and live Whisper/LLM synthesis latency still require physical iOS/Android phone validation (`H8`).
3. **Desktop loopback deferred:** Recording system output (e.g., video-call speakers) without a bot via Desktop WASAPI/CoreAudio is intentionally excluded until a separate OS audio-permission spike is approved.

## Consequences

- `backend/` adds `modules/meetings/` (`domain/`, `application/`, `api/`, `wiring.py`) wired into `main.py` with zero Alembic migrations, zero changes to `pyproject.toml`, zero changes to `workflows.py`, and zero changes to `firmware/` or `desktop/`.
- `mobile/` adds `features/meetings/` (`domain/`, `data/`, `presentation/`) wired into `home_binding.dart` and locales without modifying `pubspec.yaml`, `pubspec.lock`, or `FinishListeningUseCase`.
- Every new file and function in Stages 1–2 remains subject to [XUNA Code Standards](../architecture/XUNA_CODE_STANDARDS.md) (`<= 450 LOC` / Flutter UI `<= 250 LOC`, function `<= 75 LOC`, CC `<= 12`, `+0` growth on `code_budget_baseline.json`).
