# ADR-0039c — Hands-Free Desk Voice Engine: Cách 1 (PC Offline Wake-Word + VAD + Barge-in) (`W7-6c`, `S17`)

- **Date:** 2026-12-03
- **Status:** Approved (`W7-D9`, `W7-D10`, `S4`, `S17`, `H1–H10`, `T1–T6`, 2026-12-02); Contract Locked for Phase `W7-6c`
- **Extends:** [ADR-0031](ADR-0031-zero-knowledge-e2ee-relay-and-embodied-desk-loop.md), [ADR-0039b](ADR-0039b-full-duplex-voice-barge-in-voiceprint-and-tiered-approval.md)
- **Related rules:** [XUNA_HONEST_CODE_RULES.md](../architecture/XUNA_HONEST_CODE_RULES.md) (`H1–H10`), [XUNA_CODE_STANDARDS.md](../architecture/XUNA_CODE_STANDARDS.md), [XUNA_SECURITY_AND_TEAMWORK_RULES.md](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) (`S4`, `S17`, `T1–T6`), [desktop/AGENTS.md](../../desktop/AGENTS.md), [XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](../roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md)

---

## 1. Context

Phase `W7-6c` delivers **Approach 1 (Cách 1)** of XUNA's hands-free voice experience (`W7-D10`): a Windows Desktop offline wake-word, voice activity detection (VAD), and full-duplex barge-in engine using the PC microphone and speakers, wired directly into the `/v1/voice` WebSocket protocol and ESP32-S3 USB-Serial LCD bridge (`Esp32VoiceFaceBridge`) locked in `W7-6b` ([ADR-0039b](ADR-0039b-full-duplex-voice-barge-in-voiceprint-and-tiered-approval.md)), with zero soldering and zero firmware framework changes.

Per owner approval (`H9`, 2026-12-02), this phase introduces **zero new dependencies**, **zero database migrations**, and **zero changes** to `backend/`, `mobile/`, `firmware/`, `xuna_xtp/`, XTP v1 contract/fixtures, or any `code_budget_baseline.json`. All new audio capture/playback, wake-word DSP, VAD, WebSocket session coordination, and non-hideable mic indicator UI live cleanly inside `desktop/`.

---

## 2. Scope & Zero-Diff Boundaries (`W7-6c`)

- **Dependencies (`0` diff):** `desktop/pubspec.yaml`, `desktop/pubspec.lock`, `desktop/packages/xuna_xtp/pubspec.yaml`, `backend/pyproject.toml`, `mobile/pubspec.*`, and `firmware/platformio.ini` remain at **`0` diff**.
- **Database migrations (`0` diff):** Alembic head remains at `0035_owner_voiceprints.py`.
- **Zero-diff repositories & contracts:**
  - `backend/`, `mobile/`, `firmware/`: **`0` diff**.
  - `desktop/packages/xuna_xtp/`, `docs/architecture/XUNA_XTP_V1_CONTRACT.md`, `backend/tests/fixtures/xtp/`, `desktop/packages/xuna_xtp/test/fixtures/xtp/`: **`0` diff**.
  - All `code_budget_baseline.json` files: **`0` growth** (`+0` LOC / `+0` CC on every legacy entry). `XunaHostChannel`, `FakeXunaHostChannel`, and `desktop_agent_controller.dart` stay at **`0` diff**.
- **Code budgets (`desktop/`):**
  - Non-UI files `<= 450` LOC, UI widget files (`widgets/`) `<= 250` LOC, classes `<= 350` LOC, functions `<= 75` LOC, McCabe CC `<= 12`; non-UI Dart files import zero Flutter widget libraries.
  - `xuna_host_plugin.cpp` `<= 798` LOC (`+2` lines max: `#include "xuna_win_desk_voice.h"` + 1-line `TryHandleDeskVoiceMethod`, cleanup via static `DeskVoiceCleanupGuard`), `main.dart` `<= 450` LOC & `main()` `<= 149` LOC, `desktop_agent_window.dart` `<= 250` LOC, `DesktopTrayService.initialize` `<= 77` LOC (`0` growth).
