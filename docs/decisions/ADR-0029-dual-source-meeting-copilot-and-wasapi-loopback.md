# ADR-0029 — Dual-Source Meeting Copilot, Windows WASAPI Loopback & Meeting API v2 (`W6-3`)

Date: 2026-12-01. **Status: Approved (owner-approved 2026-12-01: `W6-D3`, `S10` in [Wave 6 Plan](../roadmap/XUNA_WAVE6_UPGRADE_PLAN_2026-12-01.md)); Stage 0 Contract Lock (2026-12-01).** Extends [ADR-0024](ADR-0024-long-audio-meeting-capture-and-minutes.md) and [ADR-0013](ADR-0013-host-identity-and-sessions.md).

## Context

- Phase W5-3 ([ADR-0024](ADR-0024-long-audio-meeting-capture-and-minutes.md)) delivered single-track phone meeting capture (`/v1/meetings/...`) with zero audio/transcript persistence (`S4`) and untrusted transcript delimiters (`S6`).
- Four gaps remain for 60–90 minute real-world meetings (`W6-3`):
  1. **Single-source phone microphone only:** Desktop video calls require bot-free dual-track capture separating `owner_mic` from system output (`remote_audio`) on Windows 10/11 via WASAPI Loopback (`W6-D3`), with Desktop authenticating via its enrolled Host ECDSA P-256 key rather than a mobile Firebase JWT.
  2. **Single-pass context ceiling:** 60–90 minute transcripts degrade single-shot summarization and risk dropping `[MM:SS]` anchors or key moments; hierarchical 15-minute Map-Reduce synthesis is needed while preserving 100% of timestamps, owner `[BOOKMARK]` marks, and speaker track labels.
  3. **In-meeting orientation & lenses:** Owners need one-tap `[BOOKMARK]` markers, a 3-minute Rolling Recap (`tools=()`), and 4 purpose-built Lenses templates (`general`, `executive`, `technical`, `action_focused`).
  4. **Resilience & D6 action follow-through:** Transient network drops on Mobile/Desktop need a strictly bounded retry spool (`<= 5` chunks, zeroed/purged immediately on ack/cancel/startup/exit per `S4`/`S10`), and Action Items need one-tap activation into owner-confirmable `ScheduleProposalCard` or `MemoryCandidate` proposals (`D6`).
- **Stage 0 MSVC Toolchain Verification (2026-12-01):** Standalone C++17 spike compiled cleanly with zero warnings (`cl.exe /nologo /std:c++17 /EHsc /W4 /WX /D_UNICODE /DUNICODE /DNOMINMAX ... ole32.lib uuid.lib`, exit code `0`, VS 2022 BuildTools `14.44.35207`) and verified live `AUDCLNT_STREAMFLAGS_LOOPBACK` initialization (`48000 Hz`, `2 ch`, `32-bit float`, `Initialize(0x20000) hr=0x0`), 16 kHz mono PCM16/WAV conversion, `SecureZeroMemory` wipe, and honest fail-closed handling when an endpoint is absent (`mic: hr=0x80070490`).
- All contracts below enforce [Honest-Code Rules `H1–H10`](../architecture/XUNA_HONEST_CODE_RULES.md), [Code Standards](../architecture/XUNA_CODE_STANDARDS.md) (`<= 450/250/350/75/12`, `+0` baseline growth), and [Security & Teamwork Rules `S1–S12`, `T1–T6`](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md).

## Decision (`W6-D3`, `S4`, `S6`, `S10`, `D6`)

### 0. Migration, Dependency, Platform & Zero-Diff Invariants

