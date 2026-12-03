# ADR-0045: Production Audio AEC (Win NLMS + Mac `VoiceProcessingIO`), macOS `ScreenCaptureKit` (`W6-3b`) & Neural Voice Adapters (`W8-3`)

- **Date:** 2026-12-03
- **Status:** Approved (`W8-D1`, `W8-D5`, `S4`, `S10`, `S17`, `H1–H10`, `T1–T6`) — Stage 0 Contract Lock
- **Extends:** [ADR-0029](ADR-0029-dual-source-meeting-copilot-and-wasapi-loopback.md), [ADR-0039b](ADR-0039b-full-duplex-voice-barge-in-voiceprint-and-tiered-approval.md), [ADR-0039c](ADR-0039c-hands-free-desk-voice-engine.md)
- **Plan reference:** [XUNA Wave 8 Plan — Phase `W8-3`](../roadmap/XUNA_WAVE8_APEX_OS_PLAN_2026-12-03.md)

---

## 1. Context

Three production audio gaps remain after Wave 6 (`W6-3` Windows WASAPI meeting loopback) and Wave 7 (`W7-6b` pure-Python `spectral_mfcc_v1` voiceprint, `W7-6c` Windows hands-free Desk Voice):

1. **Acoustic echo & false barge-in on Windows (`W7-6c`):** Without Acoustic Echo Cancellation (AEC), XUNA's own TTS speaker output feeds back into the desktop microphone and can falsely trigger `DeskVadBargeIn` or corrupt follow-up ASR.
2. **macOS production audio parity (`W6-3b` & `W7-6c`):** macOS currently fails closed for both Meeting Copilot system-audio loopback (`W6-3b` deferred `ScreenCaptureKit`) and full-duplex hands-free Desk Voice (`AVAudioEngine` + Apple hardware `VoiceProcessingIO` AEC).
3. **Production neural voice upgrade path without mandatory binary bloat (`W8-D5`):** Both Backend speaker verification (`VoiceprintVerifierPort`) and Desktop offline wake-word detection (`OfflineWakeWordEngine`) need clean, integrity-pinned local ONNX adapters that activate automatically when a verified local model + runtime exist, fail closed on manifest/SHA-256 tampering (`H1`), and fall back honestly with transparent engine/fallback metadata (`H6`) when optional ONNX runtimes are not installed.

---

## 2. Scope & Freeze Invariants (`T2`, `W8-D5`, `H9`)

- **Database migration:** `0` new Alembic migrations (Alembic HEAD remains at `0037_desktop_delegated_sessions.py`).
- **Zero new dependencies (`W8-D5`, `H9`):** `0` changes to `backend/pyproject.toml`, `desktop/pubspec.*`, `desktop/packages/xuna_xtp/pubspec.*`, `mobile/pubspec.*`, and `firmware/platformio.ini`.
- **Zero-Diff guards:**
  - `firmware/` (`0` diff)
  - `desktop/packages/xuna_xtp/` (`0` diff)
  - `docs/architecture/XUNA_XTP_V1_CONTRACT.md` (`0` diff)
  - `13/13` XTP fixtures in `backend/tests/fixtures/xtp/` and `desktop/packages/xuna_xtp/test/fixtures/xtp/` (`0` diff)
  - `backend/src/xuna_backend/modules/actions/application/workflows.py` (`0` diff)
  - `backend/src/xuna_backend/modules/actions/application/orchestrator.py` (`< 50` net LOC; target `0` diff)
  - `+0` baseline growth across every `code_budget_baseline.json` (including `desktop/windows/runner/xuna_host_plugin.cpp` `<= 798` LOC and `desktop/macos/Runner/XunaHostPlugin.swift` `handle` CC `<= 28`).
- **Code budgets (`XUNA_CODE_STANDARDS.md`):** File `<= 450` LOC (Flutter UI `<= 250` LOC), Class `<= 350` LOC, Function `<= 75` LOC, Cyclomatic Complexity `<= 12`.
- **Honest platform boundary (`H8`):** macOS Swift `ScreenCaptureKit` and `VoiceProcessingIO` files (`XunaHostPlugin+MacAudioAec.swift`, `XunaHostPlugin+MacScreenCaptureAudio.swift`, `RunnerAudioTests.swift`) are authored and statically checked against code budgets during `W8-3` on Windows 11; real Xcode compilation and macOS execution occur on real Mac hardware in `W8-6`. Backend `onnxruntime` is not installed in the default `0`-dep environment; ONNX inference is tested via deterministic injected/mocked runtime sessions plus real manifest/SHA-256 verification.

---

## 3. Contract Decisions