- **Deferred / Out of Scope:** Standalone ESP32-S3 `INMP441 + MAX98357A` I2S hardware voice (`W7-8` / `ADR-0040`), ONNX wake-word runtime swap (handled via `OfflineWakeWordEngine` interface), and non-Windows Desktop audio capture/playback (fails closed with `desk_voice_unsupported_platform`).

---

## 3. Contract Decisions

### 3.1 Windows WASAPI + Media Foundation Native Bridge & `DeskAudioChannel` (`H1`, `H2`, `H6`)

1. **Native C++ Bridge (`desktop/windows/runner/`):**
   Split across two headers within budget (`<= 450` LOC each, `namespace xuna_win`):
   - **`xuna_win_desk_voice_capture.h`:**
     - `DeskVoiceCaptureEngine`: captures default console mic (`IMMDeviceEnumerator::GetDefaultAudioEndpoint(eCapture, eConsole, ...)` + `IAudioClient` `AUDCLNT_SHAREMODE_SHARED`), downmixes to mono float, linearly resamples to `16000` Hz `int16_t` PCM16 (matching `xuna_audio_loopback.h` invariants without modifying `xuna_audio_loopback.h`), slices exact `frame_samples` (`sample_rate * frame_ms / 1000`, default `320` samples = `640` B per `20 ms` frame) into a bounded ring queue (`kDeskVoiceMaxQueuedFrames = 150`, `3 s` max RAM; drops oldest on overflow and increments `dropped_frames`), wipes scratch and buffered PCM with `SecureZeroMemory` on `PollFrames` and `Stop`.
     - `DecodeAudioBytesToPcm`: includes `<mfapi.h>`, `<mfidl.h>`, `<mfreadwrite.h>`, `<mferror.h>`, `<shlwapi.h>` and links `mfplat.lib`, `mfreadwrite.lib`, `mfuuid.lib`, `shlwapi.lib`; initializes Media Foundation via ref-counted / `std::call_once` / atomic-guarded `MFStartup(MF_VERSION, MFSTARTUP_NOSOCKET)` paired with `MFShutdown()` in `ShutdownDeskVoiceEngine()`; handles `pcm16` directly, `wav` (RIFF/WAVE header or MF fallback), and `mp3`/encoded bytes via `SHCreateMemStream` -> `MFCreateMFByteStreamOnStream` -> `MFCreateSourceReaderFromByteStream` outputting `MFAudioFormat_PCM` (`16`-bit). Enforces `<= 4 MiB` input cap, RAII cleanup, and `SecureZeroMemory` on temporary decoded buffers on error/stop.
   - **`xuna_win_desk_voice.h`:**
     - `DeskVoicePlaybackEngine`: WASAPI `eRender` (`eConsole`) `IAudioClient` + `IAudioRenderClient` with `std::atomic<uint64_t> active_generation{0}`, `std::atomic<uint64_t> min_allowed_generation{0}`, `std::atomic<bool> playing{false}`, and `HANDLE stop_event`. `PlayAudio` rejects `generation < min_allowed_generation` immediately (`started: false`, `errorCode: 'stale_generation'`). `StopPlayback(optional_min_generation)` raises `min_allowed_generation`, signals `stop_event`, immediately invokes `IAudioClient::Stop()` + `IAudioClient::Reset()` (`< 50–100 ms` silence on `barge_in` or `E-Stop`), joins the worker, and wipes decoded PCM with `SecureZeroMemory`.
     - `TryHandleDeskVoiceMethod` (dispatched from `xuna_host_plugin.cpp` worker thread):
       - `deskVoiceStartCapture` -> `{active, sampleRate, channels, frameSamples}` or error (`mic_unavailable`, `desk_voice_capture_already_active`, `desk_voice_init_failed`)
       - `deskVoicePollCapture` -> `{active, frames: EncodableList<Uint8List>, droppedFrames, errorCode, errorMessage}`
       - `deskVoiceStopCapture` -> `{stopped: true}`
       - `deskVoicePlayAudio` -> `{started, generation}` or error (`speaker_unavailable`, `playback_decode_failed`, `invalid_audio_payload`)
       - `deskVoiceStopPlayback` -> `{stopped: true, generation}`
       - `deskVoicePlaybackStatus` -> `{playing, generation}`
     - `ShutdownDeskVoiceEngine()` + static/inline `DeskVoiceCleanupGuard` destructor cleanup.