- **Zero DB migration:** Backend Alembic remains at linear head **`0028`** (`0` new tables or columns).
- **Zero new dependencies:** `backend/pyproject.toml`, `desktop/pubspec.yaml`, `mobile/pubspec.yaml`, and lockfiles remain **`0` diff**.
- **Zero `firmware/` & `xuna_xtp/` diff:** `firmware/` and `desktop/packages/xuna_xtp/` remain **`0` diff**.
- **Protected Backend files:** `backend/src/xuna_backend/main.py`, `workflows.py`, and `orchestrator.py` remain **`0` diff**.
- **Platform split (`W6-D3`, `H6`):** Windows 10/11 WASAPI Loopback (`owner_mic` + `remote_audio`, 16 kHz mono PCM16/WAV) is implemented and verified in `W6-3`. macOS `ScreenCaptureKit` is explicitly split to **`W6-3b`**; non-Windows native loopback calls fail closed with `unsupported` (`errorCode: "loopback_unsupported_platform"`).

---

### 1. Host P-256 Desktop Authentication (`xuna.meeting.host.v1`)

Desktop Agent HTTP calls to `/v1/meetings/...` authenticate with the enrolled Host ECDSA P-256 key (`ADR-0013`) instead of a Firebase JWT, while Mobile continues using `Authorization: Bearer <idToken>` unchanged.

- **Auth selection (`RequireMeetingCaller`):**
  - If `Authorization: Bearer <token>` is present (and `X-Xuna-Host-Id` is absent): authenticate via `current_owner` (`Owner`).
  - Else if `X-Xuna-Host-Id` is present (without `Authorization: Bearer`): authenticate via Host P-256 headers:
    - `X-Xuna-Host-Id`: canonical UUID of an enrolled host (`HostStatus.ACTIVE`).
    - `X-Xuna-Timestamp`: strict UTC timestamp `YYYY-MM-DDTHH:MM:SSZ` within `±300s` of server UTC (`EXTERNAL_GATE_CLOCK_SKEW_SECONDS`).
    - `X-Xuna-Nonce`: per-request random nonce matching `^[A-Za-z0-9_-]{16,64}$`.
    - `X-Xuna-Signature`: standard base64 of the 64-byte raw `r || s` ECDSA P-256 signature.
  - Missing both auth modes (or mixing both) fails closed with `401 unauthorized`.
- **Canonical signing preimage (`xuna.meeting.host.v1`):**
  ```text
  b"xuna.meeting.host.v1\x00"
  || host_id.bytes (16 B)
  || method_upper_ascii + b"\x00"        # "POST" | "GET" | "DELETE"
  || url_path_ascii + b"\x00"            # e.g. "/v1/meetings/sessions/<uuid>/chunks" (no query)
  || timestamp_utf8 + b"\x00"
  || nonce_utf8 + b"\x00"
  || sha256(raw_request_body_bytes) (32 B) # sha256(b"") for empty / GET / DELETE
  ```
- **Fail-closed order & consent (`S4`, `H1`):**
  1. Validate `X-Xuna-Host-Id`, `X-Xuna-Timestamp` (`±300s`), `X-Xuna-Nonce`, and `X-Xuna-Signature` shape (`403 meeting_host_unauthorized` on failure).
  2. Look up `host = await hosts.get_host(host_id)`; reject missing or non-`ACTIVE` host (`403 meeting_host_unauthorized`).
  3. Enforce `require_consent(consent_repo, host.owner_id, ConsentClass.CONVERSATION_VOICE)` (`U3V`) **before** reading chunk audio bytes or invoking `SpeechRecognizer` / `TextGenerator` (`403 consent_required` when disabled).
  4. Verify ECDSA P-256 signature over the canonical preimage (including `sha256(body)`); on chunk uploads (`POST /v1/meetings/sessions/{id}/chunks`), preflight header/consent/host/clock checks run **before** streaming the bounded `<= 4 MiB` body, and `audio_buffer` is zeroed in `finally:` on every path. Invalid signature records `AuditAction.HOST_REJECTED` and returns `403 meeting_host_unauthorized`.
  5. Consume `(host.host_id.value, sha256(sig_bytes))` in `ArtifactTicketReplayGuard` (`409 meeting_host_replayed` on replay).
  6. Bind resolved `owner_id = host.owner_id`; accessing another owner's `sessionId` returns `404 not_found`.