### 3.1 Local ONNX Model Manifest with SHA-256 Pin (Shared Philosophy: Backend + Desktop)

Neither Backend nor Desktop may ever download ONNX model files or manifests over the network (`0` hidden downloads, `S4`/`S17`). All neural models are loaded exclusively from local disk via a strict JSON manifest (`schemaVersion: 1`, max `64 KiB`):

#### Backend Voiceprint Manifest
```json
{
  "schemaVersion": 1,
  "model_id": "speaker-ecapa-v1",
  "engine_id": "onnx_neural",
  "model_file": "speaker_ecapa.onnx",
  "sha256": "<64 lowercase hex characters>",
  "input_sample_rate_hz": 16000,
  "embedding_dim": 192,
  "threshold": 0.72
}
```

#### Desktop Offline Wake-Word Manifest
```json
{
  "schemaVersion": 1,
  "model_id": "xuna-wake-v1",
  "engine_id": "onnx_neural_wake_v1",
  "model_file": "xuna_wake.onnx",
  "sha256": "<64 lowercase hex characters>",
  "input_sample_rate_hz": 16000,
  "wake_phrase_id": "xuna_oi",
  "wake_phrase": "Xuna ơi",
  "threshold": 0.75
}
```

#### Mandatory Integrity, Anti-Traversal & Fail-Closed Rules (`H1`, `H6`)
1. **Path Traversal & Symlink Containment:**
   - `model_file` MUST be a relative path with `.onnx` suffix, zero NUL bytes, zero drive prefixes, zero leading `/` or `\`, and zero `..` segments.
   - Both the allowed root directory (explicit `models_dir` or manifest parent dir) and the target `.onnx` file MUST be resolved via canonical real-path resolution; the resolved model path MUST stay strictly inside the resolved root directory and refer to a regular file (`<= 256 MiB`).
2. **TOCTOU-Safe Byte-for-Byte SHA-256 Pinning:**
   - Read the `.onnx` file once from disk, compute its `SHA-256` hex digest over the exact bytes read, and verify against `manifest.sha256` using constant-time comparison (`hmac.compare_digest` in Python; constant-time byte loop in Dart).
   - On Backend, pass the already-verified in-memory `bytes` directly to `onnxruntime.InferenceSession(model_bytes, ...)` so the file cannot be swapped between verification and load.
   - On Desktop, verify `SHA-256` before spawning the local worker subprocess (`runInShell: false`, minimal sanitized environment, `0` network access) and pass `--expected-sha256` so the worker can re-check if desired.
3. **Tampering vs Unconfigured/Missing Runtime Distinction (`H1` vs `H6`):**
   - **Tampering / Integrity Failure -> FAIL CLOSED (NEVER fallback silently!):**
     - If a manifest path IS configured and the manifest is missing, unreadable, invalid JSON/schema, `model_file` escapes root, `.onnx` is missing/oversized, or `SHA-256` mismatches:
       - Backend raises `VoiceprintModelIntegrityError` (error code `voiceprint_model_integrity_failed`, HTTP `503` on voiceprint routes). Integrity check runs **even when `onnxruntime` is not installed**, ensuring tampered artifacts are never masked by fallback.
       - Desktop `OnnxExternalWakeWordAdapter.checkAvailability()` returns `ready: false`, `errorCode: 'wake_word_model_integrity_failed'` and refuses to arm or fall back to `MfccTemplateWakeWordEngine`.
   - **Not Configured or Optional Runtime Missing -> Honest Fallback (`H6`):**
     - Backend: when `XUNA_VOICEPRINT_ONNX_MANIFEST` is unset (or when manifest + SHA-256 are valid but `importlib.util.find_spec("onnxruntime") is None`), Backend activates `DefaultSpectralVoiceprintVerifier` (`activeEngineId = "spectral_mfcc_v1"`) and records honest `configuredEngineId` + `fallbackReason` (`"onnxruntime_not_installed"` or `"model_not_configured"` or `None`).
     - Desktop: when manifest + SHA-256 are valid but the local ONNX worker runtime is unavailable, Desktop may fall back to `MfccTemplateWakeWordEngine` (if a valid MFCC profile exists) while honestly reporting `activeEngineId = "mfcc_template_dtw_v1"`, `configuredEngineId = manifest.engineId`, and `fallbackReason = "onnx_worker_unavailable"`.

---

### 3.2 Backend Voiceprint Config, Status Transparency & Benchmark CLI

- **New optional env vars (`core/voiceprint_config.py`, `core/config.py`, default empty/auto):**
  - `XUNA_VOICEPRINT_ENGINE`: `"auto" | "spectral_mfcc_v1" | "onnx_neural"` (default `"auto"`).
  - `XUNA_VOICEPRINT_ONNX_MANIFEST`: local path to JSON manifest (default `""`).
  - `XUNA_VOICEPRINT_ONNX_MODELS_DIR`: optional explicit allowed root directory for `.onnx` files (default `""` -> manifest's parent directory).
- **Backward-compatible `VoiceprintStatusResponse` (`GET /v1/voice/voiceprint`, `POST .../enroll`, `PUT .../settings`):**
  - Retains all existing fields: `schemaVersion`, `enrolled`, `handsfreeR3Enabled`, `engineId`, `embeddingDim`, `sampleCount`, `qualityScore`, `updatedAt`.
  - Adds honest engine transparency fields:
    - `activeEngineId: str` (currently running verifier engine, e.g. `"onnx_neural"` or `"spectral_mfcc_v1"`)
    - `configuredEngineId: str` (configured target engine, e.g. `"onnx_neural"` or `"spectral_mfcc_v1"`)
    - `fallbackReason: str | None = None` (`None` when running configured engine; `"onnxruntime_not_installed"` or `"model_not_configured"` when falling back)
    - `aecEnabled: bool | None = None` (reported only when known from active audio telemetry; `None` when unknown — never fabricated per `H2`/`H6`)
    - `aecEngine: str | None = None` (`"win_nlms_v1"`, `"apple_vpio_hw"`, `"none"`, or `None`)
- **Zero raw audio retention (`S4`):** All PCM16 byte buffers are zeroed via `zero_bytearray` inside `finally:` blocks on both ONNX and spectral paths.
- **Voiceprint Benchmark CLI (`backend/scripts/benchmark_voiceprint.py`):**
  - Read-only CLI measuring FAR, FRR, EER, and optimal cosine threshold across synthetic speakers (`--synthetic-smoke`) or a local read-only WAV directory (`--dataset-dir`). Zero audio files written or retained (`S4`).

---

### 3.3 Desktop Native Audio AEC & macOS `ScreenCaptureKit` Loopback Contract (`xuna/host` MethodChannel)

#### Windows C++ Adaptive NLMS AEC (`desktop/windows/runner/xuna_win_aec.h`)
- Pure C++17, zero external dependencies, compiles under MSVC `/W4 /WX` and standalone test builds.
- `RenderReferenceRingBuffer`: mutex-protected circular buffer (`16 kHz` mono float, `1.0 s` bounded capacity) fed directly by `DeskVoicePlaybackEngine` right before WASAPI render write; wiped via `SecureZeroMemory` on clear/stop/barge-in/E-Stop/destructor (`S4`).
- `NlmsAecProcessor`: normalized LMS adaptive filter (`L = 256` taps default, configurable `64..1024`), double-talk detector (freezes adaptation when near-end speech exceeds echo estimate), weight leakage & finite/clamp stability guards (zero NaN/Inf/divergence), real-time ERLE (`echoReductionDb` in `[0.0, 40.0]` dB, `0.0` when idle), `Reset()` wiping weights and delay line with `SecureZeroMemory`.
- Integrated into `DeskVoiceCaptureEngine` and `DeskVoicePlaybackEngine`; E-Stop (`estopAbort(active: true)`) resets/wipes AEC state immediately.
- **Additive `xuna/host` fields (100% backward-compatible with `ADR-0039c`):**
  - `deskVoiceStartCapture(sampleRate, frameMs, aecEnabled?)` -> `{active, sampleRate, channels, frameSamples, aecEnabled, aecEngine}` (`"win_nlms_v1"` on Windows, `"apple_vpio_hw"` on macOS, `"none"` when disabled).
  - `deskVoicePollCapture()` -> `{active, frames, droppedFrames, errorCode, errorMessage, aecActive, aecEngine, echoReductionDb}`.
  - `deskVoicePlaybackStatus()` -> `{playing, generation, aecActive, aecEngine, echoReductionDb}`.

#### macOS Swift `VoiceProcessingIO` AEC & `ScreenCaptureKit` Loopback (`W6-3b`)
- Split cleanly under `desktop/macos/Runner/` (`<= 450` LOC/file, `<= 75` LOC/func, CC `<= 12`), registered in `Runner.xcodeproj/project.pbxproj`, routed from `XunaHostPlugin.routeDynamicMethod` without increasing `XunaHostPlugin.handle` complexity (`28/28`).
- **`XunaHostPlugin+MacAudioAec.swift`:**
  - Uses `AVAudioEngine` with `inputNode.setVoiceProcessingEnabled(true)` (`aecEngine = "apple_vpio_hw"`) and `AVAudioPlayerNode` attached to `outputNode` for full-duplex hardware AEC.
  - Checks `AVCaptureDevice.authorizationStatus(for: .audio)` before starting; fails closed with `code: "needs_permission"`, `errorCode: "microphone"` (`H1`).
  - Implements canonical methods: `deskVoiceStartCapture`, `deskVoicePollCapture`, `deskVoiceStopCapture`, `deskVoicePlayAudio`, `deskVoiceStopPlayback`, `deskVoicePlaybackStatus` (plus `deskVoiceStopAll`, `deskVoiceStatus`).
  - Wipes RAM audio buffers (`resetBytes`) on stop, barge-in, E-Stop, and `deinit` (`S4`).
- **`XunaHostPlugin+MacScreenCaptureAudio.swift` (`W6-3b` Meeting Copilot):**
  - Guarded by `@available(macOS 13.0, *)` + `ScreenCaptureKit` (`SCShareableContent`, `SCStreamConfiguration` with `capturesAudio = true`, `sampleRate = 16000`, `channelCount = 1`); macOS `< 13.0` fails closed with `unsupported` / `macos_version_unsupported` (`H1`).
  - Checks `CGPreflightScreenCaptureAccess()` -> fails closed `needs_permission` / `screen_recording` (`H1`); when `requireMic == true`, checks microphone TCC -> `needs_permission` / `microphone`.
  - Implements canonical methods used by `MethodChannelAudioLoopbackChannel`: `audioLoopbackStart`, `audioLoopbackPoll`, `audioLoopbackStop` (plus `audioLoopbackStatus`), emitting 16 kHz mono PCM16 WAV chunks (`remote_audio` & `owner_mic`) and wiping all RAM buffers (`resetBytes`) on drain, cancel, stop, E-Stop, and `deinit` (`S4`/`S10`).
- **Dart channel platform support:**
  - `MethodChannelDeskAudioChannel` and `MethodChannelAudioLoopbackChannel` allow `Platform.isWindows || Platform.isMacOS` (while Linux continues to fail closed `*_unsupported_platform` and existing test override constructors remain backward-compatible).
- **`Info.plist`:** Adds `NSMicrophoneUsageDescription` for macOS TCC transparency.

---

### 3.4 Mobile Honest Engine & AEC Transparency UI (`mobile/lib/features/voice/`)

- `VoiceprintStatus` entity and `VoiceprintStatusModel` add optional backward-compatible fields: `activeEngineId`, `configuredEngineId`, `fallbackReason`, `aecEnabled`, `aecEngine`.
- New `VoiceEngineStatusCard` widget (`<= 250` LOC) renders inside `VoiceprintEnrollmentSheet` and `HomeVoiceSettingsSheet`:
  - Shows active voiceprint engine (`onnx_neural` vs `spectral_mfcc_v1`).
  - Displays an honest fallback warning badge + localized reason whenever `fallbackReason != null` (`H6`).
  - Shows AEC status honestly (`aecEnabled == true` with `aecEngine`; `false` -> Off; `null` -> Unknown/not reported — never claiming AEC is active without real telemetry `H2`/`H6`).
- All new copy localized `1:1` across `vi_VN.json`, `en_US.json`, and `locales.g.dart`.

---

## 4. Consequences & Verification Plan (`T5`, `H8`)

- **Windows 11 verification (Tier 1 Phase Gate):**
  - Backend: `ruff`, `mypy src`, `test_architecture.py`, `test_code_budget.py`, `test_voiceprint_*.py`, `test_onnx_voiceprint_verifier.py`, `test_voice_ws_s17_e2e.py`, `benchmark_voiceprint.py --synthetic-smoke`.
  - Desktop: `dart format`, `flutter analyze`, `code_budget_cli.dart --check` (covering Dart, C++, and Swift), `flutter test -j 1` (`architecture_and_budget_test`, `voice_desk/`, `meetings/`), standalone MSVC C++ NLMS AEC verification test measuring synthetic ERLE `>= 10 dB` and double-talk preservation, plus `fvm flutter build windows --debug`.
  - Mobile: `dart format`, `flutter analyze`, `code_budget_cli.dart --check`, `flutter test -j 1` (`architecture_and_budget_test`, `locales_sync_test`, `test/features/voice/`).
  - Cross-repo: `scripts/check_code_health.py --check`.
- **Deferred to `W8-6` on real Mac hardware (`H8`):** Xcode compilation and `RunnerAudioTests.swift` execution for `ScreenCaptureKit` and `VoiceProcessingIO`; live evaluation with real `onnxruntime` + real ONNX speaker/wake-word models once an owner installs them locally.