2. **Dart Channel Client (`desktop/lib/features/voice_desk/desk_audio_channel.dart`):**
   - Standalone MethodChannel client targeting `'xuna/host'` directly (keeping `XunaHostChannel` and `FakeXunaHostChannel` at `0` diff).
   - Exports `Int16List pcm16BytesToInt16List(Uint8List bytes)` (zero-copy when `offsetInBytes.isEven && lengthInBytes.isEven`; aligned copy when unaligned).
   - Non-Windows platforms fail closed with `XunaHostChannelException(status: XtpStatus.unsupported, errorCode: 'desk_voice_unsupported_platform')`. Maps `MissingPluginException` -> `desk_voice_plugin_unavailable`, `TimeoutException` -> `deadline_exceeded`, and validates non-empty `audioBytes <= 4 MiB` before native invoke.

### 3.2 Pluggable `OfflineWakeWordEngine` & `MfccTemplateWakeWordEngine` (`S17`, `H1`, `H6`)

- **Interface (`desktop/lib/features/voice_desk/desk_wake_word_engine.dart`):**
  - `OfflineWakeWordEngine` exposes `engineId`, `wakePhrase`, `isConfigured`, `checkAvailability() -> WakeWordAvailability`, `processFrame(Int16List pcm16, {required int sampleRate, required int timestampMs}) -> WakeWordDetection?`, and `reset()`, allowing future ONNX adapter replacement without touching VAD or session layers.
- **Profile Persistence (`WakeWordProfileStore`):**
  - Reads/writes `%APPDATA%\XUNA\wake_word_profile.json` (`schemaVersion: 1`, `phrase`, `sampleRate`, `templates`, `threshold`). Missing, empty, or malformed profiles yield `null` and fail closed (`wake_word_model_not_configured`, `H1`/`H2`).
- **Default Implementation (`MfccTemplateWakeWordEngine`):**
  - `engineId = 'mfcc_template_dtw_v1'`, default `wakePhrase = 'Xuna ơi'`. `isConfigured` is `true` iff `templates.isNotEmpty` and every template passes finite/dimension validation (`numCepstral == 13`, length `10..150` frames).
  - When `!isConfigured`: `checkAvailability()` returns `ready: false` (`wake_word_model_not_configured`), `processFrame()` always returns `null` (zero "always-match" stubs), and **zero network connections or bytes** are emitted.
  - Pure-Dart offline DSP (`0` network, `0` `dart:io` in inference): `25 ms` Hamming window (`400` samples at `16 kHz`) at `20 ms` (`320`-sample) hop, `0.97` pre-emphasis, `512`-point real-input radix-2 FFT, 20 triangular Mel filterbanks (`100 Hz..7600 Hz`), log power, DCT-II `c1..c13` (CMVN), RMS energy gate (`minTriggerRms = 280.0`), `75`-frame (`~1.5 s`) sliding window, subsequence DTW / normalized cosine similarity `>= threshold` (default `0.78`), and `cooldownMs = 1500`. Includes `enrollTemplatesFromPcm16(...)` for owner enrollment and deterministic tests.

### 3.3 Offline Energy/Spectral VAD & Barge-in (`DeskVadBargeIn`, `S17`)

- **File:** `desktop/lib/features/voice_desk/desk_vad_barge_in.dart` (pure Dart).
- **`DeskVadConfig` defaults & invariants:**
  - `sampleRate = 16000`, `frameMs = 20`, `speechRmsThreshold = 450.0`, `silenceRmsThreshold = 220.0`, `bargeInRmsThreshold = 650.0`.
  - Speech onset: `speechFramesRequired = 3` (`60 ms`); hangover: `silenceHangoverFrames = 30` (`600 ms`); barge-in: `bargeInFramesRequired = 4` (`80 ms`); speech-band zero-crossing rate guard (`0.02 <= zcr <= 0.45`).
  - `listeningSilenceTimeout = Duration(seconds: 10)` (constructor enforces `1s <= timeout <= 12s` per `S17`); `maxUtteranceDuration = Duration(seconds: 30)`.