---

### 2. Backend Meeting v2 Wire Contract (100% Backward Compatible with W5-3)

All JSON schemas use Pydantic `ConfigDict(extra="forbid", frozen=True, strict=True)` and camelCase wire keys. Zero audio bytes, transcripts, bookmark notes, or minutes are written to PostgreSQL, disk, `idempotency_keys`, or logs (`S4`).

#### 2.1 `X-Meeting-Chunk-Meta` Extension (`track`)
- Existing W5-3 fields (`schemaVersion`, `chunkIndex`, `codec`, `durationSeconds`, `offsetStartSeconds`, `offsetEndSeconds`) remain unchanged.
- **New optional field:** `track: Literal["owner_mic", "remote_audio", "mixed"] | None = None` (`MeetingTrack` `StrEnum`).
  - Omitted or `null` defaults to `"mixed"` (100% W5-3 compatibility).
  - Any other value fails validation with `422 validation_failed` (`X-Meeting-Chunk-Meta`).
- **Dual-track timeline & 90-minute cap semantics:**
  - `chunkIndex` remains globally monotonic (`0, 1, 2, ...`) across the session (`409 meeting_chunk_sequence_conflict` on mismatch).
  - `last_offset_end_seconds` and cumulative `duration` are tracked **per `MeetingTrack`** (`owner_mic`, `remote_audio`, `mixed`) so parallel dual-track chunks covering the same `[0.0, 45.0]` window progress cleanly without false `offsetStartSeconds` conflicts or premature 90-minute (`5400s`) cap exhaustion (`session.total_session_seconds = max(duration_by_track.values()) <= 5400.0`).
- **Response (`MeetingChunkResponse` & `MissingSegmentResponse`):** add `track: Literal["owner_mic", "remote_audio", "mixed"] = "mixed"` (additive, backward compatible).
- **Timeline speaker labels (`S6`):**
  - `owner_mic` -> `[t=MM:SS-MM:SS] [Bạn] ...` (`vi`) / `[You] ...` (`en`)
  - `remote_audio` -> `[t=MM:SS-MM:SS] [Phía đối tác] ...` (`vi`) / `[Remote] ...` (`en`)
  - `mixed` -> `[t=MM:SS-MM:SS] ...` (unchanged from W5-3)

#### 2.2 `POST /v1/meetings/{session_id}/marks` — Bookmark Marker
- **Auth & Consent:** `RequireMeetingCaller` + active `U3V` (`403 consent_required`).
- **Request (`CreateMeetingMarkRequest`):**
  ```json
  {
    "schemaVersion": 1,
    "offsetSec": 125.5,
    "note": "Chốt ngân sách Q2"
  }
  ```
  - `offsetSec`: finite `float | int` (rejecting `bool`, `NaN`, `Inf`), `0.0 <= offsetSec <= 5400.0` (`422 validation_failed`).
  - `note`: optional `str | None = None` (`max_length=240`; stripped; control chars rejected/stripped; empty -> `None`). Treated as untrusted text inside `<untrusted_meeting_transcript>` (`S6`).
- **Bounds & Lifecycle:** Unknown/other-owner `session_id` -> `404 not_found`; expired -> `410 meeting_session_expired`; finalizing -> `409 meeting_session_already_finalizing`; max `200` marks per session (`422 meeting_marks_limit_exceeded`).
- **Response `201 Created` (`CreateMeetingMarkResponse`):**
  ```json
  {
    "schemaVersion": 1,
    "markId": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "sessionId": "550e8400-e29b-41d4-a716-446655440000",
    "offsetSec": 125.5,
    "timestampLabel": "02:05",
    "note": "Chốt ngân sách Q2",
    "markCount": 1
  }
  ```

#### 2.3 `GET /v1/meetings/{session_id}/recap` — Rolling Recap (Last 3 Minutes)
- **Auth & Consent:** `RequireMeetingCaller` + active `U3V` (`403 consent_required`). Releases DB session before LLM call.
- **Query:** `windowSeconds: int = Query(default=180, ge=30, le=300)` (default `180s`).
- **Behavior (`S4`, `S6`, `H1`, `H2`):**
  - Selects segments/marks overlapping `[max(0.0, latest_end - windowSeconds), latest_end]`.
  - If `0` transcribed segments exist in the window (or session), fails closed with **`422 meeting_no_transcribed_audio`** (never calls LLM or fabricates recap).
  - Wraps windowed timeline in `<untrusted_meeting_transcript>` (`S6`), invokes `TextGenerator` with **`tools=()`**, wipes all intermediate prompt/timeline buffers in `finally:` (`S4`).
  - Malformed LLM JSON fails closed with `502 meeting_recap_generation_failed`; missing/unavailable LLM returns `503 provider_unavailable`.
- **Response `200 OK` (`MeetingRecapResponse`):**
  ```json
  {
    "schemaVersion": 1,
    "sessionId": "550e8400-e29b-41d4-a716-446655440000",
    "windowStartSeconds": 420.0,
    "windowEndSeconds": 600.0,
    "segmentCount": 4,
    "bookmarkCount": 1,
    "partial": false,
    "summary": "...",
    "highlights": ["..."],
    "openQuestions": ["..."]
  }
  ```

#### 2.4 `FinalizeMeetingRequest` (`template`), 4 Lenses & Map-Reduce
- **4 Lenses (`MeetingTemplate` `StrEnum` in `templates.py`, strictly `H5`-clean):**
  - `general` (default when `template` is omitted/`null` — standard structured minutes, 100% W5-3 compatible)
  - `executive` (strategic summary, decisions, blockers, executive action ownership)
  - `technical` (architecture/engineering decisions, trade-offs, system constraints, open technical risks)
  - `action_focused` (deliverables, owners, due dates, dependencies, `[BOOKMARK]` follow-ups)
- **`FinalizeMeetingRequest`:** adds optional `template: Literal["general", "executive", "technical", "action_focused"] | None = None`.
- **`FinalizeMeetingResponse`:** preserves all W5-3 fields and adds `template`, `bookmarkCount: int = 0`, `mapReduceUsed: bool = False`.
- **Map-Reduce (`map_reduce_synthesizer.py`):**
  - Activates automatically when `duration_seconds > 1200.0` (`> 20 min`) or `len(transcript_segments) > 20`.
  - Partitions chronological timeline into `~15 min` (`900s`) chapters; Map calls (`tools=()`, `<untrusted_meeting_transcript>`) extract chapter summaries while preserving `[MM:SS]`, `[BOOKMARK]`, and `[Bạn]`/`[Phía đối tác]` labels; Reduce merges chapters + deterministically verifies/appends every `[BOOKMARK]` so **100% of bookmarks survive 60–90 minute synthesis**. All intermediate buffers are cleared in `finally:` before `store.remove_and_wipe(session_id)` (`S4`).

---

### 3. Desktop Windows WASAPI Loopback & `S10` Contract

- **Native C++ (`desktop/windows/runner/xuna_audio_loopback.h`, `<= 450` LOC):**
  - Dual-capture threads using Windows SDK WASAPI (`eRender` + `AUDCLNT_STREAMFLAGS_LOOPBACK` for `remote_audio`; `eCapture` for `owner_mic`).
  - Pure C++ downmix to mono + linear resample to `16 kHz` `PCM16` + 44-byte `RIFF/WAVE` chunk encoding in RAM (`<= 4 MiB`, `45–60s` per window).
  - Fails closed with explicit error code (e.g. `loopback_mic_unavailable`, `loopback_render_unavailable`) if an endpoint cannot initialize (`H1`/`H2`).
  - `SecureZeroMemory` RAII wipe on every buffer after drain, stop, cancel, or object destruction (`S4`/`S10`).