- **Contract:**
  - `beginListeningWindow(int nowMs)`, `processFrame(Int16List pcm16, {required int timestampMs, required bool isTtsPlaying}) -> DeskVadEvent`, `silenceRemainingSeconds(int nowMs)` (`0..12`), `reset()`.
  - `DeskVadEvent`: `none`, `speechStart`, `speechEnd`, `bargeInTriggered`, `listeningSilenceTimeout`, `maxUtteranceReached`.

### 3.4 `/v1/voice` WS Client, Per-Generation FIFO TTS Queue & `DeskVoiceCredentialStore` (`S4`, `S17`)

1. **Local Credentials (`DeskVoiceCredentialStore` in `desk_voice_models.dart`):**
   - Stores `{token, petId, locale?, voice?}` in `%APPDATA%\XUNA\desk-voice.json` via `AgentPaths.resolve().rootDir` (with injectable `Directory` and `AclProcessRunner` for tests, plus injected provider / `--dart-define` / env `XUNA_VOICE_TOKEN`, `XUNA_VOICE_PET_ID` overrides).
   - Enforces owner-only ACLs matching `GateTokenStore`: POSIX `chmod 0600` and Windows non-shell `icacls <path> /inheritance:r /grant:r <DOMAIN\USER>:(R,W)`.
   - `token` is never logged (`S4`) and never readable/writable via XTP or `HostPolicy`. Missing/invalid credentials fail closed (`voice_auth_not_configured`).
2. **`DeskVoiceWsClient` (`desk_voice_ws_client.dart`):**
   - `deriveVoiceWebSocketUri(Uri hostWsUri)` rewrites path to `/v1/voice` preserving scheme (`ws`/`wss`), host, and port; supports injectable `connector` for deterministic tests.
   - **Zero network bytes before wake-word trigger (`S17`):** WS stays closed in `idleUnarmed`, `armedListeningWake`, `muted`, `stopped`, and `unavailable`.
   - Reuses exact `W7-6b` `/v1/voice` WS contract (`backend` `0` diff): `hello` (`schemaVersion: 1`, `auth.token`, `petId`, `speak: true`, `locale`, `voice`, `audio: {sampleRate: 16000}`, `selfHostId`) -> `hello.ok` -> `listen.start` -> binary PCM16 frames -> `listen.stop` -> `stt.final` -> `turn.commit` (or `voice_approval.submit` with bounded RAM `audioBase64 <= 15 s` / `480,000` B when an `S17` `R3` challenge is active, wiped immediately on submit/cancel/timeout/E-Stop).
   - Tracks `_pendingTtsSeq`, `_pendingTtsCodec` (`mp3` or `wav`/`pcm16`), and `_pendingTtsTurnGeneration`, clearing on `tts.end` and `barge_in.ack`.