- **Desktop Controller, Always-On-Top Pill & Spool (`desktop/lib/features/meetings/`):**
  - Pre-capture `U3V` consent reminder before starting capture (`S4`/`S10`).
  - Always-On-Top non-dismissible Recording Pill (`desktop/lib/features/meetings/widgets/desktop_recording_banner.dart`, `<= 250` LOC; `window_manager` `setAlwaysOnTop(true)` while active, zero close/hide bypass) showing elapsed timer, track status, `[BOOKMARK]` action/hotkey, Rolling Recap trigger, Stop & Template selector, and Cancel.
  - `AudioChunkSpool` (`audio_chunk_spool.dart`): bounded local retry queue (`<= 5` chunks total) that immediately deletes/zeroes each chunk upon server `200 OK` ack, on cancel, on startup sweep, and on app exit (`S4`/`S10`).

---

### 4. Mobile Meeting v2 Contract (`mobile/lib/features/meetings/`)

- **Bookmark & Template Picker:**
  - `MeetingBookmarkButton` (`meeting_bookmark_button.dart`) visible during active capture -> `POST /v1/meetings/{id}/marks` with live `elapsedSeconds`.
  - `MeetingTemplatePicker` (`meeting_template_picker.dart`) lets the owner select one of the 4 Lenses templates (`general`, `executive`, `technical`, `action_focused`) before/on finalize (`FinalizeMeetingRequest.template`).
- **Chunk Retry Queue (`meeting_chunk_retry_queue.dart`):**
  - Bounded local retry queue capped at **`<= 5` chunks**; if the queue is full on prolonged offline outage, stops accepting silent drops and surfaces an honest error (`H1`). Immediately deletes queued local chunk files upon server `200 OK` ack, on cancel, or on startup orphan sweep (`S4`).
- **Action Item Activator (`meeting_action_activator.dart`, `D6`):**
  - One-tap on any `MeetingActionItem` presents two explicit **owner-confirmable proposals** (never auto-persisting or auto-executing `D6`):
    1. **Create Schedule Proposal (`ScheduleProposalCard`):** builds an untrusted `ScheduleDraftProposal` and hands it to `offerScheduleProposalToHome` — persisted via `POST /v1/schedules` ONLY when the owner explicitly taps Confirm.
    2. **Propose Memory Candidate (`MemoryCandidate`):** submits `POST /v1/memory-candidates` with `source: "meeting"` and `status: awaiting_owner_confirmation` (never auto-confirmed or committed to device without owner confirmation).

## Honest Limitations (`Rule H6 / H8`)

1. **Windows-only loopback in `W6-3`:** `macOS` `ScreenCaptureKit` loopback is intentionally separated into `W6-3b`; non-Windows desktop hosts fail closed with `loopback_unsupported_platform`.
2. **Volatile process-memory sessions (`S4`):** Inherited from `ADR-0024` — zero DB/disk persistence for meeting audio, marks, or transcripts.
3. **Physical mic+speaker live verification deferred to Stage 2:** The Stage 0 MSVC spike machine had a live render endpoint (`48 kHz stereo float`, `hr=0x0`) and no attached microphone (`hr=0x80070490`), so end-to-end dual-track Windows 11 speech capture requires physical audio I/O verification in Stage 2.

## Consequences

- `backend/` extends `modules/meetings/` with `templates.py`, `map_reduce_synthesizer.py`, `live_recap.py`, and `api/host_auth.py` with `0` DB migrations, `0` changes to `main.py`, `workflows.py`, `orchestrator.py`, or `pyproject.toml`.
- `desktop/` adds `windows/runner/xuna_audio_loopback.h` and `lib/features/meetings/` (`<= 450/250/350/75/12`, `+0` baseline growth) with `0` changes to `pubspec.yaml` or `packages/xuna_xtp/`.
- `mobile/` extends `features/meetings/` with bookmarks, 4 templates, `<= 5`-chunk retry queue, and `D6` action-item activation with `0` changes to `pubspec.yaml`.