3. **`DeskVoiceSession` (`desk_voice_session.dart`, GetX `GetxController`, zero Flutter widget imports):**
   - **`DeskVoicePhase`:** `idleUnarmed`, `armedListeningWake`, `activeListening`, `processingOrSpeaking`, `muted`, `stopped`, `unavailable`.
   - **Fail-closed `arm()`:** checks `EmergencyStopController.isStopped` (`estop_active`), `wakeWordEngine.checkAvailability()` (`wake_word_model_not_configured`), `authProvider()` (`voice_auth_not_configured`), and `audioChannel.startCapture()` (`mic_unavailable` / `desk_voice_unsupported_platform`) before entering `armedListeningWake`.
   - **Poll guard:** `_pollInFlight` prevents stacking native `MethodChannel` calls toward `xuna_host_plugin.cpp` `kMaxPendingCalls = 64`.
   - **Listening Silence Timeout (`<= 12 s`, `S17`):** if no speech onset occurs within `listeningSilenceTimeout`, sends `abort` (`reason: 'silence_timeout'`) + `bye` and closes WS (**never** `listen.stop`), sets ESP32 cue `idle`, and returns to `armedListeningWake` (`0` network bytes).
   - **Per-Generation FIFO TTS Queue & Drain:** enqueues `(seq, bytes, codec, turnGeneration)` only when `phase == DeskVoicePhase.processingOrSpeaking` and `(turnGeneration == null || turnGeneration >= _minAllowedGeneration)`. Drains strictly one chunk at a time while polling `playbackStatus().playing == false`, transitioning to post-reply `activeListening` (`<= 12 s` follow-up) only after BOTH `reply.finished` AND empty queue AND `playbackStatus().playing == false`.
   - **Barge-in (`< 100 ms` local flush):** when VAD emits `bargeInTriggered` during TTS playback, clears the TTS FIFO queue, bumps `_minAllowedGeneration = max(_minAllowedGeneration + 1, (activeTurnGeneration ?? 0) + 1)`, calls `DeskAudioChannel.stopPlayback(minGeneration: _minAllowedGeneration)`, drops stale generation frames locally, sends `barge_in` (`turnGeneration`, `startListening: true`), updates `_minAllowedGeneration` on `barge_in.ack`, enters `activeListening`, and sets ESP32 to `listening` (`0x05`).
   - **Single-COM ESP32 Cue Sharing:** delegates `listening` (`0x05`), `speaking` (`0x06`), and `idle` (`Off`) through existing `Esp32VoiceFaceBridge`, automatically yielding when `0x07` (`voice_code_active`) or `approvalR3` co-sign (`cosign_priority_active`) has priority.
   - **Mute / E-Stop / Disposal:** immediately clears FIFO queue and any `R3` RAM audio buffer, stops playback and capture, sends `abort` + closes WS, clears ESP32 cues, and updates `onAlwaysOnTopChanged`.

### 3.5 Non-Hideable Mic Pill & Tray/Window Lifecycle (`S4`, `S17`)

- **`DeskVoicePillOverlay` (`desktop/lib/features/voice_desk/widgets/desk_voice_pill_overlay.dart`, `<= 250` LOC):**
  - Renders **no close, hide, or dismiss button** whenever `phase != DeskVoicePhase.idleUnarmed` (`S4`, `S17`).
  - Displays honest Vietnamese status copy matching `H6` (never claims listening when `muted` or `unavailable`; surfaces `errorCode` when `unavailable`), with deterministic keys (`deskVoicePillKey`, `deskVoiceStatusBadgeKey`, `deskVoiceMuteBtnKey`, `deskVoiceEstopBtnKey`, `deskVoiceArmBtnKey`, `deskVoiceDisarmBtnKey`, `deskVoiceBargeInBtnKey`, `deskVoiceErrorBannerKey`).
- **Window & Tray Enforcement (`desktop_voice_wiring.dart`, `desktop_agent_window.dart`, `desktop_tray_service.dart`, `main.dart`):**
  - `DesktopTrayService.onWindowClose()` and `onWindowMinimize()` keep/restore window visibility whenever `DeskVoiceSession.isMicCaptureActive` is `true`; `onAlwaysOnTopChanged` keeps the window/pill visible above other windows while active; `DesktopTrayService._shutdownAndExit()` awaits `DeskVoiceSession.dispose()` before `exit(0)`.

---

## 4. Consequences

- **Hands-Free Privacy & Zero Network Idle (`S17`):** Wake-word detection runs strictly offline in RAM with zero network bytes before trigger, non-hideable mic visibility (`S4`/`S17`), and fail-closed startup when mic, profile, or credentials are missing (`H1`/`H2`).
- **Zero Cross-Repo Churn (`T2`, `T3`):** `backend/`, `mobile/`, `firmware/`, `xuna_xtp/`, `pubspec.*`, Alembic `0035`, and all `code_budget_baseline.json` stay untouched while reusing `W7-6b`'s `/v1/voice` WS and USB-Serial `XUS1` protocols.
- **Swappable Wake-Word Adapter:** `OfflineWakeWordEngine` isolates the default `MfccTemplateWakeWordEngine` so a future ONNX wake-word engine can be plugged in without rewriting VAD, audio bridge, or session orchestration.
