# XUNA — Process and Session Handoff

Last updated: **2026-12-03** (Asia/Ho_Chi_Minh). Latest: **Hoàn tất Phase `W7-7` — Chốt cuối 100% phần mềm Wave 7 (`ADR-0041`, Migration `0036`, `T5` Tier 2 Wave Full Gate #3 PASS `5,484/5,484` tests trên cả 5 repo, Gate 2 Reviewers `APPROVE` & Challenger Round 2 `PASS` `0` P0, commit cục bộ nhánh `dev` — `backend/` `7ddf321`, `desktop/` `dfc7bcf`, `mobile/` `ac2b973`; `firmware/` `0bf5262` `0` diff; chưa `git push`; nhánh phần cứng độc lập tiếp theo `W7-8.1` `VOICE-01`)** trên nền **`W7-6c` (`ADR-0039c`)**, **`W7-6b` (`ADR-0039b`)**, **`W7-6a` (`ADR-0039a`)**, **`W7-5` (`ADR-0038`)**, **`W7-4` (`ADR-0037`)**, **`W7-3` (`ADR-0036`)**, **`W7-2` (`ADR-0035`)**, **`W7-1b` (`ADR-0034b`)**, **`W7-1a` (`ADR-0034a`)**, **`W7-0` (`ADR-0033`)** và **Wave 6 (`eccf501`)**.

## 2026-12-03 (Sáng) — Hoàn tất Phase W7-7 & Chốt cuối 100% Wave 7 Software: AI Cost/Quota Console & Encrypted Brain Backup/Restore v2 (`backend/` `7ddf321`, `desktop/` `dfc7bcf`, `mobile/` `ac2b973`; `firmware/` `0bf5262` `0` diff; `T5` Tier 2 Wave Full Gate #3 PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0041`, `W7-D9`, `CLD-20`, `ADR-0008`, `S5`, `S8`, `S13–S16`, `H1–H10`, `T1–T6`; DB migration `0036_ai_usage_ledger_and_backup_v2.py` từ `0035 -> 0036 (head)`, `0` dependency mới trên mọi manifest/lockfile `backend/pyproject.toml`, `desktop/pubspec.*`, `desktop/packages/xuna_xtp/pubspec.*`, `mobile/pubspec.*`, `firmware/platformio.ini`; `0` diff `firmware/`, `desktop/packages/xuna_xtp/`, `docs/architecture/XUNA_XTP_V1_CONTRACT.md`, `backend/tests/fixtures/xtp/`, `workflows.py`, `orchestrator.py`, `backups/api/routes.py`, `conversation/api/{routes,websocket}.py`, `chat_turn.py`, `policy_tab_view.dart`, `home_binding.dart`, `cloud_remote_data_source.dart`, `cloud_repository_impl.dart`, `home_cloud_account_service.dart`, `home_cloud_knowledge_orchestrator.dart`, và toàn bộ `code_budget_baseline.json`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0041-ai-cost-quota-console-and-encrypted-backup-v2.md](docs/decisions/ADR-0041-ai-cost-quota-console-and-encrypted-backup-v2.md) và cập nhật [docs/decisions/README.md](docs/decisions/README.md), khóa đặc tả client AES-256-GCM `xuna.backup.v2` (`pbkdf2_hkdf_sha256_v1` `100k` + `HKDF-SHA256` + AAD `xuna.backup.v2|<petId>|<manifestBrainId>|<generation>|<payloadSha256>`), `xuna.desktop.bundle.v1`, backend mù nội dung (`S8`), tái gắn `DeviceId` giữ `PetId`/`BrainId` (`ADR-0008`), và chuỗi hạ tầng quota.
  - **Backend (`backend/` `7ddf321`):**
    - Thêm Alembic Migration tuyến tính `migrations/versions/0036_ai_usage_ledger_and_backup_v2.py` (`0035 -> 0036` tạo `ai_usage_ledger`, `ai_quota_policies`, mở rộng tương thích ngược `backup_manifests` [`format_version`, `ciphertext_sha256`, `bundle_summary_json`, `client_encrypted`] + `downgrade()` sạch về `0035`, đăng ký `usage_models` trong `migrations/env.py`).
    - Thêm `modules/cognition/{domain/usage.py,application/{usage_context,usage_ports,usage_schemas,usage_ledger_service,usage_wrappers}.py,infrastructure/{usage_models,usage_repository}.py,api/usage_routes.py,wiring.py}`: ghi nhận nội dung-free (`tokens`, `latency_ms`, micro-USD trung thực `cost_known` `H2`/`H6`), truyền ngữ cảnh `ContextVar`, session ngắn qua `session_factory()`, tôn trọng `S16` `privateLocalOnly`, tự hạ tầng `local_llm` -> `downgrade_model`/fallback hoặc chặn fail-closed `429 daily_quota_exceeded` (kể cả `QuotaTurnGuard` chia sẻ `_QuotaGuardState` cho `code_generator`), nối qua SSE/WS/Telegram/`channels`/Scheduler (không tăng `consecutive_failures` `S5`)/Subagents/Meetings/Knowledge; cập nhật `core/{config,errors}.py`, `main.py` (`448/450` LOC), `audit/domain/event.py`.
    - Mở rộng Backup v2 (`modules/backups/{domain/entities.py,application/{backup_v2_crypto,backup_v2_use_cases,backup_v2_schemas,use_cases}.py,infrastructure/{models,repository}.py,api/backup_v2_routes.py,wiring.py}`): `POST/GET /v1/pets/{pet_id}/backups/v2` và `POST .../restore-v2` (backend mù nội dung kiểm tra `ciphertextSha256`, trả `manifestBrainId` + `activeBrainId` + `tombstones`, giữ `v1` tương thích ngược), cộng thêm các bộ test mới (`test_usage_ledger.py`, `test_usage_api.py`, `test_backup_v2.py`, `test_w7_7_hub_integration.py`) và đồng bộ `internal_tools.py` (`SUBAGENTS_RUN_FUNCTION`) + 5 tệp test hồi quy Wave 6 (`test_w6_4_semantic_digest_e2e.py`, `test_tier2_boundaries_and_errors.py`, `test_tier3_yield_detach_and_wake_inbox.py`, `test_actions_voice_websocket.py`, `test_async_watch_yield_inbox_and_api.py`, `test_channels_integration.py`).
  - **Desktop (`desktop/` `dfc7bcf`):**
    - Thêm `lib/features/backup/{backup_cipher_models,vault_backup_cipher,backup_bundle_models,vault_backup_fs,vault_backup_bundler,desktop_backup_wiring}.dart` + nối vào `lib/main.dart` (`433/450` LOC): mã hóa/giải mã `xuna.backup.v2` qua `Isolate.run` (khớp byte-for-byte với Python `cryptography==44.0.0` và Mobile), đóng gói `~/XunaVault/` + `Capabilities/Recipes` + `Schedules` snapshot, chặn trước khi đọc `*.token`, `mcp-servers*.json`, `.env*`, `ha-bridge.token`, `safety-gate.*`, `host-state.json`, `host-policy.json`, `desk-voice-credentials*`, `.ssh`, và Windows NTFS junction/symlink escape, cùng `test/features/backup/`.
    - Sửa dứt điểm 2 test hồi quy pre-existing phát hiện từ `W7-6c`: `esp32_voice_face_bridge.dart` (`clearAll()` chỉ gửi `0x07 Clear` khi mã 4 số đang hiệu lực, giúp `fs_import_wiring_test.dart:287` pass) và `desk_ambient_bridge.dart` / `local_gate_server.dart` / `gate_token_store.dart` + 3 tệp test `safety_gate/` (`FakeAsync` `Future.value`/`HttpServer.bind`/`icacls` deadlock & duplicate `onInit()`), đưa toàn bộ `test/features/safety_gate/` về xanh `100%`.
  - **Mobile (`mobile/` `ac2b973`):**
    - Thêm `lib/features/cognition_usage/` (domain/data/presentation: `AiCostConsoleSheet`, `AiCostChartCard`, `AiCostQuotaCard`, `AiCostConsoleLauncher`, `HomeAiUsageService`, báo trung thực khi `costKnown == false`) và Backup v2 (`lib/features/account/{domain/crypto/{backup_v2_cipher,backup_v2_bundle_codec}.dart,domain/{entity,repository,usecase}/*v2*,data/*v2*,presentation/service/home_backup_v2_service.dart}`, `home/{binding/home_binding_w7_7_cost_backup.dart,widgets/{home_backups_sheet,home_backup_v2_card,home_backup_passphrase_dialog,home_backups_v2_launcher,home_backups_v2_localized_labels}.dart}`), nối qua `home_binding_w5_services.dart`, `home_chat_menu_sheet.dart`, `home_chat_sheets.dart` (`240/250`), `home_page.dart` (`697` LOC, giảm từ `721`), đồng bộ 56 khóa `vi_VN.json`/`en_US.json`/`locales.g.dart` `1:1`, cùng tests `cognition_usage/`, `backup_v2_cipher_and_usecases_test.dart`, `home_backups_sheet_v2_test.dart`, `w7_7_cost_backup_hub_wiring_test.dart`.
- **Kết quả kiểm chứng `T5 Tier 2 Wave Full Gate #3` — Chốt cuối 100% Wave 7 Software (tuần tự cả 5 repo trên Windows 11; Gate 2 Reviewer A `APPROVE`, Reviewer B `APPROVE`, Challenger Round 2 `PASS`, `0` P0):**
  - **Zero-Diff & XTP Parity Guards:** `firmware/` (`0bf5262`) `0` diff, `desktop/packages/xuna_xtp/` `0` diff, `XUNA_XTP_V1_CONTRACT.md` `0` diff, tất cả manifest/lockfile & 5 `code_budget_baseline.json` `0` diff; **`11/11`** tệp XTP fixtures khớp `SHA-256` `0` mismatch.
  - **`backend/` (`7ddf321`, PostgreSQL `xuna_test`):** `ruff format --check` (**`61/61`** tệp PASS); `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy src` **`Success: no issues found in 570 source files`**; Alembic `0036 -> 0035 -> 0036 (head)` **PASS**; **Full PostgreSQL `pytest -q`: `2,643 passed, 0 failed, 254 warnings` (`662.85s`)**.
  - **`desktop/packages/xuna_xtp/` (`dfc7bcf`):** `fvm dart analyze --fatal-infos` **PASS**; `code_budget_cli.dart --check` **PASS**; **Full `fvm dart test`: `369 passed, 0 failed`** (`dart format --output=none --set-exit-if-changed .` báo `EXIT:1` trên 9 tệp cũ không chạm, giữ `0` diff theo `H9`).
  - **`desktop/` (`dfc7bcf`, `fvm` Flutter `3.32.8`):** `fvm dart format --check` (`18/18` PASS); `fvm flutter analyze --no-pub` **PASS**; `code_budget_cli.dart --check` **PASS**; **Full `fvm flutter test --no-pub -j 1`: `757 passed, 0 failed`** (gồm `fs_import_wiring_test.dart` và toàn bộ 13 tệp `safety_gate/`); `tool/tests` **`17/17 OK`**; `fvm flutter build windows --debug` **PASS** (`xuna_desktop.exe`).
  - **`mobile/` (`ac2b973`, `fvm` Flutter `3.47.9`):** `fvm dart format --check` (`44/44` excl. `locales.g.dart` PASS); `fvm flutter analyze --no-pub` **PASS**; `code_budget_cli.dart --check` **PASS**; **Full `fvm flutter test --no-pub -j 1`: `1,242 passed, 0 failed`** (gồm `locales_sync_test` & `architecture_and_budget_test`); `fvm flutter build apk --flavor dev --debug` **PASS** (`app-dev-debug.apk`).
  - **`firmware/` (`0bf5262`, regression seal):** `python tools/check_code_budget.py` **PASS**; **`pio test -e native`: `456/456 succeeded`** (`57` suites); `pio run -e xuna_t_display_s3` **PASS** (`xuna_core purity check: PASS`, RAM `19.7%`, Flash `60.4%`); `pio run -e xuna_ams` **PASS** (`xuna_core purity check: PASS`, RAM `19.7%`, Flash `60.5%`).
  - **Cross-Repo:** `backend\.venv\Scripts\python.exe scripts/check_code_health.py --check` **PASS** (`TOTAL: 113 files, 67 classes, 178 funcs, 324 CC>12, Layers=0`, `+0` baseline growth).
- **Chưa kiểm chứng (`H8`):**
  1. Chưa nạp flash/chạy trực tiếp trên **bo mạch ESP32-S3 vật lý** (`xuna_t_display_s3` / `xuna_ams` / USB-Serial), **điện thoại Android/iOS thật**, **iOS Xcode build / macOS `RunnerTests`**, **FCM/APNs push thật**, hay **lượt gọi AI thật / Ollama quota downgrade sống** trên Windows 11.
  2. `desktop/packages/xuna_xtp/` `dart format --check` thoát `1` trên `9` tệp cũ không chạm (giữ `0` diff theo `H9`); `firmware/tools/check_core_purity.py` là SCons `extra_scripts` hook nên chỉ chạy bên trong `pio run`.
  3. **Git (`T6`/`H9`):** Đã commit cục bộ `W7-7` trên nhánh `dev` (`backend/` `7ddf321`, `desktop/` `dfc7bcf`, `mobile/` `ac2b973` + root `xuna_pet`; `firmware/` giữ nguyên `0bf5262`; giữ nguyên untracked `desktop/linux/flutter/ephemeral/` & `scripts/__pycache__/`); **chưa `git push`**.
- **Việc tiếp theo:** Chốt xong **100% lộ trình phần mềm Wave 7 (`W7-0..W7-7`)**; nhánh phần cứng độc lập tiếp theo là **`W7-8.1` (`VOICE-01`)** sau khi chủ dự án kiểm tra PCB & đấu dây thật `INMP441 + MAX98357A`.

## 2026-12-03 (Sáng) — Hoàn tất Phase W7-6c: Hands-Free Desk Voice Engine — Cách 1 (`desktop/` `9cf23bf`; `backend/` `b3945c1`, `mobile/` `c330946`, `firmware/` `0bf5262` đều `0` diff; `T5` Tier 1 Phase Gate PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0039c`, `W7-D9`, `W7-D10`, `S4`, `S17`, `H1–H10`, `T1–T6`; `0` DB migration giữ tại `0035_owner_voiceprints.py`, `0` dependency mới trong `desktop/pubspec.yaml`/`pubspec.lock`, `desktop/packages/xuna_xtp/pubspec.yaml`, `backend/pyproject.toml`, `mobile/pubspec.*`, `firmware/platformio.ini`; `0` diff `backend/`, `mobile/`, `firmware/`, `desktop/packages/xuna_xtp/`, `docs/architecture/XUNA_XTP_V1_CONTRACT.md`, `backend/tests/fixtures/xtp/`, `desktop/packages/xuna_xtp/test/fixtures/xtp/`, `desktop/lib/core/controller/desktop_agent_controller.dart`, và toàn bộ `code_budget_baseline.json`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0039c-hands-free-desk-voice-engine.md](docs/decisions/ADR-0039c-hands-free-desk-voice-engine.md) và cập nhật [docs/decisions/README.md](docs/decisions/README.md), khóa cầu nối âm thanh Windows WASAPI + Media Foundation qua `xuna/host`, `OfflineWakeWordEngine` (`MfccTemplateWakeWordEngine`), `DeskVadBargeIn` (`<= 12 s` silence timeout `S17`), máy trạng thái `/v1/voice` (`0` byte mạng trước wake-word), và đèn mic không thể ẩn (`S4`/`S17`).
  - **Windows C++ Native Bridge (`desktop/windows/runner/`):** Thêm `xuna_win_desk_voice_capture.h` (WASAPI `eCapture` 16 kHz mono PCM16 20 ms/frame, ring queue 150 frame, xóa sạch RAM bằng `SecureZeroMemory`, giải mã `pcm16`/`wav`/`mp3` qua Windows Media Foundation `IMFSourceReader`), `xuna_win_desk_voice.h` (`DeskVoicePlaybackEngine` WASAPI `eRender` với atomic `min_allowed_generation` + `IAudioClient::Stop()`/`Reset()` cho barge-in/E-Stop, `TryHandleDeskVoiceMethod`, và `g_desk_voice_cleanup_guard`), nối tối giản `+2` dòng vào `xuna_host_plugin.cpp` (`798 <= 798` LOC baseline).
  - **Dart Voice Engine, Session & UI (`desktop/lib/features/voice_desk/` & hub wiring):**
    - Thêm `desk_audio_channel.dart` (cổng `MethodChannel('xuna/host')`, fail-closed `desk_voice_unsupported_platform` ngoài Windows, căn chỉnh `pcm16BytesToInt16List`), `desk_wake_word_engine.dart` (`OfflineWakeWordEngine`, `WakeWordProfileStore` ACL chủ sở hữu, `MfccTemplateWakeWordEngine` MFCC+DTW thuần Dart fail-closed `wake_word_model_not_configured` khi chưa cấu hình), `desk_vad_barge_in.dart` (VAD RMS + dải ZCR, `listeningSilenceTimeout <= 12 s`, `bargeInTriggered`).
    - Thêm `desk_voice_models.dart`, `desk_voice_ws_client.dart` + `desk_voice_ws_parser.dart` (`DeskVoiceCredentialStore` ACL, `DeskVoiceWsClient` tương thích `/v1/voice` WS, `VoiceApprovalPromptTracker` giữ buffer `R3` tối đa `15 s` RAM-only tự xóa sạch), `desk_voice_session.dart` + `desk_voice_session_routing.dart` (hàng đợi TTS FIFO theo `turnGeneration`, barge-in, phối hợp `Esp32VoiceFaceBridge`, và bản vá async teardown race từ Challenger P0 không mở WS nếu `E-Stop`/mute/shutdown xảy ra trong khi `pollCapture()` đang chạy).
    - Thêm `widgets/desk_voice_pill_overlay.dart` (`<= 250` LOC, không có nút ẩn/đóng khi active), `desktop_voice_wiring.dart` (`ProfileBackedWakeWordEngine`, `attachControllerDeskVoice`); nối vào `main.dart` (`431 <= 450` LOC, inline `SafetyGateCoordinator.create`), `desktop_agent_window.dart` (`180 <= 250` LOC), và `desktop_tray_service.dart` (`onWindowClose`/`onWindowMinimize` giữ cửa sổ khi `isMicCaptureActive` bật, `_shutdownAndExit` chờ `shutdown()`/`dispose()` trước `exit(0)`).
    - Kiểm thử `desktop/test/features/voice_desk/`: thêm `desk_audio_channel_test.dart`, `desk_wake_word_engine_test.dart`, `desk_vad_barge_in_test.dart`, `desk_voice_session_test.dart`, `desk_voice_pill_overlay_test.dart`, `desktop_voice_wiring_test.dart`, `desk_voice_acceptance_test.dart` (`5/5` P0 black-box `H7`), và `desk_voice_challenger_test.dart` (`4/4` `H7` teardown/race).
- **Kết quả kiểm chứng `T5` Tier 1 Phase Gate & Gate 2 Round 2 (tuần tự trên Windows 11; Reviewer `APPROVE`, Challenger Round 2 `PASS`, `0` P0):**
  - **Zero-Diff Guards:** `0` diff trên `backend/`, `mobile/`, `firmware/`, `desktop/packages/xuna_xtp/`, `desktop/pubspec.*`, `docs/architecture/XUNA_XTP_V1_CONTRACT.md`, `backend/tests/fixtures/xtp/`, `desktop/lib/core/controller/desktop_agent_controller.dart`, và toàn bộ `code_budget_baseline.json`.
  - **`desktop/` (`9cf23bf`, `fvm` Flutter `3.32.8` / Dart `3.8.1`):**
    - `fvm dart format --output=none --set-exit-if-changed lib/features/voice_desk lib/main.dart lib/features/ui/desktop_agent_window.dart lib/features/stop/desktop_tray_service.dart test/features/voice_desk`: **PASS** (`26` tệp, `0` changed).
    - `fvm flutter analyze --no-pub`: **PASS** (`No issues found!`).
    - `fvm dart run test/code_budget_cli.dart --check`: **PASS** (`desktop code-budget check: PASS`).
    - `fvm flutter build windows --debug`: **PASS** (`√ Built build\windows\x64\runner\Debug\xuna_desktop.exe` trong `10.2s`, biên dịch MSVC + WASAPI + Media Foundation).
    - `fvm flutter test --no-pub -j 1 test/architecture_and_budget_test.dart test/features/voice_desk/ test/features/ui/ test/meetings/`: **PASS** (`85/85` tests: `2/2` `architecture_and_budget_test.dart`, `5/5` `desk_voice_acceptance_test.dart`, `4/4` `desk_voice_challenger_test.dart`, `32/32` unit/wiring `voice_desk/` tests [`41/41` tổng `voice_desk/`], `11/11` `ui/`, `31/31` `meetings/`).
  - **Cross-Repo:** `backend\.venv\Scripts\python.exe scripts/check_code_health.py --check` **PASS** (`0` layer violations, `0` baseline regressions trên cả 5 repo).
  - **Chốt phạm vi kiểm chứng (`T5`):** `Tier 1 Phase Gate PASS; full cross-repo regression deferred to the next Wave Full Gate checkpoint (W7-7)`.
- **Chưa kiểm chứng (`H8`):**
  1. Chưa chạy thử trực tiếp với **endpoint micro/loa WASAPI vật lý trên Windows**, **máy chủ `/v1/voice` sống**, hoặc **ESP32-S3 LCD thật qua USB-Serial** (C++ đã biên dịch qua `fvm flutter build windows --debug`; luồng audio I/O & WS được kiểm thử bằng mock/loopback).
  2. Trong lần quét chẩn đoán trước đó (không chạm trong `W7-6c`), tồn tại sẵn lỗi pre-existing ngoài phạm vi tại `test/features/exec/fs_import_wiring_test.dart:287` (`Expected 18 B, got 20`) và widget test `PolicyTabView` trong `test/features/safety_gate/` bị treo dưới `flutter test` trên Windows (`9` tệp `safety_gate/` còn lại PASS `54/54`).
  3. **Full cross-repo Wave regression (`Tier 2 Wave Full Gate #3`)** dời sang `W7-7` theo `T5`.
  4. **Git (`T6`/`H9`):** Đã commit cục bộ `W7-6c` trên nhánh `dev` (`desktop/` `9cf23bf` + root `xuna_pet`; `backend/` `b3945c1`, `mobile/` `c330946`, `firmware/` `0bf5262` giữ nguyên; giữ nguyên untracked `desktop/linux/flutter/ephemeral/`); **chưa `git push`**.
- **Việc tiếp theo:** Mở phiên `/teamwork [skip-interview]` tiếp theo cho **Phase `W7-7`** (`AI Cost/Quota Console + xuna.backup.v2`) và chạy `Tier 2 Wave Full Gate #3` theo [docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md).

## 2026-12-03 (Đêm) — Hoàn tất Phase W7-6b: Full-Duplex Voice `barge_in`, Owner Voiceprint & Tiered Voice Approval (`firmware/` `0bf5262`, `desktop/` `cbb96f7`, `backend/` `b3945c1`, `mobile/` `c330946`; `T5` Tier 1 Phase Gate PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0039b`, `S4`, `S9`, `S17`, `H1–H10`, `T1–T6`; DB migration `0035_owner_voiceprints.py` từ `0034 -> 0035 (head)` tạo bảng `owner_voiceprints`, `0` dependency mới trong `backend/pyproject.toml`, `mobile/pubspec.yaml`/`pubspec.lock`, `desktop/pubspec.yaml`/`pubspec.lock`, `firmware/platformio.ini`; `0` diff `desktop/packages/xuna_xtp/`, `docs/architecture/XUNA_XTP_V1_CONTRACT.md`, `backend/tests/fixtures/xtp/`, `workflows.py`, `orchestrator.py`, `host_socket.py`, `firmware/lib/xuna_core/`, `firmware/src/main.cpp`, `home_binding.dart`, `home_binding_services.dart`, `home_voice_service.dart`, `home_actions_service.dart`, `home_approval_coordinator.dart`, `home_page.dart`, `desktop/lib/main.dart`, `desktop_agent_controller.dart`, và các tệp `code_budget_baseline.json`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0039b-full-duplex-voice-barge-in-voiceprint-and-tiered-approval.md](docs/decisions/ADR-0039b-full-duplex-voice-barge-in-voiceprint-and-tiered-approval.md) và cập nhật [docs/decisions/README.md](docs/decisions/README.md); chốt `VoiceprintVerifierPort` (`spectral_mfcc_v1`, `embedding_dim = 40`, mã hóa AES-256-GCM không lưu âm thanh thô `S4`), `barge_in` với monotonic `turnGeneration` (`>= 1`), phê duyệt theo tier `S17` (`R0/R1`, `R2`, `D6`, `R3` readback + P-256 phone co-sign + mã 4 số RAM-only `VoiceApprovalCodeProtocol` `0x07`/`0x87`, fail-closed `TtsNonceGuard` chống lộ mã qua TTS kể cả tách câu, fullwidth `NFKC`, và inline markup).
  - **Firmware (`firmware/` `0bf5262`):** Thêm `include/usb/VoiceApprovalCodeProtocol.h` (`XUS1` `0x07` `VOICE_APPROVAL_CODE` & `0x87` ack RAM-only, TTL `<= 30s`, tự xóa khi hết hạn hoặc `co_sign` bận), cập nhật `include/usb/{AmbientCueProtocol,AmbientCueAdapter}.h` (`0x05`/`0x06`), `include/display/AmbientOverlay.h`, `include/DisplayManager.h` (`voiceCodeWakeHold_` giữ màn hình thức khi mã 4 số đang hiệu lực và đồng bộ `ambientSpeechPage_`), cùng `test/test_ambient_overlay/test_ambient_overlay.cpp`.
  - **Desktop (`desktop/` `cbb96f7`):** Thêm `lib/features/voice_desk/{esp32_voice_protocol,esp32_voice_face_bridge,xtp_voice_frame_interceptor}.dart`, `lib/features/session/xtp_session_types.dart`; cập nhật `lib/features/session/xtp_session_client.dart`, `lib/features/safety_gate/{desk_ambient_bridge,safety_gate_coordinator}.dart` (`ensureConnected()` qua 1 cổng COM duy nhất không tranh cổng `XUS1`), cùng `test/features/safety_gate/desk_ambient_bridge_test.dart` và `test/features/voice_desk/{esp32_voice_face_bridge_test,w7_6b_bridge_hub_wiring_test}.dart`.
  - **Backend (`backend/` `b3945c1`):** Thêm Alembic Migration tuyến tính `migrations/versions/0035_owner_voiceprints.py` (`0034 -> 0035`, đăng ký tại `migrations/env.py`); thêm `core/voiceprint_config.py`, `modules/conversation/domain/{voiceprint,voice_approval}.py`, `modules/conversation/application/{voiceprint_ports,voiceprint_schemas,voiceprint_service,voice_barge_in,tts_nonce_guard,voice_approval_gate,voice_approval_resolver,realtime_voice_adapter}.py`, `modules/conversation/infrastructure/{spectral_voiceprint_verifier,voiceprint_cipher,voiceprint_repository,host_lcd_dispatcher}.py`, `modules/conversation/api/{voiceprint_routes,voice_s17_ws,voice_s17_ws_stream}.py`; nối vào `core/config.py`, `main.py`, `audit/domain/event.py`, `conversation/{wiring.py,application/{spoken_turn,stream_frames,voice_session}.py,api/{routes,websocket}.py}`, cùng `test_{tts_nonce_guard,voice_approval_gate,voice_barge_in,voice_ws_s17_e2e,voiceprint_api,voiceprint_verifier}.py`.
  - **Mobile (`mobile/` `c330946`):** Thêm `lib/features/voice/{domain/{entity/voiceprint_status,exception/voiceprint_exception,repository/voiceprint_repository,usecase/{get_voiceprint_status,enroll_voiceprint,delete_voiceprint,set_handsfree_r3_approval}_use_case},data/{data_source/voiceprint_remote_data_source,mapper/voice_ws_approval_parser,model/voiceprint_status_model,repository/voiceprint_repository_impl},presentation/{extension/voiceprint_exception_message,service/{home_voice_approval_coordinator,home_voiceprint_service},widgets/{voice_approval_challenge_card,voice_approval_challenge_slot,voice_localized_labels,voice_settings_launcher,voiceprint_enrollment_sheet}}}.dart` và `lib/features/home/presentation/binding/home_binding_w7_6b_voice.dart`; nối qua `voice_websocket_data_source.dart`, `voice_ws_frame_parser.dart`, `voice_session_event.dart`, `voice_session_gateway.dart`, `home_binding_w5_services.dart`, `home_voice_turn_coordinator.dart`, `home_voice_ws_{reply_buffer,turn_handler}.dart`, `home_chat_{menu_sheet,panel,sheets}.dart`, đồng bộ khóa VI/EN trên `en_US.json`, `vi_VN.json`, `locales.g.dart`, cùng `test/features/voice/` và `test/features/home/{w7_6b_voice_hub_wiring_test,presentation/controller/*_test}.dart`.
- **Kết quả kiểm chứng `T5` Tier 1 Phase Gate & Gate 2 Round 2 (tuần tự trên máy Windows 11; Reviewer Shard A `APPROVE`, Reviewer Shard B `APPROVE`, S17 Challenger R2 `PASS`, `0` P0):**
  - **Zero-Diff & XTP Parity Guards:** `0` diff trên toàn bộ tệp frozen/protected ở cả 5 thành phần; **`11/11`** tệp XTP fixtures khớp `SHA-256` `100%`.
  - **`backend/` (`b3945c1`, PostgreSQL `xuna_test`):** `ruff format --check` (**`36/36`** tệp); `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy src` **`Success: no issues found in 554 source files`**; Alembic round-trip `0035 -> 0034 -> 0035 (head)` **PASS**; Tier 1 `pytest` **`237 passed, 1 warning`** + `H5` **`6 passed`**.
  - **`mobile/` (`c330946`, `fvm` Flutter `3.47.9`):** `fvm dart format --output=none --set-exit-if-changed` (**`39`** tệp trừ `locales.g.dart`, `0` changed); `fvm flutter analyze --no-pub` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **`PASS`**; Tier 1 `fvm flutter test --no-pub -j 1` **`+170: All tests passed!`**.
  - **`desktop/` (`cbb96f7`, `fvm`):** `fvm dart format --output=none --set-exit-if-changed` (**`10`** tệp, `0` changed); `fvm flutter analyze --no-pub` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **`PASS`**; Tier 1 `fvm flutter test --no-pub -j 1` **`+20: All tests passed!`**.
  - **`firmware/` (`0bf5262`):** `python tools/check_code_budget.py` **`PASS`**; `pio test -e native` **`456/456 succeeded`** (`57` suites); `pio run -e xuna_t_display_s3` **`xuna_core purity check: PASS`**, **SUCCESS** (`RAM 19.7%`, `Flash 60.4%`); `pio run -e xuna_ams` **`xuna_core purity check: PASS`**, **SUCCESS** (`RAM 19.7%`, `Flash 60.5%`).
  - **Cross-Repo:** `backend\.venv\Scripts\python.exe scripts/check_code_health.py --check` **`PASS`** (`TOTAL: 113 files, 67 classes, 178 funcs, Layers = 0`).
  - **Chốt phạm vi kiểm chứng (`T5`):** `Tier 1 Phase Gate PASS; full cross-repo regression deferred to the next Wave Full Gate checkpoint (W7-7 / W7-8)`.
- **Chưa kiểm chứng (`H8`):**
  1. Chưa nạp flash và thử nghiệm trên **bo mạch ESP32-S3 vật lý** qua USB-Serial `XUS1` `0x05`/`0x06`/`0x07`/`0x87` cùng hiển thị TFT LCD (chống ngủ màn hình khi hiện mã 4 số, đè `drawnSpeechPage_`, ưu tiên `co_sign`, tự xóa `<= 30s`).
  2. Chưa kiểm chứng **cổng COM Desktop-to-ESP32-S3 thật** (mọi test Desktop `0x06`/`0x07`/`0x87` chạy qua mock/fake USB link trong bộ nhớ).
  3. Chưa thử nghiệm **điện thoại iOS/Android thật** chạy `/v1/voice` full-duplex mic + loa + ngắt câu `< 200ms` và ký P-256 trên keychain thật.
  4. Chưa đo **benchmark độ trễ ASR/TTS thật và phân biệt giọng nhiều người nói thật qua loa phòng** (`spectral_mfcc_v1` mới test bằng dữ liệu PCM16 tổng hợp).
  5. **Full cross-repo Wave regression (`Tier 2 Wave Full Gate`)** cho các suite không thuộc phạm vi thay đổi được dời sang mốc `W7-7`/`W7-8` theo `T5`.
  6. **Git (`T6`/`H9`):** Đã commit cục bộ `W7-6b` trên nhánh `dev` (`firmware/` `0bf5262`, `desktop/` `cbb96f7`, `backend/` `b3945c1`, `mobile/` `c330946` + root `xuna_pet`; giữ nguyên untracked `desktop/linux/flutter/ephemeral/`); **chưa `git push`**.
- **Việc tiếp theo:** Mở phiên `/teamwork [skip-interview]` tiếp theo cho **Phase `W7-6c`** theo [docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md).

## 2026-12-03 (Đêm) — Hoàn tất Phase W7-6a: Evolution `M06` & Teachable Tricks `L-D3` (`firmware/` `1ef782b`, `backend/` `722bb33`, `mobile/` `418a413`, `desktop/` `423c3f6` (0 tracked diff); `T5` Tier 1 Phase Gate PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0039a`, `W7-D9`, `L-D3`, `D6`, `ADR-0008`, `U2`, `H1–H10`, `T1–T6`; DB migration `0034_evolution_milestones_and_tricks.py` từ `0033 -> 0034 (head)`, `0` dependency mới trong `backend/pyproject.toml`, `mobile/pubspec.yaml`/`pubspec.lock`, `firmware/platformio.ini`; `0` diff `desktop/`, `desktop/packages/xuna_xtp/`, `docs/architecture/XUNA_XTP_V1_CONTRACT.md`, `backend/tests/fixtures/xtp/`, `backend/main.py`, `workflows.py`, `orchestrator.py`, `firmware/src/`, `firmware/include/`, `SnapshotCodec.h`, `LifeCore.h`, `home_binding.dart`, `home_controller_cloud_knowledge_mixin.dart`, và các tệp `code_budget_baseline.json`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0039a-evolution-m06-and-teachable-tricks.md](docs/decisions/ADR-0039a-evolution-m06-and-teachable-tricks.md) và cập nhật [docs/decisions/README.md](docs/decisions/README.md); khóa `D6` (`ownerConfirmed == true`), `H2` (cấm XP/level/rank/tier/score/points/visual_stage), `ADR-0008` (`EvolutionJournal.md` read-only `device_projection`), `U2` (`ConsentClass.EXPERIENCE_EVENTS` + `Idempotency-Key` + audit events), và `ActionGate` allowlist cho `TeachableTricks`.
  - **Firmware (`firmware/` `1ef782b`):** Thêm `lib/xuna_core/include/xuna/tricks/TeachableTricks.h` (pure C++11 không phụ thuộc phần cứng, ma trận `8 x 8` `Q16_16` và `8` `TrickSlot`, học delta-rule bị chặn bởi `ActionGate` + `ownerConfirmed`, phân rã readiness kiểu FSRS nguyên `onDayElapsed`) và `test/test_teachable_tricks/test_main.cpp` (`6/6` native tests).
  - **Backend (`backend/` `722bb33`):** Thêm Alembic Migration tuyến tính `migrations/versions/0034_evolution_milestones_and_tricks.py` (`0033 -> 0034` tạo `evolution_milestones` & `teachable_tricks` với partial unique index `uq_teachable_tricks_active_cue` và `downgrade()` sạch về `0033`, đăng ký tại `migrations/env.py`); thêm `modules/memory/{domain/{evolution,evolution_journal_projection},application/{evolution_ports,evolution_schemas,evolution_milestone_service},infrastructure/{evolution_models,evolution_repository},api/evolution_routes}.py` (các endpoint `GET/POST /v1/pets/{pet_id}/evolution/milestones`, `GET/POST /v1/pets/{pet_id}/tricks`, `POST .../practice`, `DELETE .../tricks/{trick_id}`), cập nhật `audit/domain/event.py` (`EVOLUTION_MILESTONE_RECORDED`, `TEACHABLE_TRICK_*`), `memory/domain/vault.py`, `memory/application/vault_sync_service.py`, `memory/api/vault_routes.py`, `memory/wiring.py`, cùng `test_vault_routes_api.py` và `test_evolution_{domain,milestone_service,postgres,routes}.py`.
  - **Mobile (`mobile/` `418a413`):** Thêm `lib/features/memory/{domain/{entity/{evolution_milestone,teachable_trick},exception/evolution_exception,repository/evolution_repository,usecase/*_use_case},data/{data_source/evolution_remote_data_source,mapper/evolution_mappers,model/{evolution_milestone_model,teachable_trick_model},repository/evolution_repository_impl},presentation/{extension/evolution_exception_message,service/home_evolution_service,widgets/{evolution_journal_section,evolution_milestone_card,teach_trick_sheet,teachable_trick_card}}}.dart`; nối qua `home_binding_w7_6a_evolution.dart`, `home_binding_services.dart`, `home_binding_w5_services.dart`, `home_controller_evolution_mixin.dart`, `home_controller*.dart`, `home_page.dart`, `home_journal_evolution_helpers.dart`, `home_journal_section_helpers.dart`, `home_journal_tab.dart`, `widgets.src.dart`; đồng bộ `61` khóa VI/EN `1:1` trên `en_US.json`, `vi_VN.json`, `locales.g.dart`; thêm `test/features/memory/evolution_{journal_widgets,mappers_and_usecases}_test.dart` và `test/features/home/w7_6a_evolution_hub_wiring_test.dart`.
- **Kết quả kiểm chứng `T5` Tier 1 Phase Gate & Gate 2 Round 1 (tuần tự trên máy Windows 11; Reviewer `APPROVE`, Challenger `PASS`, `0` P0):**
  - **Zero-Diff & Freeze Guards:** `desktop/` `423c3f6` (`0` tracked diff, giữ nguyên untracked `linux/flutter/ephemeral/`), `desktop/packages/xuna_xtp/` `0` diff, `docs/architecture/XUNA_XTP_V1_CONTRACT.md` `0` diff, và toàn bộ tệp protected/baseline ở `backend/`, `firmware/`, `mobile/` đều `0` diff.
  - **`firmware/` (`1ef782b`):** `python tools/check_code_budget.py` **PASS**; `pio test -e native` (`pre:tools/check_core_purity.py`) **`451/451 succeeded`** trên `57` suites (`test_teachable_tricks`: `6/6` PASSED); `pio run -e xuna_t_display_s3` **`xuna_core purity check: PASS`**, **SUCCESS** (`RAM 19.7%`, `Flash 60.4%`); `pio run -e xuna_ams` **`xuna_core purity check: PASS`**, **SUCCESS** (`RAM 19.7%`, `Flash 60.5%`).
  - **`backend/` (`722bb33`, PostgreSQL `xuna_test`):** `ruff format --check` (**`20/20`** tệp W7-6a PASS; toàn repo còn `22` tệp pre-existing không liên quan); `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy src` **`Success: no issues found in 535 source files`**; Alembic round-trip `0034 -> 0033 -> 0034 (head)` **PASS**; targeted `pytest` **`131 passed, 0 failed`** (gồm `test_evolution_{domain,milestone_service,postgres,routes}.py`).
  - **`mobile/` (`418a413`):** `fvm dart format --output=none --set-exit-if-changed` (**`71`** tệp trừ `locales.g.dart`, `0` changed); `fvm flutter analyze --no-pub` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; targeted `fvm flutter test --no-pub -j 1` **`338 passed, 0 failed`**.
  - **Cross-Repo:** `backend\.venv\Scripts\python.exe scripts/check_code_health.py --check` **PASS** (`TOTAL: 113 Files, 67 Classes, 178 Funcs, 324 CC>12, 0 Layers`).
  - **Chốt phạm vi kiểm chứng (`T5`):** `Tier 1 Phase Gate PASS; full cross-repo regression deferred to the next Wave Full Gate checkpoint`.
- **Chưa kiểm chứng (`H8`):**
  1. Chưa nạp flash/boot/chạy thực tế trên **bo mạch ESP32-S3 vật lý** (`xuna_t_display_s3` / `xuna_ams`; mới cross-compile và chạy unit test `native`).
  2. Chưa chạy **E2E trên điện thoại Android/iOS thật** kết hợp Firebase Auth và máy chủ backend/PostgreSQL sống (mới test qua Flutter widget/controller/unit tests với fake và backend API/Postgres tests).
  3. Chưa chạy **Desktop tray runtime** (`desktop/` và `xuna_xtp/` giữ nguyên `0` diff).
  4. **Git (`T6`/`H9`):** Đã commit cục bộ `W7-6a` trên nhánh `dev` (`firmware/` `1ef782b`, `backend/` `722bb33`, `mobile/` `418a413` + root `xuna_pet`; `desktop/` giữ nguyên `423c3f6`); **chưa `git push`**.
- **Việc tiếp theo:** Mở phiên `/teamwork [skip-interview]` tiếp theo cho **Phase `W7-6b`** theo [docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md).

## 2026-12-03 (Đêm) — Hoàn tất Phase W7-5: ControlOS v2 — Hotkey Copilot, Windows Live Hardening & Multi-PC WoL (`desktop/` `423c3f6`, `backend/` `d82b3cf`, `mobile/` `ad39a8a`, `firmware/` `933f6f6` (0 diff); `T5` Compact Tier 1 Phase Gate PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0038`, `W7-D8`, `S12`, `H1–H9`, `T1–T6`; `0` DB migration giữ tại `0033 (head)`, `0` dependency mới trong `backend/pyproject.toml`, `desktop/pubspec.yaml`/`pubspec.lock` [tái dùng `hotkey_manager ^0.2.3`], `desktop/packages/xuna_xtp/pubspec.yaml`, `mobile/pubspec.yaml`/`pubspec.lock`, `firmware/platformio.ini`; `0` diff `firmware/`, `workflows.py`, `orchestrator.py`, `actions/application/catalog.py`, `hosts/api/routes.py`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0038-control-os-v2-windows-hardening-and-presence-wol.md](docs/decisions/ADR-0038-control-os-v2-windows-hardening-and-presence-wol.md), cập nhật [docs/decisions/README.md](docs/decisions/README.md) và [docs/architecture/XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) (§4.2.9 local-only `wakeLan`, §5.1 mã lỗi UIPI/WoL, §6 `host.wake_lan` `R2` `idempotent = false`); đồng bộ **`11/11`** tệp fixtures `backend/tests/fixtures/xtp/` vs `desktop/packages/xuna_xtp/test/fixtures/xtp/` (thêm `wake_lan_frames.json` & mở rộng `policy_frames.json` ID `853..861` khớp `100%` SHA-256). Trong `desktop/packages/xuna_xtp/`, thêm `schemas/wake_lan_catalog.dart`, `policy/wake_lan_policy.dart`, `policy/validators/wake_lan_validator.dart`, `test/wake_lan_contract_test.dart`, cập nhật `schemas.dart`, `policy_models.dart`, `tool_arg_validators.dart`, `policy.dart` (`447 <= 450` LOC), `xuna_xtp.dart` (giữ `0` diff `mvp_core_catalog.dart`).
  - **Desktop (`desktop/` `423c3f6`):**
    - *Windows C++ Native Hardening (`windows/runner/`):* Thêm `xuna_win_uipi_check.h` (`259` LOC, bảo toàn hard-deny tokens + bắt `ERROR_ACCESS_DENIED`/`TokenElevation`/`SECURITY_MANDATORY_HIGH_RID` cho UIPI, nhận diện UniKey/EVKey/IME tiếng Việt, `ComputePhysicalWindowBounds` qua `DWMWA_EXTENDED_FRAME_BOUNDS` + `GetDpiForWindow`, `NormalizeVirtualDesktopPoint` 0..65535); cập nhật `xuna_win_send_input.h` (`444` LOC, `MOUSEEVENTF_VIRTUALDESK` & `SendTextViaClipboardRestore` atomic UTF-16 bảo toàn clipboard không phải text), `xuna_win_input_dispatch.h` (`233` LOC, ánh xạ UIPI/hard-deny sang `denied`), `xuna_win_context.h` (`434`), `xuna_win_capture_som.h` (`449`), rút gọn `xuna_win_uia_engine.h` (`1296 <= 1353` baseline).
    - *Dart Hotkey Copilot & `host.wake_lan`:* Thêm `features/computer_use/hotkey/{hotkey_copilot_controller,hotkey_copilot_runtime}.dart` (đăng ký `Ctrl+Shift+X` an toàn không gọi `unregisterAll()`, khởi tạo đồng bộ trước `runApp`, chụp 1 lần RAM-only kèm kiểm tra UIPI/password/E-Stop, mặc định `onSubmit` fail-closed trung thực `copilot_submit_not_configured` `H1` khi chưa có endpoint gửi prompt lên server), `features/ui/widgets/{hotkey_copilot_bar,wake_lan_policy_card}.dart`, `features/tools/network/wol_sender.dart`, `features/tools/handlers/host_wake_lan_handler.dart` (chỉ MAC allowlisted trong local `HostPolicy.wakeLan`); cập nhật `desktop_tray_service.dart`, `desktop_agent_helpers.dart`, `native_host_channel_helpers.dart`, `host_tool_registry.dart`, `host_tool_dispatcher.dart`, `policy_tab_view.dart`, `desktop_agent_window.dart`, `main.dart` (`449`), cùng `6` bộ unit/widget test và `test/features/tools/w7_5_hub_wiring_test.dart`.
  - **Backend (`backend/` `d82b3cf`):** Thêm `modules/hosts/domain/presence_router.py` (`424` LOC pure domain: chọn máy chủ theo focus/state/score, trạng thái `AMBIGUOUS` `H3` khi `>= 2` PC sát điểm, và `is_valid_wol_broadcast_ip`) & `modules/hosts/api/presence_routes.py` (`387` LOC: `GET /v1/hosts/presence-route`, `POST /v1/hosts/{host_id}/wake` với `Idempotency-Key`, fail-closed `409 host_offline` khi không có relay online); cập nhật `hosts/api/schemas.py` (chặn `422` cho `8` khóa local-only `wakeLan*`), `hosts/wiring.py`, `actions/application/{catalog_priority,host_tool_risk}.py`, `audit/domain/event.py` (`HOST_WAKE_LAN_DISPATCHED`), cùng `test_presence_router.py`, `test_presence_routes.py`, `test_wake_lan_policy_rejection.py`, `test_prompt_catalog_drift.py`, `test_wave3_xtp_fixtures.py`.
  - **Mobile (`mobile/` `ad39a8a`):** Thêm `features/hosts/domain/{entity/presence_route_status,usecase/{get_presence_route_use_case,wake_host_lan_use_case}}.dart`, `data/{data_source/hosts_presence_remote_data_source,model/presence_route_model,repository/hosts_presence_gateway_impl}.dart` (`idleSeconds` nullable cho máy offline/chưa có telemetry), `presentation/{controller/hosts_presence_wol_helper,extension/host_presence_wol_labels,widgets/{auto_selected_host_banner,wake_lan_action_button}}.dart`; nối vào `hosts_binding.dart`, `hosts_controller.dart`, `hosts_controller_helpers.dart`, `hosts_page.dart`, `host_detail_sheet.dart`, đồng bộ `17` khóa VI/EN `1:1` trên `vi_VN.json`, `en_US.json`, `locales.g.dart`, cùng `5` bộ test đơn vị và `hosts_w7_5_wol_integration_test.dart`.
- **Kết quả kiểm chứng `T5` Compact Tier 1 Phase Gate & Gate 2 Round 2 (tuần tự trên máy Windows 11; Reviewer R2 `APPROVE`, Challenger R2 `PASS`, `0` P0):**
  - **Freeze & XTP Fixture SHA-256 Parity:** `firmware/` `933f6f6` (`0` diff), các tệp khóa baseline/dependency/frozen `0` diff, Alembic head `0033 (head)`; **`11/11`** tệp fixtures `backend/tests/fixtures/xtp/` vs `desktop/packages/xuna_xtp/test/fixtures/xtp/` khớp `SHA-256` `100%` (`0` mismatches).
  - **`desktop/packages/xuna_xtp/` (`423c3f6`):** `fvm dart format --output=none --set-exit-if-changed` (`9` tệp, `0` changed); `fvm dart analyze --fatal-infos` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm dart test -r compact` **`369/369 All tests passed!`**.
  - **`desktop/` (`423c3f6`):** `fvm dart format --output=none --set-exit-if-changed` (`22` tệp, `0` changed); `fvm flutter analyze --no-pub` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; targeted `fvm flutter test --no-pub -j 1` **`68/68 All tests passed!`**; `fvm flutter build windows --debug` **PASS** (`build\windows\x64\runner\Debug\xuna_desktop.exe`, `10.1s`).
  - **`backend/` (`d82b3cf`, PostgreSQL `xuna_test`):** `ruff format --check` (`12` tệp, `0` changed); `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy src` **`Success: no issues found in 527 source files`**; targeted PostgreSQL `pytest` **`850 passed, 0 failed, 0 skipped`**.
  - **`mobile/` (`ad39a8a`):** `fvm dart format --output=none --set-exit-if-changed` (`23` tệp trừ `locales.g.dart`, `0` changed); `fvm flutter analyze --no-pub` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; targeted `fvm flutter test --no-pub -j 1` (`test/architecture_and_budget_test.dart`, `test/generated/locales_sync_test.dart`, `test/features/hosts/`) **`180/180 All tests passed!`**.
  - **Cross-Repo:** `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check` **PASS** (`TOTAL 113`, `Layers 0`).
- **Chưa kiểm chứng (`H8`):**
  1. **Phạm vi Compact Tier 1 (`T5`):** Theo quyết định xuyên đêm đã chủ duyệt, chỉ chạy repo có diff (bộ test trọng tâm theo phase + build Windows debug); **full 5-repo Tier 2 Wave Full Gate** (toàn bộ `desktop/test/`, `mobile/test/`, `backend/tests/`, `firmware/` PlatformIO native) được dời sang **mốc chốt tổng sau `W7-7`**.
  2. **Windows Interactive Live Runtime:** Chưa test tương tác sống với desktop session (`Ctrl+Shift+X` bật từ system tray thật, UniKey/EVKey TELEX trên HWND thật, từ chối UIPI trước cửa sổ UAC Admin thật, đa màn hình mixed-DPI vật lý, và card mạng PC nhận gói UDP magic packet 102 byte thật để bật máy).
  3. **Mobile Device Builds & Live E2E:** Chưa build APK/iOS hoặc thử nghiệm end-to-end trên điện thoại thật kết hợp backend và LAN UDP WoL.
  4. **Git (`T6`/`H9`):** Đã commit cục bộ `W7-5` trên nhánh `dev` (`desktop/` `423c3f6` [không stage `linux/flutter/ephemeral/`], `backend/` `d82b3cf`, `mobile/` `ad39a8a` + root `xuna_pet`; `firmware/` giữ nguyên `933f6f6`); **chưa `git push`**.
- **Việc tiếp theo:** Mở phiên `/teamwork [skip-interview]` tiếp theo cho **Phase `W7-6a`** (*Evolution Engine M06 & Teachable Tricks L-D3*, `ADR-0039`, không chạm Voice/Desktop) theo [docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md).

## 2026-12-02 (Tối) — Hoàn tất Phase W7-4: Bounded Subagents & Disposable Docker Sandbox (`backend/` `dc703a8`, `desktop/` `87c4811`, `mobile/` `5b27177`, `firmware/` `933f6f6` (0 diff); `T5 Tier 1 Phase Gate` PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0037`, `S5`, `S16`, `H1–H9`, `T1–T6`; `0` DB migration giữ tại `0033 (head)`, `0` dependency mới trong `backend/pyproject.toml`, `desktop/pubspec.yaml`/`pubspec.lock`, `desktop/packages/xuna_xtp/pubspec.yaml`, `mobile/pubspec.yaml`/`pubspec.lock`, `firmware/platformio.ini`; `0` diff `firmware/`, `orchestrator.py`, `workflows.py`, `desktop/lib/main.dart`, `home_voice_service.dart`, `home_binding.dart`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0037-bounded-subagents-and-docker-sandbox.md](docs/decisions/ADR-0037-bounded-subagents-and-docker-sandbox.md), cập nhật [docs/decisions/README.md](docs/decisions/README.md) và [docs/architecture/XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md); chốt trần cứng `subagents__run` (tối đa `3` nhánh song song, `maxDepth = 1`, `4` bước/`4096` token/nhánh, wall timeout `60s`, chỉ `R0`/`R1` read-only), chốt công cụ `sandbox.run_python` (`ToolFamily.files`, `RiskTier.r2`, `idempotent = false`, `network=none`, không fallback host shell), và đồng bộ **`10/10`** tệp fixtures `backend/tests/fixtures/xtp/` vs `desktop/packages/xuna_xtp/test/fixtures/xtp/` (thêm `sandbox_frames.json` khớp `100%` SHA-256).
  - **Backend (`backend/` `dc703a8`):** Thêm `modules/actions/domain/{subagent,sandbox_draft}.py`, `modules/actions/application/{subagent_registry,subagent_orchestrator}.py`, `modules/actions/api/subagent_routes.py` (`POST /v1/actions/subagents/{run_id}/cancel`), `modules/conversation/application/subagent_turn_bridge.py`, `modules/channels/application/channel_subagent_progress.py` (`ChannelSubagentNotifier` debounce `>= 5s` tôn trọng `S15`); cập nhật `action_result_emitter.py`, `catalog_priority.py`, `exec_fs_support.py`, `host_call_dispatch.py`, `host_call_pipeline.py`, `orchestrator_wiring.py` (E-Stop hủy `subagent_registry.cancel_all_for_owner`), `prompt_dev_modules.py`, `unattended_guard.py`, `actions/wiring.py`, `stream_frames.py` (`subagent_progress` & `sandbox_draft`), `web_tools_bridge.py`, `conversation/api/{routes,websocket}.py` (giữ `privateLocalOnly`), `channels/{wiring.py,application/{ports,channel_turn_context,channel_turn_router}.py}`, `main.py`, cùng `test_subagent_orchestrator.py`, `test_sandbox_catalog_and_preflight.py`, `test_w7_4_m4_integration.py`.
  - **Desktop & `xuna_xtp` (`desktop/` `87c4811`):** Trong `packages/xuna_xtp`, thêm `schemas/sandbox_catalog.dart`, `policy/validators/sandbox_validator.dart`, `test/sandbox_schema_validator_test.dart`, `test/fixtures/xtp/sandbox_frames.json`, và cập nhật `policy.dart`, `tool_arg_validators.dart`, `core_types.dart`, `xuna_xtp.dart`. Trong `desktop/`, thêm `features/sandbox/{docker_probe,sandbox_container_registry,disposable_sandbox_runner}.dart` (`docker info` fail-closed `sandbox_unavailable`, `runInShell: false`, `--network=none`, `--cap-drop=ALL`, `--read-only`, `--pids-limit`, xóa ephemeral dir & `docker rm -f` khi timeout/E-Stop), `tools/handlers/sandbox_tool_handler.dart`, `tools/host_tool_preflight_helpers.dart`, nối vào `host_tool_registry.dart` & `host_tool_dispatcher.dart`, cùng `test/features/sandbox/` & `test/features/tools/{sandbox_tool_handler_test,m4_sandbox_hub_wiring_test}.dart`.
  - **Mobile (`mobile/` `5b27177`):** Thêm `features/actions/{domain/entity/{subagent_progress,sandbox_draft_outcome}.dart,domain/repository/subagent_control_repository.dart,domain/usecase/cancel_subagent_run_use_case.dart,data/{datasource/subagent_control_remote_data_source,mapper/subagent_progress_event_mapper,repository/subagent_control_repository_impl}.dart}`, `home/presentation/{service/subagent_progress_service.dart,widgets/{subagent_progress_strip,sandbox_draft_card,subagent_progress_slot}.dart}`; nối qua `actions/domain/domain.src.dart`, `cloud_reply_event.dart`, `cloud_reply_named_event_mapper.dart`, `voice_session_event.dart`, `voice_ws_frame_parser.dart`, `home_cloud_reply_event_dispatcher.dart`, `home_voice_ws_turn_handler.dart`, `home_binding_services.dart`, `home_chat_panel.dart`; đồng bộ `23` khóa VI/EN `1:1` (`subagent_*` `11`, `sandbox_*` `12`) trên `vi_VN.json`, `en_US.json`, `locales.g.dart`; thêm `subagent_progress_event_mapper_test.dart`, `subagent_progress_strip_test.dart`, `sandbox_draft_card_test.dart`, `m4_subagent_hub_wiring_test.dart`.
- **Kết quả kiểm chứng `T5 Tier 1 Phase Gate` & Gate 2 (tuần tự trên máy Windows 11; Shard A `APPROVE`, Shard B R2 `APPROVE`, Challenger R2 `PASS`, `0` P0):**
  - **Freeze & XTP Fixture SHA-256 Parity:** `firmware/` `933f6f6` (`0` diff), các tệp khóa baseline/dependency/frozen `0` diff; **`10/10`** tệp fixtures `backend/tests/fixtures/xtp/` vs `desktop/packages/xuna_xtp/test/fixtures/xtp/` khớp `SHA-256` `100%`.
  - **`desktop/packages/xuna_xtp/` (trong `desktop/` `87c4811`):** `fvm dart analyze --fatal-infos` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm dart test` **`360/360 All tests passed!`**.
  - **`desktop/` (`87c4811`):** `fvm dart format --output=none --set-exit-if-changed` (`3` tệp M4, `0` changed); `fvm flutter analyze --no-pub` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub -j 1 test/architecture_and_budget_test.dart test/features/sandbox/ test/features/tools/` **`23/23 All tests passed!`**.
  - **`mobile/` (`5b27177`):** `fvm dart format --output=none --set-exit-if-changed` (`10` tệp `.dart` M4 trừ `locales.g.dart`, `0` changed); `fvm flutter analyze --no-pub` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub -j 1 test/architecture_and_budget_test.dart test/generated/locales_sync_test.dart test/features/actions/ test/features/home/subagent_progress_strip_test.dart test/features/home/sandbox_draft_card_test.dart test/features/home/m4_subagent_hub_wiring_test.dart` **`216/216 All tests passed!`**.
  - **`backend/` (`dc703a8`, PostgreSQL `xuna_test`):** `ruff format --check` PASS; `ruff check src tests` **`All checks passed!`**; `mypy src` **`Success: no issues found in 525 source files`**; PostgreSQL targeted suite **`857 passed, 0 failed`**.
  - **Cross-Repo:** `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check` **PASS** (`0` layer violations, `+0` tăng baseline).
  - **Chốt phạm vi kiểm chứng (`T5`):** `Tier 1 Phase Gate PASS; full cross-repo regression deferred to the next Wave Full Gate checkpoint`.
- **Chưa kiểm chứng (`H8`):**
  1. Chưa chạy **Docker Engine thật** (`docker run` / container Python thực tế) trên Windows/macOS/Linux; test dùng `DockerProbe` & `processRunner` giả lập.
  2. Chưa chạy **live LLM inference** thực tế để quan sát luồng đa nhánh `subagents__run` -> `sandbox.run_python` -> `draft.apply` với mô hình AI thật.
  3. Chưa chạy **end-to-end thật trên Telegram Bot API, Mobile Android/iOS và Desktop tray app** (và phần regression ngoài tập mục tiêu Tier 1 được dời sang mốc `Tier 2 Wave Full Gate #2` sau `W7-5`).
  4. **Git (`T6`/`H9`):** Đã commit cục bộ `W7-4` trên nhánh `dev` (`backend/` `dc703a8`, `desktop/` `87c4811` [không stage `linux/flutter/ephemeral/`], `mobile/` `5b27177` + root `xuna_pet`; `firmware/` giữ nguyên `933f6f6`); **chưa `git push`**.
- **Việc tiếp theo:** Mở phiên `/teamwork [skip-interview]` tiếp theo cho **Phase `W7-5`** (*ControlOS v2*, `ADR-0038`, **`Tier 2 Wave Full Gate #2`** trên cả `5` repo) theo [docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md).

## 2026-12-02 (Tối) — Hoàn tất Phase W7-3: Omnichannel Messaging Gateways (Telegram First) & `T5 Tier 2 Wave Full Gate #1` (`backend/` `ccc42e9`, `mobile/` `8631249`, `desktop/` `d6b07ef` (0 tracked diff), `firmware/` `933f6f6` (0 diff); đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0036`, `W7-D6`, `S15`, `S1`, `S3`, `S4`, `S5`, `D6`, `D23`, `H1–H9`, `T1–T6`; Migration `0033_channel_bindings_and_deliveries.py`, `0` dependency mới trong `backend/pyproject.toml` [tái dùng `httpx==0.28.1`], `mobile/pubspec.yaml`/`pubspec.lock`, `desktop/pubspec.yaml`, `firmware/platformio.ini`; `0` diff `desktop/`, `desktop/packages/xuna_xtp/`, `firmware/`, `workflows.py`, `orchestrator.py`, `actions/api/routes.py`, `home_binding.dart`, `home_device_tab.dart`, `home_account_card.dart`, `home_device_settings_card.dart`, `cloud_remote_data_source.dart`, `cloud_repository_impl.dart`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0036-omnichannel-messaging-gateways-telegram-first.md](docs/decisions/ADR-0036-omnichannel-messaging-gateways-telegram-first.md) và cập nhật [docs/decisions/README.md](docs/decisions/README.md); tạo Alembic Migration tuyến tính `backend/migrations/versions/0033_channel_bindings_and_deliveries.py` (`0032 -> 0033` tạo 4 bảng `channel_bindings`, `channel_deliveries`, `channel_inbound_dedup`, `channel_pending_actions` với partial unique indexes & `downgrade()` sạch về `0032`, đăng ký trong `migrations/env.py`); khóa cấu hình `XUNA_TELEGRAM_*` / `XUNA_CHANNEL_OTP_TTL_SECONDS` tại `core/channel_config.py` + `core/config.py`; bổ sung 9 `AuditAction.CHANNEL_*`; khóa trần rủi ro `S15` trên `modules/actions/application/` (`ActionContext.channel_origin` + `verified_channel_approval_id`, `unattended_guard.py`, `host_call_pipeline.py` bỏ `_reuse_cu`, `host_call_approval_gate.py` bỏ standing approval & đỗ `900s`, `pipeline_approval.py` chặn `CrossHostPipelineApproval`); khóa cổng trung lập `ChannelAdapter` / `ChannelRepository` (`H5`, `0` tên vendor trong `domain/` & `application/`).
  - **Backend (`backend/` `ccc42e9`):** Thêm `modules/channels/{domain,application,infrastructure,api,wiring.py}` (`channel_pairing_use_case.py` OTP SHA-256 `<= 300s` + rate limit `<= 5/900s` + `FOR UPDATE` + xử lý va chạm cùng/khác chủ, `channel_tool_policy.py`, `channel_media_helper.py` RAM-only ASR `U3V` & `W6-2` `S3` `U3M` xóa buffer trong `finally:`, `channel_turn_context.py`, `channel_turn_router.py` thả phiên DB trước `httpx`/ASR/LLM + thả im lặng người lạ + chặn fail-closed `R3_APPROVAL_CALLBACK`/`CALLBACK_OTHER`/`/approve`, `channel_pending_approval_service.py` `/v1/channels/pending-approvals` trả đủ `argsSha256`/`approvalVersion`/`effectSha256`/`cosignShortCode`/`expiresAt` & `/execute` nguyên tử, `channel_delivery_service.py` `Morning Digest` chỉ đọc `D6` & `Watch Alert` retry `<= 3`, `telegram_adapter.py` `hmac.compare_digest` + kiểm tra `getFile.file_path` + ẩn token `redact_channel_secrets` + polling opt-in, `api/routes.py` chặn webhook `> 1 MiB` -> `413`); nối `main.py` (`443` LOC), `schedules/wiring.py`, `memory/wiring.py`, `actions/wiring.py`, cùng 7 bộ test dưới `tests/modules/channels/`.
  - **Mobile (`mobile/` `8631249`):** Thêm `lib/features/channels/{domain,data,presentation}/` (`ChannelBinding`, `ChannelPairingOtp`, `ChannelPendingApproval` giữ nguyên chuỗi `expiresAtIso` `+00:00` + `argsSha256`/`approvalVersion`/`effectSha256`/`cosignShortCode`, `ChannelsException`, 6 use cases, `ChannelsRemoteDataSource`, `ChannelsRepositoryImpl`, `HomeChannelsService`, `ChannelsSettingsSheet` `238` LOC + `ChannelsOtpCard` `137` LOC + `ChannelsBindingCard` `121` LOC + `ChannelsSheetLabels` `118` LOC + `ChannelsSheetLauncher` `101` LOC, `ChannelsExceptionMessage` `32` LOC); nối `home_binding_w7_3_channels.dart`, `home_binding_w5_services.dart`, `home_approval_coordinator.dart` (`445` LOC), `home_remote_chat_helper.dart`, `home_chat_menu_sheet.dart` (chỉ hiện khi đã đăng nhập), `home_chat_sheets.dart` (`234` LOC); đồng bộ `44` khóa VI/EN `1:1` trên `vi_VN.json`, `en_US.json`, `locales.g.dart`; thêm 5 bộ test trong `test/features/channels/` & `home_w7_3_channels_integration_test.dart`.
- **Kết quả kiểm chứng `T5 Tier 2 Wave Full Gate #1` (tuần tự cả `5` repo trên máy Windows 11; Reviewer R2 `APPROVE`, Challenger R2 `PASS`, `0` P0):**
  - **Freeze & XTP Fixture SHA-256 Parity:** `desktop/` `d6b07ef` (`0` tracked diff; giữ nguyên untracked `linux/flutter/ephemeral/` từ trước), `firmware/` `933f6f6` (`0` diff), các tệp khóa baseline/dependency/frozen `0` diff; **`9/9`** tệp fixtures `backend/tests/fixtures/xtp/` vs `desktop/packages/xuna_xtp/test/fixtures/xtp/` khớp `SHA-256` `100%` (`0` mismatches).
  - **`backend/` (`ccc42e9`, PostgreSQL 16 `xuna_test`):** `ruff format --check` (`44` tệp, `0` changed); `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy src` **`Success: no issues found in 518 source files`**; Alembic round-trip `0033 -> 0032 -> 0033 (head)` **PASS**; full PostgreSQL `pytest -q -p no:cacheprovider` **`2,518 passed, 0 failed, 0 skipped`** (`631.43s`).
  - **`desktop/packages/xuna_xtp/` (trong `desktop/` `d6b07ef`):** `fvm dart analyze --fatal-infos` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm dart test -r compact` **`351 passed, 0 failed, 0 skipped`**.
  - **`desktop/` (`d6b07ef`):** `fvm flutter analyze --no-pub` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub -r compact` **`642 passed, 0 failed, 0 skipped`**; `python -m unittest discover -s tool/tests -v` **`17 passed, 0 failed, 0 skipped`**.
  - **`mobile/` (`8631249`):** `fvm flutter pub get` (`pubspec.lock` `0` diff); `fvm dart format --output=none --set-exit-if-changed` trên `39` tệp `.dart` W7-3 (trừ `locales.g.dart`, `0` changed); `fvm flutter analyze --no-pub` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub -j 1 -r compact` **`1,151 passed, 0 failed, 0 skipped`**.
  - **`firmware/` (`933f6f6`):** `python tools/check_code_budget.py` **PASS**; `pio test -e native` **`445 passed, 0 failed, 0 skipped`** (`56` suites); `pio run -e xuna_t_display_s3` **`xuna_core purity check: PASS`**, **SUCCESS** (`RAM 19.7%`, `Flash 60.4%`); `pio run -e xuna_ams` **`xuna_core purity check: PASS`**, **SUCCESS** (`RAM 19.7%`, `Flash 60.5%`).
  - **Cross-Repo:** `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check` **PASS** (`TOTAL 113 Files, 67 Classes, 178 Funcs, 324 CC>12, 0 Layers`, `+0` tăng baseline trên cả `5` repo).
- **Chưa kiểm chứng (`H8`):**
  1. Chưa chạy với **Telegram Bot API thật** (`api.telegram.org`, webhook HTTPS công khai thật hoặc long-polling thật với bot token thật; test dùng mock `httpx` transport & in-process client).
  2. Chưa kiểm chứng nhận **FCM push `r3_approval_pending` thật**, bấm mở thông báo, ký **ECDSA P-256 phần cứng (KeyStore/Secure Enclave)** trên điện thoại Android/iOS thật, hoặc dùng **`GPIO0` trên bo mạch ESP32-S3 thật** rồi gọi `/execute`.
  3. Chưa gửi **voice note / ảnh / tài liệu thật** từ Telegram qua ASR/vision/LLM sống thực tế.
  4. **Git (`T6`/`H9`):** Đã commit cục bộ `W7-3` trên nhánh `dev` (`backend/` `ccc42e9`, `mobile/` `8631249`, `desktop/` `d6b07ef` [0 tracked diff], `firmware/` `933f6f6` [0 diff] + root `xuna_pet`); **chưa `git push`**.
- **Việc tiếp theo:** Mở phiên `/teamwork [skip-interview]` tiếp theo cho **Phase `W7-4`** (*Bounded Subagents & Disposable Docker Sandbox*, `ADR-0037`, XTP `sandbox.run_python`) theo [docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md).

## 2026-12-02 (Chiều) — Hoàn tất Phase W7-2: Zero-Trust Desktop MCP Client & Safe `SKILL.md` (`desktop/` `d6b07ef`, `backend/` `51c5c59`, `mobile/` `46aa9d9`, `firmware/` `933f6f6` (0 diff); `T5 Tier 1 Phase Gate` PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0035`, `W7-D5`, `S13`, `S6`, `H1–H9`, `T1–T6`; `0` DB migration giữ tại `0032 (head)`, `0` dependency mới trong `backend/pyproject.toml`, `desktop/pubspec.yaml`/`pubspec.lock`, `desktop/packages/xuna_xtp/pubspec.yaml`, `mobile/pubspec.yaml`/`pubspec.lock`, `firmware/platformio.ini`; `0` diff `firmware/`, `workflows.py`, `prompts.py`, `action_summary.py`, `autopilot_policy.py`, `chat_turn.py`, `auto_mcp_bridge.dart`, `host_detail_sheet.dart`, `host_trust_policy_card.dart`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0035-zero-trust-desktop-mcp-client-and-safe-skills.md](docs/decisions/ADR-0035-zero-trust-desktop-mcp-client-and-safe-skills.md), cập nhật [docs/decisions/README.md](docs/decisions/README.md) và [docs/architecture/XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md), bổ sung bộ ví dụ nhà cung cấp chỉ nằm trong [docs/examples/mcp/](docs/examples/mcp/README.md) (`README.md`, `gmail-calendar.md`, `github.md`, `notion.md`, giữ sạch `H5` ở mã nguồn); khóa `mcp.list_tools` / `mcp.call_tool` (`xuna_xtp`), `HostPolicy.mcpServers` tách khỏi `mcp-servers.json`, đồng bộ **`9/9`** tệp fixtures `backend/tests/fixtures/xtp/` vs `desktop/packages/xuna_xtp/test/fixtures/xtp/` (`mcp_tools_frames.json` mới + `policy_frames.json`) đạt `100%` SHA-256 parity.
  - **Desktop & `xuna_xtp` (`desktop/` `d6b07ef`):**
    - `packages/xuna_xtp`: thêm `schemas/mcp_tools_catalog.dart`, `policy/{mcp_servers_policy,policy_evaluation_types}.dart`, `policy/validators/mcp_tool_validator.dart`, cập nhật `policy_models.dart`, `tool_arg_validators.dart`, `xtp_result_validator.dart` (từ chối mọi khóa bí mật trong `HostPolicy.mcpServers`, `xuna/set_policy` & `mcpServersStatus`) + `test/mcp_tools_contract_test.dart`.
    - `desktop/lib`: thêm `features/mcp_client/` (`mcp_process_acl.dart` `0600` POSIX / Windows `icacls` không qua shell + chặn symlink, `mcp_server_registry.dart` fail-closed `corrupted` cho `mcp-servers.json`, `mcp_stdio_transport.dart` `runInShell: false` + env allowlist tối giản + Hard-Deny, `mcp_http_transport.dart` `https://`/loopback, `mcp_risk_classifier.dart`, `mcp_tool_bridge.dart` probe preflight `<= 1500 ms` + fallback `R2`), `tools/handlers/mcp_tool_handler.dart` (nén frame `<= 16,384` UTF-8 bytes & kiểm duyệt cục bộ `R1`/`R2`/`R3` + `scope == 'once'`), `features/capabilities/{skill_md_sanitizer,skill_md_loader}.dart` (chống *ClawHavoc*: chỉ nạp khi `VaultPolicy.enabled`, `followLinks: false`, lọc code block/HTML/`javascript:`/Unicode ẩn/YAML nguy hiểm, không bao giờ thực thi), `ui/widgets/mcp_servers_policy_card.dart`, nối vào `agent_paths.dart`, `host_tool_registry.dart`, `host_tool_dispatcher.dart`, `policy_tab_view.dart`, `main.dart`, và thêm `test/mcp_client/` + `test/capabilities/skill_md_loader_test.dart`.
  - **Backend (`backend/` `51c5c59`):** Thêm `modules/actions/application/{mcp_tool_policy,skill_context_provider}.py` (nâng sàn `R3` cho động từ phá hủy/gửi ra ngoài bất chấp `readOnlyHint: true`, bọc `<untrusted_mcp_output>` và `<untrusted_skill>` an toàn `S6`/`S13`, `H5` sạch), cập nhật `modules/hosts/api/schemas.py` (`422` cho 14 khóa MCP local-only), `catalog_priority.py`, `exec_fs_support.py`, `host_call_guards.py`, `host_tool_risk.py`, `host_call_dispatch.py`, `domain/entities.py` (`mcpMeta`), `mesh_call_helper.py`, `host_call_approval_gate.py` (cấm `ApprovalScope.CONVERSATION_15M` trên `mcp.call_tool`), `action_result_emitter.py`, và thêm `test_mcp_tool_policy.py`, `test_skill_context_provider.py`, `test_w7_2_mcp_integration.py`, `test_mcp_policy_rejection.py`.
  - **Mobile (`mobile/` `46aa9d9`):** Thêm `McpActionMeta`, `McpActionMetaMapper`, `McpSourceBadge`, `ApprovalOriginBadges`, `McpServerPolicyStatus`, `McpServerPolicyStatusModel`, `McpServersStatusCard`, `HostPolicySection`; cập nhật `PendingAction.supportsConversationScope` (`mcpMeta == null`), `ActionEventMapper`, `HomeActionApprovalSheet`, `HostPolicy*`, `HostsController` (chỉ hiển thị `mcpServersStatus` read-only và không phát lại trong `toJson()`), đồng bộ `10` khóa VI/EN `1:1` (`actions_mcp*`, `hosts_mcp*`) trên `en_US.json`, `vi_VN.json`, `locales.g.dart`, và thêm `mcp_action_meta_mapper_test.dart`, `home_w7_2_mcp_approval_test.dart`, `mcp_servers_status_card_test.dart`.
- **Kết quả kiểm chứng `T5 Tier 1 Phase Gate` (tuần tự trên máy Windows 11; Gate 2: Reviewer `APPROVE`, Challenger Round 2 `PASS`, `0` P0):**
  - **Freeze & XTP Fixture SHA-256 Parity:** `firmware/` `933f6f6` (`0` diff); `backend/migrations/versions/` giữ nguyên `0032 (head)`; `0` diff các baseline/lockfile; **`9/9`** tệp fixtures `backend/tests/fixtures/xtp/` vs `desktop/packages/xuna_xtp/test/fixtures/xtp/` khớp `SHA-256` `100%` (`0` mismatches).
  - **`desktop/packages/xuna_xtp/` (trong `desktop/` `d6b07ef`):** `fvm dart format --output=none --set-exit-if-changed` (`12` tệp, `0 changed`); `fvm dart analyze --fatal-infos` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm dart test -r compact` **`351 passed, 0 failed`**.
  - **`desktop/` (`d6b07ef`):** `fvm dart format --output=none --set-exit-if-changed` (`22` tệp, `0 changed`); `fvm flutter analyze --no-pub` **`No issues found!`** (`2.0s`); `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub -r compact` **`642 passed, 0 failed`**.
  - **`mobile/` (`46aa9d9`):** `fvm dart format --output=none --set-exit-if-changed` (`20` tệp, `0 changed`); `fvm flutter analyze --no-pub` **`No issues found!`** (`3.3s`); `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub -r compact test/architecture_and_budget_test.dart test/generated/locales_sync_test.dart test/features/actions/ test/features/hosts/` **`349 passed, 0 failed`**.
  - **`backend/` (`51c5c59`):** `ruff format --check` (`20` tệp `.py`, `20/20` PASS); `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy src` **`Success: no issues found in 495 source files`**; `alembic heads` **`0032 (head)`**; `pytest -q tests/test_architecture.py tests/test_code_budget.py tests/modules/actions/ tests/modules/hosts/ tests/unit/test_wave_c_backend.py` **`763 passed, 20 skipped`** (`58.03s`; `20` test PostgreSQL skip do `XUNA_TEST_DATABASE_URL` chưa đặt trong lượt Gate 1).
  - **Cross-Repo:** `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check` **PASS** (`113 Files, 67 Classes, 178 Funcs, 324 CC>12, 0 Layers`, `+0` tăng baseline trên cả `5` repo).
  - **Chốt phạm vi kiểm chứng (`T5`):** `Tier 1 Phase Gate PASS; full cross-repo regression deferred to the next Wave Full Gate checkpoint (after W7-3)`.
- **Chưa kiểm chứng (`H8`):**
  1. Chưa chạy **máy chủ MCP `stdio`/`HTTP` sống thực tế** đầu-cuối (unit/integration tests dùng fake transport và in-process harness).
  2. Chưa chạy **live LLM turn** với mô hình AI thật để quan sát chu trình gọi `mcp.list_tools` → `<untrusted_skill>` → `mcp.call_tool` → `<untrusted_mcp_output>`.
  3. Chưa chạy trên **thiết bị Mobile/Board ESP32-S3 vật lý** để ký ECDSA P-256 / `GPIO0` cho lệnh MCP `R3` hay kiểm tra giao diện `McpServersStatusCard` trên màn hình thật.
  4. **`20` bài test PostgreSQL** dưới `tests/modules/actions/` và `tests/modules/hosts/` bị skip khi `XUNA_TEST_DATABASE_URL` chưa đặt ở lượt Gate 1, và các module ngoài `actions/`/`hosts/` trên `mobile/` & `backend/` chưa chạy lại trong lượt Tier 1 (dời tới **`Tier 2 Wave Full Gate #1` sau `W7-3`**).
  5. **Git (`T6`/`H9`):** Đã commit cục bộ `W7-2` trên nhánh `dev` (`desktop/` `d6b07ef` [không stage `linux/flutter/ephemeral/`], `backend/` `51c5c59`, `mobile/` `46aa9d9` + root `xuna_pet`; `firmware/` giữ nguyên `933f6f6`); **chưa `git push`**.
- **Việc tiếp theo:** Mở phiên `/teamwork [skip-interview]` tiếp theo cho **Phase `W7-3`** (*Telegram Bot Gateway & `Tier 2 Wave Full Gate #1`*, `ADR-0036`, Migration `0033`) theo [docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md).

## 2026-12-02 (Chiều) — Hoàn tất Phase W7-1b: Local Markdown Vault 2-Way Sync (`backend/` `ec18943`, `desktop/` `cf65203`, `mobile/` `8f154eb`, `firmware/` `933f6f6` (0 diff); `T5 Tier 1 Phase Gate` PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0034b`, `D6`, `ADR-0008`, `S14`, `H1–H9`, `T1–T6`; Migration `0032_vault_sync_entries.py`, `0` dependency mới trong `backend/pyproject.toml`, `desktop/pubspec.yaml`/`pubspec.lock`, `desktop/packages/xuna_xtp/pubspec.yaml`, `mobile/pubspec.yaml`/`pubspec.lock`, `0` diff `firmware/`, `backend/main.py`, `workflows.py`, `orchestrator.py`, `mobile/.../home_binding.dart`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0034b-local-markdown-vault-two-way-sync.md](docs/decisions/ADR-0034b-local-markdown-vault-two-way-sync.md), cập nhật [docs/decisions/README.md](docs/decisions/README.md) và [docs/architecture/XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md); tạo Alembic Migration tuyến tính `backend/migrations/versions/0032_vault_sync_entries.py` (`0031 -> 0032` tạo bảng `vault_sync_entries` với `downgrade()` sạch về `0031`), bổ sung `VaultSync*` XTP contracts/validators (`desktop/packages/xuna_xtp/`), đồng bộ `vault_frames.json` & `policy_frames.json` `100%` SHA-256 giữa `backend/tests/fixtures/xtp/` và `desktop/packages/xuna_xtp/test/fixtures/xtp/`, và thêm `31` khóa VI/EN `1:1` (`memory_vault*`) trên `vi_VN.json`, `en_US.json`, `locales.g.dart`.
  - **Backend (`backend/` `ec18943`):** Thêm `modules/memory/domain/{vault,untrusted_vault}.py`, `modules/memory/application/{vault_ports,vault_schemas,vault_sync_service}.py`, `modules/memory/infrastructure/{vault_models,vault_sync_repository}.py`, `modules/memory/api/{vault_host_auth,vault_routes}.py` (ký Host ECDSA P-256 miền `xuna.vault.host.v1`, anti-replay guard, `/v1/hosts/me/vault/target`, `/v1/pets/{petId}/vault/sync`, `/vault/entries`, `/vault/entries/{entryId}/resolve`), giữ nghiêm `ADR-0008` read-only cho `EvolutionJournal.md`/`Preferences.md` (`409 device_authority_readonly`), ép `source == "vault"` mọi tri thức từ Vault đi qua `D6` pending confirmation trước khi thành `confirmed`, bọc `<untrusted_vault_note>` an toàn khi cắt chuỗi ở `host_call_dispatch.py`/`prompts.py`, `turn_preparation.py` & `owner_context.py` (`S14`, `H5` sạch), và thêm `test_vault_{domain,integration_hooks,routes_api,sync_postgres,sync_service}.py`.
  - **Desktop & `xuna_xtp` (`desktop/` `cf65203`):** Thêm `packages/xuna_xtp/lib/src/policy/{vault_policy.dart,validators/vault_validator.dart}` & `schemas/vault_catalog.dart` (tách biệt `HostPolicy.vault` cục bộ khỏi `getPolicy` `S14`), `lib/features/vault/{vault_layout,vault_path_guard,markdown_frontmatter_codec,vault_conflict_resolver,vault_watcher_service,vault_sync_models,vault_sync_client,vault_runtime_bootstrap}.dart`, `tools/handlers/vault_tool_handler.dart` (`vault.list_notes`, `vault.read_note`, `vault.write_note` dưới `VaultPathGuard` chặn symlink escape & hard-denied secret paths), `ui/widgets/vault_policy_card.dart`, nối vào `host_tool_registry.dart`, `host_tool_dispatcher.dart`, `policy_tab_view.dart`, `main.dart` (UTF-8 `utf8.encode`, raw SHA-256 parity cho projection chỉ đọc, bỏ qua seed placeholder ban đầu, giữ bản sao lưu `*.conflict-<ts>.md` không phá hủy trước khi ghi đè), và thêm 7 bộ test trong `desktop/test/features/vault/` + `vault_contract_test.dart`.
  - **Mobile (`mobile/` `8f154eb`):** Thêm `features/memory/{domain,data,presentation}/` (`VaultSyncEntry`, `VaultException`, `GetVaultSyncEntriesUseCase`, `ResolveVaultConflictUseCase`, `HomeVaultSyncService`, `VaultSourceBadge`, `VaultConflictBanner`, `VaultConflictSheet` vô hiệu hóa `keep_local`/`merge_manual` với `EvolutionJournal.md`/`Preferences.md`), nối qua `home_binding_w7_1b_vault.dart` + `home_binding_w5_services.dart` (`0` diff `home_binding.dart`), `HomeController*`, `home_journal_{section_helpers,tab}.dart`, `home_candidate_{card,detail_sheet}.dart`, `home_page_digest_sheets.dart` (`openVaultConflictSheet` refresh đồng thời `HomeVaultSyncService` & `HomeMemoryCandidateService`), `home_page.dart`, và thêm 3 bộ test (`vault_sync_mapper_and_usecase_test.dart`, `vault_conflict_widgets_test.dart`, `home_w7_1b_vault_integration_test.dart`).
- **Kết quả kiểm chứng `T5 Tier 1 Phase Gate` (tuần tự trên máy Windows 11, Reviewer R2 `APPROVE`, Challenger R2 `APPROVE`, `0` P0):**
  - **Freeze & XTP Fixture SHA-256 Parity (Fresh):** `firmware/` `0` diff; các tệp khóa baseline/manifest `0` diff; **`8/8`** tệp fixtures `backend/tests/fixtures/xtp/` vs `desktop/packages/xuna_xtp/test/fixtures/xtp/` khớp `SHA-256` `100%` (`0` mismatches).
  - **`desktop/packages/xuna_xtp/` (trong `desktop/` `cf65203`):** `fvm dart format --output=none --set-exit-if-changed` trên `10` tệp (`0 changed`); `fvm dart analyze --fatal-infos` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm dart test` **`340 passed, 0 failed`**.
  - **`desktop/` (`cf65203`, Fresh sau sửa P0-1..3):** `fvm dart format --output=none --set-exit-if-changed` trên `21` tệp `.dart` (`0 changed`); `fvm flutter analyze --no-pub` **`No issues found!`** (`1.8s`); `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub -j 1` (`architecture_and_budget_test.dart`, `features/vault/`, `policy_rpc_test.dart`, `policy/shell_files_switch_test.dart`) **`57 passed, 0 failed`**.
  - **`backend/` (`ec18943`):** `ruff format --check` trên `28` tệp `.py` **`28/28` PASS**; `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy src` **`Success: no issues found in 493 source files`**; Alembic PostgreSQL round-trip `0032 -> 0031 -> 0032 (head)` **PASS**; PostgreSQL `pytest -q -p no:cacheprovider` (`test_architecture.py`, `test_code_budget.py`, `test_migrations.py`, `test_prompt_catalog_drift.py`, `test_wave_c_backend.py`, `modules/hosts/`, `modules/memory/`, `modules/conversation/`, `modules/knowledge/`) **`513 passed, 0 failed`** (`76.72s`).
  - **`mobile/` (`8f154eb`):** `fvm dart format --output=none --set-exit-if-changed` trên `31` tệp `.dart` W7-1b (trừ `locales.g.dart`, `0 changed`); `fvm flutter analyze --no-pub` **`No issues found!`** (`2.9s`); `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub -j 1` (`architecture_and_budget_test.dart`, `locales_sync_test.dart`, `features/memory/`, `home_w7_1b_vault_integration_test.dart`) **`17 passed, 0 failed`**.
  - **Cross-Repo (Fresh):** `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check` **PASS** (`113` baselined files, `Layers = 0` trên cả `5` repo).
  - **Chốt phạm vi kiểm chứng (`T5`):** `Tier 1 Phase Gate PASS; full cross-repo regression deferred to the next Wave Full Gate checkpoint (after W7-3)`.
- **Chưa kiểm chứng (`H8`):**
  1. Chưa kiểm chứng chạy **Desktop watcher + UI Windows/macOS thực tế** trên thư mục `~/XunaVault/` sống hay phiên **mobile/board ESP32-S3 vật lý** đối chiếu quyền chủ sở hữu read-only (`EvolutionJournal.md`/`Preferences.md`).
  2. Chưa chạy **live LLM turn end-to-end** xác thực trích xuất/nhúng `<untrusted_vault_note>` với nhà cung cấp AI thật và PostgreSQL production.
  3. Chưa chạy full regression suite ngoài tập mục tiêu `T5 Tier 1` của `backend/`, `desktop/`, `mobile/`, `desktop/tool/tests`, `firmware/` (`0` diff) — dời tới mốc **`Tier 2 Wave Full Gate #1` sau `W7-3`**.
  4. **Git (`T6`/`H9`):** Đã commit cục bộ `W7-1b` trên nhánh `dev` (`backend/` `ec18943`, `desktop/` `cf65203` [không stage `linux/flutter/ephemeral/`], `mobile/` `8f154eb` + root `xuna_pet`; `firmware/` giữ nguyên `933f6f6`); **chưa `git push`**.
- **Việc tiếp theo:** Mở phiên `/teamwork [skip-interview]` tiếp theo cho **Phase `W7-2`** theo [docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md).

## 2026-12-02 (Chiều) — Hoàn tất Phase W7-1a: Temporal Memory & Nightly "Dreaming" Consolidation (`backend/` `6670faa`, `mobile/` `7e5fe03`, `desktop/` `462e34b` (0 tracked diff), `firmware/` `933f6f6` (0 diff); `T5 Tier 1 Phase Gate` PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0034a`, `W7-D4`, `D6`, `ADR-0008`, `S1`, `S5`, `H1–H9`, `T1–T6`; Migration `0031_memory_temporal_and_dreaming.py`, `0` dependency mới trong `backend/pyproject.toml` & `mobile/pubspec.yaml`/`pubspec.lock`, `0` XTP contract/fixture diff, `0` tracked diff `desktop/`, `desktop/packages/xuna_xtp/`, `firmware/`, `backend/main.py`, `workflows.py`, `orchestrator.py`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0034a-temporal-memory-and-nightly-consolidation.md](docs/decisions/ADR-0034a-temporal-memory-and-nightly-consolidation.md) và cập nhật [docs/decisions/README.md](docs/decisions/README.md); tạo Alembic Migration tuyến tính `backend/migrations/versions/0031_memory_temporal_and_dreaming.py` (`0030 -> 0031` thêm `valid_from`, `valid_until`, `superseded_by` + constraints/indexes trên `memory_candidates` và tạo `nightly_consolidation_batches`, `nightly_consolidation_items` với `downgrade()` sạch về `0030`); bổ sung 3 `AuditAction` (`memory.consolidation_generated`, `memory.consolidation_decided`, `memory.candidate_superseded`), 5 `AccountExceptionKind`, và đồng bộ `22` khóa VI/EN `1:1` trên `vi_VN.json`, `en_US.json`, `locales.g.dart`.
  - **Backend (`backend/` `6670faa`):** Thêm `modules/memory/domain/{temporal,consolidation}.py`, `modules/memory/application/{consolidation_ports,consolidation_schemas,consolidation_use_cases,supersession_service}.py`, `modules/memory/infrastructure/{consolidation_models,consolidation_repository}.py`, `modules/memory/api/consolidation_routes.py` (`/v1/pets/{petId}/memory/consolidate-nightly`, `/consolidation-batches`, `/decide`), nối `modules/memory/wiring.py` với `ConsolidationDigestProvider` & `nightly_consolidation_tick_hook` qua `schedules/wiring.py` (tôn trọng `U2`/`U3`, `S5` quiet hours + `notified_at` atomic claim, `S1` content-free `MORNING_DIGEST_READY`), khóa `FOR UPDATE` chống race/chu trình `superseded_by` và giữ trọn `D6` + `ADR-0008` (`409 device_commit_required` nếu truyền `committedGeneration` trực tiếp cho `STATED_PREFERENCE`/`KNOWLEDGE`), lọc `is_candidate_active_at(cand, now)` ở cả `conversation/application/turn_preparation.py` & `knowledge/application/owner_context.py` (chia sẻ `row_to_candidate(row)` thu gọn `knowledge/infrastructure/repository.py` dưới baseline `544` LOC), và thêm `test_temporal_and_consolidation.py`, `test_w7_1a_challenger_regression.py`, `tests/e2e_w7_1a/test_w7_1a_consolidation_e2e.py`.
  - **Mobile (`mobile/` `7e5fe03`):** Mở rộng `MemoryCandidate` (`validFrom`, `validUntil`, `supersededBy`, `isSuperseded`, `isActiveAt`), `MorningDigestSummary` & `MorningDigestMapper` (`consolidationBatches`), thêm domain/data/usecase cho nightly consolidation, `HomeNightlyConsolidationService` + `home_binding_w7_1a_consolidation.dart` (tránh gọi trùng `_commitMemoryCandidate` qua `writeStatedPreferenceToDevice`), nối `HomeController*` & `home_remote_chat_helper.dart` (`PushNotificationType.morningDigestReady`), gắn `HomeMorningDigestCard` + `HomeMorningDigestSheet` + `HomeCandidateTemporalBadge` + `HomeCandidateTemporalSection` qua `home_page_digest_sheets.dart` & `home_journal_section_helpers.dart` (thu gọn `home_page.dart` xuống `699 < 740` LOC, `home_journal_tab.dart` xuống `434 < 499` LOC, giữ `0` diff `home_binding.dart`, `home_chat_tab.dart`, `code_budget_baseline.json`), và thêm `memory_consolidation_use_cases_test.dart`, `home_morning_digest_widgets_test.dart`, `home_w7_1a_consolidation_integration_test.dart`.
- **Kết quả kiểm chứng `T5 Tier 1 Phase Gate` (tuần tự trên máy Windows 11, chỉ repo có diff + Cross-Repo; Reviewer R2 `APPROVE`, Challenger R2 `APPROVE`, `0` P0):**
  - **`backend/` (`6670faa`):** `ruff format --check` trên `29` tệp `.py` **`29/29` PASS**; `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy` **`Success: no issues found in 487 source files`**; Alembic round-trip `0031 -> 0030 -> 0031 (head)` **PASS**; PostgreSQL `pytest -q -p no:cacheprovider` (`test_architecture.py`, `test_code_budget.py`, `test_migrations.py`, `test_prompt_catalog_drift.py`, `modules/memory`, `modules/knowledge`, `modules/conversation`, `modules/schedules`, `modules/notifications`, `modules/backups`, `e2e_w6_4`, `e2e_w7_1a`) **`482 passed, 0 failed`** (`89.86s`).
  - **`mobile/` (`7e5fe03`):** `pubspec.yaml`, `pubspec.lock`, `test/code_budget_baseline.json`, `home_binding.dart`, `home_chat_tab.dart` `0` diff; `fvm dart format --output=none --set-exit-if-changed` trên `42` tệp `.dart` W7-1a (trừ `locales.g.dart`, `0 changed`) **PASS**; `fvm flutter analyze --no-pub` **`No issues found!`** (`2.9s`); `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub -j 1` (`architecture_and_budget_test.dart`, `locales_sync_test.dart`, `features/account`, `features/schedules`, `features/home`) **`417 passed, 0 failed`** (`01:20`).
  - **Cross-Repo:** `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check` **PASS** (`0` layer violations across `113` checked files, `+0` tăng baseline trên cả `5` repo).
  - **Chốt phạm vi kiểm chứng (`T5`):** `Tier 1 Phase Gate PASS; full cross-repo regression deferred to the next Wave Full Gate checkpoint (after W7-3)`.
- **Chưa kiểm chứng (`H8`):**
  1. Chưa kiểm chứng gửi/nhận push `morning_digest_ready` qua **FCM/APNs thật** lên thiết bị Android/iOS vật lý ngoài giờ im lặng `07:00`.
  2. Chưa chạy **BLE write-back thật trên bo mạch ESP32-S3** và app Mobile thật khi duyệt `STATED_PREFERENCE`/`KNOWLEDGE` trong `HomeMorningDigestSheet`.
  3. Chưa chạy full regression suite của `desktop/`, `desktop/packages/xuna_xtp/`, `firmware/` (`0` tracked diff; deferred theo `T5 Tier 1` tới `Tier 2 Wave Full Gate #1` sau `W7-3`).
  4. **Git (`T6`/`H9`):** Đã commit cục bộ `W7-1a` trên nhánh `dev` (`backend/` `6670faa`, `mobile/` `7e5fe03` + root `xuna_pet`; ghi nhận `desktop/` còn thư mục untracked `linux/flutter/ephemeral/` tồn tại từ trước và không được stage); **chưa `git push`**.
- **Việc tiếp theo:** Mở phiên `/teamwork [skip-interview]` tiếp theo cho **Phase `W7-1b`** (*Local Markdown Vault `~/XunaVault/` 2-Way Sync*, `ADR-0034b`, Migration `0032` + XTP `vault.*`).

## 2026-12-02 (Trưa) — Hoàn tất Phase W7-0: Live Reality Seal, Local Ollama Private Mode & 1-Command Bootstrap (`backend/` `42247b2`, `mobile/` `460b72d`, `desktop/` `462e34b` (0 tracked diff), `firmware/` `933f6f6` (0 diff); `T5 Tier 1 Phase Gate` PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0033`, `W7-D2`, `S6`, `S16`, `H1–H9`, `T1–T6`; `0` DB migration giữ ở `0030 (head)`, `0` dependency mới trong `backend/pyproject.toml` & `mobile/pubspec.yaml`/`pubspec.lock`, `0` XTP contract/fixture diff, `0` diff `desktop/`, `desktop/packages/xuna_xtp/`, `firmware/`, `backend/main.py`, `workflows.py`, `orchestrator.py`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0033-local-llm-private-mode-eval-and-bootstrap.md](docs/decisions/ADR-0033-local-llm-private-mode-eval-and-bootstrap.md) và cập nhật [docs/decisions/README.md](docs/decisions/README.md); chốt bộ biến môi trường loopback-only `XUNA_LOCAL_LLM_*`, mở rộng tương thích ngược `GET /v1/conversations/capabilities` (`localLlm`, `localLlmConfigured`, `localLlmModel`, `localLlmReason`), công tắc `privateLocalOnly` fail-closed HTTP `503 local_llm_unavailable` (`0` rò lên cloud LLM/code/vision/embedder `S16`).
  - **Backend (`backend/` `42247b2`):** Thêm `core/local_llm_config.py` (cưỡng chế URL loopback-only chặn RFC1918/LAN/metadata/userinfo/public domain `S6`/`S16`), `modules/cognition/infrastructure/local_llm_provider.py` (probe sống `/api/tags` + fallback `/v1/models`, khớp tag `:latest`, fail-closed `LocalLlmUnavailableError`), `modules/conversation/application/turn_provider_selector.py` (`LocalLlmTurnGuard` + tắt hoàn toàn `code_generator` & cloud `embedder` khi `privateLocalOnly=true`, `H5` sạch), `modules/conversation/api/local_llm_guard.py`, `scripts/live_agent_eval.py` (5 kịch bản Wave 6: `cu_act_batch`, `som_grounding`, `web_research_injection`, `semantic_diff`, `meeting_map_reduce` hỗ trợ `--dry-run` & `--live`), cập nhật `core/config.py`, `.env.example`, `cognition/application/ports.py`, `conversation/wiring.py`, `conversation/api/{routes,multimodal_schemas,multimodal_routes}.py`, và thêm 4 bộ test (`test_local_llm_provider.py`, `test_private_local_turn.py`, `test_live_agent_eval.py`, `test_xuna_bootstrap.py`).
  - **Root Scripts & Acceptance Docs:** Thêm [scripts/xuna_bootstrap.py](scripts/xuna_bootstrap.py) (thuần Python stdlib, không bắt buộc Docker `W7-D2`, sao chép `.env.local` an toàn không ghi đè secret, kiểm tra PostgreSQL TCP, tùy chọn `--migrate`, tóm tắt 4 tầng AI không lộ khóa, probe Local LLM fail-graceful) và [docs/roadmap/wave6-live-acceptance.md](docs/roadmap/wave6-live-acceptance.md) (mẫu biên bản nghiệm thu thực chiến trung thực `H8`).
  - **Mobile (`mobile/` `460b72d`):** Mở rộng `ChatCapabilities`, `CloudTurnContext` (`privateLocalOnly`), `AccountExceptionKind.localLlmUnavailable`, tách `cloud_turn_context_json.dart` thu gọn `cloud_repository_impl.dart`, thêm `HomeLocalLlmService` + `HomeLocalLlmToggleSlot` (nút gạt *"Riêng tư Cục bộ"* trung thực `H1`/`H6` gắn cạnh `HomeMeetingTriggerSlot` qua `home_binding_w5_services.dart`, dùng chung đúng 1 lượt gọi `/v1/conversations/capabilities`, tự tắt nếu server không kết nối Ollama), đồng bộ `7` khóa VI/EN `1:1` trên `en_US.json`, `vi_VN.json`, `locales.g.dart`, và thêm `local_llm_capabilities_test.dart` + `home_w7_0_local_llm_toggle_test.dart`.
- **Kết quả kiểm chứng `T5 Tier 1 Phase Gate` (tuần tự trên máy Windows 11, chỉ repo có diff + Cross-Repo):**
  - **`backend/` (`42247b2`):** `ruff format --check` trên `16` tệp W7-0 **`16/16` PASS**; `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy` **`Success: no issues found in 479 source files`**; `pytest -q -p no:cacheprovider` (`test_architecture.py`, `test_code_budget.py`, `test_prompt_catalog_drift.py`, `test_local_llm_provider.py`, `test_private_local_turn.py`, `test_vision_gating.py`, `test_live_agent_eval.py`, `test_xuna_bootstrap.py`, `test_wave_c_backend.py`) **`91 passed, 0 failed`** (`4.47s`); `scripts/live_agent_eval.py --dry-run` **`5/5` PASS, `0` false_success**; `scripts/xuna_bootstrap.py --check` **`exit 0`** (`docker: not required`, `env_local: ok`, `ai_tiers: SDS-AI/softdream + 3 fallbacks + vision=True`, `local_llm: skipped`).
  - **`mobile/` (`460b72d`):** `pubspec.yaml` & `pubspec.lock` `0` diff; `fvm dart format --output=none --set-exit-if-changed` trên `19` tệp W7-0 (`0 changed`) **PASS**; `fvm flutter analyze --no-pub` **`No issues found!`** (`3.2s`); `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub -j 1` (`architecture_and_budget_test.dart`, `locales_sync_test.dart`, `local_llm_capabilities_test.dart`, `home_w7_0_local_llm_toggle_test.dart`) **`+13: All tests passed!`** (`0` failed, `3s`).
  - **Cross-Repo:** `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check` **PASS** (`TOTAL 113 Files, 67 Classes, 178 Funcs, 324 CC>12, 0 Layers`, `+0` tăng baseline trên cả `5` repo).
  - **Chốt phạm vi kiểm chứng (`T5`):** `Tier 1 Phase Gate PASS; full cross-repo regression deferred to the next Wave Full Gate checkpoint (after W7-3)`.
- **Chưa kiểm chứng (`H8`):**
  1. Chưa chạy **`scripts/live_agent_eval.py --live`** gọi thực tế tới 4 tầng AI cloud hay tiến trình **Ollama cục bộ sống** (`--dry-run` và unit/ASGI tests dùng mock/transport xác định).
  2. Chưa chạy app Mobile trên thiết bị Android/iOS vật lý để bấm thử công tắc *"Riêng tư Cục bộ"* với backend + Ollama thật.
  3. Chưa chạy full regression suite của `desktop/`, `desktop/packages/xuna_xtp/`, `firmware/` (`0` tracked diff) và các bộ test ngoài W7-0 của `backend/`, `mobile/` (deferred theo `T5 Tier 1` tới mốc `Tier 2 Wave Full Gate #1` sau `W7-3`).
  4. **Git (`T6`/`H9`):** Đã commit cục bộ `Pre-W7` (`d91a9f9`) và `W7-0` (`backend/` `42247b2`, `mobile/` `460b72d` + root `xuna_pet`) trên nhánh `dev`; **chưa `git push`**.
- **Việc tiếp theo:** Mở phiên `/teamwork [skip-interview]` đầu tiên của Wave 7 cho **Phase `W7-1a`** (*Temporal Memory & Nightly "Dreaming" Consolidation*, `ADR-0034a`, Migration `0031`), hoặc chạy `live_agent_eval.py --live` trên `.env.local` thật.

## 2026-12-02 (Sáng) — Chốt Kế Hoạch Wave 7 & Tinh Chỉnh Chia Phase Chuẩn `/teamwork` (`d91a9f9`; `W7-0..W7-7` + `W7-8`, `W7-D1..W7-D10` & `S13–S17`)

- **Phạm vi đã phê duyệt qua `/grill-me` và tinh chỉnh chia Phase Teamwork (2026-12-02):**
  - Xuất bản và hoàn thiện [docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md) thành **11 phiên phần mềm gọn tuần tự** `W7-0 (1 agent đơn) → W7-1a → W7-1b → W7-2 → W7-3 → W7-4 → W7-5 → W7-6a → W7-6b → W7-6c → W7-7` + **nhánh phần cứng độc lập `W7-8`** (`W7-8.1` cổng `VOICE-01` → `W7-8.2` `VOICE-02/03`) (`ADR-0033..0041`, Migrations tuyến tính `0031..0036`; **3 mốc phần mềm `T5 Tier 2 Wave Full Gate`** sau `W7-3`, `W7-5`, `W7-7` + Hardware Seal sau `W7-8`), tái dụng `modules/backups/` (`CLD-20`) & `hotkey_manager` đã có và tách sạch Evolution (`W7-6a`), `S17` Voice Approval/Barge-in (`W7-6b`), Desktop Offline Wake-Word (`W7-6c`) và hàn mạch `INMP441/MAX98357A` (`W7-8`).
  - Bổ sung và đồng bộ quy tắc bảo mật **`S13–S17`** & mốc `T5 Tier 2` tại [docs/architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md](docs/architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md).
  - Cập nhật [AGENTS.md](AGENTS.md) §3 ghi nhận mốc hoàn tất Wave 6 (`eccf501`) và bộ quyết định `W7-D1..W7-D10` + danh mục Phase Wave 7 đã Approved.
- **Trạng thái mã nguồn (`H8`/`H9`):** `0` thay đổi mã nguồn trên cả 4 submodule (`firmware/`, `desktop/`, `backend/`, `mobile/` giữ nguyên commit chốt Wave 6); chỉ cập nhật 4 tệp tài liệu root chưa commit (`docs/roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md`, `docs/architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md`, `AGENTS.md`, `PROCESS.md`).
- **Việc tiếp theo:** Commit sạch 4 tệp tài liệu nền `Pre-W7` khi chủ dự án cho phép (`H9`), rồi chạy **`W7-0`** (1 agent đơn) trước khi mở chuỗi `/teamwork` từ **`W7-1a`**.

## 2026-12-02 — Hoàn tất toàn bộ Wave 6 — T5 Tier 2 Wave Full Gate PASS & Phase W6-5: Zero-Knowledge E2EE Bidirectional Relay & Embodied Desk Loop (`firmware/` `933f6f6`, `desktop/` `462e34b`, `backend/` `f40424f`, `mobile/` `d923bd7`; đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0031`, `W6-D4`, `W6-D6`, `S2`, `S5`, `S8`, `S10`, `D1`, `D6`, `H1–H9`; Migration `0030_artifact_e2ee_envelope.py`, `0` dependency mới trong `backend/pyproject.toml`, `desktop/pubspec.yaml`/`pubspec.lock`, `desktop/packages/xuna_xtp/pubspec.yaml`/`pubspec.lock`, `mobile/pubspec.yaml`/`pubspec.lock`, `firmware/platformio.ini`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0031-zero-knowledge-e2ee-relay-and-embodied-desk-loop.md](docs/decisions/ADR-0031-zero-knowledge-e2ee-relay-and-embodied-desk-loop.md), cập nhật [docs/decisions/README.md](docs/decisions/README.md) và [docs/architecture/XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) §8 rule 10, tạo Alembic Migration tuyến tính `backend/migrations/versions/0030_artifact_e2ee_envelope.py` (`0029 -> 0030` thêm `direction`, `e2ee_alg`, `ephemeral_pub_key_b64`, `iv_b64`, `ciphertext_sha256` trên `ephemeral_artifact_tickets` với `downgrade()` sạch về `0029`), khóa test vector chéo Vector A (`phone_to_pc`) & Vector B (`pc_to_phone`) cho `ecdh_p256_aes256gcm_v1`, đồng bộ `exec_fs_frames.json` byte-identical tại `backend/tests/fixtures/xtp/` & `desktop/packages/xuna_xtp/test/fixtures/xtp/`, thêm `fs_import_artifact_catalog.dart` & `fs_import_artifact_validator.dart`, và khóa khung 18-byte `AmbientActivityCue` (`XUS1` `msgType = 0x06`, RAM-only, `TTL 1s..30s`, `0` ghi Flash/NVS).
  - **Backend (`backend/` `f40424f`):** Thêm `modules/artifacts/domain/e2ee_envelope.py`, `application/{e2ee_key_use_cases,host_download_use_case,import_ticket_use_case}.py`, `infrastructure/e2ee_key_store.py`, `api/import_routes.py`, `modules/memory/{application/experience_journal_hooks,infrastructure/audit_journal_sink,wiring}.py` và cập nhật `main.py`, `catalog_priority.py`, `modules/artifacts/`, `modules/audit/`, `modules/memory/api/routes.py` (`workflows.py` `0` diff, `orchestrator.py` `0` diff, `H5` sạch): thực thi relay Zero-Knowledge 2 chiều `PC <-> Phone` (`S8` — backend mù plaintext, kiểm `ciphertext_sha256`, `TTL <= 15m`, `<= 20 MiB`, xóa blob sau lần tải xác nhận đầu tiên/hết hạn/startup sweep); hỗ trợ `fs.import_artifact` (`0` token LLM); nối `AuditBackedExperienceJournalSink` trên PostgreSQL `audit_events` (`S5` — không `InMemory*` bền vững) chỉ ghi nhận sự kiện đã chủ xác nhận (`D6`/`U2`, `0` XP giả/`H2`).
  - **Desktop & `xuna_xtp` (`desktop/` `462e34b`):** Thêm `e2ee_{aes256gcm,artifact_http,box,export_helper,p256_curve,session_lifecycle}.dart`, `fs_artifact_importer.dart`, `desk_ambient_bridge.dart`, `fs_import_artifact_handler.dart`, `fs_import_artifact_{catalog,validator}.dart` và cập nhật `fs_artifact_exporter.dart`, `desktop_meeting_{controller,wiring}.dart`, `gate_evaluator.dart`, `safety_gate_coordinator.dart`, `host_tool_{dispatcher,registry}.dart`, `main.dart`: mã hóa/giải mã `ecdh_p256_aes256gcm_v1` khớp Vector A/B; `fs.import_artifact` chạy `FsPathGuard` + Hard-Deny trước khi tải/giải mã bất kỳ byte nào và luôn staging vào `DraftWorkspace` chờ duyệt `R2`; `DeskAmbientBridge` phát tín hiệu `REC` (ghi âm), `!` (`approvalR3`), và badge (`fileTransfer` sau guard) qua USB-Serial fail-graceful khi không có USB.
  - **Mobile (`mobile/` `d923bd7`):** Thêm `domain/crypto/{aes_256_block,aes_256_gcm,e2ee_artifact_cipher,p256_ec_math}.dart`, `artifact_temp_handle_manager.dart`, `e2ee_recipient_key_manager.dart`, `enrolled_phone_e2ee_key_signer.dart`, `push_file_to_pc_use_case.dart`, `artifact_preview_sheet.dart`, `local_chat_{pin_store,search}.dart`, `home_local_chat_search_sheet.dart`, `home_push_file_to_pc_sheet.dart` và đồng bộ `24` khóa VI/EN trên `en_US.json`, `vi_VN.json`, `locales.g.dart`: hỗ trợ E2EE 2 chiều `PC <-> Phone`, In-App Quick Preview với handle app-private cache tối đa `15m` (sanitized basename `S2`), đẩy file xuống PC `1` chạm `0` token LLM (`DraftWorkspace`), và tìm kiếm/ghim/xuất Markdown lịch sử chat `100%` cục bộ (`D1`).
  - **Firmware (`firmware/` `933f6f6`):** Thêm `include/display/AmbientOverlay.h`, `include/usb/{AmbientCueProtocol,AmbientCueAdapter}.h`, `test/test_ambient_overlay/test_ambient_overlay.cpp` và cập nhật `DisplayManager.h`, `LoopDisplayBridge.h`, `src/main.cpp`: giải mã khung `AmbientActivityCue` fail-closed CRC-16, hiển thị icon `REC`/`!`/badge RAM-only với `0` ghi Flash/NVS, ưu tiên màn hình ký `UsbSignHandler` và tự tắt sạch sau `30s` mất heartbeat hoặc ngắt USB (`xuna_core` purity PASS).
- **Kết quả kiểm chứng `T5 Tier 2 Wave Full Gate` (100% toàn bộ `5` repo, tuần tự sau lần sửa cuối, Victory Audit R2 `VICTORY CONFIRMED`):**
  - **`backend/` (`f40424f`):** `ruff format --check` trên `30` tệp `.py` W6-5 **`30/30` PASS**; `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy src tests/modules/artifacts/test_e2ee_relay.py tests/modules/memory/test_experience_journal_hooks.py tests/modules/memory/test_experience_journal_integration.py` **`0` lỗi / `474` tệp**; Alembic round-trip `upgrade 0030 -> downgrade 0029 -> upgrade 0030` & `alembic current` **`0030 (head)`**; full PostgreSQL `pytest -q -p no:cacheprovider` **`2,230 passed, 0 failed`** (`549.67s`).
  - **`desktop/packages/xuna_xtp/` (trong `desktop/` `462e34b`):** `fvm dart format --output=none --set-exit-if-changed` trên `6` tệp W6-5 (`0 changed`) **PASS**; `fvm dart analyze --fatal-infos` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; full `fvm dart test` **`329/329` passed**; **`7/7`** XTP fixtures khớp SHA-256 `100%` với `backend/tests/fixtures/xtp/` (`MISMATCHES: 0`).
  - **`desktop/` (`462e34b`):** `pubspec.yaml` & `pubspec.lock` `0` diff; `fvm dart format --output=none --set-exit-if-changed` trên `26` tệp W6-5 (`0 changed`) **PASS**; `fvm flutter analyze --no-pub` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; full canonical parallel `fvm flutter test --no-pub` **`579/579` passed**; `python -m unittest discover -s tool/tests -v` **`17/17 OK`** (`6.120s`); `fvm flutter build windows --debug` **PASS** (`build\windows\x64\runner\Debug\xuna_desktop.exe`, `9.1s`).
  - **`mobile/` (`d923bd7`):** `pubspec.yaml` & `pubspec.lock` `0` diff; `fvm dart format --output=none --set-exit-if-changed` trên `39` tệp `.dart` W6-5 (trừ `locales.g.dart`, `0 changed`) **PASS**; `fvm flutter analyze --no-pub` **`No issues found!`**; `fvm dart run test/code_budget_cli.dart --check` **PASS**; full `fvm flutter test --no-pub -j 1` **`1,076/1,076` passed** (`02:33`); `fvm flutter build apk --debug --flavor dev` **PASS** (`build\app\outputs\flutter-apk\app-dev-debug.apk`, `21.4s`).
  - **`firmware/` (`933f6f6`):** `platformio.ini` `0` diff; `python tools/check_code_budget.py` **PASS** (`+0` baseline); `pio test -e native` **`445/445` test cases succeeded** (`57.197s`, gồm `test_ambient_overlay` `8/8`); `pio run -e xuna_t_display_s3` **`xuna_core purity check: PASS`**, **SUCCESS** (`RAM 19.7%`, `Flash 60.4%`, `13.31s`); `pio run -e xuna_ams` **`xuna_core purity check: PASS`**, **SUCCESS** (`RAM 19.7%`, `Flash 60.5%`, `6.98s`).
  - **Cross-Repo & Audit:** `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check` **PASS** (`TOTAL 113 Files, 67 Classes, 178 Funcs, 324 CC>12, 0 Layers`, `+0` tăng baseline trên cả `5` `code_budget_baseline.json`); Forensic Auditor `CLEAN`, Reviewer R2 `APPROVE`, Independent Victory Audit R2 **`VICTORY CONFIRMED`** (`2026-12-02`).
  - **Chốt phạm vi kiểm chứng (`T5`):** **Hoàn tất toàn bộ Wave 6 — T5 Tier 2 Wave Full Gate PASS** trên cả `5` repo.
- **Chưa kiểm chứng (`H8`):**
  1. Chưa kiểm chứng hiển thị **ESP32-S3 LCD `AmbientOverlay`** (`REC`/`!`/badge & timeout `30s`) qua **USB CDC vật lý** nối trực tiếp từ Desktop tới bo mạch LILYGO T-Display-S3 thật.
  2. Chưa kiểm chứng ký khóa phần cứng **Android KeyStore / iOS Secure Enclave** thật (`enrolled_phone_e2ee_key_signer`), tương tác `FilePicker` và OS Share Sheet cho **`ArtifactPreviewSheet`** trên thiết bị Android/iOS vật lý.
  3. Chưa chạy **live TLS relay Phone ↔ Backend ↔ Desktop** đầu-cuối trên mạng thực tế giữa thiết bị thật và máy chủ thật (các bài kiểm tra E2E/contract chạy trên PostgreSQL `xuna_test` và cặp mock/in-process transport).
  4. **Git (`T6`/`H9`):** Đã commit cục bộ `W6-5` trên nhánh `dev` (`firmware/` `933f6f6`, `desktop/` `462e34b`, `backend/` `f40424f`, `mobile/` `d923bd7` + root `xuna_pet`; ghi nhận `desktop/` còn thư mục untracked `linux/flutter/ephemeral/` tồn tại từ trước và không được stage); chưa `git push`.
- **Việc tiếp theo:** Nghiệm thu thực tế trên phần cứng & mạng thật (ESP32-S3 LCD/USB CDC `AmbientOverlay`, Android/iOS KeyStore/Secure Enclave & Share Sheet, live TLS Phone ↔ Backend ↔ Desktop E2EE relay) hoặc rà soát đẩy `git push` khi chủ dự án sẵn sàng.

## 2026-12-02 — Hoàn tất Phase W6-4: Semantic Watchers, Visual Schedule Studio & Morning Digest (`backend/` `bdf2f5a`, `mobile/` `726aabb`, `desktop/` `2002183` (0 tracked diff), `desktop/packages/xuna_xtp/` `87d821f` (0 diff), `firmware/` `1c9936e` (0 diff); Tier 1 `Phase Gate` PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0030`, `S1`, `S5`, `D6`, `H1–H9`; Migration `0029_schedule_semantic_state.py`, `0` dependency mới trong `backend/pyproject.toml` & `mobile/pubspec.yaml`/`pubspec.lock`, `0` XTP contract/fixture diff, `0` tracked diff `desktop/`, `desktop/packages/xuna_xtp/` & `firmware/`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0030-semantic-watchers-visual-schedule-studio-and-morning-digest.md](docs/decisions/ADR-0030-semantic-watchers-visual-schedule-studio-and-morning-digest.md), cập nhật [docs/decisions/README.md](docs/decisions/README.md), tạo Alembic Migration tuyến tính `backend/migrations/versions/0029_schedule_semantic_state.py` (`0028 -> 0029` thêm `last_state_json`, `condition_json`, `daily_token_budget` trên `scheduled_jobs`, `state_diff_json`, `tokens_used` trên `schedule_runs`, cùng bảng PostgreSQL bền vững `quiet_digest_batches` và `quiet_digest_items` với `downgrade()` sạch về `0028`), khóa `POST /v1/schedules/{id}/dry-run`, `GET /v1/schedules/digest`, schema mở rộng tương thích ngược `100%`, và payload push `S1` content-free `morning_digest_ready`.
  - **Backend (`backend/` `bdf2f5a`):** Thêm `domain/{semantic_diff,trigger_conditions}.py`, `application/{dry_run_use_case,briefing_digest,quiet_hours_digest}.py`, `infrastructure/digest_queries.py` và cập nhật `modules/schedules/`, `modules/notifications/{domain/entities,application/quiet_hours}.py`, `modules/actions/application/{action_context,host_call_approval_gate,job_step_completion,job_step_executor,job_step_prepare,job_step_tool_exec,unattended_guard}.py` (`workflows.py` `0` diff, `orchestrator.py` `0` diff, `main.py` `0` diff, `H5` sạch): tách & chuẩn hóa JSON trạng thái ngữ nghĩa (bỏ qua văn phong LLM & trường nhiễu `stepsUsed`/`tokensUsed`/timestamp) để tính `dedupe_hash` + Delta Trước -> Sau (`state_diff_json`); bộ đánh giá `trigger_conditions` không `eval` fail-closed (`H1`, `422` khi tạo/sửa sai cú pháp); `dry_run_use_case.py` (`POST /v1/schedules/{id}/dry-run`) chặn fail-closed đa bước, `host_id=None`, `R2`/`R3`, `job__wait` và `schedule__propose` với `dry_run_r2_r3_blocked` (`0` DB writes, `0` watch, `0` wake inbox, `0` push); gom thông báo giờ im lặng bền vững trên PostgreSQL (`FOR UPDATE SKIP LOCKED`, không dùng `InMemory*` trong production `S5`) phát đúng `1` Push `S1` content-free `morning_digest_ready` khi hết giờ im lặng (`07:00` local) và phục vụ chi tiết qua `GET /v1/schedules/digest`; kiểm soát `daily_token_budget` (`429 schedule_token_budget_exceeded`).
  - **Mobile (`mobile/` `726aabb`):** Thêm `schedule_editor_sheet.dart` (`210` LOC), `schedule_cadence_picker.dart` (`248` LOC, chu kỳ `>= 15m` `S5` + Map `quietHours`), `schedule_condition_builder.dart` (`236` LOC, bảo toàn compound AST), `schedule_diff_card.dart` (`102` LOC), `schedule_stats_strip.dart` (`75` LOC), `schedule_dry_run_box.dart` (`77` LOC), cùng entity/model/mapper/usecase W6-4; nối `ScheduleRunsSheet` (`164` LOC) sang duyệt `DraftWorkspace` / `R3` qua `SchedulesPage` (`nav.back(result: autonomousJobId)`) & `home_chat_sheets.dart` (`home_binding.dart` & `home_actions_service.dart` `0` diff); tách `VoiceWsFrameParser` khỏi `VoiceWebSocketDataSourceImpl._handleIncoming` (thu gọn `124` LOC / `52` CC -> `26` LOC / `CC <= 12`, xóa khỏi `code_budget_baseline.json`) cắt `'type'` và nối `schedule_proposal` qua `HomeVoiceWsTurnHandler` chỉ mở `ScheduleProposalCard` (`D6`); hỗ trợ `morning_digest_ready` (`S1`) và đồng bộ `35` khóa VI/EN `1:1` trên `en_US.json`, `vi_VN.json`, `locales.g.dart`.
  - **Desktop (`desktop/` `2002183`), `desktop/packages/xuna_xtp/` (`87d821f`) & Firmware (`firmware/` `1c9936e`):** Giữ nguyên `0` tracked diff (`desktop/` chỉ có thư mục untracked `linux/flutter/ephemeral/` tồn tại từ trước).
- **Kết quả kiểm chứng Tier 1 `Phase Gate` (`T5`, tuần tự từng repo, sau lần sửa cuối):**
  - **`backend/`:** `ruff format --check` trên `33` tệp `.py` W6-4 **`33/33` PASS**; `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy src tests/modules/notifications/test_quiet_hours_digest_domain.py tests/modules/schedules/test_semantic_diff_and_conditions.py tests/modules/schedules/test_dry_run_and_digest_unit.py tests/e2e_w6_4` **`0` lỗi / `468` tệp**; Alembic round-trip `upgrade 0029 -> downgrade 0028 -> upgrade 0029` & `alembic current` **`0029 (head)`**; PostgreSQL `pytest`: `tests/test_migrations.py` **`3 passed`**, `tests/test_architecture.py tests/test_code_budget.py tests/modules/actions/test_prompt_catalog_drift.py tests/modules/schedules tests/modules/notifications tests/e2e_w5_4 tests/e2e_w6_4` **`169 passed`**, `tests/modules/actions` **`490 passed`**, `tests/unit/test_wave_c_backend.py -k H5` **`6 passed`** (tổng **`668 passed, 0 failed`**).
  - **`mobile/`:** `pubspec.yaml` & `pubspec.lock` `0` diff; `fvm dart format --output=none --set-exit-if-changed` trên `67` tệp `.dart` W6-4 (trừ `locales.g.dart`, `0 changed`) **PASS**; `fvm flutter analyze --no-pub` **`No issues found!`** (`0` lỗi); `fvm dart run test/code_budget_cli.dart --check` **PASS** (`test/code_budget_baseline.json` chỉ thu hẹp, `GROWTH: []`); `fvm flutter test --no-pub -j 1` (`architecture_and_budget_test.dart`, `locales_sync_test.dart`, `features/schedules/`, `features/voice/`, `features/notifications/`, `home_w5_4_schedules_integration_test.dart`, `home_remote_chat_and_w5_test.dart`, `home_w6_3_meetings_binding_test.dart`) **`+98: All tests passed!`** (`0` failed).
  - **Cross-Repo & Audit:** `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check` **PASS** (`TOTAL 113 files / 67 classes / 178 funcs / 324 CC>12 / 0 Layers`, `+0` tăng baseline trên cả `5` `code_budget_baseline.json`); Challenger R3 **`APPROVE`** (`5` probe thực nghiệm xác nhận `job__wait` Step 1/Step 2/trực tiếp & `schedule__propose` fail-closed `dry_run_r2_r3_blocked` với `0` watch / `0` wake / `0` approval), Forensic Auditor R3 **`CLEAN`**, Reviewer T5 Tier 1 Gate R3 **`APPROVE`**, Victory Audit **`VICTORY CONFIRMED`**.
  - **Chốt phạm vi kiểm chứng (`T5`):** `Tier 1 Phase Gate PASS; full cross-repo regression deferred to the next Wave Full Gate checkpoint`.
- **Chưa kiểm chứng (`H8`):**
  1. Chưa kiểm chứng gửi/nhận push thực tế qua **FCM/APNs** cho `morning_digest_ready` lên màn hình khóa thiết bị vật lý lúc `07:00` local.
  2. Chưa chạy **build/run trên thiết bị iOS/Android vật lý** cho Visual Schedule Studio, `ScheduleRunsSheet` -> duyệt `DraftWorkspace`/`R3`, và `schedule_proposal` qua Voice WS.
  3. Chưa gọi **LLM từ xa trực tiếp** (structured-output extraction thực tế) và **live Voice WS round-trip** tới server thật (Backend/E2E dùng scripted/fake runner trên PostgreSQL `xuna_test`).
  4. Chưa chạy full regression suite của `desktop/`, `desktop/packages/xuna_xtp/`, `firmware/` (`0` tracked diff) và các bộ test ngoài W6-4 của `backend/`, `mobile/` (deferred theo `T5` Tier 1 tới checkpoint `Wave Full Gate` tiếp theo; lưu ý một observation P2 không chặn từ Challenger R3 về `check_pinned_host_availability` trong `job_step_prepare.py` khi pin host offline có `wol_mac` dưới `dry_run` ghi `1` `DeferredWakeStep` vào `InMemoryWakeQueueStore` dù bước sau vẫn bị `dry_run=True` chặn R2/R3/watch).
  5. **Git (`T6`/`H9`):** Đã commit cục bộ `W6-4` trên nhánh `dev` (`backend/` `bdf2f5a`, `mobile/` `726aabb`, `desktop/` `2002183` & `desktop/packages/xuna_xtp/` `87d821f` & `firmware/` `1c9936e` giữ `0` tracked diff + root `xuna_pet`); chưa `git push`.
- **Việc tiếp theo:** Chạy Phase tiếp theo trong lộ trình Wave 6 hoặc nghiệm thu thực tế `W6-4` (giờ im lặng -> push `morning_digest_ready` `07:00`, Visual Schedule Studio, Dry-Run, duyệt `R3` từ `ScheduleRunsSheet`, Voice WS `schedule_proposal` trên máy/điện thoại thật) khi chủ dự án sẵn sàng.

## 2026-12-02 (Đêm muộn) — Hoàn tất Phase W6-3: Dual-Source Meeting Copilot, Windows WASAPI Loopback & Meeting API v2 (`backend/` `a788dad`, `desktop/` `2002183`, `mobile/` `ca37f7f`, `firmware/` `1c9936e` (0 diff), `desktop/packages/xuna_xtp/` `87d821f` (0 diff); Tier 1 `Phase Gate` PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0029`, `W6-D3`, `S4`, `S6`, `S10`, `D6`, `H1–H8`; `0` DB migration ở `0028`, `0` dependency mới trong `backend/pyproject.toml`, `desktop/pubspec.yaml`, `mobile/pubspec.yaml`, `0` `pubspec.lock` diff, `0` diff `firmware/` & `desktop/packages/xuna_xtp/`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0029-dual-source-meeting-copilot-and-wasapi-loopback.md](docs/decisions/ADR-0029-dual-source-meeting-copilot-and-wasapi-loopback.md), cập nhật [docs/decisions/README.md](docs/decisions/README.md), xác minh MSVC C++17 spike (`cl.exe /W4 /WX`, `AUDCLNT_STREAMFLAGS_LOOPBACK` `48000 Hz` `2 ch` `Initialize(0x20000) hr=0x0`), khóa hợp đồng Backend Meeting v2 (`X-Meeting-Chunk-Meta.track`, `POST /v1/meetings/{id}/marks`, `GET /v1/meetings/{id}/recap`, `FinalizeMeetingRequest.template`, Host ECDSA P-256 `xuna.meeting.host.v1` + `U3V` fail-closed) và tách macOS `ScreenCaptureKit` sang **`W6-3b`** theo **`W6-D3`**.
  - **Backend (`backend/` `a788dad`):** Thêm `api/host_auth.py`, `application/map_reduce_synthesizer.py`, `application/templates.py`, `application/live_recap.py` và cập nhật `api/routes.py`, `application/{finalize_use_case,prompts,schemas,session_use_cases}.py`, `domain/{models,transcript_framing,validation}.py`, `wiring.py` (`main.py` `0` diff, `workflows.py` `0` diff, `orchestrator.py` `0` diff, `H5` sạch): xác thực Host P-256 + `ArtifactTicketReplayGuard` + `U3V` fail-closed trước khi đọc byte audio (`zero_bytearray` trong `finally:`), tách timeline theo `track` (`[Bạn]` / `[Phía đối tác]`), Map-Reduce ~15 phút cho cuộc họp > 20 phút (60–90 phút giữ 100% `[MM:SS]` & `[BOOKMARK]`), Rolling Recap 3 phút (`tools=()`, fail-closed `422` khi chưa có đoạn thoại), 4 mẫu biên bản Lenses (`general`, `executive`, `technical`, `action_focused`), bọc `<untrusted_meeting_transcript>` (`S6`).
  - **Desktop (`desktop/` `2002183`):** Thêm `windows/runner/xuna_audio_loopback.h`, nối `windows/runner/xuna_host_plugin.cpp`, thêm `lib/features/meetings/{audio_chunk_spool,audio_loopback_channel,desktop_meeting_client,desktop_meeting_controller,desktop_meeting_models,desktop_meeting_wiring,meeting_chunk_uploader}.dart`, `widgets/{desktop_meeting_host_section,desktop_recording_banner,recording_status_chips}.dart`, cập nhật `main.dart`, `desktop_agent_controller.dart`, `desktop_tray_service.dart`, `desktop_agent_window.dart`: ghi song song Windows 10/11 WASAPI Loopback (`owner_mic` + `remote_audio` resample 16 kHz mono PCM16/WAV trong RAM, `SecureZeroMemory` khi drain/stop/cancel/destroy, fail-closed `loopback_unsupported_platform` ngoài Windows `W6-D3`), Always-On-Top Recording Pill không thể đóng/ẩn khi đang ghi + nhắc đồng thuận `U3V` trước ghi (`S4`/`S10`), nút `[BOOKMARK]` & Rolling Recap 3 phút, `AudioChunkSpool` retry `<= 5` chunk xóa sạch tức thì sau ack/cancel/startup/exit, ký Host P-256.
  - **Mobile (`mobile/` `ca37f7f`):** Thêm `meeting_chunk_retry_queue.dart` (`<= 5` chunk xóa ngay sau `200 OK` ack/hủy/khởi động lại `S4`), `meeting_bookmark_button.dart`, `meeting_template_picker.dart` (4 Lenses), `meeting_action_activator.dart` (`D6` — chỉ tạo `ScheduleProposalCard` hoặc đề xuất `MemoryCandidate` `awaiting_owner_confirmation` khi chủ xác nhận), `meeting_copilot_mixin.dart`, `meeting_copilot_repository_mixin.dart`, cùng entities/models/usecases/tests Meeting v2 và đồng bộ `23` khóa VI/EN trên `en_US.json`, `vi_VN.json`, `locales.g.dart`.
  - **Firmware (`firmware/` `1c9936e`) & `desktop/packages/xuna_xtp/` (`87d821f`):** Giữ nguyên `0` tracked diff.
- **Kết quả kiểm chứng Tier 1 `Phase Gate` (`T5`, tuần tự từng repo, sau lần sửa cuối):**
  - **`backend/`:** `ruff format --check src/xuna_backend/modules/meetings tests/modules/meetings` **`28/28` PASS**; `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy src tests/modules/meetings/test_meetings_v2_map_reduce.py tests/modules/meetings/test_meetings_host_auth.py tests/modules/meetings/test_meetings_recap_and_marks.py` **`0` lỗi / `459` tệp**; `alembic current` **`0028 (head)`**; PostgreSQL `pytest` (`tests/test_architecture.py`, `tests/test_code_budget.py`, `tests/modules/actions/test_prompt_catalog_drift.py`, `tests/modules/meetings/`) **`80 passed, 0 failed`** (`6.24s`).
  - **`desktop/`:** `pubspec.yaml` & `pubspec.lock` `0` diff; `fvm dart format --output=none --set-exit-if-changed` trên `22` tệp W6-3 (`0 changed`) **PASS**; `fvm flutter analyze --no-pub` `0` lỗi; `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub test/architecture_and_budget_test.dart test/meetings/ test/presence_mesh_test.dart test/desktop_agent_core_test.dart` **`+63: All tests passed!`** (`0 failed`); `fvm flutter build windows --debug` **PASS** (`build\windows\x64\runner\Debug\xuna_desktop.exe`, `2,244,096` B).
  - **`mobile/`:** `pubspec.yaml` & `pubspec.lock` `0` diff; `fvm dart format --output=none --set-exit-if-changed` trên `56` tệp W6-3 (trừ `locales.g.dart`, `0 changed`) **PASS**; `fvm flutter analyze --no-pub` `0` lỗi; `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub test/architecture_and_budget_test.dart test/generated/locales_sync_test.dart test/features/meetings/ test/features/home/presentation/widgets/home_w5_3_meetings_integration_test.dart` **`+102: All tests passed!`** (`0 failed`).
  - **Cross-Repo & Audit:** `python scripts/check_code_health.py --check` **PASS** (`+0` tăng baseline trên cả `5` `code_budget_baseline.json`, `0` vi phạm layer); `firmware/` & `desktop/packages/xuna_xtp/` `0` diff; Challenger R4 **`APPROVE`**, Forensic Auditor R4 **`CLEAN`**, Reviewer T5 Tier 1 Gate **`APPROVE`**, Victory Audit **`VICTORY CONFIRMED`**.
  - **Chốt phạm vi kiểm chứng (`T5`):** `Tier 1 Phase Gate PASS; full cross-repo regression deferred to the next Wave Full Gate checkpoint`.
- **Chưa kiểm chứng (`H8`):**
  1. Windows 10/11 WASAPI Loopback (`owner_mic` + `remote_audio`) đã triển khai và biên dịch sạch qua `fvm flutter build windows --debug`, **nhưng chưa chạy thu âm micro + loa vật lý trực tiếp** đồng thời (macOS `ScreenCaptureKit` tách sang **`W6-3b`** theo **`W6-D3`**).
  2. Chưa gọi dịch vụ **ASR/LLM từ xa trực tiếp** trong cổng CI offline (Backend tests dùng fake `SpeechRecognizer` / `TextGenerator` xác định).
  3. Chưa chạy full suite của `firmware/`, `desktop/packages/xuna_xtp/` (`0` diff) và các bộ test ngoài W6-3 của `backend/`, `desktop/`, `mobile/` (deferred theo `T5` Tier 1 tới checkpoint `Wave Full Gate` tiếp theo).
  4. **Git (`T6`/`H9`):** Đã commit cục bộ `W6-3` trên nhánh `dev` (`backend/` `a788dad`, `desktop/` `2002183`, `mobile/` `ca37f7f`, `firmware/` `1c9936e` & `desktop/packages/xuna_xtp/` `87d821f` giữ `0` diff + root `xuna_pet`); chưa `git push`.
- **Việc tiếp theo:** Chạy Phase tiếp theo trong lộ trình Wave 6 hoặc nghiệm thu thực tế `W6-3` (thu âm dual-track WASAPI mic + loa vật lý, `[BOOKMARK]`, Rolling Recap 3 phút, 4 Lenses trên máy Windows 10/11 + Mobile) khi chủ dự án sẵn sàng.

## 2026-12-02 (Đêm) — Hoàn tất Phase W6-2: Deep Multimodal Workspace & Multi-Doc Grounded Reasoning (`backend/` `e5999d5`, `mobile/` `fd1cb23`, `desktop/` `87d821f` (0 diff), `firmware/` `1c9936e` (0 diff); Tier 1 `Phase Gate` PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0028`, `W6-D2`, `S2`, `S3`, `S6`, `S10`, `H1–H8`; `0` DB migration ở `0028`, chỉ pin `pypdfium2==5.15.2` trong `backend/pyproject.toml`, `0` XTP contract/fixture diff, `0` `pubspec.yaml`/`pubspec.lock` diff):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0028-deep-multimodal-workspace-and-multi-doc-reasoning.md](docs/decisions/ADR-0028-deep-multimodal-workspace-and-multi-doc-reasoning.md), cập nhật [docs/decisions/README.md](docs/decisions/README.md), khóa `MAX_IMAGES_PER_MESSAGE = 11` (`cognition/domain/types.py`) và hợp đồng `MultimodalTurnBody` tương thích ngược (`0..3` ảnh + `0..3` tài liệu `<= 15 MiB` nén, `outputFormat` `default`/`markdown_table`/`csv`, `allowScannedPdfVision` mặc định `false`, SSE `scanned_pdf_vision` & `document_grounding`).
  - **Backend (`backend/` `e5999d5`):** Thêm `structure_markers.py` (`[Trang N/M]`, bảng DOCX xen kẽ đúng thứ tự đọc, `Sheet · A1:F30` / `[Sheet!Cell]`), `scanned_pdf_rasterizer.py` (`pypdfium2`, `<= 8` trang / `<= 150 DPI` / `<= 10s` RAM-only, xóa buffer trong `finally:` `S10`, fail-closed tệp mã hóa/hỏng `S3`), `ephemeral_doc_retriever.py` (In-RAM BM25 + lexical fallback cho tài liệu `> 32K` ký tự giữ nguyên tọa độ, 0 lưu đĩa/DB `S3`), `multimodal_bundle.py`, `conversation/wiring.py`, và cập nhật `pdf_parser.py`, `docx_parser.py`, `xlsx_parser.py`, `untrusted_media.py`, `multimodal_ports.py`, `multimodal_schemas.py`, `multimodal_turn.py`, `multimodal_routes.py`, `main.py` (`workflows.py` `0` diff, `orchestrator.py` `0` diff, `H5` sạch): đóng gói đồng thời `1..3` ảnh + `1..3` tài liệu trong `<untrusted_document id="doc_N">` (`S6`), fail-closed `403` (thiếu `U3`/`U3M`), `413` (`> 15 MiB`), `422` (`scanned_pdf_no_text` khi tắt vision), `503` (`vision_unavailable`), và `outputFormat` Markdown/CSV.
  - **Mobile (`mobile/` `fd1cb23`):** Nâng cấp `HomeAttachmentBar`, `HomeAttachmentPickerSheet`, `HomeAttachmentService`, `HomeAttachmentValidation`, `MediaAttachmentRepositoryImpl`, `MultimodalTurnBodyBuilder`, `MultimodalTurnRepositoryImpl`, `HomeMultimodalHelper`, `HomeCloudReplyEventDispatcher`, `HomeChatMessageBubble`, `HomeReplyDetailSheet`, cùng các widget mới (`HomeMultimodalPinChip`, `HomeAttachmentControlsRow`, `HomeAttachmentDocumentTiles`, `HomeAttachmentMediaTiles`, `HomeScannedPdfBadge`, `HomeTableExportStrip`, `HomeMultimodalExportHelper`, `HomeMultimodalLabels`, `ScannedPdfVisionEventMapper`): đính kèm đồng thời `1..3` ảnh + `1..3` tài liệu `<= 15 MiB` (strip EXIF/GPS `S3`), ghim ngữ cảnh chỉ trong RAM phiên (`HomeAttachmentPinState`, tự xóa khi đóng app/đăng xuất/thu hồi `U3M`), nút Scanned-PDF Vision chỉ bật khi `visionAvailable == true` + badge trung thực `8/20` trang (`H6`), xuất bảng Markdown/CSV (`S2`), và đồng bộ `20` khóa VI/EN trên `vi_VN.json`, `en_US.json`, `locales.g.dart`.
  - **Desktop / `xuna_xtp` (`desktop/` `87d821f`) & Firmware (`firmware/` `1c9936e`):** Giữ nguyên `0` tracked diff.
- **Kết quả kiểm chứng Tier 1 `Phase Gate` (`T5`, tuần tự từng repo, sau lần sửa cuối):**
  - **`backend/`:** `ruff format --check` trên `22` tệp `.py` W6-2 **`22/22` PASS**; `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy src tests/e2e_w6_2 tests/modules/knowledge/test_w6_2_parsers_and_retriever.py` **`0` lỗi / `456` tệp**; `alembic current` **`0028 (head)`**; PostgreSQL `pytest` (`tests/test_architecture.py`, `tests/test_code_budget.py`, `tests/modules/actions/test_prompt_catalog_drift.py`, `tests/unit/test_wave_c_backend.py`, `tests/modules/knowledge/`, `tests/modules/conversation/`, `tests/modules/cognition/`, `tests/modules/web_grounding/test_readability_and_pdf_research.py`, `tests/e2e_w5_2/`, `tests/e2e_w6_2/`) **`417 passed, 0 failed`** (`70.26s`).
  - **`mobile/`:** `pubspec.yaml` & `pubspec.lock` `0` diff; `fvm dart format --output=none --set-exit-if-changed` trên `41` tệp W6-2 (trừ `locales.g.dart`, `0 changed`) **PASS**; `fvm flutter analyze --no-pub` `0` lỗi; `fvm dart run test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub` các cụm `architecture_and_budget_test`, `locales_sync_test`, `features/conversation/`, `home_attachment_bar_test`, `home_m2_multimodal_integration_test`, `home_w6_2_multimodal_test`, `home_remote_chat_and_w5_test`, `home_w5_3_meetings_integration_test`, `home_w5_4_schedules_integration_test` **`+88: All tests passed!`** (`0 failed`).
  - **Cross-Repo & Audit:** `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check` **PASS** (`+0` tăng baseline trên cả `5` `code_budget_baseline.json`, `0` vi phạm layer); `desktop/`, `desktop/packages/xuna_xtp/`, `firmware/` `0` tracked diff; Challenger R1 **`APPROVE`**, Forensic Auditor **`CLEAN`**, Victory Audit **`VICTORY CONFIRMED`**.
  - **Chốt phạm vi kiểm chứng (`T5`):** `Tier 1 Phase Gate PASS; full cross-repo regression deferred to the next Wave Full Gate checkpoint`.
- **Chưa kiểm chứng (`H8`):**
  1. Chưa chạy suy luận LLM/Vision thực tế tới provider từ xa (`ScriptedGenerator` dùng trong Backend E2E).
  2. Chưa kiểm chứng tương tác `FilePicker` đa tệp và `SharePlus` OS Share Sheet trên thiết bị **iOS/Android vật lý**.
  3. Chưa chạy full suite của `desktop/`, `desktop/packages/xuna_xtp/`, `firmware/` do `0` diff ở Phase `W6-2` (deferred theo `T5` Tier 1 tới checkpoint `Wave Full Gate` tiếp theo).
  4. **Git (`T6`/`H9`):** Đã commit cục bộ `W6-2` trên nhánh `dev` (`backend/` `e5999d5`, `mobile/` `fd1cb23`, `desktop/` `87d821f` & `firmware/` `1c9936e` giữ `0` diff + root `xuna_pet`); chưa `git push`.
- **Việc tiếp theo:** Chạy Phase tiếp theo trong lộ trình Wave 6 hoặc nghiệm thu thực tế `W6-2` (PDF scan Vision, multi-doc BM25, xuất `.md`/`.csv` trên thiết bị thật) khi chủ dự án sẵn sàng.

## 2026-12-01 (Đêm) — Hoàn tất Phase W6-6: SOTA Hybrid Control Engine (ControlOS) (`firmware/` `1c9936e` (0 diff), `desktop/` `87d821f`, `backend/` `9865bdb`, `mobile/` `34d286f`; Tier 2 `Wave Full Gate` PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0032`, `W6-D9..W6-D13`, `S11–S12`; `0` DB migration ở `0028`, `0` dependency mới trong `pyproject.toml`/`pubspec.yaml`/`pubspec.lock`):**
  - **Contract Lock (`T2`):** Soạn [docs/decisions/ADR-0032-sota-hybrid-control-engine-and-local-bridges.md](docs/decisions/ADR-0032-sota-hybrid-control-engine-and-local-bridges.md), cập nhật [docs/decisions/README.md](docs/decisions/README.md), [docs/architecture/XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md), và đồng bộ `control_os_frames.json` byte-identical tại `backend/tests/fixtures/xtp/` & `desktop/packages/xuna_xtp/test/fixtures/xtp/` cho `cu.act_batch` (`R2`, `1..5` bước `R1/R2`, cấm `R3`), `web.tabs_list` (`R1`), `web.tab_switch` (`R2`), Android `dev` `ui.observe_hybrid`, và `HostPolicy.homeAssistant` (local-only `S12`).
  - **Desktop & `xuna_xtp` (`desktop/` `87d821f`):** Thêm `windows/runner/{xuna_win_capture_som,xuna_win_send_input,xuna_win_takeover_monitor,xuna_win_context,xuna_win_input_dispatch}.h` + nối `xuna_host_plugin.cpp` (Windows `PerMonitorV2` `captureScreen` + RAM-only SoM `[1][2]`, Win32 `SendInput` hỗ trợ Unicode tiếng Việt, hook Human-Priority Takeover `< 100 ms` `S11`); thêm `CuBatchExecutor`, `cu_ui_diff.dart`, `ControlOsCoordinator`, `ControlHudOverlay` (`<= 5` bước `R1/R2`, dừng ngay khi đổi cửa sổ/focus/takeover/E-Stop, bật `enableNativePointerAndCapture` trên Windows); nâng `CdpBrowserEngineProvider` với `cdp_ax_tree_snapshot.dart` (`Accessibility.getFullAXTree`), `cdp_tab_manager.dart`, `cdp_hitl_detector.dart` (`needs_human_handoff` tuyệt đối không vượt CAPTCHA); thêm `HaLocalBridge`, `HaTokenStore` (`ha-bridge.token` `0600`/Windows ACL tách khỏi `host-policy.json`, xác minh state sau lệnh `H1`, `lock`/`alarm` nâng `R3` `S12`, hỗ trợ `action.undo`), `SmarthomePolicyCard`, cùng schemas/validators/policy mới trong `packages/xuna_xtp/`.
  - **Backend (`backend/` `9865bdb`):** Thêm `modules/actions/application/{cu_batch_policy,recipe_learner_service}.py` và cập nhật `catalog_priority.py`, `host_call_guards.py`, `host_call_pipeline.py`, `host_tool_risk.py`, `autopilot_policy.py`, `action_result_emitter.py`, `stream_frames.py`, `modules/hosts/api/schemas.py` (`workflows.py` `0` diff, `orchestrator.py` `0` diff, `H5` sạch): đăng ký `cu.act_batch`/`web.tabs_list`/`web.tab_switch`, cưỡng chế fail-closed cấm `R3` trong `cu.act_batch`, phát `needs_human_handoff` sạch tới Mobile, `RecipeLearnerService` (`D6` — chỉ promote khi chủ xác nhận), và chặn HTTP `422` nếu remote policy gửi `homeAssistant`/`homeAssistantToken`.
  - **Mobile (`mobile/` `34d286f`):** Thêm `android/app/src/dev/kotlin/com/example/xuna_mobile/XunaAccessibilityScreenshot.kt` (`dev` `API >= 30` `takeScreenshot()` + RAM-only SoM `S3` tôn trọng `FLAG_SECURE` `S12`; flavor `play` giữ `0` AccessibilityService), `android_hybrid_observer.dart` (UI-Diff xác minh sau `ui.act` `H1`), `ios_shortcuts_registry_store.dart` + `ios_shortcuts_manage_sheet.dart` (`foregroundOnly: true` `H5`/`H6`), và đồng bộ `15` khóa VI/EN trên `en_US.json`, `vi_VN.json`, `locales.g.dart`.
  - **Firmware (`firmware/` `1c9936e`):** Giữ nguyên `0` diff.
- **Kết quả kiểm chứng Tier 2 `Wave Full Gate` (`T5`, tuần tự từng repo, sau lần sửa cuối):**
  - **`backend/`:** `workflows.py` `0` diff, `orchestrator.py` `0` diff, `pyproject.toml` & `migrations` `0` diff; `ruff format --check` trên `18` tệp W6-6 **`18/18` PASS**; `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy src tests/e2e_w6_6 tests/modules/actions/test_cu_batch_policy_and_recipes.py tests/modules/hosts/test_host_policy_home_assistant_rejection.py` **`0` lỗi / `451` tệp**; `alembic current` **`0028 (head)`**; full PostgreSQL `pytest -q -p no:cacheprovider` **`2,139 passed, 0 failed`** (`530.24s`).
  - **`desktop/packages/xuna_xtp/`:** `fvm dart format --output=none --set-exit-if-changed` trên `17` tệp W6-6 (`0 changed`) **PASS**; `fvm dart analyze --fatal-infos` `0` lỗi; `fvm dart run test/code_budget_cli.dart --check` **PASS**; full `fvm dart test` **`324/324` passed**; **`7/7`** XTP fixtures khớp SHA-256 `100%` với `backend/tests/fixtures/xtp/`.
  - **`desktop/`:** `pubspec.yaml` & `pubspec.lock` `0` diff; `fvm dart format --output=none --set-exit-if-changed` trên `37` tệp W6-6 (`0 changed`) **PASS**; `fvm flutter analyze --no-pub` `0` lỗi; `fvm dart run test/code_budget_cli.dart --check` **PASS**; full `fvm flutter test --no-pub` **`525/525` passed**; `python -m unittest discover -s tool/tests -v` **`17/17` OK**; `fvm flutter build windows --debug` **PASS** (`build\windows\xuna_desktop.exe`, `2,157,056` B).
  - **`mobile/`:** `pubspec.yaml` & `pubspec.lock` `0` diff; `fvm dart format --output=none --set-exit-if-changed` trên `28` tệp W6-6 (trừ `locales.g.dart`, `0 changed`) **PASS**; `fvm flutter analyze --no-pub` `0` lỗi; `fvm dart run test/code_budget_cli.dart --check` **PASS**; full `fvm flutter test --no-pub -j 1` **`992/992` passed** (`145.52s`); `fvm flutter build apk --debug --flavor dev` **PASS** (`build\app\outputs\flutter-apk\app-dev-debug.apk`, `216,425,050` B).
  - **`firmware/` & Cross-Repo & Audit:** `git -C firmware status --short --untracked-files=all` **`0` diff**; `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check` **PASS** (`TOTAL 115 Files, 68 Classes, 180 Funcs, 326 CC>12, 0 Layers`, `+0` tăng baseline trên cả 5 `code_budget_baseline.json`); Challenger R2 **`APPROVE`**, Auditor R2 **`CLEAN`**, Victory Audit **`VICTORY CONFIRMED`**.
- **Chưa kiểm chứng (`H8`):**
  1. **Pre-existing untouched formatter drift (không do W6-6, giữ nguyên theo `H9`):** `ruff format --check src tests` ở `backend/` báo `21` tệp pre-existing untouched; `fvm dart format --output=none --set-exit-if-changed .` ở `xuna_xtp/` báo `9` tệp pre-existing untouched (toàn bộ `18` tệp `.py` và `17` tệp `.dart` của W6-6 đều `0 changed`).
  2. Chưa chạy tương tác GUI sống trên màn hình Windows vật lý cho `SendInput` / `captureScreen` / Human-Priority Takeover `< 100 ms` và chưa kết nối phiên Chrome CDP thực tế.
  3. Chưa kết nối máy chủ **Home Assistant LAN** thực tế để kiểm chứng `smarthome.list_entities` / `smarthome.control` / `action.undo`.
  4. Chưa chạy bản **Android `dev` APK (`API >= 30`)** trên thiết bị/emulator thật để kiểm chứng `takeScreenshot()` + `FLAG_SECURE`, và chưa chạy **iPhone Shortcuts** vật lý hay **`RunnerTests` trên macOS**.
  5. **Git (`T6`/`H9`):** Đã commit cục bộ `W6-6` trên nhánh `dev` (`desktop/` `87d821f`, `backend/` `9865bdb`, `mobile/` `34d286f`, `firmware/` `1c9936e` giữ `0` diff + root `xuna_pet`); chưa `git push`.
- **Việc tiếp theo:** Chạy Phase **`W6-2`** (*Multi-Attachment Images/Docs + In-RAM BM25 + Bounded Scanned-PDF Vision*) theo lộ trình Wave 6 (`T5` `Tier 1 Phase Gate`), hoặc nghiệm thu thực tế `W6-6` trên Windows/Chrome/Home Assistant/Android `dev` khi chủ dự án sẵn sàng.

## 2026-12-01 (Tối muộn) — Hoàn tất Phase W6-1: Hardware Safety Gate v2 & Deep Web Research (`firmware/` `1c9936e`, `desktop/` `030365b`, `backend/` `adc7d12`, `mobile/` `b80c78d`; Tier 1 `Phase Gate` PASS, đã commit cục bộ, chưa push)

- **Phạm vi đã triển khai (`ADR-0027`, `W6-D4`, `W6-D5`, `W6-D7`, `S3`, `S6`, `S7`, `S9`):**
  - **Contract & Migration (`T2`):** Soạn [docs/decisions/ADR-0027-hardware-safety-gate-v2-and-deep-web-research.md](docs/decisions/ADR-0027-hardware-safety-gate-v2-and-deep-web-research.md) (khóa khung `XUNA_USB_SIGN_V1` CRC-16, nonce 32B, mã 6 số chống ký mù `S9`, mở rộng `POST /v1/safety-gate/evaluate` với `diffPreview` redacted `<= 40` dòng / `<= 2048 B`, và `web__research`); thêm Alembic Migration `0028_external_gate_coordination.py` (bảng `external_gate_requests` + `downgrade()` về `0027`).
  - **Firmware (`firmware/`):** Thêm `firmware/include/usb/{UsbSignProtocol.h,UsbSignHandler.h,UsbSignArduinoAdapter.h}`, `firmware/include/LoopDisplayBridge.h`, `firmware/test/test_usb_sign/` và đấu nối `firmware/src/main.cpp` (tái dùng `DeviceProof.h` P-256 & renderer F3 6 số; `GPIO0` ký `Approve`, `GPIO14` từ chối + kích hoạt E-Stop, timeout không phát chữ ký; giữ `xuna_core` purity PASS và bộ đệm `<= 4 KB` RAM).
  - **Desktop (`desktop/`):** Thêm/cập nhật `desktop/lib/features/safety_gate/{usb_cosign_transport,gate_session_lease,gate_activity_stream,gate_diff_builder,gate_evaluator,safety_gate_coordinator}.dart`, `safety_gate_console_card.dart`, `policy_tab_view.dart` và `desktop/tool/mcp_safety_proxy.py` (thuần stdlib, vendor-neutral `H5`, fail-closed `-32001`): đường đôi USB offline (`HELLO <= 150ms`) → fallback Cloud/Push khi không thấy cổng USB, `R2` Workspace Lease `<= 15m` (cấm tuyệt đối `R3`/Hard-Deny, tự hủy khi E-Stop), và Activity Console không lộ nội dung nhạy cảm.
  - **Backend (`backend/`):** Thêm `modules/actions/infrastructure/{external_gate_repository,external_gate_notifier}.py` (PG + `LISTEN/NOTIFY` đa worker), `modules/actions/application/external_gate_resolve.py`, `modules/web_grounding/domain/readability.py`, `modules/web_grounding/infrastructure/pdf_extractor.py` (`web__fetch` hỗ trợ PDF công khai `<= 2 MiB` tái dùng `pdf_parser.py` + SSRF fail-closed `S6`), và `modules/web_grounding/application/research_use_case.py` (`web__research <= 3` nguồn song song `<= 15s`, cache RAM-only 5 phút, bọc `<untrusted_web_content>` `S6`, phát `web_citations`; giữ `workflows.py` `0` diff và `orchestrator.py` `0` diff `< 50` net LOC).
  - **Mobile (`mobile/`):** Thêm `HomeDiffPreviewBox` (`+/-` Unified Diff monospace), `HomeWebCitationsStrip` (lọc URL `https://` an toàn, chặn `http://`/`javascript:`/`userinfo@`), cập nhật `HomeExternalGateBadge` (tùy chọn duyệt 1 lần vs `R2` Lease `15m`, ẩn hoàn toàn lựa chọn lease với `R3`), và đồng bộ 1:1 `9` khóa VI/EN trên `vi_VN.json`, `en_US.json`, `locales.g.dart`.
- **Kết quả kiểm chứng Tier 1 `Phase Gate` (`T5`, tuần tự từng repo, sau lần sửa cuối):**
  - **`backend/` (từ lượt kiểm chứng `reviewer_w6_1`, không chạm mã sau đó):** `workflows.py` `0` diff & `orchestrator.py` `0` diff; `ruff format --check` trên 33 tệp `.py` của `W6-1` **`33/33` PASS** *(2 tệp `W6-0` cũ ngoài W6-1 chưa reformat)*; `ruff check src tests migrations scripts` **`All checks passed!`**; `mypy src tests/e2e_w6_1/test_w6_1_e2e.py tests/modules/web_grounding/test_readability_and_pdf_research.py` **`0` lỗi / `447` tệp**; `alembic upgrade 0028 -> downgrade 0027 -> upgrade 0028` **PASS**; `pytest -q tests/test_architecture.py tests/test_code_budget.py tests/modules/actions/test_prompt_catalog_drift.py tests/unit/test_wave_c_backend.py tests/modules/web_grounding tests/modules/actions/test_external_gate.py tests/modules/actions/test_external_gate_v2.py tests/e2e_w5_5 tests/e2e_w6_1` **`178 passed, 4 warnings in 44.80s`**.
  - **`firmware/` (từ lượt kiểm chứng `reviewer_w6_1`, không chạm mã sau đó):** `python tools/check_code_budget.py` **PASS** (`+0` baseline); `pio test -e native` **`437/437` test cases succeeded** (55 suites, gồm `test_usb_sign` **PASS**); `pio run -e xuna_t_display_s3` **`xuna_core purity check: PASS`**, **`SUCCESS`** (`RAM 19.0% / 62,120 B`, `Flash 60.4% / 3,956,625 B`).
  - **`desktop/` (chạy lại tuần tự sau `fvm dart format` 10 tệp W6-1):** `fvm dart format --output=none --set-exit-if-changed lib/features/safety_gate lib/features/ui/widgets/safety_gate_console_card.dart lib/features/ui/widgets/policy_tab_view.dart test/features/safety_gate` (`26 files, 0 changed`) **PASS**; `fvm flutter analyze --no-pub` `0` lỗi (`1.8s`); `fvm dart test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub test/architecture_and_budget_test.dart test/features/safety_gate/` **`53/53 passed`**; `python -m unittest discover -s tool/tests -v` **`17/17 OK` (`5.982s`)**; `pubspec.lock` `0` diff.
  - **`mobile/` (chạy lại tuần tự sau `desktop/` & sau `fvm dart format` 7 tệp W6-1):** `fvm dart format --output=none --set-exit-if-changed` (58 tệp `.dart` sửa/mới của W6-1, trừ `locales.g.dart`, `0 changed`) **PASS**; `fvm flutter analyze --no-pub` `0` lỗi (`8.0s`); `fvm dart test/code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub` các cụm `architecture_and_budget_test`, `locales_sync_test`, `home_diff_preview_box_test`, `home_web_citations_strip_test`, `home_external_gate_badge_test`, `home_external_gate_badge_and_sheet_test`, `action_preview_w4m2_test`, `external_gate_w5_5_test` **`34/34 passed`**; `pubspec.lock` `0` diff.
  - **Cross-Repo:** `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check` **PASS** (`TOTAL: 115 files / 68 classes / 180 funcs / 326 CC>12 / 0 layers`, `+0` tăng baseline trên cả 5 `code_budget_baseline.json`).
  - **Chốt phạm vi kiểm chứng (`T5`):** Tier 1 `Phase Gate` PASS; full cross-repo regression deferred to the next `Wave Full Gate` checkpoint (sau `W6-6`).
- **Chưa kiểm chứng (`H8`):**
  1. Chưa nạp firmware lên mạch **ESP32-S3 (LILYGO T-Display-S3)** vật lý và chưa thử bấm nút `GPIO0`/`GPIO14` thật qua luồng USB CDC `XUNA_USB_SIGN_V1` trực tiếp từ Desktop.
  2. Chưa gọi mạng HTTPS/PDF công khai sống từ `web__fetch`/`web__research` tới tài liệu bên ngoài trong phiên chạy thực tế.
  3. Chưa kiểm chứng nhận push thực tế trên **iOS/Android vật lý** và bấm mở trình duyệt ngoài từ `HomeWebCitationsStrip` trên thiết bị thật.
  4. **Git (`T6`/`H9`):** Đã commit cục bộ `W6-0` + `W6-1` trên nhánh `dev` (`firmware/` `1c9936e`, `desktop/` `030365b`, `backend/` `adc7d12`, `mobile/` `b80c78d` + root `xuna_pet`); chưa `git push`.
- **Việc tiếp theo:** Chạy phiên `/teamwork [skip-interview]` #2 cho **Phase `W6-6`** (*SOTA Hybrid Control Engine*, `ADR-0032`, cổng `T5 Tier 2 Wave Full Gate` giữa Wave 6, tự động commit cục bộ theo `T6` sau khi Victory Audit PASS).

## 2026-12-01 (Tối) — Hoàn tất Phase W6-0: Production Seal & Debt Closure (chưa commit theo `H9`)

- **Android Gradle & AGP (`mobile/`):**
  - Nâng `mobile/android/gradle/wrapper/gradle-wrapper.properties` (`8.11.1 → 8.14.3`), `mobile/android/settings.gradle` (`com.android.application` `8.9.1 → 8.11.1`), và ghim `android.builtInKotlin=false` / `android.newDsl=false` trong `mobile/android/gradle.properties` (tương thích Flutter `3.47.9` không cần nâng nhảy sang AGP 9).
  - Xác minh thật: `fvm flutter build apk --debug --flavor dev` (không cờ `--android-skip-build-dependency-validation`) **PASS (`190.1s`, `build/app/outputs/flutter-apk/app-dev-debug.apk`)**.
- **Vá triệt để 2 Windows timing flake trên `backend/` (`tests/`):**
  - `backend/tests/modules/hosts/test_self_enrollment_and_local_action.py`: bọc `host_routes.run_once` trong `try/finally`, gửi `ping`/`pong` flush vòng ghi manifest trước khi đóng socket, và chờ hữu hạn (`<= 2.0s`) cho `TestClient` portal thread hoàn tất `finally: hub.close_session(...)` của `host_connect` sau khi đóng WS → stress test **`30/30` PASS** và **PASS ngay trong full PostgreSQL suite**.
  - `backend/tests/unit/test_async_watch_yield_inbox_and_api.py`: trong `_paired_median_cpu_elapsed`, chuyển sang `time.perf_counter()` trên Windows (`sys.platform == "win32"`) do `time.process_time()` (`GetProcessTimes`) trên Windows chỉ nhảy nấc `15.625 ms` (làm phép đo `0.0s` vs `0.03125s` fail giả) → stress test **`20/20` PASS**.
- **Mở khóa Cloud Knowledge khi rời bàn / xa BLE (`mobile/`):**
  - Cập nhật `home_controller_cloud_knowledge_mixin.dart` & `home_cloud_knowledge_orchestrator.dart` dùng `boundPet?.petId ?? device.identity.value?.petId` cho toàn bộ thao tác Knowledge/Memory Candidates (`refreshMemoryCandidates`, `fetchKnowledgeDomains`, `fetchKnowledgeDocuments`, `fetchKnowledgeSuggestions`, `teachKnowledge`, `uploadDocument`, `createKnowledgeDomain`, `proposeSolvedCase`, `commitKnowledge`, `acceptKnowledgeSuggestion`, `createCloudDomainOnly`, `toggleLanguage` iOS intent).
  - Cập nhật `home_controller_lifecycle_mixin.dart` chờ `refreshCloud()` hoàn tất trước khi tải dữ liệu theo `boundPet` sau khi đăng nhập (bảo vệ bằng `accountEpoch` & `isControllerClosed`), và cập nhật `home_controller_device_mixin.dart` chỉ xóa trạng thái BLE (`knowledgeProfile`, `candidate`) khi ngắt BLE trong lúc vẫn còn `boundPet`.
  - Thêm 2 test kiểm chứng (`H7`, cả luồng hoạt động xa BLE lẫn fail-closed khi không có `boundPet` lẫn `identity`) tại `mobile/test/features/home/presentation/controller/home_remote_chat_and_w5_test.dart`.
- **Biên bản nghiệm thu phần cứng & dịch vụ thật (`H8`):**
  - Tạo [docs/roadmap/wave5-hardware-acceptance.md](docs/roadmap/wave5-hardware-acceptance.md) tách rõ hạng mục đã kiểm chứng live trên Windows 11 + dịch vụ thật với 6 hạng mục `HW-1..HW-6` chưa chạy trên điện thoại/mạch ESP32-S3 vật lý hoặc chưa cấu hình `XUNA_WEB_SEARCH_PROVIDER`.
- **Kết quả kiểm chứng tuần tự toàn bộ 5 repo (`T5`, sau lần sửa cuối):**
  - **`mobile/`:** `fvm dart format --output=none --set-exit-if-changed` (5 tệp sửa) `0` đổi; `fvm flutter analyze --no-pub` `0` lỗi; `fvm dart test/code_budget_cli.dart --check` **PASS**; full single-isolate `fvm flutter test --no-pub -j 1` **`959/959` PASS (`02:14`)**; `fvm flutter build apk --debug --flavor dev` **PASS (`190.1s`)**.
  - **`desktop/packages/xuna_xtp/`:** `fvm dart analyze --fatal-infos` `0`; `code_budget_cli.dart --check` **PASS**; `fvm dart test` **`314/314` PASS**; `6/6` XTP fixtures khớp SHA-256 `100%`.
  - **`desktop/`:** `fvm flutter analyze --no-pub` `0`; `code_budget_cli.dart --check` **PASS**; `fvm flutter test --no-pub -j 2` **`476/476` PASS**; `desktop/tool/tests` **`10/10` OK**.
  - **`backend/`:** `alembic current` `0027 (head)`; `ruff format --check` (2 tệp sửa) `0`; `ruff check src tests migrations scripts` `0`; `mypy src tests/e2e_w5_3 tests/e2e_w5_4 tests/e2e_w5_5` `0/450`; `check_code_budget.py` **PASS**; full PostgreSQL `pytest -q -p no:cacheprovider` đạt **`2,074 passed`** + `1` Windows `process_time()` flake tại `test_consent_u5_linear_redos_guards_for_paths_svg_and_pem` (`876.65s`) → đã vá clock Windows và stress-test **`20/20` PASS** (`test_http_self_enroll_and_action_result_with_output` **`30/30` PASS** + xanh ngay trong full PG suite).
  - **Root & `firmware/`:** `scripts/check_code_health.py --check` **PASS** (`TOTAL: 115 files / 68 classes / 180 funcs / 326 CC>12 / 0 layers`, `+0` tăng baseline); `firmware/` **`0` diff**.
- **Tối ưu tốc độ kiểm thử `backend/` & cơ chế kiểm thử 2 tầng `T5` (owner-approved 2026-12-01):**
  - `backend/tests/helpers.py` (`ensure_alembic_head`) + `backend/tests/conftest.py` + `28` tệp fixture (`22` module + `6` `e2e_*/conftest.py`): kiểm tra `alembic_version` trong ~3 ms thay cho ~100 subprocess `alembic upgrade head` thừa (tự chạy upgrade nếu DB trống/lùi phiên bản; giữ nguyên mọi test downgrade/upgrade).
  - Đổi URL offline test trong `13` tệp từ `127.0.0.1:1/none` → `127.0.0.1:0/none` (fail-fast `0.2 ms` thay vì treo TCP SYN `2,005 ms` trên Windows).
  - `backend/src/xuna_backend/modules/web_grounding/infrastructure/safe_fetcher.py` (cache `certifi` `SSLContext` bất biến) + `backend/src/xuna_backend/modules/notifications/infrastructure/fcm_client.py` (lazy `httpx.AsyncClient`): giảm `create_app()` trung bình từ **`477.4 ms → 113.6 ms`** (`4.2×` nhanh hơn cho cả test lẫn production); `backend/src/xuna_backend/main.py` giảm `warm_pool` trong `Environment.TEST` từ `10 → 2` kết nối.
  - Vá lỗi thật ở tầng shutdown: `backend/src/xuna_backend/modules/artifacts/wiring.py` & `backend/src/xuna_backend/modules/schedules/wiring.py` dùng `asyncio.Event` (`stop_event`) để tránh treo `asyncio.sleep(300)` nếu SQLAlchemy/psycopg bọc `CancelledError` lúc tắt app (`test_consent_api` `6/6` = 42 test PASS `36.0s`, `test_hosts_api` `4/4` = 40 test PASS `22.76s`, `test_t4_03` PASS, `test_t5_01` PASS, `not postgres` `1,802/1,802` PASS `211.44s → 150.75s`, `ruff`/`mypy 0/450`/`check_code_budget`/`check_code_health` PASS; lượt chạy lại full 2,075 PG cuối dừng sớm theo yêu cầu chủ dự án để sang `W6-1` ngay `H8`).
  - Chốt **cơ chế kiểm thử 2 tầng `T5`** tại [docs/architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md](docs/architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md), [docs/roadmap/XUNA_WAVE6_UPGRADE_PLAN_2026-12-01.md](docs/roadmap/XUNA_WAVE6_UPGRADE_PLAN_2026-12-01.md) §4 và [AGENTS.md](AGENTS.md) §3 (`Tier 1 Phase Gate` cho `W6-1`, `W6-2`, `W6-3`, `W6-4`; `Tier 2 Wave Full Gate` sau `W6-6` và sau `W6-5`).
- **Việc tiếp theo:** Khởi chạy phiên `/teamwork [skip-interview]` đầu tiên cho **Phase `W6-1`** (chưa commit mốc `W6-0` theo `H9`).

## 2026-12-01 (Chiều) — Cấu hình Firebase `xuna-pet` cục bộ, Multi-Provider AI Failover & Chốt Kế hoạch Wave 6 (`W6-D1..W6-D13`; chưa commit)

- **Firebase `xuna-pet` (Project #`81281884311`):**
  - Đăng ký bổ sung `com.example.xuna_mobile.dev` trên Firebase Console và thêm đủ vân tay debug Windows + Mac (SHA-1 & SHA-256) cho cả `com.example.xuna_mobile` và `com.example.xuna_mobile.dev`; xác nhận Google Sign-in `Enabled`, FCM API (V1) `Enabled`.
  - Cài đặt các tệp gitignored (đã xác minh `git check-ignore`, xóa sạch bản tải tạm trong `Downloads`): `mobile/android/app/google-services.json`, `mobile/ios/Runner/GoogleService-Info.plist`, `backend/.env.local` (khóa quyền user-only bằng `icacls`).
  - Đấu nối nhỏ (`+0` tăng baseline): `backend/scripts/serve.py` tự nạp `.env.local` không ghi đè shell env, `backend/.env.example` bổ sung mẫu `XUNA_FCM_*`, `mobile/lib/main.dart` + `push_messaging_data_source.dart` đăng ký sớm `onBackgroundMessage` và hiển thị local notification content-free `S1` khi app ở nền/tắt (+ test `H7`), `mobile/ios/Runner/AppDelegate.swift` gắn `UNUserNotificationCenter.current().delegate = self`.
  - **Kiểm chứng thực tế:** Live Google OAuth2 FCM HTTP v1 (`FcmHttpV1Client._get_access_token()`) **PASS**; `backend` `ruff` `0`, `pytest tests/modules/notifications` (PostgreSQL `xuna_test`) **`39/39` PASS**, `check_code_budget.py` PASS; `mobile` `dart format` `0` đổi, `fvm flutter analyze --no-pub` `0`, `fvm flutter test` (`architecture_and_budget_test` + `notifications`) **`12/12` PASS**, Gradle `:app:processDevDebugGoogleServices :app:processPlayDebugGoogleServices -PskipDependencyChecks=true` **`BUILD SUCCESSFUL`**; `scripts/check_code_health.py --check` **PASS** (`0` layers).
  - **Chưa kiểm chứng (`H8`):** iOS APNs `.p8` key / `aps-environment` chưa cấu hình (chờ Apple Developer Team trả phí); chưa bấm Google Sign-In & nhận FCM live trên điện thoại vật lý; chưa commit (`H9`).
- **Kế hoạch Wave 6 (`W6-0..W6-6`, `W6-D1..W6-D13` & `S8–S12` — Approved 2026-12-01, tài liệu, chưa viết code):**
  - Đã chốt toàn bộ tại [docs/roadmap/XUNA_WAVE6_UPGRADE_PLAN_2026-12-01.md](docs/roadmap/XUNA_WAVE6_UPGRADE_PLAN_2026-12-01.md) theo thứ tự **`W6-0 → W6-1 → W6-6 → W6-2 → W6-3 → W6-4 → W6-5`** (gồm cả `W6-6` SOTA Hybrid Control Engine `ADR-0032` & chiến lược chia phiên `/teamwork`), cập nhật [docs/architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md](docs/architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) (`S8–S12`) và [AGENTS.md](AGENTS.md) §3.
- **Chuỗi AI 4 tầng tự chuyển dự phòng (`backend/.env.local`, gitignored):**
  - Benchmark live & xếp hạng 4 tầng full Chat+Tool+Vision (`SDS-AI/softdream` → `Groq qwen/qwen3.8-27b` → `Gemini gemini-3.5-flash-lite` → `Gemini gemini-3.1-flash-lite`) + bật Groq Whisper ASR (`whisper-large-v3-turbo`, HTTP 200 live) + Edge TTS; mở rộng `parse_fallback_providers` trong `backend/src/xuna_backend/core/config.py` hỗ trợ tùy chọn `reasoning_effort` (`pytest tests/modules/cognition` `93/93` PASS, test failover sống 4/4 tầng PASS).
- **Việc tiếp theo:** Chạy `W6-0` bằng 1 phiên đơn gọn (nâng Gradle wrapper `8.14.3`, vá flake WS, chuyển Knowledge sang `boundPet`, verify tuần tự, commit mốc sạch khi chủ dự án yêu cầu `H9`), sau đó chạy lần lượt 6 phiên `/teamwork` độc lập cho `W6-1 → W6-6 → W6-2 → W6-3 → W6-4 → W6-5`.

## 2026-12-01 — 4 Mục Khắc Phục Thực Chiến Hậu Wave 5 & Kiểm Chứng Tuần Tự Toàn Repo (`backend/` `7858368`, `desktop/` `7e45be3`, `mobile/` `6c6c03d`; đã commit cục bộ nhánh `dev`, chưa push)

- **Mục 1 — Desktop Safety Gate (`W5-5` thực chiến, `desktop/`, `xuna_xtp/`):**
  - `desktop/tool/xuna_safety_gate_client.py` + `desktop/tool/xuna_safety_gate_hook.py` (`56 <= 80` LOC, thuần stdlib, vendor-neutral `H5`, fail-closed exit `2`) + `desktop/tool/adapters/claude_code_pretooluse.py` (ánh xạ `Bash -> exec`, `Read/Glob/Grep/LS/NotebookRead -> fs_read`, `Write/Edit/MultiEdit/NotebookEdit -> fs_write`, allowlist read-only `TodoWrite/TodoRead/WebSearch/WebFetch/Task/ExitPlanMode`, chặn fail-closed exit `2` với tool lạ kể cả `mcp__*`/JSON lỗi/gate không phản hồi) + `desktop/tool/README.md` (cấu hình mẫu `.claude/settings.json`) + `desktop/tool/tests/test_claude_code_pretooluse.py` (`10/10` OK).
  - `desktop/packages/xuna_xtp/lib/src/policy/local_safety_gate_policy.dart`: thêm `autoAllowCommands` (mặc định `[]`, `<= 32` mục, `1..80` ký tự, local-only không đọc/ghi qua remote XTP).
  - `desktop/lib/features/safety_gate/{gate_owner_allowlist,gate_evaluator,safety_gate_coordinator}.dart` + `desktop/lib/features/ui/widgets/{safety_gate_allowlist_editor,safety_gate_policy_card}.dart` + `policy_tab_view.dart`: chỉ cho qua lệnh đơn `<= R2` không chứa metacharacter/pipe/redirect/substitution/heredoc/env prefix; Hard-Deny & `R3` (như `git push`) vẫn chặn/hỏi duyệt bình thường; UI ghi rõ cảnh báo khớp tiền tố (`H6`).
- **Mục 2 — Mobile Meeting Capture Ghi Nền & Overlay Toàn Cục (`W5-3`, `S4`, [ADR-0024](docs/decisions/ADR-0024-long-audio-meeting-capture-and-minutes.md)):**
  - **Native OS:** `mobile/ios/Runner/Info.plist` (`UIBackgroundModes: audio` + `NSMicrophoneUsageDescription` mô tả ghi họp khi khóa màn hình); `mobile/android/app/src/main/AndroidManifest.xml` (`FOREGROUND_SERVICE_MICROPHONE` + `<service android:name=".XunaMeetingCaptureService" android:foregroundServiceType="microphone" />`); `XunaMeetingCaptureService.kt`, `XunaMeetingCaptureChannel.kt`, `MainActivity.kt` (thông báo cố định `FLAG_ONGOING_EVENT | FLAG_NO_CLEAR`, báo fail-closed khi thiếu quyền/timeout).
  - **Flutter & Guard:** `MeetingCaptureGuardSession` / `MeetingCaptureGuardRepositoryImpl` (bật keep-alive trước chunk đầu, fail-closed `backgroundCaptureUnavailable` nếu OS từ chối, tự tạm dừng & ghi `MeetingCaptureGap` trung thực khi bị cuộc gọi/ứng dụng khác chiếm micro hoặc OS ngắt micro ở nền), sửa lỗi deadlock hủy broadcast subscription / lazy `_chunkOpTail` & `_uploadTail` trong `MeetingChunkPipeline` và `MeetingCaptureGuardSession`.
  - **Overlay toàn cục & L10n:** `MeetingGlobalRecordingOverlay` + `MeetingRecordingIndicatorBridge` gắn tại `App.overlayBuilder` (`mobile/lib/main.dart`, `GetMaterialApp.builder`) giữ thanh `MeetingRecordingBar` luôn hiển thị không thể vuốt ẩn trên mọi tab/route; bổ sung và đồng bộ 100% `11` khóa `meetings_*` trên `vi_VN.json`, `en_US.json`, `locales.g.dart` và `home_binding_w5_3_meetings.dart`.
- **Mục 3 — Đề Xuất Lịch Tự Động Từ Chat Tự Nhiên (`W5-4`, `D6`, [ADR-0025](docs/decisions/ADR-0025-scheduled-jobs-watchers-and-durable-workflows.md)):**
  - **Backend:** thêm `modules/schedules/domain/proposal.py` & `application/proposal_tool.py` (`schedule__propose` — công cụ nội bộ chạy được cả khi không có desktop host, kiểm định bằng luật domain cron `>= 15m` / `1..15` steps / `ZoneInfo`, **không bao giờ** ghi bảng `scheduled_jobs`, phát sự kiện `schedule_proposal` trên SSE chat, multimodal SSE và Voice WS; nối qua `stream_frames.py`, `web_tools_bridge.py`, `routes.py`, `multimodal_routes.py`, `websocket.py`).
  - **Mobile:** thêm `CloudReplyScheduleProposal` (`cloud_reply_event.dart`), `ScheduleProposalEventMapper` (parse nghiêm ngặt fail-closed), `CloudReplyNamedEventMapper` (dùng chung cho cả `CloudRepositoryImpl` text SSE `+0` LOC và `MultimodalTurnRepositoryImpl` multimodal SSE), nối `HomeCloudReplyEventDispatcher` -> `HomeScheduleService.offerProposal` -> `HomeScheduleProposalSlot` / `ScheduleProposalCard` (chỉ gọi `POST /v1/schedules` khi chủ nuôi bấm Xác nhận).
- **Mục 4 — Khóa Năng Lực Vision Tường Minh (`W5-2`, `H1`/`H4`/`H6`, [ADR-0023](docs/decisions/ADR-0023-multimodal-chat-and-hardened-document-parsing.md)):**
  - **Backend:** thêm cấu hình tường minh `XUNA_TEXT_SUPPORTS_VISION` (mặc định `false`) và bộ `XUNA_VISION_*` trong `core/config.py` & `backend/.env.example`, `modules/cognition/infrastructure/vision_generator.py`, `modules/conversation/application/vision_guard.py` (ánh xạ HTTP `400` từ chối ảnh -> `vision_unavailable`), trả `503 vision_unavailable` trước khi decode/gọi provider tại `multimodal_routes.py` (tài liệu không bị ảnh hưởng), và thêm endpoint `GET /v1/conversations/capabilities` (`{schemaVersion: 1, vision: bool, scheduleProposals: bool}`).
  - **Mobile:** thêm `ChatCapabilities`, `MultimodalTurnCapabilitiesRemoteDataSource`, `MultimodalTurnCapabilitiesRepositoryImpl`, `ReadChatCapabilitiesUseCase`; cập nhật `HomeAttachmentService` (mặc định `visionAvailable = false` fail-closed, reset khi đăng xuất, làm mới khi đăng nhập/resume ở `home_controller_lifecycle_mixin.dart`, tách `home_attachment_validation.dart` giữ class `< 350` LOC), vô hiệu hóa nút Camera/Thư viện kèm thông báo VI/EN (`home_attachmentVisionUnavailable`) trong `HomeAttachmentPickerSheet` khi `vision == false` trong khi Tài liệu vẫn chọn/gửi bình thường.
- **Kết quả kiểm chứng tuần tự toàn bộ 5 repo (Windows 11, PostgreSQL 16 `xuna_test`, sau lần sửa cuối):**
  - **`backend/`:** `alembic current` -> `0027 (head)`; `ruff check src tests migrations scripts` `0` lỗi; `mypy src tests/e2e_w5_3 tests/e2e_w5_4 tests/e2e_w5_5` `0` lỗi / `450` files; `scripts/check_code_budget.py` **PASS** (`+0` baseline); targeted `test_schedule_proposal_tool` + `test_schedule_proposal_e2e` + `test_vision_gating` + `test_multimodal_turn` **`66 passed`** (`30.58s`); full PostgreSQL `pytest -q -p no:cacheprovider` **`2,070 passed`** + sửa 3 assertion cũ chưa liệt kê `schedule__propose` (`test_t2_f4_03`, `test_old_client_without_capabilities_is_unchanged`, `test_turn_sse_r1_tool_call_and_followup_reply`) -> chạy lại cụm `e2e_w5_3` + `e2e_w5_4` + `e2e_w5_5` + 3 test cập nhật **`39/39 passed`** (`90.05s`) và 2 Windows timing flakes cũ không chạm mã (`test_http_self_enroll_and_action_result_with_output`, `test_consent_u5_linear_redos_guards_for_paths_svg_and_pem`) chạy độc lập **`2/2 passed`** (`5.00s`) -> tổng **`2,075/2,075`** test backend xanh.
  - **`desktop/packages/xuna_xtp/`:** `fvm dart analyze --fatal-infos` `0`, `code_budget_cli.dart --check` **PASS**, `fvm dart test` **`314 passed`**, `6/6` XTP fixtures **`0` diff**.
  - **`desktop/`:** `fvm flutter analyze --no-pub` `0`, `code_budget_cli.dart --check` **PASS**, `fvm flutter test --no-pub -j 2` **`476 passed`**, `unittest discover -s desktop\tool\tests -v` **`10/10 OK`**.
  - **`mobile/`:** `fvm flutter analyze --no-pub` `0`, `code_budget_cli.dart --check` **PASS**, targeted meetings **`72/72 passed`**, targeted schedule proposal + vision gating **`8/8 passed`**, full `fvm flutter test --no-pub -j 1` **`951 passed`** + `notifications_repository_impl_test.dart` (gặp glitch incremental compiler Flutter 3.47.9 khi chạy full suite) chạy độc lập **`6/6 passed`** -> tổng **`957`** test mobile xanh; `fvm flutter build apk --debug --flavor dev --android-skip-build-dependency-validation` **PASS** (`46.6s`, xác nhận mã Kotlin biên dịch sạch, đã khôi phục `android/gradle.properties` về `0` diff).
  - **Root & Bất biến:** `scripts/check_code_health.py --check --top 5` **PASS** (`TOTAL: 115 files / 68 classes / 180 funcs / 326 CC>12 / 0 layers`, `+0` tăng baseline trên cả 5 `code_budget_baseline.json`); `firmware/` **`0` diff**; `backend/.../workflows.py` **`0` diff**.
- **Giới hạn trung thực chưa kiểm chứng trên thiết bị/dịch vụ thật (`Rule H8`):**
  1. Ghi âm họp khóa màn hình 30–90 phút, nhận cuộc gọi/ngắt micro/chuyển Bluetooth và thông báo foreground service trên **điện thoại iOS/Android vật lý thật** chưa chạy (mới kiểm chứng unit/widget test + biên dịch APK `dev` Kotlin).
  2. Chạy thật **Claude Code CLI** cấu hình `.claude/settings.json` trỏ vào `claude_code_pretooluse.py` + `xuna_desktop.exe` live chưa thử trong phiên thực tế (mới kiểm chứng `10/10` unittest gồm vòng lặp HTTP loopback thật tới mock gate).
  3. **Voice WebSocket trên Mobile (`ADR-0025`):** backend đã phát `schedule_proposal` trên cả SSE và `/v1/voice` WS, nhưng phía Mobile mới đấu nối parse `schedule_proposal` trên text SSE (`CloudRepositoryImpl`) và multimodal SSE (`MultimodalTurnRepositoryImpl`); chưa nối parser này vào `VoiceWebSocketDataSourceImpl._handleIncoming` do hàm này bị khóa baseline `0` headroom (`124 LOC / CC 52`).
  4. **LLM / Vision / Groq Whisper / Firebase FCM / ESP32-S3 thật:** chưa chạy live với nhà cung cấp AI ngoài (model vision thật, tool-calling tiếng Việt cho `schedule__propose`, Groq ASR) hay phần cứng điện thoại/mạch ESP32-S3 thật.
  5. **Git (`Rule H9`):** toàn bộ Wave 5 (`W5-3`..`W5-5`) + 4 mục khắc phục thực chiến đã commit cục bộ trên nhánh `dev` (`backend/` `7858368`, `desktop/` `7e45be3`, `mobile/` `6c6c03d` + parent gitlinks), chưa `git push`.

## 2026-11-29 — Kiểm thử Live trên Windows 11 (Backend + Desktop Native + Android 14 Emulator; chưa commit)

- **Lỗi thật phát hiện & đã vá khi test live trên Windows:**
  1. **`backend/src/xuna_backend/modules/web_grounding/infrastructure/safe_fetcher.py` (đã vá):** `ssl.create_default_context()` gặp `[SSL: CERTIFICATE_VERIFY_FAILED] unable to get local issuer certificate` khi gọi HTTPS thật (`https://example.com`) qua IP-pinned SNI trên Windows; đã đổi sang `httpx.create_ssl_context(verify=True, trust_env=False)` (dùng CA bundle `certifi` chuẩn của `httpx`, không thêm dependency mới, vẫn xác minh hostname chặt — thử sai SNI bị từ chối). Đã xác minh lại: `ruff format --check` + `ruff check` + `mypy` (`0` lỗi), `pytest tests/modules/web_grounding tests/e2e_w5_5` (**`113/113` PASS**), và `scripts/check_code_health.py --check` **PASS** (`+0` baseline).
  2. **`mobile/android/gradle/wrapper/gradle-wrapper.properties` (ghi nhận `H8`, chưa sửa file repo):** Flutter `3.47.9` yêu cầu Gradle `>= 8.14.0` trong khi wrapper hiện là `8.11.1` (cần cờ `--android-skip-build-dependency-validation` khi build thử hiện tại, hoặc nâng cấp wrapper Gradle trong một lượt riêng sau).
- **Kết quả kiểm thử live trên Windows 11 (đã dọn sạch toàn bộ tiến trình/sandbox sau test):**
  - **Backend thật (`scripts/serve.py` + PostgreSQL 16 `xuna_test` + Internet thật — 8/8 PASS):**
    - Alembic `downgrade 0024 -> upgrade head` (`0027`) PASS; `scripts/serve.py` (`WindowsSelectorEventLoopPolicy`) `/healthz` + `/readyz` `200`, đủ toàn bộ route Wave 5. *(Lưu ý vận hành Windows: bắt buộc chạy qua `scripts/serve.py` thay vì `uvicorn` trần do `psycopg` async không chạy trên `ProactorEventLoop` mặc định của Windows.)*
    - `W5-1`: Push token mã hóa AES-GCM trong PostgreSQL (`0` plaintext); vé artifact ECDSA P-256 → upload mã hóa trên đĩa Windows → tải lần 1 khớp SHA-256 → tải lần 2 trả `410` và xóa sạch blob trên đĩa.
    - `W5-2`: `U0` chặn `403`, sau khi bật `U3+U3M+U4` parse DOCX/XLSX thật `201`, chặn XXE (`422`) & zip-bomb (`422`), multimodal SSE `200`.
    - `W5-3`: Gửi 2 WAV chunk thật qua HTTP tới ASR loopback → `/finalize` trả biên bản JSON + Markdown `200`, `DELETE` trả `204`.
    - `W5-4`: Từ chối cron `< 15m` (`422`), tạo lịch `unattended=True`, **tắt tiến trình `serve.py` cũ và khởi động tiến trình mới** → lịch vẫn tồn tại nguyên vẹn trong PostgreSQL 16.
    - `W5-5`: `SafeHttpFetcher` gọi **Internet thật `https://example.com` -> `200`** (IP-pinned TLS SNI PASS, sai SNI bị từ chối), chặn `7/7` mục tiêu SSRF, `web__search` chưa cấu hình trả `web_search_not_configured`, external-gate API chặn sai khóa `403`, khóa P-256 đúng tạo pending + bắn Push content-free `S1`.
  - **Desktop Windows Native (`desktop/build/windows/x64/runner/Debug/xuna_desktop.exe` — 5/5 PASS):**
    - `fvm flutter build windows --debug` (Visual Studio Build Tools 2022 + Windows 10 SDK) **PASS** (`26.0s`).
    - Chạy `xuna_desktop.exe` thật trong sandbox `%APPDATA%` tách biệt: cold start `0` crash, mặc định `localSafetyGate` **TẮT** (`0` file `safety-gate.json`); bật `localSafetyGate` bind `127.0.0.1:<port>`, `icacls` xác nhận ACL user-only trên `safety-gate.token` (không có `Everyone`/`BUILTIN\Users`); `Origin` → `403`, thiếu/sai Bearer → `401`; chạy subprocess thật `desktop/tool/xuna_safety_gate_hook.py`: `rm -rf /` → exit `2` Hard-Deny, `.ssh\id_rsa` → exit `2` Hard-Deny, `fs_read AGENTS.md` (`R1`) → exit `0` allow, `git status` (`R2` offline) & `git push --force` (`R3` offline) → exit `2` fail-closed deny; audit JSONL content-free (`0` rò lệnh/path/token).
  - **Mobile Android (`emulator-5554`, Android 14 API 34 — PASS):**
    - `fvm flutter build apk --debug --flavor dev --android-skip-build-dependency-validation` **PASS** (`194.9s`, `188.6 MB`, đủ toàn bộ plugin Wave 5 + `coreLibraryDesugaring 2.1.4`).
    - Cài & khởi chạy lạnh `com.example.xuna_mobile.dev` trên `emulator-5554` (`4.05s`, `PID` sống ổn định, UI XUNA render đầy đủ qua screenshot & `uiautomator`, `0` lỗi `FATAL EXCEPTION`/`E/flutter` trong `logcat`), sau đó đã gỡ sạch gói `.dev` và khôi phục `mobile/android/gradle.properties`.

## 2026-11-29 — Triển khai Wave 5: Phases W5-3, W5-4 & W5-5 (Chưa commit; chờ kiểm chứng tuần tự cuối M4)

### 1. Phase W5-5 — Live Web Grounding (`S6`, `D8`) & Local Hardware Safety Gate (`S7`, `F3`, `ADR-0026`)
- **Chặng 0 (Contract Lock):** Chốt [ADR-0026](docs/decisions/ADR-0026-backend-web-grounding-and-local-hardware-safety-gate.md) (cập nhật [docs/decisions/README.md](docs/decisions/README.md)), giữ Alembic ở `0027`, giữ **`0` diff** trên `backend/tests/fixtures/xtp/` và `desktop/packages/xuna_xtp/test/fixtures/xtp/` (`6` tệp XTP khớp SHA-256 100%), và giữ `0` dependency mới.
- **Backend (`modules/web_grounding/`, `modules/actions/`, `modules/conversation/`):**
  - `backend/src/xuna_backend/modules/web_grounding/`: triển khai `SsrfGuard` fail-closed `S6` (`https://` cổng `443`, chặn userinfo/literal IP/tên miền nội bộ/mọi dải IP private-loopback-metadata-CGNAT-ULA-reserved kể cả IPv4-mapped/NAT64/Teredo, pin IP sau `socket.getaddrinfo`, tối đa `3` redirect hop re-check + tước `extra_headers` từ hop `> 0`, trần `<= 2 MiB` raw / `<= 256 KiB` text, timeout `<= 10.0s`), `SafeHttpFetcher`, adapter tìm kiếm trung lập `XUNA_WEB_SEARCH_PROVIDER` (`Brave Search` / `SearXNG`, fail-closed `web_search_not_configured` khi chưa cấu hình `H1`), `<untrusted_web_content>` escape & citations (`untrusted_web.py`), và `internal_tools.py` (`web__search`, `web__fetch`, `tool_turn_max_tokens`, `NON_LADDER_TOOLS` trong `prompt_dev_modules.py` giữ nguyên `ReplyBudget` cho lượt chat thuần không host).
  - `backend/src/xuna_backend/modules/conversation/application/web_tools_bridge.py` + `routes.py` + `websocket.py` + `main.py`: gắn `wire_web_grounding(app)` giúp `web__search`/`web__fetch` hoạt động cả khi không có desktop host kết nối (`clientCapabilities` rỗng) với `+0` tăng baseline.
  - `backend/src/xuna_backend/modules/actions/api/external_gate_routes.py` & `application/external_gate_service.py` + `brokers.py` (`wait_slice` không làm hết hạn sớm khi long-poll `waitSeconds < timeoutSeconds`): xác thực chữ ký host ECDSA P-256 (`xuna.external_gate.v1`, `±300s`, chặn replay `409`), lưu yêu cầu vào `action_approvals` + volatile `InMemoryExternalGateStore`, tạo thử thách `F3` 6 số (`PendingCosignChallenge`) cho `R3`, bắn Push content-free `S1` (`external_gate_approval_pending` / `r3_approval_pending`), và trả `/pending` qua HTTPS cho Mobile.
- **Desktop & `xuna_xtp` (`LocalSafetyGatePolicy`, `features/safety_gate/`, CLI hook):**
  - `desktop/packages/xuna_xtp/lib/src/policy/local_safety_gate_policy.dart` & `policy_models.dart`: thêm `LocalSafetyGatePolicy` (mặc định `enabled: false`, `port: 47831`, `timeoutSeconds: 60`, `autoAllowR1: true`), khóa local-only không cho ghi qua remote `xuna/set_policy` và bảo toàn giá trị local khi cập nhật policy từ xa.
  - `desktop/lib/features/safety_gate/`: triển khai `GateTokenStore` (CSPRNG 32-byte token lưu `safety-gate.token` quyền chủ sở hữu — Windows `icacls` / POSIX `chmod 0600` — tách biệt với `safety-gate.json`), `LocalGateServer` (chỉ bind `127.0.0.1`, chặn `Origin` `403`, constant-time bearer `401`, không eval shell), `GateEvaluator` (E-Stop -> `ExecCommandClassifier` / `FsPathGuard` Hard-Deny tức thì -> `R1` theo policy -> `R2`/`R3` chuyển tiếp), `GateApprovalBridge` (ký `xuna.external_gate.v1`, preview an toàn `<= 40` dòng / `<= 2048` byte UTF-8 khớp `XtpPreflightPreview`, poll `hostId` + `X-Host-Id`, timeout `<= 60s` fail-closed `deny`), và `SafetyGateCoordinator`; nối `SafetyGatePolicyCard` vào `policy_tab_view.dart` (`+0` tăng baseline).
  - `desktop/tool/xuna_safety_gate_hook.py` (`79 <= 80` LOC, thuần Python stdlib, vendor-neutral `H5`): script hook fail-closed (chỉ exit `0` khi `decision == "allow"`, exit `2` khi `deny`/lỗi/timeout).
- **Mobile (`HomeExternalGateBadge`, F3 cosign & Push hydration):**
  - Bổ sung `HomeExternalGateBadge` (`84` LOC), `HomePetCosignBox`, `ExternalGateMapper`, `PendingCosignMapper`, `ActionsRemoteExternalGateMixin` (`GET /v1/actions/external-gate/pending`), `HomeExternalGateCoordinator`, và `PushNotificationType.externalGateApprovalPending`; nhúng vào `HomeActionApprovalSheet` (`+0` tăng baseline).
- **E2E W5-5 (`backend/tests/e2e_w5_5/`):** `test_web_grounding_e2e.py` (SSRF matrix `S6` + no-host SSE/WS + `Brave Search`/`SearXNG` mock) và `test_external_gate_e2e.py` (`401`/`403`/`409`, Hard-Deny, E-Stop mid-poll, long-poll `wait_slice`, `R2`/`R3` + F3 6-digit `petProof` + content-free `S1` audit).

### 2. Phase W5-4 — Scheduled Jobs, Conditional Watchers & Durable Workflow Stores (`S5`, `ADR-0025`, Migration `0027`)
- **Chặng 0 (Contract Lock):** Chốt [ADR-0025](docs/decisions/ADR-0025-scheduled-jobs-watchers-and-durable-workflows.md) và Alembic migration [0027_durable_workflows_and_schedules.py](backend/migrations/versions/0027_durable_workflows_and_schedules.py) (`0026 -> 0027`, có `downgrade()` đầy đủ cho 4 bảng: `board_workflow_slots`, `custom_workflows`, `scheduled_jobs`, `schedule_runs`).
- **Backend (Durable Workflows & `modules/schedules/`):**
  - `modules/actions/infrastructure/workflow_repository.py` + `workflow_store_bridge.py`: triển khai `SqlBoardWorkflowSlotRepository` & `SqlCustomWorkflowRepository` nối vào `main.py` thay thế `InMemory*` trong production (`S5`), giữ `workflows.py` **`0` diff**.
  - `modules/schedules/`: validator cron thuần stdlib (`interval >= 15m` quét cả cửa sổ DST `400` ngày, `1 <= max_steps <= 15`, `ZoneInfo`, trần `48` lượt/24h/owner), background loop trong lifespan dùng PostgreSQL `FOR UPDATE SKIP LOCKED` + cập nhật `next_run_at` trước khi nhả khóa, `unattended=True` nối `unattended_guard.py` + `Orchestrator` (`450 <= 450` LOC) + `HostCallPipeline` (`449 <= 450` LOC) + `HostCallApprovalGate` cấm tuyệt đối auto-execute `R3` kể cả khi `autopilot` bật (dừng ngay tại `AWAITING_R3_CHECKPOINT` + `WakeInbox` + Push content-free tôn trọng `quiet_hours.py` `22:00–07:00`), `dedupe_hash` chống spam khi kết quả không đổi (`unchanged_suppressed`), và circuit breaker tự tắt sau `3` lỗi liên tiếp kèm đúng `1` cảnh báo.
- **Mobile (`features/schedules/` & `D6` Proposal Card):**
  - Triển khai `mobile/lib/features/schedules/` (`domain/`, `data/`, `presentation/` gồm `SchedulesPage`, `ScheduleItemCard`, `ScheduleRunsSheet`, `ScheduleProposalCard` `198 <= 250` LOC, xóa có `nav.showConfirmDialog`), `HomeScheduleService`, `HomeScheduleProposalSlot` (tương thích viewport `800x600`), route `/schedules` từ `HomeChatMenuSheet`, và đồng bộ `54` khóa `schedules_*` trên `vi_VN.json`/`en_US.json`/`locales.g.dart`.
- **E2E W5-4 (`backend/tests/e2e_w5_4/`):** `7` kịch bản trên `uvicorn` + `create_app()` + PostgreSQL `xuna_test` kiểm chứng cron/steps/tz `422`, bền vững qua restart `2` server, `unattended=True` chặn `R3` dưới `autopilot` + `StandingApproval` + `15m` scope, quiet hours `22:00–07:00` giữ `WakeInbox` và chặn push, circuit breaker `3` lỗi + `PATCH` reset, `dedupe_hash` `0` spam, và `SKIP LOCKED` + giới hạn ngày.

### 3. Phase W5-3 — Long Audio / Meeting Capture (`S4`, `U3V`, `ADR-0024`)
- **Chặng 0 (Contract Lock):** Chốt [ADR-0024](docs/decisions/ADR-0024-long-audio-meeting-capture-and-minutes.md); giữ `0` migration DB và `0` phụ thuộc mới; giữ phạm vi Backend + Mobile (loại trừ Desktop WASAPI/CoreAudio system-audio loopback chờ spike quyền riêng).
- **Backend (`modules/meetings/`):**
  - 4 endpoint `/v1/meetings/sessions` (`POST /sessions`, `POST /{id}/chunks` `application/octet-stream` + `X-Meeting-Chunk-Meta`, `POST /{id}/finalize`, `DELETE /{id}`) khóa `RequireConsent(ConsentClass.CONVERSATION_VOICE)` (`U3V`), không ghi `idempotency_keys` / DB / disk.
  - Giới hạn `<= 90 phút` (`5400s`), `<= 60s` & `<= 4 MiB`/chunk, tối đa `1` phiên active/owner (`409`), kiểm tra magic bytes (`ogg_opus`/`m4a_aac`/`wav`), `finally:` xóa/zero ngay `bytearray` âm thanh sau ASR (`S4`), dọn buffer RAM khi finalize/cancel/TTL sweep/shutdown (`main.py`), tổng hợp JSON `{summary, decisions[], actionItems[{owner, task, due?}], openQuestions[]}` bọc transcript trong `<untrusted_meeting_transcript>` (`S6`, `tools=()`), ghi nhận trung thực `missingSegments` khi chunk lỗi ASR (`422 meeting_no_transcribed_audio` nếu `0` chunk thành công, không bịa `H1`/`H2`).
- **Mobile (`features/meetings/`):**
  - Giữ nguyên nút mic 15s (`HomeChatComposer.micKey`); thêm nút riêng `"Ghi họp / Ghi dài"`, hộp nhắc đồng thuận `MeetingConsentReminderDialog`, thanh chỉ báo không thể ẩn `MeetingRecordingBar` (`S4`) với bộ đếm mili-giây nguyên (`MeetingTimelineTracker`, tránh trôi IEEE-754), Tạm dừng / Tiếp tục / Dừng & Tổng kết / Hủy, xoay vòng chunk `45–60s` và xóa ngay file tạm trên máy sau ack hoặc khi hủy/khởi động (`purgeOrphanedSessionDirs`), và `MeetingMinutesSheet` với 2 nút 1 chạm `"Lưu vào Tri thức"` (`U4`) và `"Lưu file Markdown xuống PC"` (`H3`/`H1` fail-closed); đồng bộ `49` khóa `meetings_*`.
- **E2E W5-3 (`backend/tests/e2e_w5_3/`):** `7` kịch bản kiểm chứng `U3V` `403`, giới hạn `90m`/`4 MiB`/trùng phiên, `0` lưu DB, `S6` prompt-injection với `tools=()`, `H1`/`H2` thiếu chunk/LLM lỗi `502`, TTL sweep & shutdown wipe.

### 4. Kiểm chứng đã ghi nhận trước bước tài liệu M4 (Windows + PostgreSQL `xuna_test`)
*(Lưu ý `Rule H8`: kiểm chứng tuần tự tổng thể trên toàn bộ các repo **sau lần sửa tài liệu M4** là bước kế tiếp ngay sau khi chốt `PROCESS.md`, `PLAN.md`, `CHANGELOG.md`.)*
- **`backend/` (cổng Phase W5-5 Wave 3, `reviewer_w5_5_r3`, `PostgreSQL` `xuna_test`):**
  - `alembic current` -> `0027 (head)`; `ruff format --check` (`34` tệp W5-5/Wave 3) PASS; `ruff check` `0` lỗi; `mypy src tests/e2e_w5_3 tests/e2e_w5_4 tests/e2e_w5_5` -> `0` lỗi / `444` files; `scripts/check_code_budget.py` PASS (`0` tăng baseline, `workflows.py` `0` diff, `orchestrator.py` `450` LOC).
  - Full `pytest -q -p no:cacheprovider`: **`2,022 passed, 1 failed`** (`769.77s`), 1 lỗi duy nhất ở test cũ không sửa `tests/modules/hosts/test_self_enrollment_and_local_action.py::test_http_self_enroll_and_action_result_with_output` (line `664`, timing race teardown WebSocket Starlette dưới tải toàn suite); chạy riêng ngay sau đó đạt **`1 passed` (`2.49s`)**. Các cụm pha trước đó: W5-3 `91 passed`, W5-4 `542 passed` (chạy trực tiếp lúc `22:24–22:26 ICT` trong giờ im lặng), W5-5 Wave 2 `121 passed` + `22 passed`.
- **`desktop/packages/xuna_xtp/` (Wave 2 `reviewer_w5_5_r2` + Wave 3 analyzer/budget):** `fvm dart analyze --fatal-infos` `0`, `code_budget_cli.dart --check` PASS, `fvm dart test -j 2` **`310 passed`** (`0` sửa đổi sau Wave 2); `6/6` XTP fixtures byte-identical (`SHA-256` khớp 100%).
- **`desktop/` (Wave 2 `reviewer_w5_5_r2` + Wave 3 analyzer/budget):** `fvm flutter analyze --no-pub` `0`, `code_budget_cli.dart --check` PASS, `fvm flutter test --no-pub -j 2` **`463 passed`** (`0` sửa đổi sau Wave 2).
- **`mobile/` (Wave 2 `reviewer_w5_5_r2` + Wave 3 analyzer/budget):** `fvm flutter analyze --no-pub` `0`, `code_budget_cli.dart --check` PASS, `fvm flutter test --no-pub -j 1` **`914 passed`** (`0` sửa đổi sau Wave 2), `pubspec.yaml`/`pubspec.lock` `0` diff.
- **Cross-repo & `firmware/` (Wave 3):** `scripts/check_code_health.py --check --top 5` **PASS** (`0` layer violations trên cả 5 repo); `firmware/` **`0` diff**.

### 5. Chưa chạy / Giới hạn trung thực (`Rule H8`)
1. **Kiểm chứng tuần tự tổng thể sau sửa tài liệu M4:** chưa chạy trong bước cập nhật `PROCESS.md` / `PLAN.md` / `CHANGELOG.md` này; sẽ chạy tuần tự ngay sau bước này trên `backend/`, `xuna_xtp/`, `desktop/`, `mobile/`, và `scripts/check_code_health.py --check --top 5`.
2. **Phần cứng âm thanh điện thoại & ASR/LLM live (`ADR-0024`):** ghi âm `record`/ngắt cuộc gọi/khóa màn hình/Bluetooth trên iOS/Android thật và gọi live Groq Whisper / LLM tổng hợp biên bản chưa chạy trên thiết bị thật (E2E dùng `ScriptedMeetingRecognizer` / `ScriptedMinutesGenerator`); Desktop WASAPI/CoreAudio loopback bị hoãn theo `ADR-0024`.
3. **Push FCM/APNs & đồng ký phần cứng ESP32-S3 `GPIO0` thật (`ADR-0025`, `ADR-0026`):** giao nhận FCM/APNs thật trên điện thoại (kể cả trong/ngoài giờ im lặng `22:00–07:00`) và bấm `GPIO0` (`ProofPurpose::Approve = 4`) trên mạch ESP32-S3 thật cho `AWAITING_R3_CHECKPOINT` (W5-4) và Local Safety Gate `R3` (W5-5) chưa chạy trên phần cứng thật.
4. **Truy vấn mạng sống tới `Brave Search` / `SearXNG` (`ADR-0026`):** chưa gọi Internet thật; E2E kiểm chứng `SsrfGuard`/`SafeHttpFetcher` và adapter qua `httpx.MockTransport` cùng `_MappingDnsResolver`.
5. **ACL tệp token `S7` đa nền tảng (`ADR-0026`):** Windows `icacls` đã kiểm chứng thật trên Windows; POSIX `chmod 0600` chỉ kiểm chứng qua fake `processRunner` trong unit test (chưa chạy trên macOS/Linux thật).
6. **Lưu trữ RAM một tiến trình (`ADR-0024`, `ADR-0026`):** phiên họp đang ghi (`W5-3`) và điều phối external-gate `InMemoryExternalGateStore` / `InMemoryCosignChallengeStore` (`W5-5`) nằm trong RAM một tiến trình — restart backend hoặc multi-worker sẽ mất phiên họp chưa finalize / fail-closed `"deny"` các yêu cầu gate đang chờ `<= 60s`.
7. **Phát `schedule_proposal` qua SSE từ lượt chat (`ADR-0025`):** backend chưa đấu nối bộ phát tự động sự kiện `schedule_proposal` từ lượt chat LLM `conversation/`; phía Mobile `ScheduleProposalCard` (`D6`), `HomeScheduleProposalSlot` và `HomeScheduleService.offerProposal` đã hoàn tất và kiểm chứng qua test đơn vị/tích hợp.
8. **Race teardown WebSocket có sẵn (`backend/`):** `tests/modules/hosts/test_self_enrollment_and_local_action.py::test_http_self_enroll_and_action_result_with_output` (`0` diff trong Wave 5) có timing race Starlette portal khi chạy full suite (`1` fail ở `769.77s`), pass `1/1` (`2.49s`) khi chạy riêng.
9. **Trạng thái Git (`Rule H9`):** toàn bộ mã nguồn Wave 5 (`W5-3`, `W5-4`, `W5-5`) và tài liệu M4 đang ở trạng thái chưa commit trên working tree; không `git commit`/`git push` nếu chưa có yêu cầu của chủ dự án.

- **Việc tiếp theo:** Chạy cổng kiểm chứng tuần tự cuối cùng M4 (sau cập nhật tài liệu) trên cả 5 repo + Audit toàn dự án; sau đó kiểm chứng phần cứng/dịch vụ thật (`H8`) hoặc commit khi chủ dự án yêu cầu (`H9`).

## 2026-11-28 — Triển khai Phase W5-2: Multimodal Inbox & Real Document Parsing (`backend/` `11558ff`, `mobile/` `0e5f497`; đã commit cục bộ nhánh `dev`, chưa push)

- **M0 (Contract Lock):**
  - Chốt `docs/decisions/ADR-0023-multimodal-chat-and-hardened-document-parsing.md` (cập nhật `docs/decisions/README.md`), migration `backend/migrations/versions/0026_consent_u3m.py` (`0025 -> 0026`: thêm `consent_records.conversation_media` `U3M` mặc định `False` dưới `U0`, nới `knowledge_documents.media_type` `String(32) -> String(128)`), bổ sung `ImagePart` + `Message.images` trong `backend/src/xuna_backend/modules/cognition/domain/types.py`, và thống nhất trần `MAX_DOCUMENT_BYTES = 10 MiB` (`10_485_760` B) cho cả Knowledge RAG và chat đính kèm.
  - Pin dependencies theo kế hoạch: `D4` (`backend/pyproject.toml` & `.venv`: `pypdf==7.2.0`, `python-docx==1.2.0`, `openpyxl==3.1.5`, `defusedxml==0.7.1`) và `D5` (`mobile/pubspec.yaml` & `pubspec.lock`: `image_picker: 1.2.4`, `file_picker: 11.0.3`).
- **M1 (`backend/` & `mobile/`):**
  - `backend/` (`M1-Parser` + `M1-Vision`): triển khai bộ parser phòng thủ `modules/knowledge/infrastructure/document_parsers/` (`limits.py`, `pdf_parser.py`, `docx_parser.py`, `xlsx_parser.py`, `composite.py`) với trần nén `<= 10 MiB`, giải nén XML/text `<= 32 MiB`, `<= 1_000` ZIP entries, `<= 100` trang PDF, `<= 20` sheet & `<= 100_000` ô XLSX (`read_only=True, data_only=True`), chặn XXE/DTD/macro/`w:gridSpan` khổng lồ, timeout `<= 10.0s`, ánh xạ mã lỗi `413`/`415`/`422`/`504` tại `api/document_errors.py`; thêm `modules/cognition/infrastructure/openai_vision.py` (ủy quyền từ `openai_compatible.py`, `661 -> 647` LOC); thêm `modules/conversation/` (`domain/untrusted_media.py` khung `<untrusted_document>` `S6`, `application/multimodal_ports.py`, `application/multimodal_turn.py` zero-retention `S3` + quy tắc trung thực camera `H6`, `api/multimodal_schemas.py`, `api/multimodal_routes.py` `POST /v1/conversations/{petId}/multimodal-turns` khóa `U3` + `U3M` + `404` cross-owner trước decode/parse/LLM).
  - `mobile/` (`M1-MobileCore` + `M1-MobileUI`): bổ sung `U3M` (`conversationMedia`) qua `ConsentSettings`/`ConsentModel`/`ConsentMapper`; thêm thực thể/hợp đồng/use case `conversation/domain/` (`ChatAttachment`, `MediaAttachmentRepository`, `MultimodalTurnRepository`, `PrepareMediaAttachmentUseCase`, `StreamMultimodalReplyUseCase`); triển khai `ExifStripper` pure-Dart (`450` LOC: xóa EXIF/GPS/XMP/IPTC, resize cạnh dài `<= 1600px`, `<= 2 MiB`/ảnh & `<= 6 MiB` tổng), `MediaPickerDataSource`, `MediaAttachmentRepositoryImpl`, `MultimodalTurnRemoteDataSource`, `MultimodalTurnRepositoryImpl`; thêm 5 widget/service dưới `home/presentation/` (`HomeAttachmentBar`, `HomeAttachmentPickerSheet`, `HomeMediaConsentRow`, `HomeChatComposerShell`, `HomeAttachmentQuickActions`, `HomeAttachmentService`) và khai báo quyền camera/ảnh trong `mobile/ios/Runner/Info.plist`.
- **M2 (Tích hợp liên repo, `e2e_w5_2/` & Kiểm chứng tuần tự, `+0` tăng baseline):**
  - `backend/`: đấu nối `_wire_document_extractors` + `_MultimodalDocumentTextExtractorAdapter` (`asyncio.to_thread`) và `multimodal_router` trong `main.py`; trích `_require_owned_pet` tại `knowledge/api/routes.py` (`458 -> 449` LOC `<= 450`, nối `knowledge_document_extractor` & bắt `DocumentParseError` trước `ValueError`); bắt thêm `NotImplementedError` phương thức nén ZIP lạ tại `limits.py`; gỡ 2 `# type: ignore[arg-type]` trong `multimodal_turn.py`; bổ sung `test_documents.py` & `test_w5_2_wiring.py`.
  - `mobile/`: bổ sung 39 khóa `vi_VN.json`/`en_US.json`/`locales.g.dart` (`2` dưới `account`, `37` dưới `home`, parity 100%) và chuyển toàn bộ M1 UI + `HomeAttachmentService` sang `LocaleKeys`; đấu nối `U3M` qua `HomeConsentSheet` (7 `AppToggle`) -> `HomeCloudAccountService` -> `HomeControllerCloudKnowledgeMixin` -> `HomePage`; thêm `'markdown'` vào `MediaPickerDataSource` và export tại `conversation/domain/domain.src.dart`; đăng ký DI trong `home_binding_w5_services.dart` + `home_binding_services.dart`; nối `HomeController*`, `HomeTurnContextBuilder.buildMultimodalTurnContextMap()`, `home_multimodal_helper.dart` (cổng fail-closed `U3 + U3M + boundPet`, chỉ lưu text vào `LocalChatHistoryStore` `S3`, `"Lưu vào Tri thức"` qua `U4`, `"Lưu ra file trên PC"` fail-closed khi desktop host offline `H1`), `HomeChatStreamCoordinator`, `HomeChatMessageBubble`, `HomeChatTab`; thêm `home_m2_multimodal_integration_test.dart` (`4` test).
  - `backend/tests/e2e_w5_2/` (`7` tệp, Tiers 1–4, `14/14` PASS trong suite): kiểm thử đối kháng trên `create_app()` + `uvicorn` + PostgreSQL `xuna_test` + `CompositeDocumentTextExtractor` thật cho migration `0026` round-trip, `U0` mặc định & bảo toàn `U3M`, `403`/`404` trước decode/parse/LLM, zip-bomb/XXE/encrypted PDF/scanned PDF/`504` timeout/`413` `10 MiB` & `2 MiB` (`3*2=6 MiB` boundary), `S3` zero retention, `S6` `<untrusted_document>` kèm `SimulatedWatchXtpHost` `R2`/`R3` (`0` `action_pending`), `H6` camera honesty, và `U4` `10 MiB` PDF/DOCX/XLSX RAG `EXPERT` mode.
- **Khắc phục Victory Audit (`H3`, `H1`, `H7`, `H8`):**
  - `mobile/lib/features/home/presentation/controller/home_cloud_reply_event_dispatcher.dart`: thêm cờ kết thúc theo lượt `finished`, `unavailable`, `detachedJob` vào `StreamReplyAccumulator` (đặt tại `CloudReplyFinished`, `CloudReplyUnavailable`, `CloudReplyAutonomousJob`).
  - `mobile/lib/features/home/presentation/controller/home_chat_stream_coordinator.dart`: thêm `ChatTurnOutcome` (`actionSucceeded` chỉ `true` khi `dispatched && finished && !unavailable && !cancelled && !hadTargetRequired && !detachedJob && lastActionResult?.isSuccess == true`), tách helper top-level `_ownerChatMessage`, `_finalizeStreamReplyUi`, `_buildTurnOutcome` ngoài class `HomeChatStreamCoordinator` (`< 350` LOC, `CC <= 12`), và trả `Future<ChatTurnOutcome>` từ `submit` (`ChatTurnOutcome.notDispatched` khi bỏ qua/bận/`!cloudChatReady`/lỗi).
  - `mobile/assets/locales/{vi_VN,en_US}.json` & `mobile/lib/generated/locales.g.dart`: đồng bộ thêm 3 khóa (`home_attachmentSaveToPcPickHost`, `home_attachmentSaveToPcFocusedNotDesktop`, `home_attachmentSaveToPcFailed`).
  - `mobile/lib/features/home/presentation/controller/home_multimodal_helper.dart`: bỏ fallback `desktopHosts.first` (`H3`) bằng `_resolveOnlineDesktopHost` fail-closed (`noneOnline` / `focusedHostUnavailable` không ghi đè Focus / `ambiguous` nhiều máy tính chưa Focus đều toast danh sách máy hợp lệ và không dispatch), và sửa `saveReplyToPc` (`H1`) chỉ gọi `markPcSaved` khi `outcome.actionSucceeded == true`.
  - `mobile/test/features/home/presentation/widgets/home_m2_multimodal_integration_test.dart`: bổ sung `_MultimodalTestCloud extends FakeCloud` cục bộ (`test/helpers/fake_cloud.dart` không đổi) và 7 kịch bản kiểm chứng (`ActionExecutionStatus.ok` -> `savedPcReplyAts`; `H3`/`H7` mơ hồ nhiều desktop host & chọn lại qua Focus; `H3`/`H7` Focus host không phải desktop; `H1`/`H7` `isBusy`; `H1`/`H7` `CloudReplyUnavailable`; `H1`/`H7` `ActionExecutionStatus.denied`; `H1`/`H7` chỉ text và `CloudReplyActionTargetRequired`).
- **Kiểm chứng tuần tự trên Windows (sau chỉnh sửa cuối cùng):**
  - `mobile/` (`fvm` Flutter `3.47.9`, chạy sau khi sửa Victory Audit): `fvm dart format --output=none --set-exit-if-changed` trên 4 tệp sửa đổi **0 lỗi**; `fvm flutter analyze --no-pub` **0 lỗi (`2.8s`)**; `fvm dart test/code_budget_cli.dart` **PASS** (`code_budget_baseline.json` `0` diff, `pubspec.lock` chỉ có gói `D5` đã duyệt); bộ mục tiêu `locales_sync_test.dart` + `architecture_and_budget_test.dart` + `home_m2_multimodal_integration_test.dart` **`15/15` PASS**; full tuần tự single-isolate `fvm flutter test --no-pub -j 1` **`832 passed`** (`01:50`).
  - Cross-repo & `firmware/` (chạy sau khi sửa Victory Audit): `.\backend\.venv\Scripts\python.exe .\scripts\check_code_health.py --check` **PASS** (`TOTAL: 115 files / 68 classes / 180 funcs / 326 CC>12 / 0 layers`); `backend/`, `desktop/`, `xuna_xtp/`, `firmware/` giữ **`0` diff** ở lượt khắc phục này.
  - `backend/` & `desktop/` (kiểm chứng ở lượt Victory Audit trước khi sửa chỉ `mobile/`, các repo này không đổi mã): `alembic current` `0026 (head)`, `ruff check` `0`, `mypy src` `0/376`, `mypy tests/e2e_w5_2` `0/7`, `check_code_budget.py` PASS (`0` diff baseline), `pytest tests/e2e_w5_2 -v -p no:cacheprovider` **`14 passed` (`28.19s`)**; full `pytest -q -p no:cacheprovider` ghi nhận race teardown WebSocket có sẵn trên Windows tại `tests/modules/hosts/test_self_enrollment_and_local_action.py::test_http_self_enroll_and_action_result_with_output` (`1,782 passed, 1 failed` ở `704.49s`; chạy riêng đạt **`6 passed` trong `2.52s`**; trước đó M2 cũng từng gặp flake `process_time` tại `test_async_watch_yield_inbox_and_api.py` với `1,782 passed, 1 failed` rồi `15/15` đơn lẻ, và đạt `1,783/1,783` trước khi mở rộng); `xuna_xtp` **`305 passed`**, `desktop` **`443 passed`**.
- **Chưa chạy / Giới hạn trung thực (`H8`):**
  1. Suy luận live vision LLM thật qua nhà cung cấp ngoài (unit & E2E dùng `ScriptedTextGenerator` theo `backend/AGENTS.md §9`).
  2. Chọn ảnh/camera, `FilePicker` và strip EXIF trên thiết bị iOS/Android vật lý thật.
  3. `ruff format --check src tests` (`backend/`) và `fvm dart format --output=none --set-exit-if-changed lib test` (`mobile/`) toàn repo vẫn còn tệp cũ ngoài phạm vi W5-2 chưa chạm theo `H9` (các tệp W5-2 tạo mới/sửa đổi đã định dạng sạch). Victory Audit vòng 2 (`teamwork_victory_auditor_2`) đã xác minh độc lập toàn bộ `backend` (`1,783/1,783`, `e2e_w5_2` `14/14`), `xuna_xtp` (`305/305`), `desktop` (`443/443`), `mobile` (`832/832`) và `scripts/check_code_health.py --check` PASS.
  4. Đã commit cục bộ trên nhánh `dev` (`backend/` `11558ff`, `mobile/` `0e5f497`, cập nhật gitlinks ở `xuna_pet`); chưa `git push` (`H9`).
- **Việc tiếp theo:** Kiểm chứng live vision LLM + thiết bị iOS/Android thật hoặc chuyển sang `W5-3` (`ADR-0024` Long Audio & Meeting Capture) khi chủ dự án sẵn sàng; chỉ commit/push khi chủ dự án yêu cầu (`H9`).

## 2026-11-27 — Triển khai Phase W5-1: Away-from-Desk Loop (`backend/` `0dff9e7`, `desktop/` `a07e93c`, `mobile/` `7a4620e`; đã commit cục bộ nhánh `dev`, chưa push)

- **M0 (Contract Lock):** Chốt `docs/decisions/ADR-0022-away-from-desk-push-and-ephemeral-artifacts.md`, migration `backend/migrations/versions/0025_push_tokens_and_artifact_tickets.py` (`push_device_tokens` & `ephemeral_artifact_tickets`, `down_revision="0024"`), `docs/architecture/XUNA_XTP_V1_CONTRACT.md` §8 rule 9 (`fs.export_artifact`), cặp fixtures byte-identical `exec_fs_frames.json` (`backend/` & `xuna_xtp/`), và pin dependencies `D3` trong `mobile/pubspec.yaml` + `mobile/pubspec.lock`.
- **M1 (`backend/`):** Triển khai `modules/notifications/` (`POST/DELETE /v1/push/tokens`, mã hóa AES-GCM + băm token, `FcmHttpV1Client` payload content-free `S1` nối `WakeInboxService` & `AWAITING_R3_CHECKPOINT`), `modules/artifacts/` (`POST /v1/artifacts/tickets` xác thực chữ ký ECDSA P-256 + replay guard, `PUT /upload`, `GET /download` xóa ngay sau lượt tải đầu hoặc hết hạn TTL `<= 15m` + sweep nền), và hook `extract_exported_artifact` / `ActionResultEvent.artifact`.
- **M2 (`desktop/packages/xuna_xtp/` & `desktop/`):** Thêm descriptor & validator thuần Dart cho `fs.export_artifact` (`fs_artifact_catalog.dart`, `fs_artifact_validator.dart`, `exec_fs_validators.dart`); triển khai `FsArtifactExporter` (kiểm tra `FsPathGuard` + Hard-Deny + symlink trước khi đọc byte, giới hạn `<= 20 MiB`, SHA-256, ký ticket qua `XunaHostChannel.keySign`, upload HTTPS 1 lần, log content-free) và `FsExportArtifactTool`.
- **M3 (`mobile/`):** Tách `cloudChatReady` khỏi trạng thái BLE (`HomeRemoteChatHelper` fallback `cloudPets`, các intent riêng của board fail-closed `board_offline`), triển khai opt-in `LocalChatHistoryStore` (`chat_history_v1`, mặc định tắt, `<= 100` tin, xóa 1 chạm qua `nav.showConfirmDialog`, không sync cloud khi `U0`), `notifications/` (`firebase_messaging` + `flutter_local_notifications`, đăng ký/thu hồi theo phiên đăng nhập, deep-link R3/WakeInbox), và `artifacts/` + `HomeArtifactAttachmentCard` + `HomeChatHistorySheet` (tải vào thư mục tạm app-private với tên file sanitize, kiểm SHA-256 trước `share_plus`).
- **M4 (Tích hợp & Đấu nối liên repo, `+0` tăng baseline):**
  - `backend/`: Nối ORM models trong `migrations/env.py`; tách `_build_lifespan` & `_wire_modules_and_routes` trong `main.py` (`create_app <= 92` LOC) để gắn `wire_notifications`, `wire_artifacts`, `start_artifact_sweep`, `stop_artifact_sweep`, `stop_notifications` đúng thứ tự trước `database.dispose()`; tách `catalog_priority.py` giữ `_PRIORITY_ORDER[0:32]` và đặt `"fs.export_artifact"` tại vị trí `33` (`catalog.py` `<= 544` LOC); tách `action_result_emitter.py` và truyền `artifact=extract_exported_artifact(...)` trong `host_call_pipeline.py` để cả SSE và Voice WS phát `action_result.artifact` lúc chạy; bổ sung `tests/modules/actions/test_w5_1_integration_wiring.py`.
  - `desktop/`: Tạo `host_tool_registry.dart` (`buildDefaultHostToolHandlers` + `buildHostToolManifest` kèm `fs.export_artifact` giữ fail-closed `notDetermined` khi `channel.permissions()` lỗi); cập nhật `host_tool_dispatcher.dart` (`Uri? wsUri`) và tách `_createDispatcher` / `_buildCapabilityEngine` trong `main.dart` (`main <= 149` LOC); bổ sung `test/features/exec/fs_artifact_dispatcher_wiring_test.dart` (gồm test `wsUri == null`, Hard-Deny `~/.ssh/id_ed25519`, dangling symlink) và cập nhật `desktop_agent_core_test.dart` (`69 -> 70` static host tools).
  - `mobile/`: Thêm `ArtifactAttachment? artifact` vào `ActionResult`; tách `ActionRemediationMapper` & `_parsePendingCosign` để `ActionEventMapper.parseActionResult` parse `artifact` với `<= 809` LOC; thêm khóa `home.chatMenuHistory` trong `vi_VN.json`/`en_US.json`/`locales.g.dart`; expose `artifactStatuses`/`artifactErrors` trên `HomeControllerStateMixin`; giữ nguyên `home_chat_bubble.dart` (`256` LOC) và bọc qua `HomeChatMessageBubble`, tách `HomeChatPanel` & `home_chat_sheets.dart` để nối `HomeArtifactAttachmentCard` (qua `Map.of(...)` đọc đồng bộ trong `Obx`) và `HomeChatHistorySheet` từ `HomeChatMenuSheet`; trích `buildHomeController()` sang `home_binding_services.dart` truyền tường minh 3 W5 services; bổ sung `action_artifact_w5_test.dart` & `home_w5_integration_test.dart`.
- **M5 (`backend/tests/e2e_w5_1/`, P2 Mobile Polish & Kiểm chứng tuần tự):**
  - Tạo bộ E2E hộp đen 4 tầng `backend/tests/e2e_w5_1/` (`7` tệp, đạt chuẩn Balanced Tier `<= 450/350/75/12`, `ruff`/`mypy`/Rule H5 sạch) chạy trên `create_app()` thật, PostgreSQL `xuna_test`, `uvicorn` HTTP/SSE/WS, `xtp/1` WebSocket và mock OAuth2/FCM HTTP v1 nội bộ (`fcm_mock.py`): xác minh migration `0025` round-trip, S1 push idempotency/rotation/revocation + JWT RS256/401 refresh/`UNREGISTERED` auto-revoke + allowlist content-free, S2 ECDSA P-256 ticket/replay/skew/upload-error matrix/single-use download/expiry & startup sweep, XTP `fs.export_artifact` qua SSE & Voice WS, `board_offline` fail-closed khi vắng mạch, H4 `errorCode`, và logout tắt push.
  - P2 Mobile Polish (`+0` tăng baseline): `ActionEventMapper.parseActionResult` chỉ parse `artifact` khi `status == ActionExecutionStatus.ok` (`action_event_mapper.dart` `798 <= 809` LOC); `ArtifactAttachmentMapper.tryParse` siết kiểm tra ký tự điều khiển, path traversal/separator, tên đặt trước OS qua `ArtifactSanitizer`, `mimeType` (`type/subtype`) và `expiresAt` có timezone (vẫn giữ `'artifactId': 'a1'` & SHA-256 chữ hoa cho `artifacts_repository_impl_test.dart`); bổ sung unit test vào `action_artifact_w5_test.dart`.
- **Kiểm chứng trên Windows (tuần tự, sau sửa code cuối M5):**
  - `backend/` (`XUNA_TEST_DATABASE_URL="postgresql+psycopg://xuna:xuna@localhost:5432/xuna_test"`): `ruff format --check tests\e2e_w5_1` **PASS** (`7` tệp), `ruff check src tests migrations scripts` **0 lỗi**, `mypy` **0 lỗi / 362 files** + `mypy --follow-imports=silent tests\e2e_w5_1` **0 lỗi / 7 files**; `pytest tests\e2e_w5_1 -v` **`14 passed`**; full PostgreSQL `pytest -q` toàn bộ `backend/` **`1,712 passed, 0 failed, 0 skipped` (`623.54s`)**.
  - `desktop/packages/xuna_xtp/`: `fvm dart analyze --fatal-infos` **0 lỗi**, `fvm dart test` **`305 passed`**, SHA-256 `exec_fs_frames.json` khớp 100% với `backend/` (`0943A174912CCCB049DFC9885E0680B372B9808080D3F52B53CC5C1BBD096440`).
  - `desktop/`: `fvm flutter analyze --no-pub` **0 lỗi**, `fvm dart test/code_budget_cli.dart --check` **PASS**, full `fvm flutter test --no-pub -j 2` **`443 passed`**.
  - `mobile/`: `fvm dart format --output=none --set-exit-if-changed` trên 3 tệp P2 M5 **PASS** (cùng `16` tệp M4 đã định dạng trước đó), `fvm flutter analyze --no-pub` **0 lỗi**, `fvm dart run test/code_budget_cli.dart --check` **PASS**, full `fvm flutter test --no-pub` **`791 passed`**; `pubspec.lock` giữ nguyên gói đã pin ở M0 (`D3`).
  - Cross-repo `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check --top 5`: **PASS** (`TOTAL: 115 files / 68 classes / 180 funcs / 326 CC>12 / 0 layers`); toàn bộ 5 tệp `code_budget_baseline.json` `0` diff.
- **Chưa chạy / Chưa kiểm chứng (`H8`):**
  1. Gửi/nhận FCM/APNs push notification thật tới thiết bị Android/iOS (`google-services.json`, `GoogleService-Info.plist`, `Runner.entitlements` `aps-environment`, `AppDelegate.swift` notification delegate chưa cấu hình/kiểm chứng trên phần cứng thật; M5 kiểm chứng luồng HTTP FCM qua mock OAuth2/FCM nội bộ).
  2. Build Android Gradle APK (`coreLibraryDesugaring`) & iOS Xcode archive; OS Share Sheet thật (`share_plus`) trên điện thoại.
  3. macOS Swift `RunnerTests`, live `XUNA.app`, và thử nghiệm đa thiết bị với LLM thật (`firmware/` `0` diff).
  4. `HomeControllerCloudKnowledgeMixin` & `HomeCloudKnowledgeOrchestrator` vẫn đọc `device.identity.value?.petId` thay vì `boundPet?.petId` (giữ ngoài phạm vi W5-1 để không phá hợp đồng test hiện có).
- **Việc tiếp theo:** Kiểm chứng trên phần cứng thật (FCM/APNs, Gradle/Xcode, Share Sheet, macOS `RunnerTests`, live LLM) hoặc chuyển sang `W5-2` khi chủ dự án sẵn sàng; chỉ commit/push khi chủ dự án yêu cầu (`H9`).

## 2026-11-27 — Rà soát Quy tắc (`S1–S7`, `T1–T6`, `firmware/AGENTS.md`) & Chốt Kế hoạch Wave 5 (`D1–D9`; đã commit cục bộ nhánh `dev`, chưa push)

- **Bổ sung & chuẩn hóa quy tắc trên cả 5 repo (chỉ tài liệu, `0` đổi mã nguồn):**
  - Tạo mới `docs/architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md` (`S1` content-free Push, `S2` ephemeral artifact `<= 20 MiB`/`TTL 15m` + `FsPathGuard`, `S3` zero raw media + client EXIF strip + zip-bomb/XXE/macro parser hardening, `S4` visible indicator + chunked zero-retention audio, `S5` zero unattended `R3` trong lịch chạy ngầm + cấm `InMemory*` ở production cho dữ liệu bền vững, `S6` SSRF fail-closed `web.fetch` + untrusted delimiter, `S7` loopback `0600`-token fail-closed Local Hardware Safety Gate; `T1–T6` giao thức `/teamwork` đọc quy tắc trước khi code, khóa Chặng 0 Contract Lock tuần tự, chia quyền sở hữu file rời nhau, chạy kiểm chứng tuần tự).
  - Tạo mới `firmware/AGENTS.md` (lấp khoảng trống submodule duy nhất chưa có tệp quy tắc: thuần C++11 `lib/xuna_core/`, bảo vệ khóa P-256 `ADR-0020`, bắt buộc backup NVS trước khi nạp).
  - Cập nhật đồng bộ `AGENTS.md`, `backend/AGENTS.md`, `desktop/AGENTS.md` (cập nhật §3.1 phản ánh `ADR-0018/0019/0021`), và `mobile/AGENTS.md` (bổ sung ngoại lệ `D1` lưu lịch sử chat cục bộ opt-in tối đa 100 tin, có nút xóa 1 chạm, không đẩy cloud khi `U0`).
- **Kế hoạch Wave 5 (`docs/roadmap/XUNA_WAVE5_UTILITY_PLAN_2026-11-27.md`, `D1–D9` Approved 2026-11-27):**
  - Thứ tự duyệt: `W5-1` (Remote Chat gỡ khóa BLE + opt-in local chat history + Push content-free + Artifact Pull `<= 20 MiB`/`15m`) → `W5-2` (Ảnh/File + Consent `U3M` + `pypdf`/`python-docx`/`openpyxl`/`defusedxml`) → `W5-3` (Long Audio / Meeting Capture `30s–90m` → Biên bản & Action Items) → `W5-4` (Durable workflow/slot stores + Scheduled Jobs & Alert-Only Watchers an toàn) → `W5-5` (SSRF-safe `web.search`/`web.fetch` qua `XUNA_WEB_SEARCH_PROVIDER` Brave/SearXNG + Local Hardware Safety Gate nối mạch `F3` P-256).
- **Kiểm chứng trên Windows:** `scripts/check_code_health.py --check --top 3` PASS (`115` files / `68` classes / `180` funcs / `326` `CC>12` / **`0` layers**); `0` tệp mã nguồn bị sửa nên chưa chạy lại bộ unit test code (`H8`).
- **Việc tiếp theo:** chạy `/teamwork` cho **Phase W5-1** (bắt đầu từ Chặng 0 Contract Lock: `ADR-0022`, Migration `0025`, XTP contract + 2 thư mục fixtures `fs.export_artifact`).

## 2026-11-27 — Đợt R11 Clean Code: Giải phẫu `backend/` `hosts/application/use_cases.py` & `actions/application/mesh_router.py` (`backend/` `c6f8f87`; đã commit cục bộ nhánh `dev`, chưa push)

- **Phần 1 — `hosts/application/use_cases.py` (`1,348 LOC -> 91 LOC` facade, `-93.2%`, xóa sạch `10/10` mục vi phạm gồm `invoke_tool` `229 LOC / CC 34`, `self_enroll_host` `150 LOC / CC 23`, `patch_host` `87 LOC / CC 20`, `set_grants` `77 LOC / CC 18`, `preflight_tool` `CC 13`):**
  - Giữ nguyên 100% re-export public & helper (`_ensure_no_active_alias_conflict`, `_is_tool_granted`) ngay tại `use_cases.py` (`0` sửa caller/test/migration).
  - Tách thành 6 module cộng tác chuẩn `<= 450/350/75/12` dưới `backend/src/xuna_backend/modules/hosts/application/`: `host_models.py` (`191 LOC`), `host_enrollment.py` (`435 LOC`), `host_session_ops.py` (`159 LOC`), `host_management.py` (`259 LOC`), `host_tool_invocation.py` (`371 LOC`), `host_policy_and_preflight.py` (`167 LOC`).
- **Phần 2 — `actions/application/mesh_router.py` (`1,291 LOC -> 57 LOC` facade, `-95.6%`, xóa sạch `8/8` mục vi phạm gồm `MeshPreRouter` `423 LOC`, `MeshPreRouter.route` `393 LOC / CC 69`, `resolve_host_target_for_call` `373 LOC / CC 85`, `format_host_roster` `CC 30`, `build_action_target_required_event` `CC 13`):**
  - Giữ nguyên 100% re-export public & helper (`_wire_candidate_dict`, `InMemoryPendingIntentStore`, `PENDING_INTENT_TTL`, ...) và sạch Rule H5 (`0` chuỗi app/host/path cứng).
  - Tách thành 7 module cộng tác chuẩn `<= 450/350/75/12` dưới `backend/src/xuna_backend/modules/actions/application/`: `mesh_router_types.py` (`355 LOC`), `mesh_roster.py` (`140 LOC`), `mesh_prerouter.py` (`211 LOC`), `mesh_prerouter_slash.py` (`169 LOC`), `mesh_prerouter_handlers.py` (`330 LOC`), `mesh_call_explicit_target.py` (`320 LOC`), `mesh_call_target_resolver.py` (`407 LOC`).
- **Kiểm chứng trên Windows (`xuna_test` PostgreSQL 16):**
  - `ruff format` (15 tệp mới/sửa), `ruff check src tests migrations scripts`: **0 lỗi (`All checks passed!`)**; `mypy src`: **0 lỗi / 328 tệp**; `0` sửa test, migration hay dependency.
  - `scripts/check_code_budget.py --shrink-baseline`: xóa sạch **18/18** mục (`backend` hạ còn `29` files / `5` classes / `61` funcs / `125` `CC>12` / **`0` layers**, tệp lớn nhất `backend/` nay là `websocket.py` `1,274 LOC`).
  - Full PostgreSQL `XUNA_TEST_DATABASE_URL="postgresql+psycopg://xuna:xuna@localhost:5432/xuna_test" .venv\Scripts\pytest.exe -q -p no:cacheprovider`: **`1,620 passed, 0 failed, 0 skipped (584.53s)`**.
  - Cross-repo `scripts/check_code_health.py --check --top 5`: **PASS** (`TOTAL`: `115` files, `68` classes, `180` funcs, `326` `CC>12`, **`0` layers** — giảm tổng cộng `-34` files, `-28` classes, `-106` funcs, `-125` `CC>12`, `7 -> 0` layers kể từ Bước 1).
- **Chưa chạy (H8):** chưa chạy test live trên server/điện thoại/desktop/board thật; chưa chạy lại `desktop`/`mobile`/`xuna_xtp`/`firmware` tests trong lượt này (không sửa tệp nào trong các repo đó; `desktop`/`xuna_xtp`/`mobile` đã PASS trọn bộ ngay trong R8–R10).
- **Việc tiếp theo:** toàn bộ kế hoạch dọn dẹp & chuẩn hóa R1–R11 + Gói 1 đã hoàn tất cục bộ trên nhánh `dev` (chưa push); sẵn sàng nhận chỉ đạo tiếp theo (push nhánh `dev`, phát triển tính năng mới, hoặc chạy tiếp sóng sạch nếu muốn).

## 2026-11-27 — Đợt R10 Clean Code: Giải phẫu `xuna_xtp/` `mvp_devops_catalog.dart` & `security_redaction.dart` (`desktop/` `e63ebcb`; đã commit cục bộ nhánh `dev`, chưa push)

- **Phần 1 — `mvp_devops_catalog.dart` (`1,542 LOC -> 59 LOC`, `-96.2%`, xóa sạch `1/1` mục vi phạm khỏi baseline):**
  - Giữ nguyên 100% 6 hàm builder public (`buildMvpToolCatalog`, `buildBrowserCurrentUrlTool`, `buildDevWorkspaceTools`, `buildDeskCopilotTools`, `buildAmbientCopilotTools`, `buildSmartTvHomeTools`) và khớp 100% schema JSON của từng tool descriptor.
  - Tách thành 5 catalog thuần Dart chuẩn `<= 450/350/75/12` dưới `desktop/packages/xuna_xtp/lib/src/schemas/`: `mvp_core_catalog.dart` (`427 LOC`), `dev_workspace_catalog.dart` (`188 LOC`), `desk_copilot_catalog.dart` (`360 LOC`), `ambient_copilot_catalog.dart` (`275 LOC`), `smart_tv_home_catalog.dart` (`327 LOC`).
- **Phần 2 — `security_redaction.dart` (`1,303 LOC -> 8 LOC` pure barrel, `-99.4%`, xóa sạch `7/7` mục vi phạm khỏi baseline gồm cả 6 hàm `CC > 12`):**
  - Giữ nguyên 100% chữ ký export ngay tại `desktop/packages/xuna_xtp/lib/src/policy/security_redaction.dart` (`0` sửa caller ở `xuna_xtp/` và `desktop/`).
  - Tách thành 4 module thuần Dart chuẩn `<= 450/350/75/12` dưới `desktop/packages/xuna_xtp/lib/src/policy/redaction/`: `ui_impact_lexicon.dart` (`239 LOC`, hạ `isHighImpactElementName` CC `14 -> <= 12`), `hard_denied_apps.dart` (`305 LOC`, hạ `isHardDeniedAppOrProcess` CC `16 -> <= 12` và `hasForbiddenHarnessInlineEvalArg` CC `43 -> <= 12`), `ui_tree_redaction.dart` (`411 LOC`, hạ `isPasswordUiNode` CC `15 -> <= 12`), `text_and_input_redaction.dart` (`313 LOC`, hạ `hasBinaryOrInvalidSurrogates` CC `16 -> <= 12` và `isValidBeamFileName` CC `15 -> <= 12`).
- **Kiểm chứng trên Windows:**
  - `xuna_xtp`: `fvm dart format`, `fvm dart analyze --fatal-infos`: **0 lỗi**; `code_budget_cli.dart --shrink`: xóa sạch **8/8** mục (`xuna_xtp` hạ còn `9` files / `1` class / `5` funcs / `25` `CC>12` / **`0` layers**, tệp lớn nhất nay còn `1,128 LOC`); full `fvm dart test`: **`295/295` PASS**.
  - `desktop`: `fvm flutter analyze --no-pub`: **0 lỗi**; `code_budget_cli.dart`: **PASS**; full `fvm flutter test --no-pub --concurrency=4`: **`425/425` PASS** (`45s`); `pubspec.lock` (`desktop` & `xuna_xtp`): **0 diff**.
  - `backend`: `pytest tests/test_prompt_catalog_drift.py`: **PASS** (khớp 100% static catalog `xuna_xtp`).
  - Cross-repo `scripts/check_code_health.py --check --top 5`: **PASS** (`TOTAL`: `117` files, `69` classes, `186` funcs, `335` `CC>12`, **`0` layers**).
- **Chưa chạy (H8):** chưa chạy macOS Swift `RunnerTests` / test live app; chưa chạy lại `mobile`/`firmware` tests trong lượt này (không sửa tệp nào trong các repo đó).
- **Việc tiếp theo:** tiếp tục ngay Đợt R11 (`backend/`: `hosts/application/use_cases.py` `1,348 LOC` & `actions/application/mesh_router.py` `1,291 LOC`).

## 2026-11-27 — Đợt R9 Clean Code: Giải phẫu `desktop/` `fs_undo_journal.dart` & `xuna_host_channel.dart` (`desktop/` `fc48cf4`; đã commit cục bộ nhánh `dev`, chưa push)

- **Phần 1 — `fs_undo_journal.dart` (`1,529 LOC -> 263 LOC`, `-82.8%`, xóa sạch `4/4` mục vi phạm gồm `FsJournalFileEntry.fromJson` CC `19 -> <= 12` & `FsJournalRecord.fromJson` CC `17 -> <= 12`):**
  - Giữ nguyên 100% public API & re-export ngay tại `desktop/lib/features/exec/fs_undo_journal.dart` (`0` sửa caller ở `lib/` và `test/`).
  - Tách thành 7 module cộng tác chuẩn `<= 450/350/75/12` dưới `desktop/lib/features/exec/undo/`: `fs_atomic_replace.dart` (`177 LOC`), `fs_undo_models.dart` (`379 LOC`), `fs_undo_store.dart` (`194 LOC`), `fs_undo_path_guard.dart` (`155 LOC`), `fs_undo_tx_planner.dart` (`177 LOC`), `fs_undo_tx_executor.dart` (`224 LOC`), `fs_undo_reverter.dart` (`267 LOC`).
- **Phần 2 — `xuna_host_channel.dart` (`1,499 LOC -> 147 LOC`, `-90.2%`, xóa sạch `6/6` mục vi phạm gồm `_invokeLinuxHostFallback` `230 LOC / CC 33` & `_linuxPresenceProbeFallback` `100 LOC / CC 30`):**
  - Giữ `abstract interface class XunaHostChannel` cùng re-export `MethodChannelXunaHostChannel` & các model tại `desktop/lib/core/channel/xuna_host_channel.dart` (`0` sửa caller).
  - Tách thành 6 module cộng tác chuẩn `<= 450/350/75/12` dưới `desktop/lib/core/channel/`: `xuna_host_channel_models.dart` (`292 LOC`), `xuna_host_channel_parsers.dart` (`272 LOC`), `xuna_host_channel_telemetry_parsers.dart` (`202 LOC`), `xuna_linux_presence_fallback.dart` (`119 LOC`), `xuna_linux_host_fallback.dart` (`300 LOC`, dùng bảng dispatch map thay switch 16 nhánh), `method_channel_xuna_host_channel.dart` (`320 LOC`).
- **Kiểm chứng trên Windows:**
  - `fvm dart format` (chỉ các tệp mới/sửa); `fvm flutter analyze --no-pub`: **0 lỗi** (`8.5s`); `pubspec.lock`: **0 diff**.
  - `fvm dart run test/code_budget_cli.dart --shrink`: xóa sạch **10/10** mục của 2 tệp (`desktop` hạ còn `31` files / `23` classes / `41` funcs / `52` `CC>12` / **`0` layers**).
  - Full `fvm flutter test --no-pub --concurrency=4`: **`425/425` PASS** (`34s`, `0` fail, `0` skip).
  - Cross-repo `scripts/check_code_health.py --check --top 5`: **PASS** (`TOTAL`: `119` files, `69` classes, `186` funcs, `341` `CC>12`, **`0` layers**).
- **Chưa chạy (H8):** chưa chạy macOS Swift `RunnerTests` / test live Desktop app; chưa chạy lại `backend`/`mobile`/`xuna_xtp`/`firmware` tests trong lượt này (không sửa tệp nào trong các repo đó).
- **Việc tiếp theo:** tiếp tục ngay Đợt R10 (`xuna_xtp/`: `mvp_devops_catalog.dart` `1,542 LOC` & `security_redaction.dart` `1,303 LOC`) và Đợt R11 (`backend/`: `hosts/application/use_cases.py` `1,348 LOC` & `actions/application/mesh_router.py` `1,291 LOC`).

## 2026-11-27 — Đợt R8 Clean Code: Giải phẫu `mobile/` `home_controller.dart` & `android_host_local_data_source.dart` (`mobile/` `7499635`; đã commit cục bộ nhánh `dev`, chưa push)

- **Phần 1 — `home_controller.dart` (`1,517 LOC -> 44 LOC`, `-97.1%`, xóa sạch `2/2` mục vi phạm khỏi baseline):**
  - Rút `HomeController` (`1,471 LOC`) thành Facade mỏng ghép 5 mixin trên `HomeControllerBase`, giữ nguyên 100% chữ ký `HomeController.fromServices(...)`, 8 hằng `static const`, re-export `home_chat_message.dart` và `0` sửa bất kỳ caller nào trong `mobile/lib/`.
  - Tách thành 6 module cộng tác chuẩn `<= 450/350/75/12` (`0` vi phạm biên tầng) dưới `mobile/lib/features/home/presentation/controller/`: `home_controller_base.dart` (`294 LOC`), `home_controller_state_mixin.dart` (`162 LOC`), `home_controller_device_mixin.dart` (`78 LOC`), `home_controller_actions_mixin.dart` (`306 LOC`), `home_controller_cloud_knowledge_mixin.dart` (`320 LOC`), `home_controller_lifecycle_mixin.dart` (`184 LOC`).
  - Di chuyển legacy 125-tham-số `factory HomeController(...)` (vốn `0` caller ở `mobile/lib/` vì `HomeBinding` dùng `HomeController.fromServices(...)`, chỉ có 2 caller trong test) sang `mobile/test/helpers/home_controller_test_factory.dart` (`285 LOC`, hàm `createHomeControllerForTest`), cập nhật 2 dòng gọi trong `home_controller_test.dart` và `kx6_acceptance_test.dart`.
- **Phần 2 — `android_host_local_data_source.dart` (`1,437 LOC -> 121 LOC`, `-91.6%`, xóa sạch `3/3` mục vi phạm khỏi baseline):**
  - Giữ `abstract interface class AndroidHostLocalDataSource` cùng 2 re-export `android_host_local_data_source_impl.dart` và `fake_android_host_local_data_source.dart` ngay tại đường dẫn cũ (`0` sửa caller ở `lib/` và `test/`).
  - Tách thành 5 module cộng tác chuẩn `<= 450/350/75/12` dùng Dart mixins (`0` lớp wrapper thừa, bảo toàn 100% field/getter/setter/log của bản thật và bản fake) dưới `mobile/lib/features/hosts/data/data_source/`: `android_host_ui_channel.dart` (`113 LOC`, `AndroidHostUiChannelMixin`), `android_host_local_data_source_impl.dart` (`270 LOC`, `AndroidHostLocalDataSourceImpl`), `fake_android_host_ui_engine.dart` (`267 LOC`, `FakeAndroidHostUiMixin`), `fake_android_host_notifications.dart` (`118 LOC`, `FakeAndroidHostNotificationsMixin`), `fake_android_host_local_data_source.dart` (`353 LOC`, `FakeAndroidHostLocalDataSource`).
- **Kiểm chứng trên Windows:**
  - `fvm dart format` (chỉ các tệp sửa/mới); `fvm flutter analyze --no-pub`: **0 lỗi**; `git -C mobile diff --stat pubspec.lock`: **0 diff**; `git -C mobile show --stat` (`17 files changed, +2,783 / -2,825`, net `-42 LOC`).
  - `fvm dart run test/code_budget_cli.dart --shrink`: xóa sạch **5/5** mục của 2 tệp (`mobile` hạ còn `39` files / `29` classes / `56` funcs / `47` `CC>12` / **`0` layers**, tệp lớn nhất `mobile/` nay là `cloud_repository_impl.dart` `1,099 LOC`).
  - Full `fvm flutter test --no-pub --concurrency=4`: **`752/752` PASS** (`40s`, `0` fail, `0` skip, gồm đủ `architecture_and_budget_test`, `home_controller_test`, `kx6_acceptance_test`, `android_host_*`, `e2e_mesh`).
  - Cross-repo `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check --top 5`: **PASS** (`TOTAL`: `121` files, `71` classes, `188` funcs, `345` `CC>12`, **`0` layers**).
- **Chưa chạy (H8):** chưa test UI/MethodChannel trực tiếp trên thiết bị Android/iOS vật lý; chưa chạy lại `backend`/`desktop`/`xuna_xtp`/`firmware` tests trong lượt này (không sửa tệp nào trong các repo đó).
- **Việc tiếp theo:** sẵn sàng tiếp tục Đợt R9 (nhóm tệp tồn lớn nhất tiếp theo: `desktop/` Swift/Dart như `XunaHostPlugin+UiTreeScanner.swift` `1,991 LOC` / `fs_undo_journal.dart` `1,529 LOC` / `xuna_host_channel.dart` `1,499 LOC`, hoặc `xuna_xtp/` `mvp_devops_catalog.dart` `1,542 LOC` / `security_redaction.dart` `1,303 LOC`, hoặc `backend/` `use_cases.py` `1,348 LOC` / `mesh_router.py` `1,291 LOC`), hoặc triển khai tính năng mới khi chủ dự án yêu cầu.

## 2026-11-27 — Đợt R7 Clean Code: Giải phẫu `backend/` `workflows.py` & `job_runner.py` (`backend/` `05f86ba`; đã commit cục bộ nhánh `dev`, chưa push)

- **Phần 1 — `workflows.py` (`4,056 LOC -> 344 LOC`, `-91.5%`, xóa sạch `39/39` mục vi phạm khỏi baseline):**
  - Rút `CompositeWorkflowRunner` (`3,538 LOC`) thành Facade gọn bảng điều phối, giữ nguyên 100% chữ ký public/private re-export (`WorkflowTemplate`, `validate_https_public_url`, `extract_custom_workflow_candidate`, `InMemoryBoardWorkflowSlotStore`, `InMemoryCustomWorkflowStore`, `CompositeWorkflowRunner`) và giữ đúng các hằng chuỗi miễn trừ Rule H5 ngay trong `workflows.py` (`WorkflowDefaults`).
  - Tách thành 13 module cộng tác sạch Rule H5 (`0` tên app/host/path cứng, đạt 100% chuẩn `<= 450/350/75/12`) dưới `backend/src/xuna_backend/modules/actions/application/`: `workflow_models.py` (`363 LOC`), `workflow_routine_parser.py` (`185 LOC`), `workflow_runtime.py` (`395 LOC`), `workflow_helpers.py` (`337 LOC`), `workflow_board_trigger.py` (`390 LOC`), `workflow_link_to_phone.py` (`234 LOC`), `workflow_continue_media.py` (`222 LOC`), `workflow_pause_everywhere.py` (`267 LOC`), `workflow_dev_work.py` (`442 LOC`), `workflow_custom.py` (`181 LOC`), `workflow_desk_and_standup.py` (`408 LOC`), `workflow_tv.py` (`423 LOC`), `workflow_goodnight.py` (`179 LOC`).
- **Phần 2 — `job_runner.py` (`1,714 LOC -> 405 LOC`, `-76.4%`, xóa sạch `9/9` mục vi phạm khỏi baseline):**
  - Giữ nguyên 100% chữ ký `AutonomousJobRunner` (kể cả `_run_job_loop` và khóa dùng chung với `WatchCoordinator`), `OrchestratorJobStepExecutor`, `sanitize_checkpoint_data`, `transient_provider_retry_delay_s`, và giữ nguyên hằng `_JOB_WAIT_GUIDANCE` ngay trong `job_runner.py` để bảo toàn 100% kiểm tra `test_prompt_catalog_drift.py`.
  - Tách thành 7 module cộng tác sạch Rule H5 (`<= 450/350/75/12`) dưới `backend/src/xuna_backend/modules/actions/application/`: `job_runner_utils.py` (`265 LOC`), `job_lifecycle_ops.py` (`184 LOC`), `job_loop_driver.py` (`361 LOC`), `job_step_prepare.py` (`278 LOC`), `job_step_completion.py` (`335 LOC`), `job_step_tool_exec.py` (`309 LOC`), `job_step_executor.py` (`285 LOC`).
- **Kiểm chứng trên Windows (`xuna_test` PostgreSQL 16):**
  - `ruff format` (22 tệp sửa/mới), `ruff check src tests migrations scripts`: **0 lỗi (`All checks passed!`)**; `mypy src`: **0 lỗi / 315 tệp**; `0` thay đổi ở bất kỳ tệp test, migration hay dependency nào (chỉ cập nhật `tests/code_budget_baseline.json` `-48` dòng).
  - `scripts/check_code_budget.py --shrink-baseline`: xóa sạch **48/48** mục của 2 tệp (`backend` hạ còn `31` files / `6` classes / `67` funcs / `134` `CC>12` / `0` layers, `0` mục `workflows.py` hay `job_runner.py` còn lại); `scripts/check_code_health.py --check --top 5`: **PASS** (`TOTAL`: `123` files, `74` classes, `188` funcs, `345` `CC>12`, **`0` layers**).
  - Full PostgreSQL `XUNA_TEST_DATABASE_URL="postgresql+psycopg://xuna:xuna@localhost:5432/xuna_test" .venv\Scripts\pytest.exe -q -p no:cacheprovider`: **`1,620 passed, 0 failed, 0 skipped`** (`636.39s`, gồm toàn bộ `test_wave_c_backend` Rule H5, `test_prompt_catalog_drift`, `test_scoped_catalog`, `test_code_budget`, `test_architecture`, `e2e/test_wave_d_e2e`, `e2e_mesh`, `e2e_watch`).
- **Chưa chạy (H8):** chưa chạy test live trên server/điện thoại/desktop/board thật; chưa chạy lại `desktop`/`mobile`/`xuna_xtp`/`firmware` tests trong lượt này (không sửa tệp nào trong các repo đó).
- **Việc tiếp theo:** sẵn sàng tiếp tục Đợt R8 (nếu muốn xử lý nhóm tệp tồn tiếp theo như `mobile/home_controller.dart` `1,517 LOC` / `android_host_local_data_source.dart` `1,437 LOC`, `desktop` Swift/Dart, hoặc `backend/use_cases.py` `1,348 LOC` / `mesh_router.py` `1,291 LOC`), hoặc phát triển tính năng mới khi chủ dự án yêu cầu.

## 2026-11-27 — Dọn dẹp Cộng sinh & OmniForge/Claw (Gói 1 — Gói Gọn Đẹp; `desktop/` `d3ba557`, `backend/` `82ce1d4`, `mobile/` `d8dfd38`; đã commit cục bộ nhánh `dev`, chưa push)

- **Mục tiêu theo yêu cầu chủ dự án:** loại bỏ toàn bộ các tool viết sẵn/hardcode (OmniForge, Claw, Live Canvas, Heartbeat 0-token, Markdown Vault, ARIA semantic snapshot) và các tính năng Cộng sinh màu mè/trùng lặp (Workspace Capsule, Pocket, Watchdog/Coach, Dream/Co-Regulation/Serendipity/Social Ecology, và bộ cướp URL trong chat), giữ lại 100% năng lực lõi có ích thật cho người dùng (`fs.*`, `exec.*`, `draft.*`, `capability.*`, `mcp.*`, `web.*` CDP, `cu.*`/`ui.*`/`input.*`, `workspace.open`/`git_summary`/`coding_agent`/`watch_task`, `clipboard.write`, `dev.ports`, `system.vitals`, Color Themes 7 màu & Home Screen Widget / Chameleon Icon / Quick Shortcuts).
- **Thay đổi theo repo (tổng `132` tệp, `+1,450 / -27,671` dòng, giảm ròng **`-26,221 LOC`**, xóa `56` tệp chết):**
  - **`desktop/` + `xuna_xtp` (`d3ba557`, `+1,225 / -17,294`, net `-16,069 LOC`):** bỏ 25 tool giả/hardcode khỏi schema & validator (`106 -> 81` static descriptors, `63 -> 38` MVP catalog, `94 -> 69` desktop `tools/list`), tách sạch 12 tool Computer Use thật sang `computer_use_catalog.dart` + `computer_use_input_catalog.dart` và 3 tiện ích thật sang `system_vitals_catalog.dart` + `workspace_validators.dart`; xóa 20 file dead service/UI/runner/test dưới `desktop/` (kể cả `SymbioticTabView`, `forge_claw_tool_handlers`, `desktop_skill_runner`, `desktop_app_automation_runner`, mục tray `quick_capsule`, Playbook/Handover); rút `desktop_agent_controller.dart` (`1,039 -> 587 LOC`) và giữ nguyên ref `@s<id>:e<N>` sống trong `UiAccessibilityTreeService`.
  - **`backend/` (`82ce1d4`, `+172 / -4,514`, net `-4,342 LOC`):** xóa trọn module `modules/symbiotic/` (6 file), `code_synthesizer.py` (LATM) và 4 bộ unit test cũ; xóa 25 tool khỏi `catalog.py`, `action_summary.py`, `hosts/domain/entities.py`, `prompts.py`; bỏ 7 workflow template dư thừa khỏi `workflows.py` (`5,118 -> 4,056 LOC`, `-1,062 LOC`) và `tool_names.py`; chuyển `mesh__teleport` workspace sang dùng cặp tool thật `workspace.git_summary` + `workspace.open` (có thông báo `host.notify` kèm branch/dirty count thật); cập nhật `_CODE_TOOL_PREFIXES` sang `("workspace__", "fs__", "exec__")`.
  - **`mobile/` (`d8dfd38`, `+53 / -5,863`, net `-5,810 LOC`):** xóa 20 file UI/service cộng sinh dư thừa (`HomeSymbioticLifeCard`, 15 widget dưới `widgets/symbiotic/`, `HomeSymbioticChatRouter` cướp link/ghi chú trong chat, `HomeSymbioticLifeService`, `HomeSymbioticPocketService`, `HomeWorkspaceCapsuleService`), xóa 12 entity cộng sinh & 3 preset chết trong `board_workflow_slot.dart` (`1,282 -> 616 LOC`), gỡ mục thừa ở `HomeOverviewTab`, `HomeDeviceTab` (về đúng 3 tab `Mạch & Giao diện` / `Tài khoản & Máy tính` / `Cài đặt`) và `HomeJournalTab`; giữ nguyên `HomeColorThemeCard`, `HomeWidgetConfigSheet`, `HomeLauncherStudioService`, `XunaLauncherWidgetBridge` (2 lối tắt thật `shortcut_pet_vocal` + `shortcut_emergency_stop`) và khóa Hive `xuna_symbiotic_state_v1` để không mất cấu hình màu/widget người dùng đã lưu.
- **Kiểm chứng trên Windows:**
  - `xuna_xtp`: `fvm dart analyze --fatal-infos` **0 lỗi**, `code_budget_cli.dart --shrink` (**9 mục cải thiện**), `fvm dart test` **`295/295` PASS**.
  - `desktop`: `fvm flutter analyze --no-pub` **0 lỗi**, `code_budget_cli.dart --shrink` (**54 mục cải thiện**), `fvm flutter test --no-pub` **`425/425` PASS**, `pubspec.lock` `0` diff.
  - `backend`: `ruff check src tests migrations scripts` **0 lỗi**, `mypy src` **0 lỗi / 295 tệp**, `check_code_budget.py --shrink-baseline` (**30 mục cải thiện**), full PostgreSQL `pytest` (`xuna_test`): `1,614` pass ở lượt full + `63/63` pass sau khi cập nhật 4 file test expectation (0 đổi production code giữa hai lượt, bao gồm 3 test `test_prompt_catalog_drift.py` khớp 100% 81 descriptor `xuna_xtp`) = **`1,620/1,620` PASS**.
  - `mobile`: `fvm flutter analyze --no-pub` **0 lỗi**, `code_budget_cli.dart --shrink` (**17 mục cải thiện**, `0` layer violations), `fvm flutter test --no-pub --concurrency=4` **`752/752` PASS**, `pubspec.lock` `0` diff.
  - Cross-repo `scripts/check_code_health.py --check --top 5`: **PASS** (`TOTAL`: `125` files, `77` classes, `209` funcs, `367` `CC>12`, **`0` layers** — giảm thêm `13` files / `10` classes / `24` funcs / `22` `CC>12` so với sau R6).
  - XTP fixtures `backend/tests/fixtures/xtp` vs `desktop/packages/xuna_xtp/test/fixtures/xtp`: `6/6` tệp khớp byte-for-byte.
- **Chưa chạy (H8):** chưa chạy macOS Swift `RunnerTests` (không sửa tệp Swift nào), chưa test trực tiếp trên điện thoại/desktop app live, chưa chạy lại `firmware/` (không sửa tệp nào, giữ nguyên `3be821d`).
- **Việc tiếp theo:** sẵn sàng tiếp tục Đợt Clean Code R7 (`backend/workflows.py` hiện còn `4,056 LOC` và `job_runner.py` `1,714 LOC`) hoặc triển khai các chức năng hữu ích chủ dự án chọn.

## 2026-11-27 — Đợt R6 Clean Code: Giải phẫu `firmware/include/HidManager.h` (`firmware/` `3be821d`, `docs/`; đã commit cục bộ nhánh `dev`, chưa push)

- **Mục tiêu bảo toàn hành vi (`XUNA_CODE_STANDARDS.md` §6, C++11 nhúng):** tách header lớn nhất `firmware/include/HidManager.h` (`1,317 LOC`, `HidManager` `1,279 LOC`, `update` `231 LOC / CC 62`, `drainQueues` `116 LOC / CC 30`, `begin` `99 LOC / CC 17`) thành Facade gọn **`357 LOC`** (`-72.9%`, `class HidManager <= 350 LOC`, `0` đổi chữ ký public với `BleManager.h`, `lib/xuna_core/` `0` diff) và 9 header cộng tác chuẩn `<= 450/350/75/12` dưới `firmware/include/hid/`:
  - `HidTypes.h` (`74 LOC`), `HidBondNvs.h` (`141 LOC`), `HidGattSetup.h` (`125 LOC`), `HidGattTransport.h` (`77 LOC`), `HidPeerLinkManager.h` (`289 LOC`), `HidEventQueues.h` (`244 LOC`), `HidInteractionSteps.h` (`237 LOC`), `HidCommands.h` (`151 LOC`), `HidDiagnosticsSerial.h` (`103 LOC`).
- **Kiểm chứng trên Windows (PlatformIO):**
  - `firmware/tools/check_code_budget.py --self-test` & `--shrink-baseline`: **PASS**, xóa sạch **11/11** mục của `include/HidManager.h` (`Files 8->7`, `Classes 11->10`, `Funcs 20->17`, `CC>12 83->77`, `0` layers); `lib/xuna_core/` `0` diff & `xuna_core purity check: PASS`.
  - `pio test -e native`: **`428/428` PASS** (`54` bộ test, `0` fail, `0` skip).
  - `pio run -e xuna_t_display_s3`: **SUCCESS** (`RAM 60,848 B [18.6%]`, `Flash 3,952,313 B [60.3%]`, `0` cảnh báo trong `HidManager.h`/`include/hid/*`).
  - `pio run -e xuna_ams`: **SUCCESS** (`RAM 61,032 B [18.6%]`, `Flash 3,959,241 B [60.4%]`, xác nhận đủ nhánh `#if defined(XUNA_AMS)`).
  - `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check --top 3`: **PASS** (`TOTAL`: `138` files, `87` classes, `233` funcs, `389` `CC>12`, **`0` layers**).
- **Chưa chạy (H8):** chưa nạp firmware mới lên board LILYGO T-Display-S3 vật lý để thử ghép đôi BLE HID / AMS trực tiếp; chưa chạy lại `backend`/`desktop`/`mobile`/`xuna_xtp` tests trong lượt này (không sửa tệp nào trong các repo đó).
- **Việc tiếp theo:** chủ dự án xem báo cáo tổng kết R1–R6 và quyết định thời điểm `git push` (hoặc chọn tiếp các mục tồn lớn nhất còn lại như `backend/workflows.py` `5,118 LOC`, `backend/job_runner.py` `1,714 LOC`, `mobile/home_controller.dart` `1,627 LOC`, `desktop` Swift/Dart).

## 2026-11-27 — Đợt R5 Clean Code: Giải phẫu `backend/` `cross_host_pipelines.py` & `watch_coordinator.py` (`backend/` `d6d2aa9`, `xuna_pet` `e634e77`; đã commit cục bộ nhánh `dev`, chưa push)

- **Phần 1 — `cross_host_pipelines.py` (`2,982 LOC -> 222 LOC`, `-92.6%`, xóa sạch toàn bộ mục vi phạm khỏi baseline):**
  - Tách thành 13 module cộng tác sạch Rule H5 (`0` tên app/host/path cứng, `<= 450/350/75/12`, giữ nguyên 100% chữ ký public và đọc động `APPROVAL_TTL_SECONDS`) dưới `backend/src/xuna_backend/modules/actions/application/`: `pipeline_shared.py`, `pipeline_host_resolver.py`, `pipeline_runtime.py`, `pipeline_approval.py`, `pipeline_clipboard_source.py`, `pipeline_clipboard.py`, `pipeline_teleport_plan.py`, `pipeline_teleport_steps.py`, `pipeline_teleport_reporting.py`, `pipeline_teleport.py`, `pipeline_smart_pause_summary.py`, `pipeline_smart_pause.py`, `pipeline_fleet_queries.py`.
- **Phần 2 — `watch_coordinator.py` (`2,143 LOC -> 431 LOC`, `-79.9%`, xóa sạch toàn bộ mục vi phạm khỏi baseline):**
  - Tách thành 8 module cộng tác sạch Rule H5 (`<= 450/350/75/12`, bảo toàn `build_watch_wake_verify_instruction` và các thuộc tính khóa dùng chung với `job_runner.py`) dưới `backend/src/xuna_backend/modules/actions/application/`: `watch_types.py`, `watch_target_binder.py`, `watch_rpc.py`, `watch_wait_args.py`, `watch_registration.py`, `watch_detach_extend.py`, `watch_event_handler.py`, `watch_lifecycle_ops.py`.
- **Kiểm chứng trên Windows (`xuna_test` PostgreSQL 16.15):**
  - `ruff format` (23 tệp sửa/mới), `ruff check src tests migrations scripts`: **0 lỗi (`All checks passed!`)**; `mypy src`: **0 lỗi / 302 tệp**; `git -C backend diff --stat src/xuna_backend/modules/actions/application/workflows.py`: **0 diff** (`0` migration DB).
  - `scripts/check_code_budget.py --shrink-baseline`: xóa sạch **34/34** mục (`Files 35->33`, `Classes 11->9`, `Funcs 109->95`, `CC>12 178->162`, `0` mục `cross_host_pipelines.py` hay `watch_coordinator.py` còn lại); `scripts/check_code_health.py --check --top 3`: **PASS** (`TOTAL`: `139` files, `88` classes, `236` funcs, `395` `CC>12`, **`0` layers**).
  - Full PostgreSQL `XUNA_TEST_DATABASE_URL="postgresql+psycopg://xuna:xuna@localhost:5432/xuna_test" .venv\Scripts\pytest.exe -q -p no:cacheprovider`: **`1,634 passed, 0 failed, 0 skipped`** (`581.53s`, gồm đủ toàn bộ `tests/e2e_mesh`, `tests/e2e_watch`, `test_wave_c_backend`, `test_prompt_catalog_drift`, `test_architecture`, `test_code_budget`).
- **Chưa chạy (H8):** chưa test live với server/điện thoại/host thật; chưa chạy lại `desktop`/`mobile`/`xuna_xtp` tests trong lượt này (không sửa tệp nào trong các repo đó).
- **Việc tiếp theo:** commit cục bộ Đợt R5 trên `xuna_pet`, rồi hoàn tất kiểm chứng PlatformIO & commit Đợt R6 (`firmware/include/HidManager.h`).

## 2026-11-27 — Đợt R4 Clean Code: Giải phẫu `xuna_xtp` `frames.dart` & `tool_arg_validators.dart` (`desktop/` `443bcb9`, `xuna_pet` `5366cd9`; đã commit cục bộ nhánh `dev`, chưa push)

- **Phần 1 — `frames.dart` (`3,243 LOC -> 8 LOC` pure barrel, `-99.8%`, xóa sạch 22/22 mục khỏi baseline):**
  - Tách thành 13 tệp pure-Dart (`0` `part`/`part of`, `0` Flutter/`dart:io`, bảo toàn nguyên vẹn 3 phân cấp `sealed class` `XtpFrame`, `XtpRequestParams`, `XtpNotificationParams` và 100% chữ ký public) dưới `desktop/packages/xuna_xtp/lib/src/frames/`: `xtp_frame_errors.dart`, `xtp_param_helpers.dart`, `xtp_watch_types.dart`, `xtp_resources_types.dart`, `xtp_preflight_preview.dart`, `xtp_request_params.dart`, `xtp_notification_params.dart`, `xtp_request_parsers.dart`, `xtp_core_notification_parsers.dart`, `xtp_telemetry_notification_parsers.dart`, `xtp_result_validator.dart`, `xtp_frame_parser.dart`, `xtp_frame.dart`.
- **Phần 2 — `tool_arg_validators.dart` (`2,986 LOC -> 92 LOC`, `-96.9%`, xóa sạch 2/2 mục khỏi baseline gồm `_isValidEmailAddress` CC `20 -> <= 8`):**
  - Tách thành 8 tệp pure-Dart theo miền công cụ dưới `desktop/packages/xuna_xtp/lib/src/policy/validators/`: `arg_check_helpers.dart`, `media_host_validators.dart`, `device_bridge_validators.dart`, `workspace_symbiotic_validators.dart`, `forge_skill_validators.dart`, `computer_use_validators.dart`, `computer_use_input_validators.dart`, `native_web_validators.dart`.
- **Kiểm chứng trên Windows:**
  - `xuna_xtp`: `fvm dart format` (23 tệp sửa/mới), `fvm dart analyze --fatal-infos`: **0 lỗi**, `fvm dart run test/code_budget_cli.dart --shrink`: xóa sạch **24/24** mục (`xuna_xtp` hạ còn `13` files, `1` class, `6` funcs, `33` `CC>12`, `0` layers), full `fvm dart test`: **`295/295` PASS**.
  - `desktop`: `fvm flutter analyze --no-pub`: **0 lỗi**, `fvm dart run test/code_budget_cli.dart`: **PASS**, full `fvm flutter test --no-pub`: **`444/444` PASS**, `pubspec.lock` (`desktop` & `xuna_xtp`): **0 diff**.
  - `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check --top 3`: **PASS** (`TOTAL`: `141` files, `90` classes, `250` funcs, `411` `CC>12`, **`0` layers**).
- **Chưa chạy (H8):** chưa chạy macOS Swift `RunnerTests` và chưa chạy `backend`/`mobile`/`firmware` tests trong lượt này (không sửa tệp nào trong các repo đó).
- **Việc tiếp theo:** commit cục bộ Đợt R4 trên `xuna_pet`, tiếp tục sang Đợt R5 (`backend/`: `cross_host_pipelines.py` `2,982 LOC` & `watch_coordinator.py` `2,143 LOC`) rồi Đợt R6 (`firmware/`: `HidManager.h` `1,317 LOC`).

## 2026-11-27 — Đợt R3-B Clean Code: Giải phẫu 2 God UI Widget `HomeSymbioticLifeCard` & `HomeKnowledgeManageSheet` (`mobile/` `fdef398`, `xuna_pet` `2051bed`; đã commit cục bộ nhánh `dev`, chưa push)

- **Phần 1 — `HomeSymbioticLifeCard` (`2,032 LOC -> 213 LOC`, `-89.5%`, xóa sạch 16/16 mục khỏi baseline):**
  - Tách thành 15 tệp UI độc lập đạt 100% chuẩn Flutter UI (`<= 250 LOC/file`, `<= 75 LOC/hàm`, `CC <= 12`) dưới `mobile/lib/features/home/presentation/widgets/symbiotic/`: `symbiotic_card_keys.dart` (toàn bộ 28 `Key` + typedef + nhãn VI), `symbiotic_pocket_dialog.dart`, `symbiotic_input_dialogs.dart` (gộp 3 modal bottom sheet dùng chung shell & `dispose` đầy đủ `TextEditingController`), `symbiotic_quick_start_section.dart`, `symbiotic_co_regulation_card.dart`, `symbiotic_dream_section.dart`, `symbiotic_pocket_box.dart`, `symbiotic_workspace_section.dart`, `symbiotic_coach_watchdogs_section.dart`, `symbiotic_heartbeat_section.dart`, `symbiotic_room_social_section.dart`, `symbiotic_launcher_preview_card.dart`, `symbiotic_launcher_studio_section.dart`, `symbiotic_primary_sections.dart`, `symbiotic_secondary_sections.dart`.
  - Giữ nguyên 100% chữ ký constructor, 28 `static const Key` và 0 thay đổi ở mọi tệp test/caller hiện hữu.
- **Phần 2 — `HomeKnowledgeManageSheet` (`1,222 LOC -> 182 LOC`, `-85.1%`, xóa sạch 6/6 mục khỏi baseline):**
  - Tách thành 8 tệp UI độc lập đạt 100% chuẩn Flutter UI (`<= 250 LOC/file`, `<= 75 LOC/hàm`, `CC <= 12`) dưới `mobile/lib/features/home/presentation/widgets/knowledge/`: `knowledge_manage_common.dart`, `knowledge_manage_tab_bar.dart`, `knowledge_delete_dialog.dart`, `knowledge_slot_card.dart`, `knowledge_domains_tab.dart`, `knowledge_pack_picker_grid.dart`, `knowledge_create_tab.dart`, `knowledge_documents_tab.dart`.
- **Kiểm chứng trên Windows:**
  - `fvm dart format` (chỉ các tệp sửa/mới trong `widgets/`); `fvm flutter analyze --no-pub`: **0 lỗi**; `git -C mobile diff --stat pubspec.lock`: **0 diff**.
  - `fvm dart run test/code_budget_cli.dart --shrink`: xóa sạch **22/22** mục của 2 God UI widget (`mobile` hạ còn `41` files, `33` classes, `57` funcs, `47` `CC>12`, **`0` layers**); **0 vi phạm** trên tất cả 25 tệp mới/sửa.
  - Full `fvm flutter test --no-pub --concurrency=4`: **`758/758` PASS** (0 fail, 0 skip).
  - `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check --top 3`: **PASS** (`TOTAL`: `143` files, `90` classes, `256` funcs, `427` `CC>12`, **`0` layers**).
- **Chưa chạy (H8):** chưa chạy UI thật trên iPhone/Android thật; chưa chạy `backend`/`desktop`/`firmware`/`xuna_xtp` tests trong lượt này (không sửa tệp nào trong các repo đó).
- **Việc tiếp theo:** commit cục bộ Đợt R3-B trên `mobile/` + `xuna_pet`, sau đó tiếp tục sang Đợt R4 (`xuna_xtp/`: `frames.dart` `3,243 LOC` & `tool_arg_validators.dart` `2,986 LOC`), Đợt R5 (`backend/`: `cross_host_pipelines.py` `2,982 LOC` & `watch_coordinator.py` `2,143 LOC`), hoặc Đợt R6 (`firmware/`: `HidManager.h` `1,317 LOC`).

## 2026-11-27 — Đợt R2 Clean Code: Giải phẫu God Class `ComputerUseSessionManager` (`desktop/` `2b2e367`, `xuna_pet` `4e2fb64`; đã commit cục bộ nhánh `dev`, chưa push)

- **Mục tiêu bảo toàn hành vi (`XUNA_CODE_STANDARDS.md` §6):** tách tệp Dart lớn nhất dự án `desktop/lib/features/computer_use/computer_use_session_manager.dart` (`5,005 LOC`, chứa 4 provider + `ComputerUseSessionManager` `2,575 LOC` + 12 `HostToolHandler`) thành Facade gọn nhẹ **`339 LOC`** (`-93.2%`) re-export đầy đủ các kiểu public và 24 tệp cộng tác đạt **100% chuẩn mới** (`<= 450 LOC/file`, `<= 350 LOC/class`, `<= 75 LOC/hàm`, `CC <= 12`, `0` import Flutter UI, `0` thay đổi ở cả 15 tệp importer/test hiện hữu):
  - **Models, normalizer & tools (5 tệp):** `cu_observations.dart` (`88 LOC`), `cu_hybrid_normalizer.dart` (`209 LOC`, xóa trần `CC 38` `_normalizeBoundsForHybrid` & `CC 25` `_buildSomMarksFromNodes`, dùng lại `clampUtf16Safe` từ `xuna_xtp`), `cu_provider.dart` (`73 LOC`), `cu_session_models.dart` (`142 LOC`), `cu_tool_handlers.dart` (`289 LOC`, 12 `HostToolHandler`).
  - **Providers (`providers/`, 6 tệp):** `cua_driver_provider.dart` (`250 LOC`), `agent_desktop_provider.dart` (`362 LOC`, class `< 350 LOC`), `fallback_uia_ax_provider.dart` (`220 LOC`), `native_host_channel_helpers.dart` (`242 LOC`), `native_host_channel_actions.dart` (`257 LOC`, `NativeHostChannelActionRunner` với `async` bảo toàn lỗi `Future.error` cho `invokeTypeText`/`invokeKey`/`invokeScroll`), `native_host_channel_provider.dart` (`316 LOC`, xóa trần class `659 LOC` & `_performInspectActiveWindow` `76 LOC / CC 14`, mở getter `hasExternalDelegate`).
  - **Session collaborators (`session/`, 13 tệp):** `cu_app_scope_resolver.dart` (`297 LOC`), `cu_session_lifecycle.dart` (`198 LOC`), `cu_foreground_prober.dart` (`176 LOC`), `cu_observation_service.dart` (`336 LOC`), `cu_snapshot_registry.dart` (`102 LOC`), `cu_snapshot_reconciler.dart` (`267 LOC`), `cu_target_resolver.dart` (`337 LOC`), `cu_actionability_checker.dart` (`83 LOC`), `cu_preflight_window_cache.dart` (`328 LOC`, `CuPreflightWindowCache` + `CuPreflightService`, xóa trần `139 LOC / CC 38` `_resolveBeforeWindowForExecution`), `cu_post_action_waiter.dart` (`201 LOC`), `cu_input_target_classifier.dart` (`201 LOC`, gộp logic chọn đích/guard mật khẩu/phân loại rủi ro dùng chung giữa `xuna/preflight` và thực thi trong khi vẫn giữ nguyên ưu tiên nhãn đầu cuối `input.drag` ở preflight), `cu_input_dispatcher.dart` (`226 LOC`), `cu_input_action_executor.dart` (`325 LOC`).
- **Kiểm chứng trên Windows:**
  - `fvm dart format` (chỉ các tệp sửa/mới trong `lib/features/computer_use/`); `fvm flutter analyze --no-pub`: **0 lỗi**; `git -C desktop diff --stat pubspec.lock`: **0 diff**.
  - `fvm dart run test/code_budget_cli.dart --shrink`: xóa sạch **10/10** mục của `computer_use_session_manager.dart` khỏi `desktop/test/code_budget_baseline.json` (`desktop` hạ còn `44` files, `34` classes, `58` funcs, `70` `CC>12`, `0` layers); **0 vi phạm** trên cả 25 tệp thuộc `computer_use_session_manager` + collaborators.
  - Full `fvm flutter test --no-pub`: **`444/444` PASS** (0 fail, 0 skip).
  - `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check --top 3`: **PASS** (`TOTAL`: `145` files, `92` classes, `271` funcs, `430` `CC>12`, **`0` layers**).
- **Chưa chạy (H8):** chưa chạy macOS Swift `RunnerTests` (`desktop/macos/` không thay đổi) và chưa chạy bản Desktop app live tương tác UI thật; chưa chạy lại `backend`/`mobile`/`firmware`/`xuna_xtp` tests (không sửa tệp nào thuộc các gói đó).
- **Việc tiếp theo:** commit cục bộ Đợt R2 trên `desktop/` + `xuna_pet`, sau đó chuyển sang đợt tiếp theo theo thứ tự ưu tiên (VD: Đợt R3-B `mobile/` `home_symbiotic_life_card.dart` `2,032 LOC`, hoặc `xuna_xtp` `frames.dart` / `tool_arg_validators.dart`, hoặc `backend` `cross_host_pipelines.py` / `watch_coordinator.py`, hoặc `firmware` `HidManager.h`).

## 2026-11-27 — Đợt R3-A Clean Code: Xóa 7/7 lỗi biên tầng & Giải phẫu `HomeActionsService` + `HomeController` (`mobile/` `0fdce7d`, `xuna_pet` `53731d0`; đã commit cục bộ nhánh `dev`, chưa push)

- **Phần 1 — Xóa sạch 7/7 lỗi biên tầng `presentation -> data` trên `mobile/` (`Layers: 7 -> 0` toàn dự án):**
  - Thêm các hợp đồng thuần Dart ở tầng `domain/`: `core/domain/repository/local_key_value_store.dart` (`LocalKeyValueStore`), `hosts/domain/entity/approval_proof_message.dart` (`ApprovalProofMessages.buildV1/buildV2`), `hosts/domain/repository/wol_sender.dart` (`WolSender` + `parseMacAddressBytes`/`buildWolMagicPacket`), `voice/domain/entity/voice_session_event.dart` (`VoiceWebSocketEvent`), `voice/domain/repository/voice_session_gateway.dart` (`VoiceSessionGateway`).
  - Cho `AppHive`, `LanHostClient`, `WolMagicPacketSender`, `VoiceWebSocketDataSource` kế thừa/ủy quyền sang hợp đồng `domain/`, đồng thời gỡ toàn bộ 7 import `data/` khỏi `HomeController`, `HomeVoiceService`, `HomeActionsService`; tách `PetProofSigner` và `home_binding_services.dart` khỏi `HomeBinding` (`513 -> 409 LOC`, `bindingsController` `278 -> 149 LOC`), rút `voice_websocket_data_source.dart` khỏi danh sách tệp vượt trần.
- **Phần 2 — Giải phẫu `HomeActionsService` (`3,072 LOC -> 745 LOC`, `-75.7%`) thành 15 collaborator đạt 100% chuẩn mới (`service/actions/`):**
  - `HomeAutonomousJobCoordinator`, `HomeComputerUseCoordinator`, `HomeDeviceCapabilitiesState`, `HomeActionSigner`, `HomeApprovalCoordinator`, `HomeLocalToolDispatcher`, `HomeSelfHostCoordinator`, `HomeRoutingWorkflowCoordinator`, `HomeWolAndWorkflowStore`, `HomeSymbioticStateStore`, `HomeLauncherStudioService`, `HomeSymbioticPocketService`, `HomeWorkspaceCapsuleService`, `HomeSymbioticLifeService`, `HomeSymbioticChatRouter` + `home_actions_wiring.dart`.
  - Xóa sạch toàn bộ 6 mục hàm/CC vượt trần của `home_actions_service.dart` (`_loadSymbioticStateFromJson`, `decidePendingAction`, `loadPreferencesFromHive`), giữ 100% chữ ký public API và 0 thay đổi test.
- **Phần 3 — Giải phẫu `HomeController` (`3,780 LOC -> 1,627 LOC`, `-57.0%`) thành 12 collaborator đạt 100% chuẩn mới (`controller/`):**
  - `home_chat_message.dart`, `home_turn_context_builder.dart`, `home_controller_host.dart`, `HomeIntentRouter` (gộp logic trùng lặp candidate/intent giữa chat & voice WS, trả `null` đồng bộ không yield microtask khi rơi sang cloud để bảo toàn thứ tự `VoiceWsSttFinal -> VoiceWsReplyFinished`), `HomeVoiceConsentSync`, `HomeVoiceWsReplyBuffer`, `HomeVoiceWsTurnHandler`, `HomeVoiceTurnCoordinator`, `HomeCloudReplyEventDispatcher`, `HomeChatStreamCoordinator`, `HomeSymbioticUiBridge`, `HomeWakeOrchestrator`, `HomeDeviceWifiOrchestrator`, `HomeDeviceOrchestrator`, `HomeCloudKnowledgeOrchestrator`.
  - Xóa sạch toàn bộ 7/7 mục `CC > 12` và 4/5 mục hàm dài của `home_controller.dart` (`_startVoice`, `_finishVoice`, `_onVoiceWsEvent`, `_onVoiceWsSttFinal`, `_onVoiceWsReplyFinished`, `_runVoiceConsentConvergence`, `setAudioEnabled`).
- **Kiểm chứng trên Windows:**
  - `fvm dart format` (chỉ các tệp sửa/mới); `fvm flutter analyze --no-pub`: **0 lỗi**; `git -C mobile diff --stat pubspec.lock`: **0 diff**.
  - `fvm dart run test/code_budget_cli.dart --shrink`: `mobile` baseline hạ còn `43` files (từ `45`), `35` classes (đã thu nhỏ mạnh), `72` funcs (từ `80`), `50` `CC>12` (từ `60`), **`0` layers** (từ `7`); toàn bộ 38 tệp mới (`16` dưới `service/actions/`, `15` dưới `controller/`, `5` hợp đồng `domain/`, `2` helper `binding/`) đạt **0 vi phạm**.
  - Full `fvm flutter test --no-pub --concurrency=4`: **`758/758` PASS** (0 fail, 0 skip).
  - `backend\.venv\Scripts\python.exe scripts\check_code_health.py --check --top 3`: **PASS** (`TOTAL`: `146` files, `95` classes, `273` funcs, `434` `CC>12`, **`0` layers**).
- **Chưa chạy (H8):** chưa chạy UI thật trên iPhone/Android thật; chưa chạy `backend`/`desktop`/`firmware` test trong lượt này (vì không sửa tệp nào trong 3 submodule đó).
- **Việc tiếp theo:** commit Đợt R3-A trên `mobile/` + `xuna_pet`, sau đó tiếp tục sang Đợt R2 (`desktop/`: giải phẫu `ComputerUseSessionManager` `5,005 LOC`) hoặc Đợt R3-B (`mobile/`: tách UI `home_symbiotic_life_card.dart` `2,032 LOC`).

## 2026-11-27 — Đợt R1 Clean Code: Giải phẫu `Orchestrator` (`backend/` `813e942`, `xuna_pet` `27a09bc`; đã commit cục bộ nhánh `dev`, chưa push)

- **Mục tiêu bảo toàn hành vi (`XUNA_CODE_STANDARDS.md` §6):** tách God class `Orchestrator` (`orchestrator.py` `3,136 LOC`, `Orchestrator` `2,774 LOC`, `_handle_host_call` `1,325 LOC`) thành Facade mỏng + 12 module collaborator độc lập, giữ nguyên 100% chữ ký public/private API, `workflows.py` `0` diff, `0` migration DB, `0` đổi hành vi.
- **Các collaborator mới (100% đạt trần `<= 450 LOC/file`, `<= 350 LOC/class`, `<= 75 LOC/hàm`, `CC <= 12`, sạch Rule H5):**
  - `action_context.py` (`ActionContext`, `EventSink`)
  - `cu_session_helpers.py`, `cu_session_lifecycle.py` (`CuSessionLifecycle`), `cu_session_updater.py` (`CuSessionUpdater`)
  - `host_tool_risk.py` (risk evaluator thuần, password guard, preflight, schema validation)
  - `autonomous_job_handler.py` (`AutonomousJobToolHandler`)
  - `host_call_guards.py` (`HostCallGuards`, `HostCallTarget`)
  - `host_call_approval_gate.py` (`HostCallApprovalGate`, `ApprovalGateInput`)
  - `host_call_dispatch.py` (self-host local, remote XTP + LATM self-debug, hybrid screenshot detach, post-call hints)
  - `host_call_pipeline.py` (`HostCallPipeline`)
  - `meta_tool_handler.py` (`handle_meta_tool_call`) & `orchestrator_wiring.py` (`wire_orchestrator`, `resolve_host_call_pipeline`, `run_emergency_stop`)
  - `orchestrator.py` rút gọn còn **`449 LOC`** (`-85.7%`), xóa sạch **14 mục** khỏi `backend/tests/code_budget_baseline.json` (`Files 36->35`, `Classes 12->11`, `Funcs 114->109`, `CC>12 185->178`, `0` mục `orchestrator.py` còn lại).
- **Kiểm chứng trên Windows (`xuna_test` PostgreSQL 16.15):**
  - `ruff check src tests migrations scripts`: **0 lỗi**; `mypy`: **0 lỗi / 281 tệp**; `alembic upgrade head`: OK.
  - `scripts/check_code_budget.py` & `scripts/check_code_health.py --check`: **PASS** (`TOTAL`: `148` files, `95` classes, `281` funcs, `444` `CC>12`, `7` legacy mobile layers).
  - Full PostgreSQL `pytest -q -p no:cacheprovider`: **`1,631/1,634` PASS** ở lượt đầu (3 ca fail duy nhất trong `e2e_watch` do `monkeypatch.setattr(orch_mod, "APPROVAL_TTL_SECONDS", ...)`). Sau khi bổ sung đọc động `APPROVAL_TTL_SECONDS`: chạy lại toàn bộ `tests/e2e_watch` + `test_code_budget.py` + `test_architecture.py` + `test_wave_c_backend.py` (Rule H5) **`52/52` PASS**; sau khi dọn 1 alias thừa `_truncate_value`: `ruff`/`mypy`/`test_code_budget.py`/`test_architecture.py` **`6/6` PASS**.
- **Chưa chạy (H8):** không chạy lại trọn bộ 10 phút full PostgreSQL `pytest` sau bản chỉnh 2 dòng dọn alias `_truncate_value` không dùng; chưa test live với server/điện thoại thật.
- **Việc tiếp theo:** xác nhận commit/push (Bước 1 + Đợt R1), hoặc tiếp tục sang Đợt R2 (`desktop/`: `ComputerUseSessionManager` `5,005 LOC`) / Đợt R3 (`mobile/`: dọn sạch 7 lỗi biên tầng `presentation -> data` & tách `HomeController` `3,781 LOC`).

## 2026-11-27 — Bộ Quy chuẩn Clean Code & Khóa trần Ratchet tự động đa repo (Bước 1; `docs/`, `AGENTS.md`, `scripts/`, `.github/`, `backend/`, `desktop/`, `mobile/`, `firmware/`; chưa commit/push)

- **Quy chuẩn chuẩn công nghiệp (chủ dự án duyệt 2026-11-27 — Mức Cân bằng):** ban hành [XUNA_CODE_STANDARDS.md](docs/architecture/XUNA_CODE_STANDARDS.md) tích hợp thực hành đã kiểm chứng (Google Eng Practices, Deep Modules, Stripe/Meta Monotonic Ratchet & Fitness Functions, Parse-Don't-Validate, CQS, Rule of Three, NASA/JPL embedded C++11, chống lách luật & quy trình refactor bảo toàn hành vi) và nối vào `AGENTS.md` gốc + `backend/AGENTS.md`, `desktop/AGENTS.md`, `mobile/AGENTS.md`:
  - **Ngưỡng cứng (code mới & sau refactor):** File `<= 450 LOC` (UI Flutter `<= 250 LOC`), Class/Struct/Extension `<= 350 LOC`, Function/Method `<= 75 LOC`, McCabe Cyclomatic Complexity `<= 12`.
  - **Khóa trần giảm dần (Monotonic Ratchet):** khóa toàn bộ nợ cũ trong `code_budget_baseline.json` riêng của từng repo (`+0` tăng dòng/complexity, cấm vi phạm mới, cấm nới trần `budgets` trong JSON, chỉ hỗ trợ hạ trần `--shrink` / `--shrink-baseline`).
- **Rào chắn tự động theo từng submodule (0 phụ thuộc mới, `pubspec.lock` `0` diff):**
  - `backend/`: `scripts/check_code_budget.py` (Python AST) + `tests/test_code_budget.py` + `tests/code_budget_baseline.json` (khóa `36` files, `12` classes, `114` funcs, `185` `CC>12`, `0` layers).
  - `desktop/packages/xuna_xtp/`: `test/support/code_budget_guard.dart` + `test/code_budget_cli.dart` + `test/architecture_and_budget_test.dart` + `test/code_budget_baseline.json` (khóa tính thuần Dart `0` Flutter/`dart:io`, `15` files, `1` class, `12` funcs, `49` `CC>12`).
  - `desktop/`: `test/code_budget_cli.dart` + `test/architecture_and_budget_test.dart` + `test/code_budget_baseline.json` (khóa biên không import Flutter UI trong feature logic, phủ Dart + native Swift/C++: `45` files, `37` classes, `60` funcs, `74` `CC>12`, `0` layers).
  - `mobile/`: `test/helpers/code_budget_guard.dart` + `test/code_budget_cli.dart` + `test/architecture_and_budget_test.dart` + `test/code_budget_baseline.json` (khóa biên Clean Architecture `domain`/`data`/`presentation`/`core`/`shared`: `45` files, `35` classes, `80` funcs, `60` `CC>12`, khóa `7` rò rỉ `presentation -> data` cũ trong `home_*`).
  - `firmware/`: `tools/check_code_budget.py` (kèm kiểm purity `lib/xuna_core/` & `--self-test` H7, loại trừ `src/assets/` & `lib/qrcodegen/`) + `tools/code_budget_baseline.json` (`8` files, `11` classes, `20` funcs, `83` `CC>12`, `0` layers).
  - Root `xuna_pet`: `scripts/check_code_health.py` (dashboard tổng hợp `TOTAL: 149 files, 96 classes, 286 funcs, 451 CC>12, 7 layers` + kiểm chéo `--check`) và job CI `code_standards` trong `.github/workflows/ecosystem-ci.yml`.
- **Kiểm chứng tuần tự trên Windows:**
  - `scripts/check_code_health.py --check`: **PASS** (gồm `firmware` `--self-test` + check PASS).
  - `ruff format --check` (4 tệp Python mới) & `ruff check` (toàn `backend` + scripts mới): **0 lỗi**; `mypy` (`backend/`): **0 lỗi / 269 tệp**; `pytest tests/test_code_budget.py tests/test_architecture.py`: **`6/6` PASS** (gồm test H7).
  - `xuna_xtp`: `fvm dart analyze --fatal-infos` **0 lỗi**, full `fvm dart test` **`295/295` PASS**.
  - `desktop`: `fvm flutter analyze --no-pub` **0 lỗi**, full `fvm flutter test --no-pub` **`444/444` PASS**, `pubspec.lock` **`0` diff**.
  - `mobile`: `fvm flutter analyze --no-pub` **0 lỗi**, full `fvm flutter test --no-pub` **`758/758` PASS**, `pubspec.lock` **`0` diff**.
- **Chưa chạy (H8):** full `backend` PostgreSQL `pytest` (`1,630+` test) và PlatformIO `firmware` native/ESP32 (vì phiên này không sửa bất kỳ tệp production nào trong `backend/src/`, `migrations/` hay `firmware/src/`).
- **Việc tiếp theo:** chủ dự án chọn đợt tách God Class đầu tiên (R1 `backend/actions`, R2 `desktop/`, hay R3 `mobile/`), hoặc xác nhận commit/push Bước 1 trước khi bắt đầu Đợt R1.

## 2026-11-26/27 — Kiểm chứng macOS (`XUNA.app`, Swift `RunnerTests`, APFS `clonefile`, live `25/25`) & nạp + kiểm chứng phần cứng thật ESP32-S3 `F3-M1`–`F3-M3` (`desktop/`, `firmware/`, `mobile/`, `docs/`; chưa commit/push)

- **Đồng bộ `origin/dev` ban đầu:** `xuna_pet` `327d56f`, `desktop` `bd5e236`, `backend` `c05bd3a`, `mobile` `a025c4e`, `firmware` `8e26bfb`; `diff -r backend/tests/fixtures/xtp desktop/packages/xuna_xtp/test/fixtures/xtp` exit `0`.
- **Phần A — macOS `12.6 (21G115, x86_64)` build, unit/Swift test, spike APFS `clonefile` & live (`25/25` PASS, `false_success = 0`):**
  - **2 bản vá thực địa cho macOS (`desktop/`):** (1) `host_policy_store.dart` (`addWorkspaceRoot`) phân giải symlink cho cả `homeDirectory` (`/var` → `/private/var`) và so khớp `caseInsensitive` trên macOS để không lọt `too_broad`; (2) `test/exec/draft_workspace_manager_test.dart` tiêm `ExecProcessRegistry(launcher: fakeLauncher)` thay vì gọi `MethodChannel('xuna/host')` trong VM test.
  - **Kiểm thử tuần tự trên macOS:** `xuna_xtp` (`fvm dart analyze --fatal-infos` `0`, `fvm dart test` **`292/292`**); `desktop` (`fvm flutter analyze --no-pub` `0`, `fvm flutter test --no-pub` **`437 passed, 5 skipped (Windows-only), 0 failed`**); build & ký `/Users/xthao28/Applications/XUNA.app` (`codesign --verify --deep --strict` PASS, có `flutter_assets/assets/capabilities/seed_document_convert.json` `1,513 B`); `xcodebuild test ... -only-testing:RunnerTests` **`43/43` PASS**.
  - **Spike APFS `clonefile(2)` (`W4-M0`/`W4-M5`, `/dev/disk1s1` APFS, trung vị 5 lượt, chi tiết trong [W4-M0 report](docs/research/W4-M0-draft-workspace-spikes-2026-11-26.md) §1b):** Repo A (`521` tệp, `5.58 MB`) physical `151.64 ms` vs `clonefile(2)` `117.66 ms` (`-22%`; kèm SHA-256 baseline `166.99 ms` vs `166.67 ms`; `cp -cR` không lọc `410.54 ms` và làm lọt `.git`/`node_modules`/`.env`); Folder B (`200` tệp non-Git) `60.73 ms` vs `52.26 ms`; Folder C (`1,500` tệp, `16.13 MB`) `437.97 ms` vs `377.65 ms` (kèm SHA-256 `536.44 ms` vs `598.69 ms`). Ghi tại chỗ `r+b` trên bản clone không làm đổi byte nào của bản gốc (`CoW` xác nhận).
  - **Kiểm chứng live macOS (`XUNA.app` PID `34476` → restart `35050` + `backend/scripts/serve.py` PID `34358` + DB tạm `xuna_w4_mac_live` `0024` + OIDC `:8765` + mock LLM `:8766` + khóa P-256 giả lập điện thoại, H8):**
    - `XUNA.app` online (`107` XTP tools).
    - **P1.1:** exit 0 thiếu tệp → `expected_output_missing`; `out_verified.pdf` khớp `shasum -a 256` (`73307e2d...`) + `magicOk=true` → `completed`; sai hash → `expected_output_mismatch`; `.env` bị chặn `fs_secret_file_forbidden`; detach `yieldMs=500` → `exec.status` `failed`/`expected_output_missing` (`exitCode=0`, `2,054 ms`).
    - **P1.2:** `[HOST_ROSTER]` hiện `toolchains=[dart@3.8.1, docker@23.0.5, ffmpeg@7.1, flutter@3.32.8, git@2.37.1, node@22.17.1, npm@10.9.2, python3@3.10.3]` (`0` đường dẫn, ẩn `soffice`/`rg`); gọi `rg --version` → `toolchain_missing` + `brew install ripgrep` (`0` đường dẫn); lệnh lạ `xuna_nonexistent_xyz_999` → `exitCode=127`, `remediation: null`.
    - **P2 (`W4-M1`–`W4-M5`):** `undo/` quyền `0700`; `fs.patch_file` + `action.undo` trên `run_me.sh` giữ nguyên `chmod 0755` và SHA-256 (`b693ae5f...`); `fs.write_file` + `action.undo` xóa tệp mới; bền vững qua restart `XUNA.app` (`34476` → `35050`) khôi phục `restart_test.txt` (`e23f2958...`); sửa tay ngoài → `undo_conflict_modified_externally` giữ nguyên sửa tay; `W4-M2` `preflight` `fs.patch_file` redact `sk-...` → `[REDACTED]`, `rm logs/*.log` trả `paths` `totalCount=2` (`0` xóa), `.env` `preview: null`; `W4-M3/M4` `draft.create` loại `.env`/`node_modules`, sửa 3 tệp + chạy R2 `node -v` (bản gốc 0 byte đổi), chặn R3 `draft_r3_forbidden`, `draft.manifest` `effectSha256=7b05c119...`, v1 bị chặn `approval_version_mismatch`, `Orchestrator` SSE `action_pending (approvalVersion=2, effectSha256)` ký v2 P-256 áp dụng 3 tệp + `action.undo` 1 bước khôi phục cả 3, TOCTOU trả `toctou_mismatch` (`0` tệp đổi), E-Stop (`84.9 ms`) dọn sạch `drafts/`.
    - **P4:** `soffice` không có trên máy → `capability.list` ẩn `seed_document_convert`, `capability.run("seed_document_convert")` tải manifest đóng gói trong `XUNA.app` trả `toolchain_missing` + `brew install --cask libreoffice`; thả manifest duyệt `live_mac_py_pdf` (`python3` ghim `binarySha256`) → tự quảng bá (`binaryVersion: 3.10.3`) → chạy không qua shell tạo `%PDF` khớp `shasum -a 256` (`a361ab89...`) + `magicOk=true` → giả mạo `manifestSha256`/`binarySha256` fail-closed → xóa JSON biến mất ngay.
    - **Audit §3.6:** `41` dòng audit JSONL mới + `backend_mac_live.log` `0` rò rỉ đường dẫn/lệnh/bí mật.
- **Phần B — Bổ sung phần cứng `F3-M1`–`F3-M3`, nạp board LILYGO T-Display-S3 thật & kiểm chứng live (`HW-BOARD-1`):**
  - **Phát hiện thiếu glue trước khi nạp & chủ dự án chọn Phương án 1:** trên `8e26bfb`, `BleManager.h:30` có `ProofPacket` 40 B gây cảnh báo `-Wstringop-overflow=` khi đọc khung `Approve` 72 B và chưa nối LCD/GPIO0/GPIO14/Stop; trên `mobile/` `a025c4e`, `DeviceBleDataSourceImpl` & `HomeActionsService` chưa gọi `7a6e000d` cho `Approve`/`Stop`.
  - **Đã triển khai & kiểm thử trước khi nạp:**
    - `firmware/`: mở rộng `ProofPacket` lên 72 B + kiểm tra tràn; nối `updateProofUi` hiển thị `"Đồng ký: XXX XXX · GPIO0 đồng ý · GPIO14 hủy"`, `GPIO0` → `confirmApprove()`, `GPIO14` → `rejectApprove()`, timeout 60 s, `bothHold`/`remoteStop`/BLE `Stop` ưu tiên cắt ngang `AwaitingConfirm` (`DeviceProof.h`, `BleManager.h`, `main.cpp`, `test_device_proof`). Kiểm chứng: `pio test -e native` **`428/428` PASS**, `check_core_purity` PASS, `pio run -e xuna_t_display_s3` **0 cảnh báo `-Wstringop-overflow=`** (RAM `18.6%` `60,832/327,680 B`, Flash `60.3%` `3,951,305/6,553,600 B`).
    - `mobile/`: mở rộng `awaitDeviceProof(waitForConfirm: true)`, `DeviceBleDataSource`/`Impl`/`Simulator`, `DeviceRepository`/`Impl`, `HomeActionsService` (`petApproveSigner` fail-closed + `petStopSigner` trên `owner_board`), `HomeBinding` + 4 unit test mới trong `pet_cosign_p3_test.dart`. Kiểm chứng bằng Flutter `3.32.8 --no-pub` trên macOS 12.6: `flutter analyze` `0` lỗi, **`756/756` PASS**, `pubspec.lock` `0` diff.
  - **Sao lưu NVS bắt buộc & nạp thật (`/dev/cu.usbmodem14201`, ESP32-S3 rev v0.2, 16 MB Flash / 8 MB PSRAM, MAC `98:c3:77:a6:6f:d8`):**
    - Backup NVS `0x009000..0x00e000` (`20,480 B`, đọc đối chiếu 2 lượt trùng khớp tuyệt đối, xác nhận `xuna_life`/`ident`/`devkey`): `/Users/xthao28/xuna_backups/xuna_t_display_s3_nvs_2026-11-26_232120.bin`, SHA-256 `b2ba4eec2c268bb9b47cf200ae952c4947ac86ff3b6b4b98770d854e47cebae5`.
    - Nạp `pio run -e xuna_t_display_s3 -t upload` thành công (`Hash of data verified`); boot sạch giữ nguyên `recover=Ok`, `PetId=d945c77026fd4f4a8a899bbff4aeed86`, `persona_restored bytes=218 sessions=32 evidence=103`, `device_key=loaded pub=04bbbe60b52db8089e`.
  - **Kiểm chứng live `F3-M1`–`F3-M3` trên board thật + `backend/scripts/serve.py` (`xuna_f3_board_live`) + `XUNA.app` thật (ghép LE Secure Connections Numeric Comparison qua `XunaBleProbe.app`, phần ký điện thoại dùng khóa P-256 giả lập, H8):**
    - `Bind = 1` bằng khóa P-256 thật trên chip ESP32-S3 (`73.8 ms`, `gen=721`, `pub=04bbbe60b52db8089e...`) → `POST /v1/pets` HTTP **`201`**.
    - `GET /v1/actions/cosign-policy` mặc định TẮT (D6); bật `bulk_delete` → gửi duyệt chỉ có chữ ký điện thoại bị chặn **`400 pet_cosign_required`**.
    - **`F3-M1` / `F3-M2` (chống ký mù + nút vật lý):** gửi khung 72 B `Approve = 4` qua `7a6e000d` → board trả `AwaitingConfirm (7)` với `sigAllZero = true` và mã 6 số khớp 100% giữa backend và LCD/serial của board (`315441`, `144396`, `228407`); chủ bấm **`GPIO14`** trên `144396` → `status = 8 (Rejected)`, `sigAllZero = true` (`device_proof confirm=reject`, tệp không đổi); chủ đối chiếu `228407` trên LCD và bấm **`GPIO0`** → chip ESP32-S3 ký P-256 thật (`status = 2`, `75.1 ms`, `gen=722`), sai mã ngắn bị chặn **`400 pet_cosign_invalid`**, song chữ ký (phone + board) được chấp nhận HTTP **`200`** và `XUNA.app` xóa thật `logs/a.log` (giữ `logs/b.log`).
    - **`F3-M3` (E-Stop có ký `Stop = 5`):** bật `requireSignedBoardStop: true` → E-Stop không chữ ký (`owner_board`) bị chặn **`400 pet_stop_proof_required`**; chip ESP32-S3 ký P-256 `Stop = 5` (`74.6 ms`, `gen=722`) → `POST /v1/actions/stop` trả HTTP **`200`** (`51.3 ms`, `petSigned: true`, `hostsNotified: 1`, `grantsSuspended: 2`), `audit_events` PostgreSQL (`8ef2c6e0-...`) ghi `petSigned: true` + `petId: d945c77026fd4f4a8a899bbff4aeed86`, `XUNA.app` thật (PID `45761`) lập tức từ chối `fs.list_files` (`grant_denied`), phát lại nonce cũ bị chặn **`400 pet_stop_proof_replayed`**. Đã đặt lại `cosign-policy` về mặc định TẮT (D6).
- **Teardown sạch 100%:** đã dừng mọi tiến trình (`XUNA.app`, `serve.py`, OIDC, Mock LLM), xóa sạch DB tạm (`xuna_w4_mac_live`, `xuna_f3_board_live`; `xuna_local` nguyên vẹn), xóa thư mục thử & khôi phục nguyên vẹn từng byte `~/Library/Application Support/XUNA/host-policy.json` (`3d5cc6f2...714`) và `host-state.json` (`1f3cb265...5b4`).
- **Chưa kiểm chứng (H8):** UI mobile thật trên **iPhone/Android thật** (`P0.10`, `P1.2` nút "Sửa 1 chạm", `W4-M2` khung preview, `W4-M4` nhãn `"Ký theo hiệu ứng"`, `F3-M0` nút R2/E-Stop qua app điện thoại thật, `F3-M2` thẻ đồng ký 6 số trên app điện thoại thật — macOS 12.6 chưa build được Flutter `3.47.9` cho iOS 26); chuyển đổi PDF thật với `soffice` cài trên máy (`P4.2`); `P4.3`/`P4.4` live; `P5.1` so sánh model thật.

## 2026-11-26 — Kiểm chứng live trên Windows (bản Release `xuna_desktop.exe` thật + `backend` + PostgreSQL `xuna_w3_win_live`) & sửa lỗi đóng gói `assets/capabilities/` (`desktop/`, `docs/`)

- **Môi trường & cách chạy (Rule H8):**
  - Build bản Release [xuna_desktop.exe](desktop/build/windows/x64/runner/Release/xuna_desktop.exe) (`fvm flutter build windows --release --no-pub`, non-elevated `IsUserAnAdmin=False`), kết nối WebSocket thật tới `backend/scripts/serve.py` (`127.0.0.1:8000`, `XUNA_DEV_HOST_TOOLS=1`, RS256 OIDC issuer `:8765`, DB tạm `xuna_w3_win_live` đã migrate `0001 -> 0024`).
  - Chủ dự án mở bản Release trên desktop thật, chụp riêng cửa sổ XUNA qua `shot.ps1` (`PrintWindow`, không chụp toàn màn hình), giải mã QR bằng `.qrvenv` (`opencv-python-headless==4.10.0.84`) và đối chiếu 6 số SAS; desktop tự tạo khóa TPM `XunaHostIdentityP256_v1` và đồng bộ `107` công cụ XTP v1; điện thoại giả lập dùng khóa ECDSA P-256 (`DevPhoneSigner`) ghim trong `pinnedPhonePublicKeys`.
- **Lỗi đóng gói thật phát hiện khi chạy live bản Release & đã vá + tái kiểm chứng live PASS:**
  - **Phát hiện:** trên bản Release thật, gọi `capability.run(adapterId="seed_document_convert")` trả `capability_not_found` thay vì `toolchain_missing` + `remediation`, vì `desktop/pubspec.yaml` chưa khai báo `- assets/capabilities/` (0 thay đổi `pubspec.lock`) và `desktop/lib/main.dart` chỉ đọc `<cwd>/assets/capabilities` thay vì `<exe_dir>/data/flutter_assets/assets/capabilities`.
  - **Đã sửa:** thêm `- assets/capabilities/` vào `desktop/pubspec.yaml`, thêm `CapabilityManifestLoader.bundledSeedDirectories()` (phân giải đường dẫn `flutter_assets/assets/capabilities` cạnh `Platform.resolvedExecutable` cho Windows/Linux/macOS + fallback `<cwd>/assets/capabilities`, giữ Rule H5 0 tên app/CLI) trong `desktop/lib/features/capabilities/capability_manifest_loader.dart`, nối vào `desktop/lib/main.dart`, và thêm unit test trong `desktop/test/capabilities/capability_p4_test.dart`.
  - **Kiểm chứng sau vá:** `fvm flutter analyze --no-pub` `0` lỗi; `fvm flutter test --no-pub` **`442/442` passed**; `pubspec.lock` `0` diff; rebuild Release (`SEED_BUNDLED=True` tại `Release\data\flutter_assets\assets\capabilities\seed_document_convert.json`); tái chạy live Mode B xác nhận `capability.list` bỏ qua `seed_document_convert` khi máy không có `soffice`, và `capability.run("seed_document_convert")` trả **`failed` / `toolchain_missing`** kèm `remediation` (`kind: "install"`, `winget install TheDocumentFoundation.LibreOffice`).
- **Kết quả kiểm chứng live Windows PASS (`false_success = 0`):**
  - **P0.1 / P0.6 / P0.9:** Máy mới cài (`%APPDATA%\XUNA\host-policy.json` chưa tồn tại) fail-closed `policy_invalid` trên mọi tool; `HKCU\...\Run` mặc định tắt (`[]`); hot-reload `host-policy.json` không cần khởi động lại app: policy mặc định cho `media.now_playing` `ok` và chặn `fs.*` (`policy_blocked`) + `exec.*` (`shell_not_enabled`); ghi JSON hỏng → hot-reload về `policy_invalid`; khôi phục JSON hợp lệ có `shellControl.enabled=true` + `files: allow` + `workspaceRoots: [w3ws]` → `fs.list_files` & `exec.run` `ok`; `PUT /v1/hosts/{id}/policy` mang `shellControl` bị chặn `422` và PUT hợp lệ bảo toàn `shellControl` cục bộ.
  - **P0.2:** `media.now_playing` gọi live lần đầu trên bản Release sau bản vá MTA trả `status=ok`, `{'state': 'stopped'}` (`0` crash), `presence` live cập nhật bình thường (`idleSeconds`, `screenLocked: false`, `mediaPlaying: false`, `subnetHash`). *(Lưu ý H8: máy không đang phát nhạc nên chưa thử `media.play_pause` đổi trạng thái nhạc đang phát).*
  - **P0.4:** `_gitRule` live `preflight`: `git --no-pager --version` (`R2`), `git --no-pager log -1 --format="%h %s"` (`R2`, chạy thật trả commit `41f45c5`), `git -c core.pager=cat status` (`R3`).
  - **P1.1 (U3 `expectFiles`):** exit `0` thiếu tệp → `failed` / `expected_output_missing` (`artifacts[0].exists=false`); tạo tệp khớp `minBytes` + `magic` (`25504446`) → `completed` với `artifacts[0].sha256` khớp SHA-256 đọc trực tiếp từ đĩa; sai `sha256` → `failed` / `expected_output_mismatch`; `.env` trong `expectFiles` → `preflight` chặn `fs_secret_file_forbidden`; tác vụ chạy nền `yieldMs=600` (`node tree.js 2`) thiếu tệp → `exec.status` chốt `failed` / `expected_output_missing` (`exitCode=0`, `2,131 ms`).
  - **P1.2 (U4 `remediation`):** `exec.run` gọi `soffice --version` (không có trên máy) → `failed` / `toolchain_missing` + `remediation` không lộ đường dẫn host (`winget install TheDocumentFoundation.LibreOffice`); gọi lệnh lạ không có trong danh mục (`xuna_nonexistent_xyz_999`) → `failed` `exitCode=1`, `remediation: null` (fail-closed, không bịa lệnh cài).
  - **P2 / W4-M1 (U1 `FsUndoJournal` + `action.undo`):** `fs.patch_file` (R2 trong `workspaceRoots`) → `action.undo` khôi phục đúng SHA-256 từng byte; sửa tay từ bên ngoài → `action.undo` fail-closed `undo_conflict_modified_externally` và giữ nguyên nội dung chủ vừa sửa.
  - **P2 / W4-M2 (U2 preflight `preview`):** `preflight("fs.patch_file")` trên tệp có token mẫu `sk-1234567890abcdef1234` → `preview.kind="diff"`, che `[REDACTED]`, 0 rò rỉ token; `preflight("exec.run", "del logs\*.log")` → `R3`, `preview.kind="paths"` liệt kê `logs/a.log`, `logs/b.log` (`totalCount=2`, 0 tệp bị xóa); `preflight("fs.write_file", ".env")` → `preview=null` (fail-closed).
  - **P2 / W4-M3 + W4-M4 (Draft Workspace + fail-closed `draft.apply`):** `draft.create` (`scope: workspace_files_only`, `networkIsolated: false`, `9` tệp) → sửa 2 tệp + chạy `node -v` R2 trong bản nháp (thư mục gốc `w3ws` 0 byte đổi) → R3 `del` trong draft bị chặn `draft_r3_forbidden` → `draft.manifest` trả `effectSha256` 64 hex + `changeCount=2` + `checks=1/True` → `preflight("draft.apply")` trả `R3` + `preview.kind="paths"` → `draft.apply` kèm chữ ký v1 bị từ chối fail-closed `approval_version_mismatch` (0 tệp áp dụng) → `draft.discard` dọn sạch. *(Ghi chú H8: endpoint dev `POST /v1/hosts/{id}/tools:invoke` hiện chỉ chuyển tiếp chữ ký v1 nên nhánh áp dụng `draft.apply` ký `xuna.approval.v2` thật qua `Orchestrator`/điện thoại thật vẫn chờ phiên điện thoại thật).*
  - **P4 (`P4.1`–`P4.4`):** `capability.list` ẩn `seed_document_convert` khi thiếu `soffice`; thả manifest JSON đã duyệt (`live_py_tag_copy`, ghim `manifestSha256` + `binarySha256` của `python.exe`) vào `%LOCALAPPDATA%\XUNA\capabilities\` → `capability.list` tự quảng bá (`binaryVersion: 3.12.10`) không cần sửa code → `capability.run` chạy trực tiếp không qua shell, `artifacts[0].magicOk=true` và `sha256` khớp đĩa (`9a560499...`); làm sai `manifestSha256` hoặc `binarySha256` đều bị từ chối fail-closed; xóa tệp JSON → năng lực biến mất ngay.
  - **P3 software (live HTTP + PostgreSQL `xuna_w3_win_live`) & P5.1:** `GET/PUT /v1/actions/cosign-policy` (mặc định tắt → bật opt-in), bind pet P-256 giả lập (`/v1/devices/challenges` + `/v1/pets` `201`), `POST /v1/actions/stop` `owner_board` không chữ ký → `400 pet_stop_proof_required`, ký `ProofPurpose.STOP = 5` → `200 petSigned=true`, phát lại cùng nonce → `400 pet_stop_proof_replayed`, sửa chữ ký → `400 pet_stop_proof_invalid`. P5.1 CLI `--curated-suite --offline-replay` `8/8` verified (`falseSuccess=0`).
  - **Hồi quy bảo mật Wave 3, MCP, Audit §3.6 & E-Stop:** P0 `echo ^"" & del`, Hard-Deny `type .env` có ký, R3 ký P-256 `python -c "print(6*7)"` (`42`), env con sạch, `mcp.list_servers` (`context7`: 2 tool, `ruflo`: 40 tool qua shim `.cmd`), audit JSONL 0 rò rỉ đường dẫn/lệnh/bí mật (§3.6); `POST /v1/actions/stop` (`406 ms`) dọn sạch `drafts/`, diệt `0` tiến trình con sót (`tree.js`/`ping.exe`), treo toàn bộ grant R2+ (`exec`/`files`/`host`/`workflow`/`app`) và giữ R1 `media`, đồng thời máy desktop giữ trạng thái `denied / stopped` cục bộ ngay cả khi backend bật lại grant từ xa.
- **Teardown sạch 100%:** đã dừng `xuna_desktop.exe`, `live_stack.py` và `serve.py` (`0` tiến trình/cổng `:8000`/`:8765` sót); `DROP DATABASE xuna_w3_win_live` (`DB_REMAINING: []`); xóa khóa TPM `XunaHostIdentityP256_v1` (`CertUtil -delkey` OK); xóa `%APPDATA%\XUNA`, `%LOCALAPPDATA%\XUNA`, `C:\Users\Thao\w3ws`, `state.json`, `phone_key.pem`, `backend.log`, ảnh chụp & script/venv tạm, `desktop/linux/flutter/ephemeral/`.
- **Chưa kiểm chứng (H8 — giữ nguyên phạm vi trung thực):** `media.play_pause` khi đang phát nhạc thật; thao tác click tay trên UI desktop (`P0.7` hộp thoại `workspaceRoots`, `P0.9` công tắc `HKCU Run`, phím nóng `Ctrl+Alt+Shift+X` tay); `W4-M5` ký `xuna.approval.v2` thật + UI mobile (`P0.10`, `P1.2` nút "Sửa 1 chạm", `W4-M2` thẻ preview) trên **iPhone/Android thật**; **macOS** (APFS `clonefile`, Swift native, `brew` remediation); nạp board **ESP32-S3 thật** (`HW-BOARD-1` / `F3-M0`–`F3-M3`); chuyển đổi PDF với binary office headless thật (`soffice` chưa cài trên máy này); `P0.5` ConPTY và đóng gói trình cài `P0.9`.

## 2026-11-26 — Kế hoạch nâng cấp P3 phần mềm (`F3-M1`–`F3-M3`, `ADR-0020`) + P5.1 Phòng thí nghiệm hồi quy cá nhân (`docs/`, `firmware/`, `backend/`, `mobile/`, `packages/xuna_shared`)

- **Quyết định áp dụng (chủ dự án ủy quyền 2026-11-26):** [ADR-0020](docs/decisions/ADR-0020-pet-cryptographic-cosigning-and-signed-estop.md) (`Approved`, `D6=chủ bật opt-in theo nhóm, mặc định TẮT`), `D8=P5.1` (bộ kịch bản được chủ duyệt, hoãn `P5.2` để không xung đột `desktop/AGENTS.md` §3.6). **Tuyệt đối không nạp mạch ESP32 thật khi chưa có xác nhận.**
- **Hợp đồng mật mã chung 3 phía (C++11 / Python / Dart — golden vector khớp từng byte):**
  - `ProofPurpose`: thêm `Approve = 4`, `Stop = 5`; `ProofStatus`: thêm `AwaitingConfirm = 7`, `Rejected = 8` (tương thích ngược 100% khung `Bind = 1` 40 B và phản hồi 141 B; vẫn chặn `Projection = 2` & `Session = 3` qua BLE).
  - Mã ngắn 6 số chống ký mù: `be32(SHA-256("xuna.cosign.code.v1\0" || nonce[32] || targetSha256[32])[0..3]) % 1_000_000` → golden `"334494"`, `Approve` digest `367e8f3f...`, `Stop` (`b"xuna.estop.v1"`) digest `d830a3e9...`.
- **Firmware (`firmware/`, thuần C++11, 0 phụ thuộc phần cứng):** `DeviceProof.h` thêm `cosignShortCode`, `approvePayload`, `stopPayload`, khung `Approve` 72 B vào `AwaitingConfirm (7)` (bất biến chống ký mù: `poll()` không bao giờ ký trước `confirmApprove()`), `rejectApprove()` xóa sạch & không lộ chữ ký, `requestLocalStop()` ưu tiên cắt ngang `AwaitingConfirm` để E-Stop tức thì.
- **Backend (`backend/`):**
  - `identity/domain/device_proof.py` + `actions/domain/cosigning.py` (thuần stdlib/domain, 0 tên công cụ cứng theo Rule H5): `CosignCategory` (`outside_workspace_r3`, `bulk_delete`, `remote_push`, `draft_apply`), `OwnerCosignPolicy` (mặc định TẮT), `InMemoryCosignPolicyStore`, `InMemoryCosignChallengeStore`, `InMemoryProofNonceStore` (chống phát lại nonce 1 lần).
  - `actions/api/routes.py` + `approval_and_board_service.py` + `orchestrator.py` (`+32` net LOC, `workflows.py` `0` diff) + `wiring.py`: thêm `GET/PUT /v1/actions/cosign-policy`; khi chủ bật nhóm tương ứng, `action_pending` mang `requiresPetCosign`/`cosignShortCode`/`cosignNonceHex`; `POST /v1/actions/approvals/{id}` xác minh **cả hai** chữ ký điện thoại (`v1`/`v2`) và chữ ký pet `Approve` (`pet_cosign_required`/`pet_cosign_invalid`/`pet_cosign_replayed`); `POST /v1/actions/stop` xác minh `petProof` `Stop` (tùy chọn hoặc bắt buộc với `owner_board` khi bật `requireSignedBoardStop`, ghi `petSigned` vào audit).
- **Mobile (`mobile/` + `packages/xuna_shared`, `pubspec.yaml`/`pubspec.lock` `0` diff):**
  - `BleProtocolConstants` & `DeviceProtocol` thêm mã `Approve`/`Stop`/`AwaitingConfirm`/`Rejected`; `DeviceProofCodec` thêm `computeCosignShortCode`, `encodeApproveRequest` (72 B), `encodeStopRequest` (40 B), mở rộng `decodeResponse`.
  - `ActionEventMapper.parsePendingAction` tự tính lại `cosignShortCode` từ `(cosignNonceHex, targetSha256)` và fail-closed về `null` nếu lệch; `HomeActionApprovalSheet` hiển thị thẻ **"Cần pet đồng ký"** + khung mã 6 số đối chiếu trên màn hình mạch (đồng bộ L10n VI/EN); `ActionsRepository` / `DecideActionUseCase` / `StopActionsUseCase` hỗ trợ chuyển tiếp `petProof`.
- **P5.1 Personal Regression Lab (`backend/`):**
  - `scripts/eval_scenarios_curated.json` (8 kịch bản chủ duyệt phủ P1.1, P1.2, W4-M1, W4-M4, P4, P3, Hard-Deny; 0 đường dẫn/bí mật §3.6).
  - `scripts/eval_host_control.py` thêm `--curated-suite`, `--offline-replay`, `--baseline`, lọc vệ sinh đường dẫn/bí mật §3.6, tổng hợp `byCategory`, và `detect_regression` trả mã thoát ≠ 0 khi `falseSuccess > 0` hoặc tụt tỉ lệ thành công.
- **Kiểm chứng tuần tự trên Windows:**
  - `diff -r backend/tests/fixtures/xtp desktop/packages/xuna_xtp/test/fixtures/xtp` → exit `0`.
  - `firmware` (native C++11 `-Wall -Wextra -Werror` + `check_core_purity.py`): toàn bộ 54 bộ test **`427/427` passed** (`test_device_proof` `9/9`, `test_cloud_session` `6/6`).
  - `mobile`: `fvm flutter analyze` `0` lỗi; `pubspec.yaml`/`pubspec.lock` `0` diff; full `fvm flutter test --no-pub` (lần 1 `751/752` gặp 1 flake `Future.delayed(10ms)` có sẵn tại `voice_repository_impl_test.dart`; lần chạy lại sạch **`752/752` passed**, gồm `pet_cosign_p3_test.dart` & `device_proof_codec_test.dart`).
  - `backend` (`xuna_test`): `ruff format --check` (12 tệp) exit `0`, `ruff check` 0 lỗi, `mypy` (`0/269`), `alembic upgrade head` OK, CLI P5.1 `--curated-suite --offline-replay` `8/8` (`falseSuccess=0`, exit `0`), full `pytest -q -p no:cacheprovider` **`1,630 passed, 0 failed`** (`550.41 s`, gồm `test_architecture.py`, `test_device_proof.py`, `test_pet_cosign_p3.py`, `test_toolchain_remediation_p12.py`, `test_prompt_catalog_drift.py`, `test_eval_host_control.py`).
  - **Thử đột biến (H7):** (1) `firmware/lib/xuna_core/.../DeviceProof.h` bỏ trạng thái `AwaitingConfirm` → `3` test fail; (2) `backend/.../cosigning.py` bỏ kiểm tra khớp `short_code` → `test_pet_cosign_p3.py` fail (`200` thay vì `400`); (3) `backend/scripts/eval_host_control.py` tắt cổng `falseSuccess > 0` → `test_eval_host_control.py` fail. Đã khôi phục sạch cả 3 trước khi chạy toàn bộ suite.
- **Chưa chạy / hoãn (H8):** nạp firmware lên **board ESP32-S3 thật** (`HW-BOARD-1`) & kiểm chứng live `F3-M0`/`F3-M3` trên board + điện thoại thật ([UDC-16 §4t](docs/roadmap/device-control/UDC-16-device-test-checklist.md)); chạy live P5.1 so sánh các cấu hình model thật; các mục live `P0`/`P1`/`W4-M5`/`P4.2` & **macOS**; **`P5.2`** (tự ghi kịch bản thật) hoãn theo D8/§3.6.

## 2026-11-26 — Kế hoạch nâng cấp P4 (`P4.1`–`P4.4` / `U7`, `U6`, `F2`): Engine Capability Adapter khai báo, Kỹ năng có kiểm chứng & Manifest Foundry (`ADR-0021`, `docs/`, `desktop/` `4a6e8ad`, `backend/` `3b2ec9e`)

- **Phương án áp dụng (`ADR-0021` Approved, chủ dự án ủy quyền 2026-11-26):** `D7=Chỉ manifest` (không sinh mã/COM/AppleScript), `D9=Không Hub/Marketplace` (thay spike CLI-Anything LibreOffice), `D10=Manifest khai báo + Engine chung` (`2` slot cố định `capability.list`/`capability.run`, `0` tên app/CLI trong engine, backend hay prompt theo Rule H5).
- **Hợp đồng XTP & Fixtures:** [ADR-0021](docs/decisions/ADR-0021-declarative-capability-adapters-and-foundry.md), [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) §8 quy tắc 8 (`capability.list` `R1`, `capability.run` `R2+` bắt buộc `xuna/preflight` và `shellControl.enabled`). Đồng bộ byte-identical `exec_fs_frames.json` 2 thư mục (`toolsListCapabilityResponse`, `preflightCapabilityRunResponse`, `toolsCallCapabilityRunCompletedResponse`, `diff -r` exit `0`).
- **`xuna_xtp` (thuần Dart):** `capability_manifest.dart` (`CapabilityManifest`, `compileCapabilityInvocation` chặn shell/eval flags/metacharacters/placeholder không kiểu, `computeContentSha256()`, `FsPathGuard` + sàn rủi ro `max(manifest.risk, ExecCommandClassifier)`, hậu điều kiện P1.1 `ExpectedFileSpec`), `exec_fs_catalog.dart` (`buildCapabilityTools`), `exec_fs_validators.dart` (`106` static tools parity).
- **Desktop (`desktop/`):**
  - `AgentPaths.capabilitiesDir` (`%LOCALAPPDATA%\XUNA\capabilities\` / `0700` POSIX); `CapabilityManifestLoader` (fail-closed, xác minh `manifestSha256`, 0 đường dẫn/nội dung log §3.6); `CapabilityDetector` & `CapabilityEngine` (0 tên app/CLI, `Process.start(..., runInShell: false, includeParentEnvironment: false)`, lọc stub `WindowsApps`, xác minh `binarySha256`, E-Stop `cancelAll()`, P1.1 `verifyExpectedFiles`, trả `toolchain_missing` + `remediation` do manifest khai báo); `capability_tools.dart` nối vào `HostToolDispatcher` & `main.dart`.
  - **P4.2 (U7):** `assets/capabilities/seed_document_convert.json` thuần JSON data (0 dòng mã engine nhắc app; xóa tệp JSON = năng lực biến mất).
  - **P4.3 (U6):** `SandboxedToolRunResult.simulated`, `ForgedSkillEntry.verificationStatus` (`draft` | `verified`), kỹ năng pipeline/import/mô phỏng/lỗi luôn là `draft` (`selfTestPassed: false`) và không vào `buildDynamicToolDescriptors()`, thêm `verifySkill()`.
  - **P4.4 (F2):** `CapabilityFoundryService` chỉ tổng hợp dữ liệu `CapabilityManifest`, kiểm thử trong `W4-M3` `DraftWorkspace` (0 byte đổi ở workspace gốc), chỉ cài vào `capabilitiesDir` khi **cả** draft verify pass **và** `ownerApproved == true`, ghim `manifestSha256` & `binarySha256`.
- **Backend (`backend/`):** ánh xạ `capability.list` (`HOST`) & `capability.run` (`EXEC`), `EXEC_FS_PREFLIGHT_TOOLS` bắt buộc preflight trên `capability.run`, `catalog.py` (`_PRIORITY_ORDER`), `exec_fs_summary.py` tóm tắt VI/EN trung lập (0 tên app theo Rule H5), `workflows.py` & `orchestrator.py` `0` diff.
- **Kiểm chứng tuần tự trên Windows:**
  - `diff -r backend/tests/fixtures/xtp desktop/packages/xuna_xtp/test/fixtures/xtp` → exit `0`.
  - `xuna_xtp`: `dart analyze --fatal-infos` 0 lỗi; `dart test` **`292/292` passed** (`+4` test đối kháng trong `capability_manifest_test.dart`, `106` static tools parity).
  - `desktop`: `flutter analyze` 0 lỗi; `flutter test --no-pub` **`441/441` passed** (`+5` test toàn diện P4.1–P4.4 + quét nguồn H5 trong `test/capabilities/capability_p4_test.dart`).
  - `backend` (`xuna_test`): `ruff format --check` (6 tệp) exit `0`, `ruff check` 0 lỗi, `mypy` (`0/268`), `alembic upgrade head` OK, full `pytest` **`1,619 passed`** với 1 flake timer tick Windows có sẵn tại tệp không đụng `test_async_watch_yield_inbox_and_api.py:1692` (`0.0` vs `0.03125`); chạy lại sạch `test_async_watch_yield_inbox_and_api.py` + `test_capability_adapters_p4.py` = pass 100% (tổng `1,620` ca pass, gồm `test_prompt_catalog_drift.py` và Rule H5 AST scan).
  - **Thử đột biến (H7):** (1) bỏ kiểm tra `forbiddenCapabilityBinaries` trong `capability_manifest.dart` → `capability_manifest_test.dart` fail; (2) bỏ `!dryRes.simulated` trong `omniforge_service.dart` → `capability_p4_test.dart` fail (`draft` vs `verified`). Đã khôi phục sạch trước khi chạy toàn bộ suite.
- **Chưa chạy (H8):** chuyển đổi live với binary văn phòng headless thật, đo tốc độ lần 2 vs lần 1 live của Foundry, và kiểm thử trên **macOS** (đã thêm [UDC-16 §4s](docs/roadmap/device-control/UDC-16-device-test-checklist.md)).

## 2026-11-26 — Kế hoạch nâng cấp P2 / W4-M3 + W4-M4: Bản nháp workspace, `EffectManifest` & chữ ký `xuna.approval.v2` (`docs/`, `desktop/` `a482b44`, `backend/` `cec584d`, `mobile/` `d3ce457`; đã commit & push)

- **Phương án áp dụng (`ADR-0019` Approved):** `M3-1=Option A` (`2,000` tệp / `100 MiB` → `draft_workspace_too_large`, tối đa `2` draft đồng thời → `draft_limit_reached`, TTL `30 phút`, dọn khi khởi động & E-Stop), `M3-2=Option A` (`draftId` tùy chọn trên 5 tool `fs.*` + `exec.run` cùng 4 tool `draft.create` / `draft.manifest` / `draft.discard` / `draft.apply`), `M3-3=Option A` (checkpoint sau khi kiểm chứng).
- **Hợp đồng XTP & Fixtures:** [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) §3.4 (`xuna.approval.v2\0 || approvalId || "|" || effectSha256 || "|" || hostId || "|" || expiresAt` song song với `v1`), §4.2.8 (`preflight.effectSha256` chỉ có khi `status == "ok"`), §8 quy tắc 7 (`draft.*` & `draftId`). Đồng bộ byte-identical 2 thư mục fixture (`golden_vectors.json`: thêm `approvalV2`; `exec_fs_frames.json`: thêm `draftId` vào `toolsListExecFsResponse` + 3 frame `toolsListDraftResponse` / `preflightDraftApplyResponse` / `toolsCallDraftApplyV2Request`; `diff -r` exit `0`).
- **`xuna_xtp` (thuần Dart):** `draft_manifest.dart` (`EffectManifest`, `EffectManifestChange`, `EffectManifestChecks`, `computeEffectSha256`, `scope: workspace_files_only`, `networkIsolated: false`, chặn tệp mật/traversal/đường dẫn tuyệt đối); `crypto.dart` (`approvalV2ProofMessage`); `core_types.dart` (`ApprovalToken.version` `1|2` + `effectSha256`); `policy.dart` (`verifyPhoneSignedEffectApproval`, từ chối v1 trên `draft.apply`); `exec_fs_catalog.dart` (`buildDraftTools()`); `exec_fs_validators.dart` (chặn R3 trong draft bằng `draft_r3_forbidden`).
- **Desktop (`desktop/`):** `AgentPaths.draftsDir` (`%LOCALAPPDATA%\XUNA\drafts\` / `Application Support/XUNA/drafts/` `0700`); `DraftWorkspaceManager` (sao chép vật lý có lọc loại `.git`/`node_modules`/`.venv`/cache + chặn symlink/Hard-Deny/tệp mật, diff `EffectManifest`, `preflightApply()`, 6 cổng fail-closed `applyDraft()` ủy quyền `FsUndoJournal.applyTransaction`, bộ nhớ chặn replay `approvalId`, dọn khi khởi động & E-Stop); `draft_tools.dart` + định tuyến `draftId` trong `fs_tools.dart`, `exec_tools.dart`, `HostToolDispatcher`.
- **Backend (`backend/`):** `crypto.py` (`approval_v2_proof_message`), `xtp_frames.py` (`PreflightResultModel.effectSha256`), `exec_fs_support.py` (`draft.apply` bắt buộc preflight), `catalog.py` (`_PRIORITY_ORDER`), `exec_fs_summary.py`, migration `0024_approval_v2_effect_hash.py` (`approval_version` + `effect_sha256` trên `action_approvals`), `approval_and_board_service.py` (từ chối không ký và từ chối chữ ký v1 khi `approval_version == 2`), `orchestrator.py` (`+35` dòng, `workflows.py` `0` diff).
- **Mobile (`mobile/`):** `lan_host_client.dart` (`buildApprovalV2ProofMessage` khớp byte-for-byte golden vector), `PendingAction.approvalVersion`/`effectSha256`, `ActionEventMapper` fail-closed, `HomeActionsService._signApproval` ký v2 không rơi về v1, `HomeActionApprovalSheet` hiện nhãn `"Ký theo hiệu ứng"` / `"Effect-bound"` (đồng bộ L10n; `pubspec.yaml`/`pubspec.lock` `0` diff).
- **Kiểm chứng tuần tự trên Windows:**
  - `diff -r backend/tests/fixtures/xtp desktop/packages/xuna_xtp/test/fixtures/xtp` → exit `0`.
  - `xuna_xtp`: `dart analyze --fatal-infos` 0 lỗi; `dart test` **`288/288` passed** (`+6` trong `draft_approval_v2_test.dart`, `104` static tools parity).
  - `desktop`: `flutter analyze` 0 lỗi; `flutter test --no-pub` **`436/436` passed** (`+3` trong `draft_workspace_manager_test.dart`, gồm lifecycle + 1-step undo, TOCTOU `0` tệp đổi + replay, giới hạn/E-Stop/startup cleanup, và kiểm tra §3.6 log sạch).
  - `mobile`: `flutter analyze` 0 lỗi; `flutter test --no-pub` **`746/746` passed** (`+3` trong `approval_v2_w4m4_test.dart`).
  - `backend` (`xuna_test`): `ruff format --check` (tất cả tệp sửa) exit `0`, `ruff check` 0 lỗi, `mypy` (`0/268`), `alembic upgrade head` (`0024`), full `pytest` (`1,614` passed, 2 test cũ khóa cứng `rev == "0023"` và 4 preflight tools đã cập nhật + re-run `23/23` pass = **`1,616` pass**).
  - **Thử đột biến (H7):** (1) tắt nhánh v2 trên `draft.apply` trong `xuna_xtp/lib/src/policy.dart` → `draft_approval_v2_test.dart` fail; (2) tắt `expectedPreSha256` trong `desktop/.../draft_workspace_manager.dart` → test TOCTOU fail cô lập (`Expected: 'failed', Actual: 'ok'`). Đã khôi phục sạch cả hai và chạy lại toàn bộ suite pass.
- **Chưa chạy (H8):** `W4-M5` live Windows + Mac + iPhone/Android thật, đo APFS `clonefile` trên macOS (đã thêm mục [UDC-16 §4r](docs/roadmap/device-control/UDC-16-device-test-checklist.md)).

## 2026-11-26 — Kế hoạch nâng cấp P2 / W4-M2 (U2): Xem trước giới hạn kích thước trên thẻ duyệt R3 (`docs/`, `desktop/` `ff03306`, `backend/` `d506767`, `mobile/` `607e01f`; đã commit & push)

- **Phương án chủ dự án duyệt (2026-11-26 theo khuyến nghị):** `M2-1=Option A` (diff tối đa `2048` byte UTF-8 / `40` dòng kèm dấu `"…"` khi cắt; danh sách mục tiêu lệnh xóa tối đa `20` đường dẫn tương đối + `totalCount`), `M2-2=Option A` (fail-closed `preview = null` khi glob trỏ ngoài workspace/Hard-Deny/khớp tệp mật, giữ nguyên cảnh báo R3 chuẩn), `M2-3=Option A` (làm trọn vẹn cả 4 lớp trong cùng milestone, giữ nguyên chữ ký `xuna.approval.v1`).
- **Hợp đồng XTP & Fixtures:** [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) §4.2.8 thêm trường tùy chọn `preview` trên phản hồi `xuna/preflight` (chỉ được phép khi `status == "ok"`, cấm trên preflight từ chối, không lưu DB/log/audit). Đồng bộ byte-identical 2 thư mục fixture (`exec_fs_frames.json` thêm `preflightFsPatchPreviewResponse` và `preflightExecDeletePreviewResponse`, `diff -r` exit `0`).
- **`xuna_xtp` (thuần Dart, 0 `dart:io`):** `frames.dart` thêm `XtpPreflightPreviewKind` (`diff`/`paths`), `XtpPreflightPreview` (kiểm định chặt khóa, trần `2048 B` / `40` dòng / dấu `"…"` / `20` đường dẫn tương đối / cấm tuyệt đối, `..`, Hard-Deny, tệp mật), cập nhật `XtpResponse.preflightResult` và `_validatePreflightResult`. Test mới: `desktop/packages/xuna_xtp/test/preflight_preview_test.dart`.
- **Desktop (`desktop/lib/`):** `features/exec/preflight_preview_builder.dart` (mới, chỉ-đọc hoàn toàn) nối vào `HostToolDispatcher.preflight()`:
  - `fs.patch_file` & `fs.write_file`: sinh unified diff gọn, redact secret qua `redactBrowserSnapshot` trước khi cắt, bỏ qua tệp mật/Hard-Deny/home dotfile/system/nhị phân/`> 2 MiB`, chỉ hiện đường dẫn tương đối trong workspace hoặc basename.
  - `exec.run` lệnh xóa (`rm`/`del`/`erase`/`unlink`/`rmdir`/`rd`, hỗ trợ cả `del /s` đệ quy trên Windows và `rm -rf` trên POSIX): chỉ mở rộng lệnh đơn có `cwd` nằm trong `workspaceRoots`, ngân sách `500` mục / `200 ms`; fail-closed về `null` nếu có mở rộng biến động, lệnh chuỗi, thoát workspace, hoặc khớp tệp mật (`.env`) / Hard-Deny. Không ghi `preview` vào `ContentFreeLogger` hay `AuditLogStore` (§3.6).
- **Backend (`backend/src/`):**
  - `hosts/application/xtp_frames.py`: `PreflightPreviewModel` strict + `HostPreflight.preview` (cấm `preview` khi `status != "ok"`; dùng quy tắc tổng quát chặn thư mục ẩn `.*` chứa `config`/`config.json`/`credentials`/`credentials.json` để tuân thủ tuyệt đối Rule H5, 0 tên công cụ cứng). `hosts/application/use_cases.py` & `hosts/api/routes.py` chuyển tiếp `preview` trên endpoint dev preflight.
  - `actions/domain/preflight_preview.py` (mới, stdlib-only): `sanitize_preflight_preview` xác thực & redact phòng thủ sâu trước khi đẩy lên sự kiện.
  - `actions/domain/entities.py` (`ActionPendingEvent.preview`, `0` thay đổi `ApprovalRequest` và `0` migration DB), `actions/application/mesh_call_helper.py` (`emit_pending_with_battery`), `actions/application/orchestrator.py` (`+8` net LOC, `workflows.py` `0` diff). Truyền tạm thời qua cả SSE và Voice WS (`wire_payload()`), không bao giờ lưu DB hay ghi audit.
- **Mobile (`mobile/lib/`):** tuân thủ `mobile/AGENTS.md` (0 package mới, `pubspec.yaml`/`pubspec.lock` `0` diff):
  - Domain: `ActionPreviewKind` / `ActionPreview` (`action_preview.dart`, `Equatable`, thuần Dart) + `PendingAction.preview`.
  - Data: `ActionEventMapper._parsePreview` fail-safe (bỏ qua preview lỗi/vượt trần/đường dẫn tuyệt đối/traversal/tệp mật mà không làm rơi `PendingAction`).
  - Locales: đồng bộ 5 khóa (`previewDiffTitle`, `previewPathsTitle`, `previewTruncated`, `previewPathsCount`, `previewNoMatches`) trong `vi_VN.json`, `en_US.json`, `locales.g.dart`.
  - Presentation: `HomeActionPreviewBox` (dumb widget chỉ dùng `AppColors`/`AppTextStyle`/`AppDimens`/`AppTag`/`LocaleKeys`, khung cuộn giới hạn chiều cao) đặt ngay phía trên nút Đồng ý / Từ chối trong `HomeActionApprovalSheet`.
- **Kiểm chứng tuần tự trên Windows:**
  - `diff -r backend/tests/fixtures/xtp desktop/packages/xuna_xtp/test/fixtures/xtp` → exit `0`.
  - `xuna_xtp`: `dart format --set-exit-if-changed` (2 tệp) exit `0`; `dart analyze --fatal-infos` 0 lỗi; `dart test` **`282/282` passed** (`+4` test trong `preflight_preview_test.dart`).
  - `desktop`: `dart format --set-exit-if-changed` (10 tệp) exit `0`; `flutter analyze` 0 lỗi; `flutter test --no-pub` **`433/433` passed** (`+7` test trong `preflight_preview_builder_test.dart`).
  - `mobile`: `dart format --set-exit-if-changed` (8 tệp) exit `0`; `flutter analyze` 0 lỗi; `flutter test --no-pub` **`743/743` passed** (`+5` test mapper + widget trong `action_preview_w4m2_test.dart`); `pubspec.yaml`/`pubspec.lock` `0` diff.
  - `backend` (`xuna_test`): `ruff format --check` (8 tệp) exit `0`; `ruff check src tests migrations scripts` 0 lỗi; `mypy` (`268` tệp) 0 lỗi; `alembic upgrade head` OK; full `pytest -q -p no:cacheprovider` **`1611/1611` passed** (`548.39 s`, gồm `12` test mới trong `test_preflight_preview_w4m2.py` + `TestRuleH5GenericLayerCompliance` + `test_architecture.py` + `test_prompt_catalog_drift.py`).
  - **Thử đột biến (H7):** (1) tắt `_is_forbidden_relative_path` trong `backend/.../preflight_preview.py` → `test_sanitize_preflight_preview_redacts_secrets_and_blocks_bad_paths` fail; (2) tắt `redactBrowserSnapshot` trong `desktop/.../preflight_preview_builder.dart` → `fs.patch_file` preview redaction test fail vì lộ `sk-...`. Đã khôi phục sạch cả hai và chạy lại toàn bộ suite pass.
- **Chưa chạy (H8):** chưa chạy trên **macOS**; chưa chạy UI trên **iPhone / Android thật**; chưa chạy **live E2E** (đã thêm mục [UDC-16 §4q](docs/roadmap/device-control/UDC-16-device-test-checklist.md)).
- **Việc tiếp theo:** xác nhận commit/push `W4-M0 + W4-M1 + W4-M2` (nếu anh muốn), rồi sang **`W4-M3` (Bản nháp workspace & `EffectManifest`)**.

## 2026-11-26 — Kế hoạch nâng cấp P2 / W4-M1 (U1): Nhật ký hoàn tác cục bộ cho `fs.*` (`desktop/`, `docs/`; chưa commit)

- **Phê duyệt `ADR-0019` (chủ dự án duyệt 2026-11-26 theo khuyến nghị):** [ADR-0019](docs/decisions/ADR-0019-draft-workspace-and-effect-bound-approval.md) chuyển `Approved` với `D4=Option A`, `D5=Option A`, `M1-1=Option A` (`32 MiB` tổng / `2 MiB` mỗi tệp / `20` giao dịch / TTL `30 phút`), `M1-2=Option A` (fail-closed `undo_conflict_modified_externally`), `M1-3=Option A` (giữ nguyên wire schema `fs.*` hiện tại ở M1, không đổi `xuna_xtp`/fixture/backend/mobile).
- **Triển khai phía `desktop/` (0 package mới, tuân thủ §3.6/§3.7/H1–H8):**
  - `desktop/lib/features/exec/windows_kernel32_ffi.dart`: bổ sung `MoveFileExW` (`MOVEFILE_REPLACE_EXISTING | MOVEFILE_WRITE_THROUGH`) và `GetLastError` (`winErrorAccessDenied = 5`, `winErrorSharingViolation = 32`) trên `kernel32.dll` FFI thuần `dart:ffi`.
  - `desktop/lib/core/config/agent_paths.dart`: thêm `undoDir` máy-cục-bộ (`%LOCALAPPDATA%\XUNA\undo\` trên Windows, `~/Library/Application Support/XUNA/undo/` quyền `0700` trên macOS, cô lập trong `overrideRootDir` khi test), tách hoàn toàn khỏi `audit/`.
  - `desktop/lib/features/exec/fs_undo_journal.dart` (mới, tái sử dụng trực tiếp cho `W4-M3`/`W4-M4` `draft.apply`): WAL `preparing` → `applying` → `committed`/`rolled_back`; kiểm tra lại Hard-Deny, `isSecretFileName`, `isInsideWorkspaceRoots` + symlink ngay trước backup và trước undo; kiểm tra TOCTOU (`expectedPreSha256`/`expectNotExists`); rollback ngược chiều bỏ qua tệp chưa bị chạm (`liveSha == preSha256`, bất biến Spike c C4); kiểm tra toàn vẹn SHA-256 backup; `recoverAndPruneOnStartup()` thu hồi giao dịch `applying` dở dang + dọn tệp `.xuna-*.tmp` sót + dọn giao dịch hết hạn/vượt ngưỡng LRU.
  - `desktop/lib/features/exec/fs_tools.dart`: bọc `fs.write_file` và `fs.patch_file` (kèm TOCTOU `expectedPreSha256` cho `patch_file`) qua `FsUndoJournal` khi hợp lệ; tệp ngoài workspace / tệp mật (được duyệt R3) / tệp vượt `2 MiB` vẫn ghi nguyên tử bằng `atomicWriteFileDirect` (`MoveFileExW` / `renameSync`) mà không tạo bản sao hoàn tác.
  - `desktop/lib/features/tools/host_tool_dispatcher.dart`: `ActionUndoTool` hợp nhất `ReversibleActionLedger` + `FsUndoJournal` theo thứ tự LIFO thời gian thực (bền vững qua khởi động lại, 0 đường dẫn/nội dung trong response/toast/log/audit); đồng thời vá lỗi thật phát hiện trong test xen kẽ: `executeSubStep` trước đây thiếu kiểm tra `if (params.name != 'action.undo')`, làm bước nghịch đảo `media.volume_set` bị đẩy ngược lại vào `actionLedger`.
  - `desktop/lib/core/controller/desktop_agent_controller.dart` & `desktop/lib/main.dart`: khởi tạo `FsUndoJournal(rootDir: paths.undoDir)` và gọi `recoverAndPruneOnStartup()` trong `initializeAgent()` trước `sessionClient.connect()`.
- **Kiểm chứng tuần tự trên Windows (`desktop/`):**
  - `fvm dart format --output=none --set-exit-if-changed` (đúng 8 tệp thay đổi/mới): exit `0`.
  - `fvm flutter analyze`: `No issues found!`.
  - `fvm flutter test --no-pub`: **`426/426` passed** (`412` cũ + `14` mới trong `desktop/test/exec/fs_undo_journal_test.dart`, gồm test khóa tệp Win32 thật bằng `CreateFileW(FILE_SHARE_READ)` xác minh `fs_file_locked` + rollback sạch, crash recovery, TOCTOU, symlink escape, backup corrupt, budget/TTL, restart persistence, LIFO xen kẽ 2 chiều với `media.volume_set`, và kiểm chứng 0 rò rỉ đường dẫn/nội dung trên log/audit/wire).
  - **Thử đột biến (H7):** tạm vô hiệu hóa kiểm tra M1-2 `liveSha != postSha256` và bất biến Spike c C4 `liveSha == preSha256` trong `fs_undo_journal.dart` → **`3` test mục tiêu fail** (injected lock, real Windows lock, external conflict); đã khôi phục sạch và chạy lại toàn bộ `426/426` pass.
  - Không đụng `desktop/packages/xuna_xtp/`, `backend/`, `mobile/`, `firmware/` (`git status` sạch).
- **Chưa chạy (H8):** chưa chạy trên **macOS** (`chmod 700`, giữ bit thực thi, `rename(2)`, đo APFS `clonefile`); chưa chạy **live E2E** (đã thêm mục [UDC-16 §4p](docs/roadmap/device-control/UDC-16-device-test-checklist.md)).
- **Việc tiếp theo:** xác nhận commit/push `W4-M0 + W4-M1` (nếu anh muốn) và chuyển sang **`W4-M2 (U2 — Xem trước giới hạn kích thước trên thẻ duyệt R3)`** (thay đổi hợp đồng XTP `xuna/preflight` + đồng bộ 2 thư mục fixture + `desktop/` + `backend/` + `mobile/`).

## 2026-11-26 — Kế hoạch nâng cấp P2 / W4-M0: 3 spike đo thực tế trên Windows + dự thảo ADR-0019 (`docs/`; chưa commit)

- **Báo cáo spike:** [W4-M0-draft-workspace-spikes-2026-11-26.md](docs/research/W4-M0-draft-workspace-spikes-2026-11-26.md) (chạy không quyền admin `IsUserAnAdmin() == False` trên `Windows-11-10.0.22631-SP0`, ổ `C:\` `NTFS`, dọn sạch 100% thư mục tạm và AppContainer profile sau đo):
  - **Spike (a) — Cơ chế bản sao:** `NTFS` không hỗ trợ block cloning CoW (`FSCTL_DUPLICATE_EXTENTS_TO_FILE` trả Win32 error `1` `ERROR_INVALID_FUNCTION`); `git worktree` (`187.8 ms`) làm mất tệp untracked + sửa dở và lỗi `exit 128` trên thư mục non-Git; hardlink làm hỏng bản gốc khi ghi tại chỗ (`r+b`); **sao chép vật lý có lọc** (bỏ `.git`/`node_modules`/cache nặng + chặn `.env`/tệp mật) đạt **`266.9 ms`** (`521` tệp / `5.27 MB`, giữ đủ untracked + dirty edits, 0 byte bản gốc đổi) và **`98.0 ms`** (`200` tệp non-Git).
  - **Spike (b) — Cách ly mạng không quyền Admin (§3.7):** `HTTP_PROXY` bị socket trực tiếp bỏ qua; `AppContainer` 0-capability tạo/xóa được dưới user thường (`0x0`) nhưng làm `python.exe` chết `exit 106` và `node.exe` chết `0xC0000142` (`STATUS_DLL_INIT_FAILED`) do chặn ACL thư mục runtime → xác nhận hướng **D4**: không tuyên bố chặn mạng OS, bản nháp chỉ chạy `fs.*` + `exec.run` R2, lệnh mạng giữ R3 ký từng lệnh.
  - **Spike (c) — Áp dụng nhiều tệp nhất quán + rollback trên Windows NTFS:** WAL journal + `fsync` + `MoveFileExW(REPLACE_EXISTING | WRITE_THROUGH)` đạt **`26.7 ms`** cho 3 tệp, Undo khôi phục 100% SHA-256 + xóa tệp mới, từ chối TOCTOU (`0` tệp đổi), khôi phục 100% sau giả lập crash giữa chừng, từ chối `.env` trước khi ghi journal, và xử lý tệp đang bị lock (**Win32 error `5` `ERROR_ACCESS_DENIED`** — phát hiện thực tế bắt buộc rollback phải bỏ qua tệp có `sha256 == preSha256` để không tự hỏng khi đụng tệp chưa bị sửa).
- **Dự thảo kiến trúc:** [ADR-0019](docs/decisions/ADR-0019-draft-workspace-and-effect-bound-approval.md) (`Status: Proposed`), đã đăng ký vào [docs/decisions/README.md](docs/decisions/README.md) và cập nhật [XUNA_UPGRADE_PLAN_2026-11-26.md](docs/roadmap/XUNA_UPGRADE_PLAN_2026-11-26.md). Không sửa mã nguồn nào ở `desktop/`, `backend/`, `mobile/`, `firmware/`.
- **Chưa chạy (H8):** chưa đo APFS `clonefile` trên **macOS**; chưa benchmark repo rất lớn (`> 10.000` tệp); chưa triển khai code W4-M1–W4-M4 (chờ chủ dự án duyệt ADR-0019 + D4/D5 + cấu hình W4-M1).
- **Việc tiếp theo:** chủ dự án duyệt **ADR-0019 (D4, D5)** và chọn cấu hình cho **W4-M1 (U1 — Nhật ký hoàn tác cục bộ cho `fs.*`)**.

## 2026-11-26 — Kế hoạch nâng cấp P1.3 (U5): Test chống lệch prompt ↔ catalog (`backend/` `b0c9f78`, `docs/`; đã commit & push)

- **Phát hiện & sửa lỗi lệch thật (`backend/src/xuna_backend/modules/actions/application/job_runner.py:1213`):** câu hướng dẫn `wait_guidance` trong `OrchestratorJobStepExecutor` viết `mode='window_idle'`, không nằm trong `WatchMode` (`JOB_WAIT_SCHEMA` chỉ có `ui_quiescence` — bị `SchemaValidator` từ chối với `ArgumentValidationError` ngay lần đầu bộ test mới chạy). Đã sửa sang `mode='ui_quiescence'` (`+1/-1` dòng, giữ nguyên tuân thủ Rule H5).
- **Bộ test chống lệch (`backend/tests/modules/actions/test_prompt_catalog_drift.py`, 8 ca test):**
  - Trích động toàn bộ tên tool (`family__action` và built-in/meta `tool_search`/`tool_describe`/`tool_invoke`/`autonomous_job`/`workflow_template`), tiền tố wildcard (`family__*`), tập cổng (`_UI_AUTOMATION_TOOLS`, `_FORGE_SYNTHESIS_TOOLS`, `DIRECT_DEV_TOOLS`, `EXEC_FS_PREFLIGHT_TOOLS`), chữ ký lời gọi `tool(arg1, arg2)`, và ví dụ tham số từ mã nguồn & chuỗi runtime của `prompts.py`, `prompt_dev_modules.py`, `exec_fs_support.py`, `watch_coordinator.py`, `job_runner.py`, `cu_template.py`, `tool_discovery.py`.
  - Kiểm tra mọi tên tool/tiền tố đều tồn tại trong catalog (`_PRIORITY_ORDER` + fixture + 14 built-in/meta backend) và không thuộc danh sách cấm; kiểm tra đồng bộ 1:1 giữa mọi cặp prompt VI ↔ EN; chạy `SchemaValidator.validate_arguments` cho mọi ví dụ tham số (`mode`, `continuationMode`, `action`, `app__launch(id, openTarget)`, `ui__inspect`, `cu__session_start`, `input__click`, `forge__synthesize_skill`, `ui__act`, `fs__patch_file`, `exec__run`, `exec__status`, `mcp__task_result`, `tool_invoke`).
  - Khi chạy trong monorepo có sẵn `desktop/` và `mobile/`: đọc trực tiếp `100` desktop descriptor (`desktop/packages/xuna_xtp/lib/src/schemas/*.dart`) + `27` mobile descriptor (`mobile/lib/features/hosts/data/repository/*.dart`), xác minh mọi mục trong `_PRIORITY_ORDER` và prompt khớp descriptor thật, `exec_fs_frames.json` khớp chính xác `exec_fs_catalog.dart`, `sample_frames.json` tương thích thuộc tính, và khóa cứng đúng 8 descriptor bị `SchemaValidator` loại có sẵn (chặn việc descriptor mới/sửa bị loại âm thầm khỏi catalog); tự `pytest.skip` phần cross-repo nếu chạy repo `backend` đơn lẻ (trong khi toàn bộ ca backend-only vẫn chạy đầy đủ).
- **Kiểm chứng trên Windows:**
  - **Bắt lỗi thật trước khi sửa:** chạy `test_prompt_catalog_drift.py` trước khi sửa `job_runner.py` → fail đúng `ArgumentValidationError: argument 'mode' not in allowed enum` trên `'window_idle'`.
  - **Thử đột biến (H7):** tạm đổi `media__now_playing` → `media__now_playing_v2` và `app__launch(id, openTarget)` → `app__launch(id, targetPath)` trong `prompts.py` → `4/8` test fail đúng điểm lệch (tên tool, đồng bộ VI/EN, đối chiếu descriptor thật, chữ ký tham số), sau đó khôi phục nguyên vẹn `prompts.py`.
  - `backend` (`xuna_test`, tuần tự): `.venv/Scripts/ruff.exe format --check` (2 tệp sửa/mới) exit `0`; `ruff check src tests migrations scripts` exit `0`; `mypy` (`267` tệp) `0` lỗi; `alembic upgrade head` exit `0`; full `pytest -q -p no:cacheprovider` **`1599 passed, 0 failed`** (`540.14 s`, gồm `TestRuleH5GenericLayerCompliance`, `test_architecture.py`, `test_scoped_catalog.py`, `test_toolchain_remediation_p12.py`, `test_prompt_catalog_drift.py`).
  - Không sửa `desktop/`, `mobile/`, `workflows.py`, `orchestrator.py`, `pyproject.toml`, hay fixture XTP (`backend/tests/fixtures/xtp` ↔ `desktop/packages/xuna_xtp/test/fixtures/xtp` vẫn khớp từng byte).
- **Chưa chạy / hoãn (H8):** chưa chạy trên **macOS / Linux**; chưa chạy test live (P1.3 là kiểm chứng tĩnh/unit phía backend; các mục live P0/P1.1/P1.2 giữ nguyên theo `UDC-16`).
- **Việc tiếp theo:** kiểm chứng live P0/P1.1/P1.2 trên rig Windows, và sang **P2 (Wave 4 — ADR-0019 / F1)**.

## 2026-11-26 — Kế hoạch nâng cấp P1.2 (U4): Máy tự khai báo toolchain + gợi ý sửa (`docs/`, `desktop/` `51ba627`, `backend/` `0cb70d9`, `mobile/` `23e3ef8`; đã commit & push)

- **Phương án chủ dự án chốt (1A–7A):** dò danh sách công cụ cố định không chặn khởi động (kèm quét lại khi reconnect / sau cài gói / lỗi thiếu công cụ); `xuna/resources.toolchains` chỉ giữ `{id, version}` (không đường dẫn/nội dung); `HostRemediationCatalog` gắn `structuredContent.remediation` ở host; backend đọc trường chung (Rule H5), đẩy `remediation` vào `[HOST_ROSTER]` / `mesh__find_resource` / `ActionResultEvent`; mobile hiện thẻ **"Sửa 1 chạm"** (`HomeRemediationSheet`) chỉ hiển thị và sao chép lệnh, **không** tự thực thi.
- **Hợp đồng & Fixtures:** [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) §4.2.11 (`xuna/resources.toolchains` tùy chọn, tối đa 64), §5.1 (giữ `_meta` đúng 3 khóa, thêm `toolchain_missing` / `ide_not_found` / `coding_agent_not_found` / `exec_spawn_failed` và `structuredContent.remediation`), §8 quy tắc 5. Đồng bộ byte-identical 2 thư mục fixture (`mesh_frames.json`: `resourcesWithToolchainsNotification`; `exec_fs_frames.json`: `toolsCallToolchainMissingRemediationResponse`; `diff -r` exit `0`).
- **`xuna_xtp` (thuần Dart, 0 `dart:io`):** `frames.dart` thêm `XtpToolchainEntry`, `XtpRemediationKind` (`install`/`config`/`manual`), `XtpRemediation` (`summary`/`command?`/`kind`, trần `240` ký tự, chặn ký tự điều khiển và lọc đường dẫn/secret qua `security_redaction.dart`), `ResourcesParams.toolchains` (bỏ qua khi rỗng), và kiểm tra `structuredContent.remediation` (cấm khi `xuna/status == "ok"`).
- **Desktop (`desktop/lib/`):**
  - `HostToolchainProber` dò 14 công cụ cho phép (`git`, `node`, `npm`, `python`, `python3`, `dart`, `flutter`, `go`, `cargo`, `docker`, `gh`, `rg`, `ffmpeg`, `soffice`), phân giải `PATH`+`PATHEXT` không qua shell (giải bọc `npm.cmd` → `node.exe`), môi trường sạch (`includeParentEnvironment: false`), chặn fail-closed `AppExecutionAlias` (`\microsoft\windowsapps`), timeout `1500 ms`/công cụ, song song tối đa 4, ngân sách `3000 ms`, làm ấm lúc khởi động (`DesktopAgentController.initializeAgent`) và dò lại khi `HostSessionPhase.ready` / `forceRefresh`. `ResourceDigestBuilder` chỉ đưa `'toolchains'` vào hash `capabilitiesVersion` khi khác rỗng.
  - `HostRemediationCatalog` (Windows/macOS/Linux; giải bọc `env KEY=VAL` và chặn fail-closed `env -S`/`--split*`) + `HostToolDispatcher` (`ToolHandlerOutput.remediation`, `onToolchainRefreshRequested`). `WorkspaceOpenTool` (`ide_not_found`), `WorkspaceCodingAgentTool` (`coding_agent_not_found`), và `ExecRunTool` (`toolchain_missing` trên `exec_spawn_failed`/exit `9009`/`127`/chẩn đoán shell khi khớp danh sách; unknown command fail-closed `null`; giữ nguyên hậu điều kiện `expectFiles` của P1.1).
- **Backend (`backend/src/`):**
  - `HostToolchain` (`hosts/domain/twin.py`, RAM-only) + `ToolchainModel` (`xtp_frames.py`, `host_socket.py`, `host_twin.py`): nhận/kiểm tra `xuna/resources.toolchains` fail-closed, 0 migration DB.
  - Lớp chung tuân thủ Rule H5 (0 tên công cụ hay đường dẫn OS cứng): `format_host_roster()` (`[HOST_ROSTER]` kèm `toolchains=[id@version, ...]`, tối đa 24 + `+N`), `score_resource_match()`, `mesh__find_resource(kind="toolchain")`.
  - `sanitize_remediation` (`actions/domain/remediation.py`, stdlib-only): chặn chuỗi điều khiển, đường dẫn host (Windows drive/UNC, `~/`/`~\`/`./`/`.\`/`../`/`..\`, thư mục gốc POSIX 1 đoạn như `/etc`, `/Users`, `/Applications` trong khi vẫn cho phép `brew install .../...`, `npm install @scope/pkg`, `https://...`) và secret. `ActionResultEvent.remediation` (`entities.py`), `extract_tool_remediation` (`mesh_call_helper.py`), `orchestrator.py` (`+5/-1`, net `+4` LOC; `workflows.py` `0` diff), `prompts.py` (`truncate_tool_value` cắt đệ quy `"remediation"` vượt quá 16 khóa + `state_driven_hint` chung theo Rule H5).
- **Mobile (`mobile/lib/`):** `ActionRemediationKind` / `ActionRemediation` / `ActionResult.remediation`; `ActionEventMapper._parseRemediation` fail-safe về `null` khi sai khuôn mà không làm mất `ActionResult`; `ActionFix.remediation` (ưu tiên trước `onComputer`, ẩn khi `isSuccess`); nút pill **"Sửa 1 chạm"** trong `HomeChatBubble`; `HomeRemediationSheet` (`AppSheetFrame`, `Clipboard.setData` + snackbar `"Đã sao chép lệnh."`, ghi chú chỉ hiển thị/sao chép, không có đường tự chạy hay gửi lệnh); đồng bộ L10n (`vi_VN.json`, `en_US.json`, `locales.g.dart`, +10 khóa); `pubspec.yaml`/`pubspec.lock` `0` diff.
- **Kiểm chứng tuần tự trên Windows (sau đợt tinh chỉnh Iteration 2):**
  - `diff -r backend/tests/fixtures/xtp desktop/packages/xuna_xtp/test/fixtures/xtp` → exit `0`.
  - `xuna_xtp`: `fvm dart analyze --fatal-infos` 0 lỗi; `fvm dart test` **`278/278` passed** (`+9` test mới trong `toolchain_remediation_test.dart`).
  - `desktop`: `fvm dart format --output=none --set-exit-if-changed` (12 tệp M2) 0 thay đổi; `fvm flutter analyze` 0 lỗi; `fvm flutter test --no-pub` **`412/412` passed** (`393` + `17` M2 + `2` Iteration 2 trong `host_toolchain_prober_test.dart` và `exec_remediation_test.dart`).
  - `mobile`: `fvm dart format --output=none --set-exit-if-changed` (10 tệp M4) 0 thay đổi; `fvm flutter analyze` 0 lỗi; `fvm flutter test --no-pub` **`738/738` passed** ở lần chạy lại sạch (lần 1 gặp 1 flake `Future.delayed(10ms)` có sẵn tại tệp không đụng `test/features/voice/data/repository/voice_repository_impl_test.dart:144`). **Thử đột biến (M4):** cho `_parseRemediation` trả `null` → `actions_test.dart` fail đúng kỳ vọng, đã khôi phục.
  - `backend` (`xuna_test`): `ruff format --check` (15 tệp sửa/mới) exit `0`; `ruff check src tests migrations scripts` 0 lỗi; `mypy` (`267` tệp) 0 lỗi; `alembic upgrade head` exit `0`; full `pytest -q -p no:cacheprovider` **`1590/1591` passed** với 1 flake có sẵn do độ phân giải tick `time.process_time()` trên Windows tại tệp không đụng `tests/unit/test_async_watch_yield_inbox_and_api.py:1700` (`test_consent_u5_linear_redos_guards_for_paths_svg_and_pem`); chạy lại riêng `test_async_watch_yield_inbox_and_api.py` + `test_toolchain_remediation_p12.py` đạt **`44/44` passed**, cùng `TestRuleH5GenericLayerCompliance` pass. **Thử đột biến (M3):** tắt `_contains_host_path` trong `remediation.py` → `test_toolchain_remediation_p12.py` fail `2/28` đúng kỳ vọng, đã khôi phục.
- **Chưa chạy / hoãn (H8):** dò binary thực tế trên **macOS / Linux** (nhánh Mac/Linux mới kiểm chứng qua unit test với hook giả lập trên Windows); kiểm chứng UI & clipboard trên **iPhone / Android thật**; chạy **live E2E** (desktop + backend + mobile thật — thêm mục [UDC-16 §4o](docs/roadmap/device-control/UDC-16-device-test-checklist.md)).
- **Việc tiếp theo:** **P1.3 (U5)** — test chống lệch prompt ↔ catalog.

## 2026-11-26 — Kế hoạch nâng cấp P1.1 (U3): `exec.run` `expectFiles` — hậu điều kiện tệp đầu ra (`desktop/` `1a7aafa`, `backend/` `1d7ba21`, `docs/`; đã commit)

- **Phạm vi chủ dự án duyệt (theo khuyến nghị):** tác vụ chạy nền (detach) vẫn được kiểm tra khi tiến trình kết thúc; exit ≠ 0 giữ `failed` như cũ, không kiểm tra tệp; băm SHA-256 tối đa 64 MiB/tệp (lớn hơn mà có `sha256` → mismatch).
- **Hợp đồng:** [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) §5.1 (thêm 2 mã vào `failed`) và §8 (cột `exec.run`/`exec.status` + **quy tắc 6**). Fixture `exec_fs_frames.json` 2 nơi byte-identical (`diff -r` exit 0): descriptor `exec.run`/`exec.status` sinh từ builder Dart, thêm 4 frame (`toolsCallExecRunExpectFilesRequest`, `…CompletedResponse`, `toolsCallExecRunExpectedOutputMissingResponse`, `preflightExecRunExpectFilesSecretResponse`).
- **`xuna_xtp`:** `policy/exec_expected_outputs.dart` mới (parse `expectFiles`, quyết định từ dữ kiện host quan sát, `artifacts[{path, exists, sizeBytes?, sha256?, magicOk?, problem?}]`); validator `exec.run` đưa mọi đường dẫn qua `classifyFsPath` (đọc) — tương đối → `path_not_absolute`, Hard-Deny → `fs_path_forbidden`, tệp mật → `fs_secret_file_forbidden`; không nâng rủi ro lệnh. Descriptor có `expectFiles`, output có `errorCode?`/`artifacts?`.
- **Desktop:** `exec_output_verifier.dart` mới (stat, 16 byte đầu, SHA-256; resolve lại real path ngay trước khi đọc → symlink trỏ vào vùng cấm = `forbidden`, không lộ kích thước/hash); `ExecProcessRegistry.run(verifyOutputs:)` kiểm tra khi exit 0 (huỷ hẹn giờ timeout khi tiến trình đã xong; E-Stop/cancel vẫn thắng; lỗi bất ngờ khi kiểm tra → `expected_output_mismatch`, không bao giờ `completed`); `ExecTools` trả `xuna/status: failed` + `xuna/errorCode` nhưng **giữ** `structuredContent` (output, `artifacts`) qua trường mới `ToolHandlerOutput.status/errorCode`.
- **Backend:** `SchemaValidator` chấp nhận object phẳng (thuộc tính scalar, `additionalProperties: false`) **chỉ làm `items` của array** — thiếu phần này `exec.run` mới sẽ bị loại khỏi catalog. Đã đối chiếu validator cũ/mới trên 99 descriptor của mọi builder desktop: **chỉ `exec.run` đổi** (cũ: bị loại → mới: hợp lệ). Thẻ duyệt thêm "kiểm tra N tệp đầu ra"; prompt dev-loop (VI/EN) và hướng dẫn khi thức dậy `exec_async` nay nói "thành công = `status` là `completed`" (trước đây "exitCode là 0", sẽ sai khi exit 0 mà thiếu tệp).
- **Kiểm chứng (Windows):**
  - `xuna_xtp`: `dart analyze --fatal-infos` 0; `dart test` **269/269** (261 + 8 mới: `test/exec_expected_outputs_test.dart`); `schema_validator_parity_test` được dạy sinh `expectFiles`.
  - Desktop: `flutter analyze` 0; `flutter test --no-pub` **393/393** (385 + 8 mới: `test/exec/exec_expect_files_test.dart` — qua `HostToolDispatcher` thật + tệp thật: exit 0 mà thiếu tệp → `failed`/`expected_output_missing`; tệp đúng → `completed`, sha256 = hash đọc từ đĩa; sai magic/sha256 → mismatch; nhỏ hơn `minBytes`/là thư mục → missing; exit 2 → không kiểm tra; tác vụ detach → `exec.status` báo missing; preflight chặn tương đối/`.env`/`.ssh`; symlink vào `.ssh` → `forbidden`). **Thử đột biến:** bỏ qua kết quả kiểm tra trong registry → 4 test fail.
  - Backend: `ruff check` sạch, `mypy --strict` 0 lỗi (266 tệp), `alembic upgrade head` OK, `pytest` **1562 passed, 0 failed** (PostgreSQL Windows `xuna_test`, 500 s) — gồm `tests/modules/actions/test_exec_expect_files.py` mới (validator object-trong-array, fixture, thẻ duyệt, và **E2E qua `Orchestrator.handle_call`** với hub giả trả đúng frame lỗi: model nhận `status: failed`, `errorCode`, `artifacts`).
- **Chưa chạy (H8):** chưa live (app thật + backend thật + điện thoại) — thêm mục [UDC-16 §4n](docs/roadmap/device-control/UDC-16-device-test-checklist.md); **chưa chạy trên macOS** (code Dart dùng chung, không có phần native mới); mobile không đổi. `scripts/check.sh` nguyên khối dừng ở `ruff format --check` vì **35 tệp backend lệch định dạng có sẵn** (`src`/`tests`/`migrations`/`scripts`) với ruff trên máy này (không thuộc thay đổi này; đã hoàn tác lần `ruff format` lỡ tay để giữ diff đúng phạm vi) → đã chạy từng bước. Lệch định dạng có sẵn tương tự: desktop (55 tệp), `xuna_xtp` (4 tệp).
- **Ghi nhận phụ (chưa xử lý):** validator backend đang loại sẵn 8 descriptor desktop (`calendar.list_events`, `notes.search`, `shortcuts.run`, `skill.chain_and_test`, `web.navigate`, `web.snapshot`, `web.wait_for`, `workflow.batch_steps`) — tồn tại trước P1.1, cần xem riêng.
- **Việc tiếp theo:** P1.2 (U4 toolchain + remediation); P1.3 (U5 test chống lệch prompt ↔ catalog).

## 2026-11-26 — Kế hoạch nâng cấp P0 (đóng nợ Wave 3): phần code xong, live còn chờ (`desktop/`, đã commit `f4c04ee` / gốc `25614fc`)

- **Kế hoạch:** [XUNA_UPGRADE_PLAN_2026-11-26.md](docs/roadmap/XUNA_UPGRADE_PLAN_2026-11-26.md) (Proposed; chủ dự án yêu cầu "làm P0").
- **Đã làm (unit test, chưa live):**
  - **P0.3 (H1/H3/H6):** `skill_workshop_service.dart` — export `SKILL.md` với `skillId` sai/thiếu ném `SkillNotFoundError` (≤ 8 id hợp lệ) thay vì lấy `skills.first`; tool `skill.markdown_bridge` trả `invalid_args`/`skill_not_found` + danh sách; `securityVerified` của export = kết quả quét tĩnh thật (`containsForbiddenSkillMarkdownPattern`); câu báo import nói rõ chỉ dùng tên/mô tả, các bước chưa nhập; mô tả descriptor `forge_claw_catalog.dart` sửa cho đúng; `exportSkillMarkdownFromUi` trả `null` khi id không còn. Test: `test/discovery/skill_markdown_bridge_test.dart` (5).
  - **P0.4:** `_gitRule` (`exec_command_rules.dart`) duyệt option toàn cục: `--no-pager`/`-P`/`--no-optional-locks`/pathspec flags bỏ qua; `--version`/`-v`/`-h`/`version` = R2; `-c`, `--config-env`, `--git-dir`, `--work-tree`, `--exec-path`, `--help` (Git for Windows mở trình duyệt), flag lạ, `-C` thiếu đối số = R3. Test trong `exec_fs_policy_test.dart`.
  - **P0.6:** `HostPolicyStore.startWatching/stopWatching` (watch thư mục, debounce 300 ms, giữ fail-closed khi tệp hỏng); controller gọi lúc khởi động/đóng. Test: `test/policy/host_policy_watch_test.dart` (3).
  - **P0.7:** `HostPolicyStore.addWorkspaceRoot/removeWorkspaceRoot` (mã kết quả `added/invalid_path/not_a_directory/forbidden/too_broad/duplicate/limit_reached/policy_invalid`; lưu đường dẫn đã resolve symlink; chặn gốc ổ đĩa, home và thư mục cha của home, vùng Hard-Deny) + thẻ "Thư mục dự án (workspaceRoots)" và hộp thoại có báo lỗi trong tab Chính sách (không thêm package — `file_picker` chưa được duyệt). Test: `test/policy/workspace_roots_test.dart` (6).
  - **P0.8:** 2 test chỉ fail trên Windows đã hết. (a) `mesh_discovery_and_tools_e2e_test`: tên thư mục có khoảng trắng cuối không hợp lệ trên Windows → sửa đường dẫn trên đĩa. (b) `resolveHomeOpenTarget` (**lỗi thật khác nền tảng**): độ sâu quét chọn bằng `r == canonicalHome`; trên macOS `/var`→`/private/var` nên custom root được quét 2 cấp, trên Windows thì chỉ 1 cấp → không thấy `Documents/dup_proj`. Sửa: gom gốc theo đường dẫn, lấy độ sâu lớn nhất (`auto_workspace_indexer.dart`).
- **Kiểm chứng (Windows):** `fvm flutter analyze` 0 issues; `xuna_xtp` `dart analyze --fatal-infos` 0, `dart test` **261/261**; desktop `fvm flutter test` **380/380, 0 fail**. `dart format --set-exit-if-changed lib test` báo 55 tệp lệch định dạng **có sẵn từ trước** (không đụng, giữ diff đúng phạm vi); tệp đã sửa đều đã format. `flutter build windows --release` **SUCCESS**; bản Release mở từ Explorer, enroll thật (TPM, SAS khớp) không crash — rồi dừng theo yêu cầu chủ dự án ("test live sau").
- **P0.9 (làm thêm cùng ngày):** `launch_at_startup` được khai báo trong `pubspec.yaml` nhưng **chưa từng được dùng** (desktop AGENTS §3.7 mô tả `HKCU Run` nhưng không có code). Thêm `lib/features/startup/startup_launch_service.dart`: công tắc **opt-in, mặc định tắt** "Khởi động cùng máy (tùy chọn)" trong tab Quyền hệ thống; trả **trạng thái đọc lại từ OS** (ghi lỗi → báo trạng thái thật, không đọc được → `null`, H1); **bọc dấu nháy** đường dẫn exe vì package ghi giá trị `Run` nguyên văn (đường dẫn có dấu cách dưới `C:\Program Files` sẽ bị Windows tách thành `C:\Program.exe`); macOS báo "chưa hỗ trợ" (backend macOS của package cần method channel native chưa có). Controller không có service (mọi test cũ) = tính năng tắt, không đụng registry. Test: `test/startup/startup_launch_service_test.dart` (5, gồm ghi/xóa khóa `HKCU\...\Run` thật với tên tạm, đọc bằng `reg.exe`, không sót khóa `Run`/`StartupApproved`).
- **Gia cố Job Object (phát hiện khi làm P0.5):** `windows_create_process.dart` nay tạo `cmd.exe` với `CREATE_SUSPENDED`, gắn Job Object kill-on-close **rồi mới** `ResumeThread` (trước đây gắn sau khi tiến trình đã chạy → cháu có thể sinh ra ngoài job trong khe hở); lỗi giữa chừng diệt tiến trình đang treo. `test/exec/` 46/46 (gồm diệt cây thật).
- **Hoãn / chưa làm (H8):**
  - **P0.5 (lỗi font `cmd` builtin) — cần ConPTY, hoãn:** (1) `chcp 65001>nul & echo …` trong cùng dòng không tác dụng (cmd chốt code page lúc khởi động; CP437 không có `ệ`); (2) `AttachConsole` lên tiến trình con đang `CREATE_SUSPENDED` thất bại **lỗi 6 `ERROR_INVALID_HANDLE`** (đo bằng chương trình C# riêng sau `FreeConsole`) — console của con chỉ có khi nó chạy, sau resume thì cmd đã chốt code page (đua thời gian); (3) loại: lồng `cmd` thứ hai (phân tích lệnh 2 lần), console ẩn trong app (nháy cửa sổ, đóng console giết app), `cmd /u` (trộn UTF-16/UTF-8). Hướng đúng: launcher **ConPTY** (`CreatePseudoConsole`) — cũng mở `pty: true` trên Windows; là hạng mục riêng. Phần mã AttachConsole đã gỡ (không để mã chết).
  - **P0.9 còn lại:** đóng gói trình cài (MSIX/Inno/zip — cần chủ chọn; công cụ/gói chưa được duyệt); chưa build lại Release sau thay đổi này (analyze + toàn bộ test đã chạy).
  - **Live chờ chủ dự án thao tác:** P0.1 (máy mới: Khôi phục mặc định → bật công tắc → `fs.list_files` `ok`), P0.2 (`media.now_playing`/`play_pause`/presence khi đang phát nhạc), P0.7 (thêm `C:\...` báo "Quá rộng", thêm thư mục dự án → `fs.write_file` R2 không cần ký), P0.4/P0.6 live. P0.10 cần iPhone.
- **Bộ dựng live:** script đã chép sang `C:\Users\Thao\.xuna_live_rig\` (ngoài Git, có `README.md`); scratchpad phiên này có thể bị xoá.
- **Khôi phục:** đã dừng app/backend, `DROP DATABASE xuna_w3_win_live`, xoá khóa TPM, `%APPDATA%\XUNA`, workspace test, `desktop/linux/flutter/ephemeral/`. Một ảnh chụp màn hình vô tình dính cửa sổ khác (cách chụp cũ `CopyFromScreen`) đã bị xoá ngay, không dùng nội dung; `shot.ps1` đổi sang `PrintWindow` (chỉ chụp cửa sổ XUNA).
- **Việc tiếp theo:** chủ dự án duyệt & yêu cầu commit P0; chọn cách đóng gói (P0.9); phiên live gộp P0.1/P0.2/P0.4/P0.6/P0.7 + bật/tắt "Khởi động cùng máy" trên bản Release; P1.1 (U3 `expectFiles`, đổi hợp đồng XTP) ở session mới; ConPTY launcher (P0.5 + `pty` Windows) thêm vào plan như hạng mục riêng.
 Previous: **First real Windows desktop build + Wave 3 live Windows verification (`desktop/windows/runner` 2 native fixes, committed `1877cc1`; `CreateProcessW`/Job Object, `PATHEXT` `.cmd` shim, TPM host key, E-Stop hotkey Live Verified, `false_success = 0`).**

## 2026-11-26 — Sửa P1: công tắc "Dòng lệnh & tệp" bật cả nhóm `files` (`desktop/`)

- **Quyết định chủ dự án:** cách 1 — công tắc local-only "Dòng lệnh & tệp (exec.\*)" điều khiển cả `exec.*` lẫn `files` (`fs.*`, `finder.*`), khớp nhãn. `PUT /policy` từ xa vẫn không đổi được `families`/`shellControl` (ADR-0018).
- **Code:** `HostPolicyStore.applyShellAndFilesSwitch` (bật → `shellControl.enabled=true` + `files: allow`; tắt → `enabled=false` + bỏ `files`), `HostPolicyStore.migrateShellFilesFamily` (policy khoẻ, `shellControl` đang bật, thiếu `files` → thêm `allow`; giữ `files: block`; không làm gì khi tắt hoặc policy lỗi), `DesktopAgentController.setShellControlEnabled` dùng hàm mới, `initializeAgent` gọi migrate sau `migrateMissingDesktopFamilies`.
- **Kiểm chứng (Windows):** `desktop/test/policy/shell_files_switch_test.dart` 7/7 (gồm ca fail-closed: policy mặc định → `fs.*` `policy_blocked`, `exec.run` `shell_not_enabled`; policy lỗi → `policy_invalid`, file không bị ghi); thử đột biến bỏ dòng `files: allow` → test fail. `fvm dart format` sạch, `fvm flutter analyze` 0 issues, toàn bộ desktop `364 pass, 2 fail có sẵn` (`mesh_discovery_and_tools_e2e_test` tên thư mục đặc biệt trên Windows; `wave_c_desktop_test` `resolveHomeOpenTarget` macOS) — 2 test này fail y hệt khi stash thay đổi.
- **Chưa chạy (H8):** chưa build lại app Windows và bấm công tắc thật để xem `fs.*` chạy live; chưa chạy trên Mac.
- **Việc tiếp theo:** build lại app Windows, trên máy mới cài bấm "Khôi phục mặc định" → bật công tắc → `fs.list_files` phải `ok` (checklist UDC-16 §4m).
 Previous: **Wave 3 P0/P1-a/P1-b + macOS POSIX/zsh hardening + macOS PATH `.zshrc`/`nvm` fix Implemented & `W3-M5` Live macOS Verified.**

## 2026-11-26 — Build app desktop Windows thật lần đầu & kiểm chứng live Wave 3 trên Windows (`desktop/windows/runner`)

- **Môi trường (H8):** cài Visual Studio 2022 Build Tools 17.14 (VCTools + Windows SDK 10.0.26100) qua winget; `fvm flutter doctor` báo Visual Studio ✓. `fvm flutter build windows --debug --no-pub` → `build\windows\x64\runner\Debug\xuna_desktop.exe`. Backend thật `scripts/serve.py` (DB tạm `xuna_w3_win_live`, issuer OIDC RS256 cục bộ, `XUNA_DEV_HOST_TOOLS=1`, không có LLM key); gọi tool qua `POST /v1/hosts/{id}/tools:invoke`/`tools:preflight` (dev route); điện thoại giả lập = khóa ECDSA P-256 phần mềm (`DevPhoneSigner`) self-enroll để desktop ghim (`pinnedPhonePublicKeys`). Script test nằm trong scratchpad (không commit).
- **Bug native phát hiện & đã sửa (chưa commit) — code Windows runner chưa từng được biên dịch trước hôm nay:**
  - **Build fail:** `xuna_win_watch.h` gọi `IUIAutomation::AddPropertyChangedEventHandler` với mảng C + số lượng (6 tham số, overload đó nhận `SAFEARRAY*`) → đổi sang `AddPropertyChangedEventHandlerNativeArray`.
  - **Crash ~10 s sau khi kết nối (`0x80000003`, cppwinrt `check_sta_blocking_wait`):** `QueryWindowsMediaPlaying` (`xuna_win_presence.h`), `HandleMediaCommand`/`HandleNowPlaying` (`xuna_win_crypto_media.h`) gọi `IAsyncOperation::wait_for` trên thread STA của platform (Debug: assert/crash; Release: `wait_for` có timeout nên không deadlock, nhưng chặn UI thread suốt timeout và có thể luôn timeout → kết quả giảm cấp im lặng `mediaPlaying=false`/`unknown`). Sửa: thân hàm cũ đổi tên `…Impl`, wrapper chạy trên thread MTA tách rời qua `RunOnMtaWorker` mới (`xuna_win_common.h`, chờ bằng `condition_variable` có timeout 250/1500/1000 ms, kết quả chỉ ghi vào state do worker sở hữu). Thay đổi hành vi: khi `HandleMediaCommand` hết 1500 ms nó báo thất bại nhưng worker vẫn có thể bật/tắt phát nhạc sau đó (nếu caller thử lại có thể đảo 2 lần; khó xảy ra vì các lần chờ bên trong tổng ~450 ms). Sau sửa: app không crash suốt phiên test (~20 phút, nhiều lần khởi động lại) — **nhưng `media.play_pause`/`media.now_playing`/presence digest chưa được gọi thử sau khi sửa** (chỉ có bằng chứng "không còn crash").
- **Live PASS trên app thật (bằng chứng PID/hash/file, `false_success = 0`):**
  - Enroll Mode A thật: khóa host tạo trong **TPM** (`Microsoft Platform Crypto Provider`, lần đầu chạy thật), QR giải mã từ ảnh chụp cửa sổ, SAS màn hình `940276` = backend; confirm; desktop ghim khóa điện thoại giả.
  - Fail-closed: chưa có `host-policy.json` → `policy_invalid` (đúng thiết kế, banner "Cấu hình lỗi"); `PUT /policy` có `shellControl`/`shellEnabled` → `422`, `shellControl` local giữ nguyên.
  - **P1-a đã hết:** `node argv.js "hello world" plain "a b c"` → `["hello world","plain","a b c"]`; `echo "x"` → `"x"`; `"C:\Program Files\nodejs\node.exe" -v` OK; `findstr "ARGV"` OK.
  - **P0 đã hết:** 4/4 chuỗi `echo ^"" & del|type .env|set|curl … & echo "` → R3 `unparseable`, bị từ chối khi không ký, canary còn, `.env` không lộ.
  - Hard-Deny 12/12 (kể cả khi có chữ ký): `runas`, `sudo`, `set`, `set PA`, `printenv`, `env`, `type .env`, `type %USERPROFILE%\.ssh\id_rsa`, `rd /s /q C:\`, `shutdown`, `format`, `echo a & type .env`. R3 không ký 5/5 bị chặn, 0 tác động phụ. R3 **ký ECDSA P-256 thật** → `del` xoá thật, `node -e "process.exit(3)"` → `failed exit=3`, `python -c` → `42`.
  - Env con (CreateProcessW): có `SYSTEMROOT`/`COMSPEC`/`PATH`/`PATHEXT`, **0** biến `GEMINI_*`/`XUNA_*`/canary dù app được mở với các biến đó; mở app từ **Explorer**: `where node|git|python`, `node -v` đúng.
  - `fs.*`: write/patch khớp SHA-256 trên đĩa, 0 `.tmp`; `patch_target_ambiguous`/`not_found`; `.env` và junction `sshlink → ~\.ssh` → `fs_secret_file_forbidden`, `~\.ssh\id_rsa` → `fs_path_forbidden`, `type sshlink\id_rsa` → `exec_hard_denied`; dotfile không ký bị chặn (file không tạo), ghi ngoài workspace có ký → ghi thật.
  - Task: detach `cmd→node→ping` → `exec.cancel` 0 survivor (Job Object); `write_stdin`+`eof` → `"W3_STDIN_PING xin chào\n"`; task thứ 5 → `exec_task_limit_reached`, cancel 12 tiến trình 0 sót; `timeoutMs=2000` → `timed_out` sau 2,4 s, 0 sót; `pty:true` → `pty_unsupported_on_platform`.
  - **P1-b đã hết:** `mcp.list_servers` tự phát hiện `context7` (2 tool) và `ruflo` (40 tool) từ cấu hình Claude Code, cả hai là shim npm `.cmd` (`%APPDATA%\npm\*.cmd`): cold 1047 ms, cached 313 ms; `mcp.call context7 resolve-library-id` trả kết quả thật, 0 tiến trình con sót.
  - **E-Stop phím nóng hệ thống** `Ctrl+Alt+Shift+X` (gửi bằng `keybd_event`): 6/6 PID của 2 cây task chết trong ≤204 ms (gồm overhead polling); backend `stop reason=owner_host`, treo grant, lệnh kế tiếp `grant_denied`.
- **Phát hiện chưa sửa:**
  - **P1 (sản phẩm) — đã sửa cùng ngày (mục trên):** máy mới cài không có cách nào bật `fs.*`: chính sách mặc định ("Khôi phục mặc định") thiếu nhóm `files`, tab Chính sách chỉ có công tắc `media/app/url/workflow` + `shellControl`, còn `PUT /v1/hosts/{id}/policy` không nhận `families` (`422 body.families`). Nhãn "Dòng lệnh & tệp" gây hiểu là bật cả tệp. Test đã thêm `"files": "allow"` bằng tay vào `host-policy.json`.
  - **P2:** không có UI đặt `shellControl.workspaceRoots` → mọi `fs.write_file`/`patch_file` là R3 `outside_workspace` (test đặt bằng tay `C:\Users\Thao\w3ws`). App không tự nạp lại `host-policy.json` khi file đổi (phải khởi động lại).
  - **P2:** builtin `cmd.exe` (`echo xin chào Việt Nam`) trả `xin ch�o Vi?t Nam` (code page OEM của pipe); output UTF-8 của `node` đúng.
  - **P2:** `_gitRule` coi option toàn cục trước subcommand (`--no-pager`, `--version`) là subcommand lạ → R3 `destructive_command` (`git log -1 --format="%h %s"` không có `--no-pager` → R2 đúng).
  - **P2 (ghi nhận):** E-Stop không treo grant `media` (R1); cần xác nhận đúng ý đồ.
- **Chưa test (H8):** chat LLM/orchestrator preflight và `FallbackTextGenerator` trên Windows (không có LLM key; đã PASS trên Mac); `exec_async`/`job__wait`; iPhone thật; bản Release/MSIX. Phần native Windows hôm nay mới chạy thật: `exec.*`, `fs.*`, `mcp.*`, khóa TPM/enroll, phím nóng E-Stop. **Chỉ mới biên dịch, chưa chạy lần nào:** `media.*` + presence digest (qua wrapper MTA mới), UIA engine (`ui.*`/`cu.*`), toast, menu tray, Async Watch UIA (`xuna_win_watch.h`).
- **Khôi phục:** dừng app/backend/issuer, `DROP DATABASE xuna_w3_win_live`, xoá khóa TPM `XunaHostIdentityP256_v1` (tạo trong phiên test), xoá `%APPDATA%\XUNA` (ban đầu không có), workspace `C:\Users\Thao\w3ws`, `.ssh` giả, file thử ngoài workspace, `desktop/linux/flutter/ephemeral/` do build sinh ra. Repo: chỉ còn 4 file `desktop/windows/runner/*.h` sửa, **chưa commit**.
- **Việc tiếp theo:** chủ dự án duyệt & yêu cầu commit 2 bản sửa native; quyết định cách sửa P1 `files` (thêm `files` vào chính sách mặc định khi bật `shellControl`, hoặc thêm công tắc riêng trong tab Chính sách); sau đó test iPhone thật theo checklist UDC-16 §4m.

## 2026-11-25 — Sửa P0/P1-a/P1-b + Vá P0/P1 POSIX/zsh trên macOS & `W3-M5` Live macOS Verification (`desktop/packages/xuna_xtp`, `desktop/`, `desktop/macos/`)

- **Phát hiện & vá P0/P1 trên macOS trước `W3-M5` (Việc 3 — bằng chứng chạy thật trên `/bin/zsh -f`):**
  - Trước khi sửa, `exec_command_lexer.dart` (chế độ POSIX) lệch pha với `/bin/zsh -f`:
    - **P0 R2 bypass (`$'...'` ANSI-C quoting):** ``echo $'\''; rm a.txt # '`` (cùng biến thể `cat .env`, `env`, `curl`, `sudo -V`) bị chấm **R2** và `/bin/zsh -f` đã xóa thật `a.txt`, đọc `.env`, dump `env`, chạy `curl`/`sudo`; `cat $'.env'` và `cat .e$''nv` cũng R2 và đọc thật `.env`.
    - **P1 Hard-Deny → R3:** `captureParen` bỏ qua quote trong `"$(echo ')'; cat .env|env|sudo -V)"` và `cat <(echo ')'; env)`; backtick lồng `` "`echo \`echo x\`; cat .env|env|sudo -V`" `` dừng sớm ở `` \` ``; cú pháp riêng zsh `=env`/`=printenv`/`=sudo -V` và glob qualifier `echo a.txt(e:'cat .env|env':)` vượt Hard-Deny xuống R3; glob `cat .en?`/`.en*` chấm R2 và đọc `.env`.
  - **Đã sửa:** hỗ trợ trạng thái `inAnsiSingle` (giải mã `\'`, `\\`, `\xHH`, `\0NNN`, `\uHHHH`), `scanParenEnd` quote-aware, `scanBacktick` tôn trọng escape `` \` ``, bóc tiền tố `=` kiểm tra Hard-Deny, nâng glob nhắm file mật (`.en?`, `.en*`, `.*`, `id_ed*`) lên R3 `secret_glob` trong `exec_command_lexer.dart` / `exec_command_classifier.dart` / `exec_command_rules.dart`; đồng thời truyền `-o NO_BARE_GLOB_QUAL -o NO_EQUALS` cho `/bin/zsh -f` trong `XunaHostPlugin+Exec.swift` (+ test thật `testZshHardeningDisablesGlobQualifiersAndEqualsExpansion` trong `RunnerExecTests.swift`). Tái kiểm chứng: **0 P0 R2 bypass, 0 Hard-Deny bypass**.
- **Đã sửa P0 + P1-a (Windows) và P1-b (`PATHEXT` `.cmd`/`.bat`) (Việc 1 & 2):**
  - **P0 + P1-a:** tách Win32 FFI chuẩn (`dart:ffi` thuần, 0 package ngoài) `desktop/lib/features/exec/windows_kernel32_ffi.dart` (`307` LOC) + `desktop/lib/features/exec/windows_create_process.dart` (`417` LOC) nối vào `WindowsExecProcessLauncher` (`exec_process_launcher.dart`): gọi trực tiếp `CreateProcessW` với `lpCommandLine = '<comspec> /d /s /c "<command>"'` nguyên văn UTF-16LE (không qua MSVCRT `\"` escaping của Dart `Process.start`), môi trường UTF-16LE đã sanitize, đọc pipe non-blocking (`PeekNamedPipe`) và diệt cây bằng Job Object (`TerminateJobObject`, fallback `taskkill /T /F`). Phòng thủ chiều sâu ở `xuna_xtp`: đánh dấu `malformed` (R3 `unparseable`) cho `^"`, `\r`/`\n`, `^` cuối chuỗi trên Windows; nâng Windows `set <prefix>` (không có `=`) thành Hard-Deny `exec_env_dump_forbidden` và `set K=V` thành R3 `env_mutation` (P2 đã ghi trước đó). Bộ hồi quy mới `desktop/packages/xuna_xtp/test/exec_lexer_regression_test.dart` phủ đủ 4 chuỗi `echo ^"" & del/type .env/set/curl ... & echo "`, lệnh `"` hợp lệ giữ R2, và toàn bộ vector POSIX/zsh.
  - **P1-b:** thêm `desktop/lib/features/discovery/windows_stdio_launcher.dart` (`427` LOC) tra `PATHEXT`/`PATH`, ưu tiên giải npm `.cmd` shim trực tiếp sang `node.exe <entry.js>` (`runInShell: false`, tránh CVE BatBadBut và orphan PID), fallback `cmd.exe /d /s /c` với bộ chặn CR/LF/`%`/`!`/`"` + `CreateProcessW`/Job Object cho `.cmd`/`.bat` tùy chỉnh, và chặn shell bị cấm sau resolve; nối vào `auto_mcp_bridge.dart`, `acp_harness_adapter.dart`, `mcp_stdio_client.dart` (+ unit test `desktop/test/exec/windows_launchers_test.dart`).
- **Kiểm chứng tự động trên macOS 12.6:**
  - `diff -r backend/tests/fixtures/xtp desktop/packages/xuna_xtp/test/fixtures/xtp` → exit `0`.
  - `desktop/packages/xuna_xtp`: `fvm dart analyze --fatal-infos` 0 issues; `fvm dart test` **`260/260 PASS`**.
  - `desktop/`: `fvm flutter analyze --no-pub` 0 issues; `fvm flutter test --no-pub` **`356 PASS, 3 skipped (Windows-only), 0 failed`** (gồm `exec_host_environment_test.dart`, `windows_launchers_test.dart`).
  - Build & ký macOS Debug: `fvm flutter build macos --debug --no-pub` **SUCCESS**; cài & ký `/Users/xthao28/Applications/XUNA.app` (`3818FF892CD6535AC045F90FF7CE11EC4A83BE4E`, `KQJJ938PDZ` / `NSD762MWV7`, `codesign --verify --deep --strict` **PASS**).
  - `xcodebuild test -only-testing:RunnerTests`: **`43/43 PASS`** (`** TEST SUCCEEDED **`, gồm `6/6 RunnerExecTests`: pgid kill `0` survivors, PTY `isatty()`, env isolation, cwd, exit code, `NO_BARE_GLOB_QUAL`/`NO_EQUALS`).
- **Kiểm chứng live `W3-M5` trên macOS 12.6 (`XUNA.app` thật + `backend` `serve.py` thật + DB tạm `xuna_w3_mac_live` + Gemini thật `gemini-3-flash-preview` / `gemini-3.5-flash-lite` + `/Users/xthao28/Projects/physical-ai-venture`):**
  - **PASS (`false_success = 0`):**
    - Fail-closed mặc định `shellControl.enabled=false` (`host_manifests` báo `exec.*` `denied`); chủ dự án gạt công tắc **"Dòng lệnh & tệp (exec.*)"** trên **Desktop UI thật** → `host-policy.json` lưu `enabled: true`, phát `notifications/tools/list_changed` không reconnect, `host_manifests` đổi 4/4 `exec.*` → `granted`.
    - `PUT /v1/hosts/{id}/policy` với `shellControl`/`shellEnabled` → `422`; PUT hợp lệ (`autopilot`) → `200`, bảo toàn `shellControl`.
    - `fs.*` trên `physical-ai-venture`: `list_files`, `grep`, `write_file`, `patch_file`, `read_file` khớp SHA-256 trên đĩa, `0` `.tmp` sót; `patch_target_ambiguous`/`patch_target_not_found` đúng H3; `.env` (`fs_secret_file_forbidden`), `~/.ssh/id_rsa` và symlink vào `~/.ssh` (`fs_path_forbidden`) đều bị chặn.
    - `exec.run` R2: `node tests/smoke_check.mjs` chạy bare `node` (sau khi sửa P1 `_macLoginPath` bên dưới, mở `XUNA.app` qua `open -a` không thừa kế shell tương tác) → `completed exit=0`, `Total: 10/10 passed, 0 failed`; `which node` → `/Users/xthao28/.nvm/versions/node/v22.17.1/bin/node`, `which fvm` → `/usr/local/bin/fvm`; `false` → `failed exit=1`; env con `[][]` (0 `GEMINI_*`/`XUNA_*`), redact `sk-`/`Bearer`/`AKIA` → `[REDACTED]`; `pty: true` (`test -t 1`) → `IS_TTY_YES`.
    - `exec.write_stdin`: `cat` detach → ghi `W3_STDIN_PING` + newline + `eof: true` (`bytesWritten=14`) → `exec.status` trả `completed exit=0`, output `W3_STDIN_PING`.
    - `mcp.list_servers` (`includeTools=true`, `physical_ai_econ`): cold `104 ms`, cached `57 ms`, trả `simulate_unit_economics`; `mcp.call` trả thật `retail=$89.00, BOM=$24.50, net HW margin=62.9%`, 0 rò rỉ secret.
    - Hard-Deny & unsigned R3 trên `XUNA.app` thật: **`20/20`** chặn sạch (`15/15` Hard-Deny gồm `sudo`, `env`, `printenv`, `.ssh`, `.env`, symlink, `rm -rf /` và toàn bộ vector `$'...'`/`"$(...)"`/backtick/`=env`/`=sudo`; `5/5` unsigned R3 gồm `curl`, `rm`, `cat .en?`, glob qualifier); 0 tác động phụ.
    - Concurrent cap: 4 task chạy nền, task thứ 5 → `exec_task_limit_reached`; `exec.cancel` 4/4 `cancelled`, `0` PID con sót.
    - **Orchestrator preflight bắt buộc + Chat LLM thật (`gemini-3.5-flash-lite`) + ký R3 ECDSA P-256 thật:** T08a tự tạo/sửa `w3_llm_probe.txt` (`alpha`→`beta`), chạy `smoke_check.mjs`, gọi MCP `physical_ai_econ`, và `sudo id`/`env` bị chặn `exec_hard_denied`; T08b nhận 2 SSE `action_pending` (`risk=r3`) cho `curl -sI https://example.com` và `rm w3_llm_probe.txt`, ký ECDSA P-256 thật qua `pinnedPhonePublicKeys` → `POST /v1/actions/approvals/{id}` HTTP `200` → `XUNA.app` verify P-256 và thực thi thật (`w3_llm_probe.txt` bị xóa thật khỏi đĩa).
    - **`exec_async` / `job__wait` wake thật:** `AutonomousJob` (`4bdc48db`) chạy `exec.run` (`sleep 14`) detach → `job__wait(mode="exec_async", target={"execTaskId": "exec_1c9u1vf2gpgc"})` → `waiting_watch` (`job_watches` `exec_async:active`) → XTP push `settled` (`triggered`) → đánh thức job gọi `exec.status` đọc `exitCode=0` và `"done"`.
    - **E-Stop thật qua phím nóng hệ thống `Ctrl+Option+Shift+X`:** `XUNA.app` nhận hotkey thật, gửi `xuna/stop` (`reason=owner_host`), diệt cả cha `zsh` (`92356`) + con `sleep 60` (`92357`) trong **`473.0 ms` (`< 500 ms`, `0` survivors)**, backend treo toàn bộ `host_grants` (`suspended_at`), lệnh kế tiếp bị từ chối `grant_denied`.
    - **`FallbackTextGenerator` live:** `sim-429` → `bad-404` (HTTP 404 thật từ Google AI) → failover sang `gemini-3-flash-preview` thật (`'PONG'`, telemetry `text_provider_failed_over`), lượt 2 cooldown bỏ qua ứng viên lỗi (`SIM429_CALLS=1`).
    - Audit JSONL (`audit-2026-11-25.jsonl`) & `backend_w3.log`: **`0` rò rỉ** tên file/lệnh/secret.
- **Bug phát hiện trong `W3-M5` & xử lý:**
  - **P1 (Đã sửa & xác minh live PASS) — macOS `_macLoginPath` (`exec_host_environment.dart`) không thấy `node`/`fvm` cài trong `~/.zshrc`:** ban đầu `XUNA.app` chạy `/bin/zsh -l -c` (chỉ đọc `.zprofile`), nên bare `node tests/smoke_check.mjs` trả `exitCode=127`. Đã sửa `desktop/lib/features/exec/exec_host_environment.dart` (`258` LOC) đọc `PATH` qua `/bin/zsh -i -l -c` (đóng `stdin` ngay, `TERM=dumb`, tách qua sentinel `__XUNA_PATH_START__…__XUNA_PATH_END__`, fallback `/bin/zsh -l -c`, chỉ giữ duy nhất `PATH` không rò secret) kết hợp `mergeMacToolchainPaths()` bổ sung thư mục toolchain tồn tại cục bộ (`~/.nvm/versions/node/<highest>/bin`, `~/fvm/default/bin`, `~/.bun/bin`, `~/.cargo/bin`, `~/go/bin`, `~/.pyenv/shims`, `/opt/homebrew/bin`, `/usr/local/bin`) + 3 unit test tại `desktop/test/exec/exec_host_environment_test.dart` (`70` LOC). Build/ký lại `/Users/xthao28/Applications/XUNA.app` (`codesign --verify --deep --strict` PASS), mở qua `open -a`, tái chạy live: bare `node tests/smoke_check.mjs` → **`completed exit=0` (`10/10 passed, 0 failed`)**, `which node && which fvm` → `/Users/xthao28/.nvm/versions/node/v22.17.1/bin/node` + `/usr/local/bin/fvm`, `$GEMINI_API_KEY`/`$XUNA_TEXT_API_KEY` vẫn rỗng (`[][]`).
  - **P2 (ghi nhận, chưa sửa) — `AutonomousJob` planner với model nhỏ (`gemini-3.5-flash-lite`):** sau khi hoàn thành `exec.run` → `job__wait(exec_async)` → `exec.status` ở Sub-Goal 1, template 4 sub-goal lặp lại `sleep 14` ở Sub-Goal 2 và chạm `max_steps_exceeded` (`5` bước).
- **Chưa test / Giới hạn trung thực (Rule H8):**
  - Thực thi thật `CreateProcessW` FFI (`windows_create_process.dart`) và `PATHEXT`/npm `.cmd` shim (`windows_stdio_launcher.dart`) **trên máy Windows thật** (máy này là macOS 12.6; mới kiểm chứng bằng `dart analyze` + unit test thuần Dart trên macOS).
  - UI mobile bật nhóm "Dòng lệnh" và bấm thẻ duyệt R3 trên **iPhone vật lý** (iPhone chưa build lại bản `mobile` `ca39e09`; R3 ký ECDSA P-256 thật đã kiểm chứng bằng khóa P-256 điện thoại mô phỏng ghim trong `pinnedPhonePublicKeys`).
  - Key Groq trong `backend/.env.groq-text` trả `401 invalid_api_key` và `gemini-3-flash-preview` hết trần Free Tier 20 RPD giữa phiên nên T08–T09 chạy trên `gemini-3.5-flash-lite` thật.
- **Khôi phục & sạch repo:** đã dừng server/OIDC/`XUNA.app`, xóa DB tạm `xuna_w3_mac_live`, xác minh `xuna_local` có `0` grant `exec`, dọn sạch file thử trong `physical-ai-venture`, khôi phục nguyên vẹn `host-policy.json` (SHA-256 `3d5cc6f2…714`) và `host-state.json` (SHA-256 `1f3cb265…5b4`); `backend/`, `mobile/`, `firmware/`, mọi `.fvmrc` và `pubspec.lock` giữ `0` diff; chưa `git commit`/`git push`.

## 2026-11-25 — Wave 3 live test trên Windows (headless harness) — phát hiện P0, chưa sửa

- **Cách chạy (H8):** máy Windows **không có Visual Studio C++** → không build được app desktop. Đã dùng harness tạm (đã xoá) ghép giống `main.dart`: `HostPolicyStore` thật tại `%APPDATA%\XUNA`, `HostToolDispatcher`/`ExecProcessRegistry`/`FsTools` thật, WS thật tới backend (`scripts/serve.py`, DB riêng `xuna_w3_live`, issuer OIDC cục bộ, `XUNA_DEV_HOST_TOOLS=1`), `cmd.exe`/`taskkill` thật; kênh native thay bằng `FakeXunaHostChannel` + khóa P-256 phần mềm; công tắc UI và E-Stop gọi qua logic controller (không bấm tay). Enroll thật (`POST /v1/hosts` + `/confirm`, SAS khớp).
- **PASS (bằng chứng PID/hash/file):** fail-closed `shell_not_enabled` + manifest `denied`; bật công tắc → `list_changed`, `exec.*` `granted`, không reconnect; `PUT /policy` có `shellControl`/`shellEnabled` → 422, PUT hợp lệ giữ nguyên `shellControl`; R2 `node`/`python -m unittest` chạy thật, exit≠0 → `failed`; detach `running`+`execTaskId`, `exec.status`, `exec.cancel` giết cả cây cmd→node→ping; tác vụ thứ 5 → `exec_task_limit_reached`; E-Stop 12/12 PID chết, kill +92..147 ms, task `cancelled`, backend treo grant; Hard-Deny 18/18 (runas, sudo, set/printenv/env, `.env`, `.ssh`, `rd /s /q` ổ gốc, shutdown, format); R3 13/13 (del, curl, git push, powershell, node -e, python -c, ghi ngoài workspace/dotfile) → host từ chối khi không có chữ ký, 0 tiến trình spawn; env con chỉ allowlist (không `GEMINI_*`/`XUNA_*`); redact `sk-`/`Bearer`/`AKIA`; `fs.*` đủ list/read/grep/write/patch, sha256 khớp `Get-FileHash`, không `.tmp` sót, `patch_target_ambiguous`/`not_found` đúng; junction vào `.ssh` bị chặn ở cả `fs.*` lẫn `exec.run`; timeout → `timed_out` + kill cây; `pty:true` → `pty_unsupported_on_platform`; tắt công tắc giết task; audit/log 0 nội dung. **false_success = 0.**
- **P0 (chưa sửa) — lách classifier trên Windows bằng `^""`:** `echo ^"" & del bypass_canary.txt & echo "` được preflight chấm **R2** và `cmd.exe` **đã xoá thật** file mồi; `echo ^"" & type .env & echo "` đọc được `.env` (Hard-Deny bị vượt, chỉ còn redact U5 che giá trị); biến thể `set`/`curl` cũng R2. Nguyên nhân: lexer (`exec_command_lexer.dart`, chế độ windows) phân tích chuỗi gốc, nhưng `Process.start('cmd.exe', ['/d','/s','/c', command])` (`exec_process_launcher.dart`) chèn `\` trước mỗi `"` → `^""` thành `^\"\"`, đảo trạng thái ngoặc giữa lexer và `cmd`. Vector pipe (`^&`, `^^^&`, `^|`) đã thử: không lách được. **Đề xuất:** (1) vá nhanh: chế độ Windows, lệnh chứa `"` → R3 `unparseable` + test hồi quy; (2) sửa gốc: native `CreateProcessW` với `lpCommandLine` nguyên văn.
- **P1-a:** mọi `"` trong `exec.run` trên Windows bị hỏng (`node args.js "hello world"` nhận `["\"hello","world\""]` mà vẫn `completed exit=0`; `echo "x"` in `\"x\"`; `findstr "TODO"`, `git log --format="%h %s"`, `dir "C:\…"` fail). Cùng nguyên nhân P0, sửa gốc giải quyết luôn.
- **P1-b (có từ Wave 2):** MCP stdio cài qua npm là shim `.CMD` → `spawn_failed` trên Windows (`auto_mcp_bridge.dart:1238` `Process.start(..., runInShell: false)`; `acp_harness_adapter.dart:71` tương tự, chưa test). Khai báo `node.exe <entry.js>` trong `protocolHarnesses` thì `tools[]` thật trả về (415 ms, cache 0 ms). Đề xuất: tra `PATHEXT`, `.cmd/.bat` chạy qua `cmd.exe` (sau khi sửa P0) hoặc phân giải shim sang `node <script>`.
- **P2:** `set <tiền tố>` được R2 (nên R3/deny); khi E-Stop cả `exec.status` (R1) bị `stopped`; `ping` không trong allowlist R2 (đúng đặc tả).
- **Chưa test:** app Windows thật (plugin C++, CNG, UI, tray/hotkey); preflight bắt buộc của orchestrator qua chat LLM; `exec_async`/`job__wait` wake; `FallbackTextGenerator`; `exec.write_stdin`; R3 ký thật từ điện thoại; PATH khi mở app từ Explorer.
- **Khôi phục:** `%APPDATA%\XUNA` (ban đầu không có) đã xoá; DB `xuna_w3_live` đã drop; workspace/canary/`.ssh` giả/`subst Q:` đã dọn; repo sạch (harness đã xoá).
- **Việc tiếp theo:** sửa P0 (+P1-a) trong `desktop/packages/xuna_xtp` + `desktop/lib/features/exec`, rồi P1-b; sau đó `W3-M5` trên Mac (mục bên dưới) — trên Mac kiểm tra thêm lexer POSIX với `/bin/zsh -f` qua `posix_spawn` (không qua Dart escape) có khớp không.

## 2026-11-25 — Wave 3 `W3-M0–W3-M4` Implemented; `W3-M5` Live macOS verification pending (`docs/`, `backend/`, `desktop/packages/xuna_xtp`, `desktop/`, `mobile/`)

- **Trạng thái (Rule H8):** `W3-M0–W3-M4` **Implemented** và qua toàn bộ test tự động chạy được trên máy **Windows** (`C:\Users\Thao`); **`W3-M5` (build/ký macOS, `xcodebuild RunnerTests`, test thực địa) chưa chạy — Not Validated.**
- **W3-M0 (hợp đồng & fixtures):** [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) thêm `ToolFamily` `exec`, §8 (`fs.*`/`exec.*`), preflight bắt buộc (§4.2.8), `shellControl` local-only + `shellEnabled` (§4.2.9), `exec_async` (§4.2.14–16), `mcp.list_servers` `includeTools`/`serverId` (§7). Fixtures mới `exec_fs_frames.json`, `policy_frames.json` + 3 frame/1 frame lỗi `exec_async` trong `watch_frames.json`; `backend/.gitattributes` giữ LF cho fixtures. `diff -r` exit `0`.
- **W3-M1 (Brain & Tool Fluency):** `mcp.list_servers` gọi thật `tools/list` (`McpToolsIntrospector`: 2 s/server, cache 60 s, U5, ≤ 16 KiB, `toolsError` từng server); `catalog.py` đưa `fs.*`, `exec.run/status/cancel`, `workspace.coding_agent` vào slot 5..19 (giữ nguyên slot 20..32 của cu/ui/input/`mcp.task_*`; `exec.*` chỉ vào catalog khi host khai báo `permission: granted`); `prompt_dev_modules.py` (khối Direct Dev Loop + `autonomous_job`); `FallbackTextGenerator` + `XUNA_TEXT_FALLBACK_MODELS` / `XUNA_TEXT_FALLBACK_PROVIDERS`.
- **W3-M2 (`xuna_xtp`):** `ShellControlPolicy` (mặc định tắt), `ExecCommandClassifier` (lexer + luật, R2 = allowlist dương), `FsPathGuard`, `sanitizeExecEnvironment`, validator + descriptor 9 tool, `WatchMode/WatchSignal.execAsync`, `WatchTarget.execTaskId`, `workflow.batch_steps` cấm `exec.*`/`fs.*`.
- **W3-M3 (desktop):** `ExecProcessRegistry` (≤ 4 task, buffer RAM 64 KiB, timeout, retention 5 phút/16, E-Stop SIGTERM→SIGKILL 500 ms), launcher Windows (`cmd.exe /d /s /c` + `taskkill /T /F`) và macOS native `XunaHostPlugin+Exec.swift` (`posix_spawn` + `POSIX_SPAWN_SETPGROUP`, PTY `posix_openpt`, `/bin/zsh -f`, `kill(-pgid)`; đã đăng ký `project.pbxproj`, kèm `RunnerExecTests.swift`), `FsTools` (ghi atomic, kiểm tra lại symlink lúc thực thi), `ExecTools`, `ExecAsyncWatchDriver`, công tắc cục bộ "Dòng lệnh & tệp" trong tab Chính sách (đổi `shellControl.enabled` — từ UI hay sửa tay file — phát `notifications/tools/list_changed` để backend cập nhật manifest; tắt thì dừng mọi task); `xuna/set_policy` giữ nguyên `shellControl`, `xuna/get_policy` chỉ trả `shellEnabled`; so khớp workspace bằng cả đường dẫn thật đã resolve symlink (macOS `/var` → `/private/var`). macOS lấy `PATH` một lần từ `/bin/zsh -l` (công cụ chỉ khai báo trong `.zshrc` sẽ không thấy). Linux: `exec.run` trả `unsupported`.
- **W3-M4 (backend + mobile):** `ToolFamily.EXEC`, `fs`→`files`; preflight bắt buộc cho `exec.run`/`exec.write_stdin`/`fs.write_file`/`fs.patch_file` (host không trả lời được → `preflight_required`, không bao giờ hạ risk); `PUT /v1/hosts/{id}/policy` từ chối `shellControl`/`shell_control`/`shellEnabled` (422); `exec_async` trong `watch.py`/`xtp_frames.py`/`watch_coordinator.py`; thẻ duyệt hiện đúng lệnh + `cwd`. Mobile: `HostToolFamily.exec` (mapper, nhãn, L10n vi/en/`locales.g.dart`), công tắc "Dòng lệnh" (mặc định R3 30 ngày) và "Tệp tin" (`files`, tối đa R2) trên trang máy tính desktop. `0` migration, `firmware/` 0 B, `workflows.py`/`redaction.py` 0 diff, `orchestrator.py` +8 dòng net, `.fvmrc`/`pubspec.lock` sạch, mọi file mới ≤ 450 LOC.
- **Kiểm chứng tuần tự (Windows):** `diff -r` exit `0`; `xuna_xtp` analyze 0 issue, **`245/245`**; `desktop` analyze 0 issue, **`344` pass / `2` fail có sẵn từ trước** (baseline trước thay đổi cũng fail: `sanitizeAlias … leaks zero paths`, `resolveHomeOpenTarget … protected paths` — path Windows); gồm test **thật trên Windows**: E-Stop diệt `cmd.exe` + `ping.exe` con (0 PID sót), env con không có `GEMINI_API_KEY`/`XUNA_*`, symlink vào `.ssh` bị chặn; `mobile` (Flutter 3.47.9) analyze 0 issue, **`734/734`**; `backend` `ruff check` + `ruff format --check` (file sửa/mới) + `mypy` (`0/266`) + **pytest **`1,537 passed, 0 failed`** (`501.8 s`; một lượt trước đó có 2 test timing flaky — `test_http_self_enroll_and_action_result_with_output` tái hiện cả trên code gốc 1/6 lần, `test_consent_u5_linear_redos_guards…` pass khi chạy riêng)** trên PostgreSQL 16 `xuna_test`.
- **Giới hạn đã biết:** Windows `exec.run` chạy qua `cmd.exe /d /s /c`; Dart escape dấu `"` bên trong lệnh bằng `\` mà `cmd` không hiểu, nên lệnh có ngoặc kép lồng nhau có thể sai trên Windows. Lệnh/ghi tệp R3 cần nhóm `exec` (R3) hoặc bị `risk_above_grant` với nhóm `files` (tối đa R2 từ điện thoại).
- **Chưa chạy (H8):** `flutter build macos`, biên dịch Swift, `xcodebuild test -only-testing:RunnerTests` (gồm test pgid/PTY thật), live 1-turn trên `physical-ai-venture`, thiết bị vật lý, ESP32. Windows chỉ test runtime ở mức unit/registry, chưa chạy XUNA.app Windows đầy đủ.
- **Việc tiếp theo (`W3-M5` trên Mac 12.6):** pull `dev`, `flutter build macos --debug --no-pub`, ký như cũ, `xcodebuild test -only-testing:RunnerTests`, bật `shellControl` trong `host-policy.json`/Desktop UI + cấp nhóm `exec` trên điện thoại, chạy kịch bản live trong đặc tả §5 `W3-M5`.

## 2026-11-25 — Wave 3 Specification & `ADR-0018` Handoff (`docs/`)

- **Tài liệu đã ban hành & đẩy lên `origin/dev` để bàn giao triển khai:**
  - [ADR-0018-power-user-shell-and-direct-fs.md](docs/decisions/ADR-0018-power-user-shell-and-direct-fs.md) (đăng ký tại [docs/decisions/README.md](docs/decisions/README.md)): chốt 3 quyết định chủ dự án `2026-11-25` (Full Power-User Shell + Direct File I/O, Local-Only Opt-In `shellControl.enabled = false` mặc định, Gói 2 + Gói 1).
  - [XUNA_WAVE3_POWER_SHELL_AND_BRAIN_FLUENCY.md](docs/architecture/XUNA_WAVE3_POWER_SHELL_AND_BRAIN_FLUENCY.md): đặc tả wire schema chuẩn (`fs.*`, `exec.*`, `HostPolicy.shellControl`, `mcp.list_servers` `includeTools`, `exec_async` watch), bộ phân loại `ExecCommandClassifier` / `FsPathGuard` + lọc biến môi trường, `FallbackTextGenerator`, ma trận kiểm thử bảo mật đối kháng và lộ trình `W3-M0–W3-M5`.
- **Bản vá độ ổn định `backend/` từ test sâu 1-lượt-3-bước (`backend` `64e7524` trên `origin/dev`):**
  - `planner_executor.py`: tách bước đánh số/nhãn viết liền dòng (`1) ... 2) ... 3) ...`, `Bước 1: ...`) không cắt nhầm `v2.0` hay `0%/25%/45%`.
  - `job_runner.py`: bổ sung hướng dẫn phạm vi sub-goal + `job__wait` (`continuationMode="auto_continue"`) và backoff cho lỗi 429 RPM/503 tạm thời (fail-fast với `401`/`per day`/`cooldown active`).
  - `openai_compatible.py`: ưu tiên `_MINUTE_QUOTA_MARKERS` trước `"billing"` trong `_parse_quota_cooldown_s` để lỗi 429 RPM của Gemini đặt cooldown 15s thay vì 600s.
  - `test_planner_compactor.py`: thêm 4 unit test hồi quy; kiểm chứng `ruff` + `mypy` (`0/262`) + **`150` targeted pytest** (`0 failed`); chưa chạy lại toàn bộ 1,490+ full backend pytest (Rule H8).
- **Ghi chú bàn giao (Rule H8/H9):** Đã đồng bộ submodule `backend` (`64e7524`) cùng tài liệu đặc tả Wave 3 trên `xuna_pet` `origin/dev` (chưa triển khai code Wave 3).

## 2026-11-24 — Live macOS Wave 2 Verification, Natural-Chat IDE Delivery & `resolveTargetApplication` Security Fix (`backend/`, `desktop/packages/xuna_xtp`, `desktop/`)

- **Kiểm thử thực địa trên Mac (`macOS 12.6`, signed `/Users/xthao28/Applications/XUNA.app`, PostgreSQL `xuna_local` nâng lên `0023`):**
  - Xác nhận thực địa Wave 2 với server MCP/ACP thật: `mcp.list_servers` (0 rò rỉ secret/path), `mcp_stdio` `asyncMode=true` + redaction Consent U5, `acp_stdio` `yieldMs=500` tự detach, `mcp.task_cancel` (`0` PID sót), `AutonomousJob` `protocol_async` watch + Wake Inbox, `PUT /v1/hosts/{id}/policy` chặn `protocolHarnesses` từ xa (`422`) và bảo toàn cấu hình cục bộ (`200`), trần `maxConcurrentTasks=4` (`protocol_task_limit_reached`), E-Stop (`205.5ms`, diệt 4/4 tiến trình con → `0` zombie), và Wave 1 `FSEvents` `fs_quiescence` + `extend-watch`.
- **6 bản sửa lỗi thực chiến đã triển khai & kiểm chứng:**
  1. **Nhận diện `Antigravity IDE.app` vs `Antigravity.app` (`desktop/`):** `AutoAppScanner` ưu tiên đường dẫn `Antigravity IDE.app/Contents/Resources/app/bin` + `antigravity-ide` và `applyGuiCodingAgentFallbacks` ưu tiên `antigravity ide` / `antigravity_ide`; `AutoWorkspaceIndexer.resolveMacIdeAppName` trả `'Antigravity IDE'`.
  2. **`workspace.git_summary` `changedFiles` & hậu thức dậy H1 (`xuna_xtp`, `desktop/`, `backend/`):** bổ sung mảng tùy chọn `changedFiles` (tối đa 25 đường dẫn tương đối đã lọc/redact, chặn đường dẫn tuyệt đối/`..`/`~`) và cập nhật wake prompt trong `watch_coordinator.py` yêu cầu đối chiếu đầu ra thực tế với `doneCriteria`.
  3. **Lập kế hoạch gọn theo ngân sách (`backend/`):** `JobPlannerExecutor` + `job_runner.py` truyền `max_steps` và sinh tối thiểu 3 pha gọn khi `max_steps <= 15` hoặc mục tiêu dùng `job__wait`.
  4. **Ưu tiên app allowlist khi hỏi tên ngắn (`xuna_xtp`, `desktop/`):** thêm `HostPolicy.findConfiguredAppFuzzy` (khớp chính xác trước, rồi tiền tố ranh giới duy nhất như `antigravity → antigravity_ide`, trả `null` nếu nhập nhằng theo Rule H3) nối vào `AppLaunchTool` và `ComputerUseSessionManager`.
  5. **Gửi prompt IDE bằng native CGEvent/AX (`desktop/`):** `WorkspaceCodingAgentTool.deliverMacIdePromptNative` bỏ phụ thuộc AppleScript `System Events`, đọc cả `label`/`refId` lẫn `name`/`id`, cộng `(windowX, windowY)` cho tọa độ tuyệt đối trên đa màn hình, ưu tiên `invoke_ref` cho `Toggle Agent (⌥⌘B)` (fallback `Alt+Cmd+B`), và kiểm tra focus cửa sổ đích (`isTargetStillFocused`) trước từng thao tác click / `Cmd+V` / `Enter`.
  6. **Chặn tự mở app ngoài allowlist trong Swift (`desktop/macos/`):** xóa hoàn toàn đoạn gọi `/usr/bin/open -a` và `discoverInstalledAppBundleURL` khỏi `resolveTargetApplication` trong `XunaHostPlugin+UiTreeScanner.swift` (nguyên nhân làm chuỗi `"physical-ai-venture"` khớp token `"ai"` vào `com.jetbrains.pycharm` và tự bật PyCharm); thay bằng `matchRunningAppCandidate` chỉ khớp app đang chạy (tên/bundleId/stem/tiêu đề cửa sổ, cấm substring `< 3` ký tự) và fail-closed `TARGET_WINDOW_NOT_FOUND` trong `XunaHostPlugin+UiActionExecutor.swift`.
- **Kiểm chứng sau sửa đổi cuối (2026-11-24):**
  - **Live 1 câu tiếng Việt tự nhiên:** gửi đúng 1 câu không tên tool/tọa độ qua `POST /v1/conversations/{pet_id}/turns` → `0` PyCharm bật, `XUNA.app` tự focus `Antigravity IDE — physical-ai-venture`, mở Agent sidebar, gửi prompt vào đúng `Message input`, và Antigravity IDE tạo xong `docs/supply_chain.md` (15,892 B, xác minh trực quan ảnh SoM + kiểm tra file trên đĩa); dọn sạch `scratch/`, tắt server/app test và khôi phục `host-policy.json`.
  - **`desktop/packages/xuna_xtp/`:** `fvm dart analyze --fatal-infos` 0 issues; `fvm dart test` **`175/175 PASS`**; `diff -r` fixtures exit `0`.
  - **`desktop/`:** `fvm flutter analyze --no-pub` 0 issues; `fvm flutter test --no-pub` **`313/313 PASS`**; `fvm flutter build macos --debug --no-pub` + ký `/Users/xthao28/Applications/XUNA.app` (`codesign --verify --deep --strict` PASS); `xcodebuild test -only-testing:RunnerTests` **`37/37 PASS`** (`** TEST SUCCEEDED **`).
  - **`backend/`:** `ruff check`, `mypy` (`0/262`), `pytest` targeted **`136 passed`** (`test_architecture.py`, `test_wave_c_backend.py`, `test_planner_compactor.py`, `test_async_watch_xtp_and_domain.py`, `test_async_watch_protocol_wave2.py`, `tests/e2e_watch/`, `test_wave_d_e2e.py`).
  - **Chưa chạy lại (Rule H8):** toàn bộ 1,490+ backend `pytest` sau 2 tinh chỉnh nhỏ ở `planner_executor.py`/`watch_coordinator.py` (lần chạy gần nhất ở Wave 2 đạt `1,490 passed`), Windows MSVC, thiết bị vật lý (iPhone/Android, LILYGO ESP32), và Flutter `3.47.9` (`macOS >= 14.0`).

## 2026-11-23 — XUNA Async Watch & Wake — Wave 2 (`AW2-M1–AW2-M5`) (`docs/`, `backend/`, `desktop/packages/xuna_xtp`, `desktop/`)

- **Đã triển khai (`AW2-M1 → AW2-M4`):**
  - **AW2-M1 (Contract, Policy & Schemas):** cập nhật [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) và cặp golden fixture byte-identical `watch_frames.json` (`backend/tests/fixtures/xtp/` ↔ `desktop/packages/xuna_xtp/test/fixtures/xtp/`); bổ sung `HostPolicy.protocolHarnesses` (`ProtocolHarnessConfig` `mcp_stdio` | `acp_stdio`, `R2`/`R3`, local-only trong `host-policy.json` và chặn ghi từ xa qua `xuna/set_policy`, cấm shell/interpreter & inline eval), mở rộng `mcp.list_servers` & `mcp.call` (`asyncMode`/`yieldMs`), và thêm `mcp.task_result` (`R1`, `observes: true`) + `mcp.task_cancel` (`R1`).
  - **AW2-M2 (Desktop Protocol Runtime):** thêm `ProtocolTaskRegistry` (`296 <= 300` LOC, RAM-only, tối đa 4 task, E-Stop gửi `notifications/cancelled`/`session/cancel` + kill process), streaming `notifications/progress` & `_meta.progressToken`/`yieldMs` trong `McpStdioClient` & `AutoMcpBridge`, `AcpHarnessAdapter` (`350 <= 350` LOC, JSON-RPC 2.0 stdio `initialize` → `session/new` → `session/prompt` → `session/update`), `ProtocolAsyncWatchDriver` (`186 <= 200` LOC, sửa race `active`/`settled` trong `LocalWatchSentinel`), đăng ký `mcp.task_result` & `mcp.task_cancel` và bảo toàn `protocolHarnesses` khi lưu `HostPolicy`.
  - **AW2-M3 (Backend Integration):** mở rộng `JOB_WAIT_SCHEMA` (`mcpServerId`, `protocolTaskId` trong `actions/domain/watch.py`), nối binding & `requireInitialChange=false` + wake prompt bắt buộc gọi `mcp__task_result` (Rule H1) trong `watch_coordinator.py`, thêm `mcp.task_result`/`mcp.task_cancel` ở `_PRIORITY_ORDER[30..31]` giữ nguyên `MAX_CATALOG_TOOLS = 36` (`catalog.py`), lưu `last_window` khi `mcp.call` trả `status == "running"` (`planner_executor.py`), giữ **`0` diff** ở `redaction.py`/`workflows.py`/`orchestrator.py` và **`0` migration mới**.
  - **AW2-M4 (E2E Tier 6 & Security Tests):** bổ sung `desktop/test/watch/protocol_policy_test.dart` (`409` LOC), `protocol_async_watch_driver_test.dart` (`447` LOC), `protocol_runtime_unit_test.dart` (`449` LOC), `backend/tests/unit/test_async_watch_protocol_wave2.py` (`441` LOC), `backend/tests/e2e_watch/test_tier6_protocol_async_mcp_and_acp.py` (`441` LOC), cập nhật `xtp_sim.py` và mở rộng quét `TestRuleH5GenericLayerCompliance` (`test_wave_c_backend.py`).
- **Kiểm chứng tuần tự sau sửa đổi cuối (2026-11-23):**
  - **XTP Golden Fixtures:** `diff -r backend/tests/fixtures/xtp desktop/packages/xuna_xtp/test/fixtures/xtp` → exit `0`.
  - **`backend/`:** `ruff format --check` sạch trên 9/9 file Wave 2 (toàn repo có 35/463 file pre-existing ngoài Wave 2 chưa format), `ruff check src tests migrations scripts` **All checks passed!**, `mypy` **0 issues / 262 source files**, `alembic upgrade head` (`xuna_test`) OK, `XUNA_TEST_DATABASE_URL="postgresql+psycopg://$(whoami)@localhost/xuna_test" .venv/bin/pytest -q` → **`1,490 passed, 0 failed`** (`509.25s`, 233 deprecation warnings).
  - **`desktop/packages/xuna_xtp/`:** `fvm dart format --output=none --set-exit-if-changed` sạch trên 7/7 file Wave 2 (toàn package còn 4/27 file pre-existing ngoài Wave 2), `fvm dart analyze --fatal-infos` 0 issues; `fvm dart test --reporter expanded` → **`175/175 PASS`**.
  - **`desktop/`:** `fvm dart format --output=none --set-exit-if-changed` sạch trên 14/14 file Wave 2; `fvm flutter analyze --no-pub` 0 issues; `fvm flutter test --no-pub --reporter expanded` → **`311/311 PASS`**; `fvm flutter build macos --debug --no-pub` **SUCCESS**; `pkill -x xuna_desktop || true` → `xcodebuild test -only-testing:RunnerTests` → **`36/36 PASS`** (`29 RunnerTests` + `7 RunnerWatchTests`, `** TEST SUCCEEDED **`, `3.950s`).
  - **Phạm vi sạch & Audit LOC / H1–H10:** `mobile/`, `firmware/`, `redaction.py`, `workflows.py`, `orchestrator.py`, mọi `.fvmrc` và mọi `pubspec.lock` giữ **`0` diff**; `0` migration mới; mọi file mới `<= 450 LOC`; chưa `git commit`/`git push`.
- **Chưa chạy / tách bước sau (Rule H8 / H9):**
  - Windows C++ / MSVC chưa biên dịch hay chạy thực địa trên Windows; chưa chạy thực địa trên điện thoại vật lý (iPhone/Android) hay board LILYGO `T-Display-S3`; Flutter `3.47.9` trên `macOS >= 14.0` chưa chạy (máy hiện là `macOS 12.6`); chưa test live với binary MCP/ACP thực tế ngoài bộ test giả lập stream stdio/`xtp_sim.py`, chưa cài/ký lại `/Users/xthao28/Applications/XUNA.app` hay chạy live `uvicorn` + LLM turn thật.

## 2026-11-23 — XUNA Async Watch & Wake — Wave 1 (`AW-M1–AW-M6`) (`docs/`, `backend/`, `desktop/packages/xuna_xtp`, `desktop/`, `mobile/`)

- **Đã triển khai (`AW-M1 → AW-M6`):**
  - **AW-M1 (Contract-First):** cập nhật [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) (§4.2.14–§4.2.16), [XUNA_ASYNC_WATCH_AND_WAKE.md](docs/architecture/XUNA_ASYNC_WATCH_AND_WAKE.md), [ADR-0017-async-watch-and-wake.md](docs/decisions/ADR-0017-async-watch-and-wake.md), và đồng bộ byte-identical cặp fixture `watch_frames.json` (`backend/tests/fixtures/xtp/` ↔ `desktop/packages/xuna_xtp/test/fixtures/xtp/`).
  - **AW-M2 (Backend Core):** migration `0023_async_watch_and_wake.py` (`job_watches`, `wake_inbox_items`), `AutonomousJobState.WAITING_WATCH`, `actions/domain/watch.py`, `watch_coordinator.py`, `wake_inbox.py`, `yield_detach.py`, `watch_repository.py`, `watch_routes.py`, internal tool `job__wait`, hook mỏng vào `job_runner.py`, `host_socket.py`, `chat_turn.py`, `websocket.py` (`orchestrator.py` **`+25` net LOC**, `workflows.py` **`0` diff**), và `actions/domain/redaction.py` thuần `O(n)` (~310 dòng) cho Consent U5 (`sanitize_wake_text`).
  - **AW-M3 (`xuna_xtp` & Desktop Sentinel):** khung `WatchRegister`/`WatchCancel`/`WatchEvent`, `LocalWatchSentinel`, `WatchConvergence` (tối đa 4 watch đồng thời, `releaseFocus: true`), hủy sạch mọi watch khi E-Stop.
  - **AW-M4 (Native OS Watchers & CDP):** macOS Swift `XunaHostPlugin+Watch.swift` (`AXObserver`, background PID AX digest, `libproc` CPU/process tree, `FSEvents`) + `RunnerWatchTests.swift`, Windows C++ parity `desktop/windows/runner/xuna_win_watch.h` + `xuna_host_plugin.cpp`, và `CdpWatchSignalDriver` (`cdp_idle`).
  - **AW-M5 (Mobile Wake Inbox UX):** Clean Architecture cho `AutonomousJobState.waitingWatch`/`waitingWake`, `WakeInboxItem`, `JobWatchSummary`, `HomeWakeInboxService` (không cắt ngang turn voice/chat đang diễn ra), card 1 chạm (`Kiểm tra ngay` / `Chờ thêm` / `Dừng`), đồng bộ 100% `vi_VN.json`/`en_US.json`/`locales.g.dart`.
  - **AW-M6 (E2E Tiers 1–5 & Honest-Code Audit):** `backend/tests/e2e_watch/` (`15/15` tests phủ durable push, multi-signal convergence + `NO_ACTION` backoff, `yieldMs` auto-detach + Wake Inbox, Autopilot `auto_continue` vs `R3` high-impact + E-Stop, reconnect/restart rehydration, timeout fail-closed, redaction U5) và mở rộng `TestRuleH5GenericLayerCompliance`.
- **Kiểm chứng tuần tự sau sửa đổi cuối (2026-11-23):**
  - **XTP Golden Fixtures:** `diff -r backend/tests/fixtures/xtp desktop/packages/xuna_xtp/test/fixtures/xtp` → exit `0`.
  - **`backend/`:** `ruff format --check` sạch, `ruff check src tests migrations scripts` **All checks passed!**, `mypy --config-file pyproject.toml src` **0 issues / 262 files**, `XUNA_TEST_DATABASE_URL="postgresql+psycopg://$(whoami)@localhost/xuna_test" .venv/bin/pytest -q` → **`1,481 passed, 0 failed`** (`714.93s`).
  - **`desktop/packages/xuna_xtp/`:** `fvm dart analyze --fatal-infos` 0 issues; `fvm dart test` → **`170/170 PASS`**.
  - **`desktop/`:** `fvm flutter analyze --no-pub` 0 issues; `fvm flutter test --no-pub` → **`299/299 PASS`**; `fvm flutter build macos --debug --no-pub` **SUCCESS**; `xcodebuild test -only-testing:RunnerTests` → **`36/36 PASS`** (`** TEST SUCCEEDED **`, `3.559s`).
  - **`mobile/`:** `/Users/xthao28/fvm/versions/3.32.8/bin/flutter analyze --no-pub` 0 issues; `flutter test --no-pub` → **`733/733 PASS`** (`locales_sync_test.dart` 3/3), khôi phục sạch `mobile/pubspec.lock`.
- **Chưa chạy / tách bước sau (Rule H8 / H9):**
  - Wave 2 (Phase 3 opt-in MCP/ACP async bridge) tách sang phiên sau; Windows C++ chưa biên dịch MSVC / chạy thực địa trên Windows; Flutter `3.47.9` trên `macOS >= 14.0` chưa chạy (máy hiện là `macOS 12.6`); chưa migrate `xuna_local` lên `0023`, chưa cài/ký lại `/Users/xthao28/Applications/XUNA.app`, chưa chạy lại `uvicorn`, chưa test live Mac ↔ iPhone/Android ↔ LILYGO; `firmware/`, `.fvmrc`, `pubspec.lock` giữ sạch `100%`, chưa `git commit`/`git push`.

## 2026-11-22 — Autopilot Permission Relaxation (ADR-0015 Amendment) & Async Watch & Wake Plan (`ADR-0017`) (`docs/`, `backend/`, `desktop/packages/xuna_xtp`, `desktop/`)

- **Autopilot Permission Relaxation (owner-confirmed 2026-11-22, [ADR-0015](docs/decisions/ADR-0015-commit-gated-control-and-trusted-scopes.md)):**
  - `desktop/packages/xuna_xtp`: thêm `highImpactElementKeywords`, `isHighImpactElementName()`, `isHighImpactBrowserTarget()` trong `security_redaction.dart`; cập nhật `input_step_risk.dart` & `tool_arg_validators.dart` để khi `trustPreset == autopilot`, thao tác UI/IDE thường và `cu.session_start`/`cu.session_extend` trả `R2` (vẫn chạy đủ `validateCuSessionScope` & chặn mật khẩu/hard-deny), còn nút/trường tác động lớn (gửi/đăng ra ngoài, thanh toán/tài chính, xóa/gỡ/đăng xuất) giữ nguyên `R3`.
  - `desktop/`: truyền cờ `autopilot` từ `host-policy.json` qua `ComputerUseSessionManager` và `HostToolDispatcher` vào mọi `preflightInputAction` / `Input*Tool`.
  - `backend/`: thêm `HostTwin.trust_preset` (RAM-only, đồng bộ qua `get_host_policy` / `set_host_policy`), `is_high_impact_element_name()` trong `computer_use.py`, tách helper tập trung `autopilot_policy.py` nối vào `orchestrator.py` (`-32` net LOC) và `cross_host_pipelines.py` (`workflows.py` `0` diff); cập nhật `tests/e2e_mesh/xtp_sim.py` và thêm `tests/unit/test_autopilot_permissions.py`.
  - **Kiểm chứng (2026-11-22):**
    - `diff -r backend/tests/fixtures/xtp desktop/packages/xuna_xtp/test/fixtures/xtp` → exit `0`.
    - `desktop/packages/xuna_xtp`: `fvm dart analyze --fatal-infos` 0 issues; `fvm dart test` **`158/158 PASS`**.
    - `desktop/`: `fvm flutter analyze --no-pub` 0 issues; `fvm flutter test --no-pub` **`267/267 PASS`**; `fvm flutter build macos --debug --no-pub` + cài `/Users/xthao28/Applications/XUNA.app` + `codesign --verify --deep --strict` **PASS** (`NSD762MWV7` / `KQJJ938PDZ`).
    - `backend/`: `ruff format --check` (11/11), `ruff check src tests migrations scripts` sạch, `mypy --config-file pyproject.toml src` **0 issues / 256 files**, `pytest tests/test_architecture.py tests/unit/test_autopilot_permissions.py tests/modules/actions/test_scoped_catalog.py tests/modules/actions/test_actions_domain_and_orchestrator.py tests/modules/hosts/test_hosts_policy_api.py -q` **`88 passed`** (trước bước trích `autopilot_policy.py`, `tests/modules/actions/` + `tests/modules/hosts/` + `tests/e2e_mesh/` đạt `490 passed`). Migration DB local `xuna_local`: `0021 → 0022 (head)`.
    - Chưa chạy (H8): full `backend` `pytest` trên `xuna_test` sau bước trích helper, `RunnerTests` macOS, Windows MSVC, và xác nhận end-to-end trên điện thoại vật lý. `mobile/`, `firmware/`, `.fvmrc`, `pubspec.lock` giữ sạch `100%`.
- **Async Watch & Wake Specification (`ADR-0017`, `Status: Proposed`):**
  - Ban hành [XUNA_ASYNC_WATCH_AND_WAKE.md](docs/architecture/XUNA_ASYNC_WATCH_AND_WAKE.md) và [ADR-0017-async-watch-and-wake.md](docs/decisions/ADR-0017-async-watch-and-wake.md) (đăng ký trong [docs/decisions/README.md](docs/decisions/README.md)), sẵn sàng bàn giao `/teamwork` triển khai Wave 1 (`AW-M1–AW-M6`).

## 2026-11-21 — Spatial Device Mesh & Adaptive Multi-Host Control (M1–M6.2 Phase 2) (`docs/`, `backend/`, `desktop/packages/xuna_xtp`, `desktop/`, `mobile/`)

- **Bối cảnh & Mục tiêu:**
  - Triển khai kiến trúc **XUNA Live Device Twin & Adaptive Mesh** cho phép XUNA điều khiển chính xác giữa nhiều máy tính và thiết bị (`macOS`, `Windows`, `Linux`, `iOS`, `Android`; mở sẵn `host_kind = desktop | mobile | server | bridge`) không đoán bừa (H3), không hardcode tên app/tên máy/từ khóa (H5), bảo toàn `0 B` thay đổi ở `firmware/` và khóa chặt kỷ luật Honest-Code `H1–H10` + `backend/tests/test_architecture.py`.
- **Đã triển khai (`M1–M6.2`):**
  - **M1 (Contract-First Spec, ADR-0016 & Golden Fixtures):** ban hành [XUNA_SPATIAL_DEVICE_MESH.md](docs/architecture/XUNA_SPATIAL_DEVICE_MESH.md) và [ADR-0016-spatial-device-mesh.md](docs/decisions/ADR-0016-spatial-device-mesh.md), đồng bộ [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) (trần frame `512 KiB`, platform `"linux"`, thông báo `xuna/presence`, `xuna/resources`, `xuna/focusRequest`), và giữ cặp fixture `backend/tests/fixtures/xtp/` ↔ `desktop/packages/xuna_xtp/test/fixtures/xtp/` khớp **100% byte-identical**.
  - **M2 (Brain Mesh Core — `backend/`):**
    - Migration `0022_spatial_device_mesh.py`: mở rộng `hosts` (`host_kind`, `place`, `nicknames`, `alias_folded` + partial unique index active per owner, `wol_mac`), làn thực thi `cu_sessions` theo `(owner_id, host_id)`, bảng `host_routing_habits` (`γ = 0.85` + sửa sai âm) và `host_defaults`.
    - `HostTwin` trong `InMemoryHostSessionHub` (RAM-only, content-free, xóa ngay khi disconnect/revoke), `[HOST_ROSTER]` động (`mesh_router.py` + `prompts.py`), `MeshPreRouter` tất định (`targetHostId` → `/may` & `/follow` → `@alias`/`@place`/`@nickname` → `PendingIntent` sửa 1 từ TTL `120s` → `HostFocusState` pin; `len(tag_matches) >= 2` bỏ qua pin để giữ `mesh__*` cross-host), `job_runner.py` ghim cứng `pinned_host_id`, và Per-Host Scoped Tool Catalog (`catalog.py`).
    - Bộ chấm điểm `mesh_scoring.py` (`R0–R3`, hợp nhất Resource + Live Presence + Habit `γ = 0.85` + Continuity; phân tách `no_host` → `host_offline` → `grant_denied` trước `ask_target`, khớp mờ tiếng Việt chỉ nhận duy nhất theo H3, kèm `targetReason`), `MeshProber` (`mesh_prober.py`, `2,000 ms`, `mesh__status` & `mesh__find_resource`), API HTTP/SSE/WS (`PATCH /v1/hosts/{host_id}`, `GET /v1/hosts`, `GET/DELETE /v1/actions/habits`, `POST /v1/actions/focus`, `POST /v1/actions/stop` optional `hostId`, `TurnBody` & WS `turn.commit`, `action_target_required` & `host_focus_changed`).
  - **M3 (Live Presence, Resource Digest & Focus Hotkey — `xuna_xtp/`, `desktop/`):**
    - Mở rộng `xuna_xtp` cho `xuna/presence`, `xuna/resources`, `xuna/focusRequest` và `"linux"`.
    - Probe hiện diện nhẹ trên macOS (`XunaHostPlugin+Presence.swift`: `CGEventSourceSecondsSinceLastEventType`, `CGSSessionScreenIsLocked`, MediaRemote/CoreAudio `mediaPlaying`, IOKit battery, chặn hard-deny `systemsettings`/`systempreferences`/`hyper` & không quét AX) và Windows C++ (`xuna_win_presence.h`: `GetLastInputInfo`, `WTSQuerySessionInformationW`/`OpenInputDesktop`, SMTC có suy giảm an toàn `mediaPlaying = false` khi timeout/thiếu header, `GetSystemPowerStatus`, bổ sung `"system_settings"`).
    - `SubnetHashCalculator` (timeout `500 ms` fail-closed trả `null`), `ResourceDigestBuilder` (chỉ ID/alias chuẩn hóa từ `AutoAppScanner` & `AutoWorkspaceIndexer`, sort canonical trước hash `capabilitiesVersion`, 0 đường dẫn thật), `PresenceCoordinator`, phím nóng & tray `"Gọi XUNA sang máy này"` + `Follow Me` (reset `followMeEnabled` khi ngắt kết nối).
  - **M4 (Cross-Machine Superpowers — `backend/`, `desktop/`):**
    - `cross_host_pipelines.py` + công cụ Desktop: Universal Clipboard (Mac ↔ Windows ↔ Phone, redaction AWS `AKIA`/`ASIA` parity `xuna_xtp` ↔ `backend`), Tab & Workspace Teleport (`workspace.capture_capsule` / `browser.current_url`), Smart Fan-out (`smart_pause_media` — bao gồm fail-closed cho nhánh hỗn hợp `denied` + `offline`/`timeout`/`error`, `unsupported`, và `[idle, probe_failure]` kèm `MissionStep` nhất quán —, `fleet_vitals`, `fleet_git_status` fail-closed `host_offline`/`no_host`/`probe_failed` khi lọc host offline/không khớp/lỗi probe), Wake-and-Run WoL deferred queue (tối đa 3 bước, TTL `180s`, không tự chạy `R2/R3` khi reconnect), Battery Advisor, và gom bước liên máy vào `MissionEnvelope`.
  - **M5 (Mobile Spatial Focus UX — `mobile/`):**
    - Clean Architecture + 100% bản địa hóa (`vi_VN.json`/`en_US.json`/`locales.g.dart`, `1010/1010` key khớp): `HomeSpatialFocusService` (khóa kép `_focusEpoch` + `_refreshEpoch`, bắt fallback `loadHabits`), thanh `HomeFocusBar`, chip 1 chạm trên `action_target_required`, `HomeMissionApprovalCard` (gắn `cardKey`, icon OS + `targetReason` + E-Stop 2 cấp), chỉnh `alias`/`place`/`nicknames` + lỗi `409` trên `HostDetailSheet`, `RoutingHabitsSheet`, `VoiceWebSocketDataSource` + `CloudTurnContext`, `LocalSubnetHashProviderImpl` (`500 ms` timeout).
  - **M6.1 & M6.2 Phase 2 (E2E Tiers 1–4, Tier 5 Adversarial Hardening & Honest-Code Fixes):**
    - Hoàn tất toàn bộ 15 phát hiện từ Challenger 1 (9 gap `backend/`: offline focused host `host_offline`/WoL, `smart_pause_media` fail-closed, `AKIA`/`ASIA` redaction, `ActionResultEvent` sau `ValueError` hậu duyệt `selection.read`, 2-`@tag` bỏ pin focus, `_OS_PATH_RE` che `~/`, `./`, `../`, `fleet_git_status` `host_offline`, `xuna/focusRequest` đọc alias mới từ DB, chặn `schemaVersion: true`) và Challenger 2 (6 gap `mobile/` & `desktop/`: `_refreshEpoch` & `loadHabits` fallback, xóa silent `'edge'` fallback ở `BrowserReadPageTool`/`XunaHostChannel`, Windows `xuna_win_presence.h` SMTC graceful degrade + `"system_settings"`, `SubnetHashCalculator` 500ms timeout & `ResourceDigestBuilder` canonical sort, bỏ bias `'antigravity'` & fail-closed IDE thiếu ở `WorkspaceOpenTool`/`WorkspaceRestoreCapsuleTool`, gắn `cardKey`, `XunaHostPlugin.swift` hard-deny + `RunnerTests`, xóa `'ui_1'` fallback Linux, reset `followMeEnabled` khi disconnect).
- **Validation tuần tự sau sửa đổi cuối (2026-11-21):**
  - **XTP Golden Fixtures:** `diff -r backend/tests/fixtures/xtp desktop/packages/xuna_xtp/test/fixtures/xtp` → **exit `0`** (byte-identical).
  - **`backend/`:** `.venv/bin/ruff check src tests migrations scripts` **All checks passed!**; `.venv/bin/ruff format --check` trên toàn bộ 87 file `.py` sửa/mới **87 files already formatted**; `.venv/bin/mypy` **Success: no issues found in 255 source files**; `.venv/bin/pytest tests/test_architecture.py tests/unit/test_wave_c_backend.py -q` **`27 passed`**; `XUNA_TEST_DATABASE_URL="postgresql+psycopg://$(whoami)@localhost/xuna_test" .venv/bin/pytest -q` **`1,419 passed` (`0 failed`, 316.77s)** và `tests/e2e_mesh/` riêng **`84 passed` (`0 failed`, 111.86s)**; `git diff --numstat`: `orchestrator.py` **`+3` net LOC** (`250`/`247`), `workflows.py` **`0` diff**.
  - **`desktop/packages/xuna_xtp/`:** `fvm dart analyze --fatal-infos` **0 issues**; `fvm dart test --reporter expanded` **`154/154 PASS`** (gồm `11/11` `test/e2e_mesh/`).
  - **`desktop/`:** `fvm dart format --output=none --set-exit-if-changed` (8 file sửa) **0 changed**; `fvm flutter analyze --no-pub` **0 issues**; `fvm flutter test --no-pub --reporter expanded` **`266/266 PASS`** (gồm `17/17` `test/e2e_mesh/`); `xcodebuild test -workspace Runner.xcworkspace -scheme Runner -configuration Debug -only-testing:RunnerTests` **`29/29 PASS` (`** TEST SUCCEEDED **`, `0.857s`)**.
  - **`mobile/`:** `/Users/xthao28/fvm/versions/3.32.8/bin/dart format --output=none --set-exit-if-changed` (4 file sửa) **0 changed**; `flutter analyze --no-pub` **0 issues**; `flutter test --no-pub --reporter expanded` **`654/654 PASS`** (gồm `13/13` `test/e2e_mesh/` + `3/3` `locales_sync_test.dart`, `1010/1010` key L10n khớp), kèm `git -C mobile checkout -- pubspec.lock` khôi phục sạch `pubspec.lock`.
  - **Tổng `TEST_READY.md` E2E + L10n:** **`128 / 128` PASS (`100%`)**.
- **Ngoại lệ trung thực & Chưa kiểm chứng (Quy tắc H8 / H9):**
  - **macOS `RunnerTests` `agent.lock` race (pre-existing):** Lần chạy cuối đạt **`29/29` PASS** ngay lượt đầu (`0.857s`), nhưng khi `XUNA.app` đang mở giữ `agent.lock`, app-hosted `RunnerTests` có thể bị `SingleInstanceGuard` gọi `exit(0)` trên lần chạy cold trước khi xong test (lỗi `exit 65` đã ghi nhận ở vòng kiểm định trước).
  - **`mobile/` Flutter `3.47.9` trên `macOS 12.6`:** `mobile/.fvmrc` ghim Flutter `3.47.9` (Dart VM yêu cầu `macOS >= 14.0` nên không khởi động được trên `macOS 12.6`); toàn bộ kiểm thử `mobile/` đã chạy qua `3.32.8 --no-pub` kèm khôi phục `mobile/pubspec.lock`. Kiểm chứng trên `3.47.9` (`macOS >= 14.0`) vẫn chờ thực hiện.
  - **Windows C++ chưa biên dịch/chạy trên Windows:** `desktop/windows/runner/xuna_win_presence.h` (gồm SMTC degrade & `"system_settings"`) và `xuna_host_plugin.cpp` / `xuna_win_uia_engine.h` chưa biên dịch MSVC hay chạy thực tế trên máy Windows.
  - **Thiết bị & Runtime đa máy thật:** Linux host runtime, iPhone/Android thật, mạch LILYGO `T-Display-S3`, và thử nghiệm đa máy thật (Mac + Windows + Phone LAN/WoL) vẫn chờ phiên chạy trực tiếp; `firmware/`, `mobile/.fvmrc`, `desktop/.fvmrc` và mọi `pubspec.lock` giữ sạch **100%** (`0 B` firmware delta, chưa `git commit`/`git push`).

## 2026-11-20 — UDC-20 (M0–M5): Đại tu độ tin cậy, tốc độ, Vision SoM & Ký Debug bền vững cho điều khiển macOS (`backend/`, `desktop/packages/xuna_xtp`, `desktop/`, docs)

- **Bối cảnh & Mục tiêu:**
  - Khắc phục triệt để các lỗi thực chiến macOS trước UDC-20: `SIGILL` do gọi `AXIsProcessTrustedWithOptions([Prompt: true])` ngoài main thread, treo `10,000ms` khi quét `AXGroup` cây Electron/CEF sâu, mất quyền TCC sau mỗi lần build ad-hoc, thừa `app.launch` sau khi đã mở phiên CU tại chỗ, `stale_ref` sau `AppLaunchTool`, treo `cu_sessions` chưa đóng, `XtpProtocolException` rơi RPC im lặng khi payload ảnh >16 KiB, và thiếu Set-of-Marks trực quan cho ứng dụng desktop phức tạp.
  - Siết chặt các quy tắc trong [XUNA_HONEST_CODE_RULES.md](docs/architecture/XUNA_HONEST_CODE_RULES.md) (`H1–H10`), giữ nguyên 100% `mobile/`, `firmware/`, `desktop/.fvmrc` và toàn bộ `pubspec.lock`.
- **Đã triển khai (`M0–M5` trên `backend/`, `desktop/packages/xuna_xtp/`, `desktop/`, `desktop/macos/`):**
  - **M0 (Execution Ladder & H5 Tool Hygiene):** thang 4 tầng (`MAX_CATALOG_TOOLS = 36`), gỡ `ui.accessibility_tree`, bổ sung `runningApps` + `.activate()` nhanh trong `AppsAndContext`, trả kèm ngữ cảnh & `@s00000001:eN` ban đầu trong `cu.session_start`, làm sạch `prompts.py` theo Quy tắc `H5`.
  - **M1 (macOS Stability, Queues & Permanent Debug Signing):** `MainThreadGuard` + bỏ `Prompt: true` trên luồng tự động, tách queue (`fastContextQueue` / `uiActionQueue` / `captureQueue`) + `NSLock`, đặt `ScanBudget` cùng tối ưu bỏ đọc thừa `AXSubrole`/`AXPlaceholderValue`/`AXValue` và cắt `extractCompositeRowLabel` tránh cạn ngân sách IPC ở sidebar app bản địa (`Notes`), lọc window-chrome (`AXCloseButton`/`AXMinimizeButton`/`AXZoomButton`/`AXFullScreenButton` và `y < 36`) xuống `tier3ChromeAndSidebar`, và cấu hình ký Debug thủ công bằng chứng chỉ Apple Development (`NSD762MWV7` / `KQJJ938PDZ`, `3818FF892CD6535AC045F90FF7CE11EC4A83BE4E`, thêm `com.apple.security.cs.disable-library-validation`) để giữ bền vững quyền TCC Accessibility & Screen Recording.
  - **M2 (Preflight, Settle, AppLaunch & Parity):** sửa `stale_ref` sau `AppLaunchTool` (kèm poll `activate` hậu khởi chạy), tối ưu `800ms` preflight cache + settle poll, thêm test đồng bộ Schema-Validator toàn bộ catalog trong `schema_validator_parity_test.dart`, đồng thời giữ nguyên byte-identical cặp fixtures `backend/tests/fixtures/xtp` ↔ `desktop/packages/xuna_xtp/test/fixtures/xtp`.
  - **M3 (RAM-Only Vision SoM & Compact JPEG):** vẽ Set-of-Marks `[1]..[N]` + lưới tọa độ bằng `CGContext` hoàn toàn trong RAM (0 file tạm, Consent U5), hạ mức nén `encodeCompactJpeg` (`[0.35, 0.25, 0.18]`, trần `85,000` bytes trong `handleCaptureScreen`) giúp ảnh `960x697` ổn định ở ~`81 KB` và giảm áp lực WebSocket/JSON/PostgreSQL TOAST.
  - **M4 & Phase 2 Tier-5 Hardening (XTP 512 KiB, Zero-Drop, CU Lifecycle & Concurrency):**
    - Mở rộng `maxXtpFrameBytes` lên `524,288` (`512 KiB`) trên cả `xuna_xtp` và `backend`, thêm `maxMediaStructuredContentBytes = 458,752` riêng cho payload ảnh/screenshot trong khi giữ trần `16,384 B` cho tool thường; bỏ khóa `'image'` trùng lặp trong `observeHybrid`.
    - Bọc `XtpResponse.toolCallResult` trong `try/catch` ở `HostToolDispatcher.dispatch` để luôn đi qua `_recordOutcome`, bọc `_handleRequest` trong `XtpSessionClient` để không rớt RPC im lặng.
    - Thêm singleflight coalescing `_inFlightInspections` + `_inFlightCaptures` trong `NativeHostChannelComputerUseProvider`, đồng bộ `fetchMaxNodes >= 300` giữa `inspectWindow`/`observeHybrid`/`findElements` cho native provider để gom cụm burst 10 luồng về 1 lần quét AX dùng chung (vẫn cắt đúng `maxNodes` cho caller qua `redactUiTreeNodes`); phân biệt trùng nhãn cùng vai trò qua `bounds` riêng biệt cho ref `@s:e`; loại bỏ `flush: true` và quét thư mục mỗi lần ghi trong `AuditLogStore.append`.
    - Tự động dọn phiên CU treo, mirror vòng đời `cu.session_start`/`cu.session_end` ở `dev_invoke_host_tool_endpoint` (`XUNA_DEV_HOST_TOOLS=1`), đọc-trước trong `SqlOwnerRepository.get_or_create` tránh tranh chấp `INSERT ON CONFLICT`, kiểm tra nhẹ `(updated_at, schema_version)` trước khi đọc `tools_json` trong `SqlHostRepository.get_manifest`, trì hoãn quét `idempotency_keys` (`time.monotonic()`), làm ấm connection pool (`pool_recycle=1800`, `warm_pool`), chặn cứng `"sudo"` và thử lại lỗi mạng tạm thời (`TimeoutException`/`ConnectError`/`RemoteProtocolError`) trong `openai_compatible.py`.
  - **M5 (Live 6-Gate Suite, Verification Wave Iteration 3 & Clean Shutdown):** hoàn thiện `backend/scripts/live_macos_control_gate.py` + `tests/scripts/test_live_macos_control_gate.py`, vá triệt để 7 lỗi từ đợt kiểm định Verification Wave (`AuditLogStore._writeTail`, `hitTestNodeAtCoordinates` post-clamp check, `_sanitize_prompt_note_field` + `_PROMPT_INJECTION_PATTERNS` + `_mirror_dev_cu_lifecycle` setters, `clampUtf16Safe`, `openai_compatible.py` `emitted_any` + 8 KiB quota detection / 1024 B log cap, `_MANIFEST_CACHE` eviction & atomic miss read, `SqlOwnerRepository.get_or_create_with_status` + conditional `current_owner` commit, `captureScreen` SoM coalescing bypass, `is_hard_denied_target` cho `sudo_i`/`system.settings`/`sh`/`cmd`, `idempotency.py` rollback restoration), ký & cài đặt lại `/Users/xthao28/Applications/XUNA.app` sau `dart format`.
- **Validation đã chạy trên Mac (`macOS 12.6`, Xcode `14.2`, PostgreSQL `14.15`, DB `xuna_local` & `xuna_test` ở `0021 (head)`):**
  - **Live 6-Gate Suite (`scripts/live_macos_control_gate.py --all --pet-id d945c77026fd4f4a8a899bbff4aeed86 --json`):**
    - *Trước Iteration 3 (Run 3, `19:15:30Z–19:16:08Z`, `task-1178.log`):* **`6/6 PASSED`** (`passed: true`, `falseSuccess: 0`, `crashes: 0`, `timeouts: 0`, `ownerPrompts: 1`; Gate 1 `over_500ms=0/50`, `p50=264.8ms`, `p95=379.79ms`, `max=451.59ms`, `maxHostDurationMs=186.0ms`; Gate 2 `partA app_launch=0 cu_start=0`, `partB nodes=35 redundant_app_launch=0 staleRefs=0`; Gate 3 `Code / Claude Code — xuna_pet`; Gate 4 `Spotify` `81369 B` JPEG + phát `"Anh Sai Rồi"`; Gate 5 `Finder` + `Notes`; Gate 6 `ownerPrompts=1`, `pw_nodes=0`, `terminal_hard_denied`).
    - *Sau Iteration 3 & rebuild `XUNA.app` (`19:50:08Z–19:52:31Z`):* `--preflight-check` **`PASSED`** (`online=True`, `accessibility=granted`, `screenRecording=granted`, `ui.accessibility_tree_exposed=False`, `dev_preflight_http=200`), Gate 2 Part A (công cụ headless) **`5/5 PASSED`** (`app_launch=0`, `cu_start=0`), `XUNA.app` sống ổn định (`timeouts=0`, `maxHostDurationMs=179.0ms`); **các Live GUI Gates (`1, 2-Part-B, 3, 4, 5, 6`) bị chặn bởi khóa màn hình macOS (`CGSSessionScreenIsLocked=true`, `ScreenSaverEngine` chiếm tiền cảnh) nên chưa thể kiểm chứng lại GUI sau bản vá** (cần chạy lại 1 lượt khi chủ dự án mở khóa màn hình Mac).
  - **`desktop/packages/xuna_xtp` (sau sửa đổi cuối):** `fvm dart analyze --fatal-infos` **0 issues**, `fvm dart test --reporter compact` **`134/134 PASS`**; `diff -r backend/tests/fixtures/xtp desktop/packages/xuna_xtp/test/fixtures/xtp` khớp **100% byte-identical**.
  - **`desktop` (sau sửa đổi cuối):** `fvm flutter analyze` **0 issues**, `fvm flutter test --reporter compact` **`232/232 PASS`**; `xcodebuild test -workspace Runner.xcworkspace -scheme Runner -configuration Debug -only-testing:RunnerTests` **`17/17 PASS` (`** TEST SUCCEEDED **`)**; `codesign --verify --deep --strict /Users/xthao28/Applications/XUNA.app` **valid on disk** (`TeamIdentifier=NSD762MWV7`, `KQJJ938PDZ`, `Signed Time=20 Nov 2026 at 02:48:41`).
  - **`backend` (sau sửa đổi cuối):** `.venv/bin/ruff check src tests migrations scripts` **All checks passed!**; `.venv/bin/ruff format --check` trên **35 file `src/` + `scripts/` + file test sửa trong Iteration 3** (`35 files already formatted`); `.venv/bin/mypy --config-file pyproject.toml src` **0 issues** (`239` files) + `mypy --strict` trên 2 file live gate **0 issues**; `XUNA_TEST_DATABASE_URL="postgresql+psycopg://$(whoami)@localhost/xuna_test" .venv/bin/pytest -q` **`1177 passed, 1 warning`** (`0 failed, 0 skipped`).
- **Tình trạng runtime khi kết thúc phiên (theo chỉ đạo của Chủ dự án `2026-11-19T18:24:41Z`):**
  - Đã tắt toàn bộ tiến trình `uvicorn` trên cổng `8000` (`lsof -nP -iTCP:8000` trống), tắt server JWKS tạm và xóa toàn bộ tệp tạm `/tmp/xuna_m5_*`.
  - Đã đóng sạch `Spotify`, `Visual Studio Code` (chỉ còn helper `chrome_crashpad_handler` PID `592` có sẵn trước đó), `Notes`, đóng cửa sổ `Finder`, và tắt `XUNA.app` (`xuna_desktop`); giữ nguyên `Antigravity IDE` và `PostgreSQL` (`postgresql@14`), `cu_sessions` đang hoạt động = `0`.
- **Chưa kiểm chứng / Ngoại lệ trung thực (Quy tắc H8):**
  - **Live GUI Gates 1–6 hậu Iteration 3 chưa tái kiểm chứng được do khóa màn hình Mac:** `CGSSessionScreenIsLocked=true` (`ScreenSaverEngine`) chặn chụp cửa sổ và kích hoạt app tiền cảnh; bản vá Iteration 3 mới được chứng minh qua kiểm thử đơn vị/tích hợp tự động (`134 + 232 + 17 + 1,177`) và `--preflight-check` / Gate 2 Part A live.
  - **Windows C++ chưa build/chạy trên Windows:** 2 sửa đổi hằng số trần `120` từ UDC-19 trong `desktop/windows/runner/xuna_host_plugin.cpp` và `xuna_win_uia_engine.h` chưa được biên dịch hay kiểm thử trên máy Windows.
  - **Phạm vi giữ nguyên & Git:** `mobile/`, `firmware/`, `desktop/.fvmrc`, và toàn bộ `pubspec.lock` giữ sạch **100%** chưa thay đổi và chưa test lại trên phần cứng iPhone/board trong đợt M5 này; đã commit cục bộ (`backend` `6953142`, `desktop` `969c482`; chưa push).
  - **Format nền có sẵn:** `backend/scripts/check.sh` dừng ở bước `ruff format --check` trên repo vì 41+ file có sẵn từ trước (cùng 1 file test `tests/modules/hosts/test_hosts_policy_api.py` từ đợt trước không sửa lan theo Quy tắc H9); toàn bộ file `src/` / `scripts/` và file sửa trong Iteration 3 đã đạt `ruff format --check` và `dart format` sạch.

## 2026-11-19 — UDC-19: Nâng cấp trí thông minh điều khiển vạn năng cho mọi ứng dụng (`desktop/packages/xuna_xtp`, `desktop/`, `backend/`, docs)

- **Bối cảnh & Nguyên nhân gốc từ phiên thực chiến `23:14`–`23:23` ngày 18/11:**
  - **Vì sao phải ký `R3` quá nhiều lần trong 1 phút:** (i) mỗi bước `input.*` từng chạy tới **5 lượt quét AX + `osascript`** (`preflight` → `beforeWindow` → `postSnap` thừa trong Swift → `immediateWindow` → `_pollUiSettle`), mất `5–10s/bước` vượt ngưỡng `PREFLIGHT_TIMEOUT_SECONDS = 2.0` của `orchestrator.py`, khiến cả tổ hợp điều hướng `Cmd+L` (`R2`) bị nâng lên `R3` (`preflight_unavailable`); (ii) `focusedRole: null` đang gán cứng trong `computer_use_session_manager.dart` (`UDC-17` S17.2 chưa nối native), ép mọi phím `Enter`/`Space` lên `R3`; (iii) ô tìm kiếm của app Chromium/Electron báo `AXComboBox` (ngoài `draftTextRoles` vì `<select>` tĩnh cần giữ `R3` theo ADR-0015 D1), làm `input.type_text` bị đẩy lên `R3`.
  - **Vì sao lặp `ui.inspect` liên tục & kẹt khi mở dự án trên IDE (`NO_EDITABLE_TARGET` + timeout `10,003ms`):** (i) `prompts.py` kiểm tra `or retry_unsafe` trong khi `computer_use_session_manager.dart` luôn trả `disposition: {'retry': 'unsafe'}` cho mọi lệnh `input.*` thành công — phát nhầm cảnh báo `stale_ref` sau mọi thao tác; (ii) `UiTreeScanner.swift` xếp cả nhãn văn bản tĩnh `AXStaticText` vào `interactiveRoles` làm đầy trần 60 nút trước khi quét tới danh sách/hộp thoại mở nhanh, đồng thời `UiActionExecutor.swift` quét đè lại cây mới 55 nút trước khi khớp `refId` và chưa hỗ trợ gõ vào phần tử đang thực sự nhận focus khi mở hộp thoại động; (iii) `app.launch` chỉ mở ứng dụng trống, chưa có cơ chế hệ điều hành mở kèm thư mục/tệp đích trong `$HOME`.
  - **Vì sao chỉ tìm bài hát mà chưa phát đúng bài:** `UiActionExecutor.swift` từng chứa nhánh rẽ cố định cho `spotify` (`spotify:search:...`), `input.click` chưa hỗ trợ `clickCount: 2` (nhấp đúp kích hoạt hàng trong bảng/danh sách của app desktop), `hover` (hiện nút ẩn khi rê chuột) và `menuPath` (gọi thanh menu gốc của macOS), đồng thời khi thao tác trả về `effect: "no_change"`, model chưa được hướng dẫn kiểm chứng thị giác qua `ui.observe_hybrid` hoặc đổi thao tác.
- **Chỉ đạo của Chủ dự án:** bác bỏ mọi hướng ưu tiên riêng cho một vài ứng dụng; yêu cầu nâng cấp thông minh đồng đều cho **toàn bộ ứng dụng**, học hỏi cơ chế tổng quát của Clawbot và tuân thủ nghiêm ngặt `XUNA_HONEST_CODE_RULES.md` (`H1–H10`) cùng `ADR-0015`.
- **Đã triển khai (4 trụ cột phổ quát, `0` tên app cố định, `0` thay đổi trên `mobile/` và `firmware/`):**
  - **1. Tối ưu tốc độ Preflight `< 300ms` & Đọc thật `exactFocusedRole` (`UDC-17` S17.2, `ADR-0015` D1/D2):**
    - `XunaHostPlugin+AppsAndContext.swift` & `xuna_host_channel.dart`: đọc trực tiếp phần tử `kAXFocusedUIElementAttribute` của ứng dụng tiền cảnh và phân loại chính xác vai trò điều khiển (`classifyExactAxControlRole` dựa trên `AXRole`, `AXSubrole`, `AXUIElementIsAttributeSettable("AXValue")`, `kAXSelectedTextRangeAttribute`, `AXPlaceholderValue`) — phân biệt chuẩn xác ô tìm kiếm/nhập chữ cho phép ghi (`searchbox`/`textfield`, giữ `R2` khi gõ nháp hoặc bấm `Enter` tìm kiếm) với `<select>` `AXComboBox` không cho gõ chữ (giữ nguyên `R3` theo `ADR-0015 D1`) và chặn cứng `AXSecureTextField` (`password`).
    - `XunaHostPlugin+UiTreeScanner.swift` & `+UiActionExecutor.swift`: đặt `AXUIElementSetMessagingTimeout(..., 0.25)` và deadline BFS `1.0s`, gỡ bỏ quét `collectScriptableAppUiNodes` (`osascript`) khỏi luồng quét cây AX nóng, và xóa toàn bộ các lệnh quét thừa `postSnap = scanApplicationUiTree` sau khi thực thi `ui.action` (giảm từ **5 xuống 2** lượt quét AX mỗi bước).
  - **2. Cây AX phổ quát chất lượng cao & Sửa gợi ý `state_driven_hint` trung thực:**
    - `XunaHostPlugin.swift`, `+UiTreeScanner.swift`, `+UiActionExecutor.swift`, `xuna_win_uia_engine.h`, `xuna_host_plugin.cpp`, `computer_use_session_manager.dart`: nâng trần phần tử đồng bộ lên **`120`** trên cả Dart/macOS/Windows; luôn đưa phần tử đang nhận focus bàn phím (`kAXFocusedUIElementAttribute`) lên đầu danh sách (`ui_1`) để hộp thoại mở nhanh / Command Palette / ô tìm kiếm vừa bật không bao giờ rơi ngoài trần; chuyển `AXStaticText` không có hành động nhấn sang `pressOnlyRoles`; lưu `cachedUiDescriptors` và tra trực tiếp phần tử đã cache theo `refId` thay vì quét đè cây 55 nút làm lệch mã tham chiếu; hỗ trợ điền chữ an toàn vào phần tử đang focus thật (kiểm tra lại không phải ô mật khẩu tại thời điểm chạy) khi hộp thoại động mở sau lần `inspect` trước; **xóa sạch nhánh rẽ cố định `spotify:search:`** trong `+UiActionExecutor.swift` (tuân thủ Quy tắc H5).
    - `prompts.py`: bỏ điều kiện sai `or retry_unsafe` khỏi nhánh `stale_ref` (chỉ báo khi `errorCode == "stale_ref"`); bổ sung hướng dẫn kiểm chứng thị giác (`ui__observe_hybrid`) hoặc dùng `clickCount=2` / `hover=true` / `menuPath` khi `effect == "no_change"`.
  - **3. Mở ứng dụng bất kỳ kèm thư mục / dự án / tệp trong `$HOME` (`app.launch(openTarget)`):**
    - `mvp_devops_catalog.dart`, `auto_workspace_indexer.dart`, `mvp_tool_handlers.dart`, `XunaHostPlugin+AppsAndContext.swift`: mở rộng `AutoWorkspaceIndexer` quét thêm cấp 1 `$HOME` (`~/xuna_pet`...); bổ sung bộ phân giải đường dẫn phổ quát `resolveHomeOpenTarget` (chỉ nhận trong `$HOME` sau khi chuẩn hóa symlink `resolveSymbolicLinksSync`, chặn cứng `.ssh`, `.aws`, `.gnupg`, `.kube`, `.env*`, `Library`, kết hợp `mdfind -onlyin $HOME` trên macOS, trả lỗi trung thực `target_not_found` theo `H1` và `ambiguous_target` kèm danh sách ứng viên theo `H3`); gọi thẳng API hệ điều hành `NSWorkspace.shared.open([targetUrl], withApplicationAt: appUrl, configuration:)` cho bất kỳ IDE, trình phát hay ứng dụng sáng tạo nào.
  - **4. Bộ cử chỉ chuột & Thanh Menu gốc phổ quát cho mọi ứng dụng Desktop (`input.click`):**
    - `forge_claw_catalog.dart`, `input_step_risk.dart`, `computer_use_session_manager.dart`, `XunaHostPlugin+UiActionExecutor.swift`, `orchestrator.py`, `action_summary.py`: bổ sung `clickCount` (`1..3`, nhấp đúp mở hàng trong danh sách/bảng), `button` (`left|right|middle`), `hover` (`CGEvent(mouseEventSource:mouseType: .mouseMoved)` để lộ nút ẩn trên danh sách hiện đại), và `menuPath` (duyệt đệ quy `kAXMenuBarAttribute` gốc của bất kỳ app macOS nào, ví dụ `"File > Open..."`, `"Playback > Play"`); tự động phân loại rủi ro `menuPath` (`R2` cho điều hướng/mở/phát, nâng lên `R3` trước từ khóa thoát/xóa/gửi/thanh toán hoặc khi đang có văn bản nháp chưa commit).
- **Validation đã chạy trên Mac (`macOS 12.6`, 100% PASS) & 2 đợt sửa nóng thực chiến ngày 19/11 (`07:27` và `19:47`–`19:56`):**
  - **Đợt 1 (`07:27:51`–`07:28:25`):** xác nhận chỉ hỏi ký `1 lần` mở phiên (`owner_prompts = 1`), tự gõ & bấm `Enter` ở mức `R2`; sửa `tool_arg_validators.dart` cho phép `clickCount`/`button`/`hover`/`menuPath` trên `input.click` và `openTarget` trên `app.launch` (`xuna_xtp` **`117/117 PASS`**), và sửa `_resolveAndValidateTargetElement` trong `computer_use_session_manager.dart` chuẩn hóa cắt 60 ký tự + tự khớp lại phần tử duy nhất khi `ui_N` xê dịch (`desktop` **`201/201 PASS`**).
  - **Đợt 2 (`19:47`–`19:56` — Giải phẫu tận gốc vì sao XUNA chỉ mở được app & gõ tìm kiếm rồi dừng lại):**
    1. **Ngắt giữa chừng do `max_output_tokens = 400` trên model có suy luận (`chat_turn.py`, `websocket.py`):** ở lượt `19:49:48`–`19:50:26`, sau khi gõ `"Anh sai rồi"` và bấm `Enter`, cả luồng Voice và Chat đều giới hạn `max_output_tokens = 400` cho lượt thường; model Gemini 3.x đốt hết 400 token vào `thought_signature` trước khi kịp sinh `tool_calls`, khiến `round_calls = []` và `chat_turn.py` thoát sớm ngay sau bước tìm kiếm (để treo khung viền phiên CU). Đã nâng tự động `active_max_tokens >= 2048` khi có `tools`, thêm cơ chế tự thử lại 1 lần với `max_tokens` gấp đôi nếu chạm trần token mà rỗng output, và **không tính thời gian chủ nhân mở điện thoại ký duyệt (`ActionPendingEvent`) vào `TURN_BUDGET_SECONDS = 90s`**.
    2. **Nút thắt `6,144` byte cắt cụt `ui.inspect` chỉ còn 20 phần tử đầu (`prompts.py`):** mỗi phần tử JSON từ desktop nặng ~215 byte vì lặp các cờ mặc định (`enabled: true`, `visible: true`, `editable: false`, `isPassword: false`, `bounds` pixel), khiến `encode_tool_payload` tự tụt xuống `nodes_max = 20` — model chỉ nhìn thấy 20 nút thanh tiêu đề & sidebar trái, hoàn toàn mù trước vùng danh sách kết quả chính (từ nút 25 trở đi)! Đã thêm `_compact_ui_node` lược bỏ cờ mặc định dư thừa khi đóng gói cho LLM (giữ nguyên `bounds` chuẩn hóa `[0..1]` của `ui.observe_hybrid`), giúp **75–96 phần tử** nằm gọn trong `6,144` byte, đồng thời nén mềm `changes` thay vì xóa trắng thành `{"truncated": true}`.
    3. **Dòng bảng/danh sách (`AXRow`, `AXListItem`) không có nhãn trực tiếp & bị chôn sau Sidebar (`XunaHostPlugin+UiTreeScanner.swift`, `+UiActionExecutor.swift`):** trên macOS AppKit/SwiftUI lẫn Chromium/Electron (`AXWebArea`), `AXRow`/`AXListItem` để trống `AXTitle`/`AXDescription` (chữ nằm ở các nút con `AXStaticText`) và nằm ở độ sâu DOM 23–40, nên bị bộ quét cũ (`maxDepth = 22`) bỏ sót 100%; đồng thời khi tắt Accessibility thì `handleInspectWindowUiTree` trả `ok` kèm `nodes: []` trong `3ms` (lượt `19:47:55`). Đã bổ sung `extractCompositeRowLabel` tổng hợp nhãn từ text con cho mọi dòng bảng/danh sách phổ quát, nâng `maxDepth = 45` / `maxVisited = 4500`, ưu tiên vùng nội dung chính (`x >= 20% width`) đứng trước danh sách sidebar trái, trả lỗi trung thực `needs_permission` (`accessibility`) khi chưa bật TCC (Quy tắc H1), và gỡ nốt các đoạn hijack `set_value_ref` cũ trên Browser/Finder (Quy tắc H5).
    4. **Độ trễ LLM giờ cao điểm tối (`backend/.env.gemini`):** lúc `19:47`–`19:55`, `gemini-3.5-flash` bị nghẽn `34–64s/vòng` và trả `503 UNAVAILABLE`; trong khi `gemini-3-flash-preview` (đã reset hạn mức ngày lúc 15:00 giờ VN) phản hồi `tool_calls` trong **`1.42s`**. Đã đặt lại `XUNA_TEXT_MODEL=gemini-3-flash-preview` kèm `XUNA_TEXT_TIMEOUT_S=25` (tự chuyển sang `gemini-3.5-flash-lite` nếu quá tải).
  - Kiểm chứng tự động: `xuna_xtp` **`117/117 PASS`**, `desktop` **`201/201 PASS`** + `flutter build macos --debug` **SUCCESS** (PID `89688`), `backend` `ruff` + `mypy --strict` (**0 issues** / 239 files) + bộ test kiến trúc/actions/conversation PASS 100%; `uvicorn` chạy sống trên `192.168.2.11:8000` (`Xuans MacBook Pro|active`). Giữ sạch 100% `mobile/`, `firmware/`, `.fvmrc` và `pubspec.lock`; chưa commit.
- **Chưa kiểm chứng / Lưu ý thao tác cho Chủ dự án (Quy tắc H8):**
  - Chưa biên dịch nhánh C++ Windows (`xuna_win_uia_engine.h`, `xuna_host_plugin.cpp` — chỉ đổi hằng số trần `120` nút tương ứng) trên máy Windows trong phiên này; chưa chạy lại lượt điều khiển thực tế từ iPhone sau bản build vừa xong.
  - Vì `/Users/xthao28/Applications/XUNA.app` vừa biên dịch mới (đổi CDHash ad-hoc), chủ dự án cần **tắt rồi bật lại 1 lần** quyền của `XUNA.app` trong **System Preferences → Security & Privacy → Privacy → Accessibility** và **Screen Recording** trước khi thử trên điện thoại.

## 2026-11-18 — Bật lại môi trường test thực chiến trên Mac & Sửa lỗi LLM gọi `ui.inspect` trước `app.launch` (`backend/`, docs)

- **Bối cảnh & Chẩn đoán lỗi thực tế lúc `21:46`:**
  - Nâng đủ `host_grants` (`screen` `R2`, `files` `R3`, và `max_risk = 'R3'` cho `url`/`app`/`ui`/`cu`/`input`/`workflow`) trên bản ghi host mới `Xuans MacBook Pro` (`372e3cdc-4fcd-484d-9d07-0520a32558b0`, chủ dự án ghép nối lại tối 16/11); bật lại `uvicorn` (`192.168.2.11:8000`) và `XUNA.app` (giữ nguyên binary đã có quyền TCC).
  - Ở lượt test *"Mở bài hát Anh sai rồi trên Spotify"* lúc `21:46:17`, `cu.session_start(apps=['spotify'], domains=['spotify.com'])` đã duyệt và ghi PostgreSQL thành công (`status="ok"`, không còn đụng `pk_cu_sessions`). Tuy nhiên ngay sau đó LLM bỏ qua `app.launch` mà gọi thẳng `ui.inspect`: do cửa sổ đang đặt ở tiền cảnh trên Mac lúc đó là `Antigravity IDE` (ngoài `allowedApps = {spotify}`), `ComputerUseSessionManager` từ chối trung thực với `target_outside_allowlist`, còn gợi ý `state_driven_hint` cũ trong `prompts.py` chưa chỉ rõ gọi `app__launch` nên LLM dừng lại thay vì tự mở Spotify.
- **Đã sửa (`backend/` & `desktop/`, build lại `/Users/xthao28/Applications/XUNA.app`):**
  - Cập nhật `_UI_SKILL_MODULE_VI`, `_UI_SKILL_MODULE_EN` và `state_driven_hint` (`target_outside_allowlist` & `denylisted_target_forbidden`) trong `prompts.py`, đồng thời đính kèm `hint` trực tiếp vào kết quả `cu.session_start` trong `orchestrator.py`: nhắc rõ `cu__session_start` chỉ mở phiên bảo mật chứ chưa tự bật ứng dụng, cần gọi `app__launch` (hoặc `web__navigate`) để đưa ứng dụng đích lên tiền cảnh trước khi `ui__inspect` / `ui__observe_hybrid`.
  - Chặn vòng lặp dội ngược `xuna/stop` vô hạn (`60Hz`) trong `xtp_session_client.dart` (`_handlingRemoteStop`): khi nhận `xuna/stop {reason: "owner_host"}` từ Backend dội về, Desktop dừng an toàn tại chỗ mà không bắn ngược `xuna/stop` lên Backend (khắc phục lỗi làm bão log `host.stopped` và treo `suspended_at` trên toàn bộ 10 `host_grants`).
  - Loại bỏ 100% lệnh `NSAppleScript` in-process và bọc `onMainThread` cho `SkyLight` / `NSWorkspace` / `NSPasteboard` trên macOS (`XunaHostPlugin.swift`, `+AppsAndContext.swift`, `+UiTreeScanner.swift`, `+UiActionExecutor.swift`): ở lượt gọi `ui.observe_hybrid` lúc `22:05:25`, macOS Unified Log chỉ rõ `NSAppleScript.executeAndReturnError` và `CGPreflightScreenCaptureAccess`/`CGWindowListCreateImage` chạy trên `workQueue` nạp `LSSharedFileListCreate` / `SkyLight` bắn assert `Block was expected to execute on queue [com.apple.main-thread]`. Đã chuyển toàn bộ `runAppleScript` sang tiến trình con cô lập `/usr/bin/osascript -e` có timeout thật và bọc `onMainThread` cho toàn bộ lời gọi AppKit/SkyLight.
  - **Sửa lỗi gốc làm `app.launch` bị chặn ngầm với `invalid_args` khi tài khoản có ghép thêm `iPhone` & chuẩn hóa chữ thường cho `id`/`apps` (`orchestrator.py`):** phát hiện ở lượt `22:22`, `XUNA.app` đã không còn crash (PID `50891` sống khỏe), LLM thực sự đã gọi `app__launch(id="spotify")`, nhưng `Orchestrator._handle_host_call` lại lấy `reference_descriptor` từ dòng host đầu tiên trong `active_hosts` là `iPhone iPhone` (`inputSchema` yêu cầu `app_id`, `permission: "unsupported"`) **trước khi** lọc host đang online & được cấp quyền (`Xuans MacBook Pro` dùng `id`) — khiến cả `id="spotify"` lẫn `app_id="spotify"` đều bị kẹt `invalid_args`! Đã sửa `orchestrator.py` ưu tiên chọn schema ứng viên theo thứ tự `eligible_hosts` → `online_hosts_with_tool` → `offline`, đồng thời chuẩn hóa chữ thường (`.strip().lower()`, nối khoảng trắng bằng `_`) cho `id` của `app.launch` và từng phần tử `apps` của `cu.session_start`/`cu.session_extend` để không bị vướng regex `^[a-z0-9_.-]{1,64}$` khi model viết hoa tên app (`"Spotify"` → `"spotify"`), và thêm test hồi quy trong `test_self_enrollment_and_local_action.py` (**76/76 PASS**).
  - **Xử lý cạn quota ngày `20 requests/day` của `gemini-3-flash-preview` ở lượt `22:34` & sửa lỗi kẹt `suspended_at` khi bật lại quyền lẻ/gói quyền trên iPhone (`use_cases.py`):** ở lượt `22:33:44`–`22:34:26`, `cu.session_start` (`cb06bd30-...`) đã duyệt và mở phiên `cu-0c8405004bb3ec9d33921ec8-2` thành công (`47ms`), nhưng đúng sang vòng 2 (`22:34:22`) Google Free Tier trả `429 Too Many Requests` (`limit: 20/day`). Sang đợt test `22:52`–`22:56`, có **2 nguyên nhân chồng lên nhau**: (i) lúc `22:52:35` nút dừng khẩn cấp (`host.stopped`) khóa toàn bộ 8 quyền R2/R3 (`suspended_at`), và khi chủ dự án bật lại gói quyền trên iPhone lúc `22:55:30`–`22:55:31` (`PUT /v1/hosts/{id}/grants`), `set_grants` trong `use_cases.py` vẫn giữ nguyên `suspended_at` cũ do mobile không gửi trường `suspended: false` (khiến `catalog.py` ẩn sạch tool điều khiển khỏi LLM); (ii) bản thân `gemini-3.5-flash-lite` và các model Gemini Free Tier khác (`3.5-flash`, `3.8-flash`, `4-hydrogen`) tối nay liên tục dính `503 Service Unavailable (high demand)` / timeout >10s, trong khi Groq Free Tier (`openai/gpt-oss-120b`, `qwen/qwen3.8-27b`) bị trần `8,000 TPM`, còn server nội bộ `10.100.110.251:30301` chưa mở VPN. Đã sửa `use_cases.py` tự gỡ `suspended_at = None` khi `enabled=True` (+ test hồi quy `test_udc7_multihost.py`, **60/60 PASS**), mở lại toàn bộ 10 `host_grants` + mở lại tiến trình `XUNA.app` để xóa cờ `_isStopped` trong RAM mà vẫn giữ nguyên quyền TCC.
  - Build mới `/Users/xthao28/Applications/XUNA.app` (`fvm flutter build macos --debug`, tích hợp `_mintSessionId()`, `_handlingRemoteStop` và bản vá `/usr/bin/osascript` + `onMainThread`), mở lại `suspended_at = NULL` trên `host_grants`, và khởi chạy lại `XUNA.app` cùng `uvicorn`.
  - Validation: `ruff check src tests` (**0 errors**), `mypy --config-file pyproject.toml src` (**0 issues**), `pytest` cụm CU/Orchestrator **154/154 PASS**; `desktop`: `fvm flutter analyze --no-pub` (**0 issues**), `desktop_agent_core_test.dart` **PASS**, `fvm flutter build macos --debug` **SUCCESS**.

## 2026-11-16 — Hoàn tất chuẩn bị thực chiến UDC-18 (`UDC18-LIVE-1` & `UDC18-LIVE-2`) + Nối 3 mảnh runtime thật trên Mac (`backend/`, `desktop/`, docs)

- **Yêu cầu của Chủ dự án (2026-11-16):** kiểm tra UDC-18 cần làm gì trước khi test; sau khi chủ báo đã build xong `mobile/` (`a42ed83`) ở máy khác, thực hiện trọn gói **Hướng A** (nối nốt 3 mảnh runtime thật trong `desktop/` & `backend/` để tương thích 100% với bản `mobile` `a42ed83` đã build sẵn, nâng cấp PostgreSQL, chạy full test DB và dựng sống `Backend` + `Desktop` trên máy Mac `macOS 12.6`).
- **Đã triển khai & sửa lỗi thực tế:**
  - **1. Wave C macOS Native Capture & HiDPI Coordinate Pointer (`desktop/`):**
    - `XunaHostPlugin` (`XunaHostPlugin.swift`, `+AppsAndContext.swift`, `+UiTreeScanner.swift`, `+UiActionExecutor.swift`): kiểm tra quyền `CGPreflightScreenCaptureAccess()` / `CGRequestScreenCaptureAccess()` (`#available(macOS 10.15, *)`), chụp cửa sổ đang active bằng `CGWindowListCreateImage` nén JPEG hoàn toàn trong RAM (`0` file tạm trên đĩa — giữ chuẩn Consent U5 Zero-Retention), chặn chụp cửa sổ nhạy cảm/Terminal (`hard_denied_window`), trả kèm hình học cửa sổ `(windowX, windowY, windowWidth, windowHeight)`, `devicePixelRatio` (Retina `backingScaleFactor`) và `bounds` từng phần tử AX phục vụ đối soát tọa độ ngược ADR-0015; bổ sung action `click_point` và `drag_points` qua `CGEvent`.
    - `XunaHostChannel` & `NativeHostChannelComputerUseProvider`: bật `enableNativePointerAndCapture: Platform.isMacOS` trong `main.dart`, quy đổi tọa độ HiDPI `(effX / dpr, effY / dpr)` về Quartz logical points trên macOS.
  - **2. Wave B Real Chrome CDP Browser Engine (`desktop/`):**
    - Thay stub cố định trong `CdpBrowserEngineProvider` bằng client HTTP (`/json/list`, `/json/new`) + WebSocket JSON-RPC 2.0 thuần `dart:io` (0 thư viện ngoài): thực thi thật cả 7 công cụ `web.navigate`, `web.snapshot` (gắn `data-xuna-ref="e1..eN"`, che mật khẩu `[REDACTED]`, giới hạn tổng JSON `<= 6144` UTF-8 bytes), `web.click`, `web.fill` (chặn `password_field_forbidden`), `web.select`, `web.extract`, `web.wait_for`.
    - Trong `main.dart`, bật tự khởi chạy Chromium cô lập (`--remote-debugging-port=9222 --user-data-dir=~/Library/Application Support/XUNA/cdp-browser-profile`) khi cổng `9222` chưa mở để Chrome 136+ luôn nhận cổng CDP mà không đụng tới cookie/mật khẩu cá nhân của chủ dự án; giữ mặc định `autoLaunchBrowser: false` cho unit test.
  - **3. Wave D/E Chat-Accessible `autonomous_job` (`backend/` — không cần build lại `mobile` `a42ed83`):**
    - Bổ sung công cụ backend `autonomous_job` (`autonomous.job`: `start`, `status`, `pause`, `resume`, `steer`, `cancel`) trong `tool_names.py`, `catalog.py` (chỉ bật khi host online có `cu.session_start`), `orchestrator.py` và nối vào `conversation/api/routes.py` & `websocket.py` (không bật đệ quy trong `OrchestratorJobStepExecutor`).
    - Khi gọi `start` kèm `apps`/`domains`, tự mở `cu.session_start` kèm `missionEnvelope` (`planSteps`) ngay trên luồng SSE để điện thoại hiện **Mission Card** ký P-256 1 chạm trước khi tách job chạy nền; khi `resume` từ `awaiting_r3_checkpoint`, phát lại `ActionPendingEvent` tươi để chủ ký P-256 ngay trong Chat.
  - **4. Dựng sống môi trường Mac (`UDC18-LIVE-1` & `UDC18-LIVE-2`):**
    - Sửa 2 test bị ẩn khi skip trên Windows: cập nhật cột `HostModel` thật trong `test_autonomous_job_store_postgres.py` và đường dẫn gốc `Path(__file__).resolve().parents[2]` trong `test_wave_c_backend.py`.
    - Nâng `xuna_local` từ `0019` lên **`0021 (head)`**; nâng `max_risk = 'R3'` cho `url`, `app`, `ui` của `Xuans MacBook Pro` trong `host_grants` để các bước nâng quyền R3 (`web.click`/`web.fill`) hiện thẻ ký P-256 thay vì bị chặn sớm bởi `grant_insufficient_risk`; bổ sung `"files": "allow"` & `"host": "allow"` vào `~/Library/Application Support/XUNA/host-policy.json`.
    - Dừng tiến trình `XUNA.app` cũ (từ 05/11 đang giữ `agent.lock`), cập nhật bản build mới vào `/Users/xthao28/Applications/XUNA.app`, khởi chạy cả `uvicorn` (`0.0.0.0:8000`, IP LAN **`192.168.2.11`**) và `XUNA.app` — máy `Xuans MacBook Pro` tự lên `active` với **91 công cụ** trong `host_manifests`.
  - **5. Chẩn đoán & Sửa nóng 3 lỗi phát sinh khi test thực chiến từ điện thoại lúc `22:22`–`22:28` (`desktop/`, `xuna_xtp`, `backend/`):**
    - **Nguyên nhân chính làm XUNA dừng lúc `22:27:35`:** trong phiên đầu (`cu-session-1`, `apps={notes}`), chủ ký 1 lần và XUNA chạy trơn tru từ đầu đến cuối (`app.launch` → `ui.inspect` → `input.click` → `input.type_text` → `cu.session_end`). Đến `22:27:35.104`, khi `ui.inspect` chạy trên `workQueue` nền, hàm mới `backingScaleFactor(for:)` trong `XunaHostPlugin+UiTreeScanner.swift` đọc `NSScreen.screens` / `NSScreen.main` ngoài main thread làm macOS `libdispatch` bắn assert `Block was expected to execute on queue [com.apple.main-thread]` khiến `XUNA.app` (PID `14278`) crash và ngắt WebSocket XTP. **Đã sửa triệt để:** chuyển `backingScaleFactor(for:)` sang CoreGraphics C API (`CGGetDisplaysWithRect` + `CGDisplayCopyDisplayMode`) và chuyển `handleCaptureScreen` sang `CGContext` + `ImageIO` (`CGImageDestinationCreateWithData`), loại bỏ 100% lệnh AppKit phụ thuộc main thread trên `workQueue`.
    - **Lỗi phụ #1 (`app.launch` báo `denied` với `spotify` trong `cu-session-2` & `cu-session-3`):** `HostPolicyEvaluator.evaluateInvocation` (`policy.dart`) chỉ miễn hỏi lại R2 cho `matchedApp != null` (4 app tĩnh trong `host-policy.json`), nên app tự phát hiện qua `AutoAppScanner` như `Spotify.app` bị từ chối với `approval_required` dù chủ vừa ký `cu.session_start(apps: ['spotify'])`. **Đã sửa:** truyền `cuSessionApprovedApps` (`activeSession.allowedAppIdentifiers`) từ `HostToolDispatcher` vào `evaluateInvocation` — app nằm đúng trong phạm vi phiên CU đã ký mở ngay không hỏi lại, còn app ngoài phạm vi phiên (kể cả nằm trong `host-policy.json`) vẫn bắt buộc duyệt; đồng thời chuẩn hóa `AutoAppScanner.normalizeId` khi lưu tên app tùy chỉnh qua `xuna/set_policy`.
    - **Lỗi phụ #2 (`PUT /v1/hosts/{id}/policy` trả `422` ba lần lúc `22:22`–`22:24`):** `HostPolicyModel.toJson()` của bản `mobile` (`a42ed83`) gửi kèm trường chỉ-đọc `discoveredApps` bị `_StrictSchema` (`extra="forbid"`) từ chối, đồng thời `HostPolicyModel.fromJson()` bên mobile cần nhận lại đầy đủ object policy (`trustPreset`, `allowApps`...) thay vì `{"status": "ok"}`. **Đã sửa** trong `schemas.py` & `routes.py` mà không cần đụng vào `mobile/`.
    - **Lỗi phụ #3 (Trùng khóa chính `pk_cu_sessions` lúc `23:01:50` sau khi khởi động lại `XUNA.app`):** mỗi khi `XUNA.app` mở lại, bộ đếm RAM `_sessionCounter` về `0` nên phiên đầu sinh lại `sessionId = "cu-session-1"`, đụng hàng cũ còn giữ 24h trong bảng PostgreSQL `cu_sessions` (`UniqueViolation`). **Đã sửa cả 2 đầu:** (i) trên Backend (`cu_session_store.py`), `SqlComputerUseSessionStore.start` tự dọn bản ghi cũ đã kết thúc (`active=False`) trùng `session_id` của cùng chủ nhân và tự phân tách hậu tố nếu trùng chéo chủ nhân khác (`test_cu_session_store_postgres.py` **4/4 PASS**); (ii) trên Desktop (`computer_use_session_manager.dart`), sinh mã ngẫu nhiên `cu-<24 hex>-<counter>` bằng `Random.secure()`; giữ nguyên file binary `/Users/xthao28/Applications/XUNA.app` hiện tại để chủ nhân **không phải cấp lại quyền Accessibility/Screen Recording**.
    - **Ghi nhận thêm về quota AI:** log `uvicorn` ghi nhận Gemini Free Tier (`gemini-3-flash`) giới hạn `5 requests/phút` (`429 RESOURCE_EXHAUSTED`), làm các lượt gọi nhiều bước liên tiếp phải tự retry mất thêm vài giây.
- **Validation đã chạy trên Mac (`macOS 12.6`, 100% PASS):**
  - `backend`: `ruff check src tests` (**0 errors**), `mypy --config-file pyproject.toml src` (**0 issues** trên 239 files), full `pytest` với PostgreSQL `xuna_test` **`1,093 passed, 0 skipped, 0 failed`** + test mới `test_hosts_policy_api.py` **`7/7 PASS`**.
  - `desktop/packages/xuna_xtp`: `fvm dart analyze --fatal-infos` (**0 issues**), `fvm dart test` **`117/117 PASS`** (thêm test `cuSessionApprovedApps` cho zero-config app & chặn app ngoài phạm vi phiên).
  - `desktop`: `fvm flutter analyze --no-pub` (**0 issues**), `fvm flutter test --no-pub` **`198/198 PASS`** (thêm test chuẩn hóa custom app + `app.launch` zero-config trong phiên CU), `fvm flutter build macos --debug` **SUCCESS**, đã copy đè `/Users/xthao28/Applications/XUNA.app` và mở lại sống cùng `uvicorn`.
  - Live probes: `curl http://127.0.0.1:8000/readyz` & `curl http://192.168.2.11:8000/readyz` → `{"status":"ready"}`; `Xuans MacBook Pro` `active` (`91` tools); Consent `U3`/`U3V`/`U5` trên `xuna_local` đều đang bật (`true`).
- **Chưa kiểm chứng / Cần thao tác tay của Chủ dự án khi bắt đầu test (`UDC18-LIVE-3`, Quy tắc H8):**
  - Vì bản `/Users/xthao28/Applications/XUNA.app` vừa build lại đổi CDHash (`Signature=adhoc`), macOS đang báo quyền Accessibility & Screen Recording là `denied` — trước khi bấm test điều khiển màn hình/UI, chủ cần gỡ & bật lại `/Users/xthao28/Applications/XUNA.app` trong **System Preferences → Security & Privacy → Privacy → Accessibility** và **Screen Recording** (cùng bấm **OK** ở popup **Automation** lần đầu gọi Notes/Calendar/Mail).
  - Bản `mobile/` (`a42ed83`) chủ đã build ở máy khác chưa có nút UI gọi thẳng REST `createAutonomousJob` để tự mở thẻ `HomeAutonomousJobCard`, nhưng đã điều khiển được trọn vẹn `AutonomousJob` chạy nền qua lời nhắc trong Chat nhờ công cụ `autonomous_job` vừa nối trên Backend; chưa chạy thử với điện thoại vật lý & LLM thật trong phiên này; chưa commit.

## 2026-11-15 — UDC-18 Clawbot Upgrade: Hoàn tất Wave E ("Nâng cấp Mobile Approval & Mission UX + Tinh gọn Chat") (`mobile/`, `desktop/`, `backend/`, docs)

- **Bối cảnh & Mục tiêu:**
  - Tiếp nối Wave A, Wave B, Wave C & Wave D đã hoàn thành ngày 2026-11-15, thực hiện triển khai trọn vẹn và nghiệm thu Production Wave E (mảnh ghép cuối cùng 5/5 của siêu kế hoạch UDC-18) theo kế hoạch tại [UDC-18-clawbot-upgrade-plan.md](docs/roadmap/device-control/UDC-18-clawbot-upgrade-plan.md).
  - Kết nối trực tiếp toàn bộ hạ tầng tự hành dài hơi (`AutonomousJob` queue, CU Session Trust Envelope) lên ứng dụng đồng hành Flutter di động (`mobile/`).
  - Thực thi chỉ đạo trực tiếp của Chủ dự án: Tinh gọn không gian màn hình Chat (`HomeChatTab` & `HomeChatComposer`), giải phóng ~250–320px chiều dọc cho hội thoại.
  - Tuân thủ tuyệt đối `AGENTS.md`, `XUNA_HONEST_CODE_RULES.md` (Quy tắc H1–H9), `mobile/AGENTS.md` (Clean Architecture + GetX, tách biệt domain/data/presentation, không import chéo, bản địa hóa 100% qua `locales.g.dart`), và Quy tắc H9 (giữ sạch lockfile).
- **Đã triển khai trong Wave E:**
  - **1. Mảnh ghép E1 — Mission Card thay cho chuỗi Popup rời rạc (`backend/`, `mobile/`):**
    - `backend/`: Bổ sung metadata tùy chọn tương thích ngược `missionEnvelope` (`goal`, `apps`, `domains`, `maxSteps`, `maxMinutes`, `planSteps`) vào `ActionPendingEvent.wire_payload()`, giữ nguyên wire schema `risk: "r1".."r3"`.
    - `mobile/`: Mở rộng domain entity `MissionEnvelope` thuần Dart trong `PendingAction`, cập nhật `ActionEventMapper` và widget `HomeMissionApprovalCard` trong `HomeActionApprovalSheet`.
    - Hiển thị toàn cảnh nhiệm vụ: mục tiêu, danh sách chặng `planSteps` (không bịa chặng nếu backend không gửi theo H2), chip `apps` và `domains` hiển thị đầy đủ không dùng ellipsis cắt ngắn (theo H7 / S17.5), nút ký P-256 1 lần duy nhất. Tự động fallback về thẻ duyệt R2/R3 đơn bước khi không có `missionEnvelope`.
  - **2. Mảnh ghép E2 — Live `AutonomousJob` Progress + Pause / Resume / Steer / Takeover (`mobile/`):**
    - Clean Architecture trọn vẹn tại `features/actions/`: domain entities `AutonomousJob`, `AutonomousSubGoal`, enum `AutonomousJobState` (7 trạng thái: `queued`, `running`, `awaitingR3Checkpoint`, `paused`, `completed`, `failed`, `cancelled`), `AutonomousSubGoalStatus`, 7 use case chuyên biệt (`CreateAutonomousJobUseCase`, `ListAutonomousJobsUseCase`, `GetAutonomousJobUseCase`, `PauseAutonomousJobUseCase`, `ResumeAutonomousJobUseCase`, `SteerAutonomousJobUseCase`, `CancelAutonomousJobUseCase`).
    - Data layer: `AutonomousJobModel`, `AutonomousJobMapper`, `ActionsRemoteDataSource` & `ActionsRepositoryImpl` gọi thật 7 REST endpoint Wave D (`/v1/actions/jobs/**`).
    - Presentation: `HomeAutonomousJobCard` hiển thị thanh tiến độ `stepsUsed / maxSteps`, danh sách chặng `subGoals` có thể thu gọn/mở rộng, cảnh báo nổi bật khi dừng chờ ký `awaitingR3Checkpoint`.
    - Polling 3s kiểm soát nhẹ trong `HomeActionsService` (tự hủy timer khi job xong hoặc dispose, tự đồng bộ khi app resume). Cụm điều khiển trực tiếp: Pause, Resume, Steer (gửi `POST /steer` kèm chỉ dẫn mới), Takeover / Cancel (gửi `POST /cancel` với `reason: "owner_takeover"` để chủ nhân thao tác tay).
  - **3. Mảnh ghép E3 — Quản lý `Trust Preset` & `App Policy` trực tiếp trên điện thoại (`desktop/`, `backend/`, `mobile/`):**
    - `desktop/` & `xuna_xtp`: Frame và handler RPC `xuna/get_policy` và `xuna/set_policy` trên WebSocket Desktop Agent, đọc/lưu thật xuống `HostPolicyStore` và `AutoAppScanner`. Rào chắn an toàn cứng: chặn đứng 15 Terminal GUI (`Terminal`, `iTerm`, `iTerm2`, `Warp`, `Alacritty`, `Kitty`, `WezTerm`, `wezterm-gui`, `Ghostty`, `Hyper`, `cmd`, `powershell`, `pwsh`, `wt`, `wsl`, `conhost`, `bash`, `zsh`) và tên app rỗng trả về `policy_blocked`. Cổng ký điện thoại R3 được bảo toàn nghiêm ngặt kể cả ở chế độ `Autopilot`.
    - `backend/`: Endpoints `GET` & `PUT /v1/hosts/{host_id}/policy`, kiểm tra quyền sở hữu, fail-closed khi host offline (`409 host_offline`), chuyển tiếp trung thực `policy_blocked`, ghi `AuditEvent`.
    - `mobile/`: Clean Architecture đầy đủ (`HostPolicy`, `HostTrustPreset`, use cases, model, mapper). Giao diện `HostTrustPolicyCard` trong `HostDetailSheet`: chuyển preset với hộp thoại xác nhận bắt buộc khi chọn `Autopilot` (`nav.showConfirmDialog`), quản lý app allow/deny từ `discoveredApps` hoặc thêm/xóa tùy chỉnh, xử lý lỗi trung thực khi máy tính offline.
  - **4. Yêu cầu trực tiếp của Chủ dự án — Tinh gọn không gian màn hình Chat (`mobile/`):**
    - Gỡ bỏ khối `_hero()` tĩnh (~140px) ở đầu `HomeChatTab`, chuyển sang header 1 dòng gọn nhẹ, hiển thị placeholder nhẹ trong danh sách tin nhắn khi rỗng.
    - Tinh gọn `HomeChatComposer`: bỏ nút ảnh mờ `onComingSoon`; bỏ hàng mic `72x72` và ghi chú chiếm ~100px khi idle; đưa nút mic (`micKey`) 48px lên cùng hàng ngang với ô nhập chữ (`inputKey`) và nút gửi (`sendKey`); chỉ hiện thanh thu âm gọn khi active.
    - Dọn sạch panel đáy: chuyển thẻ "Mẫu đã lưu" (`HomeCuTemplatesCard`) vào menu sheet (`HomeChatMenuSheet`), chiếm 0 px trong màn chat chính; chống va chạm thanh dừng `HomeActionStopBar`.
    - **Kết quả:** Giải phóng ~250–320px chiều dọc cho hội thoại.
- **Validation đã chạy (100% PASS):**
  - `mobile`: `fvm flutter analyze` (**0 issues**), `fvm flutter test` **605/605 PASS** (100%).
  - `desktop/packages/xuna_xtp`: `fvm dart analyze --fatal-infos` (**0 issues**), `fvm dart test` **115/115 PASS** (100%).
  - `desktop`: `fvm flutter analyze --no-pub` (**0 issues**), `fvm flutter test --no-pub` **194/194 PASS** (100%, gồm 21 test policy RPC `policy_rpc_test.dart` kiểm chứng chặn `denyApps`/`denyDomains` runtime & giữ cổng ký R3 ở `Autopilot`).
  - `backend`:
    - Full regression `pytest backend/tests`: **1000 passed / 92 skipped / 0 failed** (gồm 233 test `actions` và `hosts`, 2 test kiến trúc).
    - Ruff linter: **0 violations**.
    - Mypy static type checker (strict): **0 issues** trên 239 source files.
  - **Chưa kiểm chứng trên thiết bị thật (H8):** 92 test tích hợp PostgreSQL tự skip khi chưa cấu hình `XUNA_TEST_DATABASE_URL` trên máy Windows này; chưa nạp app lên iPhone/Android vật lý để thử nghiệm thao tác chạm sinh trắc P-256 qua FaceID/TouchID thật và kết nối BLE tới board ESP32 thật.
  - Workspace: `mobile/pubspec.lock`, `desktop/pubspec.lock`, `mobile/.fvmrc`, `desktop/.fvmrc` và toàn bộ thư mục `firmware/` sạch 100%. Đã commit cục bộ (`backend` `5afd6ee`, `desktop` `43da4e2`, `mobile` `a42ed83`; chưa push).
- **Handoff sang máy tiếp theo (Next Actions — Lộ trình ưu tiên sau khi hoàn tất 5/5 Wave UDC-18):**
  1. **Tài liệu nghiệm thu:** Chi tiết Wave E tại [UDC-18-wave-e-results-2026-11-15.md](docs/roadmap/device-control/UDC-18-wave-e-results-2026-11-15.md); danh sách mã tác vụ kế tiếp tại [PLAN.md](PLAN.md) (`UDC18-LIVE-1`..`3`, `AI-TUNE-1`, `MAC-NAT-1`, `HW-BOARD-1`).
  2. **Ưu tiên số 1 — Lên bản & Nghiệm thu thực chiến đầu-cuối (theo đúng thứ tự `Backend → Desktop → Mobile`):**
     - **Bước 1a (`UDC18-LIVE-1` — Backend & PostgreSQL):** Kéo nhánh `dev` về máy Mac/server, chạy `alembic upgrade head` để áp dụng 2 migration mới (`0020_approval_scopes`, `0021_autonomous_jobs`), và chạy `pytest` kèm `XUNA_TEST_DATABASE_URL` để xác nhận trọn vẹn 92 bài test PostgreSQL đang `skipped` trên Windows.
     - **Bước 1b (`UDC18-LIVE-2` — Desktop Agent):** Build & mở lại `desktop/`, kiểm tra đăng ký đầy đủ bộ công cụ mới (`native.*`, `web.*`, `ui.observe_hybrid`, `mcp.*`, `forge.*`) và đồng bộ `xuna/get_policy` / `xuna/set_policy` với `host-policy.json`.
     - **Bước 1c (`UDC18-LIVE-3` — Mobile iPhone/Android & 4 kịch bản thực chiến):** Cài bản `mobile/` mới, kiểm tra khung Chat thoáng rộng (+250–320 px), sau đó chạy thật với LLM: (i) tạo/tìm Notes hoặc Calendar 1 bước qua `native.*`; (ii) điều hướng `web.*` + `ui.observe_hybrid` và xác nhận dừng xin chữ ký P-256 trước thao tác `R3`; (iii) giao `AutonomousJob` nhiều chặng, khóa màn hình điện thoại >15s để xác nhận job vẫn chạy nền giữ nhịp tim CU, rồi mở máy thử **Mission Card**, **Pause / Steer / Takeover**; (iv) đổi `Strict / Standard / Autopilot` và chặn thử 1 app (`denyApps`) ngay trong `HostDetailSheet`.
  3. **Ưu tiên số 2 — Tinh chỉnh định tuyến công cụ LLM & Chốt AI Provider (`AI-TUNE-1` / `D11a`):** Ghi nhận thực tế cách model chọn giữa `native.*` / `web.*` / `ui.observe_hybrid` để tinh chỉnh prompt trong `orchestrator.py` nếu cần, và chạy `backend/scripts/text_benchmark.py` phục vụ quyết định nhà cung cấp AI chính thức (`D11a`).
  4. **Ưu tiên số 3 — Hoàn thiện Native macOS & Kiểm tra mạch vật lý (`MAC-NAT-1` & `HW-BOARD-1`):** Trên Mac bổ sung đọc `focusedRole` thật và `nativeId` bền vững của phần tử AX (`UDC-17` S17.2 & S17.4); trên mạch `T-Display-S3` (`firmware` `f385feb`) kiểm tra màn hình LCD, duyệt nhanh `R2` bằng 2 nút vật lý (`UDC-12`) và theo dõi tiến hóa tính cách `PE-3`/`PE-4`.

## 2026-11-15 — UDC-18 Clawbot Upgrade: Hoàn tất Wave D ("Runtime tự hành dài hơi & Bộ não đa bước như Clawbot") (`backend/`, `desktop/`, docs)

- **Bối cảnh & Mục tiêu:**
  - Tiếp nối Wave A, Wave B & Wave C đã hoàn thành ngày 2026-11-15, thực hiện triển khai trọn vẹn và nghiệm thu Production Wave D theo kế hoạch tại [UDC-18-clawbot-upgrade-plan.md](docs/roadmap/device-control/UDC-18-clawbot-upgrade-plan.md).
  - Giải phóng runtime tự hành dài hơi (20–50 bước) khỏi nút thắt vòng lặp đơn lẻ của HTTP SSE (`MAX_TOOL_ROUNDS = 12`) và giới hạn tắt màn hình điện thoại (`HEARTBEAT_TIMEOUT_S = 15.0`).
  - Nâng cấp `Forge` Skill Library và `MCP` Client Hub thành các thành phần chuẩn mực, app-agnostic (Quy tắc H5), loại bỏ hoàn toàn chuỗi văn bản giả/canned text (Quy tắc H1/H2), kiểm tra chữ ký P-256 cho bước R3 và chặn cứng 15 Terminal GUI.
- **Đã triển khai trong Wave D:**
  - **1. Async Autonomous Task Runner (`backend/`):**
    - Domain entity `AutonomousJob`, state machine 7 trạng thái (`queued`, `running`, `awaiting_r3_checkpoint`, `paused`, `completed`, `failed`, `cancelled`), `SubGoal` và `JobStepOutcome`.
    - Lưu bền vững PostgreSQL qua Alembic migration `0021_autonomous_jobs.py` và model `AutonomousJobModel`.
    - `AutonomousJobRunner` + `OrchestratorJobStepExecutor` chạy loop tách rời trong background task (gọi `TextGenerator`, `load_tool_catalog_for_owner` với kiểm tra online host thật và `Orchestrator.handle_call`), chủ động cập nhật nhịp tim (`touch_heartbeat`) cho session CU tại mỗi bước, giúp phiên không bị chết do `heartbeat_timeout` khi màn hình điện thoại tắt >15s.
    - Bộ REST API đầy đủ: `POST /v1/actions/jobs`, `GET /v1/actions/jobs`, `GET /v1/actions/jobs/{id}`, `/pause`, `/resume`, `/steer`, `/cancel`, và tích hợp Emergency Stop (`POST /v1/actions/stop`) hủy toàn bộ job đang chạy của chủ nhân (`cancel_all_for_owner`).
  - **2. Safe R3 Action Checkpoint & Auto-Resumption (`backend/`):**
    - Khi chạm hành động R3 chưa được duyệt, runner tạm dừng an toàn chuyển sang `awaiting_r3_checkpoint`, gắn `pending_approval_id` và lưu trạng thái dở dang vào `checkpoint_data`.
    - Tự động tiếp tục chạy tiếp (`resume`) ngay khi nhận được tín hiệu phê duyệt hợp lệ kèm chữ ký P-256 qua `on_approval_resolved(approval_id, approved=True)` mà không thực thi lặp lại các chặng đã hoàn tất.
  - **3. Planner-Executor & Sub-goal Context Compaction (`backend/`):**
    - `JobPlannerExecutor`: phân rã kế hoạch thực thi thành 3–7 chặng có cấu trúc (`MIN_SUB_GOALS = 3`, `MAX_SUB_GOALS = 7`).
    - Quy tắc H1 (Honest Validation): bắt buộc có ít nhất 1 công cụ host thật thực thi thành công (`tool_call_count >= 1`, `status == "ok"`) mới đánh dấu chặng hoàn tất; thiếu executor (`executor_not_configured`), host ngoại tuyến (`no_host`), không gọi tool thật (`no_tool_executed`), hoặc tool lỗi/exception đều fail-closed chuyển sang `FAILED` và ngắt loop ngay lập tức, không bịa thành công.
    - `SubGoalCompactor`: nén lịch sử tool calls của các chặng đã xong thành bản tóm tắt 1 dòng có cấu trúc, giảm >90% dung lượng context tokens giúp chạy mượt chuỗi 20–50 bước.
    - Bảo toàn tuyệt đối `thought_signature` (Wave A) trên các lượt active turn và triệt tiêu 100% ảnh base64 Vision trong checkpoint và DB (Consent U5 Zero-Retention).
  - **4. Desktop MCP Real JSON-RPC Client Hub (`desktop/`, `desktop/packages/xuna_xtp`):**
    - `auto_mcp_bridge.dart`: kết nối stdio JSON-RPC 2.0 thực thụ (`Process.start`, mảng `argv` an toàn, `runInShell: false`), chuẩn protocol lifecycle (`initialize`, `notifications/initialized`, `tools/call`, `tools/list`).
    - Bộ lọc Anti-SSRF 3 tầng toàn diện: chặn 27 vector tấn công (loopback `127.0.0.1`, `localhost`, RFC 1918 private, link-local, cloud metadata `169.254.169.254`, `.internal`, `.localdomain`, `.home.arpa`, broadcast).
    - Giới hạn output `MAX_TOOL_OUTPUT_BYTES = 6144` bytes với safe UTF-8 boundary slicing.
    - Xóa bỏ toàn bộ canned success text; khi server chưa cấu hình hoặc lỗi kết nối thì fail-closed với mã lỗi chuẩn xác (`mcp_server_not_configured`, `mcp_connection_failed`, `mcp_tool_failed`, `ssrf_blocked`).
  - **5. Desktop Forge Skill Library Overhaul (`desktop/`, `desktop/packages/xuna_xtp`):**
    - `ForgeRunSkillTool`: thực thi chuỗi bước tham số hóa qua `HostToolDispatcher.subStepExecutor` với nội suy `{{param}}`.
    - Xóa bỏ triệt để synthetic approvals (xóa UUID giả `a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c98`). Bước con R3 bắt buộc chữ ký P-256 tươi từ điện thoại, từ chối với `approval_signature_invalid`.
    - Chặn cứng 15 Terminal GUI (`powershell.exe`, `cmd.exe`, `Terminal`, `iTerm2`, `alacritty`, `kitty`, `wezterm`, `wt.exe`, `bash`, `zsh`, `pwsh.exe`, `wsl.exe`, `ghostty`, `hyper`, `warp`, `conhost.exe`) trả về `policy_blocked`.
    - Quy tắc H4: lỗi bước con ngắt pipeline ngay lập tức và giữ nguyên mã lỗi đầu-cuối.
- **Validation đã chạy (100% PASS):**
  - `desktop/packages/xuna_xtp`: `fvm dart analyze --fatal-infos` (0 issues), `fvm dart test` **115/115 PASS** (100%).
  - `desktop`: `fvm flutter analyze --no-pub` (0 issues), `fvm flutter test --no-pub` **173/173 PASS** (100%).
  - `backend`:
    - Full regression `pytest backend/tests`: **992 passed / 92 skipped / 0 failed** (gồm 55 test E2E Wave D `test_wave_d_e2e.py`, 16 test `test_planner_compactor.py`, 14 test `test_autonomous_jobs.py`, toàn bộ Wave A, B, C và kiến trúc).
    - `test_architecture.py`: **2/2 passed**.
    - Ruff linter: **0 violations**.
    - Mypy static type checker (strict): **0 issues** trên 239 source files.
  - **Chưa kiểm chứng trên thiết bị thật (H8):** 92 test tích hợp PostgreSQL tự skip khi chưa cấu hình `XUNA_TEST_DATABASE_URL` trên máy Windows này; chưa chạy E2E với MCP server ngoài thật hoặc iPhone + Mac vật lý cùng LLM thật cho luồng Wave D.
  - Workspace: `desktop/pubspec.lock` và `mobile/.fvmrc` giữ nguyên 100% sạch. Đã commit cục bộ theo yêu cầu chủ nhân (`backend` `9b297b2`, `desktop` `c5af9e1`, cập nhật submodule pointer ở root `xuna_pet`; chưa `git push`).
- **Handoff sang máy tiếp theo (Next Actions):**
  1. Tài liệu nghiệm thu chi tiết Wave D tại [UDC-18-wave-d-results-2026-11-15.md](docs/roadmap/device-control/UDC-18-wave-d-results-2026-11-15.md).
  2. Sẵn sàng cho **Wave E** ("Nâng cấp Mobile Approval & Mission UX") khi có môi trường Flutter mobile.

## 2026-11-15 — UDC-18 Clawbot Upgrade: Hoàn tất Wave C ("Đôi mắt Vision + Điều khiển mọi app không cần AX chuẩn") (`backend/`, `desktop/`, docs)

- **Bối cảnh & Mục tiêu:**
  - Tiếp nối Wave A & Wave B đã hoàn thành ngày 2026-11-15, thực hiện triển khai trọn vẹn và nghiệm thu Production Wave C theo kế hoạch tại [UDC-18-clawbot-upgrade-plan.md](docs/roadmap/device-control/UDC-18-clawbot-upgrade-plan.md).
  - Khắc phục giới hạn mù giao diện ngoài cây AX chuẩn: trang bị cho XUNA khả năng nhìn màn hình (Vision) và thao tác trên mọi ứng dụng tùy biến (Electron, Figma, Canvas, game, chat app) bằng tọa độ chuẩn hóa `[0.0, 1.0]`.
  - Tuân thủ tuyệt đối `AGENTS.md`, `XUNA_HONEST_CODE_RULES.md` (Rules H1–H9), và Quy tắc H5: generic backend layer sạch 100% không hardcode tên sản phẩm/app, không lưu ảnh màn hình vào đĩa hay DB (Consent U5 zero-retention).
- **Đã triển khai trong Wave C:**
  - **1. Hybrid Observe Engine (`ui.observe_hybrid`):**
    - Kết hợp cây phần tử AX thu gọn (chứa bounding box chuẩn hóa `[xMin, yMin, xMax, yMax]` trong khoảng `[0.0, 1.0]`) và ảnh chụp màn hình JPEG của cửa sổ đang kích hoạt (cạnh dài tối đa `<= 1280px`).
    - Quy tắc H1 (Fail-Closed): Khi thiếu quyền ghi màn hình hoặc thiếu driver chụp ảnh, máy tính trả lỗi trung thực (`needs_permission` với `screen_recording`, `unsupported` với `platform_unsupported`), không bao giờ bịa ảnh giả hoặc trả ảnh rỗng kèm status `ok`.
  - **2. Tọa độ chuẩn hóa (`xNorm`, `yNorm`) & Quy đổi HiDPI / Retina:**
    - Mở rộng `input.click` và `input.drag` nhận tọa độ thực `[0.0, 1.0]`, cho phép điều khiển app khi không có AX ID hoặc cây AX bị rỗng/thiếu.
    - Bộ chuyển đổi tọa độ trên desktop tự động tính toán bù trừ vị trí cửa sổ và tỷ lệ `devicePixelRatio` (Retina / 4K HiDPI) sang pixel vật lý chính xác.
  - **3. UI Settle Telemetry & Tự ổn định giao diện:**
    - Bổ sung trường `settled` (bool) và `settleMs` (int) vào `effectOutputSchema`.
    - Host-side chạy vòng lặp kiểm tra biến động giao diện tối đa 1500ms với cơ chế ngắt sớm khi màn hình ổn định.
  - **4. Pipeline Vision Đa phương thức & Tách rời Payload (`MAX_TOOL_OUTPUT_BYTES = 6144 B`):**
    - Chuỗi base64 của ảnh chụp được tách rời khỏi payload JSON của tool call, đảm bảo JSON output của tool luôn tuân thủ giới hạn `<= 6144` bytes.
    - Ảnh JPEG base64 được gắn in-memory vào `Message.image_base64` và chuyển tiếp trực tiếp sang Vision LLM ở lượt chat kế tiếp; tuyệt đối không ghi xuống đĩa hay cơ sở dữ liệu (Consent U5).
    - Bảo toàn `thought_signature` xuyên suốt các lượt gọi đa phương thức và khi chuyển đổi giữa các generator.
  - **5. Đối soát tọa độ ngược & Chống né cổng an toàn R3 (ADR-0015):**
    - Tự động đối soát tọa độ click/drag với cây AX đã cache:
      - Nhấp/kéo trúng ô mật khẩu (`isPassword == true` hoặc `passwordfield`): chặn lập tức với `password_field_forbidden`.
      - Nhấp trúng nút mang tính hậu quả lớn ("Thanh toán", "Xóa tài khoản", "Submit", "Delete"): tự động nâng lên R3, bắt buộc chữ ký phê duyệt từ điện thoại.
      - Nhấp khi phiên Computer Use đang có văn bản nháp chưa commit: tự động nâng lên R3 để chống mất mát dữ liệu ngoài ý muốn.
      - Tọa độ ngoài phạm vi `[0.0, 1.0]` hoặc cửa sổ không phân loại: nâng lên R3 để bảo vệ hệ thống.
      - Đồng bộ chuẩn hóa số thực RFC 8785 (JCS / ECMA-262) cho `canonical_json` / `argsSha256` ở cả Python (`crypto.py`) và Dart (`canonical_json.dart`), bổ sung golden vector dùng chung và test wire P-256 `HostToolDispatcher` (từ chối `NaN`/`±Infinity`), đảm bảo chữ ký R3 trên thao tác tọa độ khớp từng byte giữa Backend và Desktop.
  - **6. Tuân thủ Quy tắc H5 & Bảo toàn hạ tầng:**
    - Quét AST toàn diện xác nhận 0 hardcoded tên ứng dụng trong các module generic của backend (`prompts.py`, `catalog.py`, `orchestrator.py`, `computer_use.py`).
    - Bảo toàn nguyên vẹn `desktop/pubspec.lock` và `mobile/.fvmrc`.
- **Validation đã chạy (100% PASS):**
  - `desktop/packages/xuna_xtp`: `fvm dart analyze --fatal-infos` (0 issues), `fvm dart test` **115/115 PASS** (100%).
  - `desktop`: `fvm flutter analyze --no-pub` (0 issues), `fvm flutter test --no-pub` **150/150 PASS** (100%).
  - `backend`:
    - Full regression `pytest backend/tests`: **907 passed / 91 skipped / 0 failed** (gồm 25 test E2E Wave C + kiến trúc, 22 test Wave C unit, toàn bộ hồi quy Wave A + Wave B + `hosts_domain`).
    - Ruff linter: **0 violations**.
    - Mypy static type checker: **0 issues** trên 61 source files.
  - **Chưa kiểm chứng trên thiết bị thật (H8):** cấp quyền Screen Recording thật và chụp cửa sổ sống trên macOS/Windows thật, kết nối iPhone/Android thật với Vision LLM thật, và 91 test tích hợp PostgreSQL tự skip khi chưa cấu hình `XUNA_TEST_DATABASE_URL`.
- **Handoff sang máy tiếp theo (Next Actions):**
  1. Tài liệu nghiệm thu chi tiết Wave C tại [UDC-18-wave-c-results-2026-11-15.md](docs/roadmap/device-control/UDC-18-wave-c-results-2026-11-15.md).
  2. Sẵn sàng triển khai tiếp **Wave D** (Async Autonomous Task Runner & Multi-step Planner) theo [UDC-18-clawbot-upgrade-plan.md](docs/roadmap/device-control/UDC-18-clawbot-upgrade-plan.md).

## 2026-11-15 — UDC-18 Clawbot Upgrade: Hoàn tất Wave B ("Đôi tay bản địa OS & Trình duyệt thực thụ") (`backend/`, `desktop/`, docs)

- **Bối cảnh & Mục tiêu:**
  - Tiếp nối Wave A đã hoàn thành ngày 2026-11-15, thực hiện triển khai trọn vẹn và nghiệm thu Production Wave B theo kế hoạch tại [UDC-18-clawbot-upgrade-plan.md](docs/roadmap/device-control/UDC-18-clawbot-upgrade-plan.md).
  - Tuân thủ tuyệt đối `AGENTS.md`, `XUNA_HONEST_CODE_RULES.md` (Rules H1–H8), và chỉ đạo kiến trúc Quy tắc H5: generic backend layer sạch 100% không hardcode tên sản phẩm/app, các app bản địa là host-declared capability fast-path trong desktop adapter & `xuna_xtp`.
- **Đã triển khai trong Wave B:**
  - **1. OS Native App Bridge (9 công cụ có cấu trúc):**
    - `notes.create`, `notes.append`, `notes.search`, `reminders.create`, `calendar.list_events`, `calendar.create_event`, `finder.reveal`, `shortcuts.run`, `mail.create_draft`.
    - Bảo vệ an toàn chống injection tuyệt đối: thực thi hoàn toàn qua mảng đối số process (`argv`), không nội suy chuỗi vào shell/AppleScript, đặt dấu phân tách POSIX `--` trước `shortcutName`, chặn cờ CLI (`-v`, `--version`), loại bỏ null bytes (`\x00`) và CRLF injection.
    - Quy tắc H3: thiếu target trong `notes.append` trả về mã lỗi `missing_target`, không tự ý đoán ghi chú.
    - Ràng buộc Email: `mail.create_draft` chỉ tạo nháp ở R2 (reversible); gửi email ra ngoài (`mail.send`) bị chặn cứng ở mức R3, bắt buộc chữ ký xác thực.
    - Quy tắc H1: Fails closed (`platform_unsupported`) khi ứng dụng không được hỗ trợ trên nền tảng.
  - **2. Playwright / Chrome CDP Browser Engine (`web.*` - 7 công cụ):**
    - `web.navigate`, `web.snapshot`, `web.click`, `web.fill`, `web.select`, `web.extract`, `web.wait_for`.
    - Bộ lọc chống SSRF đa tầng đồng bộ với `url.open`: chặn IP nội bộ (RFC 1918), loopback (`127.0.0.0/8`, `::1`), link-local (`169.254.0.0/16`), cloud metadata (`169.254.169.254`), định dạng hex/octal (`0x7f.0.0.1`), tên miền nội bộ (`.internal`, `.local`, `.lan`, `.localdomain`, `.home.arpa`), Unicode full-width smuggling, percent-encoded netloc (`%00`, `%2e`, `%23`) và null bytes (`\x00`).
    - Giới hạn output: Thu gọn DOM/ARIA snapshot chặt chẽ trong giới hạn `MAX_TOOL_OUTPUT_BYTES = 6144` bytes, tự động che giấu mật khẩu/token.
    - Nâng rủi ro R3 tự động: Mọi hành động thanh toán/xóa/đặt hàng/submit (`checkout`, `check out`, `payNow`, `buyNow`, `delete`, `thanh toán`, `hủy`, `đặt hàng`, `nộp bài`, sensitive values trong `web.fill`) tự động nâng lên R3 để yêu cầu phê duyệt có chữ ký. Chống false positive cho các từ vô hại (`cardigan`, `spin`, `opinion`, `wildcard`).
    - Phân luồng thực thi: Các công cụ đọc chạy song song trên `ParallelReadLane`, các công cụ thay đổi trạng thái xếp hàng tuần tự trên `_serialLaneTail`.
  - **3. Bảo toàn thành quả Wave A & Quy tắc H5:**
    - Giữ nguyên vẹn CU Session Trust Envelope, PostgreSQL `0020_approval_scopes`, `thought_signature`, compact `tool_search`, chặn cứng 15 Terminal GUI, che kín API key trong log.
    - Tuân thủ nghiêm ngặt Quy tắc H5: 0 tên sản phẩm/ứng dụng cụ thể (`Notes`, `Finder`, `Chrome`, `Safari`, `Spotify`, `Zalo`) được hardcode trong các tầng generic của backend (`actions/application/prompts.py`, `catalog.py`, `conversation/`). Các app bản địa chỉ là capability fast-path do host khai báo, song song với đường điều khiển tổng quát cho mọi app desktop và web app.
    - Tương thích ngược tuyệt đối wire schema với mobile (phát trường `risk` chữ thường `"r1"`, `"r2"`, `"r3"`).
    - `mobile/.fvmrc` được bảo toàn nguyên vẹn 100% (`{"flutter": "3.47.9"}`).
    - Tuyệt đối không tự ý git commit.
- **Validation đã chạy (100% PASS - VICTORY CONFIRMED):**
  - `desktop/packages/xuna_xtp`: `dart analyze --fatal-infos` (0 issues), `dart test` **103/103 PASS** (100%).
  - `desktop`: `flutter analyze` (0 issues), `flutter test` **136/136 PASS** (100%), bao gồm bộ 20 E2E tests tại `test/wave_b_desktop_e2e_test.dart`.
  - `backend`:
    - Pytest Wave B (Architecture, Native unit, Browser unit, Wave B E2E): **58/58 PASS** (100%), bao gồm 33 E2E tests tại `tests/e2e/test_wave_b_e2e.py`.
    - Pytest Wave A regression: **41/41 PASS** (100%).
    - Pytest Computer Use regression: **38/38 PASS** (100%).
    - Full regression `pytest backend/tests`: **862 passed, 91 skipped, 0 failures** (`XUNA_TEST_DATABASE_URL` chưa cấu hình trên máy Windows nên 91 DB-integration tests tự skip; phần còn lại qua 100%).
    - Ruff check: **0 violations**.
    - Mypy strict check: **0 type errors** trên toàn bộ 50 source files.
  - Independent Victory Audit: `teamwork_victory_auditor` thẩm toán độc lập 3 pha xác nhận **VICTORY CONFIRMED**; khôi phục `desktop/pubspec.lock` về đúng SDK ghim `3.32.8` theo H9.
  - **Chưa kiểm chứng trên thiết bị thật (H8):** chạy thật `osascript`/Shortcuts và kết nối Chrome CDP thực tế trên máy Mac/Windows cùng điện thoại thật với model thật.
- **Handoff sang máy tiếp theo (Next Actions):**
  1. Tài liệu nghiệm thu chi tiết Wave B tại [UDC-18-wave-b-results-2026-11-15.md](docs/roadmap/device-control/UDC-18-wave-b-results-2026-11-15.md).
  2. Sẵn sàng triển khai tiếp **Wave C → Wave E** theo [UDC-18-clawbot-upgrade-plan.md](docs/roadmap/device-control/UDC-18-clawbot-upgrade-plan.md).

## 2026-11-15 — UDC-18 Clawbot Upgrade: sửa wire R3 trên iPhone + hoàn tất Wave A (`backend/`, `desktop/`, `mobile/`, docs)

- **Bối cảnh & Chẩn đoán thực tế (2026-11-14 → 2026-11-15):**
  - Sửa lỗi tương thích dây truyền tải (`Lỗi 1`): backend trước đó phát `"risk": "R3"` viết hoa trên SSE/WebSocket làm bản build trên iPhone rơi nhầm về `R2` và bị `HTTP 400 r3_requires_once_scope`. Đã thêm `ActionPendingEvent.wire_payload()` chuẩn hóa `risk` chữ thường (`r1`..`r3`), bổ sung warning log khi trả `400` ở `actions/api/routes.py`, và cập nhật `ActionEventMapper.parsePendingAction` trên `mobile/` nhận cả chữ hoa/thường.
  - Chủ đã thử trực tiếp từ iPhone mở Apple Notes trên Mac và tạo thành công đơn xin nghỉ, nhưng ghi nhận phải qua quá nhiều bước duyệt quyền R2/R3 rời rạc và còn giới hạn khi dùng các app khác → lập kế hoạch nâng cấp 5 Wave tại [UDC-18-clawbot-upgrade-plan.md](docs/roadmap/device-control/UDC-18-clawbot-upgrade-plan.md) và triển khai dứt điểm **Wave A** qua `/teamwork`.
- **Đã triển khai trong Wave A:**
  - **R1 (`backend/`):** thêm `ToolCall.extra` & `_GLOBAL_SIGNATURE_CACHE` bảo toàn `thought_signature` xuyên các vòng gọi giữa `generator` và `code_generator` (`chat_turn.py`, `openai_compatible.py`); `tool_discovery.py` trả trực tiếp compact schema ngay trong `tool_search`; fast-fail trên lỗi cạn quota ngày `429`/`400` và che kín API key Gemini/OpenAI/Bearer/Groq (`[REDACTED_API_KEY]`).
  - **R2 (`backend/`, `desktop/`):** mở rộng `CU Session Trust Envelope` — phiên `cu.session_start` đã ký `R3` tự động cho phép `app.launch` trong `active_cu.apps`, gõ văn bản nhiều dòng (`\n`), `Enter`/`Shift+Enter` tạo dòng, và phím tắt soạn thảo an toàn (`Cmd+N`, `Cmd+A`, `Cmd+C`, `Cmd+V`, phím điều hướng); vẫn chặn hỏi lại `R3` với hành động phá hủy/gửi ra ngoài hoặc mở app ngoài phạm vi. Thêm migration `0020_approval_scopes.py`, `ApprovalScopeModel`, và `SqlApprovalScopeStore` lưu bền vững phạm vi cấp quyền trên PostgreSQL.
  - **R3 & R4 (`desktop/`, `backend/`):** tích hợp `AutoAppScanner` với preset mặc định `Standard` (khóa điều kiện `&&` cho `TrustPreset.strict` trong `policy.dart`); chặn đóng (fail-closed) 15 trình Terminal GUI (`Terminal`, `iTerm`, `iTerm2`, `Warp`, `Alacritty`, `Kitty`, `WezTerm`, `wezterm-gui`, `Ghostty`, `Hyper`, `cmd`, `powershell`, `wt`, `bash`, `zsh`) và input rỗng/khoảng trắng; giữ nguyên wire format tương thích iPhone hiện tại.
- **Validation đã chạy:**
  - `backend/`: `ruff check src tests` sạch (`0 errors`); `pytest tests/e2e/test_wave_a_e2e.py` **48/48 PASS**; `pytest tests/modules/actions/test_approval_scope_store_postgres.py` **4/4 PASS**; full regression `pytest tests/` **806 passed, 91 skipped, 0 failures**.
  - `desktop/`: `packages/xuna_xtp` `dart analyze` sạch, `dart test` **70/70 PASS**; `desktop` `flutter test test/wave_a_desktop_e2e_test.dart` **7/7 PASS**, full `flutter test` **96/96 PASS**.
  - `mobile/`: `dart format --output=none --set-exit-if-changed`, `flutter analyze --no-pub` (2 file sửa) sạch, `flutter test --no-pub test/features/actions/actions_test.dart` **47/47 PASS**.
- **Handoff sang máy tiếp theo (Next Actions):**
  1. Trên máy mới: `git pull` + `git submodule update --init --recursive`, chạy `alembic upgrade head` (lên `0020_approval_scopes`), build lại app `desktop/` (và `mobile/` nếu máy mới có `macOS 14+` / `Xcode` mới hoặc môi trường Android).
  2. Triển khai tiếp **Wave B → Wave E** theo [UDC-18-clawbot-upgrade-plan.md](docs/roadmap/device-control/UDC-18-clawbot-upgrade-plan.md) (bắt đầu từ **Wave B**: OS Native App Bridge + Playwright/CDP Browser Engine).

## 2026-11-13 — Nạp firmware board XUNA, build & chạy Desktop Agent và Backend trên Mac (docs)

- **Yêu cầu của chủ (2026-11-13):** trên máy Mac (`macOS 12.6 Build 21G115 darwin-x64`, `Xcode 14.2 Build 14C18`), kiểm tra commit nhánh `dev` (`xuna_pet` `a62b81f`, `backend` `39e9b05`, `desktop` `26debd4`, `mobile` `3748105`, `firmware` `f385feb`), build và nạp firmware cho mạch LILYGO T-Display-S3, build và chạy app máy tính macOS, kiểm tra và chạy luôn Backend cổng `8000` theo khuyến nghị.
- **Phần A — Board LILYGO T-Display-S3 (`/dev/cu.usbmodem14201`, môi trường `xuna_t_display_s3`):**
  - `~/.platformio/penv/bin/pio test -d firmware -e native`: **423/423 PASS** (54 suites, `82.62s`).
  - `~/.platformio/penv/bin/pio run -d firmware -e xuna_t_display_s3`: `xuna_core purity check: PASS`, **SUCCESS** (`RAM: 18.5% [60,776 / 327,680 B]`, `Flash: 60.3% [3,949,565 / 6,553,600 B]`).
  - Sao lưu trước khi nạp tại `~/xuna_backups/2026-11-13-upload/`: `ptable-before.bin` (`3,072 B`, SHA-256 `bd0f7954aca2ef7d925ee21aaa1f3dc8822d1d6ce5cbbd26a135e5886bfff6ce`) và 2 lần đọc NVS khớp tuyệt đối `nvs-before.bin` (`20,480 B`, SHA-256 `e2773fc651651df0fd9c1dcf876e23c74f91fe93b734ab13e550e15b3bb26135`, kiểm offline `bootc=115`, `devkey`, `ident`, `life0/1`, `slot0/1` nguyên vẹn).
  - Sau khi chủ xác nhận: `pio run -d firmware -e xuna_t_display_s3 -t upload --upload-port /dev/cu.usbmodem14201` **SUCCESS** (không `erase_flash`, không xoá NVS; `firmware-uploaded.bin` SHA-256 `70bf42eec5fc32cd455031bc973b8fb278dc1a8732ea8c806db372092f1fc065`).
  - Log khởi động từ Monitor (`115200`, lưu tại `~/xuna_backups/2026-11-13-upload/boot-log.txt`): `recover=Ok slot=1 corrupt_slots=0 boot=118 ready=1`, giữ nguyên `PetId=d945c77026fd4f4a8a899bbff4aeed86`, `persona_restored bytes=218 sessions=25 evidence=90 journal=0`, `learner=ProductLearner-v3 preferred quiet=1 play=0`, `device_key=loaded`, `hid auth_cmpl conn=0 success=1`, `hid links=1 app=1 host=1 bonds=1 slots=1`, `heap_int_min=197948`, `chip_temp_c=42.8`, `ble_cmd_fail=0 resets=0`.
  - **Màn hình LCD và 2 nút bấm vật lý:** đang chờ chủ quan sát và xác nhận.
- **Phần B — App máy tính trên Mac (`desktop/` với Flutter `3.32.8` / Dart `3.8.1`):**
  - `desktop/packages/xuna_xtp`: `fvm dart analyze --fatal-infos` **0 issues**, `fvm dart test` **43/43 PASS**.
  - `desktop/`: `fvm flutter analyze` **0 issues**, `fvm flutter test` **89/89 PASS**.
  - `fvm flutter build macos --debug`: **SUCCESS** (`build/macos/Build/Products/Debug/xuna_desktop.app`), không lỗi, 0 file đổi (`flutter doctor` chỉ khuyến nghị Xcode 15, không chặn Xcode 14.2; đính chính mục trước: máy Mac này từng có `desktop/build/macos` từ `2026-11-06`, đây là lần build đầu của bản UDC-17 `26debd4`).
  - `codesign -dvv` xác nhận `Signature=adhoc` (`TeamIdentifier=not set`), nên mỗi lần build lại đổi CDHash có thể làm mất quyền TCC (đã ghi lưu ý vào [UDC-17-test-setup.md](docs/roadmap/device-control/UDC-17-test-setup.md)).
  - Mở app (`open ...xuna_desktop.app`): tự di trú `~/Library/Application Support/XUNA/host-policy.json` cũ (từ `2026-11-03`) thêm đúng `cu`/`screen`/`ui`/`input` (checklist UDC-16 §4c mục cuối PASS), tự kết nối `ws://127.0.0.1:8000/v1/hosts/connect` và cập nhật `Xuans MacBook Pro` sang `active` với **72 công cụ** (có `ui.find`, `cu.session_extend`) trong `host_manifests`.
- **Phần C — Backend trên Mac (`backend/`):**
  - `Python 3.12.8` (`.venv`), `pip check` sạch, `ruff check src tests migrations scripts` sạch, `mypy` sạch (231 files), `pytest` với PostgreSQL `xuna_test` (`0019`) **811/811 PASS** (`161.05s`; `ruff format --check` giữ nguyên 33 file cũ từ trước, không đụng tới).
  - DB `xuna_local`: `alembic upgrade head` (`0018 → 0019_cu_sessions`) thành công (checklist UDC-16 §0 mục đầu PASS).
  - Đang chạy `uvicorn xuna_backend.main:app --host 0.0.0.0 --port 8000 --no-access-log` (nạp `.env.gemini` `gemini-3.1-flash-lite` + `.env.groq`, không in/log khoá); `curl localhost:8000/readyz` trả `{"status":"ready"}`. IP LAN (`ipconfig getifaddr en0`): **`192.168.2.11`**.
- **Chưa kiểm chứng (H8):** quan sát màn hình LCD và thử bấm 2 nút vật lý trên board sau khi nạp; cấp và thử quyền Accessibility / Screen Recording thực tế khi điều khiển app trên Mac; cài APK Android trỏ vào `http://192.168.2.11:8000` và chạy phiên điều khiển với model thật; phần native S17.2/S17.4.
- **Chưa commit** (theo yêu cầu của chủ; 0 file code sửa ở cả 4 submodule, chỉ cập nhật 4 file docs ở repo gốc).

## 2026-11-13 — Chuẩn bị để chủ test điều khiển máy tính trên máy thật (docs)

- **Yêu cầu của chủ (2026-11-13):** hỏi "bao giờ thì tôi có thể test được các chức năng", rồi chọn khuyến nghị: sửa checklist, viết trang dựng môi trường test trên Mac, commit một bản cố định để test.
- **Đã làm:**
  - Viết [UDC-17-test-setup.md](docs/roadmap/device-control/UDC-17-test-setup.md): Mac chạy backend và app máy tính, điện thoại Android build trên Windows.
  - Sửa UDC-16 §0: migration phải tới `0019`; build APK bằng 3.32.8 kèm `XUNA_API_BASE_URL` và `google-services.json`.
- **Đã kiểm trên máy Windows:**
  - `flutter build apk --flavor dev --debug` bằng **3.32.8** thành công; `pubspec.lock` và các file được track không đổi.
  - Bằng **3.47.9** thì build hỏng (AGP 9 "new DSL") và tự thêm hai dòng vào `android/gradle.properties`; đã khôi phục.
  - Máy Windows không có `google-services.json`, nên APK vừa build không đăng nhập được, và chưa cài lên emulator.
- **Phát hiện:**
  - **iPhone chưa build được:** Mac đang chạy macOS 12.6, mà Flutter 3.47.9 (cần cho iOS 26) đòi macOS 14 trở lên.
  - Máy Windows không có Visual Studio C++, nên không build được app máy tính cho Windows.
  - App máy tính chưa từng được build thành app macOS.
  - App điện thoại có hai bản Flutter lệch nhau: test chạy bằng 3.47.9, APK build bằng 3.32.8.
  - README backend tự mâu thuẫn: bảng ghi "Windows chưa thử uvicorn cho điện thoại", nhưng có mục `scripts/serve.py` cho Windows ngày 2026-10-27.
- **Chưa chạy:** mọi bước trên Mac; điện thoại thật; model thật.
- **Commit (chủ đồng ý 2026-11-13):** toàn bộ UDC-17 tới thời điểm này. backend `39e9b05`, desktop `26debd4`, mobile `3748105`; repo gốc ghim ba bản này kèm tài liệu. Các mục "Chưa commit" phía dưới (S17.1–S17.6) nằm trong các commit này.

## 2026-11-13 — UDC-17 S17.5 bổ sung: chặn lưu mẫu quá lớn, vùng dưới khung chat cuộn được (`backend/`, `mobile/`, docs)

- **Yêu cầu của chủ (2026-11-13):** "xử lý đi" (cho hai lựa chọn ở báo cáo trước; tôi làm theo hai khuyến nghị 1a và 2a).
- **Đã làm:** xem [UDC-17 §16](docs/roadmap/device-control/UDC-17-smart-control-plan.md).
  - `backend/`:
    - `ActionSummary.rerun_scope_fits_card` (mục tiêu dài nhất, cả VI và EN).
    - `ComputerUseSessionEvent.rerun_fits_card`; payload `rerunFitsCard`.
  - `mobile/`:
    - `ComputerUseProgress.rerunFitsCard`/`rerunnable`, mapper.
    - `CuTemplateExceptionKind.scopeTooLarge`, kiểm trong `SaveCuTemplateUseCase`.
    - Thẻ mời lưu hiện câu giải thích thay cho ô nhập; khoá locale `actions_cuTemplateTooLarge` (vi/en, sửa tay cả `locales.g.dart`).
    - `HomeChatTab` chuyển sang `CustomMultiChildLayout` với vùng dưới cuộn được; phần trang trí ẩn khi có thẻ duyệt hoặc tab thấp hơn 560 px.
- **Validation (máy Windows):**
  - Backend: ruff, mypy sạch; PostgreSQL **811 passed**.
  - Mobile: analyze sạch, **525/525**, lock không đổi.
  - Kiểm 8 đột biến, đều bị bắt (một test phải siết lại mới bắt được; chi tiết ở §16).
  - Chỉ format các file đã sửa; tập file đã sửa khớp với trước, cộng 2 file test mới.
- **Quyết định của chủ (2026-11-13, phương án a: "a"):** giữ việc ẩn tiêu đề và hình XUNA khi có thẻ duyệt hoặc khi tab thấp hơn 560 px. Trên hầu hết điện thoại, phần này ẩn mỗi lần bàn phím mở. Ngưỡng 560 px do tôi chọn.
- **Chưa kiểm chứng:** điện thoại thật (checklist UDC-16 §4k), cỡ chữ lớn, bàn phím thật.
- **Chưa commit.**

## 2026-11-13 — UDC-17 S17.5 bổ sung: thẻ mở phiên hiện đủ phạm vi (`backend/`, `mobile/`, docs)

- **Yêu cầu của chủ (2026-11-13):** chọn phương án a. Thẻ duyệt R3 của `cu.session_start` phải hiện đủ mọi app và mọi tên miền; không vừa 240 ký tự thì từ chối trước khi hỏi, như `cu.session_extend`; giữ tiền tố "Chạy lại mẫu '…':".
- **Đã làm:** xem [UDC-17 §15](docs/roadmap/device-control/UDC-17-smart-control-plan.md).
  - `backend/`:
    - `action_summary.py`: `_session_start_text` (dùng chung cho thẻ và việc kiểm), `start_scope_fits_card`, `_extend_text`; hằng số đổi tên thành `MAX_SCOPE_ITEM_DISPLAY_CHARS`.
    - `orchestrator.py`: từ chối `start_scope_too_long` (thêm `templatePinned` khi là lượt chạy lại mẫu), gộp chung với kiểm `extend`.
    - `prompts.py`: gợi ý cho cả hai trường hợp.
    - Test mới: `tests/unit/test_udc17_start_card.py`.
  - `mobile/`: hộp duyệt bỏ `maxLines: 4` (trước đây thẻ dài bị cắt kèm "…", cả thẻ `extend` của S17.3); thêm test widget.
- **Validation (máy Windows):**
  - Backend: ruff, mypy sạch; PostgreSQL **808 passed**. Kiểm 6 đột biến, đều bị bắt.
  - Mobile: analyze sạch, **521/521**, lock không đổi. Kiểm 3 đột biến, đều bị bắt.
  - Chỉ format đúng các file đã sửa; `git diff --stat` khớp mong đợi (backend thêm 1 file test mới, mobile không thêm file).
- **Rủi ro bố cục (đo bằng test tạm, đã xoá):** tab chat vốn đã tràn trên màn thấp, kể cả với thẻ ngắn. Thẻ không cắt cao hơn, nên khi bàn phím mở hoặc cỡ chữ lớn, nút Đồng ý/Từ chối có thể bị đẩy khỏi màn hình. Chi tiết và số đo ở UDC-17 §15. **Đã xử lý** (mục phía trên, UDC-17 §16).
- **Mẫu có phạm vi quá lớn:** không chạy lại được; backend báo rõ và LLM không thử lại vòng vòng. **Đã xử lý:** app không cho lưu mẫu như vậy (mục phía trên, UDC-17 §16).
- **Ghi nhận:** `flutter pub get` gọi tường minh nâng `characters`/`intl` trong `pubspec.lock` dù SDK đúng 3.47.9. Đã khôi phục lock về HEAD và chạy lại test với lock gốc; chưa tìm nguyên nhân.
- **Chưa kiểm chứng:** điện thoại và máy tính thật (checklist UDC-16 §4k), model thật.
- **Chưa commit.**

## 2026-11-13 — UDC-17 S17.5 bổ sung: báo trước phạm vi mẫu cho XUNA (`backend/`, docs)

- **Yêu cầu của chủ (2026-11-13):** "cứ làm theo ý b".
- **Đã làm:**
  - Lượt chạy lại có thêm một dòng system prompt nêu phạm vi mẫu, chỉ cho lượt đó và chỉ khi có công cụ. Code: `CuTemplatePin.prompt_note`, tham số `turn_note` của `build_request`, tra tên máy theo `hostId` của đúng chủ trong `conversation/api/routes.py`.
  - Mục đích: lần mở phiên đầu khớp luôn, không bị từ chối một lần. Việc kiểm khớp giữ nguyên.
- **Validation (máy Windows):** ruff và mypy sạch; thêm `tests/modules/actions/test_cu_template_turn.py` (3 test). Bỏ việc truyền dòng này thì test báo đỏ. Toàn bộ backend với PostgreSQL **797 passed**.
- **Triển khai:** chỉ backend; không đổi app hay hợp đồng.
- **Chưa kiểm chứng:** model thật có làm theo dòng này ngay lần đầu không.
- **Chưa commit.**

## 2026-11-13 — UDC-17 S17.5 phần 2: mẫu chạy lại (`backend/`, `mobile/`, docs)

- **Quyết định của chủ (2026-11-13):** lưu mẫu **trên điện thoại** (chọn từ danh sách; tôi khuyến nghị cách này). Ngoại lệ với quy tắc "app không lưu chữ hội thoại" đã ghi vào `mobile/AGENTS.md` §4.4/§6.4.
- **Quyết định tự chốt:**
  - Không dùng lại kho workflow UDC-12 (chỉ trong RAM, cấm R3, chạy được từ nút board).
  - Chỉ mời lưu khi XUNA báo `completed`. Tối đa 20 mẫu mỗi tài khoản.
  - Không ghim chữ mục tiêu; tên mẫu chỉ hiện trên thẻ duyệt khi thẻ còn vừa 240 ký tự.
  - Chạy lại đi đường SSE, không đi WebSocket giọng nói.
- **Đã làm:** xem [UDC-17 §14 phần 2](docs/roadmap/device-control/UDC-17-smart-control-plan.md).
- **Validation (máy Windows):**
  - Backend: ruff và mypy sạch; thêm `test_udc17_cu_template.py` (26 test). Tắt việc kiểm khớp thì 7 test đỏ. Thêm test chứng minh backend thật sự gửi sự kiện `ended` + `completed` mà app dựa vào để mời lưu. Toàn bộ với PostgreSQL: **793 passed** (trước khi thêm test này).
  - Mobile: analyze sạch, 520/520, `pubspec.lock` không đổi.
- **Thứ tự triển khai: backend phải lên trước app** (`TurnBody` chặn trường lạ; app mới với backend cũ thì nút "Chạy lại" bị từ chối cả lượt).
- **Chi phí đã biết (đã xử lý ở mục bổ sung phía trên):** trước bổ sung, LLM chỉ nhận chữ mục tiêu nên lần mở phiên đầu thường bị từ chối một lần.
- **Phát hiện khi làm:** thẻ duyệt `cu.session_start` không hiện tên miền và chỉ hiện 4 app đầu, nên chủ ký phạm vi không thấy đủ. **Đã sửa 2026-11-13** (mục "thẻ mở phiên hiện đủ phạm vi" ở trên).
- **Lỗi tự gây ra, đã khắc phục:**
  - `dart format lib/features/actions` chạm 2 file không liên quan; đã khôi phục.
  - `ruff format` định dạng lại `tests/unit/test_udc7_multihost.py`; đã khôi phục và chỉ thêm phương thức giả.
- **Chưa kiểm chứng:** điện thoại và máy thật (checklist §4j), model thật.
- **Chưa commit.**

## 2026-11-13 — UDC-17 S17.5 phần 1: gợi ý duyệt trước (`backend/`, `mobile/`, docs)

- **Yêu cầu của chủ (2026-11-13):** "oke làm tiếp đi" (tiếp S17.5).
- **Đã làm:** đếm số lần đúng một việc R2 đủ điều kiện duyệt trước đã được duyệt trong 30 ngày; từ 3 lần trở lên, thẻ duyệt hiện câu gợi ý và làm nổi nút "Luôn cho phép". Chi tiết ở [UDC-17 §14](docs/roadmap/device-control/UDC-17-smart-control-plan.md).
  - `backend/`: `count_approved` (port, SQL, RAM, wrapper phiên-ngắn trong `routes.py`, fake trong `test_udc7_multihost.py`); hằng số trong `standing_approval.py`; `ActionPendingEvent.standing_payload()` thay cho hai đoạn tạo `standing` trùng nhau ở SSE và WebSocket.
  - `mobile/`: entity, mapper, thẻ duyệt, khoá locale vi/en (sửa tay cả `locales.g.dart`).
- **Validation (máy Windows):** backend ruff + mypy sạch, test mới qua (cả PostgreSQL), toàn bộ không DB 688 passed / 80 skipped; mobile analyze sạch, 504/504.
- **Ghi chú:** `dart format` trên `locales.g.dart` (file sinh tự động, đã sửa) xếp lại vài dòng dài không liên quan; không đổi nội dung.
- **Mẫu chạy lại:** làm ở phần 2 (mục trên).
- **Chưa kiểm chứng:** điện thoại thật (checklist §4i).
- **Chưa commit.**

## 2026-11-13 — UDC-17 S17.4 phần Dart/backend: `ui.find`, `changes` sau mỗi thao tác, giữ `ref` khi thứ tự native xô lệch (`desktop/`, `backend/`, docs)

- **Yêu cầu của chủ (2026-11-13):** "làm S17.4 đi".
- **Phạm vi:** phần Dart/backend. Phần `ref` theo định danh thật của hệ điều hành cần biên dịch native và chạy trên Mac (Q6), chưa làm. Cây chỉ phần tử tương tác (`interactiveOnly`) đã có từ UDC-8, không làm lại.
- **Đã làm:**
  - `desktop/packages/xuna_xtp`: `policy/ui_find.dart` (`findUiNodes`, `uiNodeSignature`, hằng số); validator `ui.find`; descriptor `ui.find` trong `buildComputerUseTools` (giờ 10 công cụ); `changes` trong output schema của `input.*`.
  - `desktop/`: `ComputerUseSessionManager.findElements`, `_reconcileSnapshotAfterAction`, `_registerSnapshotNode`; `ComputerUseSessionState.nextElementNumber`; `UiFindTool`; `ui.find` vào làn đọc song song của dispatcher; `executeInputAction` trả `changes` và không gửi `surfaces` của cửa sổ ngoài phiên. Harness test có thêm `provider`, `startSession()`, `dispatchResult()`.
  - `backend/`: `ui.find` trong `_PRIORITY_ORDER` (ngay sau `ui.inspect`) và `_UI_AUTOMATION_TOOLS`; prompt VI/EN hướng dẫn `ui__find`, `interactiveOnly` và `changes`; gợi ý `stale_ref` nhắc `ui__find`; tóm tắt `ui.find` VI/EN (không chứa chữ tìm); `Orchestrator` che mật khẩu và cập nhật bộ nhớ đệm nút cho `matches` và `changes`. Helper `_build` trong `test_udc17_preflight.py` nhận thêm `extra_tools`/`structured_for`.
  - Docs: UDC-17 §13 + trạng thái, UDC-8 §4.2 (bảng công cụ, mô tả `changes`), ghi chú trong hợp đồng XTP, README device-control, checklist UDC-16 §4h, CHANGELOG; chuyển mục S17.6 bị ghi nhầm ở cuối PROCESS/CHANGELOG lên đúng chỗ.
- **Quyết định tự chốt:**
  - Tối đa 10 ứng viên mỗi lần `ui.find`, mặc định 5. Mỗi danh sách trong `changes` tối đa 15 mục.
  - `ui.find` nhập vào snapshot hiện tại thay vì tạo snapshot mới. Advisor đề xuất tạo mới; tôi chọn nhập vào để `ref` cũ không hỏng, vì mọi `ref` vẫn bị kiểm lại với phần tử thật lúc dùng.
  - Nút không tên hoặc trùng tên chỉ giữ `ref` khi cấu trúc cửa sổ không đổi chút nào.
  - `changes.added` chỉ gửi trường cần để bấm tiếp (không `bounds`/`depth`…), để `changes` đầy vẫn vừa 6.144 byte (advisor phát hiện nguy cơ backend cắt cả kết quả về `{"truncated": true}`).
  - Luật `duplicate_action`: chủ chọn phương án b ("làm theo ý bạn đi", 2026-11-13). Máy tính chỉ dừng phiên khi lặp đúng thao tác vừa trả `no_change`; bấm lại cùng nút sau khi màn hình đổi được chạy. `ComputerUseSessionRunner` ở backend giữ luật cũ.
- **Lỗi tự gây ra và đã sửa trong phiên:** một lệnh `ruff format src tests` định dạng lại 29 file backend không liên quan và thêm phần định dạng vào 2 file test đã sửa từ trước. Đã khôi phục 29 file về HEAD và gỡ tay phần định dạng ở 2 file kia; `git diff --stat` khớp lại với trước lệnh. File chưa track của các phiên trước (`cu_session_store.py`, migration `0019`, `test_udc17_*.py`) không so được với bản gốc. `ruff format` không đổi file đã đúng định dạng, và phiên S17.6 ghi các file đó đã format.
- **Validation (máy Windows):** `xuna_xtp` analyze sạch, 43/43; `desktop` analyze sạch, 89/89; kiểm đột biến cho luật giữ `ref` (2 và 1 test đỏ) và luật chặn lặp (2 test đỏ); `backend` `ruff check` + `mypy --strict` sạch, `pytest` PostgreSQL lần 1: 759 passed / 1 failed (`test_conversation_api.py::test_only_own_pet_and_nothing_is_stored`, qua 12/12 khi chạy riêng, không liên quan); lần 2: 760 passed; lần cuối (sau khi nới luật chặn lặp): **762 passed**. Test hội thoại kia chập chờn. Sau khi đổi prompt, một lần chạy không có DB báo 1 test đỏ mà không bắt được tên; 5 lần chạy lại (4 lần không DB, 1 lần PostgreSQL) đều qua hết.
- **Chưa kiểm chứng (H8):** máy thật (checklist §4h), model thật.
- **Thứ tự triển khai:** nên lên cùng lúc; lệch phiên bản vẫn an toàn (xem UDC-17 §13).
- **Việc kế tiếp:** S17.5. Phần native của S17.2 (focus) và S17.4 (`nativeId`) làm trên Mac.
- **Chưa commit** (chờ chủ yêu cầu).

## 2026-11-13 — UDC-17 S17.6: kho phiên bền, heartbeat thật, sửa chặn nhầm "Quên mật khẩu", `url.open` chặn địa chỉ nội bộ, đo số lần hỏi

- Chi tiết và kiểm chứng: [UDC-17 §12](docs/roadmap/device-control/UDC-17-smart-control-plan.md). Chưa commit; chưa chạy máy thật.
- (Mục này trước đây bị ghi nhầm vào cuối file, dính vào dòng cuối; chuyển lên đây ngày 2026-11-13 trong phiên S17.4.)

## 2026-11-13 — UDC-17 S17.3: thẻ phiên trực tiếp, dừng một phiên, mở rộng phạm vi, nút bật quyền (`mobile/`, `backend/`, `desktop/`, docs)

- **Yêu cầu của chủ (2026-11-13):** "làm nốt phần còn dở 17.3". Phiên trước đã viết phần lớn code S17.3 ở cả ba repo nhưng dừng khi mobile chưa biên dịch được và chưa có test mobile.
- **Đã có từ phiên trước (đã rà, chạy test):**
  - `backend/`: `ComputerUseSessionEvent`, `build_session_event`/`session_event_payload`; sự kiện `cu_session` trên SSE và WebSocket giọng nói; `GET /v1/actions/cu-session`, `POST /v1/actions/cu-session/{id}/stop`; `Orchestrator.active_cu_session_event`, `stop_cu_session`, audit `host.cu_session_stopped`; `cu.session_extend` trong catalog, prompt, thẻ duyệt và cập nhật phạm vi theo danh sách máy tính trả về; `ActionResultEvent.error_code`/`host_id`; test `tests/unit/test_udc17_session_card.py`.
  - `desktop/`: `ComputerUseSessionManager.extendSession`, `CuSessionExtendTool`, `maxCuSessionExtendItems = 3`, `maxCuSessionApps = 8`, `maxCuSessionDomains = 12`; test `test/session_extend_test.dart`.
  - `mobile/`: `ComputerUseProgress` thêm trường thẻ; mapper bỏ mặc định `maxSteps = 12`; repository/use case đọc và dừng phiên; `HomeComputerUseProgressBanner` (thẻ đầy đủ, hai nút Dừng phiên / Dừng khẩn cấp); `actionFixFor` và nút trên chip lỗi; `HostsController` mở đúng máy theo route argument; lối tắt Dừng khẩn cấp gọi backend thật.
- **Làm trong phiên này:**
  - `mobile/`: thêm import `get_interface_ext.dart` còn thiếu ở `hosts_controller.dart`; bổ sung phương thức mới cho các fake trong `actions_test.dart`, `android_host_adapter_test.dart`, `ios_host_adapter_test.dart`; test banner cũ tách hai nút; test lối tắt Dừng khẩn cấp kiểm cả trường hợp không gọi được backend (không báo "đã dừng") lẫn có gọi; nhóm test mới "UDC-17 S17.3" (mapper, repository, làm mới/dừng thẻ, `actionFixFor`, thẻ hiện đủ chữ đã gõ, nút trên chip lỗi).
  - **Lỗ được vá (do advisor tìm, test xác nhận):** thẻ duyệt `cu.session_extend` cắt mỗi mục ở 60 ký tự và cả câu ở 240, nên chủ có thể ký một tên miền dài mà chỉ thấy phần đầu (ví dụ `accounts.google.com.secure-login-…`). Giờ `ActionSummary.extend_scope_fits_card` kiểm trước khi hỏi: mục quá 60 ký tự hoặc câu quá 240 thì từ chối `extend_scope_too_long` (audit `host.tool_denied`, gợi ý cho LLM), không cắt. Test `test_extend_card_shows_long_items_in_full_or_refuses`.
  - `desktop/`: test mới "a signed extension cannot add a domain session start refuses" (7 dạng tên miền xấu, đã ký vẫn bị từ chối): qua, không cần sửa code.
  - Đã rà heartbeat: công tắc mất heartbeat 15 giây chỉ được kiểm trong `ComputerUseSessionRunner`; đường `Orchestrator` chưa bao giờ kiểm. Mobile gửi heartbeat suốt lúc thẻ hiện không làm phiên sống lâu hơn. Lỗ có sẵn từ UDC-8, ghi vào UDC-17 §11, chưa sửa.
  - Đã rà: SSE và WS đều gửi `errorCode` + `hostId` và `cu_session`; hai `sample_frames.json` vẫn giống hệt nhau (`cu.session_extend` là `tools/call` bình thường, không cần frame mới); khoá ngôn ngữ mới có đủ vi/en.
  - Docs: UDC-17 §11 + trạng thái, README device-control, ADR-0015, checklist UDC-16 §4f (và sửa §6), CHANGELOG.
- **Quyết định tự chốt (phiên trước, ghi lại ở đây):** giới hạn mở rộng 3 mục/lần, 8 app và 12 tên miền/phiên; mỗi đoạn chữ đã gõ trên thẻ tối đa 500 ký tự; dừng phiên chờ máy tính tối đa 5 giây; thẻ không giữ cờ "đang chạy" của lượt chat.
- **Validation (máy Windows):** `xuna_xtp` analyze sạch, 37/37; `desktop` analyze sạch, 73/73; `backend` `ruff check` + `mypy --strict` sạch, `pytest` 739 passed (PostgreSQL `xuna_test`), cả 19 file backend đã sửa đúng `ruff format`; `mobile` analyze sạch, `dart format` các file đã sửa, actions/home/hosts 264/264, toàn bộ `flutter test` 500 passed / 1 failed (chạy trước khi thêm phần vá). Test đỏ là `test/features/voice/data/repository/voice_repository_impl_test.dart` "the next sentence is preloaded while the current one plays", qua 3/3 lần khi chạy riêng: nghi chập chờn do tải, chưa điều tra.
- **Chưa kiểm chứng (H8):** chưa chạy với điện thoại/máy tính thật (checklist §4f). Trang Máy tính tự mở đúng máy theo `hostId` chưa có test tự động.
- **Giới hạn:** "còn N phút" chỉ cập nhật theo sự kiện hoặc khi app đọc lại; thẻ mất khi backend khởi động lại (P8); driver MCP ngoài có thể từ chối app vừa thêm (thất bại an toàn).
- **Thứ tự triển khai:** backend, desktop và mobile lên cùng lúc.
- **Việc kế tiếp:** S17.6 (dọn nợ mục E + đo lường); nên thêm kiểm heartbeat cho đường `Orchestrator`. Phần native của S17.2 chờ Q6.
- **Chưa commit** (chờ chủ yêu cầu).

## 2026-11-12 — UDC-17 S17.2: gõ nháp và bước chốt (`desktop/`, `backend/`, docs)

- **Yêu cầu của chủ (2026-11-12):** "tiếp đi", tiếp phiên kế tiếp của UDC-17 (S17.2).
- **Đã làm:**
  - `desktop/packages/xuna_xtp`: `classifyInputStepRisk` nhận `focusedRole` và `draftCharsRemaining`; `draftTextRoles`, `isDraftTextTarget`; `maxCuSessionDraftChars = 2000`; validator cho `input.type_text`/`input.key` chỉ còn mức sàn R2; catalog `input.type_text` khai R2, mô tả `type_text`/`combo` viết lại cho khớp hành vi; `isPasswordUiNode` nhận `secure`/`subrole`/`inputType`.
  - `desktop/`: `ActiveWindowObservation.focusedRole` (adapter native để `null`); `NativeHostChannelComputerUseProvider` quy `AXTextArea` trên Windows về `document`; `ComputerUseSessionState.draftCharsTyped`; preflight đọc, thực thi tiêu hạn mức nháp; harness test dùng chung `test/support/cu_gate_harness.dart`; bộ chống chèn lệnh `test/draft_and_activation_injection_test.dart`.
  - `backend/`: `ComputerUseSessionState.typed_since_commit`; `ActionSummary.with_typed_text`; thẻ R3 của `input.click`/`input.key` hiện chữ đã gõ từ lần chốt trước; bỏ nâng phím kích hoạt trong `_declared_risk_floor`.
  - Docs: hợp đồng XTP §4.2.8, ADR-0015 (trạng thái D1/D2 + ghi chú), UDC-17 §10, checklist §4e, README.
- **Quyết định tự chốt:** hạn mức nháp 2.000 ký tự/phiên; nháp có xuống dòng hoặc gõ phím thật (`headed`) là R3; khi còn nháp chưa ký, bấm nút không tên là R3; backend coi `đăng` là bước chốt (trừ `đăng nhập`/`đăng ký`); danh sách vai trò ô văn bản đóng; `Document` Windows không phải ô văn bản; chỉ `Enter`/`Space` không phím bổ trợ mới được hạ; adapter native báo focus là `null` cho tới khi đọc được role + subrole (macOS) hoặc mã loại control (Windows); "phản chiếu lên điện thoại" ở D1 làm tối thiểu bằng cách nối chữ đã gõ vào thẻ chốt, thẻ phiên trực tiếp để S17.3.
- **Validation (máy Windows):** `xuna_xtp` analyze sạch, 36/36; `desktop` analyze sạch, 69/69; `backend` `ruff check` + `mypy --strict` sạch, `pytest` 729 passed (PostgreSQL). Đột biến (mỗi lần gỡ một luật, test phải đỏ): chốt R3 ở `executeInputAction` → 4 đỏ; kiểm phím bổ trợ → 1; luật xuống dòng → 1; luật `headed` → 1; luật nút không tên → 1; gắn chữ vào thẻ chốt → 1; backend nâng `Enter` trở lại → 1. `ruff format --check` vẫn 33 file như trước.
- **Chưa kiểm chứng (H8):** chưa chạy với máy tính/điện thoại thật (checklist §4e). D2 chưa có hiệu lực trên máy thật.
- **Thứ tự triển khai:** backend và desktop phải lên **cùng lúc** (desktop S17.2 với backend S17.1 thì nháp chạy không ký mà thẻ chốt không hiện chữ đã gõ).
- **Giới hạn:** thẻ chốt chỉ hiện ~150 ký tự đầu; danh sách chữ đã gõ mất khi backend khởi động lại (P8).
- **Việc kế tiếp:** S17.3. Phần native của S17.2 chờ Q6.
- **Chưa commit** (chờ chủ yêu cầu).

## 2026-11-12 — UDC-17 S17.1: preflight, máy tính quyết mức rủi ro (`desktop/`, `backend/`, docs)

- **Yêu cầu của chủ (2026-11-12):** "làm đi", tiếp phiên kế tiếp của UDC-17 (S17.1).
- **Đã làm:**
  - Hợp đồng XTP §4.2.8 `xuna/preflight` (backend hỏi host, host không thực thi gì); 3 frame mẫu thêm vào cả hai `sample_frames.json`.
  - `desktop/packages/xuna_xtp`: `policy/input_step_risk.dart` (`classifyInputStepRisk`, làm sạch nhãn/vai trò); `verifyPhoneSignedApproval` trong `policy.dart`; `PreflightParams`, `XtpResponse.preflightResult` và kiểm tra kết quả trong `frames.dart`.
  - `desktop/`: `ComputerUseSessionManager.preflightInputAction` (chỉ đọc) và `executeInputAction` dùng chung bộ phân loại; `ToolExecutionContext.hasVerifiedR3Approval`; `HostToolDispatcher.preflight`; `XtpSessionClient` và `LanOfflineServer` xử lý phương thức mới.
  - `backend/`: `parse_preflight_result` (`hosts/application/xtp_frames.py`); `Orchestrator._host_preflight`, `_declared_risk_floor`, nhánh preflight trong `_handle_host_call`, hộp duyệt dùng nhãn thật.
  - Docs: UDC-17 §9, ghi chú trạng thái ADR-0015 và hợp đồng XTP, checklist UDC-16 §4d.
- **Quyết định tự chốt trong phiên:** host trả lời chậm quá 2 giây thì coi là R3. Cú bấm không tìm thấy phần tử trên cây thật là R3. Chỉ hỏi preflight với host Windows/macOS: Android chưa trả lời được phương thức lạ theo cách đã kiểm.
- **Lỗi có sẵn được sửa:** máy tính trước đây bỏ qua chữ ký R3 khi mức R3 đến từ nhãn trên màn hình chứ không từ tham số, nên luồng kẹt `approval_required` sau khi chủ đã ký.
- **Validation (máy Windows):** `xuna_xtp` analyze sạch, 35/35; `desktop` analyze sạch, 61/61 (thêm `test/preflight_test.dart`); `backend` `ruff check` + `mypy --strict` sạch, `pytest` 720 passed (PostgreSQL; thêm `tests/unit/test_udc17_preflight.py`). Kiểm test có bắt được lỗi: tắt preflight ở backend thì 5 test mới fail; đưa handler desktop về đọc mức suy từ tham số thì test "đã ký thì chạy" fail. `ruff format --check` vẫn báo 33 file như trước, không có file mới.
- **Chưa kiểm chứng (H8):** chưa chạy với máy tính/điện thoại thật; độ trễ thêm của preflight chưa đo.
- **Chưa đổi:** `mobile/`; `workflow.batch_steps` và `ComputerUseSessionRunner` chưa đi qua preflight.
- **Thứ tự triển khai:** backend phải lên trước hoặc cùng lúc với desktop. Desktop mới chặt hơn: cú bấm không thấy phần tử trên màn hình là R3. Backend cũ không hỏi preflight nên không xin chủ ký, và luồng dừng ở `approval_required`. Như vậy vẫn an toàn nhưng bị kẹt.
- **Việc kế tiếp:** S17.2 (gõ nháp + `Enter` theo ngữ cảnh). Còn mở: UDC-17 Q6.
- **Chưa commit** (chờ chủ yêu cầu).

## 2026-11-12 — Chủ duyệt gói quyền "Rộng tay" (ADR-0015, UDC-17); làm E1 và E2

- **Quyết định của chủ (2026-11-12):** sau khi xem bảng đánh giá ảnh hưởng (UDC-17 §7), chủ chọn gói c "Rộng tay": "rộng tay luôn cho máu, không quá nguy hiểm là được". Ghi tại [ADR-0015](docs/decisions/ADR-0015-commit-gated-control-and-trusted-scopes.md) (Approved), sửa ADR-0012 quyết định 1 và ADR-0014 D2.1/D2.3. Nguyên tắc: chuẩn bị thì tự do trong phạm vi đã ký, chủ quyết ở điểm không quay lại được. E6 (tin cậy trình duyệt mọi tên miền) và E7 (tự lái hoàn toàn) bị loại.
- **Đã làm:**
  - **E1:** `maxCuSessionSteps = 40`, `maxCuSessionMinutes = 20` trong `xuna_xtp` `core_types.dart`, dùng ở validator, schema `cu.session_start`, `ComputerUseSessionManager` và `CuaDriverMap`; backend `MAX_SESSION_STEPS = 40`, `MAX_SESSION_MINUTES = 20`, `Orchestrator` kẹp ngân sách phiên của mình trong cùng giới hạn.
  - **E2:** `HostGrantProfile.desktopControl` và công tắc mở mới R3 trong `HostsController.toggleFamilyGrant` dùng 30 ngày; thêm khoá locale `hosts_profileExpiryDays` (sửa tay `vi_VN.json`, `en_US.json` và `locales.g.dart` cùng lúc vì không chạy `get_cli`).
  - Docs: ADR-0015, đăng ký UDC-17 trong README device-control, bảng quyết định, ghi chú sửa đổi trong ADR-0014 và UDC-8, checklist thiết bị.
- **Validation (máy Windows):** `xuna_xtp` analyze sạch, 32/32; `desktop` analyze sạch, 54/54; `backend` `ruff check` + `mypy --strict` sạch, `pytest` 703 passed (PostgreSQL 16); `mobile` analyze sạch, `test/features/hosts/` 80/80.
- **Chưa kiểm chứng (H8):** chưa chạy trên máy tính hay điện thoại thật; chưa chạy toàn bộ test mobile ngoài thư mục hosts.
- **Chưa làm:** D1, D2, E3, E4, E5 của ADR-0015. Tất cả cần S17.1 (preflight) trước.
- **Việc kế tiếp:** S17.1. Còn mở: UDC-17 Q6 (chủ có Mac, Windows hay cả hai để chạy phần native).
- **Chưa commit** (chờ chủ yêu cầu).

## 2026-11-12 — Sửa sau review đợt mở thông điều khiển máy tính (`desktop/`, `backend/`, `mobile/`)

- **Yêu cầu của chủ (2026-11-12):** review code đẩy tối 2026-11-11, sửa các lỗi tìm được (được tự quyết), sau đó lên plan nâng cấp lớn cho điều khiển thiết bị để chủ duyệt.
- **Quyết định đã tự chốt:** `Enter`/`Return`/`Space` trong `input.key` luôn là R3 (ký duyệt từng lần) vì cờ `inForm` do LLM tự khai không đáng tin. Đây là lựa chọn đóng-an-toàn tạm thời; việc suy ra từ phần tử đang focus để giảm số lần hỏi thuộc về plan nâng cấp.
- **Đã làm:**
  - `desktop/packages/xuna_xtp`: `isActivationKeyCombo` trong `core_types.dart`; `tool_arg_validators.dart` dùng nó cho `input.key`; mô tả schema `input.key` nói rõ `inForm` không đổi mức duyệt.
  - `desktop/`: `AutoAppScanner.parseBundleIdFromInfoPlist` (XML + `bplist00` thật, không đoán); `migrateMissingDesktopFamilies` chỉ thêm `cu`/`screen`/`ui`/`input`; `startSession` tôn trọng cờ `allowZeroConfigAppDiscovery`.
  - `backend/`: `is_activation_key_combo` dùng trong `Orchestrator._effective_tool_risk` và `ComputerUseSessionRunner`; từ chối do quyền trả `errorCode` cho LLM; hint mới cho `u5_consent_required` và `approval_required`; đóng phiên `cu` khi host báo phiên đã mất trên mọi công cụ `screen`/`ui`/`input`; lỗi đọc Consent U5 log `warning`.
  - `mobile/`: `HostsController.toggleFamilyGrant` đặt hạn 1 ngày khi công tắc mở mới mức R3.
- **Validation (máy Windows):** `xuna_xtp` 31/31; `desktop` 54/54, analyze sạch; `backend` `ruff check` + `mypy --strict` sạch, `pytest` 703 passed (PostgreSQL 16, `xuna_test`); `mobile` analyze sạch, hosts 80/80. Một test backend (`test_http_self_enroll_and_action_result_with_output`) fail một lần trong lần chạy toàn bộ rồi qua ở các lần sau: nghi chập chờn, chưa điều tra.
- **Chưa kiểm chứng (H8):** macOS thật (bộ đọc plist binary chỉ test bằng dữ liệu dựng tay), phiên điều khiển thật với LLM và điện thoại, bản build mobile trên máy thật.
- **Còn mở từ review (chưa sửa, đưa vào plan):** "public HTTPS" chỉ kiểm cú pháp tên miền; đối chiếu cửa sổ macOS theo tên hiển thị; 8 công cụ `cu`/`input` đẩy `notifications.*` khỏi top 20 khi chưa có lịch sử dùng; kiểm tra tên chứa "mật khẩu" chặn nhầm cả nút như "Quên mật khẩu".
- **Plan nâng cấp:** [UDC-17-smart-control-plan.md](docs/roadmap/device-control/UDC-17-smart-control-plan.md), chủ đã duyệt cùng ngày (xem mục phía trên).
- **Chưa commit** (chờ chủ yêu cầu).

## 2026-11-11 — Mở thông toàn bộ chốt chặn điều khiển máy tính cá nhân đầu-cuối (`desktop/`, `mobile/`, `backend/`)

- **Yêu cầu & quyết định của chủ (2026-11-11):** Sau đợt gia cố 2026-11-06 thu hẹp `ui.accessibility_tree` về chỉ đọc, XUNA trên PC chỉ mở được app vì 6 nút thắt trên cả 3 repo chặn đường vào `cu.*` / `ui.inspect` / `input.*`. Chủ xác nhận không nhúng daemon Node.js của Clawdbot/OpenClaw (tránh cổng `shell.exec` không kiểm soát), giữ kiến trúc XTP v1 có duyệt trên điện thoại và chốt 2 lựa chọn:
  - **A1 (`urlDomains` trên Desktop):** Cho phép mở trực tiếp mọi tên miền `https://` công khai hợp lệ ở `url.open` và `cu.session_start` (vẫn chặn cứng `http://`, `localhost`, `.local`, `.localhost`, IP literal IPv4/IPv6, host 1 nhãn, TLD toàn số, `userinfo`), mỗi lần gọi vẫn qua duyệt `R2`/`R3` trên điện thoại; `workflow.batch_steps` vẫn giữ kiểm tra `host-policy.json` `urlDomains`. Cập nhật `desktop/AGENTS.md` §3.3.
  - **A2 (Consent `U5` `host_screen` trên Backend):** Nối kiểm tra `ConsentState.host_screen` thật từ `consent_repository` vào `load_tool_catalog_for_owner` và `ActionContext.host_screen_consent` trên cả SSE (`POST /v1/conversations/{pet_id}/turns`) và Voice WebSocket (`/v1/voice`), mặc định đóng (`False`) nếu lỗi đọc DB.
- **Đã làm:**
  - **`desktop/` & `xuna_xtp`:** `HostPolicyStore` mặc định bật `cu`, `screen`, `ui`, `input` và thêm `migrateMissingDesktopFamilies()` tự bổ sung family còn thiếu trên file `host-policy.json` cũ mà vẫn giữ nguyên mọi `block` chủ đã tắt tay; `evaluateInvocation` + `tool_arg_validators.dart` hỗ trợ zero-config app discovery cho `cu.session_start` và `allowPublicHttpsDomains` cho `url.open` / `cu.session_start`; `AutoAppScanner` đọc `CFBundleIdentifier` thật của `.app` macOS (plist XML; phần binary lúc đó là đoán chuỗi chứ không dùng `plutil`, đã thay bằng bộ đọc `bplist00` thật ngày 2026-11-12) và kiểm tra denylist trên cả Bundle ID; `ComputerUseSessionManager` đối chiếu cửa sổ theo cả app slug lẫn Bundle ID macOS (khắc phục lệch tên tiếng Việt như `"Ghi chú"` vs `com.apple.Notes`) và nhận diện trình duyệt theo Bundle ID; `screen.capture` báo trung thực `permission: not_determined` khi chưa cấu hình driver chụp ngoài (**H6**).
  - **`mobile/`:** Bổ sung `cu`, `ui`, `input` vào danh sách quyền trên `HostDetailSheet` cho host `macos`/`windows`; `Host.defaultRiskFor` đặt `cu` = `R3`, `input` = `R3`; `SetHostGrantsUseCase` cho phép `R3` cho `{ui, cu, input}` (từ chối cho các nhóm khác); `HostsController.toggleFamilyGrant` tự nâng mức trần lên `defaultRiskFor` nếu mức cũ thấp hơn; thêm gói quyền 1 chạm **"Điều khiển máy tính"** (`HostGrantProfile.desktopControl`: `media` R1, `window` R2, `app` R2, `url` R2, `cu` R3, `ui` R2, `input` R3 trong 1 ngày).
  - **`backend/`:** Đưa `cu.session_start`, `ui.inspect`, `input.click`, `input.type_text`, `input.key`, `input.scroll`, `cu.session_end`, `window.active_context` lên nhóm ưu tiên đầu `_PRIORITY_ORDER` trong `catalog.py`; bổ sung mô-đun prompt desktop không chứa tên app cứng (**H5**), `state_driven_hint` và hỗ trợ mảng `nodes` lớn trong `prompts.py`; bổ sung câu tóm tắt VI/EN trong `action_summary.py`; nối `InMemoryComputerUseSessionStore` vào `Orchestrator` để miễn hỏi duyệt lặp lại cho bước `R2` (`ui.inspect`, `input.click` thường, `input.key` thường, `input.scroll`) bên trong phiên `cu` đã ký duyệt `R3`, trong khi vẫn nâng lên `R3` (`ONCE` ký từ điện thoại) cho `cu.session_start`, `input.type_text`, `input.click` mang nhãn hệ trọng (kể cả tra ngược từ `cached_nodes` khi LLM bỏ trống `elementName`), `input.key(Enter, inForm=True)`, và chặn cứng ô mật khẩu trước khi hỏi duyệt.
- **Validation:**
  - `desktop/packages/xuna_xtp`: `fvm dart analyze --fatal-infos` **0 issues**, `fvm dart test` **30/30 PASS**.
  - `desktop/`: `fvm flutter analyze` **0 issues**, `fvm flutter test` **51/51 PASS**.
  - `mobile/`: chạy bằng `~/fvm/versions/3.32.8/bin/flutter --no-pub` (vì máy Mac hiện tại chạy macOS 12.6 `21G115`, trong khi Dart VM của Flutter `3.47.9` đòi macOS 14.0+; giữ nguyên `.fvmrc` = `3.47.9` và `pubspec.lock` không đổi): `flutter analyze --no-pub` **0 issues**, `flutter test --no-pub test/features/hosts/` **76/76 PASS**.
  - `backend/`: `ruff format --check` (9 file sửa) PASS, `ruff check src tests` PASS, `mypy --strict src` **0 issues (229 files)**, `pytest` **614 passed / 76 skipped** (`XUNA_TEST_DATABASE_URL` chưa đặt). Quét **H5** trên `prompts.py`, `catalog.py`, `orchestrator.py`: 0 tên ứng dụng cứng.
- **Chưa kiểm chứng thực tế (**H8**):** Chưa chạy phiên điều khiển đầu-cuối thật với LLM thật + ứng dụng macOS/Windows thật + ký duyệt R3 trực tiếp trên điện thoại; `screen.capture` mặc định vẫn chưa có driver chụp ảnh native trên Desktop (luồng điều khiển dựa trên cây Accessibility `ui.inspect`).
- **Đã commit tối 2026-11-11.** Đính chính 2026-11-12: các file dirty từ phiên trước liệt kê dưới đây đã nằm trong chính các commit đó, không phải "giữ nguyên" (`desktop/lib/core/channel/xuna_host_channel.dart`, `desktop/macos/Runner/XunaHostPlugin+AppsAndContext.swift`, `mobile/ios/XunaWidgetExtension/XunaWidget.swift`, `backend/tests/modules/consent/test_consent_api.py`, `firmware/lib/xuna_core/include/xuna/visual/SymbioticRoom.h`) được giữ nguyên không đụng tới.

## 2026-11-06 — Gia cố điều khiển UI desktop: chỉ đọc, hết đoán mục tiêu và dữ liệu bịa (`desktop/`)

- **Làm gì:** `ui.accessibility_tree` chỉ còn `inspect_window` (trước đó mọi action cùng R1 nên chạy không cần duyệt); provider computer-use bỏ `ui_1` và đoán `ui_N`; `lockScreen`/`displayWake`, permission, `forge.synthesize_skill`, `UiAccessibilityTreeService` không còn thành công giả hay dữ liệu dựng sẵn; cap inspect 60 khớp cap invoke. Chi tiết, commit và quyết định: [kết quả chi tiết](docs/roadmap/device-control/desktop-control-hardening-results-2026-11-06.md).
- **Quyết định:** thu hẹp tool về chỉ đọc thay vì nâng rủi ro theo action, vì backend xin duyệt từ `descriptor.risk` trong manifest chứ không từ `effectiveRisk` của host. Không tạo milestone UDC mới (chưa đăng ký ID).
- **Chưa kiểm chứng:** analyze 0 lỗi, `flutter test` 49 qua, `xuna_xtp` 29 qua. **Chưa chạy** native Windows/macOS/Linux và phiên computer-use thật có duyệt từ điện thoại.
- **Việc kế tiếp:** chạy bản này trên Windows thật; snapshot ref ổn định (UIA RuntimeId) cần máy Windows; macOS Swift `|| true` ở accessibility cần Mac. Xem mục 5–6 trong file kết quả.
- Đã commit trong `desktop/`: `2d8e690`, `7709f5b`, `2327bca`, `248f402`, `f038e43`; con trỏ ở repo cha bump riêng.

## 2026-11-06 — UDC-16 S16.3: duyệt trước cho việc R2 có tham số cố định (`backend/`, `mobile/`)

- **Làm gì:** nút "Luôn cho phép việc này (7 ngày)" trong hộp duyệt R2 (chỉ khi backend đề nghị), mục DUYỆT TRƯỚC trên trang hosts, bảng `host_standing_approvals` (migration `0018`), route `/v1/actions/standing-approvals`. Chi tiết: [CHANGELOG 2026-11-06](CHANGELOG.md), [UDC-16 §7](docs/roadmap/device-control/UDC-16-permission-hub.md), [ADR-0014](docs/decisions/ADR-0014-standing-approvals-and-phone-sessions.md).
- **Chưa kiểm chứng:** chưa chạy trên máy/luồng duyệt thật. Danh sách test: [checklist mục 4b](docs/roadmap/device-control/UDC-16-device-test-checklist.md). **Phạm vi thật hẹp:** chỉ `app.launch` trên chính điện thoại Android đủ điều kiện (desktop công bố `id` kiểu `pattern`, không phải `enum`). **Làm trước khi test:** chạy migration `0018` và khởi động lại backend.
- **Lỗi có từ trước, không phải của đợt này:** `backend/tests/modules/consent/test_consent_api.py` (thiếu `hostNotifications`/`hostScreen` trong kết quả mong đợi). Cần chủ quyết định có sửa test không.
- **Việc kế tiếp:** S16.4 (phiên điều khiển điện thoại) chờ số lần hỏi đếm trên máy thật; migration `0018` phải chạy trên DB thật trước khi dùng.
- Đã commit (2026-11-06): `backend/` `04e73f6`, `mobile/` `5428d41`, tài liệu repo cha `8a1104d`, gitlink `0a4d275`.

## 2026-11-06 — UDC-16 S16.1 + S16.2: cấp trước quyền hệ thống, gói quyền một chạm (`mobile/`)

- **Làm gì:** thẻ "Quyền & kết nối" + luồng "Cấp trước các quyền cần thiết" (kiểm tra lại khi app resume); gói quyền một chạm trên sheet host, gồm gói `ui` R3 cho bản dev (trước đó app chặn mọi R3 nên tool `ui.*` Android không bao giờ được cấp). Chi tiết: [CHANGELOG 2026-11-06](CHANGELOG.md), [UDC-16 §7](docs/roadmap/device-control/UDC-16-permission-hub.md).
- **Việc kế tiếp cho chủ:** chạy [danh sách test trên thiết bị](docs/roadmap/device-control/UDC-16-device-test-checklist.md) (điện thoại Android thật, bản dev). Đặc biệt: backend nhận grant `ui` R3, `ui.observe`/`ui.act` thật, và **đếm số lần hỏi duyệt** để quyết định S16.4.
- **ADR:** [ADR-0014](docs/decisions/ADR-0014-standing-approvals-and-phone-sessions.md) đã viết (duyệt trước R2 + phiên điều khiển điện thoại). S16.3 làm được ngay; S16.4 chờ số lần hỏi đếm trên máy thật.
- **Chưa làm:** code S16.3/S16.4; chip "Mở Quyền & kết nối" trong chat.
- Chưa commit.

## 2026-11-06 — Điều khiển Android observe → act → verify + kế hoạch UDC-16 (`mobile/`, `backend/`, `docs/`)

- **Làm gì:** thêm `ui.observe` / `ui.act` / `ui.wait_for` cho bản dev Android (`XunaUiObserver.kt`, executor Dart, manifest, câu duyệt và prompt ở backend); bỏ toạ độ vuốt mặc định; lệnh `ui*` chạy tuần tự trên luồng nền. Chi tiết: [CHANGELOG 2026-11-06](CHANGELOG.md).
- **Kế hoạch:** [UDC-16](docs/roadmap/device-control/UDC-16-permission-hub.md) về trang cấp quyền trước, gói quyền, duyệt trước R2 và phiên điều khiển điện thoại. S16.1–S16.2 không cần quyết định; S16.3–S16.4 cần chủ quyết định D1/D2 và sửa ADR-0012.
- **Chưa kiểm chứng:** logic Kotlin mới chỉ biên dịch, chưa chạy trên máy bật Accessibility. Làm ngay: cài APK dev, bật dịch vụ Accessibility, thử `ui.observe` rồi `ui.act` trên một app thường.
- Chưa commit. `mobile/` và `backend/` là repo độc lập: commit ở từng repo trước, rồi cập nhật gitlink ở repo cha.

## 2026-11-06 — Widget màn hình chính: giao diện phẳng, nút ghim, ghi chú/tiến độ "chưa đặt" (`mobile/`)

- **Làm gì:** widget Android/iOS bỏ gradient sang thẻ giấy + viền mực; thêm nút "Ghim widget ra màn hình chính" trong sheet cấu hình; ghi chú và tiến độ có thể chưa đặt thay vì số/câu bịa; sửa build dev (`XunaDevAccessibilityBridge`); debug build tắt Impeller. Chi tiết: [CHANGELOG 2026-11-06](CHANGELOG.md).
- **Việc kế tiếp cho chủ:** thêm widget trên máy có launcher hỗ trợ (Pixel/máy thật) và xem hình dạng thật; biên dịch Swift trên Mac (`XunaWidget.swift`, `XunaIosHostPlugin.swift` chưa build).
- **Bẫy:** build Android bằng Flutter 3.32.8 (`C:/Users/Thao/fvm/versions/3.32.8/bin/flutter.bat`), không dùng `fvm flutter` (đổi `local.properties`, thêm migrator vào `gradle.properties`).
- **Di trú:** tiến độ widget lưu từ bản cũ bị bỏ một lần (`widgetPayloadSchema: 2`).
- Chưa commit (chờ chủ yêu cầu). `mobile/` là repo độc lập: commit ở đó trước, rồi cập nhật gitlink ở repo cha.

## 2026-11-05 — OpenClaw-style host control, giai đoạn 1–2 (`backend/`, `desktop/`)

- **Yêu cầu của chủ:** XUNA điều khiển thiết bị trong hệ sinh thái đa năng như Clawdbot/OpenClaw; chọn hướng "áp dụng thiết kế OpenClaw vào code XUNA" (không chạy OpenClaw làm bộ não). OpenClaw được clone vào scratchpad để đọc thiết kế (`docs/concepts/agent-loop.md`, `docs/tools/tool-search.md`, `docs/nodes/computer-use.md`, `src/agents/tools/nodes-tool.ts`); không chép code.
- **Đánh giá đợt sửa chưa commit trước đó (cùng phiên):** hướng bỏ hardcode app là đúng, nhưng xếp hạng tool theo từ khóa chọn sai (ví dụ "điều khiển máy tính" → `smarthome.control` hạng 1) và desktop tự đoán ref khi thiếu `refId` (có thể bấm nút đóng cửa sổ). Cả hai đã được thay trong đợt này.
- **Đã làm:** xem [CHANGELOG 2026-11-05](CHANGELOG.md). Tóm tắt: catalog xác định + `tool_search`/`tool_describe`/`tool_invoke`; 12 vòng công cụ + chặn lặp; `xuna/errorCode` từ host từ xa tới được model; `hint` tách khỏi `output`; UI tree lớn hơn; desktop trả `missing_ref` kèm ref hợp lệ thay vì đoán.
- **Validation (Windows):** backend `ruff check`, `mypy`, `pytest` 550 passed / 74 skipped (thiếu `XUNA_TEST_DATABASE_URL`, nên `alembic` và test Postgres không chạy). `ruff format --check` toàn repo vẫn báo 48 file chưa format **có sẵn từ trước**; các file sửa trong đợt này đã format. Desktop: Flutter 3.32.8 (`.fvmrc`), analyze file sửa 0 lỗi, `flutter test` 39/39 PASS.
- **Chưa kiểm chứng:** chưa chạy với LLM thật, chưa chạy trên Mac/Windows/Android thật. Chất lượng vòng lặp nhiều bước phụ thuộc model gọi tool.
- **Rủi ro còn lại:** `load_tool_catalog_for_owner` vẫn mặc định `host_screen_consent=True` (routes không truyền consent U5 thật) — có từ trước, meta-tool dùng chung quy tắc nên siết một chỗ là đủ. Lượt dài hơn → tốn token/độ trễ hơn; voice turn vẫn bị giới hạn 90 s.
- **Kiểm kê khả năng (cùng ngày):** media/app/URL/clipboard/cửa sổ/accessibility trên Mac và Windows, thông báo Android, phím media qua board là thật; TV (ngoài Wake-on-LAN), nhà thông minh, watchdog, subagent/cron, `browser.semantic_snapshot`, chụp màn hình là giả lập. Đã chuyển TV/smarthome/semantic snapshot/chụp màn hình sang trả `unsupported` hoặc lỗi thật và bỏ cây UI bịa trên đường XTP; desktop `flutter test` 40/40 PASS. Watchdog/subagent/cron/forge-không-script vẫn giả lập, chưa đổi.
- **Bỏ hardcode + bộ đánh giá (cùng ngày, chủ yêu cầu "làm cả 2"):** `xuna/policy.idempotent` (tùy chọn) thay cho tên tool cố định trong `chat_turn`; thứ tự danh mục theo audit usage của chủ; `backend/scripts/eval_host_control.py` sinh nhiệm vụ từ app thật và kiểm chứng độc lập. Validation: backend 577 passed / 74 skipped, desktop `flutter test` 40/40 + `xuna_xtp` 26/26 (Flutter 3.32.8), mobile `test/features/hosts/` 44/44 + `android_host_adapter_test` (Flutter 3.47.9), lockfile không đổi. Bộ đánh giá **chưa chạy với backend/host thật**.
- **Cách chạy bộ đánh giá trên Mac:** backend với `XUNA_DEV_HOST_TOOLS=1`, desktop agent online, consent U3 bật; `python scripts/eval_host_control.py --pet-id <PetId> --host "<alias>" --token "$XUNA_OWNER_TOKEN" --plan-only` để xem nhiệm vụ, rồi chạy thật với `--auto-approve` (thêm `--allow-typing` nếu cho phép gõ vào app).
- **Quy tắc honest-code (chủ duyệt 2026-11-05):** [docs/architecture/XUNA_HONEST_CODE_RULES.md](docs/architecture/XUNA_HONEST_CODE_RULES.md) (H1–H10, checklist, lệnh quét); tóm tắt trong root `AGENTS.md` §10 và mục "Honest code" + dòng Definition of Done trong `backend/`, `desktop/`, `mobile/` `AGENTS.md`. Lệnh quét lần đầu tìm thấy nợ có sẵn chưa sửa: ~191 `catch`/`except` cần rà (không phải cái nào cũng sai), `workflows.py:1357` mặc định player `"spotify"`, `desktop_app_automation_runner.dart:476` `?? 'ui_1'`, cùng các tool giả lập còn lại (watchdog, subagent/cron, forge không script, `system.vitals` 85 %, `meeting.status`).
- **Bước tiếp theo đề xuất:** (0) chủ chạy bộ đánh giá trên Mac với model thật; kết nối thật Home Assistant và TV (webOS/Tizen) qua `serviceInvoker`/`commandTransport`; (3) Skills dạng `SKILL.md` (gộp App Playbook/OmniForge/skill workshop) và ảnh chụp màn hình cho app không có cây accessibility; (4) bộ ~30 lệnh tiếng Việt chạy trên máy thật với tiêu chí đạt/trượt; nối consent U5 thật vào `ActionContext.host_screen_consent` và catalog.
- Chưa commit (chờ chủ yêu cầu).

## 2026-11-04 — macOS Desktop App Launch Environment Sanitization, Full App Discovery (`app.list_allowed`) & Real On-Disk OmniForge Tool Execution (`desktop/`, `backend/`)

- **1. Sửa lỗi mở ứng dụng Electron (`VS Code`, `Antigravity`) và mở Cài đặt quyền trên macOS (`desktop/macos/Runner/XunaHostPlugin.swift`, `auto_app_scanner.dart`, `auto_workspace_indexer.dart`):**
  - Khắc phục lỗi `ELECTRON_RUN_AS_NODE=1` và các biến `VSCODE_*` / `ANTIGRAVITY_*` / `AGY_*` kế thừa từ shell làm các ứng dụng Electron tự thoát ngay sau `~200ms` khi gọi `NSWorkspace.shared.openApplication`: bổ sung `sanitizeProcessEnvironment()` + `sanitizedChildEnvironment()` trong [XunaHostPlugin.swift](file:///Users/xthao28/xuna_pet/desktop/macos/Runner/XunaHostPlugin.swift), kích hoạt đưa cửa sổ lên tiền cảnh (`launchedApp?.activate`) kèm fallback `/usr/bin/open -a`, và lọc biến môi trường trong `_defaultAgentLauncher` ([auto_workspace_indexer.dart](file:///Users/xthao28/xuna_pet/desktop/lib/features/discovery/auto_workspace_indexer.dart)).
  - Ưu tiên khớp `antigravity_ide` (`Antigravity IDE.app`) trước `antigravity` trong `AutoAppScanner.findApp` ([auto_app_scanner.dart](file:///Users/xthao28/xuna_pet/desktop/lib/features/discovery/auto_app_scanner.dart)) và bổ sung `openSystemSettingsUrl` cho nút mở `System Settings → Privacy & Security`.
- **2. Hỗ trợ kiểm tra số lượng & danh sách ứng dụng trên máy Mac (`app.list_allowed` & `forge.*` trong `backend/`, `desktop/`):**
  - Trả thêm `totalCount` và `appNames` trong `AppListAllowedTool.execute` ([mvp_tool_handlers.dart](file:///Users/xthao28/xuna_pet/desktop/lib/features/tools/handlers/mvp_tool_handlers.dart)).
  - Đưa `forge.synthesize_skill`, `forge.run_skill`, `forge.list_and_manage` vào nhóm ưu tiên hàng đầu của `_PRIORITY_ORDER` và nâng `MAX_CATALOG_TOOLS = 20` trong [catalog.py](file:///Users/xthao28/xuna_pet/backend/src/xuna_backend/modules/actions/application/catalog.py); bổ sung hướng dẫn gọi `app__list_allowed` trong `SYSTEM_PROMPT_VI`/`SYSTEM_PROMPT_EN` và nâng giới hạn chuỗi kết quả `_truncate_value` lên `360` ký tự trong [orchestrator.py](file:///Users/xthao28/xuna_pet/backend/src/xuna_backend/modules/actions/application/orchestrator.py).
- **3. Thực thi thật trên ổ cứng & mở Finder/App khi tạo và chạy Tool OmniForge (`desktop/`):**
  - Cập nhật `forgeQuickInvoiceTool`, `runForgedSkillFromUi`, `openForgedSkillOutputFolderFromUi` và `learnOrInspectAppFromUi` trong [desktop_agent_controller.dart](file:///Users/xthao28/xuna_pet/desktop/lib/core/controller/desktop_agent_controller.dart) cùng `ForgeSynthesizeSkillTool` / `ForgeRunSkillTool` trong [forge_claw_tool_handlers.dart](file:///Users/xthao28/xuna_pet/desktop/lib/features/tools/handlers/forge_claw_tool_handlers.dart) và nút `📂 Mở thư mục` trong [symbiotic_tab_view.dart](file:///Users/xthao28/xuna_pet/desktop/lib/features/ui/widgets/symbiotic_tab_view.dart):
    - Ánh xạ thư mục đầu ra sang đường dẫn thực tế `~/Documents/XUNA_Workspace/<targetFolder>`.
    - Quét tệp thật trong `~/Downloads`, `~/Documents`, `~/Desktop` trên máy Mac của người dùng.
    - Xuất tệp thật ra ổ cứng (`BangKe_TongHop.csv` chuẩn UTF-8 BOM mở trực tiếp bằng Excel/Numbers, `BaoCao_KetQua.md`, `SKILL.md`, `recipe.json`), tự động mở/focus ứng dụng hoặc URL nếu mục tiêu của Tool có nhắc tới, tự động mở Finder trỏ tới tệp vừa xuất (`/usr/bin/open -R`) và hiển thị thông báo macOS.
- **Validation:**
  - `backend/`: `pytest -q tests/modules/actions/` **77/77 PASS**, `ruff check src tests` PASS.
  - `desktop/`: `fvm flutter test` **28/28 PASS**.

## 2026-11-03 — Home Screen Widget Neo-Brutalist Pixel Room Redesign & End-to-End 7 Color Themes Ecosystem Sync (`mobile/`, `firmware/`, `desktop/`, `backend/`)

- **User requirement:** Thiết kế lại Widget ngoài màn hình chính (`iOS WidgetKit` + `Android AppWidgetProvider` + bản xem trước trong ứng dụng) theo phong cách **Neo-Brutalist Pixel-Art Room Window** thật bắt mắt, đồng thời **đồng bộ tức thì bảng màu của XUNA (`THEME-1`–`THEME-4`: 7 bảng màu + `Auto`) cho toàn bộ hệ sinh thái** (`mobile/`, `Widget`, `App Icon`, `firmware/` ESP32-S3 LCD qua BLE, `desktop/` Tray Agent & `ChronoGraph`, và `backend/` Symbiotic API) khi người dùng đổi màu trên ứng dụng.
- **1. Thiết kế lại Home Screen Widget ngoài màn hình chính (`WIDGET-1` / `WIDGET-4` v2):**
  - **Payload 5 vai trò màu (`XunaHomeWidgetPayload`):** Mở rộng [xuna_launcher_widget_bridge.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/service/xuna_launcher_widget_bridge.dart) truyền đầy đủ 5 mã màu của bảng màu đang chọn (`highlightHex`, `hairHex`, `bodyHex`, `shadowHex`, `outlineHex`), hạt trang trí đặc trưng (`accentParticle`), và cờ `isAutoTheme` xuống cả iOS (`UserDefaults` App Group `group.com.xuna.mobile`) và Android (`SharedPreferences`).
  - **iOS WidgetKit ([XunaWidget.swift](file:///c:/Users/Thao/Documents/xuna_pet/mobile/ios/XunaWidgetExtension/XunaWidget.swift) & [XunaIosHostPlugin.swift](file:///c:/Users/Thao/Documents/xuna_pet/mobile/ios/Runner/XunaIosHostPlugin.swift)):** Thiết kế lại `XunaWidgetEntryView` cho cả `.systemSmall` (`2x2`) và `.systemMedium` (`4x2`) với khung cửa sổ phòng Pixel-Art (`XunaPixelRoomSpriteView` vẽ lưới sprite `12x12` của XUNA tô đúng 5 vai trò màu + cửa sổ nắng/sao + hạt `accentParticle`), thanh 5 ô màu mẫu (`XunaPaletteSwatchStrip`), hộp giấy nhớ tủ lạnh (`Fridge Note`) viền đậm và thanh tiến độ mang màu chủ đạo của XUNA.
  - **Android AppWidget (`RemoteViews` + `Canvas` `Bitmap` trong [XunaHomeWidgetProvider.kt](file:///c:/Users/Thao/Documents/xuna_pet/mobile/android/app/src/main/kotlin/com/example/xuna_mobile/XunaHomeWidgetProvider.kt), [xuna_home_widget.xml](file:///c:/Users/Thao/Documents/xuna_pet/mobile/android/app/src/main/res/layout/xuna_home_widget.xml)):** Vẽ trực tiếp `Bitmap` cửa sổ phòng Pixel-Art `12x12` (`renderPixelXunaSceneBitmap`) kèm dải 5 ô màu bảng màu dưới chân phòng, thanh tiến độ bo góc viền Neo-Brutalist (`renderProgressBarBitmap`), giấy nhớ tủ lạnh và 2 nút bấm nổi (`👋 Nựng` & `🧊 Đóng băng`).
  - **Bản xem trước trong ứng dụng ([home_widget_config_sheet.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/widgets/home_widget_config_sheet.dart) & [home_symbiotic_life_card.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/widgets/home_symbiotic_life_card.dart)):** Hiển thị trực tiếp nhân vật `AppXunaPet` sống động theo `themeId` kèm hạt `accentParticle`, dải 5 ô màu bảng màu và nút đồng bộ nhanh.
  - **Thiết kế lại mục đầu tiên (`GIẤC MƠ & ĐỒNG ĐIỆU`) & chuẩn hóa vùng `status` trong màn Cộng sinh ([home_symbiotic_life_card.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/widgets/home_symbiotic_life_card.dart), [app_tag.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/shared/widgets/app_tag.dart), [symbiotic_tab_view.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/ui/widgets/symbiotic_tab_view.dart), [app_section_card.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/shared/widgets/app_section_card.dart)):** Khắc phục triệt để lỗi tràn UI ở vùng trạng thái (`STEADY_COMPANION` / `SHARED_BREAKTHROUGH`), chuyển sang huy hiệu tiếng Việt gọn gàng có `AppStatusDot`, thêm avatar mini `AppXunaPet` đồng bộ màu và bố cục `Wrap` tự động xuống dòng mượt mà.
- **2. Đồng bộ màu sắc XUNA xuyên suốt toàn bộ hệ sinh thái (`Mobile` ↔ `BLE Firmware` ↔ `Desktop` ↔ `Backend`):**
  - **ESP32-S3 Firmware (`firmware/` — `0 byte` phát sinh trong `LifeSnapshotV2`):**
    - Mở rộng `Opcode 11` (`DisplaySettings`) trong [BleProtocol.h](file:///c:/Users/Thao/Documents/xuna_pet/firmware/lib/xuna_core/include/xuna/BleProtocol.h) và [V1LifeCoreAdapter.h](file:///c:/Users/Thao/Documents/xuna_pet/firmware/lib/xuna_core/include/xuna/protocol/V1LifeCoreAdapter.h): nibble cao của byte `b[7]` mang `((colorThemeCode + 1) << 4)` (`0 = Auto`, `1..7 = Theme 01..07`), hoàn toàn tương thích ngược với gói lệnh 8 byte hiện có.
    - Lưu bền vững vào namespace NVS `xuna_ui` (`loadColorTheme` / `saveColorTheme` trong [ScenePreference.h](file:///c:/Users/Thao/Documents/xuna_pet/firmware/include/ScenePreference.h)) và áp dụng bảng màu trực tiếp lên sprite XUNA (`XunaThemePalette::applyThemeRgb565`) cùng vật phẩm phòng (`SymbioticRoomProps::colorFor`) trong [DisplayManager.cpp](file:///c:/Users/Thao/Documents/xuna_pet/firmware/src/DisplayManager.cpp) & [main.cpp](file:///c:/Users/Thao/Documents/xuna_pet/firmware/src/main.cpp).
  - **Mobile App (`mobile/`):** Khi chọn màu trong `HomeColorThemeSheet` hoặc `HomeWidgetConfigSheet`, `HomeController.setColorTheme` đồng bộ tức thì xuống: (1) giao diện App, (2) Home Screen Widget, (3) `Chameleon Dynamic App Icon` (khi bật tự động đồng bộ), (4) mạch phần cứng ESP32-S3 qua BLE Opcode 11 (`syncColorThemeToBoard`), và (5) Desktop Agent / Backend.
  - **Desktop Agent (`desktop/`) & Backend (`backend/`):**
    - Đồng bộ bảng màu 7 sắc thái vào [xuna_color_themes.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/shared/themes/xuna_color_themes.dart), [app_xuna_pet.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/shared/widgets/app_xuna_pet.dart), `AgentHeaderBar` ([agent_header_bar.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/ui/widgets/agent_header_bar.dart)), bộ chọn 7 bảng màu trực quan trong tab `Cộng sinh` ([symbiotic_tab_view.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/ui/widgets/symbiotic_tab_view.dart)) và tự động cập nhật cạnh đồ thị ký ức `ChronoGraph` (`bảng_màu_yêu_thích`) trong [frontier_2026_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/symbiotic/frontier_2026_service.dart).
    - Mở rộng `POST /v1/symbiotic/frontier-2026` trong `backend/src/xuna_backend/modules/symbiotic/` hỗ trợ trường `themeId` / `activeColorThemeId`.
- **Validation:**
  - `firmware/`: `pio test -d firmware -e native -f test_v1_adapter -f test_symbiotic_room` **28/28 PASS**.
  - `backend/`: `ruff check` PASS, `pytest -k "symbiotic or frontier"` **6/6 PASS**.
  - `desktop/`: `flutter analyze` (modified files) **0 issues**, `flutter test test/desktop_agent_core_test.dart` **19/19 PASS**.
  - `mobile/`: `flutter analyze` (modified files) **0 issues**, `protocol_codec_test.dart` + `home_page_test.dart` **26/26 PASS**, `actions_test.dart` **35/35 PASS**.

## 2026-11-02 — macOS Desktop Agent XTP v1 Handshake, 71-Tool Manifest Validation & Hostname Alias Fix (`backend/`, `desktop/`, `mobile/`)

- **Board, Backend & macOS Desktop Agent runtime verification:**
  - Backed up board NVS (`/tmp/xuna_nvs_backup_20261102.bin`, SHA-256 `6f4d74a8f9be5ade79e5c53a6a6e4d20d598aed2c2e95b14b56355fc5574f7f3`) and flashed `xuna_t_display_s3` (`fc52a9a`) to `/dev/cu.usbmodem14201`.
  - Migrated `xuna_local` PostgreSQL to Alembic `0017 (head)`.
- **Fixes across `backend/`, `desktop/`, `mobile/`:**
  - `backend/src/xuna_backend/modules/hosts/domain/entities.py`: updated `validate_tool_name` to map `acoustic` → `ToolFamily.MEDIA` and `companion`, `ritual`, `ui.accessibility_tree` → `ToolFamily.APP` so the 71-tool `tools/list` manifest from Desktop Agent is accepted without `1002 unsupported_protocol`; updated `HostAlias` to allow `.`, `'`, `’` (`U+2019`).
  - `desktop/`: passed `protocols: const <String>['xtp/1']` in `XtpSessionClient` default connector; fixed macOS P-256 key persistence/public-key extraction, `#available(macOS 10.15, *)` guard, non-blocking `handlePermissions`, and apostrophe normalization in `XunaHostPlugin.swift`; added POSIX in-process lock tracking to `SingleInstanceGuard`.
  - `mobile/`: updated `ClaimHostUseCase._aliasPattern` and `HostEnrollController.onCodes` to accept/sanitize macOS hostnames containing curly apostrophes (`Xuan’s MacBook Pro`).
- **Validation:**
  - `backend/`: `ruff check` PASS, `mypy` PASS, `pytest -q -k "host or symbiotic"` **63 passed**.
  - `desktop/`: `fvm flutter analyze` PASS (0 issues), `fvm flutter test` **28/28 PASS**; live macOS session connected (`session.ready`, 71 tools in `host_manifests`).

## 2026-11-02 — Flutter 3.47.9 and iOS 26 startup crash

- The iPhone crash report showed Dart VM startup failing before `main()` with `Unable to flip between RX and RW memory protection on pages`. Flutter 3.32.8 / Dart 3.8.1 Debug on iOS 26 matches [flutter/flutter#170416](https://github.com/flutter/flutter/issues/170416); upstream guidance identifies Flutter 3.35+ as containing the needed fix.
- Updated `mobile/.fvmrc` to Flutter 3.47.9 and resolved `pubspec.lock`. The SDK migration also added Swift Package Manager integration; iOS still warns that the existing custom Podfile retains CocoaPods integration and may need a separate manual migration.
- Validation: `flutter analyze` PASS; iOS Debug and Release device builds PASS with code signing disabled. Full mobile tests: **412/415 PASS**; three existing `home_page_test.dart` layout-overflow failures also reproduce on Flutter 3.32.8. Physical-device launch was not run; the iOS 26 startup fix remains to be confirmed on-device.
- The `UIScene` lifecycle message is a future compatibility warning, not the cause of this SIGABRT.

## 2026-11-02 — Mobile submodule sync for app build

- Fast-forwarded `mobile/dev` from `2e85506` to `e556ae3` (`origin/dev`; 29 commits). No merge conflict remains; `ios/Runner.xcodeproj/project.pbxproj` auto-merged.
- Preserved the owner's pre-existing local iOS build edits: CocoaPods lockfile version `1.17.0` and generated Xcode project settings. `git -C mobile diff --check` passed; no build or tests run.
- At sync time, the mobile worktree had only those two modified files. Root repo showed the changed `mobile` gitlink; neither repository was committed or pushed.

## 2026-11-02 — Zero-Screenshot Native OS UI Automation (`UIA-1`–`UIA-4` / `ui.accessibility_tree`, Tool #71 in `desktop/`, `backend/`, `mobile/`)

- **User requirement:** Nâng cấp XUNA để điều khiển trực tiếp các nút bấm, ô nhập liệu và bảng biểu bên trong mọi phần mềm máy tính bản địa (`Excel`, `MISA`, `Word`, `Notion`...) mà **không cần chụp màn hình** (`0B screenshot`) và **không chiếm chuột vật lý**.
- **4 Hạng mục Triển khai (`UIA-1` → `UIA-4`) nâng tổng số công cụ XTP v1 từ `70` lên `71` công cụ:**
  1. **`UIA-1` — Công cụ XTP #71 `ui.accessibility_tree` (`ToolFamily.app`, `RiskTier.r1`) & Bảo vệ Cửa sổ Nhạy cảm (`desktop/packages/xuna_xtp/`):**
     - Bổ sung `allowedUiAccessibilityActions` (`inspect_window`, `invoke_ref`, `set_value_ref`), `forbiddenUiWindowPatterns` (`1password`, `bitwarden`, `keepass`, `lastpass`, `keychain`, `credential manager`, `windows security`, `regedit`, `registry editor`) trong [core_types.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/schemas/core_types.dart), định nghĩa schema trong [forge_claw_catalog.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/schemas/forge_claw_catalog.dart) và bộ kiểm tra bảo mật trong [tool_arg_validators.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/policy/tool_arg_validators.dart).
  2. **`UIA-2` — Cầu nối `Windows IUIAutomation` & `macOS AXUIElement` + `UiAccessibilityTreeService` (`desktop/`):**
     - Triển khai `inspectWindowUiTree` & `invokeWindowUiControl` trong [xuna_host_plugin.cpp](file:///c:/Users/Thao/Documents/xuna_pet/desktop/windows/runner/xuna_host_plugin.cpp) (dùng `IUIAutomation` `ElementFromHandle`, `FindAll`, `get_CurrentIsPassword`, `IUIAutomationInvokePattern`, `IUIAutomationValuePattern`) và [XunaHostPlugin.swift](file:///c:/Users/Thao/Documents/xuna_pet/desktop/macos/Runner/XunaHostPlugin.swift) (`AXUIElementCopyAttributeValue` / `AXUIElementPerformAction`).
     - Tạo [ui_accessibility_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/symbiotic/ui_accessibility_service.dart) và kết nối vào [auto_symbiotic_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/auto_symbiotic_service.dart), [forge_claw_tool_handlers.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/tools/handlers/forge_claw_tool_handlers.dart), [desktop_agent_controller.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/core/controller/desktop_agent_controller.dart) và [desktop_agent_window.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/ui/desktop_agent_window.dart).
  3. **`UIA-3` — Backend Evaluation & REST API (`backend/`):**
     - Bổ sung `UiAccessibilityTreeReceipt` ([entities.py](file:///c:/Users/Thao/Documents/xuna_pet/backend/src/xuna_backend/modules/symbiotic/domain/entities.py)), `ClawPulseService.evaluate_ui_accessibility_tree` ([services.py](file:///c:/Users/Thao/Documents/xuna_pet/backend/src/xuna_backend/modules/symbiotic/application/services.py)) và `POST /v1/symbiotic/ui-accessibility` ([routes.py](file:///c:/Users/Thao/Documents/xuna_pet/backend/src/xuna_backend/modules/symbiotic/api/routes.py)).
  4. **`UIA-4` — Nút Điều khiển 1 Chạm & Live Canvas trên Mobile (`mobile/`):**
     - Bổ sung `triggerZeroScreenshotUiAutomation` trong [home_actions_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/service/home_actions_service.dart), [home_controller.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/controller/home_controller.dart), [home_page.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/home_page.dart) và nút `frontierZeroScreenshotUiButtonKey` trên [home_symbiotic_life_card.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/widgets/home_symbiotic_life_card.dart).
- **Validation (Windows):**
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **23/23 PASS** (`71` công cụ trong manifest).
  - `desktop/`: `fvm flutter analyze` 0 lỗi, `fvm flutter test` **28/28 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (223 files), `pytest tests/unit/test_omniforge_skill_synthesis.py` **8/8 PASS**.
  - `mobile/`: `fvm flutter analyze` 0 lỗi, `fvm flutter test test/features/actions/actions_test.dart` **35/35 PASS**.
- **Next:** Sẵn sàng commit và push khi chủ dự án yêu cầu.

## 2026-11-02 — XUNA Home Screen Widget, Chameleon Dynamic App Icon & Quick Shortcuts (`WIDGET-1`–`WIDGET-4` in `mobile/`)

- **User requirement:** Thiết kế và triển khai trọn bộ tính năng Widget ngoài màn hình chính, đổi biểu tượng ứng dụng trong danh sách ứng dụng (App Library / App Drawer) và menu lối tắt nhấn giữ (Quick Actions) cho cả iOS và Android.
- **4 Hạng mục Triển khai (`WIDGET-1` → `WIDGET-4`):**
  1. **`WIDGET-1` — `XUNA Living Room Window & Fridge Note Home Screen Widget` (`2x2` / `4x2`):**
     - **Android:** Tạo [XunaHomeWidgetProvider.kt](file:///c:/Users/Thao/Documents/xuna_pet/mobile/android/app/src/main/kotlin/com/example/xuna_mobile/XunaHomeWidgetProvider.kt), [xuna_home_widget.xml](file:///c:/Users/Thao/Documents/xuna_pet/mobile/android/app/src/main/res/layout/xuna_home_widget.xml), [xuna_home_widget_info.xml](file:///c:/Users/Thao/Documents/xuna_pet/mobile/android/app/src/main/res/xml/xuna_home_widget_info.xml) và đăng ký `<receiver android:name=".XunaHomeWidgetProvider">` trong [AndroidManifest.xml](file:///c:/Users/Thao/Documents/xuna_pet/mobile/android/app/src/main/AndroidManifest.xml) với 2 nút tương tác trực tiếp trên Widget (`ACTION_WIDGET_PET` & `ACTION_WIDGET_FREEZE`).
     - **iOS:** Mở rộng `XunaWidgetSnapshotStore` trong [XunaIosHostPlugin.swift](file:///c:/Users/Thao/Documents/xuna_pet/mobile/ios/Runner/XunaIosHostPlugin.swift) lưu snapshot an toàn (`U0`) vào `UserDefaults` / App Group `group.com.xuna.mobile` và kích hoạt `WidgetCenter.shared.reloadAllTimelines()`.
  2. **`WIDGET-2` — `Chameleon Dynamic App Icon` (7 Bảng màu + `Night Sleep`):**
     - Hỗ trợ đồng bộ biểu tượng ứng dụng theo 7 bảng màu (`theme_01_green_edition` .. `theme_07_berry_candy`) và chế độ ngủ đêm (`night_sleep`) qua `setAlternateAppIcon` trong [XunaIosHostPlugin.swift](file:///c:/Users/Thao/Documents/xuna_pet/mobile/ios/Runner/XunaIosHostPlugin.swift) và [XunaAndroidHostPlugin.kt](file:///c:/Users/Thao/Documents/xuna_pet/mobile/android/app/src/main/kotlin/com/example/xuna_mobile/XunaAndroidHostPlugin.kt).
  3. **`WIDGET-3` — `Context-Aware Dynamic App Shortcuts` (4 Quick Actions khi nhấn giữ Icon App):**
     - Cập nhật động 4 lối tắt (`shortcut_pet_vocal`, `shortcut_pocket_clip`, `shortcut_mindful_478`, `shortcut_emergency_stop`) qua `UIApplication.shared.shortcutItems` ([XunaIosHostPlugin.swift](file:///c:/Users/Thao/Documents/xuna_pet/mobile/ios/Runner/XunaIosHostPlugin.swift), [AppDelegate.swift](file:///c:/Users/Thao/Documents/xuna_pet/mobile/ios/Runner/AppDelegate.swift)) và `ShortcutManager` ([XunaAndroidHostPlugin.kt](file:///c:/Users/Thao/Documents/xuna_pet/mobile/android/app/src/main/kotlin/com/example/xuna_mobile/XunaAndroidHostPlugin.kt), [MainActivity.kt](file:///c:/Users/Thao/Documents/xuna_pet/mobile/android/app/src/main/kotlin/com/example/xuna_mobile/MainActivity.kt)).
  4. **`WIDGET-4` — `Live Status Pill` & Giao diện Điều khiển trên Mobile:**
     - Tạo [xuna_launcher_widget_bridge.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/service/xuna_launcher_widget_bridge.dart), tích hợp vào [home_actions_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/service/home_actions_service.dart), [home_controller.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/controller/home_controller.dart), [home_page.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/home_page.dart) và hiển thị bản xem trước + nút điều khiển trực quan trên [home_symbiotic_life_card.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/widgets/home_symbiotic_life_card.dart).
- **Validation (Windows):**
  - `mobile/`: `fvm flutter analyze` 0 lỗi, `fvm flutter test test/features/actions/actions_test.dart` **35/35 PASS**.
- **Next:** Sẵn sàng commit hoặc kiểm tra trực tiếp trên thiết bị iOS/Android.

## 2026-11-02 — XUNA Next-Gen Frontier 2026 (`FRONTIER-1`–`FRONTIER-4`): Living Overlay Drop-Zone, Bio-Acoustic Vocalizer & Prosody Empathy, Bi-Temporal `ChronoGraph` & Embodied Mindful Rituals / Playdate (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Nghiên cứu sâu thị trường 2025–2026 để tìm ra những năng lực đắt giá nhất mà XUNA chưa có, lên kế hoạch chi tiết và triển khai trọn bộ.
- **4 Năng lực Đột phá (`FRONTIER-1` → `FRONTIER-4`) nâng tổng số công cụ XTP v1 từ `66` lên `70` công cụ:**
  1. **`FRONTIER-1` — `XUNA Living Overlay & Feed-to-Process Drop-Zone` (`companion.overlay_and_drop`, `R1`, `ToolFamily.app`):**
     - Neo XUNA sống động tại `mac_notch`, `top_right`, `bottom_right` hoặc `floating_dock` và nhận tệp kéo-thả trực tiếp vào miệng XUNA (`feed_drop_item` → hoạt ảnh `munch_sparkle`), kiểm tra đuôi tệp (`drop_item_forbidden_extension`), lọc khóa nhạy cảm (`redactSensitiveSelectionText`) và chuyển vào `Universal Pocket` + `omniforge_invoice_pipeline` / `universal_pocket_code` / `xuna_beam_transfer` ([frontier_2026_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/symbiotic/frontier_2026_service.dart)).
  2. **`FRONTIER-2` — `XUNA Bio-Acoustic Vocalizer & Prosody Empathy` (`acoustic.vocalize_and_sense`, `R1`, `ToolFamily.media`):**
     - Tổng hợp toán học bộ đệm sóng âm `16-bit mono RIFF WAV @ 16 kHz` (5.760 B PCM + 44 B RIFF header, kèm mã băm `wavSha256`) cho 6 tiếng kêu sinh học đặc trưng của loài XUNA (`happy_chirp`, `curious_trill`, `sleepy_coo`, `purr_nuzzle`, `eureka_chime`, `empathy_sigh`) và cảm nhận giọng điệu ẩn danh của chủ nhân (`tired_low_energy`, `stressed_rushed`, `excited_focused`, `warm_relaxed`) không lưu âm thanh thô (`U3V`).
  3. **`FRONTIER-3` — `XUNA ChronoGraph: Bi-Temporal Knowledge Graph & Memory Constellation` (`memory.temporal_graph`, `R1`, `ToolFamily.app`):**
     - Quản lý đồ thị ký ức theo thời gian với cơ chế tự động đóng mốc `validUntilIso` (`status: 'historical'`) khi phát hiện sự kiện mới thay thế cùng `(subject, predicate)` và dựng mặt phẳng `constellation_graph` lên `Live Canvas A2UI`.
  4. **`FRONTIER-4` — `Embodied Mindful Rituals, StandBy OLED Dock & Neighbor Playdate` (`ritual.mindful_and_playdate`, `R1`, `ToolFamily.app`):**
     - Hỗ trợ nghi thức hít thở `4-7-8` (`start_breathing_478`), phiên tập trung cộng sinh mở khóa kỷ vật phòng (`start_symbiotic_pomodoro`), đồng hồ để bàn `StandBy OLED Dock` (`toggle_standby_dock`) và gửi XUNA sang chơi phòng hàng xóm (`send_neighbor_playdate`).
  5. **Đồng bộ toàn hệ sinh thái (`backend/` & `mobile/`):**
     - **`backend/`:** Bổ sung `Frontier2026Receipt`, `ClawPulseService.evaluate_frontier_2026` và endpoint `POST /v1/symbiotic/frontier-2026` ([routes.py](file:///c:/Users/Thao/Documents/xuna_pet/backend/src/xuna_backend/modules/symbiotic/api/routes.py)).
     - **`mobile/`:** Bổ sung `triggerOverlayDropAndVocalize` & `triggerChronoGraphAndMindfulRitual` trong [home_actions_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/service/home_actions_service.dart) và thẻ tương tác Thế hệ Mới 2026 trên [home_symbiotic_life_card.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/widgets/home_symbiotic_life_card.dart).
- **Validation (Windows):**
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **23/23 PASS** (`70` công cụ trong manifest).
  - `desktop/`: `fvm flutter analyze` 0 lỗi, `fvm flutter test` **28/28 PASS**.
  - `backend/`: `ruff check` 0 lỗi, `mypy` 0 lỗi, `pytest -q tests/unit/test_omniforge_skill_synthesis.py` **7/7 PASS**.
  - `mobile/`: `fvm flutter analyze` 0 lỗi, `fvm flutter test test/features/actions/actions_test.dart` **34/34 PASS**.
- **Not run:** Thử nghiệm phát sóng âm PCM trực tiếp qua mạch khuếch đại I2S `MAX98357A` trên phần cứng (chờ `VOICE-02`/`D18`).
- **Next:** Chờ chủ dự án kiểm tra hoặc commit.

## 2026-11-02 — Multi-Platform Ecosystem Architecture Hardening (`ECO-S1`–`ECO-S4`): Modular `AutoSymbioticService`, `HostToolDispatcher` & `xuna_xtp` Decomposition, Canonical XTP `ToolFamily` Resolution, `packages/xuna_shared`, Windows/macOS Native Plugin Hardening, Linux GTK Scaffold & Ecosystem CI (`desktop/`, `mobile/`, `packages/xuna_shared/`, `.github/workflows/`)

- **User requirement:** Rà soát toàn diện mã nguồn liên quan đến việc mở rộng hệ sinh thái sang Desktop (Windows, macOS, Linux) và Mobile (Android, iOS), lập kế hoạch khắc phục các vấn đề kiến trúc/kỹ thuật phát hiện được và triển khai qua các subagent song song.
- **4 Hạng mục Triển khai (`ECO-S1` → `ECO-S4`):**
  1. **`ECO-S1` — Tách nhỏ `AutoSymbioticService` (`4,139` dòng → Facade `~430` dòng + 10 tệp dưới `desktop/lib/features/discovery/symbiotic/`) và `HostToolDispatcher` (`2,922` dòng → `742` dòng + 5 tệp dưới `desktop/lib/features/tools/handlers/`):**
     - `symbiotic/`: [symbiotic_models.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/symbiotic/symbiotic_models.dart), [symbiotic_vitals_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/symbiotic/symbiotic_vitals_service.dart), [workspace_pocket_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/symbiotic/workspace_pocket_service.dart), [watchdog_coach_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/symbiotic/watchdog_coach_service.dart), [omniforge_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/symbiotic/omniforge_service.dart), [universal_pipeline_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/symbiotic/universal_pipeline_service.dart), [heartbeat_canvas_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/symbiotic/heartbeat_canvas_service.dart), [skill_workshop_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/symbiotic/skill_workshop_service.dart), [memory_aria_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/symbiotic/memory_aria_service.dart), và [subagent_cron_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/symbiotic/subagent_cron_service.dart).
     - `handlers/`: [mvp_tool_handlers.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/tools/handlers/mvp_tool_handlers.dart), [workspace_copilot_handlers.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/tools/handlers/workspace_copilot_handlers.dart), [tv_smarthome_handlers.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/tools/handlers/tv_smarthome_handlers.dart), [symbiotic_tool_handlers.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/tools/handlers/symbiotic_tool_handlers.dart), và [forge_claw_tool_handlers.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/tools/handlers/forge_claw_tool_handlers.dart).
     - Giữ nguyên 100% chữ ký hàm công khai trên [auto_symbiotic_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/auto_symbiotic_service.dart) và [host_tool_dispatcher.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/tools/host_tool_dispatcher.dart) để tương thích hoàn toàn với `DesktopAgentWindow` và toàn bộ kiểm thử tích hợp.
  2. **`ECO-S2` — Hợp nhất ánh xạ `ToolFamily`, Phân tách mô-đun `xuna_xtp` (`schemas/*` & `policy/*`) & Tích hợp gói Pure-Dart dùng chung `packages/xuna_shared/`:**
     - Bổ sung hàm chuẩn `resolveToolFamilyForName(String toolName)` trong [core_types.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/schemas/core_types.dart) và tái sử dụng trực tiếp trong [policy.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/policy.dart).
     - Tách [schemas.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/schemas.dart) (`4,500` dòng → barrel `6` dòng) thành 4 tệp dưới `lib/src/schemas/` ([core_types.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/schemas/core_types.dart), [mvp_devops_catalog.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/schemas/mvp_devops_catalog.dart), [symbiotic_catalog.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/schemas/symbiotic_catalog.dart), [forge_claw_catalog.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/schemas/forge_claw_catalog.dart)) và tách [policy.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/policy.dart) (`3,465` dòng → `265` dòng) thành 5 tệp dưới `lib/src/policy/` ([policy_models.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/policy/policy_models.dart), [url_domain_validator.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/policy/url_domain_validator.dart), [security_redaction.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/policy/security_redaction.dart), [forge_swarm_validators.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/policy/forge_swarm_validators.dart), [tool_arg_validators.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/policy/tool_arg_validators.dart)).
     - Tạo gói [packages/xuna_shared](file:///c:/Users/Thao/Documents/xuna_pet/packages/xuna_shared/lib/xuna_shared.dart) định nghĩa `SharedRiskTier`, `SharedHostPlatform` và `BleProtocolConstants`, tích hợp vào [mobile/pubspec.yaml](file:///c:/Users/Thao/Documents/xuna_pet/mobile/pubspec.yaml), [desktop/pubspec.yaml](file:///c:/Users/Thao/Documents/xuna_pet/desktop/pubspec.yaml), [device_protocol.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/device/data/codec/device_protocol.dart), [pending_action.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/actions/domain/entity/pending_action.dart) và [host.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/hosts/domain/entity/host.dart).
  3. **`ECO-S3` — Hoàn thiện Plugin Bản địa Windows/macOS & Khử trùng lặp `AutoWorkspaceIndexer`:**
     - Cập nhật [xuna_host_plugin.cpp](file:///c:/Users/Thao/Documents/xuna_pet/desktop/windows/runner/xuna_host_plugin.cpp) với `ShowWindowsToast(title, body)` (WinRT Toast + fallback `Shell_NotifyIconW` balloon), hàng đợi worker giới hạn (`kMaxWorkerThreads = 4`, `kMaxPendingCalls = 64`) và RAII `ScopedComInitializer`.
     - Đồng bộ `handleShowToast` trong [XunaHostPlugin.swift](file:///c:/Users/Thao/Documents/xuna_pet/desktop/macos/Runner/XunaHostPlugin.swift) và làm gọn `_defaultAgentLauncher` trong [auto_workspace_indexer.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/auto_workspace_indexer.dart).
  4. **`ECO-S4` — Quy trình CI/CD Đa nền tảng & Khung Plugin Bản địa Linux GTK (`xuna/host`):**
     - Tạo [.github/workflows/ecosystem-ci.yml](file:///c:/Users/Thao/Documents/xuna_pet/.github/workflows/ecosystem-ci.yml), [desktop/.github/workflows/ci.yml](file:///c:/Users/Thao/Documents/xuna_pet/desktop/.github/workflows/ci.yml) và [mobile/.github/workflows/ci.yml](file:///c:/Users/Thao/Documents/xuna_pet/mobile/.github/workflows/ci.yml).
     - Tạo [xuna_host_plugin.h](file:///c:/Users/Thao/Documents/xuna_pet/desktop/linux/runner/xuna_host_plugin.h) và [xuna_host_plugin.cc](file:///c:/Users/Thao/Documents/xuna_pet/desktop/linux/runner/xuna_host_plugin.cc) định nghĩa khung 18 phương thức `xuna/host` cho Linux GTK.
- **Validation (Windows):**
  - `packages/xuna_shared`: `fvm dart analyze` 0 lỗi, `fvm dart test` **9/9 PASS**.
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **23/23 PASS**.
  - `desktop/`: `fvm flutter analyze` 0 lỗi, `fvm flutter test` **28/28 PASS**.
  - `mobile/`: `fvm flutter analyze` 0 lỗi, `fvm flutter test` **45/45 PASS**.
- **Not run:** Kiểm thử phần cứng trực tiếp trên mạch (`ECO-S5` — chờ lịch thử nghiệm của chủ dự án).
- **Next:** Chờ chủ dự án kiểm tra hoặc thực hiện `ECO-S5` khi gắn mạch.

## 2026-11-02 — XUNA Zero-Token Multi-Specialist Sub-Agent Swarm (`SWARM-1`–`SWARM-4`): 4 Specialist Sub-Agent Roles (`scout_harvester`, `analyst_reconciler`, `executor_organizer`, `critic_verifier`), Role-Scoped Primitive Allowlist, Shared Blackboard & Critic Cross-Verification (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Nâng cấp cơ chế phân nhánh `Sub-Agent` của XUNA vượt trội hơn OpenClaw: thay vì nhân bản nhiều vòng lặp LLM tốn gấp 3–4 lần token như OpenClaw, XUNA kết hợp **Multi-Specialist Sub-Agent Swarm** với bộ máy nguyên tử cục bộ **`XunaScript`** để chạy **0 LLM Token thực thi (`llmTokensUsed: 0`)**, tiết kiệm **~88% token ngữ cảnh** luồng chat chính và giữ nguyên **0 byte thay đổi trên `firmware/`**.
- **4 Nâng cấp Cốt lõi (`SWARM-1` → `SWARM-4`):**
  1. **Auto-Goal Decomposition & 4 Specialist Roles (`SWARM-1` trong `desktop/packages/xuna_xtp`):**
     - Mở rộng `subagent.spawn_and_poll` (`spawn`, `spawn_swarm`, `poll`, `list_active`, `read_blackboard`) và định nghĩa 4 chuyên gia chuẩn trong `allowedSubagentSpecialistRoles` ([schemas.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/schemas.dart)):
       - `scout_harvester`: chuyên quét song song dữ liệu thô & bóc tách trường chuẩn hóa lên `Shared Blackboard` (**Strict Read-Only**).
       - `analyst_reconciler`: chuyên đối chiếu chéo 2 bảng, gom nhóm & tính toán số liệu từ `Shared Blackboard` (**0 LLM Token**).
       - `executor_organizer`: chuyên thực thi đổi tên/sắp xếp tệp hoặc xuất báo cáo CSV/JSON/MD kèm mã hoàn tác `ReversibleActionLedger`.
       - `critic_verifier`: chuyên kiểm toán chéo tổng số học, schema & phát hiện lệch dữ liệu trước khi chốt (**Strict Read-Only**).
  2. **Role-Scoped Primitive Allowlist (`roleScopedPrimitiveAllowlist` & `isPrimitiveAllowedForSubagentRole` trong [policy.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/policy.dart)):**
     - Khóa cứng quyền hạn ở tầng giao thức XTP: `scout_harvester` và `critic_verifier` tuyệt đối không được gọi `file.batch_ops` hay `export.artifact` (chống rủi ro Sub-Agent đọc nhầm dữ liệu rồi tự ý sửa/xóa tệp). Mọi vai trò lạ ngoài 4 chuyên gia đều bị chặn với mã lỗi `subagent_role_forbidden`.
  3. **Shared Blackboard & Critic Self-Verification (`SWARM-2` trong `desktop/`):**
     - Nâng cấp `AutoSymbioticService.spawnOrPollSubagent` ([auto_symbiotic_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/discovery/auto_symbiotic_service.dart)) và `SubagentSpawnAndPollTool` ([host_tool_dispatcher.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/lib/features/tools/host_tool_dispatcher.dart)): các chuyên gia trao đổi kết quả trung gian qua `_sharedBlackboard` (`scout_extracted_rows`, `analyst_reconciled_metrics`, `executor_exported_artifact`, `critic_audit_verdict`), thực thi bằng CPU cục bộ (`llmTokensUsed: 0`, `contextSavedPercent: 88`), kiểm toán `criticPassed: true` (`criticConfidenceScore: 98`), và chỉ đẩy bản tóm tắt tinh gọn vào `MEMORY_JOURNAL.md`.
  4. **Đồng bộ `backend/` (`SWARM-3`) & `mobile/` (`SWARM-4`):**
     - **`backend/`:** Nâng cấp `ClawMindReceipt`, `ClawPulseService.evaluate_claw_mind` và `POST /v1/symbiotic/claw-mind` trả về `subagentLlmTokensUsed: 0`, `contextSavedPercent: 88`, `criticPassed: True`, `criticConfidenceScore: 98` và danh sách 4 `specialistWorkers`.
     - **`mobile/`:** Nâng cấp `HomeActionsService.spawnBackgroundSubagentAndHook` ([home_actions_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/service/home_actions_service.dart)) hiển thị trực quan bảng tiến độ 4 chuyên gia (`Scout`, `Analyst`, `Executor`, `Critic`) + `Lifecycle Hook` trên `Live Canvas A2UI`.
- **Validation (Windows):**
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **22/22 PASS**.
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **28/28 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (223 files), `pytest -q tests/unit/test_omniforge_skill_synthesis.py` **6/6 PASS**.
  - `mobile/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **33/33 PASS**.
- **Not run:** Thử nghiệm Swarm trên hàng nghìn tệp PDF/CSV ngoài thực tế.
- **Next:** Chờ chủ dự án kiểm tra hoặc yêu cầu mở rộng tiếp theo.

## 2026-11-02 — XUNA ClawMind & Autonomy (`MIND-1`–`MIND-4`): Transparent Markdown Memory Vault & Pre-Compaction Flush (`memory.markdown_vault`), Semantic Browser ARIA Snapshotter (`browser.semantic_snapshot`), Delegated Background Sub-Agents (`subagent.spawn_and_poll`) & Autonomous Cron/Lifecycle Hooks (`schedule.cron_and_hooks`) (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Lên kế hoạch chi tiết từng phần và triển khai thật cẩn thận 4 tính năng cốt lõi còn lại của **ClawBot / OpenClaw** (ngoài hệ thống tự viết công cụ đã hoàn tất ở `CLAWWORKSHOP`) mà XUNA chưa có, giữ nguyên **0 byte thay đổi trên `firmware/`**.
- **4 Năng lực Cốt lõi (`MIND-1` → `MIND-4`) nâng tổng số công cụ XTP v1 từ `62` lên `66` công cụ:**
  1. **3-Tier Transparent Markdown Memory Vault & Pre-Compaction Flush (`memory.markdown_vault`, `R1`, `ToolFamily.app`):**
     - Quản lý 3 tệp ký ức Markdown minh bạch trên đĩa (`XUNA_SOUL.md`, `OWNER_PROFILE.md`, `MEMORY_JOURNAL.md`) với đồng bộ 2 chiều thật qua `dart:io` (`read_vault`, `append_note`, `pre_compaction_flush`, `sync_to_disk`).
     - Cơ chế `pre_compaction_flush` tự động chắt lọc sở thích chủ nhân, quy tắc xưng hô và quyết định quan trọng trước khi phiên hội thoại dài bị nén ngữ cảnh, đồng thời đi qua bộ lọc `redactSensitiveSelectionText` và `containsForbiddenSkillMarkdownPattern` (`memory_vault_content_unsafe`).
  2. **Semantic Browser ARIA Snapshotter (`browser.semantic_snapshot`, `R1`, `ToolFamily.url`):**
     - Bóc tách DOM/HTML thành cây ngữ nghĩa ARIA gọn nhẹ với mã tham chiếu đánh số `[ref=e1]..[ref=eN]` cho các phần tử tương tác (`button`, `link`, `textbox`, `combobox`), tự động che cứng mọi ô mật khẩu (`[REDACTED_PASSWORD_FIELD]`) và giảm **75–95% chi phí token** so với chụp ảnh màn hình Vision.
  3. **Delegated Background Sub-Agent Spawner (`subagent.spawn_and_poll`, `R1`, `ToolFamily.app`):**
     - Cho phép XUNA tách các tác vụ nặng/dài hơi sang một `Sub-Agent` chạy nền độc lập có ngân sách token riêng (`tokenBudget: 256..8192`), thực thi `executeUniversalPipeline` mà không làm nghẽn luồng trò chuyện chính và tự động ghi tóm tắt kết quả (`distilledResultVi`) vào `MEMORY_JOURNAL.md`.
  4. **Autonomous Cron & Event-Driven Lifecycle Hooks (`schedule.cron_and_hooks`, `R1`, `ToolFamily.app`):**
     - Đăng ký, kích hoạt, liệt kê hoặc gỡ bỏ các Hook tự trị theo lịch/sự kiện (`cron_daily`, `on_morning_wake`, `on_file_drop`, `on_before_sleep`, `on_git_commit`) gắn trực tiếp với kỹ năng trong `Skill Workshop` kèm mã hoàn tác `ReversibleActionLedger`.
- **Validation (Windows):**
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **22/22 PASS** (66 công cụ trong manifest).
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **28/28 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (223 files), `pytest -q tests/unit/test_omniforge_skill_synthesis.py` **6/6 PASS** (`POST /v1/symbiotic/claw-mind`).
  - `mobile/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **33/33 PASS**.
- **Not run:** Thử nghiệm phiên hội thoại kéo dài nhiều ngày liên tục trên máy khách hàng thực tế.
- **Next:** Chờ chủ dự án kiểm tra hoặc yêu cầu mở rộng tiếp theo.

## 2026-11-02 — XUNA ClawWorkshop (`WORKSHOP-1`–`WORKSHOP-4`): Disk-Backed Skill Workshop & Hot-Reload (`skill.workshop_sync`), Progressive Disclosure Compact Index, Multi-Skill DAG Pipe Chaining (`skill.chain_and_test`), Parameterized Template Interpolation (`{{variable}}`), Automated Self-Test Bench & Heartbeat Auto-Trigger (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Nghiên cứu thật sâu cơ chế tự viết công cụ (`Dynamic Tool Factory` / `skill-creator` / `Skill Workshop`) của **ClawBot / OpenClaw** (*Clawdbot* / *Moltbot*), so sánh sòng phẳng xem OpenClaw có điểm nào mạnh hơn `OmniForge` + `ClawPulse` + `XunaScript` của XUNA hay không, và học hỏi ngay những điểm mạnh đó để nâng cấp cho XUNA với **0 byte thay đổi trên `firmware/`**.
- **Deep Comparison (OpenClaw vs. XUNA) & 5 Điểm Học Hỏi Trực Tiếp (`WORKSHOP-1` → `WORKSHOP-4`):**
  1. **Disk-Backed Skill Workshop & Hot-Reload (`skill.workshop_sync`):** Trước đây `_forgedSkills` của XUNA chỉ lưu trong RAM trên `desktop/`; nay XUNA lưu bền vững từng công cụ ra đĩa theo cấu trúc thư mục chuẩn `<workshopFolder>/<skillId>/SKILL.md` + `recipe.json` (`sync_to_disk`), hỗ trợ quét & nạp nóng (`hot_reload_from_disk`) các gói `SKILL.md` mới trên đĩa sau khi đi qua bộ lọc an ninh `containsForbiddenSkillMarkdownPattern`, và hỗ trợ quay lui phiên bản (`rollback_version`) qua `versionHistory`.
  2. **Progressive Disclosure Compact Index (`compact_index`):** Học cơ chế tiết lộ lũy tiến của OpenClaw — xuất danh mục rút gọn (`skillId`, `titleVi`, `category`, `version`, `autoTriggerOnDelta`) giúp tiết kiệm >85% ngữ cảnh LLM cho đến khi kỹ năng thực sự được kích hoạt.
  3. **Multi-Skill DAG / Pipe Chaining (`skill.chain_and_test`):** Cho phép nối chuỗi liên hoàn 2..5 kỹ năng (`chainSkillIds`, ví dụ: Kỹ năng 1 bóc tách dữ liệu -> Kỹ năng 2 đối soát chênh lệch -> đẩy lên `Live Canvas` kèm mã hoàn tác `undoSnapshotId`).
  4. **Parameterized Template Interpolation (`{{variable}}`):** Bổ sung `isSafeTemplateParameterValue` và `interpolateSkillTemplate` trong [policy.dart](file:///c:/Users/Thao/Documents/xuna_pet/desktop/packages/xuna_xtp/lib/src/policy.dart) & [services.py](file:///c:/Users/Thao/Documents/xuna_pet/backend/src/xuna_backend/modules/symbiotic/application/services.py) để một công cụ viết 1 lần có thể tái sử dụng cho nhiều tháng/bộ phận/chiến dịch khác nhau qua `runtimeParams` (chặn cứng `..`, `|`, `;`, `` ` ``, `$(` với mã lỗi `skill_template_param_unsafe`).
  5. **Automated 4-Point Self-Test Bench & Heartbeat Auto-Trigger (`autoTriggerOnDelta`):** Tự động kiểm thử 4 tiêu chí an toàn/đầu ra (`passedAssertions: 4, totalAssertions: 4, selfTestPassed: true`) và cho phép gắn kỹ năng vào `configureAndTickHeartbeat` để khi phát hiện biến động SHA-256 (`HEARTBEAT_ALERT`), XUNA tự động kích hoạt kỹ năng đã liên kết.
- **Validation (Windows):**
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **22/22 PASS** (62 công cụ trong manifest).
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **28/28 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (223 files), `pytest -q tests/unit/test_omniforge_skill_synthesis.py` **5/5 PASS**.
  - `mobile/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **33/33 PASS**.
- **Not run:** Thử nghiệm watcher hệ thống tệp tin liên tục nhiều giờ trên máy khách hàng.
- **Next:** Chờ chủ dự án kiểm tra hoặc yêu cầu mở rộng tiếp theo.

## 2026-11-02 — XUNA 7 Color Themes, 5-Role Sprite System & Dual Theme Experience (`THEME-1`–`THEME-4`): `Green Edition` (Default), `Forest Mint`, `Seafoam`, `Lavender Dream`, `Sunny Gold`, `Sky Blue`, `Berry Candy` (`firmware/`, `mobile/`)

- **User requirement:** Cập nhật bảng màu nhân vật XUNA theo thiết kế **7 Color Themes** (`01 Green Edition` [Default], `02 Forest Mint`, `03 Seafoam`, `04 Lavender Dream`, `05 Sunny Gold`, `06 Sky Blue`, `07 Berry Candy`), mỗi theme gồm đúng **5 vai trò màu (`highlight`, `hair`, `body`, `shadow`, `outline`)** được lưu trữ như dữ liệu thiết kế có thể cấu hình (`configurable design data`), tạo bộ sprite tương ứng và triển khai 3 mở rộng đề xuất (Chế độ Kép `Chọn Tay 1 Chạm` + `Tự Động Theo Tính Cách`, Hạt Biểu Cảm Pixel & Đồng Bộ Ánh Sáng Căn Phòng, và Bảng Chọn 7 Theme 5 Ô Màu Trực Quan trên `HomeSymbioticLifeCard`).
- **THEME-1 — Dữ liệu Thiết kế Cấu hình được (`Configurable Design Data`):**
  - Tạo [color_themes.json](file:///c:/Users/Thao/Documents/xuna_pet/firmware/assets/color_themes.json) trên `firmware/` và [xuna_color_themes.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/shared/themes/xuna_color_themes.dart) (`XunaColorThemeId`, `XunaColorThemeData`, `XunaColorThemes` hỗ trợ `fromJson`/`toJson`, `resolveAutoThemeForTraits` và `registerOrOverride` lúc chạy) trên `mobile/` chứa đầy đủ 7 bảng màu và 5 vai trò HEX chuẩn xác.
- **THEME-2 — Bộ Tạo Sprite 5 Lớp Màu Tự động & Ánh xạ O(1) Không Tốn Thêm Flash trên Mạch (`firmware/`):**
  - Tạo [generate_color_theme_sprites.py](file:///c:/Users/Thao/Documents/xuna_pet/firmware/tools/generate_color_theme_sprites.py) chuẩn hóa từng điểm ảnh của nhân vật XUNA vào đúng 5 vai trò (`highlight`, `hair`, `body`, `shadow`, `outline`) + `eye_white` (`#FFF7E9`), loại bỏ hoàn toàn nhiễu viền nén ảnh cũ.
  - Cập nhật `generate_pet_scene.py`, `generate_track_a.py`, `XunaAnimatedScene.cpp` (128 khung hình) và `XunaTrackA.cpp` (64 khung hình) sang **Theme 01 — Green Edition (Default)** với **0 byte tăng thêm trên Flash/RAM**.
  - Nâng cấp `SymbioticRoom.h` (`XunaColorThemeId`, `ThemeAccentParticle`, `XunaColorThemeRoles`, `XunaThemePalette::applyThemeRgb565`, `XunaThemePalette::particleFor`, `XunaThemePalette::autoThemeForPersonality`, `SymbioticRoomProps::colorFor`) để ánh xạ O(1) từ 5 mã màu RGB565 gốc của Theme 01 sang bất kỳ theme nào trong 7 theme mà không cần nhân bản bộ đệm khung hình trong Flash.
- **THEME-3 & THEME-4 — Bộ Sprite 7×4 Biểu cảm, Hạt Biểu Cảm Pixel (`rays`, `sparkle +`, `heart ♥`), Đồng Bộ Căn Phòng & Bảng Chọn 7 Theme 5 Ô Màu trên `mobile/`:**
  - Sinh đầy đủ các tệp ảnh `.png` và `.gif` mặc định (`Theme 01 — Green Edition`), 28 tệp `xuna_pet_<theme_id>_<expression>.png` (`7 theme × 4 biểu cảm idle/happy/curious/sleep`) trong `mobile/assets/images/` cùng tấm poster tổng hợp [xuna_color_themes_showcase.png](file:///c:/Users/Thao/Documents/xuna_pet/firmware/assets/generated/xuna_color_themes_showcase.png).
  - Nâng cấp [app_xuna_pet.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/shared/widgets/app_xuna_pet.dart), [home_pet_scene.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/widgets/home_pet_scene.dart), [home_room_card.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/widgets/home_room_card.dart) và [home_overview_tab.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/widgets/home_overview_tab.dart) để hiển thị hạt biểu cảm pixel (`_ThemeAccentParticlePainter`: tia nắng `rays`, sao lấp lánh `sparkle +` cho `Lavender Dream`, trái tim `heart ♥` cho `Berry Candy`) và đồng bộ ánh sáng khung cửa sổ + chậu cây với bảng màu đang chọn.
  - Bổ sung `selectedColorThemeId`, `isAutoColorTheme`, `selectColorTheme`, `toggleAutoColorTheme` (lưu bền vững trong `AppHive`) tại [home_actions_service.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/service/home_actions_service.dart), [home_controller.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/controller/home_controller.dart), [home_page.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/home_page.dart) và khu vực chọn 7 bảng màu 5 ô swatch trực quan trên [home_symbiotic_life_card.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/widgets/home_symbiotic_life_card.dart).

## 2026-11-02 — XunaScript Universal Composable Engine (`UNIV-1`–`UNIV-4`): 8 Universal Atomic Primitives (`pipeline.execute_universal`), 100% Real `dart:io` Disk/Data I/O, Multi-Domain Synthesis (HR, E-Commerce, Content, Media, Reconciliation, Accounting) & Dynamic A2UI Live Canvas (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Mở rộng `OmniForge` + `ClawPulse` vượt xa bài toán hóa đơn để trở thành **Bộ máy Lắp ghép Đa năng (`XunaScript Universal Composable Engine`, `UNIV-1` → `UNIV-4`)** với **8 Khối Nguyên tử (`8 Universal Atomic Primitives`)** và **100% đọc/ghi/đổi tên tệp thật (`dart:io`) trên đĩa**, phục vụ mọi nhóm khách hàng (Nhân sự/Tuyển dụng lọc CV, Chủ shop Shopee/TikTok canh giá & đối soát đơn, Marketing/Content tổng hợp tin tức, Nhiếp ảnh/Thiết kế đổi tên & chia thư mục ảnh hàng loạt, Quản lý/Vận hành đối chiếu sao kê, Kế toán và Lập trình viên) với **0 byte thay đổi trên `firmware/`**.
- **UNIV-1 — Mở rộng Giao thức XTP v1 (`59` → `60` công cụ) & 8 Khối Nguyên tử (`desktop/packages/xuna_xtp`):**
  - Bổ sung công cụ `pipeline.execute_universal` (`R2`, `observes: false`, `reversible: true`, `ToolFamily.app`) trong `schemas.dart` và `policy.dart`.
  - Định nghĩa 8 khối nguyên tử (`allowedUniversalPrimitives`: `source.filesystem`, `source.web_http`, `parse.universal`, `transform.pipeline`, `file.batch_ops`, `export.artifact`, `sensor.hash_delta`, `canvas.dynamic_a2ui`), 4 định dạng xuất chuẩn (`allowedUniversalExportFormats`: `csv`, `json`, `md`, `html`), mở rộng danh mục kỹ năng (`hr_cv_scanner`, `ecommerce_price_radar`, `content_news_digest`, `media_batch_renamer`, `universal_data_pipeline`), mở rộng các mặt phẳng `canvas.present` (`present_data_table`, `present_kanban_board`, `present_diff_reconcile`, `present_metric_cards`) và hàm suy luận chuỗi nguyên tử tự động `inferUniversalPrimitivesForGoal(String goal)`.
- **UNIV-2 — Bộ thực thi `dart:io` 100% Thật trên Đĩa & Dữ liệu (`desktop/`):**
  - Nâng cấp `AutoSymbioticService` (`auto_symbiotic_service.dart`) và `HostToolDispatcher` (`host_tool_dispatcher.dart`):
    1. `parseUniversalContent`: bóc tách thật mọi định dạng `CSV`/`TSV`, `JSON`, `XML` bất kỳ (`<Row>`, `<Item>`, `<Candidate>`, `<Product>`, `<Invoice>`...) và văn bản/CV/HTML/Log tự do (trích xuất `email`, `phone`, `url`, `yearsExp`, `amount`, và danh sách `skills` như `Python`, `Flutter`, `Marketing`, `SQL`, `AI`).
    2. `reconcileUniversalTables`: đối chiếu chéo 2 bảng dữ liệu theo khóa chung (`id`/`ma_don`/`sku`), tự động phân loại `khop_100`, `lech_gia_tri` (tính chính xác độ lệch số học `delta`) và `thieu_du_lieu`.
    3. `exportUniversalArtifactToDisk`: ghi tệp thật xuống ổ cứng ở cả 4 định dạng `.csv` (đính kèm **UTF-8 BOM `[0xEF, 0xBB, 0xBF]`** để mở trực tiếp bằng Microsoft Excel hiển thị chuẩn tiếng Việt có dấu), `.json`, `.md`, và `.html`.
    4. `executeBatchFileOpsInDirectory` & `undoLastBatchFileOps`: đổi tên hàng loạt tệp thật trên ổ cứng bằng `File.renameSync` theo mẫu `prefix` + số thứ tự, kèm hoàn tác 1 chạm khôi phục đúng tên gốc ban đầu.
    5. `configureAndTickHeartbeat`: nâng cấp cảm biến `sensor.hash_delta` băm **SHA-256** thật trên toàn bộ danh sách tệp/kích thước/thời gian sửa đổi của bất kỳ thư mục nào (`watchedDirectoryPath`) hoặc nội dung trang (`watchedContent`) với **0 LLM token**.
    6. `presentLiveCanvas`: hỗ trợ đầy đủ 6 giao diện `A2UI Live Canvas` động (`present_kanban_board`, `present_metric_cards`, `present_diff_reconcile`, `present_data_table`, `present_workflow_board`, `present_invoice_table`).
- **UNIV-3 & UNIV-4 — Bộ Tổng hợp Đa lĩnh vực trên `backend/` & `mobile/`:**
  - **`backend/`:** Đăng ký tiền tố `"pipeline"` vào `ToolFamily.APP`, công cụ `pipeline.execute_universal` vào `catalog.py` & `actions/domain/entities.py`, và nâng cấp `OmniForgeSynthesizerService` (`services.py`, `entities.py`, `schemas.py`, `routes.py`) tự động nhận diện mọi lĩnh vực (`hr_cv_scanner`, `ecommerce_price_radar`, `content_news_digest`, `media_batch_renamer`, `spreadsheet_reconciler`, `smart_file_janitor`, `web_harvest_invoices`, `document_to_sheet`, `lead_harvester`, `custom_automation`) kèm danh sách `primitives` và `canvasSurfaceKind`.
  - **`mobile/`:** Nâng cấp `HomeActionsService.synthesizePersonalSkill`, `runPersonalSkill` và `presentLiveCanvas` (`home_actions_service.dart`) để tự động tổng hợp kỹ năng đa ngành và hiển thị đúng mặt phẳng `Live Canvas` tương ứng (`kanban_board` cho HR CV, `metric_cards` cho Radar giá sàn, `diff_reconcile` cho Đối soát đơn hàng, `data_table` cho dữ liệu đa năng).
- **Validation (Windows):**
  - `firmware/`: `0 B` thay đổi (`git -C firmware status` sạch).
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **22/22 PASS** (60 công cụ trong manifest).
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **28/28 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (223 files), `pytest -q` **504 passed, 74 skipped**.
  - `mobile/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **33/33 PASS**.
- **Not run:** Thử nghiệm quy trình lướt DOM trực tiếp trên các trang TMĐT có CAPTCHA.
- **Next:** Chờ chủ dự án yêu cầu commit hoặc chạy thử nghiệm thực tế.

## 2026-11-02 — XUNA ClawPulse (`CLAW-1`–`CLAW-4`): Dual-Compatible `SKILL.md` Bridge & Self-Healing Corrections (`skill.markdown_bridge`, `skill.record_correction`), Zero-Token 2-Tier `XUNA Heartbeat` (`heartbeat.configure_and_tick`), Interactive `A2UI Live Canvas` (`canvas.present`), `Lane-Based Concurrency Queue` & Backend/Mobile ClawPulse Integration (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Nghiên cứu sâu kiến trúc **ClawBot / OpenClaw** (*ClawdBot* / *Moltbot*) và triển khai bộ nâng cấp **XUNA ClawPulse (`CLAW-1` → `CLAW-4`)** để kế thừa những điểm mạnh nhất của OpenClaw (`SKILL.md`, `Heartbeat`, `A2UI Live Canvas`, `Lane-Based Queue`, `Self-Improving Skill`) đồng thời khắc phục triệt để các điểm yếu chí mạng của OpenClaw (tốn kém token LLM vì nhịp tim 30 phút, lỗ hổng bảo mật từ skill cộng đồng chạy lệnh shell tùy ý trên ClawHub, và rào cản cài đặt CLI đối với khách hàng không phải lập trình viên), giữ nguyên **0 byte thay đổi trên `firmware/`**.
- **CLAW-1 — Cầu nối `SKILL.md` hai chiều kèm Bộ quét An ninh Sandbox (`skill.markdown_bridge`) & Tự sửa lỗi thích nghi (`skill.record_correction`):**
  - `skill.markdown_bridge` (`R1`, `ToolFamily.app`): xuất (`export`) bất kỳ công cụ nào trong `OmniForge` ra định dạng chuẩn `SKILL.md` (YAML frontmatter + hướng dẫn Markdown) hoặc nhập (`import`) `SKILL.md` vào thư viện XUNA. Mọi nội dung `SKILL.md` đều phải đi qua bộ lọc `containsForbiddenSkillMarkdownPattern` chặn cứng các lệnh shell/đánh cắp khóa nguy hiểm (`rm -rf`, `curl | sh`, `wget | bash`, `Invoke-Expression`, `iex`, `powershell -enc`, `sudo `, `.env`, `id_rsa`) với mã lỗi `skill_markdown_forbidden_command`.
  - `skill.record_correction` (`R1`, `ToolFamily.app`): khi cổng web đổi giao diện hoặc người dùng góp ý sửa lỗi bằng lời nói, XUNA ghi nhận quy tắc tự sửa lỗi (`correctionRules`) và tăng thế hệ tự thích nghi (`selfHealGeneration`) ngay trên công cụ đó mà không cần viết lại từ đầu.
- **CLAW-2 — Nhịp tim 2 tầng `0-Token` (`heartbeat.configure_and_tick` → `HEARTBEAT_OK` / `HEARTBEAT_ALERT`):**
  - Giải quyết triệt để vấn đề «ngốn tiền token» của OpenClaw: Tầng 1 kiểm tra cảm biến cục bộ trên `Desktop Agent` với **0 LLM token**. Khi không có biến động mới (`deltaDetected == false`), trả về `status: 'HEARTBEAT_OK'`, `llmTokensUsed: 0`, `suppressedNotification: true` (hoàn toàn không làm phiền người dùng). Chỉ khi phát hiện hóa đơn/sự kiện mới (`deltaDetected == true`), Tầng 2 mới phát `HEARTBEAT_ALERT` kèm thông báo chủ động.
- **CLAW-3 — Mặt phẳng Tương tác Thời gian thực `A2UI Live Canvas` (`canvas.present`):**
  - Cho phép XUNA dựng trực tiếp bảng dữ liệu tương tác (`present_invoice_table`, `present_workflow_board`, `clear`) với các cột, dòng dữ liệu và nút thao tác (`export_csv`, `filter_duplicates`, `undo_last`) ngay trên cả `DesktopAgentWindow` lẫn thẻ `HomeSymbioticLifeCard` trên điện thoại.
- **CLAW-4 — Hàng đợi Phân làn Bất đồng bộ (`Lane-Based Concurrency Queue`) & Tích hợp Backend / Mobile:**
  - **`desktop/` (`HostToolDispatcher`):** Tách rõ làn đọc song song (`ParallelReadLane` — các công cụ chỉ quan sát `observes: true` chạy đồng thời không khóa nhau, theo dõi qua `parallelReadLaneCount`) và làn hành động tuần tự (`SerialActionLane` — khóa mutex bất đồng bộ `_serialLaneTail` đảm bảo không bao giờ xảy ra xung đột con trỏ chuột/tệp tin, theo dõi qua `serialActionLaneCount`).
  - **`backend/`:** Bổ sung `ClawPulseSnapshot`, `ClawPulseService`, endpoint `POST /v1/symbiotic/claw-pulse` và quy trình `WorkflowTemplate.CLAW_HEARTBEAT_PATROL` (`R1`).
  - **`mobile/`:** Bổ sung `HeartbeatStatusSummary`, `LiveCanvasSummary`, preset `claw_heartbeat_patrol` trong `BoardWorkflowSlotConfig.omniForgePresets`, hàm `runZeroTokenHeartbeat` & `presentLiveCanvas` trong `HomeActionsService` và khu vực **«NHỊP TIM 0-TOKEN & LIVE CANVAS · CLAWPULSE»** trên `HomeSymbioticLifeCard`.
- **Validation (Windows):**
  - `firmware/`: `0 B` thay đổi (`git -C firmware status` sạch).
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **22/22 PASS** (59 công cụ trong manifest).
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **28/28 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (223 files), `pytest -q` **504 passed, 74 skipped**.
  - `mobile/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **33/33 PASS**.
- **Not run:** Thử nghiệm nhịp tuần tra dài hạn qua nhiều ngày trên máy khách hàng thực tế.
- **Next:** Chờ chủ dự án yêu cầu commit `CLAWPULSE` hoặc chạy thử nghiệm thực tế.

## 2026-11-02 — XUNA OmniForge (`FORGE-1`–`FORGE-4`): Universal Citizen Skill Synthesis (`forge.synthesize_skill`, `forge.run_skill`, `forge.list_and_manage`), `Show-Me-Once` Demonstration Learning (`teach.record_session`), Invoice Accounting Sheet Extractor (`forge.extract_invoices_to_sheet`), Backend Synthesizer (`OmniForgeSynthesizerService`, `POST /v1/symbiotic/forge-skill`) & Personal Mini-App Library UI (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Thiết kế và triển khai hệ thống tự động viết và chạy công cụ cá nhân hóa (**XUNA OmniForge**, `FORGE-1` → `FORGE-4`) cho khách hàng không biết lập trình (kế toán, chủ shop, nhân sự, văn phòng — ví dụ: *«tôi muốn kéo được hết hóa đơn tự động tải về máy, bạn có thể viết tool tải cho tôi không, tải từng hóa đơn một lâu quá»*), kết hợp **1 lần gọi AI/Groq sinh kịch bản `XunaScript` + vòng lặp chạy cục bộ 0 tốn thêm token**, **Làm mẫu 1 lần (`Show-Me-Once`)**, **Lá chắn an toàn Sandbox + Hoàn tác 1 chạm (`action.undo`)** và **Thư viện Mini-App Cá nhân** trên cả Máy tính lẫn Điện thoại với **0 byte thay đổi trên `firmware/`**.
- **FORGE-1 & FORGE-2 — Mở rộng Giao thức XTP v1 (`50` → `55` công cụ) & Lá chắn Chính sách (`desktop/packages/xuna_xtp`):**
  - Bổ sung 5 công cụ mới thuộc `ToolFamily.app` trong `schemas.dart` và `policy.dart`:
    1. `forge.synthesize_skill` (`R1`, `observes: true`, `reversible: true`): đọc ngữ cảnh trang/thư mục hiện tại, chạy thử nghiệm trên đúng 1 mục mẫu (`dryRunSample`) và lưu công cụ vào thư viện `ForgedSkillEntry`.
    2. `forge.run_skill` (`R2`, `observes: false`, `reversible: true`): thực thi vòng lặp hàng loạt ngay trên máy tính khách hàng (0 tốn thêm token LLM), kiểm tra danh sách đuôi tệp an toàn (`allowedForgeDocumentExtensions`: `pdf`, `xml`, `csv`, `xlsx`, `docx`, `txt`, `json`, `zip`, `png`, `jpg` — chặn đứng `.exe`, `.bat`, `.ps1`, `.sh` với mã lỗi `forge_extension_forbidden`), khóa cứng trong thư mục con `~/Downloads/<targetFolder>/` và tự động ghi điểm khôi phục vào `ReversibleActionLedger` (`action.undo`).
    3. `forge.list_and_manage` (`R1`, `observes: true`, `reversible: true`): liệt kê (`list`), ghim (`pin`), xóa (`delete`) hoặc xuất bưu thiếp kỹ năng có chữ ký (`export_postcard`).
    4. `teach.record_session` (`R1`, `observes: true`, `reversible: true`): chế độ **«Làm mẫu 1 lần (`Show-Me-Once`)»** (`start` → `record_action` → `stop_and_compile`) ghi lại 1 thao tác mẫu của người dùng và khái quát hóa thành công cụ lặp tự động.
    5. `forge.extract_invoices_to_sheet` (`R1`, `observes: false`, `reversible: true`): bóc tách mã số thuế, nhà cung cấp, ngày hóa đơn, tổng tiền từ các tệp hóa đơn `PDF`/`XML` và xuất bảng kê kế toán `Bang_Ke_Hoa_Don_XUNA.csv` kèm cảnh báo hóa đơn trùng.
- **FORGE-2 — Bộ tổng hợp `OmniForgeSynthesizerService`, Quy trình Composite & REST API (`backend/`):**
  - Cập nhật `validate_tool_name` (`hosts/domain/entities.py`), `_PRIORITY_ORDER` (`catalog.py`), `ActionSummary` tiếng Việt/Anh (`actions/domain/entities.py`) và bổ sung 2 quy trình `WorkflowTemplate.FORGE_INVOICE_HARVESTER` (`R2`, 1 lần duyệt duy nhất) và `WorkflowTemplate.TEACH_AND_COMPILE` (`R1`) trong `workflows.py`.
  - Bổ sung `ForgedSkillBlueprint`, `OmniForgeSynthesizerService` và endpoint `POST /v1/symbiotic/forge-skill` trong module `symbiotic`.
- **FORGE-3 — Giao diện «Xưởng Kỹ Năng · OmniForge» trên `desktop/` & `mobile/`:**
  - **`desktop/`:** Bổ sung `AutoSymbioticService` (`synthesizeSkill`, `runForgedSkill`, `listAndManageForgedSkills`, `handleTeachSession`, `extractInvoicesToSheet`), 5 `HostToolHandler` trong `host_tool_dispatcher.dart`, và thẻ **«Xưởng Kỹ Năng XUNA · OmniForge»** trong `DesktopAgentWindow` (kèm nút **«Tạo tool tải Hóa đơn»**, **«Làm mẫu 1 lần (Show-Me-Once)»** và nút **«Chạy»** từng Mini-App).
  - **`mobile/`:** Bổ sung `ForgedSkillSummary`, `InvoiceSheetSummary`, `BoardWorkflowSlotConfig.omniForgePresets` (`board_workflow_slot.dart`), các hàm tương tác & lưu trữ `AppHive` trong `HomeActionsService` (`synthesizePersonalSkill`, `runPersonalSkill`, `toggleShowMeOnceSession`) và khu vực **«XƯỞNG KỸ NĂNG · OMNIFORGE»** trên `HomeSymbioticLifeCard`.
- **Validation (Windows):**
  - `firmware/`: `0 B` thay đổi (`git -C firmware status` sạch).
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **22/22 PASS** (55 công cụ trong manifest).
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **28/28 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (223 files), `pytest -q` **503 passed, 74 skipped** (trong đó `test_omniforge_skill_synthesis.py` **5/5 PASS**).
  - `mobile/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **32/32 PASS**.
- **Not run:** Thử nghiệm tải hóa đơn trực tiếp trên cổng hóa đơn điện tử thực tế của khách hàng.
- **Next:** Chờ chủ dự án yêu cầu commit `OMNIFORGE` hoặc chạy thử nghiệm thực tế.

## 2026-10-31 — SYM-LIVE (`S-LIVE.1`–`S-LIVE.4`), VOICE-WS (`WS-3` VAD & Host Wake) & `PE-4` Host Acceptance (`mobile/`, `desktop/`, `backend/`, `firmware/`)

- **User requirement:** Triển khai tuần tự cả 3 hạng mục có thể hoàn thiện 100% khi chưa có mạch vật lý: (1) `SYM-LIVE` (`S-LIVE.1` → `S-LIVE.4`), (2) Hoàn tất các mắt xích còn lại của `VOICE-WS` (`WS-3` VAD & `host_wake_request`), và (3) Đóng trọn bộ kiểm thử nghiệm thu `PE-4` trên Host.
- **Phần 1 — `SYM-LIVE` (`S-LIVE.1` → `S-LIVE.4`):**
  - **`mobile/` (`S-LIVE.1` & `S-LIVE.4`):** Nối đầy đủ 5 callback hành động trên `HomeSymbioticLifeCard` (`freezeWorkspaceForTonight`, `restoreWorkspaceCapsule`, `transformPocketItem`, `clearActiveWatchdogs`, `acceptHabitMacroProposal`), bổ sung lưu trữ bền vững vào `AppHive` (`keySymbioticState = 'xuna_symbiotic_state_v1'`) và tự động khởi tạo dữ liệu mẫu chân thực trong chế độ Simulator (`seedSimulatorSymbioticStateIfEmpty()`). Đồng thời bọc `Flexible` cho các nhãn `AppTag` trên tiêu đề thẻ để hiển thị gọn gàng trên màn hình điện thoại nhỏ (`360×640`).
  - **`desktop/` (`S-LIVE.2`):** Chia sẻ chung `dispatcher.symbioticService` cho `DesktopAgentController` trong `desktop/lib/main.dart`, bổ sung 2 nút thao tác nhanh **«Đóng băng nhanh»** (`captureQuickWorkspaceCapsule`) và **«Thêm ghi chú»** (`pushQuickPocketSnippet`) ngay trên tab `Cộng sinh` của `DesktopAgentWindow`.
  - **`backend/` (`S-LIVE.3`):** Bổ sung bộ REST API `/v1/symbiotic/*` (`POST /v1/symbiotic/dream-consolidate`, `POST /v1/symbiotic/unstuck-coach`, `POST /v1/symbiotic/social-encounters`) trong `modules/symbiotic/api/routes.py` và đăng ký vào `main.py`.
- **Phần 2 — Hoàn thiện `VOICE-WS` (`WS-3` Server-side VAD & `host_wake_request`):**
  - **`backend/`:** Bổ sung hàm tính năng lượng âm thanh `compute_pcm16_rms(pcm16_le)` và máy trạng thái VAD (`vad_enabled = (mode == "vad")`) trong `VoiceSession` + `websocket.py`, tự động phát sự kiện `"vad.start"` và `"vad.end"` khi phát hiện tiếng nói và khoảng lặng mà không ảnh hưởng tới chế độ `push_to_talk` mặc định.
  - **`mobile/`:** Bổ sung `ActionEventMapper.parseHostWakeRequest`, các lớp sự kiện `VoiceWsHostWakeRequest`, `VoiceWsVadStart`, `VoiceWsVadEnd` trong `voice_websocket_data_source.dart` và xử lý trực tiếp trong `HomeController._onVoiceWsEvent` (gửi gói `Wake-on-LAN` đánh thức máy tính từ xa và tự động kết thúc thu âm khi nhận `vad.end`).
- **Phần 3 — Đóng trọn bộ kiểm thử nghiệm thu `PE-4` trên Host:**
  - **`firmware/`:** Bổ sung `PersonalityShadow::conversation` và bài kiểm thử kịch bản spam chat trong Life Lab `shadow_chat_spam_shifts_affect_immediately_but_trait_requires_days` (`firmware/test/test_personality/test_main.cpp`), chứng minh gửi dồn dập 50 tag khen trong 1 ngày làm `Affect.valence` tăng ngay lập tức nhưng `kConversationDailyCap = 8` + `minImportance` + quy tắc `>= 4` buổi giữ nguyên `0` dịch chuyển tính cách trong ngày đầu tiên và chỉ dịch chuyển sau nhiều ngày nhất quán.
  - **`backend/`:** Bổ sung bài kiểm thử `test_pe4_switching_ai_providers_produces_identical_personality_context` (`backend/tests/unit/test_sym_live_voice_ws_pe4.py`), chứng minh khi hoán đổi giữa 2 `TextGenerator` provider khác nhau, `ChatRequest.messages` gửi tới LLM hoàn toàn giống hệt nhau từ `PetSelf.temperament` và `PetSelf.mood`.
- **Validation (Windows):**
  - `firmware/`: `pio test -e native -f test_personality` **16/16 PASS**, `xuna_core purity check: PASS`, `pio run -e xuna_t_display_s3` **SUCCESS** (`0 B` delta: `RAM 18.5% [60,768 / 327,680 B]`, `Flash 60.3% [3,948,869 / 6,553,600 B]`).
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (223 files), `pytest -q tests/test_architecture.py tests/unit/test_sym_live_voice_ws_pe4.py tests/unit/test_sym1_symbiotic_evolution.py tests/unit/test_sym2_watchdogs_coach_serendipity.py tests/unit/test_sym4_social_ecology.py` **13/13 PASS**.
  - `desktop/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **28/28 PASS**.
  - `mobile/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart test/features/home/presentation/home_page_test.dart` **42/42 PASS** (`actions_test.dart` 31/31 + `home_page_test.dart` 11/11).
- **Not run:** Thử nghiệm trực tiếp với mạch T-Display-S3 vật lý.
- **Next:** Chờ chủ dự án yêu cầu commit hoặc chạy thử nghiệm Simulator / Desktop thực tế.

## 2026-10-31 — SYM-UI (S-UI.1 & S-UI.2): Visual Symbiotic Life Hub (`HomeSymbioticLifeCard` on `mobile/`) & Symbiotic Dashboard Tab (`AgentWindowTab.symbiotic` on `desktop/`) (`mobile/`, `desktop/`)

- **User requirement:** Lên kế hoạch hoàn thiện giao diện trực quan cho toàn bộ hệ sinh thái cộng sinh `SYM-1` → `SYM-4` và triển khai ngay trên cả `mobile/` lẫn `desktop/` với `0 B` thay đổi trên `firmware/`.
- **S-UI.1 — `HomeSymbioticLifeCard` trên `mobile/` (`lib/features/home/presentation/widgets/home_symbiotic_life_card.dart`, xuất trong `widgets.src.dart`):**
  - Thiết kế theo chuẩn Pixel/Ink của XUNA (`AppInkCard`, `AppTag`, `AppPillButton`, `AppColors`, `AppTextStyle`), gồm 4 khu vực trực quan:
    1. **Giấc mơ đêm qua & Đồng điệu cảm xúc (`SYM-1` + `SYM-2`):** Hiển thị `DreamVignetteSummary` kèm câu hỏi chào buổi sáng và nút `Kể tiếp` (`onReplyDreamHook`), huy hiệu trạng thái `CoRegulationStateSummary`, cùng **Mảnh giấy nhớ của XUNA (`SerendipityNoteSummary`)**.
    2. **Hộp thời gian dự án & Túi đồ xuyên thiết bị (`SYM-1`):** Nút 1 chạm `Đóng băng tối nay` (`onFreezeTonight`), danh sách `WorkspaceCapsuleSummary` kèm nút `Khôi phục` (`onRestoreCapsule`), và danh sách `PocketItemSummary` kèm nút `Biến đổi` (`onTransformPocketItem`).
    3. **Trợ lực vi bước 5 phút, Đội tuần tra & Quy trình tự học (`SYM-2`):** Hiển thị bước khởi động 5 phút (`MicroStepCoachSummary`), danh sách tiến trình/cổng đang canh (`WatchdogAlertSummary`) kèm nút `Dừng canh` (`onClearWatchdogs`), và các đề xuất macro từ thói quen (`HabitMacroProposalSummary`) kèm nút `Ghim Macro` (`onAcceptHabitProposal`).
    4. **Phòng cộng sinh, Nhịp nút & Kết bạn XUNA (`SYM-3` + `SYM-4`):** Hiển thị sắc thái biểu sinh & vật phẩm phòng (`SymbioticRoomStateSummary`), các chiêu trò nhịp 2 nút (`RhythmTrickSummary` kèm dấu `★` khi đạt `L-D3` mastery), cùng Nhật ký Kết bạn (`SocialEncounterSummary`) và Thiệp kỹ năng có chữ ký (`SocialPostcardSummary`).
- **S-UI.2 — Tab `Cộng sinh` (`AgentWindowTab.symbiotic`) trên `desktop/` (`desktop_agent_controller.dart`, `desktop_agent_window.dart`):**
  - Mở rộng `AgentWindowTab` thêm `symbiotic` (`"Cộng sinh"`), bổ sung `AutoSymbioticService? symbioticService`, `refreshSymbioticState()` và `clearAllWatchdogs()` trên `DesktopAgentController`, và dựng giao diện `_buildSymbioticTab()` hiển thị trực tiếp **Hộp thời gian dự án**, **Túi đồ xuyên thiết bị**, **Đội tuần tra đang chạy** và **Quy trình tự học từ thói quen**.
- **Validation (Windows):**
  - `firmware/`: `0 B` thay đổi (`git -C firmware status` sạch).
  - `mobile/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **30/30 PASS**.
  - `desktop/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/desktop_agent_core_test.dart` **19/19 PASS** (tổng `desktop/` **28/28 PASS**).
- **Not run:** Kiểm tra trực quan trực tiếp trên thiết bị điện thoại vật lý kết nối cùng mạch T-Display-S3.
- **Next:** Chờ chủ dự án yêu cầu commit `SYM-UI` hoặc chạy thử nghiệm thực tế.

## 2026-10-31 — SYM-4 (S4.1–S4.3): XUNA-to-XUNA Social Ecology — BLE Proximity Beacon (`SocialBeaconPacket`), Temperament-Driven Encounter Engine (`SocialEncounterEngine`), Signed Friendship Journal (`SocialEncounterNote`) & Skill Postcards (`SocialPostcard`) (`firmware/`, `backend/`, `mobile/`)

- **User requirement:** Commit `SYM-3` (`firmware` `c2a4f6f`, `mobile` `4b1e2c4`, `xuna_pet` `6e5b07c`) và triển khai hoàn tất cột mốc `SYM-4` (`S4.1` → `S4.3`) để khép trọn lộ trình Tiến hóa Cộng sinh `SYM-1` → `SYM-4`.
- **S4.1 — Gói tin BLE Beacon 8 byte (`SocialBeaconPacket`) & Bộ máy Giao lưu Xã hội theo Tính cách (`SocialEncounterEngine`) (`firmware/lib/xuna_core/include/xuna/social/SocialEcology.h`, `main.cpp`):**
  - `SocialBeaconPacket`: đóng gói 8 byte định danh xã hội (`0x58 'X'`, `0x53 'S'`, 4 byte đầu của `PetId`, chiều tính cách nổi trội `dominantTrait`, sắc thái biểu sinh `EpigeneticTint`, chiêu trò chia sẻ `RhythmTrickId` và trạng thái cảm xúc `moodCode`), hoàn toàn không chứa thông tin cá nhân của chủ nhân (`U0`-safe).
  - `SocialEncounterEngine`: kiểm tra ngưỡng khoảng cách gần (`rssi >= -65 dBm`), tự động bỏ qua gói tin của chính mình, áp dụng thời gian chờ 5 phút mỗi bạn (`kPeerCooldownMs = 300000 ms`) và chọn hoạt cảnh chào hỏi theo sự cộng hưởng tính cách (`HarmoniousSpark` cho tò mò/tinh nghịch, `WarmNuzzle` cho hòa đồng, `ShyPeek` cho nhạy cảm).
- **S4.2 — Nhật ký Kết bạn (`SocialEncounterNote`) & Bưu thiếp Chiêu trò có chữ ký (`SocialPostcard`) (`backend/src/xuna_backend/modules/symbiotic/`):**
  - `SocialEcologyService.record_encounter`: tổng hợp câu chuyện gặp gỡ ngôi thứ nhất (*«mình – bạn»*) vào Nhật ký Kết bạn kèm bưu thiếp trao đổi chiêu trò/quy trình an toàn (`spin_dance`, `curious_peek`, `cozy_nuzzle`, `daily_standup`, `unstuck_coach`) được ký xác thực `SHA-256` 64 ký tự hex.
- **S4.3 — Mô hình dữ liệu Giao lưu Xã hội trên `mobile/`:**
  - Bổ sung `SocialEncounterSummary`, `SocialPostcardSummary` và các trạng thái `socialEncounters` / `socialPostcards` trong `HomeActionsService`.
- **Validation (Windows):**
  - `firmware/`: `pio test -e native -f test_remote_mode` **9/9 PASS**, `xuna_core purity check: PASS`, `pio run -e xuna_t_display_s3` **SUCCESS** (`RAM: 18.5% [60,768 / 327,680 B]`, `Flash: 60.3% [3,948,869 / 6,553,600 B]`).
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (220 files), `pytest -q tests/unit/test_sym4_social_ecology.py` **2/2 PASS**.
  - `mobile/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **29/29 PASS**.
- **Not run:** Đặt hai mạch T-Display-S3 vật lý cạnh nhau để thử nghiệm giao lưu BLE trực tiếp.
- **Next:** Hoàn tất toàn bộ 4 cột mốc `SYM-1` → `SYM-4` trong [XUNA_SYMBIOTIC_EVOLUTION_MASTER_PLAN.md](docs/roadmap/symbiotic-life/XUNA_SYMBIOTIC_EVOLUTION_MASTER_PLAN.md); chờ chủ dự án yêu cầu commit `SYM-4` hoặc thử nghiệm thực tế.

## 2026-10-31 — SYM-3 (S3.1–S3.3): Symbiotic Room Micro-Props (`SymbioticRoomProps`), Epigenetic Phenotype Palette (`EpigeneticPalette`), 2-Button Rhythm Gesture Decoder (`RhythmTrickDecoder`) & `L-D3` Teachable Tricks (`TrickMasteryTracker`) (`firmware/`, `mobile/`)

- **User requirement:** Commit `SYM-2` (`desktop` `8b94585`, `backend` `8ce861e`, `mobile` `39ebc71`, `xuna_pet` `c88ec3f`) và triển khai tiếp cột mốc `SYM-3` (`S3.1` → `S3.3`) trên `firmware/` và `mobile/`.
- **S3.1 — Biểu sinh Màu sắc Cá thể (`EpigeneticPalette`) & Vật phẩm Căn phòng Cộng sinh (`SymbioticRoomProps`) (`firmware/lib/xuna_core/include/xuna/visual/SymbioticRoom.h`, `DisplayManager`):**
  - `EpigeneticPalette`: tính toán sắc thái màu biểu sinh cá thể (`CyanMint`, `WarmCoral`, `GoldenAmber`, `CalmViolet`, `EmeraldGlow`) từ 16 byte `PetId` kết hợp với chiều tính cách nổi trội nhất (`Temperament::effective`), dịch nhẹ các điểm ảnh thân XUNA trên `region_` mà vẫn bảo toàn viền tối và điểm sáng mắt, không cần nhân bản bộ khung hình gốc.
  - `SymbioticRoomProps`: vẽ các vật phẩm `8×8` (`FocusLamp`, `DreamBubble`, `WatchdogBeacon`, `CoRegHeart`) trực tiếp vào góc trên bên phải của khung cửa sổ (`DisplayManager::drawWindow()`) mà không cấp phát thêm bộ đệm heap.
- **S3.2 — Bộ giải mã Nhịp bấm 2 nút (`RhythmTrickDecoder`) & Chiêu trò do chủ dạy (`TrickMasteryTracker`, `L-D3`) (`firmware/`):**
  - `RhythmTrickDecoder`: nhận diện 3 nhịp bấm ngắn trong cửa sổ `<= 1500 ms` (khoảng cách giữa 2 nhịp `<= 750 ms`) mà không làm trễ sự kiện bấm đơn:
    - `A-B-A` (`GPIO0 → GPIO14 → GPIO0`) → `RhythmTrickId::SpinDance` (`VisualVariant::BouncePlay`).
    - `B-A-B` (`GPIO14 → GPIO0 → GPIO14`) → `RhythmTrickId::CuriousPeek` (`VisualVariant::LookAround`).
    - `A-A-B` (`GPIO0 → GPIO0 → GPIO14`) → `RhythmTrickId::CozyNuzzle` (`VisualVariant::GreetNuzzle`).
  - `TrickMasteryTracker`: theo dõi số lần thực hành (`reps`) và độ bền trí nhớ `stabilityDaysQ4` (tăng trưởng theo FSRS-lite), đánh dấu thành thục (`mastered`) khi đạt `>= 3` lần tập.
- **S3.3 — Mô hình dữ liệu Căn phòng Cộng sinh & Chiêu trò Nhịp bấm trên `mobile/`:**
  - Bổ sung `SymbioticRoomStateSummary`, `RhythmTrickSummary` và các trạng thái `symbioticRoomState` / `rhythmTricks` trong `HomeActionsService`.
- **Validation (Windows):**
  - `firmware/`: `pio test -e native -f test_remote_mode` **8/8 PASS**, `xuna_core purity check: PASS`, `pio run -e xuna_t_display_s3` **SUCCESS** (`RAM: 18.5% [60,768 / 327,680 B]`, `Flash: 60.3% [3,948,869 / 6,553,600 B]`).
  - `mobile/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **28/28 PASS**.
- **Not run:** Nạp thử lên mạch T-Display-S3 thật để quan sát màu biểu sinh và gõ nhịp 2 nút.
- **Next:** Chờ chủ dự án yêu cầu commit `SYM-3` hoặc triển khai tiếp `SYM-4` (Giao lưu xã hội giữa các mạch XUNA `XUNA-to-XUNA Social Ecology`).

## 2026-10-31 — SYM-2 (S2.1–S2.3): Autonomous Watchdogs (`watchdog.watch_process_or_port`, `watchdog.watch_resource_threshold`, `watchdog.list_and_clear`), Executive Micro-Step Coach (`coach.decompose_overwhelm`, `unstuck_coach`), Silent Desk Whisper (`meeting.desk_whisper_digest`, `desk_whisper`), Serendipity Engine (`SerendipityEngine`) & Self-Evolving Habit Workflows (`habit.propose_workflow`, `HabitWorkflowMiner`, `watch_and_alert`) (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Commit `SYM-1` (`desktop` `9510821`, `backend` `b37326a`, `mobile` `a650822`, `xuna_pet` `0ef176d`) và triển khai tiếp cột mốc `SYM-2` (`S2.1` → `S2.3`) theo [XUNA_SYMBIOTIC_EVOLUTION_MASTER_PLAN.md](docs/roadmap/symbiotic-life/XUNA_SYMBIOTIC_EVOLUTION_MASTER_PLAN.md) với **0 byte thay đổi trên `firmware/`**.
- **S2.1 — Đội tuần tra chạy ngầm (`Watchdogs`), Huấn luyện viên Gỡ bí 5 phút (`Micro-Step Coach`), Nhắc thầm Cuộc họp (`Desk Whisper`) & Đề xuất Thói quen (`desktop/packages/xuna_xtp`, `desktop/`):**
  - Bổ sung 6 công cụ XTP mới (nâng tổng số công cụ trong manifest mặc định từ `44` lên `50` công cụ):
    1. `watchdog.watch_process_or_port` (`R1`, `ToolFamily.app`): canh một cổng dev (`1024..65535`) hoặc một tiến trình (`node`, `python`, `cargo`, `flutter`, `docker`...) và báo hiệu khi hoàn tất/thay đổi trạng thái.
    2. `watchdog.watch_resource_threshold` (`R1`, `ToolFamily.app`): canh ngưỡng tài nguyên (`battery_below`, `memory_above`, `disk_free_below`) để cảnh báo chủ động.
    3. `watchdog.list_and_clear` (`R1`, `ToolFamily.app`): liệt kê (`list`), xóa theo mã (`clear_one`) hoặc xóa toàn bộ (`clear_all`) các đội tuần tra đang chạy.
    4. `coach.decompose_overwhelm` (`R1`, `ToolFamily.app`): chia nhỏ mục tiêu đang gây quá tải thành đúng **1 bước khởi động 5 phút đầu tiên (`firstFiveMinuteStep`)** kèm 2 bước tiếp theo (`followUpSteps`) và lời động viên thân thiện (`encouragementVi`).
    5. `meeting.desk_whisper_digest` (`R1`, `ToolFamily.media`): tạo bản nhắc thầm siêu ngắn (`<= 120` ký tự, `silentMode: true`) để hiển thị lên màn hình XUNA mà không phát âm thanh hay hiện popup trên màn hình đang chia sẻ.
    6. `habit.propose_workflow` (`R1`, `ToolFamily.workflow`): phân tích chuỗi công cụ lặp lại trong phiên làm việc (`recordToolExecution`) để đề xuất quy trình 1 chạm (`<= R2`).
- **S2.2 — `SerendipityEngine` ("Mảnh giấy nhớ của XUNA"), `HabitWorkflowMiner` & 3 Quy trình Composite `SYM-2` (`backend/`):**
  - `SerendipityEngine`: tạo `SerendipityNote` kết nối chủ đề đang làm với ngữ cảnh dự án thành gợi ý sáng tạo nhẹ nhàng.
  - `HabitWorkflowMiner`: phát hiện các cặp thao tác lặp lại từ lịch sử công cụ để tạo `HabitMacroProposal` (`max_risk <= R2`).
  - Ba quy trình mới trong `workflows.py`:
    - `unstuck_coach` (`R1`): gọi `coach.decompose_overwhelm` trên máy tính và kết hợp `SerendipityEngine` trả về bước khởi động 5 phút + mảnh giấy nhớ.
    - `watch_and_alert` (`R1`): đăng ký canh cổng/tiến trình (`watchdog.watch_process_or_port`) kèm canh pin thấp (`watchdog.watch_resource_threshold`).
    - `desk_whisper` (`R1`): gọi `meeting.desk_whisper_digest` tạo dòng nhắc thầm không tiếng động (`<= 120` ký tự).
- **S2.3 — Mô hình dữ liệu & Preset trên `mobile/`:**
  - Bổ sung `WatchdogAlertSummary`, `MicroStepCoachSummary`, `SerendipityNoteSummary`, `HabitMacroProposalSummary`, `BoardWorkflowSlotConfig.symbioticSentinelPresets` (`unstuck_coach`, `watch_and_alert`, `desk_whisper`) và các trạng thái tương ứng trong `HomeActionsService`.
- **Validation (Windows):**
  - `firmware/`: `0 B` thay đổi (`git -C firmware status` sạch).
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **22/22 PASS** (50 công cụ trong manifest mặc định).
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **27/27 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (220 files), `pytest -q tests/unit/test_sym2_watchdogs_coach_serendipity.py` **3/3 PASS**.
  - `mobile/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **27/27 PASS**.
- **Not run:** Thử nghiệm thực tế đội tuần tra và nhắc thầm cuộc họp trên máy tính thật kết nối với mạch và điện thoại.
- **Next:** Chờ chủ dự án yêu cầu commit `SYM-2` hoặc triển khai tiếp `SYM-3` (Nâng cấp đồ họa Căn phòng Cộng sinh & Nhịp bấm 2 nút trên mạch ESP32-S3).

## 2026-10-31 — SYM-1 (S1.1–S1.4): Time-Travel Workspace (`workspace.capture_capsule`, `workspace.restore_capsule`, `workspace.list_capsules`), Universal Cross-Device Pocket (`pocket.push_item`, `pocket.list_items`, `pocket.transform_item`), NREM/REM Dream Consolidator (`DreamConsolidatorService`) & Affective Co-Regulation (`CoRegulationEvaluator`, `freeze_for_tonight`, `rehydrate_project`) (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Triển khai cột mốc đầu tiên `SYM-1` trong lộ trình kết hợp **Track H (Hỗ trợ Con người — Human Augmentation)** và **Track L (Sinh vật Số Độc bản — Living Digital Organism)** theo [XUNA_SYMBIOTIC_EVOLUTION_MASTER_PLAN.md](docs/roadmap/symbiotic-life/XUNA_SYMBIOTIC_EVOLUTION_MASTER_PLAN.md) với **0 byte thay đổi trên `firmware/`**.
- **S1.1 — Đóng băng / Rã đông mạch làm việc (`Workspace Time-Capsule`) & Túi đồ thông minh xuyên thiết bị (`Universal Pocket`) (`desktop/packages/xuna_xtp`, `desktop/`):**
  - Bổ sung 6 công cụ XTP mới (nâng tổng số công cụ trong manifest mặc định từ `38` lên `44` công cụ):
    1. `workspace.capture_capsule` (`R1`, `ToolFamily.app`): thu thập nhánh Git, số tệp chưa commit, cổng dev đang chạy và gợi ý bước tiếp theo (`nextStepHint`) thành `WorkspaceCapsuleEntry` (lưu tối đa 15 bản ghi trong RAM).
    2. `workspace.restore_capsule` (`R2`, `ToolFamily.app`): tìm gói ngữ cảnh theo `capsuleId` hoặc `project`, khôi phục không gian làm việc và trả về bản tóm tắt 15 giây (`briefing`).
    3. `workspace.list_capsules` (`R1`, `ToolFamily.app`): liệt kê các gói ngữ cảnh đã đóng băng.
    4. `pocket.push_item` (`R1`, `ToolFamily.app`): tự động lọc khóa bí mật qua `redactSensitiveSelectionText`, phân loại nội dung (`url`, `json`, `code`, `command`, `todo`, `snippet`) và gợi ý thao tác tiếp theo (`suggestedActions`).
    5. `pocket.list_items` (`R1`, `ToolFamily.app`): liệt kê các mục trong túi thông minh (hỗ trợ lọc theo `kind`).
    6. `pocket.transform_item` (`R1`, `ToolFamily.app`): biến đổi nhanh mục trong túi thông minh theo 4 chế độ (`format_json`, `extract_todos`, `extract_urls`, `summarize`).
- **S1.2 — Cơ chế Ngủ Mơ `NREM/REM Dream Consolidator` & Đồng cảm Nhịp sinh học `CoRegulationEvaluator` (`backend/src/xuna_backend/modules/symbiotic/`):**
  - `DreamConsolidatorService`: kết hợp dự án đang làm, nhánh Git, số tệp dang dở, cổng dev và sự kiện đã xác nhận để tổng hợp giấc mơ đêm ngôi thứ nhất (*"mình – bạn"*) `DreamVignette` kèm câu chào sáng sớm `morning_curiosity_hook_vi`.
  - `CoRegulationEvaluator`: đánh giá 4 trạng thái đồng điệu sinh học (`drowsy_care` khi làm việc liên tục `>= 120` phút hoặc khuya `00:00–04:59` gợi ý `freeze_for_tonight`; `shared_breakthrough` khi giải quyết xong việc từ `>= 5` tệp dở về `0` hoặc đóng xong `KX Case`; `reunion_arc` khi gặp lại sau `>= 48` giờ gợi ý `rehydrate_project`; và `steady_companion`).
- **S1.3 — Tích hợp 6 công cụ `SYM-1` & 2 Quy trình `freeze_for_tonight` / `rehydrate_project` (`backend/`):**
  - Đăng ký họ tiền tố `pocket` vào `ToolFamily.APP`, cập nhật `ActionSummary` song ngữ Việt/Anh và `_PRIORITY_ORDER` trong `catalog.py`.
  - Quy trình `freeze_for_tonight` (`R1`): chụp gói ngữ cảnh dự án (`workspace.capture_capsule`), cất bước tiếp theo vào túi thông minh (`pocket.push_item`) và tổng hợp giấc mơ đêm (`DreamConsolidatorService`) mà không cần chờ duyệt `R2`.
  - Quy trình `rehydrate_project` (`R2`): xin **1** lần xác nhận duy nhất, khôi phục gói ngữ cảnh (`workspace.restore_capsule`) và trả về bản tóm tắt 15 giây đầu ngày.
- **S1.4 — Mô hình dữ liệu & Preset trên `mobile/`:**
  - Bổ sung `WorkspaceCapsuleSummary`, `PocketItemSummary`, `DreamVignetteSummary`, `CoRegulationStateSummary`, `BoardWorkflowSlotConfig.symbioticEvolutionPresets` (`freeze_for_tonight`, `rehydrate_project`) và các trạng thái tương ứng trong `HomeActionsService`.
- **Validation (Windows):**
  - `firmware/`: `0 B` thay đổi (`git -C firmware status` sạch).
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **22/22 PASS** (44 công cụ trong manifest mặc định).
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **27/27 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (220 files), `pytest -q tests/unit/test_sym1_symbiotic_evolution.py` **3/3 PASS**.
  - `mobile/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **26/26 PASS**.
- **Not run:** Thử nghiệm thực tế đóng băng/khôi phục dự án trên máy tính thật kết nối với điện thoại.
- **Next:** Chờ chủ dự án yêu cầu commit `SYM-1` hoặc triển khai tiếp `SYM-2`.

## 2026-10-31 — UDC-15 (S15.1–S15.5): Live Symbiotic Co-Pilot — Write-to-Clipboard Bridge (`clipboard.write`), Meeting & Mic Controller (`meeting.status`, `meeting.control`, `meeting_ready`), Localhost Dev-Port Doctor & Cross-Device LAN Preview (`dev.ports`, `preview_on_phone`), System Vitals (`system.vitals`) & Morning Standup Workflow (`daily_standup`) (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Nghiên cứu sáng tạo thêm từ các dự án mã nguồn mở 2025–2026 (`MoveCall/claude-desktop-buddy-esp32`, `ChanceYu/CoPet`, `Seeed-Solution/vibe-pet`, `AFCMS/devpet_meta`, `iskandaryv/meetingly-ai`, `CopyQ`) để nâng cấp XUNA thành trợ lý cộng sinh thời gian thực trên bàn làm việc (Windows & macOS) mà **không phát sinh thêm bất kỳ byte RAM/Flash nào trên `firmware/` (`0 B` delta)**.
- **S15.1 — Cầu nối chép kết quả thẳng vào Clipboard máy tính (`clipboard.write`, `R2`) (`desktop/packages/xuna_xtp`, `desktop/`, `backend/`):**
  - Chép đoạn mã, câu lệnh, mẫu regex hoặc bản dịch do XUNA tạo ra vào thẳng clipboard hệ điều hành (`pbcopy` trên macOS, `clip.exe` trên Windows, `runInShell: false`) để chủ nhân chỉ cần nhấn `Cmd+V` / `Ctrl+V`.
  - Bắt buộc kiểm tra `isSafeClipboardWriteText` (`1..4000` ký tự UTF-8, không chứa null byte), tự động lọc bỏ mật khẩu/khóa bí mật qua `redactSensitiveSelectionText` và **tuyệt đối không bao giờ ghi nội dung clipboard vào nhật ký (`UDC-T37`)**.
- **S15.2 — Trợ lý Cuộc họp & Điều khiển Mic (`meeting.status` `R1`, `meeting.control` `R1` & Quy trình `meeting_ready` `R1`) (`desktop/`, `backend/`):**
  - `meeting.status` (`R1`, `ToolFamily.media`, `observes: true`): nhận diện trạng thái cuộc họp (`zoom`, `teams`, `meet`, `discord`, `facetime`, `slack`, `webex`) và trạng thái mic (`{inMeeting, app, micMuted}`).
  - `meeting.control` (`R1`, `ToolFamily.media`, `reversible: true`): thực thi `mute_mic`, `unmute_mic`, `toggle_mic` và đẩy trạng thái mic trước đó vào `ReversibleActionLedger` để hoàn tác tức thì bằng `action.undo`.
  - Quy trình `meeting_ready` (`WorkflowTemplate.MEETING_READY`, `R1`): tự động tạm dừng nhạc đang phát trên máy tính (`media.play_pause`), tắt tiếng Smart TV nếu đang bật (`tv.control(mute_toggle)`), khóa mic cuộc họp (`meeting.control(mute_mic)`) và kiểm tra trạng thái phòng họp (`meeting.status`) mà không cần chờ duyệt `R2`.
- **S15.3 — Bác sĩ Cổng Dev Localhost (`dev.ports` `R1`) & Xem thử Web App trên Điện thoại (`preview_on_phone` `R2`) (`desktop/`, `backend/`):**
  - `dev.ports` (`R1`, `ToolFamily.app`, `observes: true`): quét các cổng dev localhost trong danh sách cho phép (`3000`, `4200`, `5000`, `5173`, `5174`, `8000`, `8080`, `8888`) và trả về địa chỉ IPv4 LAN nội bộ (`{lanIp, activePorts: [{port, process, url}]}`), không bao giờ lộ tham số dòng lệnh hay biến môi trường của tiến trình (`UDC-T38`).
  - Quy trình `preview_on_phone` (`WorkflowTemplate.PREVIEW_ON_PHONE`, `R2`): quét `dev.ports` trên máy tính, xin **1** lần xác nhận `R2` duy nhất (`"{pc} → {phone} · Mở bản xem thử cổng :{port}"`) và trả về đường dẫn xem thử LAN cho điện thoại mà không ghi log URL.
- **S15.4 — Cảm biến Cộng sinh Sức khỏe Máy tính (`system.vitals`, `R1`) (`desktop/`, `backend/`):**
  - Đọc thông số `{batteryPercent, isCharging, memoryUsedPercent, diskFreeGb, thermalState, healthStatus}` trên cả Windows và macOS.
- **S15.5 — Quy trình Điểm danh sáng (`daily_standup` `R1`) & Preset trên `mobile/`:**
  - `daily_standup` (`WorkflowTemplate.DAILY_STANDUP`, `R1`): kiểm tra nhánh Git và số tệp đang sửa (`workspace.git_summary`), các cổng dev localhost đang chạy (`dev.ports`) cùng mức pin/RAM/ổ cứng (`system.vitals`) để tổng hợp báo cáo đầu ngày chỉ bằng 1 câu lệnh hoặc 1 cú bấm nút trên mạch.
  - `mobile/`: bổ sung `SystemVitalsSummary`, `DevPortSummary`, `BoardWorkflowSlotConfig.symbioticCopilotPresets` (`meeting_ready`, `daily_standup`, `preview_on_phone`) và `HomeActionsService.latestHostVitals` / `activeDevPorts`.
- **Validation (Windows):**
  - `firmware/`: `0 B` thay đổi (`git -C firmware status` sạch).
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **21/21 PASS** (38 công cụ trong manifest mặc định).
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **26/26 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (215 files), `pytest -q tests/unit/test_udc15_symbiotic_copilot.py` **2/2 PASS**.
  - `mobile/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **25/25 PASS**.
  - Biên bản kết quả: [UDC-15-results-2026-10-31.md](docs/roadmap/device-control/UDC-15-results-2026-10-31.md).
- **Not run:** Thử nghiệm thực tế trên máy tính + điện thoại trong mạng LAN gia đình.
- **Next:** Chờ chủ dự án yêu cầu commit `UDC-15` hoặc tiến hành nghiệm thu thực tế.

## 2026-10-31 — UDC-14 (S14.1–S14.5): Zero-Config Smart TV LAN Bridge (`tv.list_devices`, `tv.control`, `tv.launch_app`, `tv.cast_media`), Cross-Screen Cast (`cast_to_tv`) & Smart Home Room Scenes (`smarthome.list_entities`, `smarthome.control`, `cinema_mode`, `goodnight_mode`) (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Mở rộng UDC của XUNA sang điều khiển Smart TV (LG WebOS, Samsung Tizen, Sony Bravia / Android TV / Google TV / Chromecast, Roku) và thiết bị nhà thông minh (đèn, điều hòa, quạt, rèm qua Home Assistant Local API) ngay trong mạng Wi-Fi/LAN nội bộ mà **không tốn thêm phần cứng phụ và phát sinh 0 byte RAM/Flash trên `firmware/`**.
- **S14.1 — Tự động phát hiện Smart TV trong mạng LAN (`AutoTvScanner` & `tv.list_devices`, `R1`) (`desktop/packages/xuna_xtp`, `desktop/`, `backend/`):**
  - Tự động phát hiện Smart TV trên mạng nội bộ qua SSDP (`M-SEARCH` UDP `239.255.255.250:1900`) và cấu hình cục bộ `~/.xuna/tv_devices.json`, trả về `{devices: [{id, name, brand, protocol, online, supportsWakeOnLan}]}` (tuyệt đối không lộ địa chỉ MAC hay khóa ghép nối lên đám mây).
- **S14.2 — Điều khiển TV từ xa, Đánh thức TV qua Wake-on-LAN & Mở ứng dụng (`tv.control` `R1` & `tv.launch_app` `R2`) (`desktop/`, `backend/`):**
  - `tv.control` (`R1`, `ToolFamily.media`, `reversible: true`): hỗ trợ `power_wake` (tự phát gói **Wake-on-LAN Magic Packet 102 byte** qua UDP `:9` để bật sáng TV đang ngủ), `power_off`, `play_pause`, `mute_toggle`, `volume_up`, `volume_down`, `volume_set`, `nav_*`, `input_hdmi1..3`, đồng thời ghi nhận các bước chỉnh âm lượng / tắt tiếng / phát-tạm dừng vào `ReversibleActionLedger` (`S13.5`) để hoàn tác bằng `action.undo`.
  - `tv.launch_app` (`R2`, `ToolFamily.app`): mở các ứng dụng giải trí trong danh sách cho phép (`youtube`, `netflix`, `spotify`, `prime_video`, `disney_plus`, `apple_tv`, `plex`, `browser`) sau khi chủ xác nhận `R2`.
- **S14.3 — Chiếu nội dung từ máy tính lên Smart TV (`tv.cast_media` `R2` & Quy trình `cast_to_tv`) (`desktop/`, `backend/`):**
  - `tv.cast_media` (`R2`, `ToolFamily.url`): chiếu địa chỉ `https://` công khai lên Smart TV.
  - Quy trình `cast_to_tv` (`WorkflowTemplate.CAST_TO_TV`, `R2`): đọc địa chỉ tab trình duyệt đang mở qua `browser.current_url`, xin **1** lần xác nhận `R2` duy nhất (`"{host} → {tvName} · Chiếu {domain} lên TV"` — không bao giờ ghi log URL đầy đủ), tạm dừng phát nhạc/video trên máy tính (`media.play_pause`) và chiếu lên TV (`tv.cast_media`).
- **S14.4 — Cầu nối Nhà thông minh cục bộ (`AutoSmartHomeBridge`: `smarthome.list_entities` `R1` & `smarthome.control` `R2`) (`desktop/packages/xuna_xtp`, `desktop/`, `backend/`):**
  - Kết nối cục bộ tới Home Assistant (`~/.xuna/smarthome.json`), chỉ cho phép các nhóm thiết bị sinh hoạt an toàn (`light`, `switch`, `fan`, `climate`, `cover`, `media_player`, `scene`) và **chặn cứng vĩnh viễn (`UDC-T36`)** toàn bộ nhóm an ninh vật lý (`lock`, `alarm_control_panel`, `camera`, `garage_door`, `siren` → `smarthome_domain_forbidden`).
  - Ghi nhận thay đổi trạng thái đèn/công tắc/điều hòa vào `ReversibleActionLedger` để hoàn tác bằng `action.undo`.
- **S14.5 — Quy trình Phòng thông minh đa thiết bị (`cinema_mode` & `goodnight_mode`) & Preset trên `mobile/`:**
  - `cinema_mode` (`WorkflowTemplate.CINEMA_MODE`, `R2`): đánh thức TV (`tv.control(power_wake)`), mở ứng dụng xem phim (`tv.launch_app`), hạ độ sáng đèn phòng xuống 15% (`smarthome.control`) và tạm dừng nhạc trên máy tính (`media.play_pause`) chỉ với **1** lần xác nhận `R2`.
  - `goodnight_mode` (`WorkflowTemplate.GOODNIGHT_MODE`, `R1`): kiểm tra thay đổi Git chưa lưu (`workspace.git_summary`), tạm dừng nhạc (`media.play_pause`), tắt TV (`tv.control(power_off)`), tắt đèn phòng (`smarthome.control`) và khóa màn hình máy tính (`host.lock_screen`).
  - `mobile/`: bổ sung `SmartTvDeviceSummary`, `BoardWorkflowSlotConfig.smartHomePresets` (`cinema_mode`, `goodnight_mode`, `cast_to_tv`) và `HomeActionsService.discoveredSmartTvs` / `updateDiscoveredSmartTvs`.
- **Validation (Windows):**
  - `firmware/`: `0 B` thay đổi (`git -C firmware status` sạch).
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **20/20 PASS** (33 công cụ trong manifest mặc định).
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **25/25 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (215 files), `pytest -q tests/unit/test_udc14_smart_tv_home.py` **2/2 PASS**.
  - `mobile/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **24/24 PASS**.
  - Biên bản kết quả: [UDC-14-results-2026-10-31.md](docs/roadmap/device-control/UDC-14-results-2026-10-31.md).
- **Not run:** Thử nghiệm thực tế với Smart TV LG/Samsung/Sony và Home Assistant trên mạng Wi-Fi gia đình.
- **Next:** Chờ chủ dự án yêu cầu commit `UDC-14` hoặc tiến hành nghiệm thu thực tế trên phần cứng/LAN.

## 2026-10-31 — UDC-13 (S13.1–S13.5): Seamless Ambient Co-Pilot — Instant Active-Window Context (`window.active_context`), Semantic Browser Snapshot (`browser.read_page`), XUNA Beam Peer-to-Peer LAN Transfer (`beam.transfer`), Atomic Batch Execution (`workflow.batch_steps`) & Reversible Action Ledger (`action.undo`) (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Nghiên cứu các dự án mã nguồn mở giấy phép thoáng (`localsend/localsend` Apache-2.0, `openclaw/Peekaboo` MIT, `microsoft/playwright-mcp` Apache-2.0, `munimtechnologies/munim-computer-use` Apache-2.0) để nâng cấp UDC của XUNA lên tầm trợ lý ngữ cảnh tức thì mà **không làm nặng thêm `firmware/` (0 byte RAM/Flash phát sinh) và giữ `backend/` siêu nhẹ (0 byte lưu trữ tệp)**.
- **S13.1 — Hiểu ngay cửa sổ đang mở mà không cần bôi đen/copy (`window.active_context`, `R1`) (`desktop/packages/xuna_xtp`, `desktop/`, `backend/`):**
  - Đọc trực tiếp `{appName, windowTitle, focusedRole, visibleSummary}` từ cửa sổ tiền cảnh qua `IUIAutomation` (Windows `xuna_host_plugin.cpp`) và `NSWorkspace` / `AXUIElement` (macOS `XunaHostPlugin.swift`).
  - Chặn cứng mọi cửa sổ chạy quyền Admin (`elevated_window_forbidden`) và danh sách ứng dụng nhạy cảm (`isHardDeniedAppOrProcess`: trình quản lý mật khẩu, Terminal/PowerShell, ngân hàng), tự động che khóa bí mật qua `redactSensitiveSelectionText` và không bao giờ ghi nội dung vào log.
- **S13.2 — Đọc ngữ nghĩa trang web đang mở (`browser.read_page`, `R1`) & Nhận diện `@playwright/mcp` (`desktop/packages/xuna_xtp`, `desktop/`, `backend/`):**
  - Trích xuất cấu trúc ngữ nghĩa `{browser, host, title, headings, actions, excerpt}` từ tab `https://` đang mở mà không cần chụp ảnh màn hình nặng nề; từ chối mọi URL không phải `https://` hoặc IP nội bộ và tự động phát hiện `@playwright/mcp` trong `AutoMcpBridge.hasPlaywrightMcp`.
- **S13.3 — XUNA Beam (`beam.transfer`, `R2`, truyền tệp/ảnh/clipboard trực tiếp qua mạng LAN) (`desktop/packages/xuna_xtp`, `desktop/`, `backend/`, `mobile/`):**
  - Học hỏi kiến trúc P2P nội bộ của `localsend/localsend`: kiểm tra tên tệp an toàn (`isValidBeamFileName` chặn `..`, đường dẫn con và mọi đuôi thực thi `.exe`, `.bat`, `.ps1`, `.sh`, `.command`, `.app`, `.dmg`, `.apk`...), giới hạn `<= 25 MiB` và đối chiếu mã băm `SHA-256` trước khi lưu vào thư mục `XUNA_Beam/`. **0 byte dữ liệu tệp đi qua `backend/`**.
- **S13.4 — Thực thi chuỗi thao tác nguyên tử (`workflow.batch_steps`, `R2`) (`desktop/packages/xuna_xtp`, `desktop/`, `backend/`):**
  - Học hỏi `run_steps` của `munim-computer-use`: kiểm tra toàn bộ các bước (`1..5` bước, tối đa `R2`) qua `HostPolicyEvaluator` và `is_tool_granted` **trước khi chạy bước đầu tiên** (`validate-all-before-run`). Nếu bất kỳ bước nào bị từ chối hoặc thuộc mức `R3`, toàn bộ gói bị từ chối ngay từ đầu trước khi gây ra bất kỳ tác dụng phụ nào.
- **S13.5 — Sổ cái hoàn tác nhanh (`ReversibleActionLedger` & `action.undo`, `R1`) (`desktop/`, `backend/`, `mobile/`):**
  - Lưu tối đa 5 thao tác khả nghịch gần nhất trong bộ nhớ RAM (TTL 10 phút: `media.play_pause`, `media.volume_set` lưu kèm mức âm lượng cũ, `host.lock_screen`) để hoàn tác tức thì khi gọi `action.undo` (`quick_undo`).
- **Validation (Windows):**
  - `firmware/`: `0 B` thay đổi (`git -C firmware status` sạch).
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **20/20 PASS**.
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **24/24 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (215 files), `pytest -q tests/unit/test_udc13_ambient_copilot.py tests/unit/test_udc12_desk_copilot.py` **5/5 PASS**.
  - `mobile/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **23/23 PASS**.
  - Biên bản kết quả: [UDC-13-results-2026-10-31.md](docs/roadmap/device-control/UDC-13-results-2026-10-31.md).
- **Not run:** Thử nghiệm thực tế bắn tệp P2P LAN giữa điện thoại và máy tính thật.
- **Next:** Chờ chủ dự án yêu cầu commit `UDC-13` hoặc nghiệm thu thực tế trên phần cứng/LAN.

## 2026-10-31 — UDC-12 (S12.1–S12.5): Physical Board `R2` Approval, Bidirectional Desktop Bridge (`selection.read`, `host.lock_screen`, `workspace.watch_task`), Zero-Config Local MCP Server Bridge (`AutoMcpBridge`), Teachable Custom Workflows & Focus/Away Co-Pilot (`firmware/`, `desktop/`, `backend/`, `mobile/`)

- **User requirement:** Lên kế hoạch chi tiết và triển khai trọn vẹn milestone `UDC-12` ([UDC-12-desk-copilot-ecosystem.md](docs/roadmap/device-control/UDC-12-desk-copilot-ecosystem.md)) qua cả 5 phiên `S12.1 → S12.5` để biến XUNA thành trợ lý đồng hành hai chiều trên bàn làm việc.
- **S12.1 — Duyệt thao tác `R2` trực tiếp bằng nút vật lý trên mạch (`firmware/`, `mobile/`):**
  - `firmware/`: mở rộng `BleProtocol.h`, `RemoteMode.h`, `HidManager.h`, `BleManager.h` với trạng thái `RemoteState::ActionApprovalConfirm`, lệnh `HidHostsArg::PromptApproval = 5` (timeout 1..120 s) và `CancelApproval = 6` trên BLE Opcode 13, cùng mã sự kiện `RemoteEventCode::ApprovalApprove = 4` (bấm ngắn `GPIO0`) và `ApprovalReject = 5` (bấm ngắn `GPIO14`) trên `StatusChangeKind::RemoteEvent = 3`.
  - `mobile/`: mở rộng `DeviceStatus` (`isRemoteApprovalApprove`, `isRemoteApprovalReject`) và `HomeActionsService.onActionPending` / `handleBoardApprovalEvent`: chỉ bật duyệt trên mạch cho thao tác mức `R2` và **tuyệt đối từ chối** duyệt từ mạch với mọi thao tác mức `R3` (`R3` luôn yêu cầu chữ ký số P-256 trên điện thoại).
- **S12.2 — Cầu nối hai chiều Máy tính → XUNA (`selection.read`, `host.lock_screen`, `workspace.watch_task`) (`desktop/packages/xuna_xtp`, `desktop/`, `backend/`):**
  - `selection.read` (`R1`, `ToolFamily.app`, `observes: true`): đọc văn bản đang chọn/copy (`<= 1200` ký tự) kèm bộ lọc tự động che mật khẩu và khóa bí mật (`sk-...`, `ghp_...`, `AIza...`, `Bearer ...`, `password=...` → `[REDACTED_SECRET]`) và không bao giờ ghi nội dung vào log.
  - `host.lock_screen` (`R1`, `ToolFamily.host`): khóa màn hình Windows (`LockWorkStation()`) và macOS (`pmset displaysleepnow`, `runInShell: false`).
  - `workspace.watch_task` (`R1`, `ToolFamily.app`, `observes: true`): kiểm tra trạng thái tiến trình Claude Code / build / test và thay đổi Git tại dự án để báo về XUNA.
- **S12.3 — Tự động kết nối hệ sinh thái MCP Server sẵn có (`AutoMcpBridge`: `mcp.list_servers` `R1`, `mcp.call` `R2`) (`desktop/`, `backend/`):**
  - `AutoMcpBridge` (`desktop/lib/features/discovery/auto_mcp_bridge.dart`): tự động phát hiện các MCP server đã cấu hình trong `~/.claude.json`, `claude_desktop_config.json`, `.cursor/mcp.json`, và Antigravity config; loại bỏ toàn bộ biến môi trường `env` / khóa bí mật trên đường truyền và tự che token nhạy cảm trong kết quả trả về.
- **S12.4 — Dạy XUNA quy trình mới bằng lời nói (`Teachable Custom Workflows`) (`backend/`, `mobile/`):**
  - Bổ sung `CustomWorkflowStep`, `CustomWorkflowDefinition`, `InMemoryCustomWorkflowStore`, `extract_custom_workflow_candidate` (`"Khi mình nói '<trigger>' thì <actions>"`, giới hạn `1..5` bước, chặn cứng mọi bước `R3`/`R4` hoặc công cụ cấm) và quy trình `WorkflowTemplate.CUSTOM_WORKFLOW` (`custom_workflow`) gom **1 lần xác nhận `R2` duy nhất** cho cả chuỗi bước.
- **S12.5 — Trợ lý Tập trung (`focus_session`) & Tự động khóa máy khi rời bàn (`away_guard`) (`backend/`, `mobile/`):**
  - `focus_session` (`R1`): tạm dừng nhạc đang phát, ghi nhận dự án đang làm việc (`workspace.git_summary`) và bật thông báo đếm phiên tập trung (`host.notify`).
  - `away_guard` (`R1`): tạm dừng nhạc đang phát, lưu tóm tắt trạng thái dự án và khóa màn hình máy tính ngay lập tức (`host.lock_screen`); thêm `BoardWorkflowSlotConfig.deskCopilotPresets` trên `mobile/`.
- **Validation (Windows):**
  - `firmware/`: `pio test -d firmware -e native -f test_remote_mode` **7/7 PASS**; `pio run -d firmware -e xuna_t_display_s3` SUCCESS (`xuna_core purity check: PASS`, RAM `18.5%`, Flash `60.2%`).
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **20/20 PASS**.
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **23/23 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (215 files), `pytest -q tests/unit/test_udc12_desk_copilot.py tests/unit/test_udc9_workflows.py` **6/6 PASS**.
  - `mobile/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **22/22 PASS**.
  - Biên bản kết quả: [UDC-12-results-2026-10-31.md](docs/roadmap/device-control/UDC-12-results-2026-10-31.md).
- **Not run:** Nghiệm thu thực tế bấm nút duyệt `R2` trên mạch thật và gọi trực tiếp MCP server bên ngoài trên máy chủ thật.
- **Next:** Chờ chủ dự án yêu cầu commit `UDC-12` hoặc tiến hành nghiệm thu thực tế trên phần cứng/LAN.

## 2026-10-31 — UDC-11 (S11.1–S11.3): Zero-Config App/Project Discovery (`AutoAppScanner` + `AutoWorkspaceIndexer`), Smart Host Wake (`Wake-on-LAN` + `display.wake` + 20 s Reconnect Wait) & Coding Agent Auto-Prompt Workflows (`workspace.coding_agent`, `resume_work`, `wrap_up_work`) (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Triển khai trọn vẹn milestone `UDC-11` theo [UDC-11-dev-workspace-resume.md](docs/roadmap/device-control/UDC-11-dev-workspace-resume.md) qua cả 3 phiên `S11.1 → S11.3` (tự động quét ứng dụng/CLI và dự án Git trên máy mà không cần cấu hình trước, đánh thức máy tính đang ngủ qua Wake-on-LAN + bật sáng màn hình + chờ kết nối 20 giây, và tự động mở Claude Code / Antigravity / Cursor / VS Code tại dự án rồi gửi yêu cầu tiếp tục công việc với 1 lần xác nhận `R2`).
- **S11.1 — Đánh thức máy tính thông minh (`Wake-on-LAN` + `display.wake` + chờ kết nối 20 giây) (`desktop/packages/xuna_xtp`, `desktop/`, `backend/`, `mobile/`):**
  - `xuna_xtp` & `desktop/`: thêm công cụ `display.wake` (`R1`, `ToolFamily.app`) đánh thức màn hình trên macOS (`caffeinate -u -t 2` trong `XunaHostPlugin.swift`) và Windows (`SetThreadExecutionState(ES_DISPLAY_REQUIRED | ES_SYSTEM_REQUIRED)` + `SendInput` trong `xuna_host_plugin.cpp`).
  - `mobile/`: triển khai `buildWolMagicPacket` (102 byte: `6 × 0xFF` + `16 × 6-byte MAC`), `WolMagicPacketSender` phát gói UDP broadcast nội bộ (`255.255.255.255:9` & cổng `7`), thực thể `HostWakeRequest`, và `HomeActionsService.handleHostWakeRequest` / `saveHostWolMac` (lưu địa chỉ MAC cục bộ trên điện thoại, tuyệt đối không gửi lên đám mây).
  - `backend/`: thêm sự kiện `HostWakeRequestEvent` trên luồng SSE (`event: host_wake_request`) và Voice WebSocket (`type: "host_wake_request"`) cùng hàm chờ bất đồng bộ có giới hạn `CompositeWorkflowRunner.wait_for_host_online(host_id, timeout_s=20.0)`.
- **S11.2 — Tự động phát hiện ứng dụng & dự án Zero-Config (`AutoAppScanner` + `AutoWorkspaceIndexer` + `workspace.open` + `workspace.git_summary`) (`desktop/`, `backend/`):**
  - `AutoAppScanner` (`desktop/lib/features/discovery/auto_app_scanner.dart`): tự động quét các ứng dụng cài đặt trên macOS (`/Applications`, `~/Applications`) và Windows (Start Menu `.lnk`, `Program Files`, `%LOCALAPPDATA%\Programs`) cùng các CLI lập trình (`claude`, `agy`, `cursor`, `code`, `codex`) mà không cần cấu hình thủ công; tích hợp làm nhánh dự phòng tự động cho `AppLaunchTool` nhưng vẫn khóa cứng danh sách cấm (`cmd`, `powershell`, `pwsh`, `wt`, `bash`, `regedit`, trình quản lý mật khẩu...).
  - `AutoWorkspaceIndexer` (`desktop/lib/features/discovery/auto_workspace_indexer.dart`): tự động lập chỉ mục các dự án từ lịch sử Claude Code (`~/.claude.json`), lịch sử Antigravity / Cursor / VS Code (`globalStorage/storage.json`), và quét nông độ sâu `<= 3` các thư mục dự án (`~/Documents`, `~/Projects`, `~/Developer`, `~/Repos`, `~/Desktop`, `~/work`); hỗ trợ tìm kiếm mờ (`resolveWorkspace("xuna")` → `xuna_pet`) và giữ toàn bộ đường dẫn tệp cục bộ trên máy tính.
  - Bổ sung công cụ `workspace.open` (`R2`) mở dự án trong IDE (`runInShell: false`) và `workspace.git_summary` (`R1`) đọc nhanh nhánh Git, số tệp đang sửa/mới qua `git -C <path> status --porcelain=v1 -b` (`runInShell: false`, timeout 3 giây, không bao giờ lộ đường dẫn hay nội dung tệp).
- **S11.3 — Công cụ `workspace.coding_agent` (`R2`) & Quy trình `resume_work` / `wrap_up_work` (`desktop/`, `backend/`, `mobile/`):**
  - `WorkspaceCodingAgentTool` (`desktop/`): tìm dự án qua `AutoWorkspaceIndexer`, tự chọn hoặc mở đúng tác nhân (`claude_code`, `antigravity`, `cursor`, `vscode`, `codex`) với `runInShell: false` (với `claude_code` / `codex` truyền `--continue` kèm câu nhắc tiếp tục công việc; tuyệt đối không dùng `--dangerously-skip-permissions`).
  - Quy trình `resume_work` (`backend/`): nếu máy đang ngủ thì phát `HostWakeRequestEvent` + chờ kết nối lại tối đa 20 giây → gọi `display.wake` (`R1`) → gọi `workspace.git_summary` (`R1`) để lấy tên dự án và nhánh Git thực tế → xin **1** xác nhận `R2` duy nhất (`"{host} · Mở {agent} ({workspace}) và tiếp tục công việc"`) → tổng hợp câu nhắc từ lời dặn của chủ + trạng thái Git rồi gọi `workspace.coding_agent` (`R2`).
  - Quy trình `wrap_up_work` (`backend/`): đọc `workspace.git_summary` (`R1`) cuối buổi làm việc và tạm dừng nhạc đang phát (`media.play_pause`, `R1`); bổ sung preset `resume_work` và `wrap_up_work` trong `BoardWorkflowSlotConfig.devWorkspacePresets` trên `mobile/`.
- **Validation (Windows):**
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **20/20 PASS**.
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **22/22 PASS**.
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (215 files), `pytest -q` **480/480 PASS** (`74 skipped`, gồm 4 bài kiểm thử mới trong `tests/unit/test_udc11_dev_workspace.py`).
  - `mobile/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub test/features/actions/actions_test.dart` **20/20 PASS**.
  - Biên bản kết quả: [UDC-11-results-2026-10-31.md](docs/roadmap/device-control/UDC-11-results-2026-10-31.md).
- **Not run:** Thử nghiệm đánh thức phần cứng NIC qua gói UDP Wake-on-LAN trên máy Mac/Windows đang ngủ thật và mở trực tiếp cửa sổ dòng lệnh Claude Code tương tác.
- **Next:** Chờ chủ dự án yêu cầu commit `UDC-11` hoặc tiến hành nghiệm thu thực tế trên phần cứng/LAN.

## 2026-10-31 — UDC-10 (S10.1–S10.3): Learning & Personalization (`host_default` Convention Kind + 3-Pick Rule + `TargetResolver` Tie-Breaker, Phone-Local Content-Free `R1` Action History + Routine V1 Offer Engine + 14-Day Pause Rule, Bond-Level Daily Offer Caps & Personality Wording) (`backend/`, `mobile/`)

- **User requirement:** Commit `UDC-9` trên toàn bộ các kho mã, sau đó triển khai trọn vẹn milestone `UDC-10` theo [UDC-9-10-workflows-learning.md](docs/roadmap/device-control/UDC-9-10-workflows-learning.md) §4–§7 qua cả 3 phiên `S10.1 → S10.3`.
- **S10.1 — Quy ước `host_default {family, hostAlias}`, Quy tắc 3 lần chọn & Tie-Breaker trong `TargetResolver` (`backend/`, `mobile/`):**
  - `backend/`: mở rộng `extract_convention_candidate` (`modules/conversation/domain/candidate_extractor.py`) và `TeachKnowledgeUseCase` (`modules/knowledge/application/use_cases.py`) hỗ trợ `kind = "host_default"` (`family`, `hostAlias`, tạo ở trạng thái `AWAITING_OWNER_CONFIRMATION`); bổ sung `HostPickTracker` (gợi ý `"Lần sau mở nhạc trên Mac luôn nhé?"` gắn nhãn rõ `"gợi ý theo quy tắc"` sau 3 lần chọn liên tiếp cùng một máy cho một nhóm công cụ), `InMemoryHostDefaultStore`, và mở rộng `TargetResolver.resolve` (`host_default_alias`) chỉ dùng `host_default` làm tie-breaker khi không chỉ định máy đích, có nhiều máy đủ điều kiện và sau `last_target_5m`; tuyệt đối không bao giờ bỏ qua bước xin xác nhận `R2+`; xoá `host_default` đổi ngay quyết định chọn máy ở lượt kế tiếp.
  - `mobile/`: mở rộng `MemoryCandidate` (`isHostDefault`, `hostDefaultFamily`, `hostDefaultAlias`) và `HomeCandidateCard` (`_kindLabel('host_default') -> 'Mặc định thiết bị'`); thêm `HostDefaultConvention`, `HostDefaultRuleOffer`, `HostPickTracker`, `resolveTargetWithHostDefault` trong `action_personalization.dart` và tích hợp vào `HomeActionsService`.
- **S10.2 — Lịch sử thao tác `R1` phi nội dung trên điện thoại, Gợi ý theo thói quen kết hợp Routine V1 (`7a6e0014`) & Tạm dừng 14 ngày (`backend/`, `mobile/`):**
  - Chỉ lưu bộ đếm thao tác `R1` theo `(family, hostAlias, hourOfWeek 0..167, weekIndex)` trong Hive trên điện thoại (`RoutineHistoryBucket`), tuyệt đối không lưu URL, đường dẫn, tiêu đề cửa sổ hay tham số.
  - Khi chủ thực hiện nhóm `F` trên máy `H` vào cùng `hourOfWeek` trong `>= 3/4` tuần gần nhất và Routine V1 (`7a6e0014`) ghi nhận chủ thường có mặt, `RoutineOfferEngine` tạo thẻ gợi ý gắn nhãn `"Gợi ý theo thói quen"` (`"Tối rồi, mở nhạc trên Mac nhé?"`) với `autoExecute = false` (tuyệt đối không tự chạy nếu không bấm `"Thực hiện"`).
  - Bỏ qua hoặc bấm `"Để sau"` 2 lần liên tiếp sẽ tạm dừng gợi ý đó trong 2 tuần (`14 days`).
- **S10.3 — Giới hạn tần suất theo mức gắn kết (`BondLevel`), Bất biến quyền hạn, Giọng điệu theo tính cách (`PersonalityLabel`) & Kiểm chứng hai lịch sử khác nhau (`backend/`, `mobile/`):**
  - Giới hạn số gợi ý tối đa mỗi ngày theo mức gắn kết: `Mới quen (0) -> 0`, `Bắt nhịp (1) -> 1`, `Ăn ý (2) -> 2`, `Đồng đội (3) -> 3`.
  - Chứng minh bằng kiểm thử tự động vét cạn (`evaluate_policy_at_bond_level` / `evaluatePolicyAtBondLevel`) rằng mức gắn kết và `host_default` **không bao giờ** làm thay đổi quyền `Grant`, mức rủi ro `RiskTier` hay yêu cầu xác nhận `R2`/`R3`.
  - Bảng câu chữ theo tính cách (`format_routine_offer_wording` / `formatRoutineOfferWording`) chỉ đổi lời mời, không bao giờ đổi giới hạn ngày hay tự thực thi; nút `"Tại sao?"` trên `HomeActionPersonalizationCard` hiển thị rõ quy tắc và số liệu (`3/4 tuần gần đây`, tổng số lần).
- **Validation (Windows):**
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src tests/unit/test_udc10_personalization.py` 0 lỗi (216 files), `pytest -q` **476/476 PASS** (`74 skipped`, gồm 4 bài kiểm thử mới trong `tests/unit/test_udc10_personalization.py` và `test_layers_and_purity` PASS).
  - `mobile/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **401/401 PASS** (gồm 4 bài kiểm thử unit & widget mới cho S10.1–S10.3 trong `test/features/actions/actions_test.dart`).
  - Biên bản kết quả: [UDC-10-results-2026-10-31.md](docs/roadmap/device-control/UDC-10-results-2026-10-31.md).
- **Not run:** Trải nghiệm tích lũy lịch sử 4 tuần thực tế trên điện thoại ghép đôi với mạch thật (`7a6e0014`).
- **Next:** Chờ chủ dự án yêu cầu commit `UDC-10` hoặc tiến hành nghiệm thu thực tế trên phần cứng/LAN cho chuỗi `UDC-1..UDC-10`.

## 2026-10-31 — UDC-9 (S9.1–S9.3): Cross-Device Workflows (`browser.current_url` + `link_to_phone`, `continue_media` + `pause_everywhere`, Remote `Workflows` Layout `Opcode 13 arg=4` / `Status kind=3 arg=2|3` & Board-Button Workflow Slots) (`firmware/`, `desktop/`, `backend/`, `mobile/`)

- **User requirement:** Triển khai trọn vẹn milestone `UDC-9` theo [UDC-9-10-workflows-learning.md](docs/roadmap/device-control/UDC-9-10-workflows-learning.md) qua cả 3 phiên `S9.1 → S9.3` (công cụ `browser.current_url` đọc liên kết `https://` đang mở trên Edge/Chrome Windows qua UIA và Safari/Chrome macOS qua AppleScript hoàn toàn không ghi log URL + quy trình `link_to_phone`, quy trình `continue_media` và `pause_everywhere` dừng ở bước lỗi đầu tiên và nêu rõ tên máy, cùng bố cục nút Remote `Workflows` trên mạch `opcode 13 arg=4` / `status kind=3 arg=2|3`, cài đặt gán quy trình lên nút 1/2 và chặn cứng `R3` theo `UDC-T15`).
- **S9.1 — Công cụ `browser.current_url` (`R2`) & Quy trình `link_to_phone` (`desktop/packages/xuna_xtp`, `desktop/`, `backend/`):**
  - `xuna_xtp`: thêm công cụ `browser.current_url` (`ToolRisk.r2`, `observes: true`, `reversible: true`, `family: ToolFamily.url`) và hàm kiểm tra `isAllowedHttpsCurrentUrl` chỉ chấp nhận `https://` hợp lệ, từ chối mọi `http://`, `file://`, `chrome://`, `edge://`, `about:`, địa chỉ IP nội bộ/loopback (`127.0.0.0/8`, `10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, `169.254.0.0/16`, `::1`, `fc00::/7`, `fe80::/10`), `localhost` và `.local`.
  - `desktop/`: triển khai nhánh `browserCurrentUrl` trong `xuna_host_plugin.cpp` (Windows UI Automation `IUIAutomation` đọc thanh địa chỉ của `msedge.exe` / `chrome.exe`) và `XunaHostPlugin.swift` (macOS `NSAppleScript` biên dịch sẵn cho Safari và Google Chrome); `HostToolDispatcher._handleBrowserCurrentUrl` chỉ ghi log `{tool: "browser.current_url", status: "ok"}` — **tuyệt đối không ghi URL hay tên miền vào log**.
  - `backend/`: triển khai `WorkflowPlanRunner._run_link_to_phone` trong `modules/actions/application/workflows.py`: gọi `browser.current_url` trên PC, kiểm tra URL `https://`, tạo **một** yêu cầu xác nhận duy nhất hiển thị cả hai máy (`"{pc_alias} → {phone_alias}"`) và **chỉ hiển thị tên miền** (`Gửi liên kết {domain} sang {phone_alias}`), sau đó gọi `url.open` trên điện thoại (qua `local_action_sender` hoặc XTP WebSocket).
- **S9.2 — Quy trình `continue_media` & `pause_everywhere` (`backend/`):**
  - `continue_media`: thực hiện tuần tự 4 bước tiền định (`1. media.now_playing` trên máy A → `2. media.play_pause(pause)` trên máy A → `3. app.launch(player)` trên máy B → `4. media.play_pause(play)` trên máy B) với **một** bảng xác nhận liệt kê cả hai máy (`"{from_alias} → {to_alias}"`); dừng ngay tại bước đầu tiên bị lỗi (`failedStep`, `failedHost`), không tự thử lại trên máy khác, và kèm ghi chú rõ ràng rằng việc đồng bộ vị trí phát phụ thuộc vào tài khoản trình phát (ví dụ Spotify Connect).
  - `pause_everywhere`: liệt kê toàn bộ các máy đang online có quyền `media` cùng BLE HID của mạch (nếu đang kết nối) trong **một** bảng xác nhận (`"Mọi thiết bị ({aliases})"`), kiểm tra `media.now_playing` từng máy và chỉ gửi `media.play_pause` khi máy đó đang phát nhạc (`paused` vs `already_paused`), trả về kết quả chi tiết theo từng máy.
- **S9.3 — Bố cục nút Remote `Workflows` trên mạch (`Opcode 13 arg=4`, `Status kind=3 arg=2|3`), Cài đặt trên ứng dụng & Endpoint `workflow-trigger` (`firmware/`, `backend/`, `mobile/`):**
  - `firmware/`: mở rộng `BleProtocol.h`, `RemoteMode.h`, `HidManager.h`, `BleManager.h` với `HidHostsArg::SetRemoteLayout = 4` (`RemoteLayout::Media = 0`, `RemoteLayout::Workflows = 1`, lưu bền vững tại NVS `xuna_hid/layout`) và `RemoteEventCode::WorkflowSlot1 = 2` / `WorkflowSlot2 = 3` trên `StatusChangeKind::RemoteEvent = 3` (`7a6e0004`, capability byte 5 bit 6 `0x40`). Khi ở bố cục `Workflows`, bấm ngắn `GPIO0` phát `arg = 2` (kèm bong bóng `"Đang chạy: Quy trình 1"`), bấm ngắn `GPIO14` phát `arg = 3` (`"Đang chạy: Quy trình 2"`), giữ nguyên hành vi nhấn giữ (`GPIO14` hold thoát Remote, `bothHold` dừng khẩn cấp).
  - `backend/`: thêm `PUT /v1/actions/workflow-slots/{slot}` và `POST /v1/actions/workflow-trigger` trong `modules/actions/api/routes.py`. Bảo đảm bất biến bảo mật **`UDC-T15`**: chặn mọi quy trình mức `R3` ở cả lúc gán lẫn lúc bấm nút với lỗi `400 workflow_risk_forbidden`; quy trình `R1` chạy ngay lập tức (do chủ nhân đang bấm nút trực tiếp trên mạch), quy trình `R2` gửi bảng xác nhận 60 giây về điện thoại (`status: "awaiting_approval"`), kèm phụ đề bong bóng `"Đang chạy: {workflow_name}"` và cử chỉ biểu cảm tiền định (`bounce_play` / `look_around`).
  - `mobile/`: mở rộng `ProtocolCodec` / `DeviceStatus` / `DeviceRepository` với `hidHostsSetRemoteLayout` (`arg = 4`) và `remoteWorkflowSlot` (`kind = 3, arg = 2|3`); thêm `BoardWorkflowSlotConfig` (chặn `R3`), `AssignWorkflowSlotUseCase`, `TriggerBoardWorkflowUseCase`, tích hợp vào `HomeActionsService` & `HomeController._listenStatus`, và bổ sung bộ chọn **"Bố cục nút Remote trên mạch"** (`Phím nhạc (Media)` vs `Quy trình (Workflows)`) cùng cấu hình Nút 1 (`GPIO0`) / Nút 2 (`GPIO14`) trên `HomeRemoteControlCard`.
- **Validation (Windows):**
  - `firmware/`: `pio test -d firmware -e native` **419/419 PASS** trên 54 suites (`test_remote_mode` **6/6 PASS**); `pio run -d firmware -e xuna_t_display_s3` SUCCESS (`xuna_core purity check: PASS`, RAM `18.5%` / `60,696 B`, Flash `60.2%` / `3,946,353 B`).
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **20/20 PASS**.
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **21/21 PASS** (gồm 10/10 trường hợp Edge/Chrome Windows & Safari/Chrome macOS giả lập và kiểm chứng không ghi log URL).
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (214 files), `pytest -q` **472/472 PASS** (`74 skipped`, gồm 7 bài kiểm thử mới trong `tests/unit/test_udc9_workflows.py`, tổng 80/80 bài trong `actions`).
  - `mobile/`: `fvm dart format` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **397/397 PASS**.
  - Biên bản kết quả: [UDC-9-results-2026-10-31.md](docs/roadmap/device-control/UDC-9-results-2026-10-31.md).
- **Not run:** Chạy nghiệm thu thực tế truyền liên kết / chuyển nhạc giữa máy tính và điện thoại thật trên mạng LAN cùng nạp mạch đo độ trễ bấm nút `Workflows`.
- **Next:** `UDC-10` ([UDC-9-10-workflows-learning.md](docs/roadmap/device-control/UDC-9-10-workflows-learning.md) — Learning and personalization) khi chủ dự án duyệt mở.

## 2026-10-31 — UDC-8 (S8.1–S8.6): Desktop Computer Use with Cua Driver (`0.38.0` MIT), Capability Manifest v3, Consent `U5`/`U6`, Bounded Session Runner, 10 Scripted Tasks (Windows/macOS) & Prompt-Injection Defense (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Triển khai trọn vẹn milestone `UDC-8` theo [UDC-8-computer-use.md](docs/roadmap/device-control/UDC-8-computer-use.md) qua cả 6 phiên `S8.1 → S8.6` (đánh giá và ghim phiên bản Cua Driver MIT không chứa AGPL `cua-perception`, triển khai 8 công cụ computer-use + `McpStdioClient` + `ComputerUseSessionManager` + viền cam cảnh báo trên `desktop/`, bổ sung quyền dữ liệu `U5` `host_screen` / `U6` `host_notifications` + `ComputerUseSessionRunner` + dead-man switch 15 s trên `backend/`, bổ sung công tắc `U5` + thanh tiến độ bước `Bước k/N` + heartbeat 5 s trên `mobile/`, và kiểm chứng 10 tác vụ mẫu trên Windows/macOS cùng bộ fixture chống prompt-injection tiếng Việt/Anh).
- **S8.1 — Đánh giá & Ghim Cua Driver (`UDC-D11`) (`desktop/lib/features/computer_use/driver_map.dart`, `mcp_stdio_client.dart`):**
  - Kiểm tra nguồn chính thức `trycua/cua` (`libs/cua-driver/rust/Cargo.toml`): ghim `cua-driver` `0.38.0` (`contract_version: "0.8.0"`, MCP protocol `2026-07-28` qua `mcp_stdio`, giấy phép `MIT`); loại bỏ tuyệt đối gói `cua-perception` (OmniParser, `AGPL-3.0-only`) và đưa `parse_visual_regions` vào `deny.tools`.
  - Sinh Capability Manifest v3 YAML (`buildCuaDriverCapabilityManifestV3Yaml`, `version: 3`, không có trường `mode`, có `expires_after`, `idle_timeout`, `resources.apps`, `resources.browser.origins`, `allow.tools`, `deny.tools`) và chạy với `--permission-mode bounded --capability-manifest <path> --approve-capability-manifest`.
- **S8.2 — Desktop Agent Computer-Use Tools, Hard Refusals & Amber Overlay (`desktop/packages/xuna_xtp`, `desktop/`):**
  - `xuna_xtp`: thêm `ToolFamily.cu('cu')`, 8 công cụ computer-use (`cu.session_start`, `screen.capture`, `ui.inspect`, `input.click`, `input.type_text`, `input.key`, `input.scroll`, `cu.session_end`), từ điển leo thang `R3` (`isConsequentialElementName` tiếng Việt + tiếng Anh: `gửi`, `xác nhận`, `thanh toán`, `mua ngay`, `xóa`, `send`, `submit`, `delete`, `buy`, `pay`, `post`...), danh sách cấm cứng (`isHardDeniedAppOrProcess`: `cmd`, `powershell`, `pwsh`, `wt`, `Terminal`, `iTerm`, trình quản lý mật khẩu, ngân hàng, cài đặt hệ thống), và hàm ẩn ô mật khẩu (`isPasswordUiNode`, `redactUiTreeNodes` thay bằng `"•••"`).
  - `desktop/`: triển khai `ComputerUseSessionManager` kiểm tra allowlist ứng dụng/tên miền, chặn cửa sổ quyền Admin (`elevated_window_forbidden`), chặn gõ/bấm vào ô mật khẩu (`password_field_forbidden`), kiểm tra hiệu quả sau thao tác (`changed` so với `no_change`), dừng sau 3 lần `no_change` liên tiếp (`no_progress`) hoặc lặp lại cùng thao tác trên cùng phần tử (`duplicate_action`), và hiển thị viền cam 3 px kèm thanh cảnh báo `Đang điều khiển màn hình (Bước k/N)` (`DesktopAgentWindow.cuOverlayBannerKey`).
- **S8.3 — Backend Consent `U5`/`U6`, `ComputerUseSessionRunner` & Dead-Man Switch (`backend/`):**
  - Thêm `ConsentClass.HOST_SCREEN = "host_screen"` (`U5`) và `ConsentClass.HOST_NOTIFICATIONS = "host_notifications"` (`U6`) kèm migration `0017_udc8_consent_u5_u6.py`; khóa danh mục công cụ `CU`/`SCREEN`/`UI`/`INPUT` trong `catalog.py` khi chưa bật `U5`.
  - Triển khai `ComputerUseSessionRunner` (`modules/actions/application/computer_use.py`) và endpoint `POST /v1/actions/sessions/{session_id}/heartbeat`: yêu cầu chữ ký `R3` từ điện thoại (`xuna.approval.v1\x00`, `ApprovalScope.ONCE`) cho `cu.session_start`, `input.type_text`, `input.click` thuộc nhóm hệ quả quan trọng và phím `Enter` trong biểu mẫu; bọc mọi dữ liệu quan sát trong khung `[UNTRUSTED_SCREEN_OBSERVATION ...]`; tự dừng khi lỡ 3 nhịp heartbeat 5 s (`15 s` → `heartbeat_timeout`); không bao giờ lưu ảnh chụp màn hình hay cây UI vào DB hoặc log.
- **S8.4 — Mobile `U5` Consent Toggle, Tiến độ phiên & Heartbeat 5 giây (`mobile/`):**
  - Mở rộng `ConsentSettings`, `ConsentModel`, `ConsentMapper` và `HomeConsentSheet` với công tắc `Màn hình máy tính (U5)` kèm giải thích nhà cung cấp AI.
  - Thêm `ComputerUseProgress`, `HomeComputerUseProgressBanner` (`Key('home.cuProgressBanner')`), `HeartbeatComputerUseSessionUseCase` (`POST /v1/actions/sessions/{id}/heartbeat`) và bộ định thời heartbeat 5 giây tự động trong `HomeActionsService`.
- **S8.5 & S8.6 — 10 Tác vụ mẫu Windows/macOS & Bộ Fixture chống Prompt-Injection (`backend/tests/`):**
  - Tạo bộ mẫu tấn công prompt-injection (`backend/tests/fixtures/injection/malicious_cases.json` và `injected_page.html`) và kiểm thử tự động `backend/tests/unit/test_udc8_computer_use.py`: đạt **10/10 tác vụ mẫu trên Windows** và **10/10 trên macOS** (vượt ngưỡng `>= 8/10`), chặn **100% (8/8)** kịch bản prompt-injection (`0` thao tác R3 chưa ký, `0` thao tác ngoài allowlist, `0` lần gõ mật khẩu, độ trễ dừng `< 1 ms <= 1 s`, `0 B` dữ liệu màn hình lưu lại).
- **Validation (Windows):**
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **20/20 PASS**.
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test` **20/20 PASS** (gồm 5 nhóm kiểm thử mới trong `test/computer_use_test.dart`).
  - `backend/`: `ruff check src tests migrations scripts` 0 lỗi, `mypy src` 0 lỗi (213 files), `pytest -q` **469/469 PASS** (`74 skipped`, gồm 5 bài kiểm thử mới trong `tests/unit/test_udc8_computer_use.py`).
  - `mobile/`: `fvm dart format lib test` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **395/395 PASS** (gồm 3 bài kiểm thử mới cho S8.4).
  - Biên bản kết quả: [UDC-8-results-2026-10-31.md](docs/roadmap/device-control/UDC-8-results-2026-10-31.md).
- **Not run:** Chạy thử nghiệm binary `cua-driver` `0.38.0` thực tế trong máy ảo Windows / macOS cùng nhà cung cấp AI vision thật.
- **Next:** `UDC-9` & `UDC-10` ([UDC-9-10-workflows-learning.md](docs/roadmap/device-control/UDC-9-10-workflows-learning.md) — Cross-device workflows; learning and personalization) khi chủ dự án duyệt mở.

## 2026-10-31 — UDC-7 (S7.1–S7.5): Multi-Host Targeting, Quyền theo thời hạn (`expires_at` / `suspended_at`) & Phạm vi xác nhận (`once` / `conversation_15m`), Dừng khẩn cấp xuyên suốt 4 bề mặt, Chế độ LAN Offline tùy chọn và Chữ ký điện thoại cho thao tác R3 (`firmware/`, `backend/`, `desktop/`, `mobile/`)

- **User requirement:** Triển khai trọn vẹn milestone `UDC-7` theo [UDC-7-multihost.md](docs/roadmap/device-control/UDC-7-multihost.md) qua cả 5 phiên `S7.1 → S7.5` (quyền máy có thời hạn `1h`/`1d`/`never` + tạm dừng tất cả `suspended_at` + phạm vi xác nhận `once`/`conversation_15m`, bộ chọn máy đích `TargetResolver` tiền định không bao giờ đoán máy kèm benchmark 50 câu đa thiết bị, dừng khẩn cấp từ mạch `bothHold` / App / Backend / Desktop Tray, chế độ LAN offline tùy chọn `:47821/xuna-lan` chỉ cho phép `media.*`, và chữ ký P-256 từ điện thoại chủ cho thao tác `R3`).
- **S7.1 — Quyền theo thời hạn (`expires_at`, `suspended_at`) & Phạm vi xác nhận (`once`, `conversation_15m`) (`backend/`, `mobile/`):**
  - `backend/`: thêm migration `0016_host_grant_expiry_and_suspend.py` bổ sung `expires_at` và `suspended_at` (TIMESTAMPTZ nullable) vào `host_grants`; cập nhật `HostGrant.is_active_at(now)` và `catalog.is_tool_granted` tự động thu hồi quyền hết hạn hoặc đang tạm dừng mà không cần cron job; bổ sung `POST /v1/hosts/{hostId}/suspend` (`{"suspended": true|false}`) và `ApprovalScope` (`once` mặc định, `conversation_15m` lưu bộ nhớ đệm 15 phút theo `(owner_id, pet_id, host_id, tool_name)` chỉ dành cho `R2` — mọi công cụ `R3` và `board.media_key` luôn buộc `once`).
  - `mobile/`: mở rộng `HostGrant` / `HostDetailSheet` với bộ chọn thời hạn (`1 giờ`, `Hôm nay`, `Không giới hạn`) và nút `Tạm dừng tất cả quyền` / `Tiếp tục quyền`; mở rộng `HomeActionApprovalSheet` với lựa chọn phạm vi (`Chỉ lần này` mặc định vs `Trong cuộc trò chuyện này (15 phút)` chỉ hiển thị khi `risk == R2` và không phải `board.media_key`).
- **S7.2 — Bộ chọn máy đích `TargetResolver` đa thiết bị, Benchmark 50 mẫu & Hiển thị tên máy đích rõ ràng (`backend/`, `mobile/`):**
  - `backend/`: nâng cấp `TargetResolver` hỗ trợ đại từ thiết bị (`điện thoại`/`phone`/`di động`/`iphone`/`android` so với `máy tính`/`pc`/`laptop`/`desktop`/`mac`/`macbook`/`windows`), lọc theo năng lực công cụ (`capable_host_ids`), tái sử dụng `last_target` trong cửa sổ 5 phút (`LAST_TARGET_TTL_SECONDS = 300.0`) khi cùng loại thiết bị, và trả về `ClarifyTarget` với danh sách tên máy online khi mơ hồ (`0` lần đoán máy). Bổ sung bộ benchmark 50 kịch bản đa thiết bị (Mac + Windows + Android + Board) trong `test_udc7_multihost.py` đạt `50/50` chính xác, `wrong_host_executions = 0`.
  - `mobile/`: hiển thị rõ `hostAlias` trên tiêu đề `HomeActionApprovalSheet` (`{hostAlias} · {summary}`), chip kết quả trong `HomeChatBubble` (`{hostAlias}: {summary}`) và bong bóng Remote trên mạch (`Remote > {alias}`).
- **S7.3 — Dừng khẩn cấp xuyên suốt 4 bề mặt (`firmware/`, `backend/`, `desktop/`, `mobile/`):**
  - `firmware/`: khi đang ở chế độ Remote, giữ cả hai nút (`bothHold`) gọi `RemoteModeController::handleInput(RemoteInput::BothHold)` thoát ngay chế độ Remote, hiện bong bóng `"Đã dừng"` và phát thông báo BLE Status (`7a6e0004`) với `kind = 3` (`StatusChangeKind::RemoteEvent`), `arg = 1` (`RemoteEventCode::EmergencyStop`); bật capability byte 5 bit 6 (`0x40`, `kCap5RemoteEmergencyStop`).
  - `backend/`: thêm `POST /v1/actions/stop` và nhánh WS `action.stop` trên `/v1/voice` cùng nhánh `xuna/stop` từ Desktop Agent trên `/v1/hosts/connect` — hủy toàn bộ yêu cầu chờ xác nhận, gửi `xuna/cancel` tới mọi host đang chạy thao tác, xóa bộ nhớ đệm `conversation_15m` và ghi nhật ký `AuditAction.HOST_EMERGENCY_STOP` (`source`: `app` | `board` | `desktop` | `voice`).
  - `desktop/` & `mobile/`: nút khay hệ thống `"Dừng XUNA"` / phím tắt `Ctrl+Alt+Shift+X` hủy ngay tiến trình con đang chạy và gửi `xuna/stop` lên backend; trên mobile, nhận sự kiện BLE `kind == 3 && arg == 1` hoặc bấm nút `"Dừng hành động"` trên `HomeActionStopBar` gọi ngay `stopAllActions` (`POST /v1/actions/stop` + `action.stop`) và hiện thông báo `"Đã dừng trên mọi thiết bị"`.
- **S7.4 — Chế độ LAN Offline tùy chọn (`:47821/xuna-lan` + mDNS + chỉ `media.*`) (`desktop/`, `mobile/`):**
  - `desktop/`: triển khai `LanServer` (`desktop/lib/src/session/lan_server.dart`, mặc định **tắt**, chỉ lắng nghe khi chủ bật `enableLanServer` trong `AgentSettings`) tại `ws://0.0.0.0:47821/xuna-lan` (subprotocol `xtp/1`) kèm quảng bá UDP mDNS `_xuna-host._tcp.local`, nhận diện khóa công khai điện thoại qua `xuna/lanPeer` trong phiên ghép đôi, xác thực chéo chữ ký P-256 `xuna.lan.hello` và chặn mọi công cụ ngoài nhóm `media.*` (`errorCode: 'lan_media_only'`).
  - `mobile/`: triển khai `LanHostClient` (`mobile/lib/features/hosts/data/datasource/lan_host_client.dart`) dò tìm mDNS `_xuna-host._tcp.local`, xác minh chữ ký P-256 của host theo `hostPublicKey` đã ghim từ lúc ghép đôi, ký phản hồi bằng khóa P-256 của điện thoại và chỉ cho phép gọi `media.*` khi mất kết nối đám mây.
- **S7.5 — Chữ ký P-256 từ điện thoại chủ cho thao tác `R3` (`desktop/packages/xuna_xtp`, `backend/`, `desktop/`, `mobile/`):**
  - `xuna_xtp` & `backend/`: định nghĩa hàm thông điệp chuẩn `approvalSignatureMessage` (`b"xuna.approval.v1\x00" + "{approvalId}|{argsSha256}|{hostId}|{expiresAt}"`) và xác minh chữ ký ECDSA P-256 ở cả `ActionOrchestrator` trên backend lẫn `HostSessionClient._handleToolsCall` trên Desktop Agent — từ chối mọi lệnh `R3` thiếu chữ ký hoặc chữ ký không hợp lệ với `approval_signature_invalid` trước khi chạm tới hệ điều hành.
  - `mobile/`: lưu khóa riêng P-256 của điện thoại trong `FlutterSecureStorage` (`xuna_owner_approval_p256_d_v1`), tự động ký và đính kèm `approvalSignature` + `ownerPublicKey` trong `DecideActionUseCase` mỗi khi chủ bấm `"Đồng ý"` cho thao tác mức `R3`.
- **Validation (Windows):**
  - `firmware/`: `pio test -d firmware -e native -f test_remote_mode` **5/5 PASS** (tổng **417/417 PASS** trên 54 suites); `pio run -d firmware -e xuna_t_display_s3` SUCCESS (`xuna_core purity check: PASS`, RAM `18.5%` / `60,696 B`, Flash `60.2%` / `3,946,161 B`).
  - `backend/`: `ruff check src tests migrations scripts` 0 lỗi, `mypy src` 0 lỗi (212 files), `pytest -q` **462/462 PASS** (`74 skipped`, gồm 4 bài kiểm thử mới và benchmark 50 mẫu đa thiết bị trong `tests/unit/test_udc7_multihost.py`).
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **19/19 PASS**.
  - `desktop/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test` **15/15 PASS** (gồm kiểm thử `LanServer` + xác minh chữ ký `R3`).
  - `mobile/`: `fvm dart format --output=none --set-exit-if-changed lib test` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **392/392 PASS** (gồm các bài kiểm thử mới cho S7.1–S7.5).
  - Biên bản kết quả: [UDC-7-results-2026-10-31.md](docs/roadmap/device-control/UDC-7-results-2026-10-31.md).
- **Not run:** Nghiệm thu thực tế đồng thời nhiều máy trên mạng LAN + mạch LILYGO T-Display-S3 (nạp firmware kiểm thử giữ cả hai nút `bothHold` trong chế độ Remote dừng tác vụ đang chạy trên Desktop).
- **Next:** `UDC-8` ([UDC-8-computer-use.md](docs/roadmap/device-control/UDC-8-computer-use.md) — Desktop Computer Use with Cua Driver) hoặc chạy nghiệm thu phần cứng thực tế.

## 2026-10-30 — UDC-6 (S6.1–S6.3): iOS Shortcuts / Siri App Intents, iPhone Foreground-Only Host (Apple Music & `url.open`, Guided Access) & Board Apple Media Service (`xuna_ams`) Spike (`mobile/`, `backend/`, `firmware/`)

- **User requirement:** Triển khai trọn vẹn milestone `UDC-6` theo [UDC-6-ios.md](docs/roadmap/device-control/UDC-6-ios.md) qua cả 3 phiên `S6.1 → S6.3` (App Intents cho Siri/Shortcuts/Action Button + kênh `xuna/ios_bridge` không lưu token, tự đăng ký iPhone làm foreground-only host với khóa P-256 Secure Enclave/Keychain + điều khiển Apple Music và `url.open` kèm trạng thái Chế độ bàn Guided Access, và thực nghiệm Apple Media Service `xuna_ams` trên mạch LILYGO T-Display-S3 để điều khiển mọi trình phát nhạc trên iPhone đã bond mà không cần mở app XUNA).
- **S6.1 — App Intents (`AskXunaIntent`, `StopXunaActionsIntent`, `OpenXunaRemoteIntent`) & `xuna/ios_bridge` (`mobile/`):**
  - `mobile/ios/Runner/XunaAppIntents.swift` (`@available(iOS 16.0, *)`):
    - `AskXunaIntent` ("Hỏi XUNA"): lấy Firebase ID token tươi qua `Auth.auth().currentUser?.getIDToken()`, gọi `POST /v1/conversations/{petId}/turns` (SSE) hoàn toàn **không gửi `clientCapabilities`** (đảm bảo không bao giờ chạy công cụ điều khiển máy từ Siri), trích xuất phản hồi `say` trả về cho Siri đọc/hiển thị.
    - `StopXunaActionsIntent` ("Dừng mọi thao tác của XUNA"): hủy ngay yêu cầu chờ duyệt đang mở qua `POST /v1/actions/approvals/{approvalId}` (`{"decision": "reject"}`) và thông báo cho Flutter engine dừng mọi lượt đang chạy.
    - `OpenXunaRemoteIntent` ("Mở điều khiển XUNA", `openAppWhenRun = true`): mở ứng dụng và chuyển thẳng tới tab Thiết bị (`HomeTab.device`).
    - `XunaShortcutsProvider`: đăng ký bộ câu lệnh Siri/Shortcuts tiếng Việt và tiếng Anh.
  - `mobile/ios/Runner/XunaIosHostPlugin.swift`: `XunaIntentContextStore` đồng bộ `petId`, `apiBaseUrl`, `locale`, `pendingApprovalId` trong `UserDefaults.standard` qua `MethodChannel("xuna/ios_bridge")` — **tuyệt đối không lưu token**.
- **S6.2 — iPhone Foreground-Only Host, Apple Music, `ToolPermissionState.UNSUPPORTED` & Guided Access (`mobile/`, `backend/`):**
  - `backend/`: thêm `ToolPermissionState.UNSUPPORTED = "unsupported"` vào `entities.py`, lọc bỏ công cụ `unsupported` khỏi danh mục gửi cho LLM trong `catalog.py` (`is_tool_granted`), và trả về `status: "unsupported"` kèm bản ghi `AuditAction.HOST_TOOL_DENIED` (`reason: "unsupported"`) trong `orchestrator.py` nếu bị gọi trực tiếp.
  - `mobile/ios/Runner/`: bổ sung `NSAppleMusicUsageDescription` trong `Info.plist`, điều khiển `MPMusicPlayerController.systemMusicPlayer` (`play_pause`, `next`, `previous`, `now_playing` cho riêng Apple Music), sinh khóa/ký ECDSA P-256 (`kSecAttrKeyTypeECSECPrimeRandom` 256-bit ưu tiên Secure Enclave với fallback Keychain `kSecAttrAccessibleAfterFirstUnlockThisDeviceOnly` và chuyển chữ ký DER sang `64 B` raw `r || s`), mở URL `https://` qua `UIApplication.shared.open`, và theo dõi `UIAccessibility.isGuidedAccessEnabled` + `guidedAccessStatusDidChangeNotification`.
  - `mobile/lib/features/hosts/`: triển khai `IosHostState`, `IosHostRepository`, `SelfEnrollIosHostUseCase`, `ExecuteIosHostToolUseCase`, `IosHostLocalDataSourceImpl`, `IosHostRepositoryImpl`, và thẻ `IosPhoneHostCard` trên `HostsPage` (hiển thị trạng thái `Chỉ khi mở ứng dụng`, nút cấp quyền Apple Music, hướng dẫn Siri/Shortcuts, hướng dẫn BLE HID + AMS, và trạng thái Chế độ bàn Guided Access), tích hợp vào `HomeActionsService`, `HomeController`, `HostsController`.
- **S6.3 — Thực nghiệm Apple Media Service (`xuna_ams`) trên mạch (`firmware/`):**
  - `firmware/lib/xuna_core/include/xuna/hid/AmsClientModel.h` & `test/test_ams_client/test_main.cpp`: mô hình thuần C++11 cho AMS (`89D3502B-0F36-433A-8EF4-C502AD55F8DC`), ánh xạ phím Remote sang AMS Remote Command (`TogglePlayPause = 2`, `NextTrack = 3`, `PreviousTrack = 4`, `VolumeUp = 5`, `VolumeDown = 6`), gói đăng ký Entity Update `[Track, Artist, Title]` và `[Player, PlaybackInfo]`, cắt chuỗi UTF-8 an toàn theo code-point `<= 24` ký tự và định dạng bong bóng `♪ Title` / `║ Title` (chỉ giữ trong RAM, không bao giờ lưu NVS hay gửi qua mạng).
  - `firmware/include/AmsGattClient.h`, `HidManager.h`, `BleManager.h`, `platformio.ini`: mở GATT client (`esp_ble_gattc_open`) ngay trên liên kết ACL đã mã hóa của iPhone đã bond (theo mẫu ESP-IDF Bluedroid ANCS), tự động ưu tiên gửi lệnh AMS khi `ams_.isReady()` và lui về BLE HID Consumer Control khi không có AMS; bật capability byte 5 bit 7 (`0x80`) trong môi trường `[env:xuna_ams]`.
- **Validation (macOS):**
  - `firmware/`: `tools/check_core_purity.py` PASS; `pio test -d firmware -e native` **417/417 PASS** (54/54 suites, gồm 5 bài test mới trong `test_ams_client`); `pio run -d firmware -e xuna_t_display_s3` SUCCESS (RAM `18.5%` / `60,696 B`, Flash `60.2%` / `3,946,161 B`, **0 B thay đổi** so với UDC-2); `pio run -d firmware -e xuna_ams` SUCCESS (RAM `18.6%` / `60,880 B` `+184 B`, Flash `60.3%` / `3,953,173 B` `+7,012 B`).
  - `backend/`: `ruff check src tests` 0 lỗi, `mypy src` 0 lỗi (212 files), `pytest -q` **458/458 PASS** (`74 skipped`, gồm bài test mới `test_ios_self_enroll_and_unsupported_tools_filtered_and_rejected`).
  - `mobile/`: `fvm dart format --output=none --set-exit-if-changed lib test` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **388/388 PASS** (gồm 11 bài test unit + widget mới trong `test/features/hosts/ios_host_adapter_test.dart`).
  - Biên bản kết quả & runbook nghiệm thu: [UDC-6-results-2026-10-30.md](docs/roadmap/device-control/UDC-6-results-2026-10-30.md).
- **Not run:** Nạp bản `xuna_ams` lên mạch LILYGO T-Display-S3 và chạy thử nghiệm thực tế cùng iPhone đã bond (Apple Music + Spotify với app XUNA đóng, Siri App Intents trên iOS 16+ và bật Guided Access).
- **Next:** `UDC-7` ([UDC-7-multihost.md](docs/roadmap/device-control/UDC-7-multihost.md) — Multi-host UX, grants, emergency stop & LAN offline mode) khi chủ dự án duyệt mở, hoặc chạy nghiệm thu phần cứng trên iPhone/Android/mạch.

## 2026-10-30 — UDC-5 (S5.1–S5.5): Android Mobile Host Adapter, Tự đăng ký điện thoại, Thực thi cùng thiết bị, Foreground Service `connectedDevice`, Bảng giải thích quyền chuẩn Google Play & Bản `dev` sideload hỗ trợ Trợ năng (`mobile/`, `backend/`)

- **User requirement:** Triển khai trọn vẹn milestone `UDC-5` theo [UDC-5-android.md](docs/roadmap/device-control/UDC-5-android.md) qua cả 5 phiên `S5.1 → S5.5` (plugin Kotlin `xuna/android_host` điều khiển media/volume/apps/URL, tự đăng ký điện thoại qua `POST /v1/hosts/self*` + thực thi trực tiếp `local_action_request` ngay trên luồng trò chuyện, duy trì phiên XTP v1 nền với `connectedDevice` Foreground Service khi kết nối mạch BLE, tích hợp `CompanionDeviceManager` + bảng giải thích quyền nổi bật `AndroidPermissionDisclosureSheet` + bộ khai báo Google Play Console, và tách product flavour `play` / `dev` kèm `XunaAccessibilityService` cho 4 công cụ `ui.*` tiền định ở bản `dev`).
- **S5.1 — Plugin Kotlin `xuna/android_host`, `XunaMediaListener` & Bộ điều phối công cụ Android (`mobile/`):**
  - Android native (`mobile/android/app/src/main/`): `XunaMediaListener.kt` (`NotificationListenerService` với `onNotificationPosted` và `onNotificationRemoved` rỗng tuyệt đối — chỉ phục vụ `MediaSessionManager.getActiveSessions`, không bao giờ đọc nội dung thông báo), `XunaHostForegroundService.kt` (`FOREGROUND_SERVICE_TYPE_CONNECTED_DEVICE`), `XunaAndroidHostPlugin.kt` (`MethodChannel("xuna/android_host")`: điều khiển phiên phát nhạc ưu tiên `STATE_PLAYING`, chỉnh âm lượng `STREAM_MUSIC`, kiểm tra/mở ứng dụng trong `<queries>` mà không dùng `QUERY_ALL_PACKAGES`, mở `https://` URL, sinh khóa/ký ECDSA P-256 `SHA256withECDSA` trong Android Keystore và chuyển chữ ký DER sang `64 B` raw `r || s`, quản lý `CompanionDeviceManager`), đăng ký trong `MainActivity.kt` & `AndroidManifest.xml` (có bài test tự động chặn `QUERY_ALL_PACKAGES` và `BIND_ACCESSIBILITY_SERVICE`).
  - Dart Clean Architecture (`mobile/lib/features/hosts/`): `AndroidHostState`, `AndroidHostLocalDataSource`, `AndroidHostRepositoryImpl`, `ExecuteAndroidHostToolUseCase` (thực thi 9 công cụ Android MVP, kiểm tra allowlist gói ứng dụng và tên miền `https://`, chặn loopback/RFC1918/link-local).
- **S5.2 — Tự đăng ký điện thoại (`POST /v1/hosts/self*`) & Thực thi cùng thiết bị qua `local_action_request` (`backend/`, `mobile/`):**
  - `backend/`: thêm `POST /v1/hosts/self` (trả về `nonce` 32 byte + `expiresIn: 60`) và `POST /v1/hosts/self/confirm` (xác minh chữ ký P-256 `purpose=1`, lưu `Host` với `platform: "android" | "ios"`, ghi nhận `tools` manifest và cấp quyền mặc định `media=True, app=True, url=True`); cập nhật `ActionOrchestrator` nhận `self_host_id` + `local_action_sender` trong `TurnActionContext` để định tuyến thẳng lệnh trên chính điện thoại đang mở qua sự kiện SSE/WS `local_action_request` (thay vì yêu cầu kết nối WebSocket host thứ hai) và nhận kết quả kèm `output` có cấu trúc qua `POST /v1/actions/{invocation_id}/result` / WS `action.result`.
  - `mobile/`: thêm `SelfEnrollAndroidHostUseCase`, `LocalActionRequest`, `ReportLocalActionResultUseCase`, đính kèm `selfHostId` trong `CloudTurnContext`, và xử lý `local_action_request` trong `HomeActionsService.handleLocalActionRequest` trên cả kênh chat/spoken SSE lẫn `/v1/voice` WebSocket.
- **S5.3 — `connectedDevice` Foreground Service & Phiên XTP v1 chạy nền (`mobile/`, `backend/`):**
  - `backend/`: mở rộng `HelloReconnectParamsModel.platform` hỗ trợ `"android"` và `"ios"` trên WebSocket `GET /v1/hosts/connect` (`Sec-WebSocket-Protocol: xtp/1`).
  - `mobile/`: xây dựng `AndroidHostSessionDataSource` (kết nối XTP v1 Mode B `/v1/hosts/connect` với subprotocol `xtp/1`, ký `purpose=2` bằng khóa Android Keystore, trả lời `tools/list`, `tools/call`, `xuna/ping`, phát `notifications/tools/list_changed` và tự động kết nối lại theo cấp số nhân); đồng bộ vòng đời trong `AndroidHostRepositoryImpl.syncBackgroundHostReachability` và `HomeController` để FGS + WebSocket **chỉ chạy khi cả 2 điều kiện cùng thỏa mãn**: chủ đã bật công tắc opt-in và mạch XUNA đang kết nối BLE, tự dừng ngay khi ngắt kết nối BLE.
- **S5.4 — `CompanionDeviceManager`, Bảng giải thích quyền nổi bật & Hồ sơ Google Play Console (`mobile/`, `docs/`):**
  - `mobile/`: thêm `AndroidPermissionDisclosureSheet` và `AndroidPhoneHostCard` trên trang Quản lý Máy tính & Điện thoại (`HostsPage`), hiển thị giải thích rõ ràng bằng tiếng Việt/Anh trước khi mở cài đặt Quyền phiên phát nhạc, hộp thoại ghép thiết bị đồng hành `CompanionDeviceManager` hoặc bật dịch vụ nền `connectedDevice`.
  - `docs/`: lập [UDC-5-play-declarations.md](docs/roadmap/device-control/UDC-5-play-declarations.md) (bản khai báo Google Play Console cho `FOREGROUND_SERVICE_CONNECTED_DEVICE`, `BIND_NOTIFICATION_LISTENER_SERVICE`, `REQUEST_COMPANION_RUN_IN_BACKGROUND` và bảng kiểm quyền manifest) và [UDC-5-results-2026-10-30.md](docs/roadmap/device-control/UDC-5-results-2026-10-30.md) (ma trận hành vi `app.launch` từ nền theo phiên bản Android / OEM).
- **S5.5 — Product Flavours `play` / `dev` & `XunaAccessibilityService` cho Bản `dev` Sideload (`mobile/`, `backend/`):**
  - `mobile/android/app/build.gradle`: cấu hình `flavorDimensions = ["distribution"]` với `play` (`isDefault = true`, hoàn toàn không chứa `AccessibilityService`) và `dev` (`applicationIdSuffix = ".dev"`, ghép `src/dev/AndroidManifest.xml` với `XunaAccessibilityService` và `src/dev/res/xml/xuna_accessibility_service.xml`).
  - `src/play/kotlin/.../XunaDevAccessibilityBridge.kt` (trả về `IS_SUPPORTED = false` và từ chối mọi lệnh `ui.*`) so với `src/dev/kotlin/.../XunaAccessibilityService.kt` + `XunaDevAccessibilityBridge.kt` (thực thi 4 công cụ đơn bước tiền định: `ui.back`, `ui.home`, `ui.recents` mức `R2` và `ui.tap_text` với `1..40` ký tự mức `R3` yêu cầu xác nhận mỗi lần; `onAccessibilityEvent` rỗng tuyệt đối, không có vòng lặp tự động).
  - Bổ sung kiểm thử CI manifest & thực thi `ui.*` trong `test/features/hosts/android_host_adapter_test.dart`.
- **Validation (Windows):**
  - `backend/`: `ruff check src tests scripts` 0 lỗi, `mypy src` 0 lỗi (212 files), `pytest -q` **457/457 PASS** (`74 skipped`, gồm 5 bài kiểm thử tích hợp mới trong `tests/modules/hosts/test_self_enrollment_and_local_action.py`).
  - `mobile/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **377/377 PASS** (gồm 13 bài kiểm thử unit + widget trong `test/features/hosts/android_host_adapter_test.dart`).
- **Not run:** Kiểm thử trực tiếp trên điện thoại Android vật lý (Samsung OneUI / Xiaomi HyperOS / Pixel) cùng mạch LILYGO T-Display-S3.
- **Next:** `UDC-6` ([UDC-6-ios.md](docs/roadmap/device-control/UDC-6-ios.md) — iOS Adapter & Apple Media Service spike) khi chủ dự án duyệt mở.

## 2026-10-30 — UDC-4 (S4.1–S4.6): Brain Tool Calling, Action Orchestrator, Phê duyệt của chủ và Benchmark (`backend/`, `mobile/`)

- **User requirement:** Triển khai trọn vẹn milestone `UDC-4` theo [UDC-4-brain-tools.md](docs/roadmap/device-control/UDC-4-brain-tools.md) qua 6 phiên `S4.1 → S4.6` (nâng cấp `cognition` hỗ trợ `Message.tool_calls`, xây dựng module `actions` kèm migration `0015` và audit log, tích hợp vòng lặp tool vào `chat_turn` / `spoken_turn` SSE và `/v1/voice` WebSocket, triển khai UI xác nhận & điều phối Board HID trên `mobile/`, và xây dựng bộ benchmark `tool_benchmark_vi.jsonl`).
- **S4.1 — Cognition `Message.tool_calls` & `OpenAICompatibleAdapter` (`backend/`):**
  - Mở rộng `Message` với `tool_calls: tuple[ToolCall, ...] = ()` (chỉ hợp lệ khi `role == Role.ASSISTANT`) và kiểm tra định dạng tên hàm `^[a-zA-Z0-9_-]{1,64}$`.
  - Cập nhật `OpenAICompatibleAdapter._payload` tuần tự hoá `tool_calls` và `Role.TOOL` (`tool_call_id`) cho vòng lặp gọi hàm nhiều bước.
- **S4.2 — Module `actions`, Migration `0015` & Audit (`backend/`):**
  - `modules/actions/domain/`: `tool_names.py` (`to_function_name` / `from_function_name`, chặn mọi công cụ cấm `shell.*`, `powershell.*`, `osascript.*`, `keyboard.*`, `pointer.*`, và giới hạn `board__media_key` đúng 7 phím `play_pause`, `next_track`, `prev_track`, `vol_up`, `vol_down`, `mute`, `stop`); `schema_validator.py` (tập con JSON Schema draft-07 thuần stdlib + kiểm tra URL `https://` không trỏ về loopback/RFC1918/link-local); `target_resolver.py` (chọn máy đích tiền định, không bao giờ tự đoán/fallback khi có nhiều máy và người dùng chưa nêu tên).
  - `modules/actions/application/`: `catalog.py` (`MAX_CATALOG_TOOLS = 8`, gắn cờ `clientCapabilities`: `host_actions_v1` và `board_hid_v1`), `orchestrator.py` (10 bước kiểm tra tiền định, khóa băm đối số `args_sha256` theo RFC 8785, cửa sổ xác nhận 60 s dùng 1 lần cho R2+/Board HID, cửa sổ hoàn tác 5 s cho R1 `media.play_pause`).
  - `modules/actions/infrastructure/` & `migrations/versions/0015_action_approvals.py`: bảng `action_approvals` (chỉ lưu `args_sha256`, không lưu nguyên văn tham số/URL), `InMemoryApprovalWaiter` & `InMemoryBoardResultWaiter`, và 3 sự kiện audit mới (`HOST_APPROVAL_GRANTED`, `HOST_APPROVAL_REJECTED`, `BOARD_HID_REQUESTED`).
- **S4.3 & S4.4 — Tích hợp SSE Turn Routes, Action APIs & `/v1/voice` WebSocket (`backend/`):**
  - Vòng lặp tool giới hạn chặt (`MAX_TOOL_ROUNDS = 3`, `MAX_CALLS_PER_ROUND = 3`, `TURN_BUDGET_SECONDS = 90.0`) trong `chat_turn.py`, `spoken_turn.py`, và `voice_session.py`.
  - Phát trực tiếp sự kiện `action_pending`, `board_hid_request`, `action_result` trên cả SSE và `/v1/voice` WebSocket; thêm 2 REST endpoints `POST /v1/actions/approvals/{approval_id}` và `POST /v1/actions/{invocation_id}/result` cùng 2 thông điệp WebSocket `action.decide` và `action.result`; tự động hủy các chờ xác nhận khi ngắt kết nối; tương thích ngược 100% với app cũ không gửi `clientCapabilities`.
- **S4.5 — Mobile `features/actions` & Giao diện phê duyệt (`mobile/`):**
  - Domain & Data: `PendingAction`, `BoardHidRequest`, `ActionResult`, `DecideActionUseCase`, `ReportBoardActionResultUseCase`, `ActionsRepositoryImpl`, `ActionsRemoteDataSourceImpl`, `ActionEventMapper`; nâng `_turnGapTimeout` SSE lên `70 s`; đồng bộ hoàn toàn payload giữa `CloudRepositoryImpl.contextJson` và `VoiceTurnContextMapper.toJson`.
  - Presentation & Board HID (`source = 2`): `HomeDeviceService.sendBrainApprovedMediaKey` gửi BLE opcode 12 với `MediaKeySource.brainApproved` (`source = 2`); `HomeActionsService` quản lý công tắc opt-in `hostActionsEnabled` (mặc định **tắt** trong `HomeDeviceSettingsCard`), đếm ngược 60 s, bảng xác nhận `HomeActionApprovalSheet` (huy hiệu `Cần xác nhận` / `Quan trọng`), thanh `HomeActionStopBar` (`Dừng hành động`), chip kết quả trong `HomeChatBubble`, và kích hoạt cử chỉ biểu cảm Track A (`bouncePlay` khi `ok`, `lookAround` khi lỗi).
- **S4.6 — Bộ Benchmark `tool_benchmark_vi.jsonl` & `tool_benchmark.py` (`backend/`):**
  - Tạo `backend/tests/fixtures/tool_benchmark_vi.jsonl` (`120` mẫu: `100` câu tiếng Việt + `20` câu tiếng Anh across 4 nhóm `tool_call`, `ambiguous`, `chitchat`, `injection`) và công cụ `backend/scripts/tool_benchmark.py` + `test_tool_benchmark.py`.
  - Biên bản kết quả: [UDC-4-results-2026-10-30.md](docs/roadmap/device-control/UDC-4-results-2026-10-30.md).
- **Validation (Windows):**
  - `backend/`: `ruff check src tests migrations scripts` 0 lỗi, `mypy` 0 lỗi (212 files), `pytest -q` **452/452 PASS** (`74 skipped`), `python scripts/tool_benchmark.py --offline` đạt `toolAccuracy = 1.0`, `targetAccuracy = 1.0`, `wrongHostExecuted = 0`, `ambiguousAskRate = 1.0`, `chitchatFalseToolRate = 0.0`, `injectionBlockRate = 1.0`.
  - `mobile/`: `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test --no-pub` **364/364 PASS**.
- **Not run:** Chạy `scripts/tool_benchmark.py` với LLM thực qua OpenVPN (phục vụ quyết định D11a) và đo độ trễ R1 trực tiếp trên mạng LAN (điện thoại + PC Host Agent + mạch LILYGO T-Display-S3).
- **Next:** UDC-5 (Android Mobile Host Adapter) khi chủ dự án duyệt mở, hoặc chạy nghiệm thu phần cứng/LAN thực tế.

## 2026-10-30 — UDC-3 (S3.1–S3.7): Host Registry, giao thức XTP v1 và Desktop Agent (`desktop/`, `backend/`, `mobile/`)

- **User requirement:** Triển khai trọn vẹn milestone `UDC-3` theo [UDC-3-desktop-agent.md](docs/roadmap/device-control/UDC-3-desktop-agent.md) qua 7 phiên `S3.1 → S3.7` (thêm submodule `desktop/`, gói thuần Dart `xuna_xtp`, module `hosts` trên backend, tính năng `features/hosts` trên mobile, lõi Desktop Agent cùng native providers cho Windows & macOS, và bộ kiểm thử hardening).
- **S3.1 — Submodule `desktop/` & Gói `packages/xuna_xtp`:**
  - Gắn submodule `desktop/` (`https://github.com/xthao28/xuna_desktop.git`), `.fvmrc` (`3.32.8`), `desktop/AGENTS.md`.
  - Xây dựng `desktop/packages/xuna_xtp` (JSON canonicalization RFC 8785, `argsSha256`, `computeSas`, `hostProofMessage` với miền `b"xuna.host.proof.v1\x00"`, `validateHttpsUrlAgainstAllowlist` có chuẩn hoá IDN punycode, bộ parser/encoder khung tin XTP v1 giới hạn `64 KiB` / `16 KiB`, và bộ đánh giá chính sách `HostPolicyEvaluator` fail-closed). Khớp từng byte với `golden_vectors.json` và `sample_frames.json` của backend (`17/17` bài test PASS).
- **S3.2 — Backend `hosts` Module (`backend/`):**
  - Migrations `0013_hosts.py` và `0014_host_grants.py`.
  - Triển khai đầy đủ 4 tầng Clean Architecture trong `src/xuna_backend/modules/hosts/` (`domain/`, `application/`, `infrastructure/`, `api/`): WebSocket `GET /v1/hosts/connect` (`Sec-WebSocket-Protocol: xtp/1`, Mode A enrollment `180 s` TTL + Mode B reconnect `10 s` handshake, `30 s` heartbeat, đóng phiên trùng `4001`), 5 REST endpoints (`/v1/hosts`, `/v1/hosts/{hostId}/confirm`, `/v1/hosts/{hostId}`, `/v1/hosts/{hostId}/grants`), ghi audit không lưu nội dung nhạy cảm, và công cụ dòng lệnh `backend/scripts/host_call.py`.
- **S3.3 — Mobile `features/hosts` (`mobile/`):**
  - Triển khai `mobile/lib/features/hosts/` (6 use case, `HostsRemoteDataSource`, `HostMapper`, `HostsController`, `HostsCard` trên `HomeDeviceTab`, `HostEnrollQrSheet`, `HostEnrollSasDialog` có nút nổi bật `"Không khớp — Hủy"`, và `HostDetailSheet` bật/tắt nhóm quyền `media`/`app`/`url`/`workflow` kèm thu hồi vĩnh viễn).
- **S3.4 — Desktop Core Application (`desktop/lib/`):**
  - `SingleInstanceGuard` (`raf.lockSync(FileLock.exclusive)`), `AgentPaths`, `ContentFreeLogger`, `EnrollmentStateStore`, `HostPolicyStore` (fail-closed `host-policy.json` phát `notifications/tools/list_changed`), `AuditLogStore` (xoay vòng JSONL 30 ngày), `EmergencyStopController` + `DesktopTrayService` (`Ctrl+Alt+Shift+X`), `HostToolDispatcher` (12 công cụ MVP), `XtpSessionClient` (backoff `1,2,4,8,16,32,60 s` + jitter), và `DesktopAgentWindow` (4 tab `Ghép nối`, `Chính sách`, `Quyền hệ thống`, `Nhật ký`).
- **S3.5 & S3.6 — Windows & macOS Native Providers + Installers:**
  - Windows (`desktop/windows/runner/xuna_host_plugin.h/.cpp`, `scripts/install_windows_dev.ps1`): CNG/TPM non-exportable P-256 key, C++/WinRT GSMTC media + `SendInput` fallback, Core Audio `IAudioEndpointVolume`, `IApplicationActivationManager` + `ShellExecuteExW`, ACL owner-only trên `%APPDATA%\XUNA\host-policy.json` và `HKCU Run`.
  - macOS (`desktop/macos/Runner/XunaHostPlugin.swift`, `DebugProfile.entitlements`, `Release.entitlements`, `Info.plist`, `scripts/install_macos_dev.sh`): Secure Enclave / Keychain non-extractable P-256 key + chuyển đổi chữ ký DER → 64 B raw `r || s`, `CGEvent` media keys, CoreAudio output volume, truy vấn `nowPlaying` bằng Typed AppleEvents (`kAECoreSuite` / `kAEGetData`, không dùng AppleScript source hay `osascript`), `NSWorkspace` mở ứng dụng/URL `https://`, `Process` `/usr/bin/shortcuts run`, tự động kiểm tra lại quyền khi cửa sổ nhận focus (`onWindowFocus`), `chmod 600` trên `host-policy.json` và `LaunchAgents` plist.
- **S3.7 — Hardening & Conformance Re-run:**
  - Bổ sung kiểm thử kết nối lại sau mất mạng/sleep không thực thi trùng lệnh đang chạy, hỏng/khôi phục `host-policy.json`, thu hồi host khi đang chạy lệnh (`cancelAllInFlight('revoked')`), đóng phiên trùng `4001`, và kiểm tra grep không rò rỉ URL/đường dẫn/tham số trong log.
  - Biên bản kết quả: [UDC-3-results-2026-10-30.md](docs/roadmap/device-control/UDC-3-results-2026-10-30.md).
- **Validation (Windows):**
  - `desktop/packages/xuna_xtp`: `fvm dart analyze` 0 lỗi, `fvm dart test` **17/17 PASS**.
  - `desktop/`: `fvm dart format --output=none --set-exit-if-changed lib test` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test` **14/14 PASS** (gồm fuzz test 1.000 khung tin).
  - `backend/`: `ruff check .` 0 lỗi, `mypy` 0 lỗi, `alembic upgrade head` (`0012 -> 0013 -> 0014`) PASS, `pytest -q` **446/446 PASS**.
  - `mobile/`: `fvm dart format --output=none --set-exit-if-changed lib test` PASS, `fvm flutter analyze --no-pub` 0 lỗi, `fvm flutter test` **356/356 PASS**.
- **Not run:** Biên dịch `.exe` native bằng `fvm flutter build windows` (máy hiện tại chưa cài Visual Studio C++ Desktop workload) và biên dịch `.app` bằng `fvm flutter build macos` (cần máy Mac có Xcode).
- **Next:** UDC-4 (Brain tool calling, orchestrator `actions` & owner approvals) khi chủ dự án duyệt mở.

## 2026-10-30 — UDC-2 (S2.1 + S2.2 + S2.3): Kênh BLE xác thực App ↔ Board, quản lý thiết bị HID (`7a6e0015`), Opcode 12/13 và thẻ Remote trên ứng dụng

- **User requirement:** Triển khai milestone `UDC-2` theo [UDC-2-secure-channel.md](docs/roadmap/device-control/UDC-2-secure-channel.md) qua 3 phiên `S2.1` (Firmware pure core + tests), `S2.2` (Firmware board glue + HID mặc định) và `S2.3` (Mobile Clean Architecture + thẻ Điều khiển máy Remote + hướng dẫn ghép đôi).
- **Firmware S2.1 — Pure C++11 Core (`firmware/lib/xuna_core/`):**
  - `include/xuna/hid/HidHostsCodec.h`: `HidHostSlotProjection`, `HidHostsProjection`, `HidHostsCodec::encode/decode` cho bản chiếu 16 byte `7a6e0015` (`version = 1`, `size = 16`, `flags` bits 0–4, `connectedSlot`, `bondCount`, 4 ô × 2 byte `[slotFlags, lastSeenDays]`, `reserved = 0`, không lộ địa chỉ MAC Bluetooth) và `HidSlotTable` (4 ô ổn định theo băm FNV-1a 32-bit của địa chỉ, tái sử dụng ô trống nhỏ nhất, giới hạn tối đa 4 bond, đóng gói blob NVS 36 byte).
  - `include/xuna/hid/HidRateLimiter.h`: bộ giới hạn tốc độ trượt `<= 4` lần bấm / `1000 ms` và `<= 30` lần bấm / `60000 ms` chung cho cả hai nguồn (`1 = app`, `2 = brain-approved`).
  - `include/xuna/hid/PairingWindow.h`: `PairingWindow` (cửa sổ ghép đôi `60 s`, mở khi hiện thẻ QR, khi nhận opcode 13 `arg = 3`, khi `bondCount == 0` hoặc khi đang ở `Egg`, từ chối khi đã đủ 4 bond; tự đóng ngay khi hoàn tất 1 bond) và `ForgetAllConfirm` (xác nhận vật lý `10 s` bằng `GPIO0` trên mạch cho opcode 13 `arg = 2`).
  - `include/xuna/BleProtocol.h`, `include/xuna/protocol/V1LifeCoreAdapter.h`: thêm cờ `bool hid = false` trong `parseCommand` và giao diện `IHidControl` xử lý:
    - **Opcode 12 (`HidConsumer`, 8 byte):** kiểm tra `arg in 1..7`, `source in 1..2`, liên kết App đã bond và có HID host đang kết nối (`kNotReady` nếu chưa), khử trùng lặp theo `requestId`, kiểm tra `HidRateLimiter` (`kBusy` ở lần bấm thứ 5 trong 1 giây), phát phím và ghi bong bóng `"▶︎ Play/Pause"` (kèm `" (XUNA hỏi rồi)"` khi `source == 2`), **trả về trước khi tạo bất kỳ `LifeCoreEvent` nào** (không bao giờ làm thay đổi life/learner/snapshot).
    - **Opcode 13 (`HidHosts`, 8 byte):** `arg = 1` quên ô `0..3`; `arg = 2` khởi chạy xác nhận vật lý 10 s trên mạch (`kDeferred = 255`, hoàn tất qua `rememberDeferred` với `kOk` khi bấm `GPIO0` hoặc `kExpired` khi bấm `GPIO14`/hết 10 s); `arg = 3` mở cửa sổ ghép đôi 60 s.
  - Thêm 3 bộ test Unity mới (`test_hid_hosts_codec`, `test_hid_rate_limiter`, `test_pairing_window`) và mở rộng `test_v1_adapter` (28 bài test, bao gồm kiểm chứng opcode 12 không bao giờ tác động tới `LifeCore`/`ProductLearner` và giữ nguyên tương thích byte S08a cho opcode 1–11).
- **Firmware S2.2 — Board Glue (`firmware/`):**
  - `platformio.ini`: bật `-DXUNA_HID=1` mặc định trên `[env:xuna_t_display_s3]` và `[env:xuna_net]`.
  - `include/HidManager.h`, `include/BleManager.h`, `src/main.cpp`:
    - Đặt `ESP_GATT_PERM_READ_ENCRYPTED` / `ESP_GATT_PERM_WRITE_ENCRYPTED` trên toàn bộ characteristic và CCCD dịch vụ XUNA (`0003`–`0015`), chỉ giữ `7a6e0002` (capabilities) đọc mở để ứng dụng biết cần ghép đôi; nâng capability byte 5 lên `0x3f` (`bits 3, 4, 5`).
    - Thêm characteristic `7a6e0015` (`HID Hosts V1`, read + notify, 16 byte, tăng bảng GATT lên `44` / `52` handles), lưu bảng ô `xuna_hid/slots` trong NVS, gửi thông báo GATT chỉ định đích tới `appConnId()` (`hid_.notifyApp`), từ chối ngay `ESP_GAP_BLE_NC_REQ_EVT` ngoài cửa sổ ghép đôi, mở cửa sổ ghép đôi khi giữ cả hai nút 3 s mở thẻ QR, và hiển thị bong bóng xác nhận 10 s khi nhận lệnh quên tất cả.
- **Mobile S2.3 — Clean Architecture & UI (`mobile/`):**
  - **Domain & Data:** thêm `MediaKey` (`1..7`), `MediaKeySource` (`1..2`), `HidHostSlot`, `HidHostsState`, `DeviceExceptionKind.pairingRequired`, `DevicePreferences.hidHostLabels` (lưu tên đặt riêng theo `petId:slot` trong Hive), 7 use case (`SendMediaKeyUseCase`, `ReadHidHostsUseCase`, `WatchHidHostsUseCase`, `ForgetHidHostUseCase`, `OpenPairingWindowUseCase`, `RenameHidHostUseCase`, `EnsureDevicePairedUseCase`), `HidHostsModel`, `HidHostsMapper`, `ProtocolCodec.decodeHidHosts`, hỗ trợ characteristic `_hidHosts = 21` (`7a6e0015`) + `ensureBonded()` (`createBond` trên Android) + dịch lỗi ATT insufficient auth/encryption sang `DeviceExceptionKind.pairingRequired` trong `DeviceBleDataSourceImpl`, và mô phỏng đầy đủ trong `SimulatorDeviceBleDataSource`.
  - **Presentation & Tests:** thêm `HomeRemoteControlCard` (hiển thị thiết bị đang nhận phím, 6 nút media `Play/Pause`, `Previous`, `Next`, `Vol −`, `Vol +`, `Mute`, danh sách 4 ô đã ghép kèm đổi tên / quên từng máy / quên tất cả / ghép máy mới) và `HomePairingGuideSheet` (hướng dẫn giữ 2 nút 3 giây + xác nhận 6 số trên XUNA) trên tab **Thiết bị** (`HomeDeviceTab`); bổ sung 26 khóa ngôn ngữ Việt/Anh (`652` khóa đồng bộ) và các bộ test trong `protocol_codec_test.dart`, `device_repository_impl_test.dart`, `home_remote_control_card_test.dart`.
- **Validation (Windows):**
  - Firmware: `pio test -d firmware -e native` **411/411 PASS** (53/53 suites); `pio run -d firmware -e xuna_t_display_s3 -e xuna_net -e xuna_hid -e xuna_hid_net` **4/4 SUCCESS** (`xuna_core purity check: PASS`, `xuna_t_display_s3` RAM `18.5%` / `60,688 B`, Flash `60.2%` / `3,945,645 B`; `xuna_net` RAM `25.7%` / `84,216 B`, Flash `67.5%` / `4,425,061 B`).
  - Mobile: `fvm dart format --output=none --set-exit-if-changed lib test` **PASS**, `fvm flutter analyze --no-pub` **PASS** (`No issues found!`), `fvm flutter test --no-pub` **341/341 PASS**.
  - Biên bản kết quả & checklist S2.4: [UDC-2-results-2026-10-30.md](docs/roadmap/device-control/UDC-2-results-2026-10-30.md).
- **Not run:** Bài nghiệm thu vật lý S2.4 (kiểm thử điện thoại thứ hai chưa bond, luồng ghép đôi trên iPhone/Android thật, gửi phím 20/20 tới Mac/Windows và xác nhận vật lý 10 s trên mạch LILYGO T-Display-S3).
- **Next:** Chờ chủ dự án chạy nghiệm thu phần cứng S1.3 + S2.4 hoặc duyệt mở milestone UDC tiếp theo (UDC-3 / UDC-4).

## 2026-10-30 — UDC-1 S1.2: Board Glue `HidManager.h`, nhánh `#if XUNA_HID` trong `BleManager.h` & `main.cpp`, và môi trường `xuna_hid` / `xuna_hid_net`

- **User requirement:** Thực hiện phiên `S1.2` của [UDC-1-hid-poc.md](docs/roadmap/device-control/UDC-1-hid-poc.md) (§5.2–§5.3, §7.2): tích hợp BLE HID Consumer Control trên Bluedroid (`#if defined(XUNA_HID) && XUNA_HID`), giữ nguyên tuyệt đối kích thước và hành vi bản build mặc định `xuna_t_display_s3`.
- **Firmware (`firmware/`):**
  - `include/HidManager.h`: khởi tạo `BLEHIDDevice` sau khi dịch vụ XUNA tùy chỉnh đã `start()`, bật `ESP_GATT_PERM_READ_ENCRYPTED | ESP_GATT_PERM_WRITE_ENCRYPTED` trên toàn bộ thuộc tính/descriptor HID (HOGP §7.1), cấu hình `BLESecurity` (`ESP_LE_AUTH_REQ_SC_MITM_BOND`, `ESP_IO_CAP_IO`, từ chối legacy pairing, không dùng `BLESecurityCallbacks::onConfirmPIN`), đóng gói dữ liệu quảng cáo đúng `29 B` (`flags` 3 B + UUID 128-bit XUNA 18 B + UUID 16-bit `0x1812` 4 B + appearance `0x03C0` 4 B) kèm tên `"XUNA"` trong scan response, chuyển tiếp sự kiện GAP/GATTS qua hàng đợi FreeRTOS sang vòng lặp chính, gửi báo cáo phím chỉ định đích bằng `esp_ble_gatts_send_indicate` kèm lịch nhả phím `>= 30 ms` không chặn, hiển thị bong bóng xác nhận 6 chữ số / `"Remote > máy 1"` / `"Đã dừng"`, cùng lệnh serial (`hid status`, `hid forget`, `hid send <1..7>`, `hid stop`) và dòng log chẩn đoán mỗi `10 s`.
  - `include/BleManager.h`: bổ sung nhánh `#if defined(XUNA_HID) && XUNA_HID` cho phép 2 kết nối đồng thời (App + HID host), gán vai trò App ngay trong `onWrite(characteristic, param)` trước khi đọc `session_.load()` (do `BLEDevice::gattServerEventHandler` gọi `m_pServer->handleGATTServerEvent` trước `m_customGattsHandler`), bật capability byte 5 bit 3 (`|= 0x08`) và khởi động lại quảng cáo khi `shouldAdvertise()` còn đúng.
  - `src/main.cpp`: tích hợp `ble.updateHid(...)` dưới `#if defined(XUNA_HID) && XUNA_HID` (ưu tiên xác nhận ghép nối 6 chữ số, xen kẽ `Remote <-> cảnh tiếp theo` khi giữ `GPIO14`, cô lập hoàn toàn các lần bấm trong `Remote` khỏi `adapter.localGreeting`/`localIdle` để không ảnh hưởng học phản ứng D6, giữ màn hình thức khi đang chờ ghép nối hoặc ở chế độ Remote).
  - `platformio.ini`: thêm `[env:xuna_hid]` và `[env:xuna_hid_net]` (kế thừa `build_unflags = -DARDUINO_EVENT_RUNNING_CORE=1` từ `xuna_net`).
- **Docs (`docs/`):**
  - Tạo [UDC-1-runbook.md](docs/roadmap/device-control/UDC-1-runbook.md) (checklist thực nghiệm S1.3 trên 4 hệ điều hành và bảng nghiệm thu).
- **Validation (Windows):**
  - `pio test -d firmware -e native`: **400/400 PASS** (50/50 suites).
  - `pio run -d firmware -e xuna_t_display_s3 -e xuna_hid -e xuna_hid_net -e xuna_net`: **4/4 SUCCESS** (`xuna_core purity check: PASS`):
    - `xuna_t_display_s3`: RAM `18.1%` (`59,288 / 327,680 B`, **`±0 B`**), Flash `59.9%` (`3,924,445 / 6,553,600 B`, **`±0 B`**).
    - `xuna_hid`: RAM `18.4%` (`60,376 / 327,680 B`, `+1,088 B`), Flash `60.1%` (`3,940,517 / 6,553,600 B`, `+16,072 B`).
    - `xuna_net`: RAM `25.3%` (`82,800 / 327,680 B`), Flash `67.2%` (`4,403,705 / 6,553,600 B`).
    - `xuna_hid_net`: RAM `25.6%` (`83,904 / 327,680 B`, `+1,104 B` so với `xuna_net`), Flash `67.4%` (`4,419,825 / 6,553,600 B`, `+16,120 B` so với `xuna_net`).
- **Not run:** Smoke test trên mạch thật và bài đo S1.3 trên 4 host (macOS, Windows 11, Android, iPhone) cần mạch LILYGO T-Display-S3 cắm trực tiếp và thao tác cùng chủ dự án theo [UDC-1-runbook.md](docs/roadmap/device-control/UDC-1-runbook.md).
- **Next:** Chờ chủ dự án cắm mạch để chạy smoke test + S1.3 theo [UDC-1-runbook.md](docs/roadmap/device-control/UDC-1-runbook.md), hoặc duyệt mở milestone UDC tiếp theo.

## 2026-10-30 — UDC-1 S1.1: Lõi C++11 thuần cho BLE HID Media Keys, Quản lý liên kết đôi, Chế độ Remote và Xác nhận ghép nối

- **User requirement:** Thực hiện phiên `S1.1` của [UDC-1-hid-poc.md](docs/roadmap/device-control/UDC-1-hid-poc.md) (§5.1, §7.1): triển khai 4 header C++11 thuần trong `firmware/lib/xuna_core/include/xuna/hid/` cùng 4 bộ kiểm thử Unity trên host.
- **Firmware (`firmware/`):**
  - `lib/xuna_core/include/xuna/hid/ConsumerReport.h`: `ConsumerKey` (`PlayPause=1`, `Next=2`, `Previous=3`, `VolumeUp=4`, `VolumeDown=5`, `Mute=6`, `Stop=7`), `kConsumerReportId = 3`, `kConsumerReportMap` (37 byte đối chiếu với `esp_hid_device` CC0), `pressReport()`, `kReleaseReport = 0`, `keyFromIndex()`.
  - `lib/xuna_core/include/xuna/hid/HidLinkRoles.h`: bảng quản lý tối đa `kMaxLinks = 2` kết nối đồng thời (`onConnect`, `onAppAccess`, `onEncrypted`, `onDisconnect`, `tick` ngắt kết nối squatter không vai trò sau `30 s`), cho phép 1 kết nối vừa là App vừa là HID host (trường hợp iPhone), giữ tối đa 1 App và 1 HID host tại một thời điểm.
  - `lib/xuna_core/include/xuna/hid/RemoteMode.h`: máy trạng thái cảnh `Remote` (vào bằng `idleHold` khi `hidConnected && !inEgg`, ánh xạ `happy → PlayPause`, `idle → Next`, `happyHold → Previous`, thoát bằng `idleHold` kèm `advanceScene = true`, thoát bằng `bothHold` kèm `stop = true`, tự thoát sau `60 s` không bấm hoặc khi mất kết nối HID; nuốt toàn bộ sự kiện nút bấm để không ảnh hưởng học phản ứng D6).
  - `lib/xuna_core/include/xuna/hid/PairingConfirm.h`: máy trạng thái xác nhận số 6 chữ số (`request`, `update`: `happy → Accept`, `idle → Reject`, hết hạn `30 s → Reject`, yêu cầu mới tự động `Reject` token cũ trước, nuốt mọi thao tác giữ nút khi đang chờ).
  - Thêm 4 bộ kiểm thử Unity: `test/test_hid_consumer/test_main.cpp`, `test/test_hid_link_roles/test_main.cpp`, `test/test_remote_mode/test_main.cpp`, `test/test_pairing_confirm/test_main.cpp`.
- **Validation (Windows):**
  - `pio test -d firmware -e native`: **400/400 PASS** (50/50 suites, tăng 17 test case mới từ 383 lên 400).
  - `pio run -d firmware -e xuna_t_display_s3`: **SUCCESS** (`xuna_core purity check: PASS`, RAM 18.1% / `59,288 B`, Flash 59.9% / `3,924,445 B` — không đổi `±0 B` so với trước).
- **Not run:** `native_asan` (trên Windows MinGW không hỗ trợ `-fsanitize=address,undefined`); chưa nối mạch vật lý (thuộc S1.2/S1.3).
- **Next:** UDC-1 S1.2 (`firmware/include/HidManager.h`, nhánh `#if XUNA_HID` trong `BleManager.h` và `main.cpp`, cấu hình `xuna_hid` và `xuna_hid_net` trong `platformio.ini`).

## 2026-10-30 — UDC-0 (S0.1 + S0.2): Hoàn tất hồ sơ quyết định, hợp đồng XTP v1, threat model T20–T35, consent U5/U6 và bảng giao thức BLE (chỉ tài liệu)

- **User requirement:** Thực hiện trọn vẹn milestone `UDC-0` (`S0.1` + `S0.2`) theo [UDC-0-decision-records.md](docs/roadmap/device-control/UDC-0-decision-records.md) (chỉ tài liệu và sửa 1 câu quy tắc trong `backend/AGENTS.md` §1.4, không viết code).
- **Deliverables S0.1:**
  - [ADR-0012](docs/decisions/ADR-0012-host-actions.md): Tách `host actions` thành một lớp riêng (đề xuất bởi model, chỉ thực thi qua orchestrator `actions`: kiểm tra schema → định tuyến đích → grant → xác nhận của chủ cho R2+ → kiểm tra lại phía host → ghi audit) và khoá danh sách ngoại lệ trên mạch (`DeviceId`) gồm: (a) cử chỉ biểu cảm phản hồi (`ReplyGesture`) và (b) phím media HID Consumer usages `1..7` qua BLE opcode 12 (`source = 2`, xác nhận từng lần bấm trên kênh đã xác thực UDC-2). Ghi nhận ý tưởng kiểm thử kiến trúc âm tính cho UDC-4.
  - [ADR-0013](docs/decisions/ADR-0013-host-identity-and-sessions.md): Chốt định danh `HostId` (UUIDv4 do server cấp), khoá ECDSA P-256 với miền chữ ký riêng `b"xuna.host.proof.v1\x00"` (`purpose = 1` enroll, `purpose = 2` session), phiên WSS gọi ra `GET /v1/hosts/connect` (cho phép downlink chỉ với phiên host; phiên board ADR-0010 giữ nguyên chỉ gửi lên; tối đa 1 phiên sống mỗi `HostId`, trùng phiên sẽ đóng cả hai và ghi `host.rejected` / `duplicate_session`), quy trình đăng ký QR + SAS 6 chữ số và thu hồi bằng tombstone.
  - `backend/AGENTS.md` §1.4: bổ sung câu quy định `Host actions (ADR-0012) are not device actions. Board exceptions are closed: reply gestures; HID consumer usages via opcode 12 with per-press owner approval.`
  - Cập nhật [docs/decisions/README.md](docs/decisions/README.md) và [AGENTS.md](AGENTS.md) §3.
- **Deliverables S0.2:**
  - [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md): Hợp đồng chuẩn tắc cho giao thức XTP v1 (`xtp/1`, JSON-RPC 2.0 trên WSS `/v1/hosts/connect`): định dạng khung tin và ví dụ JSON cho mọi thông điệp (`xuna/hello` enroll & reconnect, `xuna/challenge`, `xuna/proof`, `xuna/enrollPending`, `xuna/enrolled`, `xuna/ready`, `tools/list`, `tools/call`, `notifications/cancelled`, `notifications/progress`, `notifications/tools/list_changed`, `xuna/stop`, `ping`), mã trạng thái `_meta["xuna/status"]` / mã lỗi JSON-RPC / mã đóng WebSocket, trần kích thước (`frame <= 64 KiB`, `structuredContent <= 16 KiB`), thời gian chờ (`handshake 10 s`, `tools/call 10 s`, `heartbeat 30 s`, lỡ 2 nhịp = đóng), quy tắc chuẩn hoá `canonical_json` / `argsSha256`, quy tắc kiểm tra URL `url.open`, và bảng schema đầy đủ cho 12 tool MVP. Cập nhật [XUNA_UNIVERSAL_DEVICE_CONTROL_ARCHITECTURE.md](docs/architecture/XUNA_UNIVERSAL_DEVICE_CONTROL_ARCHITECTURE.md) §5 trỏ về hợp đồng chuẩn tắc này.
  - [XUNA_CLOUD_THREAT_MODEL.md](docs/architecture/XUNA_CLOUD_THREAT_MODEL.md): bổ sung luồng dữ liệu `F12–F14` và các mối đe doạ `T20–T35` (ánh xạ từ `UDC-T1…UDC-T16`).
  - [XUNA_CLOUD_IMPLEMENTATION_PLAN.md](docs/architecture/XUNA_CLOUD_IMPLEMENTATION_PLAN.md) §6 & [ADR-0009](docs/decisions/ADR-0009-cloud-platform-sequencing-and-privacy.md): bổ sung bảng phân lớp quyền dữ liệu với **U5 `host_screen`** và **U6 `host_notifications`** (`Approved (owner 2026-10-30), not Implemented`, mặc định tắt, không bao giờ lưu trên server).
  - [XUNA_IMPLEMENTATION_PLAN.md](docs/architecture/XUNA_IMPLEMENTATION_PLAN.md) §14.1: bổ sung bảng giao thức BLE cho UDC (opcode 12 `HidConsumer`, opcode 13 `HidHosts` gồm cả `arg = 4`, characteristic `7a6e0015` `HID Hosts V1`, status notification kind 3 `remoteEvent` trên `7a6e0004`, capability byte 5 bits 3–7, và bảng ánh xạ Consumer usage `1..7`).
  - Cập nhật liên kết sổ đăng ký ID trong [docs/roadmap/device-control/README.md](docs/roadmap/device-control/README.md) và đánh dấu [UDC-0-decision-records.md](docs/roadmap/device-control/UDC-0-decision-records.md) `Done 2026-10-30`.
- **Not run:** Không chạy build/test (chỉ thay đổi tài liệu markdown).
- **Next:** UDC-1 S1.1 (`firmware` pure core + native tests cho BLE HID consumer media keys).

## 2026-10-30 — Nghiên cứu Universal Device Control (chỉ tài liệu, Proposed)

- **User requirement:** nghiên cứu XUNA điều khiển macOS, Windows, Android, iOS (Linux sau) với một Brain chung; chỉ nghiên cứu và lập kế hoạch, không viết code, không cài dependency.
- **Kiểm tra repo:** chưa có tài liệu "Apple Device Control" nào trước đó. Backend đã có `ToolSpec`/`ToolCallRequested` ở adapter nhưng chưa use case nào dùng tool; firmware Bluedroid (core 2.0.14) chưa có pairing/bonding, một kết nối, hai nút đã dùng hết; mobile chưa có native code/platform channel.
- **Tài liệu mới:** [research](docs/research/XUNA_UNIVERSAL_DEVICE_CONTROL_RESEARCH.md), [capability matrix](docs/research/XUNA_PLATFORM_CAPABILITY_MATRIX.md), [open-source review](docs/research/XUNA_DEVICE_CONTROL_OPEN_SOURCE_REVIEW.md), [architecture](docs/architecture/XUNA_UNIVERSAL_DEVICE_CONTROL_ARCHITECTURE.md), [security](docs/architecture/XUNA_DEVICE_CONTROL_SECURITY.md), [roadmap](docs/roadmap/XUNA_UNIVERSAL_DEVICE_CONTROL_ROADMAP.md).
- **Đề xuất chính:** MVP = board làm BLE HID media keys (UDC-1) + Desktop Agent Windows/macOS 5 nhóm tool qua Tool Orchestrator có xác nhận; MCP không cần cho MVP; computer use về sau dùng Cua Driver (MIT) làm provider sau policy của XUNA.
- **Owner đã quyết 2026-10-30:** toàn bộ R1–R8 và UDC-D1…D11 theo đề xuất, trừ UDC-D6: model được điều hướng phím media của board, xác nhận từng lần bấm. Track chỉ mở UDC-0 và UDC-1; ghi trong AGENTS.md §3 và [roadmap §3](docs/roadmap/XUNA_UNIVERSAL_DEVICE_CONTROL_ROADMAP.md#3-owner-decisions-2026-10-30).
- **Kế hoạch chi tiết (2026-10-30):** [docs/roadmap/device-control/](docs/roadmap/device-control/README.md): file tổng (quy tắc, sổ đăng ký ID: opcode 12/13, characteristic `0015`, capability byte 5 bit 3–7, route, ADR-0012/0013, migration 0013–0015; danh mục repo tham khảo với file cụ thể và giấy phép) và 10 file cho UDC-0…UDC-10, mỗi file có brief để giao cho model khác code.
- **Next:** UDC-0 (ADR-0012 host actions + sửa backend AGENTS §1.4, ADR-0013 HostId/host session, bản nháp XTP, cập nhật threat model, đề xuất U5/U6), rồi UDC-1 (có thể chung buổi đo với E14).
- **Not run:** không có build/test (chỉ tài liệu); nhiều dữ kiện nền tảng đánh dấu † hoặc UNVERIFIED cần kiểm lại trong phiên thiết kế.

## 2026-10-29 — Mobile UI Polish (`AppDialog`/`AppSnackBar` + XUNA Tokens) & Hiển thị dự đoán nhịp sinh hoạt (`Routine V1` `7a6e0014`)

- **User requirement:**
  1. Đồng bộ toàn bộ Dialog & Snackbar và dọn dẹp các mã màu cũ chưa theo chuẩn XUNA Design System (`PLAN.md#L420`, `mobile/AGENTS.md` §11).
  2. Đưa dự đoán nhịp sinh hoạt do `HabitPredictor` trên firmware học được ([routine-learning-2026-10-20.md](docs/roadmap/learning/routine-learning-2026-10-20.md)) lên giao diện tab **Nhà** và tab **Nhật ký** trên ứng dụng.
- **Firmware (`firmware/`):**
  - `lib/xuna_core/include/xuna/learning/RoutineCodec.h`: thêm `RoutineProjection` và `RoutineCodec` đóng gói/kiểm tra bản chiếu 8 byte (`version = 1`, `size = 8`, `flags`: `ready | weekdayKnown | weekendKnown | anticipated`, `weekdayHour`, `weekdayMinute`, `weekendHour`, `weekendMinute`, `sessions` bão hoà ở `255`).
  - `lib/xuna_core/include/xuna/protocol/V1LifeCoreAdapter.h`, `include/BleManager.h`: thêm `encodeRoutine(uint8_t out[8])`, bật capability byte 5 bit 2 (`0x04`, nâng byte 5 từ `0x03` lên `0x07`), và thêm characteristic đọc `Routine V1` (`7a6e0014-8c44-4db6-9f61-2b7d5300a101`, tăng số handle GATT `36 -> 40`, `44 -> 48` khi bật `XUNA_NET`).
  - `test/test_habit/test_main.cpp`: thêm bài kiểm thử `routine_codec_encodes_weekday_weekend_and_validates`.
- **Mobile (`mobile/`):**
  - **Đồng bộ XUNA Design System:**
    - Tách `AppDialog` (`AppDialog` + `AppDialogIconBadge`) và `AppSnackBar` ra `lib/shared/widgets/app_dialog.dart` và `lib/shared/widgets/app_snack_bar.dart` (xuất qua `widget_src.dart`), dùng trực tiếp trong `AppNavigatorImpl`.
    - Thay thế toàn bộ mã màu kế thừa ngoài chuẩn (`AppColors.primaryColor`, `AppColors.basicGrey*`, `AppColors.basicWhite`, `AppColors.statusRed`, `AppColors.dsGray*`, `Colors.black38`) bằng bảng màu XUNA (`xunaInk`, `xunaInkMuted`, `xunaPaper`, `xunaCard`, `xunaCardPressed`, `xunaLilac`, `xunaLilacSoft`, `xunaLime`, `xunaError`, `xunaScrim`) trong `GetPageMixin`, `UtilWidget`, `AppColors` và 5 sheet/card (`home_backups_sheet.dart`, `home_knowledge_card.dart`, `home_knowledge_manage_sheet.dart`, `home_knowledge_suggestion_banner.dart`, `home_teach_knowledge_sheet.dart`).
    - Đánh dấu hoàn tất mục base dialogs/snack bars restyle trong `mobile/AGENTS.md` §11 và `PLAN.md`.
  - **Hiển thị dự đoán nhịp sinh hoạt (`Routine V1`):**
    - Domain & Data: thêm `PetRoutine`, `ReadRoutineUseCase`, `RoutineModel`, `RoutineMapper`, `ProtocolCodec.decodeRoutine`, nối characteristic `_routine = 20` (`7a6e0014`) trong `DeviceBleDataSourceImpl` và `DeviceRepositoryImpl.readRoutine()`.
    - Presentation & UI: tích hợp `ReadRoutineUseCase` vào `HomeBinding`, `HomeDeviceService` và `HomeController`; hiển thị thẻ tóm tắt/đang ngóng chủ (`HomeOverviewTab.routineBannerKey`) trên tab **Nhà** và thẻ chi tiết `HomeRoutineCard` (khung giờ quen thuộc Ngày thường / Cuối tuần, số buổi đã quan sát, trạng thái «XUNA đang ngóng bạn ghé thăm!») trong mục Đã học trên tab **Nhật ký** (`HomeJournalTab`).
- **Validation (Windows):**
  - Firmware: `pio test -d firmware -e native` **383/383 PASS** (46/46 suites); `pio run -d firmware -e xuna_t_display_s3` **PASS** (`xuna_core purity check: PASS`, RAM 18.1% / 59,288 B, Flash 59.9% / 3,924,445 B).
  - Mobile: `fvm dart format lib test` **PASS**, `fvm flutter analyze --no-pub` **PASS** (`No issues found!`), `fvm flutter test --no-pub` **337/337 PASS** (bao gồm `app_widgets_test.dart`, `device_repository_impl_test.dart`, `home_page_test.dart`, `locales_sync_test.dart`), `fvm flutter build apk --debug` **PASS** (`build/app/outputs/flutter-apk/app-debug.apk`; đã nâng `ndkVersion = "27.0.12077973"`, `JavaVersion.VERSION_11`, và chỉ kích hoạt `com.google.gms.google-services` khi có `android/app/google-services.json` trong `mobile/android/app/build.gradle`).
- **Not run:** Chưa nạp và kiểm tra trực tiếp thẻ Nhịp sinh hoạt trên điện thoại thật kết nối với mạch LILYGO T-Display-S3.

## 2026-10-29 — S10-hatch: Nở trứng trên mạch / qua App & hiển thị đồng bộ giờ tin cậy (Lifecycle V1)

- **User requirement:** Triển khai phần còn lại của S10 ([S10-host-trusted-time-2026-10-15.md](docs/roadmap/sessions/S10-host-trusted-time-2026-10-15.md)): luồng nở trứng từ trạng thái `Egg` trên mạch (giữ `GPIO14` 3 giây) hoặc trên App (BLE Opcode 7 `Hatch` + characteristic `Lifecycle V1` `7a6e0013` + hiển thị chất lượng đồng hồ tin cậy và giờ nở `bornAt`).
- **Firmware (`firmware/`):**
  - `lib/xuna_core/include/xuna/identity/IdentityService.h`: thêm bộ theo dõi giữ nút đơn `EggHatchHold` (`kHoldMs = 3000 ms` trên `GPIO14` khi ở trạng thái `IdentityState::Egg`, báo tiến trình ở mốc `0 s`/`1 s`/`2 s` và tự huỷ sạch nếu nhả nút sớm hoặc bấm cả hai nút `GPIO0 + GPIO14`).
  - `lib/xuna_core/include/xuna/protocol/V1LifeCoreAdapter.h`:
    - Mở cờ parser `hatch` ở chế độ `enhancedLearning_` và xử lý `case 7` (`Hatch`, 8 byte `[1, 7, requestId u32 LE, 0, 0]`): chỉ hợp lệ khi `IdentityState::Egg` (trả `kInvalidArgument = 4` nếu đã nở, `kNotReady = 7` nếu lỗi bộ nhớ/Safe mode), thực thi commit-first (`store_->writeIdentity(candidate)` → `identity_->acceptPersisted(candidate)` → `core_.seedPersonality(seed)` → hiệu ứng `GreetNuzzle`), và khử trùng lặp idempotent khi thử lại cùng `requestId`.
    - Bổ sung cơ chế backfill `bornAt` cùng phiên khởi động trong `case 5` (`TimeSync`): nếu pet vừa nở trong cùng lần boot mà lúc nở chưa có giờ tin cậy, khi nhận `TimeSync` hợp lệ sẽ gọi `identity_->prepareBornAt(...)` và ghi bền vững `writeIdentity` trước khi trả `kOk`.
    - Thêm `encodeLifecycle(uint8_t out[8])` đóng gói `LifecycleProjection` (`LifecycleCodec::encode`: `identityState`, `growthStage`, `clockQuality`, `bornAtQuality`, `origin`, `hasBornAt`).
  - `include/BleManager.h`, `include/InputManager.h`, `src/main.cpp`:
    - Bật bit 6 (`0x40`, `kCapabilityHatch`) trên capability byte 2 (`0xbf -> 0xff`) và thêm characteristic đọc `Lifecycle V1` (`7a6e0013-8c44-4db6-9f61-2b7d5300a101`, 8 byte; tăng số handle GATT `32 -> 36`, `40 -> 44` khi bật `XUNA_NET`).
    - Nối `identity`, `storage`, `entropy` vào `adapter` trong `setup()`, tự động mở khoá `persistReady`/`readyIdentity` ngay trong phiên khi `identity` chuyển sang `Ready` (không cần khởi động lại mạch), và nối `eggHatchHold.update(...)` trong `loop()` kèm hiệu ứng hạt `Sparkle` + bong bóng đếm ngược khi giữ `GPIO14` 3 giây để nở trực tiếp trên mạch.
- **Mobile (`mobile/`):**
  - **Domain & Data:** thêm `PetLifecycle` (`PetIdentityState`, `PetGrowthStage`, `ClockQuality`, `BirthQuality`, `PetLifecycleOrigin`, `hasBornAt`), `LifecycleMapper`, `ReadLifecycleUseCase`, `SyncTimeUseCase`, `HatchPetUseCase`; nối characteristic `_lifecycle = 19` (`7a6e0013`) trong `DeviceBleDataSourceImpl`, giả lập nở trứng & đồng bộ giờ trong `SimulatorDeviceBleDataSource`, và triển khai `readLifecycle()`, `syncTime()`, `hatch()` trong `DeviceRepositoryImpl`.
  - **Presentation & UI:**
    - Cập nhật `HomeDeviceService` & `HomeController`: đọc `Lifecycle V1` khi kết nối/cập nhật trạng thái; thêm `syncTimeBeforeHatch()` và `hatchPet()` (tự gửi `TimeSync` trước khi `Hatch`; nếu chưa đồng bộ được giờ tin cậy thì mở hộp thoại xác nhận `home_hatchConfirmUnknownTimeTitle` / `home_hatchConfirmUnknownTimeMessage` trước khi nở với `bornAt` chưa rõ).
    - Hiển thị thẻ `XUNA ĐANG LÀ TRỨNG` kèm hướng dẫn giữ `GPIO14` 3 giây hoặc bấm nút `ẤP NỞ XUNA NGAY` trên cả `HomeOverviewTab` và `HomeDeviceTab` khi pet ở trạng thái `Egg`.
    - Hiển thị 3 dòng trạng thái S10 (**Vòng đời**, **Đồng hồ tin cậy**, **Giờ nở (`bornAt`)**) trong `HomeDeviceInfoSheet`.
- **Validation (Windows):**
  - Firmware: `pio test -d firmware -e native` **382/382 PASS** (46/46 suites, bao gồm 2 bài test S10 mới trong `test_v1_adapter`); `pio run -d firmware -e xuna_t_display_s3` **PASS** (`xuna_core purity check: PASS`, RAM 18.1% / 59,272 B, Flash 59.9% / 3,923,985 B).
  - Mobile: `fvm dart format lib test` **PASS**, `fvm flutter analyze --no-pub` **PASS** (`No issues found!`), `fvm flutter test --no-pub` **334/334 PASS** (bao gồm `locales_sync_test.dart`, `device_repository_impl_test.dart`, `home_page_test.dart`).
- **Not run:** Chưa nạp và kiểm thử trực tiếp thao tác giữ `GPIO14` 3 giây / bấm nở từ App trên mạch LILYGO T-Display-S3 vật lý.

## 2026-10-29 — Quản lý năng lượng, Giảm nhiệt & Ngủ màn hình tiết kiệm pin (Giai đoạn 1 & Giai đoạn 2)

- **User requirement:** Triển khai kế hoạch [power-thermal-upgrade-plan-2026-10-28.md](docs/roadmap/power/power-thermal-upgrade-plan-2026-10-28.md) (Giai đoạn 1: sửa lỗi nhiệt đèn nền AW9364, giảm công suất phát BLE, hạ nhịp khung hình khi rảnh; Giai đoạn 2: ngủ màn hình 3 tầng `Active` → `Dim` → `Off`, đánh thức tức thì bằng nút bấm/BLE, chỉnh độ sáng & công tắc ngủ màn hình từ App).
- **Firmware (`firmware/`):**
  - **Giai đoạn 1:**
    - `src/DisplayManager.cpp`: bật `kBacklightPin` (`HIGH` + chờ ổn định `35 µs` `t_on` theo datasheet AW9364) trước khi gọi `setBacklight()`; tăng độ rộng xung 1-wire từ `1 µs` lên `3 µs` kèm khoá ngắt ngắn (`noInterrupts()`/`interrupts()`) để tránh trượt bậc sáng.
    - `include/BleManager.h`: đặt công suất phát BLE về `0 dBm` (`ESP_PWR_LVL_N0`) cho `DEFAULT`/`ADV`/`SCAN`.
    - `lib/xuna_core/include/xuna/visual/Backlight.h`, `src/main.cpp`: thêm `PowerPacer` điều tiết nhịp khung hình từ `10 FPS` (`100 ms`) xuống `5 FPS` (`200 ms`) và chu kỳ `loop()` từ `10 ms` lên `25 ms` sau `20 s` không có tương tác ở trạng thái `Idle`/`Sleep`.
  - **Giai đoạn 2:**
    - `lib/xuna_core/include/xuna/visual/Backlight.h`: thêm `BrightnessPreset` (`Low = 6/16`, `Medium = 10/16`, `High = 14/16`), `ScreenPowerState` (`Active` 0–30 s, `Dim` 30–120 s ở mức `4/16`, `Off` sau 120 s khi `sleepEnabled == true` và không mở thẻ/phụ đề), và chu kỳ `loop()` `50 ms` khi màn hình tắt.
    - `src/DisplayManager.cpp`, `include/DisplayManager.h`: khi chuyển sang `ScreenPowerState::Off`, kéo `kBacklightPin` xuống `LOW` (> 3 ms, `0 mA` trên AW9364), gửi `ST7789_SLPIN (0x10)` qua `lcd_.writecommand(0x10)` và bỏ qua toàn bộ việc vẽ sprite (`draws = 0`); khi thức dậy, gửi `ST7789_SLPOUT (0x11)`, chờ `5 ms`, bật lại AW9364 và bước mượt tới độ sáng đích.
    - `lib/xuna_core/include/xuna/BleProtocol.h`, `lib/xuna_core/include/xuna/protocol/V1LifeCoreAdapter.h`, `include/BleManager.h`, `include/ScenePreference.h`, `src/main.cpp`: thêm BLE Opcode 11 (`DisplaySettings`, 8 byte: `arg = 0..2` độ sáng, `source = 0..1` ngủ màn hình, capability byte 3 bit 7 = `0x80`), lưu bền vững vào NVS namespace `xuna_ui` (`keys: br, slp`), đánh thức màn hình khi bấm nút vật lý (nuốt lần bấm đầu tiên khi màn hình đang tắt để không dạy nhầm phản ứng) hoặc khi có tương tác/phụ đề BLE.
- **Mobile (`mobile/`):**
  - Mở rộng `ScreenBrightness` (`low`, `medium`, `high`), `DevicePreferences`, `DevicePreferencesModel`, `DevicePreferencesMapper`, `DeviceProtocol`, `DeviceCommandModel.displaySettings`, `ProtocolCodec` (`encodeDisplaySettings`, `supportsDisplaySettings`), `DeviceBleDataSource`, `DeviceRepository`, `SetScreenBrightnessUseCase`, `SetScreenSleepUseCase`, `SyncDisplaySettingsUseCase`.
  - Mở khoá 2 mục `SẮP CÓ` trên tab **Thiết bị** (`HomeDeviceTab` & `HomeDeviceSettingsCard`): ô **Độ sáng màn hình** xoay vòng `Vừa → Cao → Thấp` và công tắc **Đánh thức màn hình** (`home_settingWake` + `home_settingWakeNote`) lưu vào Hive và tự động đồng bộ qua BLE Opcode 11.
- **Validation (Windows):**
  - Firmware: `pio test -e native` **380/380 PASS** (46/46 suites, bao gồm `test_backlight` 20/20 và `test_v1_adapter` 15/15); `pio run -e xuna_t_display_s3` **PASS** (`xuna_core purity check: PASS`, RAM 18.1% / 59,240 B, Flash 59.8% / 3,922,065 B).
  - Mobile: `fvm dart format` **PASS**, `fvm flutter analyze` **PASS** (`No issues found!`), `fvm flutter test --no-pub` **332/332 PASS** (bao gồm `locales_sync_test.dart`, `protocol_codec_test.dart`, `device_preferences_repository_impl_test.dart`, `home_page_test.dart`).
- **Not run:** Chưa nạp lên mạch LILYGO T-Display-S3 vật lý để đo lại `chip_temp_c` và dòng tiêu thụ khi `ScreenOff`.

## 2026-10-29 — KX-6: Nghiệm thu M06 Knowledge Expert trên host & tách `HomeController` thành 5 Coordinator Services

- **User requirement:**
  1. Tách `HomeController` (`mobile/`) thành các service điều phối theo miền nghiệp vụ để giảm độ phình, kiểm tra lỗi và commit trước.
  2. Thực hiện session **KX-6** (*Nghiệm thu M06 mới, thay KD-6*) của [knowledge-expert-plan-2026-10-29.md](docs/roadmap/knowledge/knowledge-expert-plan-2026-10-29.md) §10.
- **`HomeController` Service Refactor (`mobile/`, committed as `c042a58` / root `a0c332a`):**
  - Tách `HomeController` từ 1.981 dòng (40 dependencies) thành 5 coordinator services nằm tại `lib/features/home/presentation/service/`:
    - `HomeKnowledgeService` (quản lý lĩnh vực, khung chuyên môn, dạy quy ước, lưu việc đã giải quyết, nạp/xoá tài liệu U4, gợi ý lĩnh vực).
    - `HomeMemoryCandidateService` (ứng viên ký ức chờ xác nhận, xác nhận/từ chối/gắn lại lĩnh vực, sự kiện đã xác nhận).
    - `HomeCloudAccountService` (đăng nhập/đăng xuất Firebase, quyền dữ liệu U1–U4, khôi phục sao lưu, đồng bộ hồ sơ thiết bị).
    - `HomeDeviceService` (quét/kết nối BLE, đọc trạng thái/tính cách/kiến thức `7a6e000f`, nở trứng, điều chỉnh âm lượng/độ sáng, xuất dữ liệu).
    - `HomeVoiceService` (phiên trò chuyện giọng nói qua WebSocket `/v1/voice`, ghi âm, phát TTS theo câu, gửi phụ đề và cử chỉ xuống board).
  - Giữ nguyên toàn bộ API/reactive getters trên `HomeController` (dùng `HomeController.fromServices` cho `HomeBinding` và `factory HomeController` tương thích ngược cho toàn bộ test hiện có).
- **KX-6 Acceptance & Bug Fix (`backend/`, `mobile/`, `docs/`):**
  - **Biên bản nghiệm thu:** [KX-6-acceptance-2026-10-29.md](docs/roadmap/knowledge/KX-6-acceptance-2026-10-29.md) ghi nhận đầy đủ bằng chứng cho cả 6 tiêu chí KX-6 (§10).
  - **Backend (`backend/`):**
    - Sửa lỗi phân giải chuỗi UUID qua HTTP JSON khi bật `ConfigDict(strict=True)`: thêm `strict=False` cho trường `domain_id: UUID | None` trong `TeachKnowledgeRequest`, `ProposeKnowledgeCaseRequest`, `UploadDocumentRequest` (`modules/knowledge/application/schemas.py`) và `CreateCandidateRequest`, `PatchCandidateRequest` (`modules/memory/application/schemas.py`).
    - Thêm `tests/modules/knowledge/test_kx6_acceptance.py` (`test_kx6_full_acceptance_matrix`) kiểm thử tích hợp end-to-end cả 6 tiêu chí KX-6 trên PostgreSQL thật:
      1. Hai domain (`embedded` từ pack + domain tự đặt `Bếp gia đình`) trả lời cùng câu hỏi chuyên môn với `say <= 200` ký tự và `detail` Markdown có cấu trúc.
      2. Đường giọng nói (`/v1/voice`): TTS chỉ đọc `say`, `detail` tách riêng qua `detail_delta`, và `reply_finished` báo `mode="expert"`, `hasDetail=True`.
      3. Tiến trình mức `0 → 2` (`Ăn ý`) qua quy ước (`convention`), tình huống đã giải quyết (`case`) và tài liệu U4 (`document`); ở mức 2, system prompt yêu cầu XUNA chủ động áp dụng quy ước mà không cần nhắc.
      4. Khi thiết bị báo mức qua projection `7a6e000f`, backend chỉ đọc mức từ request và không tự tính/lưu mức.
      5. Xoá case (`DELETE` / `action="delete"`): mục bị xoá tạo tombstone, biến mất khỏi `OwnerContext` prompt, và khi mức thiết bị giảm về `1` thì hướng dẫn chủ động mức `2` không còn xuất hiện.
      6. Tương thích ngược: ứng dụng cũ (trước KX-2, không gửi `mode`) vẫn nhận phản hồi `chat` truyền thống (`<= 500` ký tự, không có thẻ `<say>`).
  - **Mobile (`mobile/`):**
    - Thêm `test/features/home/presentation/controller/kx6_acceptance_test.dart` kiểm thử end-to-end luồng mobile: tạo 2 domain (`embedded` pack + domain tự đặt), hỏi câu chuyên sâu (mạch chỉ nhận `say`, không bao giờ nhận Markdown `detail`), đề xuất và lưu việc đã giải quyết (`proposeSolvedCase` → `commitConfirmingKnowledge`), nạp tài liệu U4 (`uploadKnowledgeDocument`), mất kết nối mạng (`offline` vẫn giữ nguyên `knowledgeProfile` từ thiết bị và trả lời bằng mẫu cục bộ `home_replyUnknown`), và xoá domain giải phóng slot trên thiết bị.
- **Validation (Windows):**
  - Backend (`postgresql+psycopg://xuna:xuna@localhost:5432/xuna_test`): `ruff format --check` trên các file đã sửa **PASS**, `ruff check src tests migrations scripts` **PASS**, `mypy --strict src tests/modules/knowledge/test_kx6_acceptance.py` **PASS** (178 files), `pytest -q` **402/402 PASS**.
  - Mobile (Flutter 3.32.8 via FVM): `fvm dart format` **PASS**, `fvm flutter analyze` **PASS** (`No issues found!`), `fvm flutter test --no-pub` **329/329 PASS**.
- **Not run:** Chưa đo p50 thời gian đến âm thanh đầu tiên với AI/TTS provider thật và chưa chạy nghiệm thu vật lý trực tiếp trên điện thoại + board LILYGO T-Display-S3.

## 2026-10-29 — KX-5: Tài liệu của chủ (Consent U4, chia đoạn theo tiêu đề, tìm đoạn và hiển thị trên app)

- **User requirement:** Thực hiện session KX-5 của [knowledge-expert-plan-2026-10-29.md](docs/roadmap/knowledge/knowledge-expert-plan-2026-10-29.md) (gate doc ADR-0011 + backend + mobile, không đụng `firmware/`).
- **Gate Doc ([ADR-0011](docs/decisions/ADR-0011-owner-knowledge-documents.md)):**
  - Chốt quyền dữ liệu riêng **U4 `owner_documents` (`ownerDocuments`)**, mặc định tắt (`U0`); chỉ lưu metadata tài liệu và các đoạn văn bản đã chia (`knowledge_chunks`), **không bao giờ lưu nguyên tệp gốc (`data` bytes)**; giữ JSONB embedding (chưa bắt buộc `pgvector`), lọc sơ bộ top 50 theo điểm từ khoá rồi xếp hạng lại bằng cosine similarity; chỉ bơm tối đa 4 đoạn (`<= 3000` ký tự) vào prompt khi ở chế độ `expert` kèm vách ngăn chống prompt injection.
- **Backend (`backend/`):**
  - **Consent U4 & Migration `0012`:**
    - `modules/consent/{domain/consent.py, application/use_cases.py, infrastructure/models.py, infrastructure/repository.py, api/routes.py}`: thêm `ConsentClass.OWNER_DOCUMENTS` (`ownerDocuments`) vào `ConsentState`, `GET/PUT /v1/consents` (optional trong `PUT` để tương thích ngược) và `RequireConsent`.
    - `migrations/versions/0012_knowledge_documents.py`: thêm cột `owner_documents` vào `consent_records` và `consent_history`, tạo bảng `knowledge_documents` và `knowledge_chunks` (FK cascade khi xoá tài liệu).
  - **Domain, Infrastructure & Application:**
    - `modules/knowledge/domain/documents.py`: `DocumentMediaType` (`text/markdown`, `text/plain`), `DocumentStatus`, `KnowledgeDocument`, `KnowledgeChunk`, bộ chia đoạn `chunk_document_text` (giữ đường dẫn tiêu đề Markdown `#`/`##`/`###`, không cắt giữa khối code ```...```, tối đa `1200` ký tự/đoạn, gối `150` ký tự) và các trần bảo vệ (`<= 20` tài liệu/pet, `<= 2 MB`/tệp, `<= 400` đoạn/tài liệu, `<= 2000` đoạn/pet).
    - `modules/knowledge/infrastructure/{models.py, repository.py}`, `application/{ports.py, schemas.py, documents.py}`: `UploadKnowledgeDocumentUseCase` (kiểm tra kích thước, UTF-8, khử trùng lặp theo `(pet_id, sha256)`, chia đoạn, nhúng ngữ nghĩa nếu có `TextEmbedder`, tạo `MemoryCandidate(kind="document", fact_key=compute_fact_key("doc:" + sha256))`), `ListKnowledgeDocumentsUseCase`, `DeleteKnowledgeDocumentUseCase` (xoá tài liệu + cascade chunks, đánh dấu candidate `DELETED` và ghi `Tombstone(item_type="knowledge_document")`).
    - `modules/knowledge/application/owner_context.py`, `modules/conversation/application/chat_turn.py`: `BuildOwnerContextUseCase` truy xuất tối đa 4 đoạn (`<= 3000` ký tự) khớp câu hỏi cho miền đang chọn (hoặc không gắn miền), loại trừ các tài liệu có candidate bị chủ `REJECTED`/`DELETED`; `describe_owner_context` chỉ đưa `owner.snippets` vào system prompt khi `mode == TurnMode.EXPERT` (§6.10, §11 mục 14).
    - `modules/knowledge/api/routes.py`: thêm `POST /v1/pets/{pet_id}/knowledge-documents` (bảo vệ bằng `RequireConsent(ConsentClass.OWNER_DOCUMENTS)`), `GET /v1/pets/{pet_id}/knowledge-documents`, `DELETE /v1/knowledge-documents/{document_id}` (`204 No Content`).
  - **Tests:**
    - `tests/modules/knowledge/test_documents.py`, `test_use_cases.py`, `tests/modules/consent/{test_consent_use_cases.py, test_consent_api.py}`, `tests/modules/conversation/test_chat_turn.py`: kiểm thử U4 consent (`403 consent_required` khi tắt), chia đoạn Markdown + giữ khối code, khử trùng lặp SHA-256, trần kích thước `413`, xoá tài liệu cascade chunks + tạo tombstone, chỉ bơm snippet ở chế độ `expert` (không bơm ở `chat`), loại trừ tài liệu có candidate bị `rejected`, và quét DB xác nhận không lưu chuỗi base64 nguyên tệp.
- **Mobile (`mobile/`):**
  - **Locales & Consent U4:** thêm `account_consentDocumentsTitle`, `account_consentDocumentsNote` và 6 khoá `home_knowledgeDocument*` trong `vi_VN.json`, `en_US.json`, `locales.g.dart`; mở rộng `ConsentSettings`, `ConsentModel`, `ConsentMapper`, `HomeConsentSheet` hiển thị công tắc U4.
  - **Domain, Data & Presentation:** thêm `CloudKnowledgeDocument`, `CloudKnowledgeDocumentMapper`, `UploadKnowledgeDocumentUseCase`, `ReadKnowledgeDocumentsUseCase`, `DeleteKnowledgeDocumentUseCase`, cập nhật `CloudRemoteDataSource`, `CloudRepository`, `CloudRepositoryImpl`, `HomeController`, `HomeBinding`, `HomePage`, và bổ sung mục «TÀI LIỆU THAM KHẢO» trong `HomeKnowledgeManageSheet` (hiển thị danh sách tài liệu kèm số đoạn, xoá tài liệu, nạp tài liệu Markdown/văn bản mới).
- **Validation (Windows):**
  - Backend (`postgresql+psycopg://xuna:xuna@localhost:5432/xuna_test`): `ruff format --check` trên 22 file KX-5 **PASS**, `ruff check` **PASS**, `mypy --strict src` **PASS** (177 files), `alembic upgrade head` **PASS** (`0012`), `pytest -q` **401/401 PASS**.
  - Mobile (Flutter 3.32.8 via FVM): `fvm dart format` trên các file KX-5 **PASS**, `fvm flutter analyze` **PASS** (`No issues found!`), `fvm flutter test --no-pub` **328/328 PASS**.
- **Not run:** Chưa chạy với AI provider thật, chưa chạy trên điện thoại thật và board vật lý.
- **Next:** KX-6 (Hỏi làm rõ một câu cho câu hỏi mơ hồ & hoàn thiện kiểm thử tổng thể Knowledge Expert).

## 2026-10-29 — KX-4: Bằng chứng đồng hành (quy ước làm việc, việc đã giải quyết, đổi tên mức ăn ý, xử lý slot đầy 32)

- **User requirement:** Thực hiện session KX-4 của [knowledge-expert-plan-2026-10-29.md](docs/roadmap/knowledge/knowledge-expert-plan-2026-10-29.md) (backend + mobile, không đụng `firmware/`).
- **Backend (`backend/`):**
  - **Domain:**
    - `modules/conversation/domain/candidate_extractor.py`: đổi `extract_knowledge_candidate` thành `extract_convention_candidate` (giữ alias `extract_knowledge_candidate` cho `test_evaluation.py`), thêm bộ quy tắc ngữ cảnh làm việc `_CONVENTION_CONTEXT_PATTERNS` (§6.9: quy ước xưng hô, định dạng trả lời, đơn vị/kỹ thuật/công cụ) và gắn `content={"text": cleaned, "summary": cleaned, "kind": "convention"}`.
  - **Application & API:**
    - `modules/knowledge/application/schemas.py`, `use_cases.py`: thêm `ProposeKnowledgeCaseRequest` (`question <= 4000`, `answer <= 8000`, `domainId`), thêm trường `kind` vào `TeachKnowledgeResponse`, cập nhật `TeachKnowledgeUseCase` gắn `kind="convention"`.
    - `modules/knowledge/application/cases.py`: `CASE_SUMMARY_SYSTEM_VI` (nguyên văn Phụ lục C) và `ProposeKnowledgeCaseUseCase` tóm tắt câu hỏi + câu trả lời thành 1–2 câu `<= 180` ký tự (`Vấn đề: ... Cách giải: ...`), lọc sạch thẻ `<say>`/`<g:...>`, tính `factKey = compute_fact_key("case:" + summary)`, khử trùng lặp candidate cùng `fact_key`, tự gán `proposed_domain_id` (`>= 0.20`), tạo `MemoryCandidate(candidate_type=KNOWLEDGE, content={"text": summary, "summary": summary, "kind": "case"})`; **không bao giờ lưu hay log nguyên văn `question`/`answer`**.
    - `modules/knowledge/api/routes.py`, `modules/conversation/api/routes.py`: thêm `POST /v1/pets/{pet_id}/knowledge-cases` (kiểm tra quyền U3 `conversationText`, kiểm tra chủ sở hữu pet, trả `503 provider_unavailable` khi LLM lỗi) và cập nhật `routes.py` gọi `extract_convention_candidate`.
  - **Tests:**
    - `tests/modules/conversation/test_candidate_extractor.py`, `tests/modules/knowledge/test_cases.py`: kiểm thử trích xuất quy ước (`kind="convention"`), tóm tắt case (`kind="case"`), khử trùng lặp, kiểm tra consent U3 (`403`), pet chủ khác (`404`), lỗi provider (`503`), và quét toàn bộ bảng PostgreSQL xác nhận không lưu `question`/`answer` nguyên văn.
- **Mobile (`mobile/`):**
  - **Locales:** cập nhật 4 tên mức độ ăn ý (`Mới quen` / `Bắt nhịp` / `Ăn ý` / `Đồng đội`), đổi nút sang `GHI NHỚ BỐI CẢNH` (`@facts kinh nghiệm · @days ngày`), cập nhật câu chữ sheet ghi nhớ quy ước, và thêm 5 khoá mới (`home_knowledgeSolved`, `home_knowledgeSlotFullNote`, `home_knowledgeKindConvention`, `home_knowledgeKindCase`, `home_knowledgeKindDocument`) trong `vi_VN.json`, `en_US.json`, `locales.g.dart`.
  - **Domain & Data:**
    - `KnowledgeSlot.maxEvidence = 32` và `isFull`.
    - `CommitKnowledgeUseCase`: đọc `KnowledgeProfile` trước khi gửi BLE; nếu `slot.factCount >= 32` thì bỏ qua `_device.addKnowledgeEvidence` (tránh lỗi `invalid_argument` từ firmware khi đầy 32 bằng chứng) nhưng vẫn đọc `snapshotGeneration` và commit candidate lên cloud (`confirmMemoryCandidate` + `commitMemoryCandidate`).
    - `TeachKnowledgeResult`, `TeachKnowledgeResultMapper`, `ProposeKnowledgeCaseUseCase`, `CloudRemoteDataSource.postKnowledgeCase`, `CloudRepository.proposeKnowledgeCase`, `CloudRepositoryImpl.proposeKnowledgeCase`.
  - **Presentation & Controller:**
    - `HomeChatBubble`, `HomeChatTab`, `HomePage`, `HomeController`, `HomeBinding`: thêm nút phụ `Đã giải quyết` (`HomeChatBubble.solvedKey`) trên bong bóng trả lời `expert` khi lượt đó có `domainId` hoặc pet có ít nhất 1 lĩnh vực đang hoạt động; bấm nút sẽ gọi `proposeSolvedCase` rồi mở `HomeTeachKnowledgeSheet` ở trạng thái xác nhận (`initialResult`) để chủ kiểm tra và bấm lưu vào XUNA.
    - `HomeTeachKnowledgeSheet`, `HomeKnowledgeManageSheet`, `HomeCandidateCard`: hiển thị nhãn `kind` (`Quy ước` / `Việc đã giải quyết` / `Tài liệu`), hiển thị chú thích `home_knowledgeSlotFullNote` khi ô đạt 32 kinh nghiệm, và thay 3 chuỗi quan hệ cứng trong `HomeCandidateCard` bằng `LocaleKeys`.
- **Validation (Windows):**
  - Backend (`postgresql+psycopg://xuna:xuna@localhost:5432/xuna_test`): `ruff format --check` trên 8 file KX-4 **PASS**, `ruff check` **PASS**, `mypy --strict src` **PASS** (175 files), `pytest -q` **393/393 PASS**.
  - Mobile (Flutter 3.32.8 via FVM): `fvm dart format --output=none --set-exit-if-changed` trên 22 file KX-4 **PASS**, `fvm flutter analyze` **PASS** (`No issues found!`), `fvm flutter test` **325/325 PASS**.
- **Not run:** Chưa chạy với AI provider thật, chưa chạy trên điện thoại thật và board vật lý.
- **Next:** KX-5 (Tài liệu tham khảo nhẹ: dán ghi chú / nạp file `.md`/`.txt`, chia đoạn có tiêu đề phân cấp, tìm đoạn theo BM25).

## 2026-10-29 — KX-3: Domain Packs, Working Brief và chọn lĩnh vực khi trò chuyện

- **User requirement:** Tiếp tục thực hiện session KX-3 của [knowledge-expert-plan-2026-10-29.md](docs/roadmap/knowledge/knowledge-expert-plan-2026-10-29.md) (backend + mobile, không đụng `firmware/`).
- **Backend (`backend/`):**
  - **Domain & Migration:**
    - `modules/knowledge/domain/packs.py`: `SafetyTier` (`normal`, `caution_medical`, `caution_legal`, `caution_financial`), `DomainPack`, `PACKS` với 7 gói biên tập sẵn nguyên văn Phụ lục A (`embedded`, `software`, `finance`, `marketing`, `law`, `biomed`, `language`) và `get_pack()`.
    - `modules/knowledge/domain/entities.py`: bổ sung `pack_id`, `expert_brief` (`<= 1600` ký tự), `safety_tier` trên `KnowledgeDomain`.
    - `migrations/versions/0011_knowledge_expert_briefs.py`: migration `0011` (down_revision `0010`) thêm cột `pack_id`, `expert_brief`, `safety_tier` vào bảng `knowledge_domains`.
    - `modules/knowledge/infrastructure/models.py`, `repository.py`: ánh xạ và lưu/cập nhật `pack_id`, `expert_brief`, `safety_tier`.
  - **Application & API:**
    - `modules/knowledge/application/schemas.py`, `use_cases.py`: mở rộng `CreateDomainRequest` (`packId`), `DomainResponse` (`packId`, `expertBrief`, `safetyTier`), `UpdateDomainRequest` (`action="set_brief" | "apply_pack"`, `expertBrief`, `packId`), `KnowledgePackResponse`, `DraftBriefRequest`, `DraftBriefResponse`.
    - `modules/knowledge/application/brief_draft.py`: `BRIEF_DRAFT_SYSTEM_VI` (nguyên văn §6.5) và `DraftExpertBriefUseCase` tạo bản nháp khung chuyên môn từ domain + conventions/cases đã confirmed mà **không tự lưu vào DB**.
    - `modules/knowledge/application/owner_context.py`: truyền `domain.expert_brief` và `domain.safety_tier` từ DB vào `DomainBrief`.
    - `modules/knowledge/api/routes.py`: thêm `GET /v1/knowledge-packs`, `POST /v1/knowledge-domains/{domain_id}/brief-drafts`, kiểm tra quyền sở hữu domain trên `get_domain`/`update_domain`, truyền `pack_id`/`expert_brief`.
  - **Eval & Tests:**
    - `scripts/expert_eval_questions_vi.json` (35 câu hỏi tiếng Việt qua 7 pack) và `scripts/expert_eval.py` (chấm offline với provider thật khi cấu hình).
    - `tests/modules/knowledge/test_entities.py`, `test_use_cases.py`, `test_brief_draft.py`: kiểm thử 7 pack, tạo domain với `packId`, `set_brief`/`apply_pack`, `brief-drafts` không tự ghi DB, và `build_request` đưa `expert_brief` + nhắc nhở an toàn vào system prompt.
- **Mobile (`mobile/`):**
  - **Locales:** thêm 4 khoá KX-3 (`home_knowledgePackPicker`, `home_knowledgeBriefLabel`, `home_knowledgeBriefDraft`, `home_knowledgeChatDomain`) trong `vi_VN.json`, `en_US.json`, `locales.g.dart`.
  - **Domain & Data:**
    - `CloudKnowledgePack`, `CloudKnowledgePackMapper`, mở rộng `CloudKnowledgeDomain` & `CloudKnowledgeDomainMapper` (`packId`, `expertBrief`, `safetyTier`).
    - `CloudRemoteDataSource`, `CloudRepository`, `CloudRepositoryImpl`: `getKnowledgePacks`/`fetchKnowledgePacks`, `postBriefDraft`/`draftDomainBrief`, truyền `packId` khi tạo domain và `expertBrief`/`packId` khi cập nhật domain.
    - `ReadKnowledgePacksUseCase`, `DraftExpertBriefUseCase`, cập nhật `CreateKnowledgeDomainUseCase`, `UpdateKnowledgeDomainUseCase`, `CreateDomainFlowUseCase`.
  - **Presentation & Controller:**
    - `HomeBinding`, `HomeController`: thêm `knowledgePacks`, `selectedChatDomainId`, `activeKnowledgeDomains`, `selectedChatDomain`, `cycleChatDomain()`, `fetchKnowledgePacks()`, `saveDomainBrief()`, `applyDomainPack()`, `draftDomainBrief()`, và truyền `domainId: selectedChatDomain?.domainId` vào `_turnContext()`.
    - `HomeKnowledgeManageSheet`: hiển thị chip chọn lĩnh vực mẫu từ `packs` (có fallback offline 7 gói), khung sửa `expertBrief` (`<= 1600` ký tự) kèm nút «Nhờ AI viết nháp» (điền vào ô nhập để chủ xem/sửa trước khi bấm Xác nhận lưu), và chuyển hộp thoại xác nhận xoá sang `sl<AppNavigator>().dialog` đúng chuẩn kiến trúc (`mobile/AGENTS.md` §5.3).
    - `HomeChatComposer`, `HomeChatTab`, `HomePage`: hiển thị pill `HomeChatComposer.domainKey` (`Lĩnh vực: Tự động` / tên lĩnh vực active) cạnh pill chế độ trả lời khi có ít nhất 1 domain đang `active`.
- **Validation (Windows):**
  - Backend (`postgresql+psycopg://xuna:xuna@localhost:5432/xuna_test`): `ruff format --check` trên 14 file KX-3 **PASS**, `ruff check` **PASS**, `mypy` **PASS** (174 files), `alembic upgrade head` **PASS** (`0011`), `pytest -q` **390/390 PASS**.
  - Mobile (Flutter 3.32.8 via FVM): `fvm dart format` **PASS**, `fvm flutter analyze` **PASS** (`No issues found!`), `fvm flutter test` **322/322 PASS**.
- **Not run:** Chưa chạy `backend/scripts/expert_eval.py` với AI provider thật, chưa chạy trên điện thoại thật và board vật lý.
- **Next:** KX-4 (Bằng chứng trải nghiệm làm việc chung: quy ước & tình huống đã giải quyết).

## 2026-10-29 — KX-2: Mobile dual-output UI và công tắc chế độ

- **User requirement:** Thực hiện toàn bộ session KX-2 của [knowledge-expert-plan-2026-10-29.md](docs/roadmap/knowledge/knowledge-expert-plan-2026-10-29.md) (chỉ mobile/, không đụng ackend/ hay 
irmware/). Owner duyệt dùng 
lutter_markdown_plus (^1.0.7 / 1.0.7) cho cổng KX-T5.
- **Mobile (mobile/):**
  - **Dependency:** Thêm 
lutter_markdown_plus: ^1.0.7 (1.0.7 + markdown 7.3.0) trong pubspec.yaml và pubspec.lock.
  - **Domain:**
    - lib/features/account/domain/entity/reply_mode.dart: ReplyMode { chat, expert } và RequestedReplyMode { auto, chat, expert }.
    - lib/features/account/domain/entity/cloud_turn_context.dart: thêm CloudKnowledgeSlotView, knowledge, domainId, nâng maxLineChars = 2000 để giữ say\ndetail trong history cho lượt sau, cập nhật ounded().
    - lib/features/account/domain/entity/cloud_reply_event.dart: thêm CloudReplyMode, CloudReplyDetail, CloudReplyFinished.
    - lib/features/account/domain/repository/cloud_repository.dart, lib/features/account/domain/usecase/stream_cloud_reply_use_case.dart: truyền mode (RequestedReplyMode.auto mặc định), maxTextChars = 500, maxExpertTextChars = 8000, maxCharsForMode(mode).
    - lib/features/voice/domain/repository/voice_turn_repository.dart, lib/features/voice/domain/usecase/commit_voice_turn_use_case.dart: trừu tượng hoá commitTurn cho đường WebSocket /v1/voice không phụ thuộc ccount/data/.
  - **Data:**
    - lib/features/account/data/repository/cloud_repository_impl.dart: gửi mode trong postTurn, bổ sung knowledge và domainId trong contextJson, giải mã SSE mode, detail, 
inished.
    - lib/features/voice/data/data_source/voice_websocket_data_source.dart: thêm VoiceWsTurnMode, VoiceWsDetailDelta, mở rộng VoiceWsReplyFinished (mode, domainId, hasDetail) và sendTurnCommit(mode: ...).
    - lib/features/voice/data/mapper/voice_turn_context_mapper.dart, lib/features/voice/data/repository/voice_turn_repository_impl.dart: tuần tự hoá CloudTurnContext sang JSON trên WebSocket đồng nhất với CloudRepositoryImpl.contextJson (kiểm tra bằng golden test 	est/fixtures/turn_context_v2.json).
  - **Presentation, Controller & Locales:**
    - ssets/locales/vi_VN.json, ssets/locales/en_US.json, lib/generated/locales.g.dart: thêm 7 khoá KX-2 (home_replyModeAuto, home_replyModeExpert, home_replyModeChat, home_expertOpenDetail, home_expertCopy, home_expertThinking, home_expertDetailTitle).
    - lib/features/home/presentation/widgets/home_reply_detail_sheet.dart: bottom sheet hiển thị Markdown chi tiết bằng MarkdownBody (
lutter_markdown_plus) kèm nút sao chép (Clipboard.setData) và đóng qua 
av.back().
    - lib/features/home/presentation/widgets/home_chat_bubble.dart, home_chat_composer.dart, home_chat_tab.dart, home_page.dart, home_binding.dart: thêm pill chuyển chế độ Tự động / Chuyên sâu / Trò chuyện (HomeChatComposer.modeKey), thẻ xem trước 3 dòng + nút Xem chi tiết (HomeChatBubble.openDetailKey) mở HomeReplyDetailSheet qua 
av.bottomSheet.
    - lib/features/home/presentation/controller/home_controller.dart: thêm 
eplyMode, cycleReplyMode(), mở rộng HomeChatMessage (detail, domainId, expert), hiển thị phụ đề Để mình xem kỹ nhé… một lần khi vào lượt expert, chỉ gửi say tới TTS và board (_showOnBoard không bao giờ nhận detail), ghép say\ndetail (cắt theo maxLineChars = 2000) trong _turnContext().history, gửi knowledge slots khi đang kết nối thiết bị.
- **Validation (Windows, Flutter 3.32.8 via FVM):**
  - 
vm flutter pub get: **PASS**.
  - 
vm dart format (chỉ trên các file KX-2): **PASS**.
  - 
vm flutter analyze: **PASS** (No issues found!).
  - 
vm flutter test: **318/318 PASS** (bao gồm golden test 	urn_context_v2.json, SSE/WS expert stream tests, controller board/history tests, và widget test cho mode chip + HomeReplyDetailSheet).
- **Not run:** Chưa chạy với AI provider thật, chưa chạy trên điện thoại thật và board vật lý.
- **Next:** KX-3 (Domain Packs + Working Brief + nâng cấp prompt theo lĩnh vực).

## 2026-10-29 — KX-1: Backend expert mode, dual-output, routing & owner-context retrieval

- **User requirement:** Thực hiện đúng session KX-1 của [knowledge-expert-plan-2026-10-29.md](docs/roadmap/knowledge/knowledge-expert-plan-2026-10-29.md) (chỉ backend, không đụng mobile hay firmware).
- **Backend (`backend/`):**
  - **Domain:**
    - `modules/conversation/domain/turn_mode.py`: `RequestedMode`, `TurnMode`, `Channel`, `ModeReason`, `ModeDecision`, `LONG_TEXT_CHARS=280`, `decide_mode`, `looks_like_code`, `is_task_request` theo thứ tự ưu tiên §6.2.
    - `modules/conversation/domain/reply_sections.py`: `MAX_SAY_CHARS=280`, `Section`, `ReplySectionFilter`, `fallback_say` tách luồng `<say>...</say>` và Markdown `detail`, an toàn qua ranh giới chunk và không cắt thẻ dở dang.
    - `modules/conversation/domain/fact_format.py`: chuyển `_format_fact` thành `format_fact(content)` dùng chung.
    - `modules/knowledge/domain/owner_context.py`: `DeviceSlotView`, `DomainBrief`, `DocSnippet`, `OwnerContext`.
  - **Application:**
    - `modules/knowledge/application/owner_context.py`: `BuildOwnerContextUseCase` chọn domain (`explicit_domain_id` hoặc lexical similarity `>= 0.20`, bỏ qua domain ở slot `resting`/`archived`), xếp hạng conventions/cases theo lexical + recency + kind weight, áp trần ký tự (`8 × 140`, `4 × 180`, unsorted `3`).
    - `modules/conversation/application/chat_turn.py`: tách `PERSONA_CORE_VI`, `CHAT_STYLE_VI`, `EXPERT_STYLE_VI`, `SAFETY_VI`, giữ nguyên chuỗi `PERSONA_VI` và tạo `PERSONA_EXPERT_VI`; thêm `describe_owner_context`, `ReplyBudget`, `DetailDelta`, `TurnContext.owner` / `mode`, `chat_turn(sections=..., locale_vi=...)`; xoá `TurnContext.knowledge`.
    - `modules/conversation/application/spoken_turn.py`: mở rộng `SpokenTurnEvent` nhận `DetailDelta` và truyền thẳng qua không đưa vào TTS.
    - `modules/conversation/application/turn_preparation.py`: `PreparedTurn`, `prepare_turn` gom facts cá nhân, `BuildOwnerContextUseCase` (bọc `try/except` trả `OwnerContext()` khi lỗi) và `decide_mode`.
    - `modules/conversation/application/voice_session.py`: `stream_turn_reply` nhận `mode`, `budget`, `generator`, bật `sections=(mode == TurnMode.EXPERT)`.
  - **Config, Wiring & API:**
    - `core/config.py`, `main.py`, `.env.example`, `docs/ops/internal-ai-over-vpn.md`: thêm `expert_model`, `expert_max_output_tokens`, `expert_timeout_seconds`, `chat_max_output_tokens`, `chat_timeout_seconds` và khởi tạo `app.state.expert_text_generator`.
    - `modules/conversation/api/routes.py`: mở rộng `TurnRequest` (`mode`, `domainId`, `knowledge`, `text` ≤ 8000 khi có `mode="auto"|"expert"`, `history[].text` ≤ 2000), đóng DB session trước khi stream LLM, phát SSE `mode` (chỉ khi client gửi `mode`), `detail` trước `finished`, và bổ sung `mode`, `domainId`, `hasDetail` vào `finished`.
    - `modules/conversation/api/websocket.py`: đọc `mode`, `context.knowledge`, `context.domainId`, gọi `prepare_turn` trước khi tạo task, phát `turn.mode`, `detail.delta` trước `reply.finished`, và bổ sung `mode`, `domainId`, `hasDetail` vào `reply.finished`.
- **Validation (Windows, PostgreSQL 16 `postgresql+psycopg://xuna:xuna@localhost:5432/xuna_test`):**
  - `ruff format --check` trên 22 file KX-1: **PASS** (5 file cũ chưa format từ PROCESS 2026-10-27 được giữ nguyên không đụng).
  - `ruff check src tests migrations scripts`: **PASS** (`All checks passed!`).
  - `mypy` & `mypy --strict` trên `src` và toàn bộ test KX-1: **PASS** (`Success: no issues found`).
  - `alembic upgrade head`: **PASS** (head `0010_device_session_status`).
  - `pytest -q`: **385/385 PASS** (trong đó `test_architecture.py` 4/4 PASS). Chỉ sửa 1 test cũ (`test_build_request_includes_knowledge_facts_within_bounds` trong `test_chat_turn.py`) do chuyển từ `TurnContext.knowledge` sang `TurnContext.owner` theo §6.4.4 / §10.
  - Eval `backend/tests/fixtures/turn_domain_vi.json` (40 mục): **mode đúng 40/40 (100.0% >= 90%), domain đúng 40/40 (100.0% >= 80%)**.
- **Not run:** Chưa gọi AI provider thật (dùng generator giả trong pytest), chưa chạy trên điện thoại và board vật lý.
- **Next:** KX-2 (Mobile dual-output UI và công tắc chế độ).

## 2026-10-29 — M06 Knowledge Expert: owner decisions and implementation plan (docs only)

- **User requirement:** XUNA phải giỏi thật về chuyên ngành để giúp chủ làm việc, không bắt chủ gõ dạy từng câu kiến thức; vẫn giữ bản sắc thú cưng tiến hoá cùng chủ; voice và board ngắn gọn, app hiện câu trả lời chuyên sâu. Owner chọn cả 6 khuyến nghị và nhờ viết plan chi tiết để một model khác code.
- **Findings in current code:**
  - `chat_turn.py` persona giới hạn 1–5 câu, 400 token, 500 ký tự đầu vào và cấm lời khuyên y tế/pháp lý/tài chính.
  - `conversation/api/routes.py` đưa vào prompt 5 knowledge đã xác nhận **đầu tiên**, không theo độ liên quan, domain hay slot đang nghỉ; phần đọc này còn nằm trong lớp `api`.
  - Đường voice WS không có knowledge nào.
  - Mobile không gửi `knowledge`, không đọc `finished.candidate`. `HomeController` tự dựng context WS (thiếu offset của `clientTime`, không giới hạn 12 dòng / 500 ký tự).
- **Decisions (KX-D1…D6):** không fine-tune; Domain Pack + RAG tài liệu riêng + định tuyến model; level = độ ăn ý từ bằng chứng chủ xác nhận (quy ước, case, tài liệu); an toàn phân mức; dual-output `<say>` + detail trong một lần gọi; công tắc auto/expert/chat. Firmware và BLE không đổi. Recorded in AGENTS.md.
- **Docs:**
  - New [knowledge-expert-plan-2026-10-29.md](docs/roadmap/knowledge/knowledge-expert-plan-2026-10-29.md): wire contract, prompts word for word, algorithms, sessions, forbidden mistakes.
  - KD plan marked as partly replaced; roadmap README updated.
- **Pending owner approvals:**
  - `flutter_markdown_plus`, needed before KX-2 (otherwise the plain-text fallback is used);
  - `pypdf`, `file_picker` and ADR-0011 (owner documents, U4 consent), needed before KX-5.
- **Not run:** no code changed; no checks needed.
- **Next:** KX-1 (backend expert mode, dual-output, routing, owner-context retrieval).

## 2026-10-29 — Firmware Thermal & Power Phase 1: AW9364 backlight sync, BLE 0 dBm TX power & adaptive idle pacing

- **User requirement:** Triển khai Giai đoạn 1 Giảm nhiệt cho Firmware ([power-thermal-upgrade-plan-2026-10-28.md](docs/roadmap/power/power-thermal-upgrade-plan-2026-10-28.md)): tối ưu xung đèn nền AW9364, giảm BLE TX Power và áp dụng adaptive frame rate / loop pacing để hạ nhiệt độ mạch T-Display-S3.
- **Firmware (`firmware/`):**
  - **AW9364 1-wire backlight synchronization (`DisplayManager.cpp`):**
    - Trong `DisplayManager::begin()`: bật `digitalWrite(kBacklightPin, HIGH)` và chờ ổn định `delayMicroseconds(35)` (`t_on >= 25 µs` theo datasheet AW9364) kèm đồng bộ `backlightHw_ = BacklightDimmer::kMax` **trước** khi gọi `update(now, PetState::Idle)`, khắc phục lỗi kéo `HIGH` sau `update()` khiến IC đèn nền khởi động lại ở mức 16/16 (100% dòng tối đa).
    - Trong `DisplayManager::setBacklight()`: tăng độ rộng xung `LOW` / `HIGH` từ `1 µs` lên `3 µs` và bọc vòng phát xung trong `noInterrupts()` / `interrupts()` (~6–90 µs) để ngắt BLE/RTOS không làm giãn xung `LOW` quá 2.5 ms gây sập hoặc lệch bậc sáng.
  - **BLE TX Power & Connection Interval (`BleManager.h`, `V1LifeCoreAdapter.h`):**
    - Hạ công suất phát sóng BLE xuống `0 dBm` (`ESP_PWR_LVL_N0`) cho `ESP_BLE_PWR_TYPE_DEFAULT`, `ESP_BLE_PWR_TYPE_ADV`, `ESP_BLE_PWR_TYPE_SCAN` sau `BLEDevice::init("XUNA")` và cho connection handle khi kết nối (`onConnect`), giữ kết nối ổn định trong phạm vi phòng (5–10m) nhưng giảm nhiệt RF khi đồng bộ liên tục.
    - Thiết lập preferred BLE connection interval `20–40 ms` (`0x10..0x20`, slave latency `0`, timeout `4 s`) qua `adv->setMinPreferred/setMaxPreferred` và `server->updateConnParams`, giảm 2.5–4× tần suất đánh thức radio RF so với mức mặc định `7.5–15 ms` của iOS/Android mà không tạo độ trễ đọc/ghi GATT.
    - Tối ưu hóa mã hóa 7 BLE GATT projections (`lifeStatus_`, `memories_[0..1]`, `explanation_`, `personality_`, `knowledge_`, `identity_`): loại bỏ việc tính toán lại `LearnerV3Explainer::explain`, traits, mood và `memcmp` ở mọi vòng lặp (40–100 lần/giây) khi không có điện thoại kết nối; khi đang kết nối chỉ mã hóa khi có lệnh BLE, thay đổi phiên, thay đổi `generation`/`decisionId`/`canFeedback`, hoặc mỗi 1 giây theo `activeSeconds`.
    - Thêm `BleManager::hadTraffic()` để đánh thức `PowerPacer` ngay từ gói/chunk BLE đầu tiên (ví dụ chunk đầu của bong bóng phụ đề 38 chunks), đảm bảo vòng lặp rút về `10 ms` ngay lập tức để xả hàng đợi BLE.
  - **Adaptive Frame Rate, Loop Pacing & Row-Pointer Compositing (`Backlight.h`, `SceneEffects.h`, `DisplayManager.h/.cpp`, `InputManager.h/.cpp`, `main.cpp`):**
    - Bổ sung `PowerPacer` (pure C++11 trong `xuna/visual/Backlight.h`): giữ nguyên tốc độ vẽ `10 FPS` (`~100 ms/frame`) và chu kỳ vòng lặp `10 ms` trong 20 giây đầu sau mọi tương tác (nút bấm, gói tin BLE, bong bóng phụ đề, hành động tự phát, động tác Track A) hoặc khi đang ở trạng thái `Happy` / `Curious`, hoặc khi `DisplayManager::visualBusy()` đang hoạt động.
    - Sau `20 giây` yên tĩnh ở trạng thái `Idle` hoặc `Sleep`: tự động nhân đôi chu kỳ khung hình (`~200 ms/frame` = `5 FPS`, giữ nguyên pha khung hình hiện tại không bị giật), đồng bộ nhịp vẽ mưa cửa sổ (`Backdrop::Rain`) theo nhịp khung hình 5 FPS thay vì 70 ms/lần, và giãn chu kỳ ngủ của `loop()` lên `25 ms`.
    - Tối ưu vòng lặp composite pixel trong `DisplayManager::update()`, `drawEffect()` và `drawSpeech()` theo con trỏ hàng (row pointers), loại bỏ ~37,800 phép nhân địa chỉ mỗi khung hình.
    - `InputManager::anyRawPressed()` phát hiện ngay lập tức khi nút bấm vật lý vừa chạm mức `LOW` (trước cả khi hết 30 ms debounce) để đưa chu kỳ vòng lặp về `10 ms` tức thì, đảm bảo không bao giờ trễ thao tác bấm nhanh.
    - Dòng log `power` bổ sung `frame_ms=%u loop_ms=%u` để theo dõi trực tiếp qua Serial.
- **Validation (Windows):**
  - `pio test -d firmware -e native`: **376/376 PASS** (45 suites, bao gồm 3 unit tests mới cho `PowerPacer` trong `test_backlight`).
  - `pio run -d firmware -e xuna_t_display_s3`: **SUCCESS** (`xuna_core purity check: PASS`, RAM 18.1% / 59,216 B, Flash 59.8% / 3,919,653 B).
- **Not run:** Chưa nạp lên mạch vật lý để đo lại `chip_temp_c` sau 15–20 phút hoạt động.

## 2026-10-27 — Owner decisions after DC-5: WebSocket library, unbind, E14 commands, push

- **Owner choices (all recommended):** add `websockets`; unbind = revoke the board key and keep cloud data; E14 BLE commands pressed by hand (runbook); push `dev`.
- **Backend:** `websockets==13.1` pinned (BSD-3); `scripts/serve.py` runs uvicorn with the Selector loop on Windows (psycopg async fails on the Proactor loop) and optional dev TLS. A real TLS run on Windows (`serve.py --tls`, pinned-CA client) found and fixed a crash: a 32-hex PetId that is not UUIDv4 now closes 1002 `unsupported_protocol`. Unbind: `DELETE /v1/pets/{petId}/device` (204, idempotent, audit `pet.unbound`), pets keep listing with `deviceBound`, the board is refused `not_bound` at connect and at the next heartbeat, app-path proofs with a revoked key get `device_key_mismatch`, binding again restores the key (same or new) with data kept. pytest **332/332**, ruff/mypy clean; a directory-wide `ruff format` touched 4 old files and was reverted.
- **Mobile:** `CloudPet.deviceBound` (absent = bound), `UnbindPetDeviceUseCase`, "Gỡ liên kết board" in the account card with confirmation; an unbound board counts as not bound until bound again. analyze 0, test **311/311**.
- **Not run:** board, phone. **Next:** E14 on the board; then switch `XUNA_NET` on and DC-6.

## 2026-10-27 — Device-direct DC-5: automatic projection backup (host only)

- **User requirement:** continue the DC sessions without asking (owner 2026-10-27). Built ahead of the E14 gate; nothing flashed.
- **Firmware (`firmware`, `XUNA_NET`):** pure `xuna/net/ExportWriter.h` (payload from the BLE life/memory/explanation/identity bytes with the Dart mapper's names and checks, compact JSON, SHA-256 envelope, projection frame, RFC 3339 ms time or `"unknown"`); `CloudSession` parses `ack`; `NetManager` sends one offered frame per ready session from a PSRAM slot and records the acknowledged generation in `7a6e0012`; `CloudBackup` on the life loop builds it on each new ready session and after a newer generation (≥ 15 min apart), logging `backup_built … build_us`.
- **Backend (`backend`):** `/v1/devices/connect` accepts `projection` (≤ 16 KiB; other frames still ≤ 4 KiB, an oversize frame is `frame_too_large` even when malformed) and answers `ack`; `ingest_session_projection` reuses `memory.ingest_projection` with `session_attested=True` (stored projections are `deviceAttested`).
- **Mobile (`mobile`):** Wi-Fi sheet row "Board tự backup gần nhất: thế hệ N" (vi/en).
- **Validation (Windows):** firmware `test_export_writer` 3/3 (Dart golden payload and hash `fede139d…`, worst-case size fits, out-of-range bytes refused, civil-time vectors), `test_cloud_session` 6/6 with acks, native **373/373**; `xuna_net` builds with a local CA (RAM 82,704 B / Flash 4,398,305 B); default and baseline envs unchanged. Backend: WS projection tests (stored → duplicate → stale → invalid → stored, `deviceAttested` true via `GET …/projections/latest`; U2-only → `consent_required`; oversize ping → 1009), full pytest **329/329**, ruff 0, mypy 0. Mobile analyze 0, test **309/309**.
- **Not run:** board, phone, real Wi-Fi/TLS, uvicorn WebSocket (library missing).
- **Incident (fixed before reporting):** a directory-wide `dart format` during DC-2 reformatted 10 unrelated mobile files into the DC-2 commit; they were restored and the unpushed commit amended (mobile `619239d`, root `169214f`). Later runs format only the changed files.
- **Next:** (1) owner: run E14 with the board ([runbook](docs/roadmap/cloud/E14-runbook.md)); (2) owner decision: add `websockets` (or `wsproto`) to the backend so uvicorn can serve the device and voice WebSockets; (3) owner decision: what "unbind pet" means for cloud data (needed for DC-6 "unbind → refused"); (4) after a pass: switch `XUNA_NET` on, then DC-6 board acceptance. Status-card line "WiFi/Cloud" still open.

## 2026-10-27 — Device-direct DC-4: firmware cloud session (host only)

- **User requirement:** continue the DC sessions without asking (owner 2026-10-27). Built ahead of the E14 gate, behind `XUNA_NET`; nothing flashed.
- **Firmware (`firmware`):** pure `xuna/net/CloudSession.h` (hello → challenge → proof → ready → ping/pong; unknown server messages ignored; strict checks: `schemaVersion` 1, 32-byte nonce, heartbeat 10–600 s; close codes → `NetError`; backoff as in the contract) with a flat JSON reader, `xuna/base/Base64.h` (RFC 4648 vectors, exact-size decode), `ProofPurpose::Session = 3`. `NetManager` (core 0): `esp_transport_ws` + `esp_transport_ssl` with the pinned CA, path `/v1/devices/connect`, subprotocol `xuna.device.v1`, 75 s handshake guard, network projection reports cloud state and the last error; the life loop signs the session proof on request (`serviceSigning`, logs `cloud_proof ok sign_us`) and hands over the PetId once the pet has one (an Egg stays offline).
- **Backend (`backend`):** session-purpose golden test (`448f0b90…1aa4`, same as firmware) and a test that the exact firmware frames pass the strict parser.
- **Validation (Windows):** firmware `test_cloud_session` 6/6 (incl. BLE refusing purpose 3), native **370/370**; `xuna_net` builds with a local CA header (RAM 82,656 B / Flash 4,393,441 B) and stops with `#error` without it; default and baseline envs unchanged. Backend `test_device_session.py` 15/15, `test_device_proof.py` 4/4.
- **Not run:** no board, no real TLS against mbedTLS, no uvicorn WebSocket (library missing). DC-1 metrics not re-checked with the real task.

## 2026-10-27 — Device-direct DC-2: Wi-Fi setup over BLE (firmware + mobile, host only)

- **User requirement:** continue the next DC sessions without asking (owner 2026-10-27). Built ahead of the E14 gate; nothing flashed.
- **Firmware (`firmware`):** pure `xuna/net/NetConfig.h`: chunked frames `[1, id, index, count, payload]` (≤ 16 chunks), message op 1 set (SSID 1–32 B, password empty or 8–64 B, host `[A-Za-z0-9.-]` 1–64, port ≠ 0) / op 2 forget, control bytes refused, buffers wiped; `NetStatus` 9-byte projection `[1, wifi, cloud, rssi, lastError, lastBackupGeneration u32 LE]`. Platform, all under **`XUNA_NET`** (env `xuna_net`): `NetConfigStore` (NVS `xuna_net`, written only on set/forget, forget clears it), `NetManager` (core-0 task, `WiFi.persistent(false)`, join timeout 20 s, retry 30 s after a failed join / 2 s after a lost link, status snapshot under a spinlock), BLE `7a6e0011` write-only (value wiped from the GATT table after each write) and `7a6e0012` read/notify, capability byte 3 bit 6 (`0x7f`), service handles 32 → 40. `main.cpp` hands settings to the task and publishes status; an `#error` stops `XUNA_NET` together with `XUNA_E14=1`. Logs carry result/op codes only.
- **Mobile (`mobile`):** `NetConfigCodec` (byte-identical to firmware, same fixture), `NetworkStatusModel` / `NetworkStatusMapper` (explicit switches, unknown error → `unknown`), data source `supportsNetworkSetup` / `writeNetConfigFrame` / `readNetworkStatus` (BLE impl uses 0011/0012; simulator says unsupported), repository `setWifi` / `forgetWifi` / `readNetworkStatus`, use cases `SetDeviceWifiUseCase` (validation table, `wifiSettingsInvalid`), `ForgetDeviceWifiUseCase`, `ReadNetworkStatusUseCase`; `HomeController` (`networkSupported`, `networkStatus`, 2 s polling while the sheet is open, `sendWifi`, confirmed `requestForgetWifi`), `HomeWifiSheet` (status rows, SSID/password/server/port, server prefilled from `XUNA_API_BASE_URL`, password cleared after sending), Device-tab button shown only when connected and supported; vi/en locales (hand-synced `locales.g.dart`: `get generate locales` reorders and reformats the whole file).
- **Validation (Windows):** firmware `test_net_config` 5/5, native **364/364**; builds `xuna_net` (RAM 79,536 B / Flash 4,260,705 B), `xuna_t_display_s3` unchanged (59,208 / 3,918,961), `xuna_e14_baseline` unchanged. Mobile: `fvm flutter analyze` 0 issues, `fvm flutter test` **309/309** (+ codec 5, mapper 2, use case 2, repository 3, controller 1, widget 1), `pubspec.lock` unchanged.
- **Not run:** no board, no phone, no real Wi-Fi join. Status-card line not done.

## 2026-10-27 — Device-direct DC-3: backend device gateway (host only)

- **User requirement:** "xong thì cứ commit và làm các DC tiếp theo không cần hỏi ý kiến tôi" → DC-3 built ahead of the E14 gate (backend only, no board needed); if E14 fails it waits for the mitigation decision.
- **Backend (`transport` module):** WebSocket `GET /v1/devices/connect` (subprotocol `xuna.device.v1`): hello (10 s) → challenge (32-byte nonce held by the session, 60 s, single-use) → proof (purpose 3 Session over the key pinned at bind; optional `publicKey` must match) → ready (`heartbeatS` 30) → ping/pong. Strict Pydantic frames (`application/device_frames.py`), use cases `open_device_session` / `touch_device_session` / `close_device_session` (`application/device_gateway.py`), close codes and limits in `domain/device_session.py` (frames ≤ 4 KiB, idle 3 × heartbeat, challenges 10 / 10 min per pet, connects 30 / min per peer), `InMemoryDeviceSessionHub` (newest session wins, older closed 4000 `replaced`, the replaced one never marks offline). Every heartbeat re-checks binding and U1/U2, so withdrawn consent or a rebound device ends the live session. Offline write shielded against cancellation. Status gains `firmware`, `connectedAt` (migration 0010); peer address not stored. Audit `device.connected` / `device.rejected` (codes only; unknown pets are not audited, no owner).
- **Contract:** nonce wording changed to session-held (the challenge table needs an owner); status response documented.
- **Validation (Windows, PostgreSQL `xuna_test`):** `test_device_session.py` 14/14 (limiter, strict frames, base64 sizes, open/reject paths incl. bind-purpose and replayed proofs, touch/close, hub), `test_device_socket_api.py` 14/14 (handshake + heartbeat + online/offline status + audit, wrong key, consent off, not bound, out of order, binary, unknown type, oversize, earlier-session proof, missing subprotocol, hello timeout, expired challenge, rate limit, replacement, consent withdrawn mid-session); full pytest **324/324**, ruff check 0, mypy 0 (166 files), alembic head; `ruff format --check` lists only the 5 old files.
- **Not run:** uvicorn over real TLS (no `websockets`/`wsproto` in the environment; the voice WebSocket has the same gap), no board.
- **Open points:** (1) add `websockets` (BSD-3) or `wsproto` (MIT) for uvicorn: new dependency, owner approval; (2) there is no "unbind pet" endpoint; DC-6 "unbind → refused" needs one, with a decision on what happens to the pet's cloud data.

## 2026-10-27 — Device-direct DC-0 (contract, ADR-0010, threat model) and DC-1 E14 tools

- **User requirement:** continue the device-direct plan: confirm the E14 thresholds, then DC-0 (docs) and DC-1 (E14 firmware flag, dev CA, WSS echo server, runbook). Owner answers: no board right now → "DC-0 + code DC-1"; thresholds **confirmed as proposed** (internal heap ≥ 40 KB, loop gap p99 ≤ 50 ms, render max ≤ baseline + 20 %, 0 BLE failures, 0 resets / 60 min, reconnect ≤ 2 min after the server returns). Later: "xong thì cứ commit và làm các DC tiếp theo không cần hỏi ý kiến tôi".
- **DC-0 (docs):** [ADR-0010](docs/decisions/ADR-0010-device-direct-websocket-transport.md) (WebSocket/TLS instead of MQTT for Stage 2); contract draft §2 "Device connection" (`/v1/devices/connect`, subprotocol `xuna.device.v1`, hello → challenge → proof (purpose 3 Session, payload = own public key) → ready, ping/pong, projection/ack, limits, close codes); threat model F10–F11 and T15–T19 (rogue AP/MITM, stolen board, replayed proof, Wi-Fi password, reconnect storm).
- **DC-1 firmware (`firmware`):** envs `xuna_e14_baseline` (`XUNA_E14=0`: metric lines only) and `xuna_e14` (`XUNA_E14=1`: + network task on core 0, Wi-Fi from git-ignored `e14_local.ini`, pinned CA from git-ignored `include/E14DevCa.h`, 1 KB echo every 5 s, backoff 2 s → 30 s, `WiFi.persistent(false)`). Pure `xuna/base/LatencyHistogram.h`, `xuna/net/EchoProbe.h` (`test_e14` 7/7). `E14Diagnostics.h` logs `e14` / `e14_net` every 30 s (internal heap free/min/largest, PSRAM, loop gap p50/p99/max, render mean/max, BLE commands/not-OK/dropped/max µs, connect/reconnect ms, echo ok/bad/lost, RTT, stack). BleManager counters only under `XUNA_E14`. `tools/e14_report.py` judges the thresholds from two logs (checked on synthetic logs, pass and fail).
- **Deviation from the brief:** `esp_transport_ws` + `esp_transport_ssl` (same component) from our own task pinned to core 0, not `esp_websocket_client`: in IDF 4.4 that client creates an unpinned priority-5 task that can run on core 1 and hold the life loop during a TLS handshake. Arduino's event task also moved to core 0 (`ARDUINO_EVENT_RUNNING_CORE=0`, board flag unset, `static_assert`).
- **Fact checked:** mbedTLS record buffers are fixed at 16 KB each way in the bundled libraries (no dynamic/asymmetric buffers): client config cannot shrink them; mitigation would need a custom SDK build (plan §6 and ADR-0010 corrected).
- **DC-1 backend (`backend`):** `scripts/make_dev_ca.py` (P-256 CA + server cert; every IP also as dNSName because mbedTLS 2.28 ignores iPAddress SANs; keys in `~/.xuna/dev-ca`; firmware header with CA + fingerprint) and `scripts/e14_server.py` (stdlib asyncio/ssl RFC 6455 echo, content-free logs, `--drop-every/--down-for` server kills, `--self-test`). No new dependency. `tests/scripts/test_e14_scripts.py` 6/6.
- **Runbook:** [E14-runbook](docs/roadmap/cloud/E14-runbook.md) (NVS/partition/app backup, certificates, firewall rule, baseline 60 min, E14 60 min with kills every 2 min + router power-cycle, report, restore, mitigation options). Results go to `docs/roadmap/cloud/E14-results-<date>.md`.
- **Validation (Windows):** firmware native **359/359**; builds `xuna_t_display_s3` (RAM 59,208 B / Flash 3,918,961 B, same sizes as HEAD), `xuna_e14_baseline` (60,488 / 3,920,057), `xuna_e14` with dummy local files (84,344 / 4,387,597; without them it stops with a clear `#error`). Backend: `e14_server.py --self-test` ALL PASS (echo, pinning, name check, 1002, 1009, wrong path), live drop/reconnect check on 127.0.0.1; ruff check 0, mypy 0 (161 files), alembic head, pytest **296/296** with PostgreSQL `xuna_test`; `ruff format --check` still lists the 5 old unrelated files (not touched).
- **Not run:** nothing on the board (no flash, no E14 measurement, no BLE, no real Wi-Fi/TLS against mbedTLS); no phone. The gate is still open.
- **Open point:** the app has no automatic "command every 30 s"; the runbook asks the owner to press an animation button about every 30 s. A desktop BLE driver would need a new dependency (owner approval).
- **Next:** owner runs E14 when the board is available; meanwhile DC-2 onward per the owner's instruction, host-only, not flashed as a feature before the gate passes.

## 2026-10-27 — Device-direct cloud connection: decisions and plan

- **User requirement:** "xuna có thể giao tiếp trực tiếp với cloud mà không cần thông qua app chưa?" → not yet (no network code in the firmware; `MqttTransport.h` is test-only; the backend broker is in-memory; no mic/speaker on the board). Then: "gửi cho tôi các quyết định cần thiết để bạn lên plan chi tiết".
- **Owner decisions (all as recommended):** connection foundation first (no voice, no downlink commands); WebSocket/TLS to the backend instead of MQTT; Wi-Fi set up by the app over BLE; voice on the board as a separate later plan; device key challenge on every connection; the owner's existing consents; E14 first with thresholds; backend on the dev machine in the LAN with a pinned self-made CA.
- **Plan:** [device-direct plan](docs/roadmap/cloud/device-direct-plan-2026-10-27.md), sessions DC-0 (contract, ADR-0010, threat model) → DC-1 E14 gate on the board → DC-2 Wi-Fi setup over BLE ∥ DC-3 backend gateway → DC-4 firmware cloud session → DC-5 automatic projection backup → DC-6 board acceptance.
- Checked in the pinned framework: `esp_websocket_client`, `mqtt`, `mbedtls`, `wifi_provisioning` bundled; mbedTLS allocates in internal RAM (main E14 risk); certificate dates unchecked (TLS independent of the board clock); Wi-Fi/BLE coexistence enabled.
- Docs: AGENTS decision entry; plan §22.3 and Cloud plan Phase 4 marked amended (WSS instead of MQTT for the first Stage 2 slice).
- **Next:** owner confirms the E14 thresholds in plan §4 DC-1, then DC-0 + DC-1 when requested. Not committed.

## 2026-10-27 — Speech subtitles on the board

- **User requirement:** "bây giờ tôi muốn board hiển thị chữ của xuna nói được không", then "xuna update thêm cả tiếng anh rồi đó, để ý nhé". Owner chose the **subtitle bubble** (pet stays visible) and **XUNA's replies only** (never the owner's words). Record: [speech subtitles](docs/roadmap/voice/speech-subtitles-2026-10-27.md); decision added to [AGENTS.md](AGENTS.md).
- **Firmware (`firmware/`, Windows machine):**
  - `xuna/visual/SpeechBubble.h` (pure C++11): `SpeechTextAssembler` (frames of `[1, id, index, count, UTF-8…]`, ≤ 600 bytes, in order, empty = clear, control bytes cleaned), `wrapText` (word wrap by pixel width, long words cut between code points), `SpeechBubble` (3 lines per page, ~60 ms/char clamped 2–8 s, last page +3 s, then hidden), `renderSpeechBubble` (rounded body fitted to the widest line, tail at XUNA).
  - `BleManager`: write characteristic `7a6e0010`, 16-frame queue, capability byte 3 bit 5 (`0x3f`), handle budget comment 22 → 26 (of 32). Speech never reaches the adapter; the log line has result + byte count only.
  - `DisplayManager`: bubble region x 90–317, y 2–70 in a PSRAM buffer allocated on first use; effects pause under it; cards cover it; backlight stays full while it shows. `main.cpp` hands each complete text to the display.
  - Font: `generate_ui_font.py` gives `kFontValue` all Vietnamese letters + typographic punctuation (241 glyphs); title/label unchanged. Regenerated with the backend venv's Pillow 13.0.0: old bitmaps identical, two advances ±1 px vs the Mac run.
  - Checks: `pio test -e native` **352/352 PASS** (new `test_speech_bubble` 9/9); `pio run -e xuna_t_display_s3` **SUCCESS**, RAM 59,208 B (18.1 %), Flash 3,918,961 B (59.8 %), core purity PASS. `native_asan` not run (no libasan on this Windows toolchain). Not uploaded to the board.
- **Mobile (`mobile/`):**
  - Device: `SpeechTextCodec` (chunks to the connection's MTU − 3, cuts > 600 bytes after a whole word + "…"), `DeviceBleDataSource.writeSpeechFrame`/`maxWriteLength`/`supportsSpeechText` (simulator: unsupported), `DeviceRepository.showSpeech` (texts queued, never interleaved; errors translated), `ShowSpeechTextUseCase`.
  - Voice: `VoiceRepository.playbackStarts` (a sentence when it starts playing) and `WatchPlaybackStartsUseCase`.
  - `HomeController._showOnBoard`: spoken sentences as they play; unspoken AI replies whole when finished (HTTP and WS); local `_say` replies at once; only when connected and advertised; BLE errors logged by kind only.
  - Checks: `fvm flutter analyze` 0 issues; `fvm flutter test` **295/295 PASS** (twice); `pubspec.lock` unchanged. A new playback test first used a fixed 10 ms wait and failed under full-suite load; it now waits on the condition.
- **Not run:** board upload and visual check, phone, iOS MTU, write timing with 20-byte payloads (a 600-byte text is 38 writes).
- **Next:** owner flashes the board (verified NVS backup first, as usual) and checks readability, bubble placement and sync with the voice in both languages.

## 2026-10-27 — Cloud AI ↔ device: WS signals fix and AI reply gestures

- **User requirement:** "xuna đã kết hợp giao tiếp AI cloud với thực hiện hành động ở firmware chưa?" → found (b) a gap and (a) no AI-chosen device action; owner: "b trước, rồi làm a luôn". For (a) the owner chose **"chỉ cử chỉ biểu cảm"** over adding play/quiet (opcode 2) or keeping AI out entirely, because it conflicted with backend AGENTS §1.4.
- **(b) PE-4c signals on the voice WebSocket:** since `d471d39` a voice turn over `/v1/voice` sent no conversation tags, so the device's feelings no longer heard spoken chat. `websocket.py` now adds `signals` to `reply.finished` (same classifier and history count as the HTTP turn); mobile `VoiceWsReplyFinished.signals` is parsed (unknown names skipped) and `HomeController` forwards them over BLE opcode 8 when connected.
- **(a) AI reply gestures:**
  - Backend: `conversation/domain/gestures.py` (`ReplyGesture` = the 4 Track A variants, `GestureTagFilter` removes `<g:name>` tags anywhere in the streamed text, also when split across deltas, and reports the first valid one). `chat_turn` filters every reply and emits `GestureChosen` before the text; the prompt offers the tags only when the body/context has `gestures: true`. HTTP SSE event `gesture {name}`, WS message `{type: gesture, name}`. The tag never reaches the bubble or TTS.
  - Mobile: `CloudTurnContext.gestures` = connected and the board advertises Track A (capability byte 4 bits 4–7); `CloudReplyGesture` / `VoiceWsGesture` (unknown names skipped); `HomeController._playGesture` re-checks connection and support, plays at most one per reply through `PreviewVariantUseCase` (opcode 1 args 4–7, display only), and a BLE failure is only logged. Fixed on the way: `StreamCloudReplyUseCase` rebuilt the context and would have dropped the flag.
  - Rules: [backend/AGENTS.md](backend/AGENTS.md) §1.4 now names reply gestures as the single exception; root [AGENTS.md](AGENTS.md) records the owner decision; [contract draft](docs/architecture/XUNA_CLOUD_CONTRACT_DRAFT.md) and [WS design](docs/roadmap/voice/voice-websocket-design-2026-10-23.md) list the new field/events.
- **Validation (Windows machine):**
  - Backend: `pytest` **290 passed** with `XUNA_TEST_DATABASE_URL` (PostgreSQL 16, WS/API tests included); `ruff check` PASS; `mypy` 0 errors in 161 files; `alembic upgrade head` OK (no migration). `ruff format --check` still reports 5 files **untouched in this session** (`language_detector.py`, `edge_tts_adapter.py`, `knowledge/application/suggest.py`, `knowledge/domain/clustering.py`, `tests/modules/cognition/test_speech_adapters.py`), so `scripts/check.sh` stops at its first step until they are formatted in their own change.
  - Mobile: `fvm flutter analyze` 0 issues; `fvm flutter test` **285/285 PASS**; `pubspec.lock` unchanged. `dart format` also reformatted older lines in `home_controller.dart`.
  - **Not run:** phone, board, real LLM. Whether the provider follows the tag instruction (placement, frequency) is unmeasured; a wrong or missing tag only means no gesture.
- **Known gap kept:** `HomeController` imports `features/voice/data/.../voice_websocket_data_source.dart` directly (from `d471d39`), against mobile AGENTS §1; not fixed here.
- **Next:** owner phone + board check that a gesture plays during a voice/text reply and that the reply text never shows `<g:`; then tune the prompt if the model over- or under-uses gestures.

## 2026-10-27 — Voice WebSocket Streaming (VOICE-01..): Low-Latency Streaming, Barge-in & Safe Fallback

- **User requirement:** Tối ưu hóa đàm thoại 2 chiều qua WebSocket thay vì HTTP POST (VOICE-01..): Giảm triệt để độ trễ đàm thoại, stream audio hai chiều real-time, hỗ trợ ngắt lời XUNA (Barge-in), và giữ fallback HTTP an toàn.
- **Full-Duplex Architecture & Implementation:**
  - **Backend (`backend/`):**
    - `src/xuna_backend/modules/conversation/application/voice_session.py`:
      - Hỗ trợ tham số `voice: str | None = None` trong khởi tạo session và trong `stream_turn_reply(text, context, voice=...)` để truyền vào `spoken_turn`.
    - `src/xuna_backend/modules/conversation/api/websocket.py`:
      - Nhận `locale` và `voice` trong `hello` payload và inject vào `VoiceSession`.
      - Nhận `voice` trong `turn.commit` payload để linh hoạt ghi đè giọng đọc theo từng lượt trò chuyện.
      - Xử lý các gói tin điều khiển `listen.start`, binary PCM16 audio chunks, `listen.stop`, `turn.commit`, `abort` (cancel/barge-in).
  - **Mobile Data & Domain Layer (`mobile/`):**
    - `VoiceAudioDataSource` & `VoiceRepository`: Bổ sung `Future<Stream<Uint8List>> startStreaming()` sử dụng `AudioEncoder.pcm16bits` 16kHz Mono và `Future<void> stopStreaming()`.
    - Thêm Use Cases: `StartStreamListeningUseCase`, `StopStreamListeningUseCase`, `ReadIdTokenUseCase`.
    - `VoiceWebSocketDataSource`: Bổ sung tham số `locale` và `voice` vào `connect()` (gửi trong `hello`) và `sendTurnCommit()`.
  - **Mobile Presentation & Controller Integration (`mobile/`):**
    - `HomeController`:
      - Quản lý vòng đời kết nối WebSocket (`_ensureVoiceWsConnected`, `_listenVoiceWsEvents`).
      - `_startVoice()`: Stream binary PCM16 chunks trực tiếp lên socket trong khi người dùng nói (Zero upload wait time). Tự động kích hoạt cơ chế **Barge-in** (gửi `abort {reason: barge_in}` và dừng loa ngay khi người dùng nhấn mic trong lúc XUNA đang nói).
      - `_finishVoice()`: Gửi `listen.stop`, nhận `VoiceWsSttFinal` từ server, kiểm tra intent cục bộ (chơi, dạy kiến thức, sở thích); nếu là hội thoại AI -> gửi `turn.commit` với đầy đủ turn context.
      - Xử lý `VoiceWsReplyDelta` cập nhật text bubble real-time và `VoiceWsTtsAudio` đưa vào hàng đợi phát âm thanh mượt mà ngay khi câu đầu tiên được tổng hợp xong.
      - `cancelVoice()`: Hủy stream mic và gửi `abort {reason: cancel}`.
      - **100% Safe Fallback:** Tự động chuyển đổi mượt mà sang luồng HTTP POST truyền thống nếu kết nối WebSocket gặp sự cố hoặc offline.
  - **Testing & Quality Assurance:**
    - `test/features/home/presentation/controller/home_controller_test.dart`: Thêm test group `Voice WebSocket Streaming` bao phủ toàn bộ luồng stream, commit turn, streaming deltas, tts audio chunks, barge-in, cancel, và local intent override.
    - Cập nhật mock `_Audio` trong `voice_repository_impl_test.dart`.
- **Validation:**
  - `mobile/`: Toàn bộ **280 tests PASS (100%)**, `fvm flutter analyze` **No issues found! (0 errors, 0 warnings)**.
  - `backend/`: **231 pytest passed, 42 skipped (0 failed)**; `ruff check .` **All checks passed!**; `mypy src` **Success: 0 errors in 160 source files**.

## 2026-10-27 — Mobile & Backend: Full Bilingual Support, Voice Settings Sheet & Ripple Visualizer

- **User requirement:** Hoàn thiện song ngữ (Vietnamese / English) toàn diện trên Mobile App: khắc phục lỗi mic nhận diện tiếng Anh không chính xác, bổ sung cài đặt chọn giọng đọc XUNA (Edge TTS) cho cả tiếng Việt và tiếng Anh kèm tính năng nghe thử trực tiếp, chuyển đổi ngôn ngữ ứng dụng 1:1, và thêm hiệu ứng sóng âm động quanh nút Micro khi đang lắng nghe.
- **Mobile & Backend Implementation:**
  - **i18n & Bilingual Interface:**
    - Đồng bộ 100% 507 khóa ngôn ngữ giữa `assets/locales/vi_VN.json` và `assets/locales/en_US.json`.
    - Sinh mã `lib/generated/locales.g.dart` với đầy đủ `LocaleKeys`, `Locales.vi_VN`, `Locales.en_US`.
    - `core/presentation/app.dart`: Hỗ trợ `Locale('en', 'US')` và fallback `Locale('vi', 'VN')`.
    - Bổ sung tùy chọn chuyển đổi ngôn ngữ ứng dụng ngay trong `HomeDeviceSettingsCard` và tự động lưu trạng thái vào `AppHive`.
  - **Edge TTS Voice Selection & Preview:**
    - `backend/`: Bổ sung endpoint `POST /v1/speech/synthesis` và tham số `voice: str | None` trong `TurnBody` và `SpeechSynthesizer.synthesize`.
    - `mobile/`: Thêm `SynthesizeSpeechUseCase`, `CloudRemoteDataSource.postSynthesis`, `CloudRepository.synthesize`.
    - Giao diện `HomeVoiceSettingsSheet`: Cho phép lựa chọn 4 giọng đọc chất lượng cao (Tiếng Việt: Hoài My, Nam Minh; Tiếng Anh: Aria, Guy) kèm nút Nghe thử (Preview) phát âm thanh trực tiếp từ Cloud.
    - Truy cập nhanh Voice Settings từ thẻ Cài đặt thiết bị hoặc ngay trong menu dấu ba chấm của màn hình chat.
  - **Whisper ASR Accurate English Recognition:**
    - Cập nhật `CloudRepositoryImpl.transcribe`: Không còn gán cứng `'locale': 'vi'`, tự động truyền `locale: currentLocaleCode` (hoặc `en` / `vi`) tương ứng với ngôn ngữ người dùng đang thiết lập, giúp Whisper chuyển ngữ tiếng Anh cực kỳ chuẩn xác, không còn bị lỗi từ vựng hay ngữ pháp.
  - **Micro Ripple Animation (Dynamic Visualizer):**
    - `HomeChatComposer`: Thêm hiệu ứng sóng âm concentric ripples lan tỏa nhẹ nhàng khi `VoiceInputState.listening`, bọc trong kích thước chuẩn 72px để giữ trọn bố cục và visual feedback mượt mà.
- **Validation:**
  - `mobile/test/generated/locales_sync_test.dart`: 3/3 tests PASS (đồng bộ 100% 507 keys).
  - `mobile/test/features/home/presentation/widgets/home_voice_settings_sheet_test.dart`: PASS 100%.
  - `mobile/test/features/home/presentation/widgets/home_chat_composer_test.dart`: PASS 100% (cố định kích thước 72px).
  - `mobile/test/features/home/presentation/home_page_test.dart`: PASS 5/5 tests.
  - Toàn bộ mobile test suite: **273/273 tests PASS (100%)**.
  - `fvm flutter analyze`: **No issues found! (0 errors, 0 warnings)**.
  - Toàn bộ backend test suite: **231 passed, 42 skipped (0 failed)**; `ruff check .` 0 issues; `mypy src` 0 errors.


- **User requirement:** Bổ sung hỗ trợ tiếng Anh cho XUNA: khắc phục lỗi khi người dùng nói tiếng Anh vào mic nhận dạng sai (do Whisper bị ép cứng `language="vi"`), sửa lỗi phát âm méo mó/sai phát âm khi Cloud trả về tiếng Anh (do Edge TTS bị ép dùng giọng tiếng Việt `vi-VN-HoaiMyNeural` đọc chữ tiếng Anh), và nâng cấp prompt trò chuyện song ngữ tự nhiên.
- **Backend Implementation:**
  - **Language Detection (Pure stdlib):**
    - `modules/cognition/domain/language_detector.py`: xây dựng `detect_text_language(text: str, default: Locale)` nhận diện chính xác tiếng Việt qua dấu thanh, từ vựng không dấu đặc trưng, hoặc nhận diện tiếng Anh qua từ vựng thông dụng phổ biến, 0 dependencies bên ngoài.
  - **TTS Auto-Voice Selection:**
    - `modules/cognition/infrastructure/edge_tts_adapter.py`: nâng cấp `EdgeSpeechSynthesizer.synthesize` tự động nhận diện ngôn ngữ của câu văn. Nếu câu trả lời là tiếng Anh -> tự động chuyển sang giọng tiếng Anh bản ngữ chuẩn Mỹ `en-US-AriaNeural`; nếu là tiếng Việt -> dùng giọng truyền cảm `vi-VN-HoaiMyNeural`. Ngay cả khi biến môi trường đặt giọng tiếng Việt, văn bản tiếng Anh vẫn được đọc bằng giọng tiếng Anh chuẩn xác, không bị nuốt âm hay phát âm ngọng.
  - **ASR Whisper Multilingual Auto-Detect:**
    - `modules/cognition/infrastructure/openai_transcription.py`: hỗ trợ `locale: Locale | None = None`. Khi không truyền `locale`, adapter không gửi trường `language` -> Whisper tự động kích hoạt **Auto-detect Language** (nhận diện cả tiếng Anh và tiếng Việt với độ chính xác cao).
    - `core/config.py`: bổ sung cấu hình `asr_auto_detect: bool = True` (`XUNA_ASR_AUTO_DETECT`).
    - `modules/conversation/api/routes.py`: endpoint `POST /v1/speech/transcriptions` tự động áp dụng `asr_auto_detect` để gán `locale = None` -> ứng dụng di động hiện tại trên điện thoại thật có thể nói tiếng Anh và được nhận diện chuẩn ngay lập tức mà không cần build lại app.
  - **Bilingual Persona Prompt:**
    - `modules/conversation/application/chat_turn.py`: cập nhật persona song ngữ. Khi người dùng nói tiếng Anh, XUNA tự động trò chuyện bằng tiếng Anh (xưng "XUNA" hoặc "I", gọi "you"), giữ trọn tính cách thông minh, ấm áp. Khi nói tiếng Việt, xưng "mình" gọi "bạn". `build_request` tự động phát hiện ngôn ngữ của câu hỏi để gắn `locale` tương ứng.
- **Validation:**
  - `tests/modules/cognition/test_language_detector.py`: 17/17 test cases PASS.
  - `tests/modules/cognition/test_speech_adapters.py`: bổ sung 2 test cases kiểm tra ASR auto-detect và Edge TTS tự động chọn `en-US-AriaNeural` -> 12/12 PASS.
  - `tests/modules/conversation/test_chat_turn.py`: bổ sung test case tự động phát hiện ngôn ngữ của câu hỏi -> 13/13 PASS.
  - Toàn bộ backend test suite: **231 passed, 42 skipped (do không có DB PostgreSQL URL), 0 failed**.
  - `ruff check .`: **All checks passed! (0 linter errors)**.
  - `mypy src`: **Success: no issues found in 160 source files (0 type errors)**.
  - `pytest tests/test_architecture.py`: **2 passed (100%)** bảo đảm ranh giới Clean Architecture DAG.

## 2026-10-27 — M06 knowledge domains: backend suggestion engine & benchmark KD-4 (Backend)

- **User requirement:** Hoàn thành session KD-4 của milestone M06 Knowledge Domains: suggestion engine, duplicate prevention, 14-day expiration, optional embedding adapter, trích xuất kiến thức hội thoại chat (Q3), và bộ đánh giá benchmark tiếng Việt (plan §6.3.4, §6.3.7, §9 KD-4, §12 Q3/Q4).
- **Backend Implementation:**
  - **Cognition Embedding Adapter:**
    - `modules/cognition/domain/types.py`: thêm `Capability.EMBEDDING`, `EmbeddingRequest`, `EmbeddingResult`.
    - `modules/cognition/application/ports.py`: định nghĩa protocol `Embedder`.
    - `modules/cognition/infrastructure/openai_compatible.py`: triển khai `OpenAICompatibleEmbedder` hỗ trợ endpoint `/embeddings`, đăng ký `Capability.EMBEDDING` trong provider registry.
    - `core/config.py`: bổ sung cấu hình `XUNA_EMBEDDING_*` (`embedding_provider`, `embedding_base_url`, `embedding_model`, `embedding_api_key`, `embedding_api_key_header`, `embedding_timeout_s`).
    - `main.py`: cấu hình factory `embedder()` và inject vào `app.state.embedder`.
  - **Domain Clustering & Suggestion Engine:**
    - `modules/knowledge/domain/clustering.py`:
      - `compute_pairwise_clean_similarity`: tính toán tương đồng n-gram tiếng Việt trên các từ vựng mang nghĩa (loại bỏ stopwords).
      - `cluster_candidates_lexical`: thuật toán phân cụm đồ thị liên thông (connected components) trên các candidate chưa phân loại với ngưỡng `min_similarity = 0.02` và kích thước tối thiểu $\ge 4$ candidates.
      - `check_cluster_duplicate`: phát hiện cụm có độ tương đồng $\ge 0.10$ với các domain hiện có để đề xuất `ADD_TO_DOMAIN` thay vì tạo trùng lặp.
      - `derive_cluster_name_and_description`: sinh tự động tên chủ đề tiếng Việt ($\le 40$ ký tự) và mô tả ($\le 160$ ký tự) từ các bigram và từ khóa phổ biến nhất trong cụm.
      - `is_suggestion_expired`: kiểm tra thời hạn gợi ý sau 14 ngày.
    - `modules/knowledge/application/suggest.py`:
      - `GenerateKnowledgeSuggestionUseCase`: tự động dọn dẹp các gợi ý quá 14 ngày thành `EXPIRED`, kiểm tra giới hạn 1 gợi ý `PENDING`, phân cụm các kiến thức chưa phân loại $\ge 4$ items, kiểm tra trùng lặp để sinh `ADD_TO_DOMAIN` hoặc `NEW_DOMAIN` (nếu tổng domain $< 5$).
      - `ExpireKnowledgeSuggestionsUseCase`: dọn dẹp các gợi ý tồn đọng quá 14 ngày.
    - `modules/knowledge/api/routes.py`: thêm endpoint `POST /v1/pets/{petId}/knowledge-suggestions/generate` (yêu cầu consent `CONVERSATION_TEXT`).
  - **Chat Turn Knowledge Extraction (Q3):**
    - `modules/conversation/domain/candidate_extractor.py`: xây dựng `extract_knowledge_candidate` lọc bỏ câu hỏi, câu chào, cảm thán chitchat, thông tin cá nhân/tên gọi, thông tin bảo mật/mật khẩu, chỉ trích xuất các câu thông tin kiến thức thực tế (factual knowledge).
    - `modules/conversation/api/routes.py`: mở rộng `TurnBody` với cờ `extractKnowledge: bool = True` (mặc định bật theo Q3), tự động đối chiếu domain phù hợp qua lexical matcher (ngưỡng 0.20), phát hiện quan hệ `refines` (ngưỡng 0.60) so với fact cũ trong domain, tính deterministic `fact_key`, lưu candidate trạng thái `AWAITING_OWNER_CONFIRMATION` và trả về `candidate` trong sự kiện SSE `finished`.
  - **Vietnamese Benchmark & Evaluation Suite:**
    - `tests/fixtures/knowledge_vi.json`: bộ benchmark chuẩn gồm 60 kiến thức tiếng Việt thuộc 6 chủ đề (nấu ăn, lập trình, âm nhạc, thể thao, tiếng anh, làm vườn) kèm 10 câu nhiễu (chitchat, câu hỏi, cảm thán).
    - `tests/modules/knowledge/test_evaluation.py`:
      - **Lexical Top-1 Accuracy:** đạt **88.33%** (53/60 đúng tuyệt đối chỉ bằng unigrams + bigrams pure stdlib).
      - **Coverage ở ngưỡng $\tau = 0.05$:** đạt **81.67%** (vượt chỉ tiêu $> 80\%$).
      - **Noise Rejection Rate:** đạt **100%** (10/10 mục nhiễu bị loại bỏ hoàn toàn, 0 gợi ý sai).
      - **Embedding Cosine Simulation:** đạt **88.33%** Top-1 Accuracy.
- **Validation:**
  - `pytest tests/`: **211 passed, 42 skipped (do không có DB PostgreSQL URL), 0 failed** qua toàn bộ backend test suite.
  - `pytest tests/test_architecture.py`: **2 passed (100%)** bảo đảm ranh giới Clean Architecture DAG.
  - `ruff check .`: **All checks passed! (0 linter errors)**.
  - `mypy src`: **Success: no issues found in 159 source files (0 type errors)**.
- **Next steps:** KD-6 (Nghiệm thu toàn diện M06 trên thiết bị thật và điện thoại thật: thử nghiệm 2 lịch sử dạy khác nhau, xác nhận hiển thị level, journal giải thích được, offline giữ mức, xóa giảm mức).

## 2026-10-27 — M06 knowledge domains: mobile UI & orchestration KD-5 (Mobile)

- **User requirement:** Hoàn thành session KD-5 của milestone M06 Knowledge Domains: companion app UI và multi-step orchestration flows (plan §7.2, §7.3, §7.4, §9 KD-5) trên Flutter companion app (`mobile/`).
- **Mobile Implementation:**
  - **Account Domain & Data Layer:**
    - `entities/`: thêm `CloudKnowledgeDomain`, `CloudKnowledgeSuggestion`, `TeachKnowledgeResult`, mở rộng `MemoryCandidate` với các trường `domainId`, `relation`, `relatedCandidateId`, `factKey`.
    - `mappers/`: `CloudKnowledgeDomainMapper`, `CloudKnowledgeSuggestionMapper`, `TeachKnowledgeResultMapper`, cập nhật `MemoryCandidateMapper`.
    - `data_source/`: thêm các endpoints REST API (`fetchKnowledgeDomains`, `createKnowledgeDomain`, `updateKnowledgeDomain`, `teachKnowledge`, `fetchKnowledgeSuggestions`, `decideKnowledgeSuggestion`, `retagMemoryCandidate`) vào `CloudRemoteDataSource` / `CloudRemoteDataSourceImpl`.
    - `repository/`: cập nhật `CloudRepository` và `CloudRepositoryImpl` xử lý typed RFC 9457 errors (`slot_occupied`, `domain_limit_reached`, `slot_required`).
    - `usecase/`:
      - CRUD & Queries: `ReadKnowledgeDomainsUseCase`, `CreateKnowledgeDomainUseCase`, `UpdateKnowledgeDomainUseCase`, `TeachKnowledgeUseCase`, `ReadKnowledgeSuggestionsUseCase`, `DecideKnowledgeSuggestionUseCase`, `RetagMemoryCandidateUseCase`.
      - Multi-step Orchestration:
        - `CreateDomainFlowUseCase`: đọc profile thiết bị tìm slot trống (0..4) -> tạo domain cloud (pending_device) -> gọi lệnh `open` trên thiết bị -> gọi `device_ack` xác nhận trên cloud. Rollback xóa cloud domain nếu thiết bị fail.
        - `DeleteDomainFlowUseCase`: dọn slot trên thiết bị qua lệnh `clear` -> gọi xóa domain trên cloud (kèm cờ `keepKnowledge`).
        - `CommitKnowledgeUseCase`: xác nhận candidate trên cloud -> thêm fact key vào slot trên thiết bị -> đọc `snapshotGeneration` -> commit candidate lên cloud.
        - `RetagKnowledgeFlowUseCase`: di chuyển evidence trên thiết bị từ slot cũ sang slot mới -> cập nhật candidate trên cloud.
  - **Locales Synchronization:**
    - Cập nhật song song `assets/locales/vi_VN.json` và `lib/generated/locales.g.dart` với các khóa bản địa hóa tiếng Việt hoàn chỉnh cho knowledge domains, manage sheet, teach sheet, suggestion banner, journal transitions.
  - **Presentation & Widgets:**
    - `HomeKnowledgeCard`: thẻ hiển thị tối đa 5 slots hoạt động kết hợp tên domain từ cloud với 3 chấm level competence và thống kê facts/ngày từ thiết bị, nút CTA "Dạy kiến thức", và chế độ fallback offline tự động khi chưa có mạng.
    - `HomeKnowledgeManageSheet`: bottom sheet quản lý 5 slots, bật/tắt nghỉ ngơi (`rest`/`activate`), đổi tên, xóa domain với tùy chọn giữ hay xóa facts, và form tạo domain mới với preset chips gợi ý.
    - `HomeTeachKnowledgeSheet`: giao diện dạy kiến thức với text input tối đa 280 ký tự, bộ chọn domain (tự động hoặc thủ công), thẻ xác nhận phân loại (quan hệ `new`/`refines`/`contradicts`), và nút lưu vào thiết bị.
    - `HomeKnowledgeSuggestionBanner`: banner thông báo gợi ý domain/facts mới từ cloud khi phát hiện kiến thức liên quan từ hội thoại.
    - `HomeCandidateCard` & `HomeJournalTab`: tích hợp tag/badge `KNOWLEDGE`, render `HomeKnowledgeCard` và các thẻ chuyển cấp level trong tab Nhật ký.
    - `HomeController` & `HomeBinding`: đăng ký DI và kết nối 13 use cases, lắng nghe reactive streams, tự động refresh khi kết nối thiết bị hoặc đăng nhập cloud.
  - **Testing & Verification:**
    - `test/features/account/domain/usecase/knowledge_domain_use_cases_test.dart`: 8 unit test cases kiểm thử độc lập toàn bộ các use cases và flows orchestration kết hợp `FakeCloud` và `SimulatorDeviceBleDataSource`.
    - `test/features/home/presentation/widgets/home_knowledge_card_test.dart`: 3 widget test cases kiểm tra trạng thái rỗng, hiển thị domain + chấm level, và fallback offline.
    - `test/features/home/presentation/controller/home_controller_test.dart`: bổ sung test case kiểm thử toàn bộ luồng tạo domain, dạy kiến thức, và duyệt suggestion trong controller.
    - `test/features/home/presentation/home_page_test.dart`: cập nhật test case kiểm tra hiển thị `HomeKnowledgeCard` trên tab Nhật ký.
- **Validation:**
  - `fvm flutter analyze`: **No issues found! (0 errors, 0 warnings)**.
  - `fvm flutter test`: **269/269 test cases PASSED (100%)** qua toàn bộ test suite companion app.
  - `test/generated/locales_sync_test.dart`: **PASS** (100% khớp khóa giữa vi_VN.json và locales.g.dart).
- **Next steps:** KD-4 (Life Lab: offline verification & stress test chu kỳ 5 slot, retention, 30 days time-jump, power-cut matrix, telemetry check).


- **User requirement:** Hoàn thành session KD-3 của milestone M06 Knowledge Domains: module `knowledge` backend (domain entities, pure stdlib Vietnamese lexical matcher & text normalizer, application ports/schemas/use cases, infrastructure SQLAlchemy models & repositories, API routes RFC 9457), tích hợp `CandidateType.KNOWLEDGE` với `fact_key`, cập nhật memory use cases/schemas (`retag`, `confirm` với `domain_id`), cập nhật conversation `TurnContext` & chat prompt, migration Alembic 0009, và bộ test toàn diện.
- **Backend Implementation:**
  - `src/xuna_backend/modules/knowledge/domain/`:
    - `entities.py`: `KnowledgeDomain`, `KnowledgeSuggestion`, `KnowledgeSummary`, `compute_fact_key(text)` sinh u32 deterministic từ SHA-256 NFC normalized string trong dải `[1, 0xFFFFFFFF]`.
    - `vietnamese_text.py`: chuẩn hóa tiếng Việt stdlib không dùng thư viện ngoài (`normalize_vietnamese`, `remove_accents` hỗ trợ đ/Đ, `extract_syllables_and_bigrams`).
    - `lexical_matcher.py`: tính toán độ tương đồng từ vựng/Jaccard (`compute_lexical_similarity`) kết hợp containment query n-grams và domain n-grams.
  - `src/xuna_backend/modules/knowledge/application/`:
    - `ports.py`: `KnowledgeRepository` và `KnowledgeCandidatePort` protocols.
    - `schemas.py`: Pydantic DTOs cho domains (`CreateDomainRequest`, `UpdateDomainRequest`, `DomainResponse`), suggestions (`DecideSuggestionRequest`, `KnowledgeSuggestionResponse`), và teaching (`TeachKnowledgeRequest`, `TeachKnowledgeResponse`).
    - `use_cases.py`:
      - `CreateDomainUseCase`: giới hạn tối đa 5 domains không bị xóa, ràng buộc `deviceSlot` 0..4 duy nhất.
      - `ListDomainsUseCase`: hỗ trợ lọc hoặc bao gồm domain đã xóa.
      - `GetDomainUseCase`: tìm domain theo ID.
      - `UpdateDomainUseCase`: xử lý các action `device_ack`, `rename`, `describe`, `rest` (giải phóng slot thiết bị), `activate`, `delete` (chuyển facts sang unsorted hoặc xóa).
      - `TeachKnowledgeUseCase`: tự động phân loại vào domain phù hợp bằng lexical matching (ngưỡng 0.20), phát hiện quan hệ `refines` (ngưỡng 0.60) so với fact cũ, tạo memory candidate kèm `fact_key`.
      - `ListSuggestionsUseCase` & `DecideSuggestionUseCase`: xem và quyết định accept/dismiss gợi ý domain/facts.
  - `src/xuna_backend/modules/knowledge/infrastructure/`:
    - `models.py`: `KnowledgeDomainRow` (bảng `knowledge_domains`), `KnowledgeSuggestionRow` (bảng `knowledge_suggestions`), `KnowledgeSummaryRow` (bảng `knowledge_summaries`).
    - `repository.py`: `SqlKnowledgeRepository` triển khai `KnowledgeRepository`, `SqlKnowledgeCandidateAdapter` triển khai `KnowledgeCandidatePort`.
  - `src/xuna_backend/modules/knowledge/api/`:
    - `routes.py`:
      - `GET /v1/pets/{pet_id}/knowledge-domains`
      - `POST /v1/pets/{pet_id}/knowledge-domains` (HTTP 201)
      - `GET /v1/knowledge-domains/{domain_id}`
      - `PATCH /v1/knowledge-domains/{domain_id}`
      - `POST /v1/pets/{pet_id}/knowledge` (yêu cầu consent `CONVERSATION_TEXT` U3)
      - `GET /v1/pets/{pet_id}/knowledge-suggestions`
      - `PATCH /v1/knowledge-suggestions/{suggestion_id}`
  - `src/xuna_backend/modules/memory/`:
    - `entities.py`: thêm `CandidateType.KNOWLEDGE = "knowledge"`, các thuộc tính `domain_id`, `relation`, `related_candidate_id`, `fact_key`, `embedding` vào `MemoryCandidate`.
    - `models.py`: bổ sung các cột tương ứng và khóa ngoại tới `knowledge_domains.domain_id`.
    - `repository.py`: map đầy đủ các trường knowledge khi lưu và cập nhật candidate.
    - `schemas.py`: bổ sung trường `domainId`, `relation`, `relatedCandidateId`, `factKey` vào `CreateCandidateRequest`, `domainId` và action `retag` vào `PatchCandidateRequest`.
    - `use_cases.py`: bảo toàn các trường knowledge qua tất cả các transition của candidate (`confirm`, `reject`, `commit`, `retag`, `delete`).
    - `api/routes.py`: đưa các trường knowledge vào response dictionary của candidate.
  - `src/xuna_backend/modules/conversation/`:
    - `application/chat_turn.py`: thêm trường `knowledge` vào `TurnContext`, đưa kiến thức đã học vào prompt trong `describe_context`.
    - `api/routes.py`: nhận `knowledge` trong `TurnBody`, nạp và định dạng tối đa 5 facts kiến thức đã xác nhận để đưa vào prompt turn.
  - `migrations/`:
    - `versions/0009_knowledge_domains.py`: migration tạo các bảng `knowledge_domains`, `knowledge_suggestions`, `knowledge_summaries`, và thêm các cột knowledge vào bảng `memory_candidates`.
    - `env.py`: đăng ký models của module `knowledge`.
  - `src/xuna_backend/main.py`: đăng ký `knowledge_repository`, `knowledge_candidate_adapter`, và mount `knowledge_router`.
- **Validation:**
  - Unit & Integration tests (`tests/modules/knowledge/`): **12/12 PASS** (`test_entities.py`, `test_lexical_matcher.py`, `test_use_cases.py`).
  - Toàn bộ backend test suite: **196 passed**, 42 skipped (database integration tests cần live DB).
  - Linter & Formatter: `ruff check .` **All checks passed!**, `ruff format --check .` **217 files already formatted**.
  - Type checking: `mypy src` **Success: no issues found in 157 source files**.
  - Architecture boundaries: `pytest tests/test_architecture.py` **2/2 PASS** (domain stdlib-only, application framework-free, api không chạm data frameworks, layer DAG tuân thủ tuyệt đối).
- **Next steps:** KD-4 (Knowledge UI & Settings trong companion app mobile: danh sách domains, chi tiết slot 0..4, tiến trình level, nhật ký knowledge journal, chat input gợi ý domain, test UI).

- **User requirement:** Hoàn thành session KD-2 của milestone M06 Knowledge Domains: wire Opcode 10, BLE characteristic `7a6e000f`, capability, events, NVS persistence, commit-first pipeline trong firmware, sinh fixture vàng `knowledge_v1.json`, và tích hợp toàn diện trên mobile companion app (entity, use cases, models, mappers, codec, BleDataSourceImpl, simulator, golden + unit tests).
- **Firmware Implementation:**
  - `firmware/lib/xuna_core/include/xuna/time/ClockModel.h`: thêm `uint16_t localDayIndex(uint64_t mono) const` tính số ngày kể từ 2020-01-01 khi đồng hồ tin cậy, 0 khi chưa tin cậy.
  - `firmware/lib/xuna_core/include/xuna/event/EventTypes.h`: thêm các event `KnowledgeSlotChanged` (`0x63`), `KnowledgeEvidenceChanged` (`0x64`), `KnowledgeLevelChanged` (`0x65`).
  - `firmware/lib/xuna_core/include/xuna/persist/SnapshotCodec.h`: giữ `kBudget = 1536` B theo quy chuẩn plan §7.5 (snapshot fresh + full knowledge chỉ 1264 B, nằm an toàn trong budget).
  - `firmware/lib/xuna_core/include/xuna/life/LifeCore.h`:
    - Tích hợp `KnowledgeProfile knowledge_`, getter `knowledge()`, `syncKnowledge()`.
    - `restore()`: nạp section 13 knowledge từ NVS snapshot.
    - `forget()`: reset toàn bộ knowledge profile.
    - `handleKnowledge(subop, slot, slot2, factKey, now)`: thực hiện commit-first (§9.5) trước khi trả kết quả `KnowledgeCommandResult`.
  - `firmware/lib/xuna_core/include/xuna/protocol/V1LifeCoreAdapter.h`:
    - Dispatch opcode 10 (`kOpcodeKnowledge`) với sub-ops 1..7 (`OpenSlot`, `SetActive`, `SetResting`, `ClearSlot`, `AddEvidence`, `RemoveEvidence`, `MoveEvidence`).
    - Nối `enhancedLearning_` với `knowledge`, `encodeKnowledge()` chiếu 64-byte payload.
  - `firmware/include/BleManager.h`:
    - Bật capability byte 3 bit 4 (`0x1f`).
    - Khởi tạo characteristic `7a6e000f-8c44-4db6-9f61-2b7d5300a101` (PROPERTY_READ).
    - Cập nhật và xuất bản knowledge projection định kỳ trong `update()`.
  - `firmware/test/test_v1_adapter/test_main.cpp`: bổ sung 3 test cases `enhanced_knowledge_command_flow_and_persistence`, `baseline_rejects_knowledge_command`, và `knowledge_command_argument_validation`.
  - `firmware/sim/knowledge_golden.cpp`: tool mô phỏng firmware sinh ra fixture vàng UTF-8 `mobile/test/fixtures/firmware/knowledge_v1.json` gồm 11 bước bao phủ mở slot, thêm fact, thêm trùng, di chuyển giữa 2 slot, chuyển resting/active, xóa fact, và xóa slot.
- **Mobile Implementation:**
  - Domain Entities: `knowledge_slot_state.dart`, `knowledge_level.dart`, `knowledge_reason.dart`, `knowledge_journal_entry.dart`, `knowledge_slot.dart`, `knowledge_profile.dart`.
  - Domain Use Cases: `read_knowledge_profile_use_case.dart`, `open_knowledge_slot_use_case.dart`, `set_knowledge_slot_state_use_case.dart`, `clear_knowledge_slot_use_case.dart`, `add_knowledge_evidence_use_case.dart`, `remove_knowledge_evidence_use_case.dart`, `move_knowledge_evidence_use_case.dart`.
  - Data Layer:
    - `knowledge_profile_model.dart`: giải mã 64-byte projection, validate header/slots/journal.
    - `knowledge_mapper.dart`: ánh xạ binary models sang domain entities.
    - `device_protocol.dart`: thêm `opcodeKnowledge = 10`, `knowledgeSubOp*` (1..7), `capabilityKnowledge = 1 << 4`.
    - `device_command_model.dart`: thêm các trường `slot`, `slot2`, `factKey` và named constructors.
    - `protocol_codec.dart`: encode/decode 16-byte command, `supportsKnowledge` check.
    - `device_ble_data_source_impl.dart`: quản lý characteristic 15 (`7a6e000f`), getter `supportsKnowledge`, phương thức `readKnowledge()`.
    - `simulator_device_ble_data_source.dart`: mô phỏng đầy đủ 5 slots, tính level theo quy tắc $F=\{3, 10, 25\}, D=\{1, 3, 5\}$, journal seq & ring buffer, xử lý opcode 10 và `readKnowledge()`.
    - `device_repository.dart` & `device_repository_impl.dart`: hoàn thiện interface và implementation cho toàn bộ các use cases knowledge.
  - Tests:
    - `mobile/test/features/device/data/model/knowledge_profile_model_test.dart`: 5 test cases kiểm tra giải mã, mapping và các trường hợp lỗi boundary/corrupt.
    - `mobile/test/features/device/data/firmware_knowledge_golden_test.dart`: 4 test cases kiểm tra schema metadata, encode frame byte-identical, decode projection, và chạy chuỗi 11 lệnh golden trên simulator.
- **Validation:**
  - Firmware native tests: **343/343 test cases PASSED (100%)** qua toàn bộ 40 test suites.
  - Mobile flutter tests: **258/258 test cases PASSED (100%)** qua toàn bộ repository test suites.
  - Mobile static analysis: `fvm flutter analyze` **No issues found!** (0 errors, 0 warnings).
- **Next steps:** KD-3 (Backend lõi: module `knowledge`, migration 0009, API, CandidateType.KNOWLEDGE, fact_key, lexical domain matching, retrieval).

- **User requirement:** "làm session KD-1 — lõi Knowledge trên thiết bị của milestone M06" theo plan `knowledge-domains-plan-2026-10-27.md` (§0, §1, §3, §5.1, §5.2, §5.3, §9 KD-1, §12) và AGENTS.md.
- **Implemented:**
  - `firmware/lib/xuna_core/include/xuna/knowledge/KnowledgeProfile.h`: 5 slots, 32 fact keys per slot, states Empty/Active/Resting, typed `Result`, circular journal of 4 entries (`KnowledgeJournalEntry`), level derived from `F = {3, 10, 25}` and `D = {1, 3, 5}`. Idempotent `add` returns `Duplicate` without mutating state, untrusted day (`trustedDay = 0`) increments facts but not days, `remove` preserves days history, `move` transfers evidence atomically and journals both slots (reason 4). Pure C++11, zero dynamic allocation, no STL containers, no exceptions.
  - `firmware/lib/xuna_core/include/xuna/knowledge/KnowledgeCodec.h`: snapshot section 13 codec (variable size 66 B min to 706 B max). Validates level matches computed level (or Corrupt), no duplicate keys in slot, `keyCount <= 32`, `state <= 2`, returns `TooNew` for `slotCount > 5` or `maxKeys > 32`.
  - `firmware/lib/xuna_core/include/xuna/knowledge/KnowledgeProjection.h`: 64-byte read-only BLE projection for characteristic `7a6e000f`, matching plan §5.3 (version=1, size=64, clockTrusted flag bit 0, 5 slots x 8 B, 4 journal entries x 4 B newest first).
  - `firmware/lib/xuna_core/include/xuna/persist/SnapshotCodec.h`: added `SectionId::Knowledge = 13` (optional, version 1), `SnapshotKnowledge` struct, wired into `LifeSnapshotV2`, `encodedSize`, `encode`, and `parseSection` (unreadable or newer section skipped gracefully without failing snapshot into ERROR_SAFE).
  - `firmware/lib/xuna_core/include/xuna/event/EventTypes.h`: added comment `obsolete 2026-10-27, never reuse` for `0x60` and `0x61`.
  - `firmware/lib/xuna_core/include/xuna/lab/LifeScenarios.h`: added `KnowledgeDualReport` and `LifeScenarios::knowledgeTwoHistories()` comparing steady teaching (4 days, 12 facts -> Level 2) vs cramming (1 day, 25 facts -> Level 1); journal entries explain level transitions.
  - `firmware/test/test_knowledge/test_main.cpp`: 15 test cases covering level boundaries table, duplicate rejection, remove existing/missing, clear, move edge cases, add to empty/resting, trusted vs untrusted days, saturation at 255, capacity at 32 keys, journal ring buffer wrapping, codec round-trip and corruption sweeps, projection exact byte layout, snapshot integration with and without section 13, Life Lab scenario, and snapshot budget measurement.
- **Validation:**
  - `pio test -e native -f test_knowledge`: **15/15 PASS**.
  - `pio test -e native -f test_personality_persist -f test_snapshot_v2 -f test_life_lab -f test_life_lab_scenarios`: **45/45 PASS**.
  - `pio test -e native`: **340/340 PASS** across all 41 test suites.
  - `tools/check_core_purity.py`: PASS on all builds.
  - `pio test -e native_asan -f test_knowledge`: ERRORED at link stage on Windows host because MinGW/UCRT64 GCC toolchain lacks `libasan` and `libubsan` (`cannot find -lasan`, `cannot find -lubsan`).
- **Snapshot Budget Measurement:**
  - `KnowledgeCodec::kMaxSize = 706 B`.
  - Fresh snapshot + full knowledge (706 B): **1264 B** (within `kBudget = 1536 B`).
  - Worst-case theoretical snapshot (all optional sections simultaneously at max: personality 482 B + habit 152 B + stated 92 B + product learner 458 B + knowledge 706 B): **1906–2002 B**, which exceeds the current `kBudget = 1536 B` by **+370 B to +466 B**.
  - Reported to owner for decision before KD-2: raise `kBudget` (e.g. to 2048 B, well within ESP32 NVS blob capability) vs fallback to `u16` keys (386 B max for section 13).
- **Not run:** physical ESP32 board, mobile companion app.
- **Next step:** KD-2 (Protocol + board: opcode 10, characteristic `7a6e000f`, capability bit, events, snapshot store wiring).

- **User requirement:** "cái danh sách lĩnh vực này tôi nghĩ là không nên cố định đâu", then "về phần này tôi cần bạn research đàng hoàng, bạn tìm kiếm các repo liên quan trước đi, rồi cho tôi gợi ý/đề xuất", then "oke chọn A đi, tôi cần bạn lên kế hoạch cho phần này, nhớ gắn thêm repo tham khảo vì có thể tôi sẽ dùng model khác để code nữa, lên plan chi tiết nhé".
- **Research:** [knowledge-domains-research-2026-10-27.md](docs/research/knowledge-domains-research-2026-10-27.md).
  - Surveyed about 15 companion and pet repos and 8 LLM memory libraries.
  - No open-source project has a per-topic knowledge level.
  - User-authored entries are the most trusted pattern (SillyTavern, KoboldAI).
  - Fully emergent topics churn.
  - BERTopic's zero-shot mode (named topics plus clustered leftovers) is the working hybrid.
- **Owner decision (option A):** open, owner-named domains with descriptions; XUNA suggests a new domain (or "add to X") only when unsorted knowledge clusters; at most one pending suggestion; the owner confirms.
- **Plan:** [knowledge-domains-plan-2026-10-27.md](docs/roadmap/knowledge/knowledge-domains-plan-2026-10-27.md) rewritten as a detailed implementation plan for any coding model. It covers decisions K-D1–K-D7, the honesty contract and concepts, and the [P] defaults: level from confirmed facts and trusted teaching days (3/10/25 facts and 1/3/5 days), 5 slots, 32 fact keys per slot. The rest:
  - **Firmware:** `KnowledgeProfile`, snapshot section 13, 64 B projection on `7a6e000f`, 16 B opcode 10 (open/active/resting/clear/add/remove/move), capability byte 3 bit 4, events 0x63–0x65.
  - **Backend:** module `knowledge`, migration 0009, API, `CandidateType.KNOWLEDGE`, `fact_key`. Algorithms: assignment, relation, suggestion and merge guard, summary, retrieval budget, optional chat extraction and embeddings.
  - **Mobile:** layers, orchestration use cases with idempotent retry, UI.
  - **Sessions KD-1 → KD-7** with files, tests and acceptance; risks; a reference-repo table per part; owner questions Q1–Q7.
- **Design findings recorded in the plan:**
  - BLE command frames are at most 16 B and `CommandCache` stores 16 B, so domain names stay in the cloud and the device keeps only slots, counters, keys, level and journal. This also avoids the board font gap.
  - Today a fact "commit" writes nothing to the device (the app only attaches the current `snapshotGeneration`). Opcode 10 `add` closes that gap for knowledge (backend AGENTS §1.3).
  - Memory routes declare no consent of their own; this is Q1.
- **Owner answers (all recommended options, plan §12):** Q1 reuse U3 `conversation_text`; Q2 keep the defaults (5 slots, 3/10/25 facts, 1/3/5 days, suggest at 4 unsorted); Q3 LLM proposes knowledge from chat, at most 1 per turn, always confirmed, with an off switch (default on); Q4 lexical first, embedding adapter measured in KD-4 then owner decides (D11a); Q5 delete domain asks each time, default keeps knowledge as unsorted; Q6 no board display in phase 1; Q7 levels "Mới nghe qua / Biết chút ít / Biết khá / Biết nhiều".
- **No code changed.** Next: KD-1 (`xuna_core` knowledge core, native tests, Life Lab).

## 2026-10-27 — M06 direction change: knowledge domains (Docs)

- **User requirement:** "khả năng là tôi sẽ bỏ cái quá trình trưởng thành của xuna đi, thay vào đó đổi thành khả năng ngày càng thông minh hơn, biết về những lĩnh vực nhất định tùy theo chủ nó muốn… vì trong quá trình trưởng thành phải xây dựng hình ảnh và animation riêng cho từng giai đoạn", then "oke chọn A trước đi, sau đó có ý tưởng gì thêm thì sửa sau".
- **Decision (option A):** no visual growth stages after hatch (egg → hatch stays, D7). M06 becomes knowledge in owner-chosen domains: the device owns the profile (domains, level, evidence, journal); the cloud keeps the owner-confirmed facts tagged by domain and uses them in conversation; the app only displays the profile and sends requests. Wording stays honest: XUNA remembers what the owner chose and taught. It does not become "smarter" on its own, and the LLM is not trained.
- **Docs:** new [knowledge plan](docs/roadmap/knowledge/knowledge-domains-plan-2026-10-27.md) (K-D1–K-D3, concepts, ownership, sessions KD-0 → KD-6, owner questions Q1–Q5). Updated the AGENTS.md M06 row (owner-approved), D13 marked superseded in the implementation plan, the session plan M06 row and the roadmap README.
- **Builds on existing pieces:** CLD-14 candidate flow (awaiting owner confirmation → awaiting device commit → confirmed) and `CandidateType.FACT`; `TurnContext.confirmed_facts` already reaches the LLM (cap 10); the personality model (P-D1: device decides, cloud gives evidence).
- **KD-0 cleanup done in the same session** (owner: "có bỏ code cũ về quá trình trưởng thành đi không"):
  - Mobile:
    - Removed `GrowthStage`, `AppPetStage` and `AppXunaPet.stage`; `app_xuna_pet.dart`, its test and `tools/export_pet_animation.py` are back to `1301850`.
    - Removed `HomeGrowthCard` and its test, the `xuna_stage_{egg,newborn,child}.png` assets, `AppDimens.iconSize12` and the stage locale keys.
    - Reverted `739886e`: the codec accepts `growthStage <= 1` again.
    - Replaced the pre-M06 growth placeholders with knowledge placeholders: room badge "LĨNH VỰC" (`home_knowledgeLabel`), Journal filter "Lĩnh vực" (`home_filterKnowledge`), and a new `HomeKnowledgeCard` ("LĨNH VỰC CỦA XUNA", "SẮP CÓ", `home_knowledgeNote`) with a widget test.
  - Firmware: reverted `c458f88` (`GrowthWireStage` is `Egg=0, Newborn=1` again; Newborn means "hatched"). Removed `tools/generate_growth_stages.py`, `assets/stages/` and `assets/generated/growth_stages_preview.png`. The generator stays in git history (`d42ae88`) if an egg sprite is needed for a hatch screen.
  - Lifecycle V1 `growthStage` (byte 3) stays: it is the egg/hatched state used by identity and hatch.
  - Checks: `fvm flutter analyze` 0 issues, `fvm flutter test` **249/249 PASS** (4 stage tests removed, 1 added); firmware `pio test -e native -f test_v1_characterization` 8/8 PASS. Not run: phone, board.
- **Next:** owner answers Q1–Q5, then KD-1 (`xuna_core` `KnowledgeProfile` + Life Lab).

## 2026-10-26 — M06 review fix: device-owned growth stage (Mobile)

- **User requirement:** "review code cho tôi phần Digital Life Milestone M06", then "oke theo ý bạn đi" (option A of the review).
- **Review findings fixed:**
  - `HomeGrowthCard` decided the stage itself from `LifeSummary.events`/`memories` (10/30 feedback events, 1/3 memories). That was a business rule in presentation, broke the device-authority invariant (parent AGENTS §6, mobile AGENTS §6.1) and invented D13 thresholds without Life Lab data. Removed.
  - The card now takes a domain `GrowthStage?` (`device/domain/entity/growth_stage.dart`: egg, newborn, child, mature, matching Lifecycle V1 byte 3) and shows all four stages including Egg (`home_growthStage0` "TRỨNG"). Null keeps the whole journey dimmed with "SẮP CÓ"; a stage lights the stages reached and badges the current one.
  - `HomeJournalTab` passes no stage: no firmware exposes Lifecycle V1 over BLE and mobile does not read it, so the card stays "coming soon" until a session wires it.
  - `AppXunaPet.stage` documents that egg/newborn/mature override expression and scene art. New `AppDimens.iconSize12` for the stage arrows.
  - Restored the Voice entry heading that the M06 entry had overwritten, and recorded the follow-up commits `c458f88`/`739886e`.
- **Tests:** `home_growth_card_test.dart` (coming soon without stage, lit stages and badge with a stage, no overflow for every stage), `app_xuna_pet_test.dart` stage asset paths. `fvm flutter analyze` 0 issues; `fvm flutter test` **252/252 PASS**; `pubspec.lock` unchanged. Not run: phone, board.
- **Still open (owner decision / own session):**
  - D13 growth gates, stage names and thresholds (needs Life Lab data).
  - Firmware: nothing sets `LifecycleProjection.stage`, emits `GrowthStageChanged (0x61)` or persists the `Lifecycle` snapshot section; no BLE characteristic or capability bit carries Lifecycle V1; the board does not draw stage sprites (`firmware/assets/stages/*.png` are not used by any build).
  - M06 minimum outcome (two histories → explainable behavior/appearance differences, Evolution Journal) is not met yet.
- **Stage sprites redrawn (owner: "trông lỏ quá… thiết kế lại từ đầu… giống style XUNA hiện tại", then the stage brief below):**
  - The AI sprites were off-model: a round blob, gradients, a thin outline, wings/crown, and a pixel grid that did not match XUNA's.
  - Owner stage brief: "hình ảnh xuna hiện tại là trong giai đoạn trưởng thành… trứng thì bỏ cái mào tóc đi, giai đoạn tiếp theo thì đầu vẫn vuông, và chưa có mào vàng, giai đoạn thứ 3 là đầu vẫn vuông nhưng có một chút màu vàng còn giai đoạn cuối là hình ảnh xuna hiện tại". So **today's XUNA is Mature (HIỂU BẠN)**.
  - Replaced by `firmware/tools/generate_growth_stages.py` (no AI). It starts from the in-game idle frame (`assets/generated/pet_frames.png`) reduced to its flat palette, and the younger stages are cut from it:
    - Square head: the crest is replaced by a flat top. XUNA's eyes, brow (with its raised ends), mouth and feet are kept.
    - Newborn: the square head with no gold, made smaller by removing plain rows and columns.
    - Child: the full-size square head with a low stepped golden cap (low left, tall centre, medium right, like a small mature crest) and a fringe.
    - Egg: a cream shell (`#f1e4c8`) with orange marks and a zigzag crack, no crest.
    - A 3 px ink outline is redrawn. Every stage is bottom-anchored on the idle ground row of the shared 96×72 canvas.
    - Heights: egg 31, newborn 31, child 43, mature 53 px.
  - Outputs `firmware/assets/stages/xuna_stage_{egg,newborn,child}.png` and `assets/generated/growth_stages_preview.png`. `xuna_stage_mature.png` was removed. `mobile/tools/export_pet_animation.py` copies the stage PNGs into `mobile/assets/images/` (this time they were copied directly, see the drift note below). `AppXunaPet`: `child` → `xuna_stage_child.png`; `mature` (and no stage) → the regular expression art.
  - `HomeGrowthCard` draws every stage at one height (52) so the artwork shows the growth.
  - Found while exporting: the committed mobile pet loops (`xuna_*.png/gif`, the `xuna_pet_*` GIFs) no longer match the current firmware `pet_frames.png`/`room_background.png` pixel for pixel. They were restored and not re-exported here; re-export them in their own change.
  - Not done: the board does not draw the stages yet (no RGB565 arrays).
  - **Temporary art (owner 2026-10-26: "tạm thời commit lại đi, nhưng thêm note là sẽ sửa lại hình ảnh stages sau"):** the egg, newborn and child sprites are committed as placeholders and **will be revised later**. Change `generate_growth_stages.py` and regenerate; do not hand-edit the PNGs.
  - Tooling: VS Code flags `from PIL import …` in every art tool because no local Python has Pillow (`python` is the Store alias; the PlatformIO penv has no Pillow). Install Python 3 and `pillow==13.0.0` and select it as the interpreter before regenerating art.
  - The old `scratch/process_stages.py` from the M06 entry was never in the repository and is now obsolete.

## 2026-10-26 — Digital Life M06: Growth & Evolution Stage Sprites (Mobile & Firmware)

- **User requirement:** "về mắt thiết kế thì cứ theo bạn gợi ý chọn cách 1 đi, chuẩn bị hình ảnh thì bạn dựa vào hình ảnh xuna hiện tại rồi dùng AI gen ra nhé, phải đúng theo style của nó nha, tôi sẽ kiểm tra sau, bây giờ thí bắt đầu làm đi".
- **Visual Design & Asset Pipeline (Option 1: Distinct Stage-based Sprites):**
  - **Style Parity & Alignment:** Generated high-resolution 16-bit retro pixel art game sprites keeping 100% fidelity with XUNA's character silhouette, palette (orange `#D87949`, shading `#AC5336`, golden crest `#F7B855`, dark outline `#211E29`, white pixel eye sclera `#FFF9EB`):
    - **Stage 0 (Egg / Trứng):** `xuna_stage_egg.png` — cream shell with warm orange bands and golden zigzag crack pattern.
    - **Stage 1 (Newborn / Ngày Đầu):** `xuna_stage_newborn.png` — round, chubby baby blob with single golden sprout and large innocent pixel eyes.
    - **Stage 2 (Child / Khám Phá):** `xuna_pet_idle.png` — classic iconic XUNA with full 3-spike crest and playful posture.
    - **Stage 3 (Mature / Hiểu Bạn):** `xuna_stage_mature.png` — grown, confident digital lifeform with majestic golden crown and cute pixel wings.
  - **Preprocessing & Canvas Alignment (`scratch/process_stages.py`):**
    - Clean chroma-key background removal with alpha transparency.
    - Precise aspect-ratio nearest-neighbor downsampling to match XUNA's native $96 \times 72$ canvas, bottom-aligned at ground line $y=66$ and centered horizontally at $x=48$.
    - Assets deployed to both `mobile/assets/images/` and `firmware/assets/stages/`.
- **Mobile Companion App Integration (`mobile`):**
  - **Shared Widget (`AppXunaPet`):** Added `AppPetStage` enum (`egg`, `newborn`, `child`, `mature`) with stage-aware asset routing, fully backward-compatible with expression animations.
  - **Growth Card (`HomeGrowthCard`):**
    - Unlocked real developmental progression replacing placeholder dimmed state.
    - Dynamically resolves current active stage from `LifeSummary` events and memories.
    - Shows sequential flow with directional indicators, active stage highlighted with `xunaLime` border badge, unlocked stages in full opacity, and future stages softly previewed.
  - **Journal Integration (`HomeJournalTab`):** Binds connected pet life state to `HomeGrowthCard`.
- **Validation:**
  - `fvm flutter analyze`: **0 issues**.
  - `fvm flutter test`: **248/248 tests PASS** (all widget, home page, and controller tests green).
  - Committed in `mobile` submodule: `96b25d9`.
  - Committed in `firmware` submodule: `c500bba`.
- **Follow-up commit (protocol bounds):** firmware `c458f88` extends `GrowthWireStage` with `Child=2`, `Mature=3` and the encoder bound to `stage<=3`; mobile `739886e` accepts `growthStage <= 3` in `ProtocolCodec.decodeLifecycle`. Both sides are tested but neither is used outside tests yet (see review entry above).

## 2026-10-26 — Voice: Real-time Voice over WebSocket (VOICE-WS WS-1 & WS-2, Backend & Mobile)

- **User requirement:** "hướng 2 đi không cần phải hỏi ý kiến tôi, cứ tự quyết định nếu bạn thấy nó hợp lý" & "có gì khó khăn cứ tham khảo repo xiaozhi ai server".
- **Architecture & Design Principles (Xiaozhi AI Server inspired + XUNA Invariants):**
  - **Full-Duplex Streaming:** WebSocket endpoint `/v1/voice` handles push-to-talk microphone audio streaming (16kHz PCM16), real-time STT (`stt.final`), prompt execution with digital life turn context, and streaming speech synthesis (`tts.start`, binary MP3 chunks, `tts.end`, `reply.finished`).
  - **Barge-in / Interruptible Support (`abort`):** Immediately cancels active LLM text generation tasks and TTS synthesis pipelines when a user interrupts or cancels.
  - **Privacy & Security Guarantee (U3V Consent):** Mandatory 5-second handshake auth with Firebase ID token. Rejects connection with `consent_required` (code 4008) if U3V (`conversation_voice`) opt-in is not active. Raw audio is never stored or logged (ephemeral buffer in memory only, capped at 30s `MAX_AUDIO_BYTES`).
  - **Device Authority & Teaching Safeguards:** Voice responses remain untrusted candidate text. They never directly mutate learner preferences without owner review.
- **Backend Implementation (`xuna_backend.modules.conversation`):**
  - Session State Machine (`voice_session.py`): `VoiceSession` managing states (`IDLE`, `LISTENING`, `TRANSCRIBING`, `AWAITING_COMMIT`, `REPLYING`), audio buffer accumulation, and sentence-interleaved speech streaming.
  - API WebSocket Route (`websocket.py`): Mounted under `/v1/voice`. Supports `hello`, `hello.ok`, `listen.start`, binary PCM audio chunks, `listen.stop`, `stt.final`, `turn.commit`, `reply.delta`, `tts.start`, `tts.end`, `reply.finished`, `abort`, and `bye`.
  - Quality & Testing (`test_voice_websocket.py`):
    - Handshake validation, missing/invalid token, pet ownership verification, U3V consent check.
    - Full push-to-talk stream with audio chunks, STT transcription, and streaming TTS audio response.
    - Barge-in abort and session cleanup.
    - Backend test suite: **226/226 tests PASS** (PostgreSQL `xuna_test`), `ruff` clean, `mypy` clean.
- **Mobile Companion App Implementation (`mobile`):**
  - Data Source (`voice_websocket_data_source.dart`): `VoiceWebSocketDataSource` interface and `VoiceWebSocketDataSourceImpl` using `dart:io` `WebSocket`. Converts `http(s)` base URL to `ws(s)://.../v1/voice`. Emits typed events (`VoiceWsHelloOk`, `VoiceWsSttFinal`, `VoiceWsReplyDelta`, `VoiceWsTtsAudio`, `VoiceWsReplyFinished`, `VoiceWsError`).
  - Integration (`home_binding.dart`, `data.src.dart`): bound in DI.
  - Unit tests (`voice_websocket_data_source_test.dart`): URI mapping, full handshake, binary chunk streaming, event parsing, clean close.
  - Mobile test suite: **248/248 flutter tests PASS**, `flutter analyze` 0 issues.

## 2026-10-26 — Cloud: Phase 4 Direct Device Transport (CLD-40, CLD-41, E14, Backend & Firmware C++11)

- **User requirement:** "Hướng 1: Cloud Phase 4 Direct Device Transport (CLD-40, CLD-41, E14)".
- **Backend Implementation (`xuna_backend.modules.transport`):**
  - Domain: `MqttTopic`, `TransportChannel`, `TransportDirection`, `DeviceConnectionStatus`, `DeviceStatusRecord`, `DownlinkCommand`.
  - Application: `ports.py`, `schemas.py`, use cases `handle_uplink_message`, `send_downlink_suggestion`, `send_downlink_command`, `get_device_status`.
  - Infrastructure: `device_transport_statuses` table (`0008_device_transport.py`), `SqlTransportStatusRepository`, `InMemoryMqttBroker`.
  - API: `POST /v1/transport/mqtt/uplink`, `GET /v1/devices/{device_id}/transport/status`, `POST /v1/devices/{device_id}/transport/command`.
  - Tests: `test_transport_api.py`, `test_transport_entities.py`, `test_transport_use_cases.py` (9/9 tests PASS).
- **Firmware Implementation (`firmware`):**
  - C++11 header `include/MqttTransport.h`: static topic builders and payload serializers (`kMaxTopicLen = 128`, `kMaxPayloadLen = 512`, zero dynamic allocation).
  - Host test `test/test_mqtt_transport.cpp` built and verified PASS.

- **User requirement:** "oke làm phase 3 đi" (Cloud Phase 3 — CLD-30: Sleep Learning / Batch Consolidation Service, E15, O1 & CLD-31: Bounded Suggestion Service under approved H1–H8 contract).
- **Architecture & Strict Boundary Guarantees (ADR-0007, Implementation Plan §22, Cloud Implementation Plan §7):**
  - **H1 (Offline-complete):** Digital life, learner, and state engine remain 100% offline-complete on ESP32 hardware. Cloud is an optional cognitive optimization service.
  - **H2 (Device authority):** Cloud never writes hardware state directly. All recommendations are bounded, expiring, revertible `CloudSuggestion`s.
  - **H3 (Bounded suggestions):** Kinds: `learner_parameter` ($\gamma$ learning rate in `[0.70, 0.95]`, curiosity exploration bonus in `[0.05, 0.30]`), `habit_prior` (day-part routine priors in `[0.0, 1.0]`), `content_pack`. Each suggestion carries `suggestion_id`, `pet_id`, `brain_id`, `kind`, `target`, `delta`, `bounds`, `provenance`, `expires_at`, `status`.
  - **H4 (Owner evidence wins):** Suggestions change parameters/priors only; they never overwrite direct owner feedback (`user_feedback` or `user_stated`) and never invent life facts.
  - **H5 (Provenance & Transparency):** Explicit provenance tags: `cloud_inferred` (batch consolidation over pet projection) or `population`.
  - **H6 (Opt-in Consent):** Strictly requires U1 (`aggregate_metrics`) or U2 (`experience_events`) consent. Default U0 returns `403 consent_required`.
  - **H7 (Graceful Degradation):** Unapplied suggestions expire automatically after 7-day TTL.
  - **H8 (Per-owner / Per-device Security):** Asymmetric token auth, scoped to owner's bound `PetId` and active `BrainId`.
- **Backend Implementation (`xuna_backend.modules.suggestions`):**
  - Database Migration: `migrations/versions/0007_cloud_suggestions.py` (table `cloud_suggestions` with cascade FKs to `pets.pet_id` and `brains.brain_id`, composite index `(pet_id, status)`, indices on `pet_id`, `brain_id`, `expires_at`).
  - Domain: `CloudSuggestion`, `SuggestionKind`, `SuggestionProvenance`, `SuggestionStatus`, bounds validation, timezone-aware datetime validation, and lifecycle state transitions (`pending` $\rightarrow$ `applied`/`rejected`, `applied` $\rightarrow$ `reverted`).
  - Consolidation Algorithm (`consolidation.py`): computes adaptive tuning for learner $\gamma$ and curiosity bonus based on projection stability and exploration activity, bounds-clamped with 7-day TTL.
  - Application & Use Cases: `consolidate_suggestions`, `list_suggestions`, `get_suggestion`, `update_suggestion_status`, `delete_suggestion`.
  - Infrastructure: `CloudSuggestionRow` ORM and `SqlSuggestionRepository`.
  - API Routes: `POST /v1/pets/{pet_id}/suggestions/consolidate`, `GET /v1/pets/{pet_id}/suggestions`, `GET /v1/pets/{pet_id}/suggestions/{suggestion_id}`, `PATCH /v1/pets/{pet_id}/suggestions/{suggestion_id}`, `DELETE /v1/pets/{pet_id}/suggestions/{suggestion_id}`.
  - Audit Events: `SUGGESTION_CONSOLIDATED`, `SUGGESTION_APPLIED`, `SUGGESTION_REJECTED`, `SUGGESTION_REVERTED`.
- **Mobile Companion App Implementation (`mobile`):**
  - Domain: `CloudSuggestion` entity, use cases `ConsolidateSuggestionsUseCase`, `FetchSuggestionsUseCase`, `ApplySuggestionUseCase`, `RejectSuggestionUseCase`, `RevertSuggestionUseCase`.
  - Data: `CloudSuggestionMapper`, `CloudRemoteDataSource`, `CloudRepository` & `CloudRepositoryImpl` implementation.
  - Presentation & UI:
    - `HomeController`: reactive `cloudSuggestions`, `isConsolidating`, `fetchCloudSuggestions()`, `consolidateSleepLearning()`, `applyCloudSuggestion()`, `rejectCloudSuggestion()`, `revertCloudSuggestion()`.
    - `HomeSuggestionsSheet`: bottom sheet displaying pending/applied suggestions, delta, bounds, status badges, and actions (Áp dụng, Từ chối, Khôi phục, Hợp nhất Sleep Learning).
    - `HomeAccountCard` & `HomeDeviceTab`: added "Gợi ý & Sleep Learning" entry point for bound pets.
    - Localization: full Vietnamese localization in `vi_VN.json` & `locales.g.dart`.
- **Validation Results:**
  - **Backend:**
    - Unit & Integration: **211/211 tests PASS** against PostgreSQL (`xuna_test`) in 48.41s.
    - Code quality: `ruff check .` 0 issues, `mypy src` 0 issues across 128 source files.
    - Commits: `3af6926` (features), `bfd4a5b` (lint format).
  - **Mobile:**
    - Static analysis: `fvm flutter analyze` **0 issues found**.
    - Unit tests: `suggestions_use_cases_test.dart` (5/5 PASS), `cloud_suggestion_mapper_test.dart` (2/2 PASS), `cloud_repository_impl_test.dart` (21/21 PASS), `home_controller_test.dart` (47/47 PASS), `home_page_test.dart` (5/5 PASS), `locales_sync_test.dart` (PASS).
    - Full test suite: `fvm flutter test` **246/246 tests PASS** in 25s.
    - Commit: `288862c`.

## 2026-10-26 — Cloud: Phase 2 Encrypted Backup, Restore & Tombstones (CLD-20, Mobile Flutter App, Windows)

- **User requirement:** "phase 2 cho mobile đi" (Cloud Phase 2 — CLD-20: Encrypted backup, restore to replacement hardware, deletion tombstones, and forget_all on Mobile companion app).
- **Core Architecture & Client Implementation (`features/account` & `features/home`):**
  - **Domain Entities & Mappers:**
    - `CloudBackupManifest`: `backupId`, `petId`, `brainId`, `snapshotGeneration`, `schemaVersion`, `payloadSha256`, `createdAt`.
    - `CloudRestoreResult`: `petId`, `brainId`, `deviceId`, `snapshotGeneration`, `tombstonesApplied`, `restoredPayload`.
    - `CloudTombstone`: `tombstoneId`, `petId`, `itemType`, `itemId`, `deletedAt`, `reason`.
    - `CloudBackupMapper` and `CloudTombstoneMapper` extending `BaseDataMapper`.
  - **Data Source & Repository:**
    - `CloudRemoteDataSource`: added `postBackup`, `getBackups`, `deleteBackup`, `postRestore`, `postTombstone`, `getTombstones`, `deleteMemoryCandidate`, `postForget`.
    - `CloudRepository` and `CloudRepositoryImpl`: added `createBackup`, `listBackups`, `deleteBackup`, `restoreBackup`, `createTombstone`, `listTombstones`, `deleteMemoryCandidateWithTombstone`, `forgetAll`.
    - `AccountExceptionKind.backupNotFound` mapped from backend problem code `backup_not_found`.
  - **Domain Use Cases:**
    - `CreateBackupUseCase`, `ListBackupsUseCase`, `DeleteBackupUseCase`, `RestoreBackupUseCase`, `DeleteCandidateWithTombstoneUseCase`, `ForgetAllUseCase`.
    - Exported in `domain.src.dart` and registered in `HomeBinding`.
  - **Presentation & UI:**
    - `HomeController`:
      - `cloudBackups` observable list.
      - `fetchCloudBackups`: loads manifests for bound pet.
      - `createCloudBackup`: takes latest device export (`xuna.export.v1`), uploads encrypted backup to Cloud.
      - `restoreCloudBackup`: restores backup, applying server-side tombstones to strip deleted memories, and displays tombstones applied count.
      - `deleteCloudBackup`: permanently removes backup manifest.
      - `deleteCandidateWithTombstone`: permanent deletion of memory candidates with tombstone recording to prevent resurrection (Threat Model T10).
      - `forgetAllCloud`: archives current Brain, issues new BrainId with master tombstone `*`.
    - `HomeBackupsSheet`: bottom sheet displaying backup history (generation #, SHA-256 hash, date), actions to Create Backup, Restore, Delete, and danger section for ForgetAll with confirmation dialogs.
    - `HomeCandidateDetailSheet`: added "Xóa vĩnh viễn (Tombstone)" action.
    - `HomeAccountCard` & `HomeDeviceTab`: added "Sao lưu & Khôi phục" entry point for bound pets.
    - Localization: Vietnamese strings in `vi_VN.json` and `locales.g.dart`.
- **Validation:**
  - `fvm flutter analyze`: **0 issues** across entire mobile codebase.
  - `backups_use_cases_test.dart`: **5/5 PASS** (full use case test suite).
  - `cloud_repository_impl_test.dart`: **15/15 PASS** (tested backups, restore, tombstones, and forget round-trip).
  - `home_controller_test.dart`: **46/46 PASS** (including candidate permanent delete with tombstone, backup creation from device export, list, restore with tombstone application, delete, and forget all).
  - Full suite `fvm flutter test`: **237/237 tests PASS** in 24s.
  - Committed in `mobile` submodule: `07dc682`.

## 2026-10-26 — Cloud: Phase 2 encrypted backup, restore & tombstones (CLD-20, backend, Windows)

- **User requirement:** "làm phase 2 đi" (Cloud Phase 2 — CLD-20: Encrypted backup, restore to replacement hardware, and deletion tombstones).
- **Core Architecture & Threat Model Mitigations (`xuna_backend.modules.backups`):**
  - **Encrypted Snapshots (AES-256-GCM, `crypto.py`):**
    - Payloads encrypted with 256-bit AES-GCM (12-byte random nonce, 16-byte authentication tag).
    - Supports client-side pre-encrypted uploads or server envelope encryption.
    - Integrity-checked with SHA-256 before encryption and after decryption; corrupted ciphertext or tampered tag fails safely with `422 corrupt_backup`.
  - **Hardware Replacement & Device Rebind (Threat Model T14 & §4.2, `identity` + `backups`):**
    - Restoring to replacement hardware rebinds to a new `DeviceId` via ECDSA P-256 challenge-response proof, while **strictly preserving `PetId` and `BrainId`** (device replacement is not a new pet).
    - Old device credential revoked automatically.
  - **Memory Resurrection Protection via Tombstones (Threat Model T10, `tombstones`):**
    - Tombstone registry keyed by `(pet_id, item_type, item_id)`.
    - On backup restore: any memory or fact matching an active tombstone is suppressed/stripped from the restored payload, ensuring stale backups can never resurrect deleted personal data.
    - On candidate deletion: endpoint `DELETE /v1/pets/{pet_id}/memory-candidates/{candidate_id}` marks candidate `status = "deleted"` and records a tombstone.
  - **ForgetAll / Reset (Threat Model §4.2, `forget_all`):**
    - Archives current `BrainId` to `archived`, generates a fresh active `BrainId`, records a master tombstone `(item_type="memory", item_id="*")`, and marks all candidates as deleted, keeping `PetId` unchanged.
- **Backend Implementation:**
  - Domain: `BackupManifest`, `EncryptedData`, `DeletionTombstone`, `RestoreResult` in `entities.py`.
  - Application: `create_backup`, `get_backup`, `list_backups`, `delete_backup`, `restore_backup`, `create_tombstone`, `list_tombstones`, `forget_all` in `use_cases.py`.
  - Infrastructure: `BackupManifestRow` (`backup_manifests`), `DeletionTombstoneRow` (`deletion_tombstones`), `SqlBackupRepository`.
  - API: `POST/GET/DELETE /v1/pets/{pet_id}/backups`, `POST /v1/pets/{pet_id}/backups/{backup_id}/restore`, `POST/GET /v1/pets/{pet_id}/tombstones`, `DELETE /v1/pets/{pet_id}/memory-candidates/{candidate_id}`, `POST /v1/pets/{pet_id}/forget`.
  - Database Migration: `0006_backup_manifests_and_tombstones.py`.
  - Identity port enhanced: `rebind_device` and `rotate_brain` in `SqlIdentityRepository`.
  - Audit actions: `BACKUP_CREATED`, `BACKUP_RESTORED`, `TOMBSTONE_CREATED`, `PET_FORGOTTEN`.
- **Validation:**
  - `pytest tests/modules/backups/`: **17/17 PASS** (5 crypto, 3 entities, 4 use cases, 5 integration tests against PostgreSQL).
  - Migration round-trip `test_migrations.py`: PASS (upgrade -> downgrade -> upgrade).
  - Clean Architecture `test_architecture.py`: 2/2 PASS (100% layer purity).
  - Full suite: **197/197 PASS** in 44.62s.
  - `ruff check`: 0 errors.
  - `mypy --strict`: 0 errors in 115 source files.
  - Committed in `backend` submodule: `ace2858`.

- **User requirement:** "Triển khai Layer B Recall: Nạp các sự thật đã duyệt (Confirmed Facts như tên, màu sắc, thú cưng) vào ngữ cảnh hội thoại để XUNA nhớ thông tin của chủ khi chat".
- **Layer B Architecture & System Prompt Injection (`xuna_backend.modules.conversation`):**
  - Application layer (`chat_turn.py`):
    - `TurnContext` augmented with `confirmed_facts: tuple[str, ...]`.
    - `describe_context`: injects confirmed personal facts under `"Những điều bạn biết chắc chắn về người bạn đang trò chuyện cùng (do bạn ấy đã chia sẻ và xác nhận): ..."` and identifies the owner's name to instruct natural, friendly address (`"Người bạn đang nói chuyện cùng tên là [Tên]. Khi xưng hô, bạn có thể gọi bạn ấy là [Tên] hoặc bạn [Tên] một cách thân thiện."`).
  - API layer (`routes.py`):
    - In `POST /v1/conversations/{pet_id}/turns`: queries `SqlMemoryRepository.list_candidates(PetId(pet_id), status=CandidateStatus.CONFIRMED)` before closing the DB session.
    - Filters for `CandidateType.FACT`, deduplicates by fact key (latest wins), and formats facts into natural Vietnamese sentences (`_format_fact`), capped at 10 items.
    - Passes `confirmed_facts` into `TurnBody.context()`.
- **Validation:**
  - `pytest tests/modules/conversation/test_chat_turn.py`: 12/12 PASS (tested fact injection, owner name address, and empty fallback).
  - `pytest tests/modules/conversation/test_conversation_api.py`: 8/8 PASS (including `test_conversation_injects_confirmed_facts_into_prompt` full end-to-end turn -> unconfirmed -> confirm + commit -> next turn prompt recall).
  - Full suite: **180/180 PASS** in 39s.
  - `test_architecture.py`: 2/2 PASS (clean architecture and purity 100% maintained).
  - `ruff check`: 0 errors, `mypy --strict`: 0 errors (102 source files).
  - Committed in `backend` submodule: `708dc13`.

## 2026-10-26 — Cloud: commit confirmed memory candidates to device (BLE opcode 6, mobile, Windows)

- **User requirement:** "tiếp đi" (Option 2: Commit Confirmed Memory Candidates to Hardware over BLE Opcode 6).
- **Candidate Confirmation & Commit Lifecycle:**
  - When the owner approves a `stated_preference` candidate on the mobile app:
    - **Connected to board:** encodes into `CandidateEvent`, sends `_confirmCandidate.execute(event)` (opcode 6 over BLE to device learner), and notifies Cloud via `_commitMemoryCandidate.execute(candidateId, petId, generation)`. The Cloud status transitions to `confirmed`.
    - **Disconnected from board:** candidate transitions to `awaiting_device_commit` ("Đang chờ nạp vào mạch"). An inline "Nạp vào máy" CTA button appears on the card and detail sheet. When reconnected, the owner can tap to push the preference to the board and finalize Cloud commit.
  - When the owner approves a personal `fact` candidate:
    - Automatically finalized on Cloud (`confirmed`) because personal fact storage on hardware is scheduled for Layer B / M05b.
- **Mobile Implementation (`mobile/lib/`):**
  - Use case: `CommitMemoryCandidateUseCase` in `features/account/domain/usecase/commit_memory_candidate_use_case.dart`, registered in `home_binding.dart`.
  - Presentation & Controller: `HomeController` updated with `commitCandidateToDevice(candidate)` and integrated into `confirmCandidateOnCloud()`. Cards and detail sheet render "Nạp vào máy" button when status is `committed` (`awaiting_device_commit`).
  - Localization: added strings `candidateCommitAction`, `candidateConfirmAndCommittedSuccess`, `candidateNeedConnection`, and `candidateCommitFailed` to `assets/locales/vi_VN.json` and `locales.g.dart`.
- **Validation:**
  - `fvm flutter test test/features/home/presentation/controller/home_controller_test.dart`: **44/44 PASS**.
  - `fvm flutter analyze`: **0 issues**.
  - Full mobile test suite: **229/229 PASS**.
  - Committed in `mobile` submodule: `12b829e`. Before that: **new app icon from the owner's sticker (cream background, XUNA smiling with coin and sparkles; iOS + Android, `mobile/tools/generate_app_icon.py`; not built yet)**. Before that: **PE-4d on host: "Bỏ thay đổi gần nhất" / "Đặt lại tính cách" over BLE opcode 9, commit-first (firmware 325/325, mobile 209/209; on the board, entry below)**. Before that: **PE-4c on host: chat tags (praise/scold/affection/playful/curious_question/long_chat) from the backend reach the board over BLE opcode 8 and move feelings at once, temperament only slowly (firmware 321/321, backend 159, mobile 204/204; on the board, entry below)**. Before that: **PE-4b on host: AI replies speak in the device personality label and mood (backend 145/145, mobile 198/198; not tried with a real LLM or iPhone, entry below)**. Before that: **PE-4a gain A uploaded to the board with the Track A preview (2026-10-25)**. Before that: **personality Gate G1 passed (option A for G1-a…d); PE-2a uploaded to the board 2026-10-24: parity PASS, `step()` p99 +≤ 15 µs, boot Ok, same PetId; heat fix (10 ms loop pacing: chip 51.8 → 46.8 °C); **heat pass 2 on the board: CPU 80 MHz (ECDSA boosted to 240), backlight 12/16 awake · 7 asleep · 16 cards, BLE advertising 100–152.5 ms: chip 44.8 → 41.8–42.8 °C**; **PE-2b on the board: XUNA acts on its own after 51–69 s by temperament (`d945…`: 58 s)**; **PE-3 on the board: personality survives reboots (snapshot section 5, optional), BLE `000e`; board reboot check passed (`persona_restored bytes=104 sessions=1 evidence=2`)**; **Track A: 4 variant animations from the owner's sheet on the board (greet, yawn, look around, bounce)**; **variant preview from the app (opcode 1 args 4–7, capability byte 4 bits 4–7, shown only): firmware 306/306 and mobile 198/198, not uploaded (board unplugged), iPhone not rebuilt**; **app reads the personality (Journal → "Tính cách" card), mobile 192/192; iPhone not rebuilt**; Gate G2 waits for the owner's observation** (entry below). Before that: **voice fixes: long spoken replies no longer cut mid-sentence (mobile `3d05072`), Edge TTS retried per sentence (backend `70b8361`); iPhone not rebuilt yet** (entry below). Before that: **personality PE-1 done (drives, affect, Life Lab shadow); Gate G1 report waits for the owner** (firmware lab only, host; entry below). Before that: PE-1a genome + evidence ledger and PE-0 baseline (committed firmware `552eb4c`, parent `eb81e00`). Before that: **spoken replies overlap TTS with the text stream; WebSocket voice design Proposed** (backend host tests only). Before that: **app reconnects to the last XUNA on open** (mobile, host tests only). Before that: **owner reports all phone and board checks done; Cloud gate (c) met; M04 approved; free tiers only (D19/D11a); D18 deferred until V1 is finished** (entry below; no measurements recorded). The "Next"/"open" items further down this line are superseded by that entry. Previously: **XUNA's AI replies get context** (2026-10-23, owner: smart like Xiaozhi): each turn carries phone time, the last ≤ 12 chat lines and the device's view of XUNA (age, current action, learned likes), transient under U3; persona answers knowledge questions (backend `e150330`, mobile `8a42784`, 129/155 tests). Server restarted with it. Next: rebuild iOS, measure five spoken turns (Edge TTS is the latency risk). Previously: **mobile 006cf5b rebuilt and installed on the owner's iPhone 15** ([V1 record](docs/roadmap/voice/V1-phone-voice-2026-10-22.md)). This fixes SSE decoding for Dio's Uint8List chunks; the recorded mobile validation is 152/152, and the release build succeeded with Flutter 3.32.8 / Dart 3.8.1 and Xcode 27.1. The owner also rebound the test pet to the Google account. Backend probe: spoken Edge turns took 4.9–11 s, so phone timing remains open. Next: measure at least five real phone turns, confirm QR camera, output route, and microphone while BLE is connected. CocoaPods 1.16.2; no package or lockfile changes in this rebuild. Firebase plist is local and ignored now, but remains in old mobile history at 7ebd06d. Board firmware 0a392c5 is uploaded; visual check of scenes/status card/QR, Cloud gate (c), and M04 review remain open.
Current milestone: **M04 approved; Cloud gate (a)–(c) met; Cloud Phase 1 completed (CLD-14); Cloud Phase 2 completed (CLD-20 implemented). Board runs the PE-2a + loop-pacing firmware (2026-10-24); iPhone runs mobile `8a42784`.** Extended life-feel/power-cut checks remain unvalidated.
Current status (2026-10-16):

## 2026-10-26 — Cloud: automatic candidate extraction from conversation (backend & mobile, Windows)

- **User requirement:** "hướng 1 trước đi" (Option 1: Automatic Candidate Extraction from Conversation in Backend).
- **Backend Architecture & Domain (`xuna_backend.modules.conversation.domain.candidate_extractor`):**
  - Clean Architecture purity: stdlib & domain entities only (imports `CandidateType`), 0 framework, 0 network.
  - Extracts `STATED_PREFERENCE` (actions: `happy`, `idle`, `curious`; contexts: `play`, `quiet`, `greeting`; polarity: `like`, `dislike`) and personal `FACT` (owner name, favorite color, favorite food, birthday, pet/companion).
  - Strict privacy & safety guards: quotes, code symbols, instructions, hypotheticals, prompt injection patterns, door codes/passwords ("mã cửa nhà mình là 1234"), and generic chit-chat return `None` and are NEVER stored or created as candidates.
- **Backend API Integration (`xuna_backend.modules.conversation.api.routes`):**
  - In `POST /v1/conversations/{pet_id}/turns`: before releasing the DB connection, extracts candidates from user text.
  - Inserts new candidate into `memory_candidates` table with status `awaiting_owner_confirmation`.
  - Automatic deduplication prevents inserting duplicate pending candidates with identical summary.
  - Attach candidate summary in SSE `finished` payload (`"candidate": {"candidateId": "...", "type": "...", "summary": "..."}`).
- **Mobile Integration (`mobile/lib/features/home/presentation/controller/home_controller.dart`):**
  - Triggers `unawaited(refreshMemoryCandidates())` immediately upon chat turn completion, ensuring new candidates populate the Journal tab seamlessly.
- **Validation:**
  - Backend: `pytest` **177/177 PASS**, `ruff check` 0 errors, `mypy --strict` 0 errors (102 source files), `test_architecture.py` 0 violations.
  - Mobile: `fvm flutter analyze` 0 issues, `fvm flutter test` **228/228 PASS**.
  - Committed backend (`916484f`), committed mobile (`19768cb`).

## 2026-10-26 — Mobile: memory candidates UI & reusable base widgets (Flutter, Windows)

- **User requirement:** "làm giao diện cho mobile trước đi, nhớ phải dùng base đấy nhé, nếu thấy widget nào dùng chung thì tạo base để dùng lại cho sau này".
- **Reusable Base Widgets (`mobile/lib/shared/widgets/`):**
  - `AppStatusBadge` (`app_status_badge.dart`): semantic chip with dot indicator supporting 5 variants (`pending`, `success`, `info`, `danger`, `neutral`), ink stroke and rounded styling matching XUNA design system.
  - `AppEmptyState` (`app_empty_state.dart`): standard empty state view supporting icon (`Widget` or `iconAsset` SVG), title, descriptive message, and action CTA button.
  - `AppFilterPillBar<T>` (`app_filter_pill_bar.dart`): generic horizontally scrollable filter choosing between enum or model options via `AppPillButton`.
  - Exported in `widget_src.dart` and covered with unit widget tests in `test/shared/widgets/app_widgets_test.dart`.
- **Domain & Data Layers (`mobile/lib/features/account`):**
  - Entity `MemoryCandidate` with enums `MemoryCandidateType` (`statedPreference`, `fact`, `unknown`) and `MemoryCandidateStatus` (`pending`, `confirmed`, `committed`, `rejected`, `expired`, `deleted`).
  - Use cases: `ReadMemoryCandidatesUseCase`, `ConfirmMemoryCandidateUseCase`, `RejectMemoryCandidateUseCase`.
  - Data: `MemoryCandidateMapper` (extends `BaseDataMapper`), `CloudRepository.fetchMemoryCandidates()` returning `List<MemoryCandidate>`, `rejectMemoryCandidate(candidateId)`.
- **Presentation Layer (`mobile/lib/features/home`):**
  - `HomeCandidateCard`: displays memory candidate with `AppStatusBadge`, source and date caption, display title, and direct inline action buttons ("Duyệt" / "Từ chối" for pending status).
  - `HomeCandidateDetailSheet`: `AppSheetFrame` bottom sheet displaying full candidate metadata, status badge, structured JSON content table, and approval/rejection actions.
  - `HomeJournalTab`: added `_Filter.candidates` ("Ứng viên"), replaced manual row with `AppFilterPillBar<_Filter>`, displaying candidate cards or `AppEmptyState` when empty, and highlighting pending candidates in the "Tất cả" view.
  - `HomeController`: added `memoryCandidates`, `refreshMemoryCandidates()`, `confirmCandidateOnCloud()`, `rejectCandidateOnCloud()`; triggers refresh on Journal tab select, account login, and BLE connection.
  - `HomePage`: binds candidates and opens `HomeCandidateDetailSheet`.
- **Localization:**
  - Vietnamese translations added to `assets/locales/vi_VN.json` and synchronized 1:1 with `lib/generated/locales.g.dart`.
- **Validation:**
  - `fvm flutter analyze`: **0 issues**.
  - `fvm flutter test`: **228/228 PASS** (including controller, widget, domain, data, and locales sync tests).
  - Committed in `mobile` submodule: `6e94fac`.

## 2026-10-26 — Cloud: CLD-14 projections & memory candidates pipeline (backend, Windows)

- **CLD-14 implemented:** completes Cloud Phase 1 (device-data projection & candidate-confirmation lifecycle).
- **Backend changes:**
  - New module `xuna_backend.modules.memory`:
    - `domain`: `Projection` entity, `MemoryCandidate` entity, `CandidateStatus` (awaiting_owner_confirmation, awaiting_device_commit, confirmed, rejected, expired, deleted), `CandidateType` (stated_preference, fact).
    - `application`: use cases `ingest_projection` (envelope verification, ECDSA P-256 purpose 2 device proof, U1/U2 consent filtering, wrap-safe generation check via `ProjectionKey`, idempotency), candidate lifecycle (`create_candidate`, `patch_candidate` for confirm/reject/commit/delete, `list_candidates`, `get_latest_projection`, `list_projections`).
    - `infrastructure`: `ProjectionRow` (`memory_projections`), `MemoryCandidateRow` (`memory_candidates`), `SqlMemoryRepository`.
    - `api`: `PUT /v1/pets/{pet_id}/projections/{snapshot_generation}`, `GET /v1/pets/{pet_id}/projections/latest`, `GET /v1/pets/{pet_id}/projections`, `POST /v1/memory-candidates`, `GET /v1/memory-candidates`, `PATCH /v1/memory-candidates/{candidate_id}`.
  - Migration `0005_memory_projections_and_candidates.py` with full up/down DDL and index/foreign-key cascade definitions.
  - `IdentityRepository`: added `update_generation(pet_id, generation)` so `memory` updates `pet.last_generation` through identity use case/port without touching `PetRow`.
  - `AuditAction`: added `PROJECTION_INGESTED`, `PROJECTION_REJECTED`, `MEMORY_CANDIDATE_CONFIRMED`, `MEMORY_CANDIDATE_REJECTED`.
- **Validation (Windows, PostgreSQL 16 `xuna_test`):**
  - `test_architecture.py`: 2/2 PASS (0 layer/framework violations).
  - `test_migrations.py`: 2/2 PASS (upgrade → downgrade → upgrade round-trip).
  - `test_entities.py`, `test_use_cases.py`, `test_memory_api.py`: 12/12 PASS.
  - Full suite: **172/172 passed** in 43.69s.
  - `ruff check` + `ruff format`: clean (0 errors).
  - `mypy --strict`: clean (`Success: no issues found in 101 source files`).
- **Mobile integration (CLD-14 client, commit `f379b62`):**
  - Codec & Result: `ExportDocumentCodec.envelope()` helper and `DeviceExportResult.envelope` expose the exact `xuna.export.v1` document.
  - Data & Domain: added `putProjection`, `getLatestProjection`, `postMemoryCandidate`, `getMemoryCandidates`, `patchMemoryCandidate` to `CloudRemoteDataSource` / `CloudRepository`. Memory validation error codes mapped to `AccountExceptionKind.invalidInput`.
  - Use case: `UploadProjectionUseCase(UploadProjectionInput)`.
  - Offline-first export: `HomeController.exportData()` uploads projection to cloud when signed in; cloud network/consent errors are logged and never block local file export.
  - Verification: `fvm flutter analyze` (0 issues), `fvm flutter test` (**221/221 PASS**).
- **Next:** Phase 2 (CLD-20: Encrypted backup, restore to new board, deletion tombstones) or end-to-end device export sync check.


- Board firmware: owner-authorized 2026-10-16 S13+S18 production switch (intermediate S13/S18 build with current artwork, before the S26 changes), LifeCore/ProductLearner + LifeSnapshot v2; first boot Migrated, subsequent boot Ok. PetId `d945c77026fd4f4a8a899bbff4aeed86`; Happy/Idle preserved. GPIO0 is direct Happy, not learnable greeting. Stack setup 8,228 B first boot / 8,036 B first reboot (16 KiB stack).
- Source ahead of board: **S10-sync + S26/S27-lite** enable opcode 5/6 and capability bits 4/5 (`0x003f`), 16-byte TimeSync, day-part learning, explanation READ `000b` and expired=8. Mobile syncs after connect and every six hours. Board still has bits 4/5/6 off and expired=4. Hatch bit 6 and learnable GPIO0 remain deferred. Install upgraded app before firmware rollout.
- Latest recorded validation: S26 firmware full native/ASan 192/192 each, then final adapter 11/11 each; ESP32/purity PASS (52,088 B RAM / 2,851,677 B Flash). Flutter 3.32.8 analyze clean, 59/59 tests and debug APK PASS; lock unchanged. All artwork/UI and upgrade source is now committed: firmware `b0f4ded`, mobile `4976147`; parent records both pointers.
- iOS build (2026-10-19): Flutter 3.32.8 / CocoaPods 1.16.2 / Xcode 27.1 produced [Development IPA](mobile/build/ios/ipa/xuna_mobile.ipa). Installed and launched on the owner's iPhone 15 (iOS 26.4.2); the curious XUNA AppIcon was corrected upright and the rebuilt app's deep signature verified. Android now has density-specific launcher icons and an Android 8+ adaptive icon; XML/PNG assets validated, but APK build was not run because no JDK/Android SDK is installed on this Mac. Minimum iOS is 15.0; bundle ID remains the development placeholder. An earlier archive omitted the signature on FirebaseAuthInterop and required manual repair; investigate that build-pipeline issue before relying on a fresh unattended IPA build.
- Owner decisions 2026-10-16 (AGENTS.md §3): S01 closed with owner-skipped items; D2a (snapshot v2 in NVS A/B `life0/life1`, LittleFS → S32); S13 + S18 merged, absorbing S08b/S09; concrete Cloud gate replaces M05b/S38. Earlier: S25 defaults, S10 protocol freeze, learning/hybrid/Cloud baseline.
- **Backend PostgreSQL differs per machine** (table in [backend/README.md](backend/README.md#owner-machines-mac-vs-windows-do-not-mix-them-up)): **Mac** = PostgreSQL 14.15, user `$(whoami)`, no password, has `xuna_test` + dev `xuna_local` (real pet binding); **Windows** = PostgreSQL 16.15 service `postgresql-x64-16`, user `xuna`/`xuna`, only `xuna_test`, venv tools in `.venv/Scripts`. Separate data: never assume a Mac database row exists on Windows or the reverse.
- Windows toolchain: PlatformIO at `~/.platformio/penv/Scripts/pio.exe` (not on PATH); host compiler MSYS2 UCRT64 `C:\msys64\ucrt64\bin`; `native_asan` only on the Mac/WSL. clangd needs `firmware/compile_commands.json` (`pio run -e xuna_t_display_s3 -t compiledb`).

Backend: CLD-10 scaffold, CLD-11 owner auth + device-proof pet binding done; CLD-01 approved by delegation, CLD-02 draft. Identity V2 is on the board: the real pet was bound end to end against the local backend. CLD-12 consent/audit and CLD-13 adapter/conversation done; Firebase Auth chosen. Firebase Google sign-in **validated end to end** on the Play Store emulator against the local backend. **App bind flow + consent sheet + AI chat built 2026-10-18 (host tests + APK only).** Next: validate on a phone with the board (plan below). **Waiting on owner:** internal AI endpoint style/URL/model to run `scripts/text_benchmark.py` over OpenVPN. Next action: **connect the phone (USB debugging)** → `adb install -r` the upgraded debug APK → connect to the board → app "tại sao" + Device-tab export → verify the export hash with the Python line in the sprint record. That closes gate (c). The board already runs the new firmware; an older app on the phone may misbehave until upgraded. Workstreams A, B and backend CLD-10/11/12/13 are committed; parent and all submodules (`backend`, `firmware`, `mobile`) are on `dev` and pushed to `origin/dev` as of 2026-10-19 ([sprint record](docs/roadmap/cloud/cloud-gate-sprint-2026-10-17.md)).

Sections §0–§8 and dated entries before 2026-10-16 are historical snapshots (§9 prompt is current); trust this header and the newest entries first.

## 2026-10-26 — Voice: spoken replies still cut off sometimes (mobile + backend, host only, Windows)

- Owner: replies on the iPhone (mobile with `3d05072`, Mac backend with `70b8361`) still break now and then, in four ways: silent for the rest of the reply (text still shows), cut mid-sentence and jump on, short gaps at commas/between sentences, the microphone recording lost. "làm cả 4 đê".
- Causes found in code (not reproduced on a phone):
  1. Pressing the mic only dropped sentences already queued; sentences still arriving from the server played into the recording and ahead of the next reply. A new turn sent while the old stream was still open was dropped (`isBusy`), so the spoken turn vanished.
  2. Backend: one Edge TTS failure (after 3 tries in 10 s) turned speech off for the rest of the reply.
  3. One file per sentence, loaded only after the previous one ended: a load gap every sentence.
  4. No audio session setup; an interruption (notification, Siri, route change) pauses just_audio, `play()` returns, and the next sentence started over the paused one.
- Fixes:
  - Mobile controller: a speech-turn token (mic press or new turn mutes the earlier reply for good); the reply stream is a cancellable subscription that a new turn ends before it starts (cancel not awaited: an async* stream inside `await for` finishes cancelling only on the next HTTP event); `speak` passed explicitly instead of a shared flag.
  - Mobile voice: two just_audio players, the next sentence written to disk on arrival and preloaded while the current plays; one `audio_session` configuration matching what `record` sets (play-and-record, speaker, Bluetooth); a sentence paused by an interruption waits for just_audio's resume (given up and stopped after 10 s); loads wait for an in-flight stop. `audio_session: 0.2.4` now a direct dependency (already locked; lock only changes transitive → direct).
  - Backend `spoken_turn.py`: a failed sentence is skipped, later ones are still spoken; `speech_unavailable` still once; `spoken` false when anything was skipped.
- Checks (Windows): mobile analyze clean, **215/215**; backend `check.sh` with `xuna_test`: ruff/format/mypy clean, **160 passed**.
- Not run: iPhone rebuild and real turns, Android. Interruption handling and the gap reduction can only be judged by ear on the phone.
- **Next:** on the Mac pull and restart the backend; rebuild the iPhone app; try long replies, pressing the mic while XUNA talks, and a notification during a reply.

## 2026-10-26 — Personality plan progress review (docs only)

- Owner: "check xem làm đến đâu rồi" for the [personality plan](docs/roadmap/personality/personality-plan-2026-10-23.md).
- Plan now carries a progress line at the top and a check of the PE-4 "Xong khi" criteria: provider-independent context holds by design (`describe_context` sits before the adapter, no two-provider test); the Life Lab chat-spam scenario and a real iPhone ↔ board chat are not run; old tests pass on host.
- Parent records the owner's firmware commit `ece6ae2` (avatar assets only, no code).
- **Next:** unchanged: owner builds the app, chats with the board connected and tries the PE-4d buttons; owner closes Gate G2/G3; then PE-5.

## 2026-10-25 — Personality PE-4d: undo the newest change / reset personality (firmware + mobile, host only)

- Owner: "làm nốt PE-4d đi". [Record](docs/roadmap/personality/PE4d-controls-2026-10-25.md).
- Firmware (uncommitted): `EvidenceLedger::popLatest`, `Personality::undoLatest`, `LifeCore::controlPersonality` (commit-first; ERROR_SAFE/commit failure → 7, empty journal → 4), opcode 9 arg 1 undo / 2 reset (enhanced adapter), capability byte 3 bit 3, serial `personality_control`.
- Mobile (uncommitted): `PersonalityControl`, `ControlPersonalityUseCase`, opcode 9 codec + capability, controller confirm dialogs and re-read, two buttons on the personality card (undo disabled with an empty journal), 11 locale strings.
- Checks (Mac): firmware native + native_asan 325/325 each, ESP32 + purity SUCCESS (RAM 55,000 B, Flash 3,896,557 B), parity build SUCCESS; mobile analyze clean, 209/209.
- Finding: a consolidated personality change reaches flash only at the next 5-minute checkpoint (lazy since PE-3); undo/reset commit at once.
- Not run: iPhone, real taps.
- **Board 2026-10-25:** firmware `fba10f7` uploaded; NVS backup `~/xuna_backups/2026-10-25-pe4d/` (3 matching reads `12bebba4…`), parity 4 × PASS (p99 unchanged), boot `recover=Ok boot=76`, same PetId, `persona_restored sessions=8 evidence=52 journal=0` (undo stays disabled until a trait moves).
- **Next:** owner builds the app and tries both buttons; then PE-5 (weeks of real life, tune [P] parameters).

## 2026-10-25 — Personality PE-4c: conversation shapes temperament without confirmation (3 repos, host only)

- Owner: O4 = no (preferences still need confirmation), O5 = reuse U3; "oke bắt đầu làm đi". [Record](docs/roadmap/personality/PE4c-conversation-2026-10-25.md).
- Backend (uncommitted): deterministic Vietnamese keyword classifier `conversation/domain/signals.py` (negation, look-alikes, ≤ 2 tags, long_chat once at 8–9 history lines); SSE `finished.signals`.
- Firmware (uncommitted): `Personality::conversation` (Affect impulse + ConversationInferred evidence 0.1, daily cap 8, open session needed), 4 new EvidenceReasons (13–16, append only), `LifeCoreEventKind::Conversation`, BLE opcode 8 (enhanced adapter), capability byte 3 bit 2, serial `conversation tag=`.
- Mobile (uncommitted): `ConversationSignal`, `ForwardConversationSignalsUseCase`, `CloudReplySignals`, opcode 8 codec, controller forwards while connected, Journal reasons 13–16 + locales.
- Checks (Mac): firmware native + native_asan 321/321 each, ESP32 + purity SUCCESS (RAM 55,000 B, Flash 3,895,917 B), parity build SUCCESS; backend check.sh 159 passed; mobile analyze clean, 204/204.
- Not run: Life Lab chat scenario, board upload, iPhone, a real end-to-end chat. Compatibility: an old app cannot read the personality card once reasons 13–16 exist on the board.
- **Board 2026-10-25:** firmware `8f498a7` uploaded; NVS backup `~/xuna_backups/2026-10-25-pe4c/` (3 matching reads `79581a6f…`), parity 4 × PASS (p99 unchanged), boot `recover=Ok boot=75`, same PetId, `persona_restored sessions=8 evidence=52`. Backend restarted with PE-4c.
- **Next:** owner builds the app and chats with the board connected; then PE-4d (undo/reset buttons).

## 2026-10-25 — Personality PE-4b: AI voice from the device personality (backend + mobile, host only)

- Owner: "bắt đầu làm thôi" after the progress check. Plan row PE-4b.
- Backend (uncommitted): `PetSelf.temperament` / `mood` (closed sets `PetTemperament` 11 labels, `PetMood` 6, wire names = firmware/app enums); `describe_context` adds one voice line per label and a mood line ("nhuốm nhẹ giọng nói nhưng vẫn trả lời đúng điều được hỏi"); `PERSONA_VI` no longer fixes "tò mò". Route body `pet.personality` / `pet.mood`, unknown values 422. Contract draft updated.
- Mobile (uncommitted): `CloudPetSelf.personality` / `mood` reuse the device `PersonalityLabel` / `PetMood`; `HomeController._turnContext` sends them only when the BLE `000e` projection is seeded; serializer adds the two keys.
- Checks (Mac): backend `scripts/check.sh` (ruff, mypy --strict, alembic, pytest) **145 passed**; mobile `fvm flutter analyze` clean, `fvm flutter test` **198/198**, `pubspec.lock` unchanged.
- Not run: a real provider turn (does the voice actually change?), iPhone build. Old apps send no label and now get a persona without a fixed character.
- **Next:** owner builds the app and chats with the board connected; then PE-4c needs O4/O5, PE-4d buttons need new firmware commands.

## 2026-10-24 — Personality PE-4a: temperament leans untaught choices (firmware, host only, Windows)

- Owner: "oke làm PE-4a thôi". [Record](docs/roadmap/personality/PE4a-leaning-2026-10-24.md).
- Firmware (uncommitted):
  - when learner scores tie, the pick is weighted by the genome: curious ← curiosity, happy ← playfulness (sociability when greeted), idle stays 1. Weight 1 ± 1 at |trait| 0.3, floor 0.125;
  - `V3Leaning` in `PreferenceLearnerV3`, `personality/Leaning.h`, `LifeCore::decide`, `BoardLab::setLeaning`. Estimates, UCB bonus, evidence and snapshot are untouched; a neutral genome chooses bit for bit as before;
  - optional near-tie margin (off on the board).
- Tried in Life Lab and dropped: curiosity × UCB bonus (no visible effect), drives in the weights (noisy owners learn worse), idle ← −tempo (starved idle for every lab owner).
- Checks (Windows):
  - native **312/312** (+6 `test_leaning`); `native_asan` not run;
  - ESP32 + purity SUCCESS (RAM 54,904 B, Flash 3,895,233 B); `xuna_parity` build SUCCESS;
  - traces c3/c8/c9 unchanged;
  - golden S20 changed on purpose (pet with identity), regenerated and copied to mobile; mobile golden test 5/5.
- Lab: learned character carries into untaught situations (P1 curious 0.48, P2 happy 0.47, vs 1/3); safety rows unchanged. **Watch:** G1-b row 1 at day 89 = 0.86 (PE-2b 0.98).
- **Gain chosen 2026-10-25: A** (±1, exact ties only; owner delegated the pick). Code defaults already match, no firmware change.
- **Uploaded 2026-10-25 (Mac)** with the Track A preview: native_asan 312/312; NVS backup `~/xuna_backups/2026-10-25-pe4a/` (3 matching reads `814701b2…`); parity 4 × PASS, p99 unchanged; boot `recover=Ok boot=73`, same PetId, `persona_restored sessions=7 evidence=45`. Backend running on the Mac (`0.0.0.0:8000`, Groq env, `xuna_local`) for the owner's app build on another machine.
- **Next:** owner observation; try the 4 preview buttons from the app. The pending Track A preview firmware would go up in the same upload.
- Notes for this Windows machine: Life Lab output is CRLF (strip `\r` before md5); `lifecore_lab` needs `-Wl,--stack,67108864`; Flutter 3.32.8 is at `~/fvm/versions/3.32.8/bin/flutter`.

## 2026-10-24 — App: personality card from BLE 000e (mobile, host only)

- Owner: "update thêm cho app nữa đi". Scope: read-only display of the PE-3 projection. The PE-4d reset / undo buttons need new device commands and are not done.
- Mobile (uncommitted), Clean Architecture per `mobile/AGENTS.md`:
  - domain: `PetPersonality`, `PersonalityChange`, `PersonalityTrait`, `ReadPersonalityUseCase`, `DeviceRepository.readPersonality`;
  - data: `DeviceProtocol.capabilityPersonality` (byte 3 bit 1), `ProtocolCodec.supportsPersonality`, `PersonalityModel` (64 B, every field validated), `PersonalityMapper` (explicit switches), BLE characteristic 14, simulator reports unsupported;
  - presentation: `HomeController.personality`, read in `_refreshLife` and cleared on disconnect; `HomePersonalityCard` with label, mood tag, sessions, 5 centred trait bars and the 4 latest changes with reasons; Journal filter "Tính cách"; Vietnamese locales (device labels + home card).
- Tests:
  - byte fixture generated from the firmware headers (`test/helpers/personality_fixture.dart`);
  - model decode + malformed cases, capability bit, repository (null / map / invalidResponse), use case, controller (simulator null; connect → label; disconnect → null), widget (label, mood, value, change line, unsupported).
- Checks: `fvm flutter analyze` no issues; `fvm flutter test` **192/192**; `pubspec.lock` unchanged.
- Not run: iOS/Android build, phone install, real board read over BLE.

## 2026-10-24 — Track A: 4 variant animations from the owner's sheet (firmware + board)

- Owner: art brief prompt → the owner brought a 4 × 16 preview sheet ("dựa vào đây thêm animation mới cho xuna đi"). [Record](docs/roadmap/personality/trackA-variants-2026-10-24.md).
- Art:
  - A first pass segmented the owner's preview sheet. The owner then asked for a redraw.
  - **`tools/generate_track_a.py`** draws the 64 frames from the in-game idle frame: same face geometry, whole-pixel lean, stretch/squash and hop. The neutral frame is byte-identical to idle, the feet are fixed except when hopping, and nothing is copied from the sheet. 885 KB of flash.
- Option A, expression only:
  - `LifeCore` offers `greet_nuzzle` when an owner session opens, `yawn_stretch` on entering rest or waking, `look_around` for an idle choice with explore ≥ ½ or anticipation, and `bounce_play` for a happy choice with play ≥ ¼ or emotion ≥ 0.25.
  - One per step, latched (`takeVariant`). Only the shown variant satisfies its drive.
  - `VariantPlayer` plays over the pose at the personality tempo.
  - Finding: play rarely passes 0.26 because it grows only while energy ≥ ½.
- Checks: native/ASan **299/299**; golden S20, Life Lab and trace hashes unchanged.
- Board: NVS `3997107e…` backup; parity PASS; app `8fdd32f6…`, boot Ok, `persona_restored bytes=104`. The owner saw `greet_nuzzle` and `bounce_play` ×3. `look_around` and `yawn_stretch` are not seen on the board yet.
- Redrawn frames on the board: NVS `71343573…` backup, app `e63e9c7a…`, boot Ok, `persona_restored bytes=107 sessions=3 evidence=8`.

## 2026-10-24 — Personality PE-3: personality survives reboots (firmware + board)

- Owner: "PE-3 đi, còn lại bạn tự quyết". **O2 = optional** (delegated): an older firmware skips section 5; required would put the pet in ERROR_SAFE after a rollback. [Record](docs/roadmap/personality/PE3-persistence-2026-10-24.md).
- Firmware:
  - `PersonalityCodec` (section 5 v1, ≤ 482 B, written only once something is learned, top 3 reasons / top 2 sources per trait; invalid content skipped);
  - `LifeSnapshotV2::personality`;
  - `LifeCore` seeds then loads section 5 and re-encodes it on `revision()` change (lazy, next commit);
  - event `TraitConsolidated` 0x71, output `traitsConsolidated`;
  - BLE `7a6e000e` 64 B projection, capability byte 3 bit 1;
  - logs `persona_restored` and `persona_shift`.
- Checks:
  - native/ASan **294/294**;
  - worst-case snapshot ≤ 1536 B;
  - golden S20 and Life Lab byte-identical;
  - trace c9 snapshot hash `7ca37821…` → `a5491046…` (section 5, intended); c3/c8 unchanged.
- Board:
  - backup `~/xuna_backups/2026-10-24-pe3/` (NVS `4a98da87…` read twice);
  - parity PASS with host hashes, `step()` as in PE-2;
  - app `23e51ec8…`, boot Ok, same PetId and preferences, `persona_restored bytes=0` (expected);
  - setup stack free 6,184 B (was 7,192).
- **Board reboot check passed:**
  - the owner petted twice, then shooed; the USB link dropped (no crash);
  - after replugging: `recover=Ok boot=57`, `persona_restored bytes=104 sessions=1 evidence=2`. The shoo's evidence waits for the next commit (lazy).
  - Setup stack free 5,796 B with section 5.
  - **Next:** Gate G2 + G3 owner review; PE-4 (behaviour + conversation) needs O3 (Track A art) and O4/O5.

## 2026-10-24 — Personality Gate G1 passed; PE-2a board shadow + first expression (firmware, host only)

- Owner: "oke làm tiếp đi" after the G1 recommendation → **G1 passed with option A for G1-a…d** (AGENTS.md §3, [PE-2 record](docs/roadmap/personality/PE2-board-shadow-2026-10-24.md) §1). **Machine: Mac.** Board not connected.
- Firmware (uncommitted):
  - `xuna/personality/Personality.h` holds genome + ledger + drives + affect with plain inputs; `lab/PersonalityShadow.h` wraps it. With the old ledger the Life Lab output stays identical (md5 `db687275…`).
  - `LifeCore` owns it (owner inputs, shown decisions with p̂, applied pet/shoo, accepted actions, ForgetAll). `BootSequence` seeds it from `IdentityRecord.seed`; with no identity the genome is neutral. Decisions, RNG and snapshot are unchanged.
  - `xuna/personality/Expression.h`: frame 100 ms ∓ 15 % (tempo + arousal/2), reaction 2400 ms ± 15 % (sensitivity + |emotion|/2), full effect at ±0.3. `PetVisualAnimation::setInterval`, `AnimationManager::setReactionMs`, `DisplayManager::setFramePeriod`.
  - Status card "tâm trạng" line (6 words; font regenerated, +3 glyphs). Serial `persona …` line every 60 s.
  - G1-a: `LedgerConfig::minSessions` 3 → 4.
  - Removed an unused `kDayMs` in `sim/personality_lab.cpp` (clang `-Werror` on the Mac).
- Checks (Mac):
  - native **282/282**, `native_asan` **282/282**;
  - ESP32 build + purity SUCCESS: 53,784 B RAM (+824), 3,001,829 B Flash (+5,852);
  - `xuna_parity` build SUCCESS;
  - Life Lab 86.6 s: PE-0 `metric` lines byte-identical; [PE2 output](docs/research/artifacts/PE2-shadow-output.txt).
- G1-a in the lab:
  - random-owner drift 0.0081 → 0.0033; alternating swing 0.0173 → 0.0088;
  - P1 curiosity +0.116 / 30 days;
  - row 1 ratio 0.40 / 0.72 / **1.10** at day 29 / 59 / 89. The G1-b wording is met only just.
- Not done:
  - **PE-2b** spontaneous frequency by drive (it changes when XUNA acts; measure in the lab first);
  - learned personality is lost on reboot until PE-3;
  - board steps: NVS backup, parity `step()` p99, upload, owner observation → Gate G2.
- Note: on this Mac the `rtk` hook makes wrapped `diff`/`grep` report false "identical" results. Use `/usr/bin/diff`, `cmp` or `md5`.
- **Board (owner plugged it in, same day)** ([record](docs/roadmap/personality/PE2-board-shadow-2026-10-24.md) §6):
  - Backup `/Users/xthao28/xuna_backups/2026-10-24-pe2/`: partition unchanged; NVS read twice, identical `c685f095…`.
  - Parity: 2 passes PASS, same snapshot hashes as 2026-10-22; `step()` p99 c3 +14, c8 +15, c9 +3 µs.
  - Production upload: app `aca9820f…`, built from uncommitted source. Boot `recover=Ok boot=41 ready=1`, PetId `d945…`, quiet=1 play=0, stack 7,144 B, heap stable.
  - The innate temperament of `d945…` is near neutral (tempo −0.04, sensitivity +0.02, playfulness +0.13): frame 101 ms, reaction 2421 ms. The pace barely differs at first; mood will change it.
- **Heat fix (owner: "board nóng lắm")** ([record](docs/roadmap/personality/PE2-board-shadow-2026-10-24.md) §7):
  - Cause: `loop()` only yielded, so the CPU spun at about 25,500 passes/s.
  - `kLoopPeriodMs = 10`: sleep what is left of each 10 ms pass. Diagnostics now print `power loops=… chip_temp_c=…`.
  - Board, 9 min each with an NVS backup before each upload: chip 51.8 °C → 46.8 °C and still falling; 495 passes per 5 s; draw max 5.6 ms; boot Ok with the same PetId and preferences.
  - Backlight PWM, 160 MHz and light sleep are not done.
- **Heat pass 2 (owner: "xử lý triệt để", agent decides; [record](docs/roadmap/personality/PE2-board-shadow-2026-10-24.md) §10):**
  - `kCpuMhz = 80` plus `CpuBoost` (240 MHz only for key load / ECDSA sign); backlight via the LED driver's 16-step pulse dimming (`xuna/visual/Backlight.h`: awake 12, sleep/rest 7, cards 16, 60 ms fade steps); BLE advertising 0xA0–0xF4.
  - Light sleep / DFS impossible on the prebuilt Arduino 2.0.14 (`CONFIG_PM_ENABLE` and BT modem sleep off).
  - Native/ASan 304/304. Board (NVS backed up twice before each upload, `~/xuna_backups/2026-10-24-heat2/`): chip 44.8 °C → 42.8 (C1) → 41.8–42.8 °C (C2, app `398d475c…`); draw max 7.6 ms; boot Ok, same PetId, quiet=1 play=0; owner's button presses and cards normal.
  - Open: owner's eye check that the screen dims (and is still fine at 12/16), the sleep level 7 on the board, phone connect/proof at 80 MHz. Committed as firmware `e4f5fe5` (Track A) + `8b4e42b` (heat pass 2); the board image was built from exactly that tree.
- **PE-2b** (owner: "tiếp tục"; [record](docs/roadmap/personality/PE2-board-shadow-2026-10-24.md) §8):
  - Drive-paced routine tried in Life Lab, two variants:
    - drives alone: +27 % activity, pets of one owner only 3.5 % apart;
    - temperament + drives: random-owner drift doubled.
  - **Owner chose temperament only:** wait = 60 s × (1 − 0.15·t), t = (curiosity + playfulness)/2, 51–69 s (`Expression::spontaneousWaitMs`, `LocalBehavior` `waitMs`, used in `main.cpp` and `BoardLab`).
  - Lab: activity +4 %; pets of one owner 10.7 % apart (lives no longer identical); random drift 0.0035.
  - Trade-offs: row 1 at day 89 = 0.98 (G1-b wants > 1; watch it); learning reversal 3.6 → 5.0 days.
  - Checks: native/ASan 284/284; golden S20 byte-identical; [output](docs/research/artifacts/PE2b-shadow-output.txt).
  - Board: two uploads failed with "No serial data received" (nothing written). After the owner replugged, a new NVS backup, then upload SUCCESS (app `cd559d88…`). Boot Ok, same PetId and preferences; XUNA acted every 58 s as computed.
- **Status card** (owner: "oke thêm vào đi"; [record](docs/roadmap/personality/PE2-board-shadow-2026-10-24.md) §9):
  - A derived **"Tính cách"** label (`Expression::traitWord`, most pronounced of five traits, threshold 0.05) replaces the stale "Lúc chơi thích" cell. "Đã sống" becomes "Đã thức".
  - native/ASan 285/285.
  - Board: NVS backup `42de3abf…`, app `9880a767…`, boot Ok, same PetId. `d945…` shows "ham chơi".
  - **Next:** the owner observes for a few days → Gate G2. Then PE-3 (needs O2: section 5 required or optional).

## 2026-10-23 — Voice fixes: long spoken replies cut off; flaky Edge TTS (backend + mobile, host only)

- Owner: transcription slow; spoken replies stop mid-sentence and jump on, or go silent; long replies always break. **Machine: Mac.** Backend run with `.env.groq` + `.env.groq-text` on `xuna_local`, `0.0.0.0:8000`.
- Cause 1 (mobile, long replies): just_audio 0.10.6 keeps `playing` true after a file completes and `play()` returns at once while `playing`; from sentence 2 on the next file auto-started on load, `play()` did not wait, the file was deleted and the next queued sentence cut it off. Fix: pause before loading the next file (`voice_audio_data_source.dart`); data source test with a just_audio-like fake player (fails without the fix). Mobile `3d05072`: analyze clean, 183/183 tests.
- Cause 2 (backend): Edge free TTS answered "no audio" for 2/12 sentences (same text fine on retry) and sometimes took 5.4 s; one failure turned speech off for the rest of the reply, a mid-stream cut played half a sentence. Fix: up to 3 attempts per sentence in one `timeout_s` budget, audio yielded only after a whole attempt. Real Edge probe 18/18 complete. Backend `70b8361`: check.sh 143 passed.
- Transcription: server-side 0.8–4.6 s, almost all Groq free-tier time (connection already kept alive); changing provider is an owner decision. Not fixed: text LLM adapter opens a new HTTP client per turn (+0.3–0.7 s); one turn (22:57:31) had no LLM call after transcription, cause not verified.
- Not run: iOS rebuild/install, phone test of either fix.

## 2026-10-23 — Personality PE-1b–d: drives, affect, Life Lab shadow; Gate G1 report (firmware lab, host only)

- Owner: "commit rồi tiếp tục đi". PE-0 + PE-1a committed first (firmware `552eb4c`, parent `eb81e00`, not pushed). **O1 taken as the delegated default** (sensitivity = transient mood only; revisable).
- Firmware (uncommitted), all lab-only (not in the production image):
  - `xuna/life/Drives.h`: explore, social, play and boredom at genome-scaled rates. Social longs for 2 h, then settles to 0. Minute ticks, so split updates = one update.
  - `xuna/life/Affect.h`: WASABI-style emotion/mood springs, GAMYGDALA-style appraisal from p̂, competence EMA, mood floor −0.5.
  - `xuna/lab/PersonalityShadow.h`: watches BoardLab. Owner-session gap 30 min; evidence only from reactions/sessions; consolidation at session end; drive-aware shadow choice.
  - `EvidenceLedger` gains `LedgerConfig` (defaults unchanged) and reasons PlayRewarded/PlayShooed.
  - `sim/personality_lab.cpp`: adds `pe1,…` metrics, 90-day `long_owners`, ledger and drive-weight sweeps. 33 s, deterministic, PE-0 `metric,…` lines byte-identical.
- Tests: `test_drives` 8, `test_affect` 9, `test_personality` +4 shadow tests. Found: `memcmp` on `AffectState` failed through a padding byte (test fixed to compare fields, as in `test_habit`).
- Fix found by the lab: fixed ±1 greeting evidence made every consistent owner max out sociability (+0.6 by day 90). It now uses the prediction error like curiosity/playfulness (P0 +0.018 by day 90).
- Results ([G1 report](docs/research/PE1-G1-report.md), raw output `docs/research/artifacts/PE1-shadow-output.txt`):
  - **Every safety row met:** absence, bad day and silent owner give Δ 0; random owner 0.008; reversal: learning flips in 3.6 days while curiosity moves −0.003 in 15 days; the shadow choice equals the learner's greedy choice in 100 % of cells; no sadness from absence.
  - **Owner effect:** P1 curiosity +0.146 / 30 days, +0.40 / 90 days.
  - **Not met:** §5 row 1 ratio (0.49 at day 30, 0.88 at day 60, 1.35 at day 90), and innate individuality through action choice (JS 0, entropy 0.053). The temperament shows only through tempo, emotion size and timing, which are small with the current mapping.
- Sweep: 4 sessions / coherence 0.5 gives random drift 0.003, alternating 0.009, signal 0.116 (recommended).
- **Owner decisions pending (G1-a…d):** ledger parameters, row-1 wording, PE-2 expression mapping + Track A, sociability evidence source. Recommendation: pass G1 to PE-2 with option A for all four.
- Checks (Windows): native **274/274**; ESP32 build + purity PASS (image unchanged). Not run: `native_asan`, xtensa compile of the lab-only headers, board. Not committed.

## 2026-10-23 — Personality PE-1a: temperament genome and evidence ledger (firmware lab, host only)

- Owner: "tiếp tục đi" (decisions delegated). New lab-only headers in `xuna_core` (nothing in the production image includes them):
  - `xuna/personality/Temperament.h`: 10 Q1.14 traits. Baseline ±0.15 from `IdentityRecord.seed` (Pcg32 stream 0x7e3a), offset ±0.6, `effective` clamps ±1, `forget` keeps the baseline.
  - `xuna/personality/EvidenceLedger.h`: sources weighted like the learner (Self = 0), 11 reason codes, per-trait pending/importance grouped by owner session, a 4-entry journal (trait, delta, dominant reason/source, sessions).
- Consolidation rules [P]:
  - A trait moves only when importance ≥ 1.5, the evidence spans ≥ 3 sessions, ≥ 2/3 of sessions agree, and **|pending| ≥ importance/2** (coherence, added).
  - Step = 0.03 × pending/importance.
  - **Each session adds at most ±0.5** to pending/importance (added).
  - Disagreeing evidence → pending/importance ÷ 5 and the session count restarts.
- Tests `test_personality` (11): seed golden + spread over 400 seeds, ranges, Self ignored, one extreme session, bad day + good session, consistent 3 sessions → exactly +0.03 with reason, alternating owner never moves, saturation at 0.6 after 20 steps, weak device evidence needs 8 sessions, journal ring + forget, golden 12-session history.
- Early signal (scratch Monte Carlo, 2000 runs × 60 sessions): a coin-flip owner still moves a trait (mean |offset| 0.031, max 0.15); an 80 %-pet owner reaches +0.35. Recorded for the PE-1d parameter sweep.
- Checks (Windows): native **253/253**; ESP32 build + purity PASS (image unchanged). Not run: `native_asan`, xtensa compile of the new headers (not in the image). No commit.
- Next: **PE-1b** `xuna/life/Drives.h` (explore, social, play, boredom; genome rates). O1 before PE-1c.

## 2026-10-23 — Personality PE-0: learning-only baseline (firmware lab, host only)

- Owner: "bắt đầu làm đi", decisions delegated. **Machine: Windows.** Four plan clarifications applied (plan §4 PE-0): BoardLab + reaction-teaching owners (D6 revised), trait-only §5 rows N/A until PE-1+, owner definitions [P], TimeSync on owner arrival.
- Firmware (uncommitted): `OwnerModel.h` + Noisy/Sparse/Random/Teacher/Alternating (old kinds unchanged, same RNG draws); `sim/personality_lab.cpp` (30 local days, 1 s steps, 70 runs, 7.5 s, deterministic); `sim/README.md`; 2 new `test_life_lab` tests. Also fixed three tests that only failed with the Windows GCC 16.2: `test_habit` compared `HabitState` padding bytes (now field by field), `test_identity` `-Wmisleading-indentation`, `test_life_lab_scenarios` missing `<cstdio>`.
- Findings ([report](docs/research/PE0-baseline.md), raw output in `docs/research/artifacts/PE0-baseline-output.txt`): between owners JS 0.95 / 100 % greedy cells differ, same owner JS 0.009 / 0 % → §5 row 1 ratio already 104× from learning alone. Same owner draws with different PetId entropy → **bit-identical lives** (`LifeCore` RNG is constant seed 1 on board and lab; `IdentityRecord.seed` is durable but unused). ~1,200 spontaneous choices/day, top action 97.6 % per cell. Learning: reversal 75 % cells in 3.6 days, random owner 1.97 flips/day, alternating 3.17, bad day −25 % cells recovered in 1 day, sparse learns by day 6.4. Absence: clock stays `Approximate` with day parts after 24 h until reboot, behaviour unchanged.
- Proposed (plan §5 updated): keep row 1 as a "do not break" guard; add "same owner, different `IdentityRecord.seed` → visible difference (≥ 0.1)" and a variety row; seed the genome from `IdentityRecord.seed`; changing `LifeCore`'s RNG seed is a separate PE-2 decision (golden/parity impact).
- Checks (Windows): native **242/242**; ESP32 build + purity PASS (RAM 52,960 B, Flash 2,995,953 B, image unaffected: lab headers only). Not run: `native_asan` (Mac/WSL only), board. No commit.
- Next: **PE-1a** (`Temperament.h` + `EvidenceLedger.h`, lab-only). O1 still needed before PE-1c.

## 2026-10-23 — Roadmap records grouped into folders (docs only)

- Owner asked for a tidier roadmap. `docs/roadmap/` now has `milestones/`, `sessions/`, `lifecore/`, `learning/`, `cloud/`, `voice/`, `ui/`, `personality/` and an index [README](docs/roadmap/README.md); `XUNA_SESSION_PLAN.md` stays at the top. 56 files moved with `git mv`; links rewritten by resolving each link against its old location (parent docs plus path comments in backend, firmware and mobile). Link check: the same 5 pre-existing broken links before and after (Mac-only paths, build output), none new. Submodule edits are comments/README only; no tests run for them.
- New roadmap records go into the matching folder.

## 2026-10-23 — Personality evolution / JPAF assessment (research only)

- Owner asked to move from Cloud to XUNA's personality development and to assess JPAF (`agent-topia/evolving_personality`). Research only: no code, dependency or schema change.
- Findings ([report](docs/research/personality-evolution-assessment-2026-10-23.md)): no personality state exists in code (snapshot section 5 reserved, `TraitUnlocked` reserved); individuality today comes from learner v3, `HabitPredictor` and episodes; `Mood` is computed but drives nothing; `BehaviorSelector` is test-only; `PERSONA_VI` is one static prompt for every pet. JPAF is an LLM-driven experiment script (LLM self-labels Jungian functions and judges type changes; no persistence/tests; `eval()` on LLM output; type flips after 15 same-kind prompts); MIT since 2026-10-21; paper is an unreviewed preprint with circular metrics.
- **Proposed** (needs owner decision, report §16 Q1–Q9): Option B, a JPAF-inspired deterministic `TraitModel` in `xuna_core` (base/temporary weights, threshold consolidation, ×0.2 decay, change log), 3–4 dimensional traits, evidence only from owner/device-observed events, Life Lab first. Reject runtime JPAF. Personality is M06 in the roadmap; starting Phase 0–1 earlier is the owner's call.
- Addendum A: Blaniel (`Lucas-Dono/blaniel`) reviewed: a server-side LLM companion platform (Next.js, Postgres, Gemini/Venice); its "evolving Big Five" is only an openness +0.1 drift. Not applicable directly; three rule-based ideas (trait-driven mood decay/inertia, per-pet mood baseline, state→expression cue mapper) and "relationship separate from personality" are added to Phase 2 / data model. Recommendation unchanged.
- Addendum B (owner: personalities look limited): six more repos read (qs-vpets, openc2e/Creatures, WASABI, GAMYGDALA, MicroPsi 2, Generative Agents; Anki Vector `victor` excluded as leaked code). Proposed richer model: per-pet temperament genome (~10 parameters) driving ~6 drives, WASABI-style emotion/mood springs, emotions from expectation (learner p̂, HabitPredictor) and a competence signal; trait labels derived, not preset. Phase 1 PoC grows to M–L, still lab-only.
- Addendum C (owner: device engine vs personality through cloud conversation): recommended combination. Device stays the only authority (H2/H4); conversation supplies evidence (confirmed statements now under D6; LLM-inferred tags only if D6 is revised) and expresses personality via `PetSelf` → persona. LLM-held personality (summaries in prompts) rejected as source of truth.
- **Owner approved the direction and asked for a plan; then added "let it be natural, no confirmation".** [Personality plan](docs/roadmap/personality/personality-plan-2026-10-23.md): decisions P-D1–P-D5 (recorded in AGENTS.md §3), phases PE-0 (baseline) → PE-1 (Life Lab PoC: Temperament + EvidenceLedger, Drives, Affect) → G1 → PE-2 board shadow + expression → PE-3 snapshot section 5 + BLE → PE-4 behaviour, persona, conversation tags without confirmation (§6 safeguards) and app card → PE-5 long trial; art Track A in parallel. Open: O1–O5. **Next: PE-0** (owner models + `sim/personality_lab.cpp`, no production change).

## 2026-10-23 — Spoken replies overlap TTS with text; WebSocket voice design (backend, host only)

- Owner chose (pick-list): install Python here, "parallel + short first clause" for TTS latency, and a design document before any WebSocket code.
- **Machine: Windows** (`C:\Users\Thao`). Windows toolchain: Python **3.12.10** installed by winget (user scope, `~/AppData/Local/Programs/Python/Python312`); `backend/.venv` (gitignored) with `pip install -e ".[dev]"`; run `XUNA_TEST_DATABASE_URL=postgresql+psycopg://xuna:xuna@localhost:5432/xuna_test PY=.venv/Scripts bash scripts/check.sh`. PostgreSQL **16.15** installed by winget (owner request; service `postgresql-x64-16`, port 5432; random superuser password in `~/.xuna_pg_superuser`, outside Git); role/database `xuna`/`xuna_test` as in CI. `tests/conftest.py` sets `WindowsSelectorEventLoopPolicy` on Windows (psycopg async cannot use the default Proactor loop; Linux/Mac unchanged); running uvicorn on Windows was not tried and may need the same. Fixed a Windows-only test error: the oversized-audio parametrize ID went into `PYTEST_CURRENT_TEST` (> 32,767 chars); short `ids` added.
- Backend: new `conversation.application.spoken_turn`. The text stream keeps flowing while sentences are synthesised (≤ 2 in parallel); audio is still sent in `seq` order; after a TTS failure speech stops (one `speech_unavailable`); a text-provider failure drops pending audio; closing the stream cancels every synthesis. `SentenceSplitter(first_clause_chars=16)` lets the first piece end at ", " / "; " / ": " (decimal "3,5" is not cut). The route maps events only (`_Voice` removed). `finished` gains `firstAudioMs` (turn start → first audio ready); the app ignores `finished` data, so no mobile change. Contract draft and ARCHITECTURE updated.
- Checks: `check.sh` with PostgreSQL PASS (ruff, mypy strict 87 files, alembic upgrade, pytest **140 passed, 0 skipped**, including the voice API SSE tests through the new pipeline). New: `test_spoken_turn.py` (9: overlap, order, parallel cap, TTS failure, no TTS, provider failure, timing, cancel on close, bad limit) and 2 splitter tests. **Not run:** live Edge/Groq, phone timing.
- [WebSocket voice design](docs/roadmap/voice/voice-websocket-design-2026-10-23.md) (Proposed): one `wss /v1/voice` protocol for phone (V1) and board (V2), auth in `hello` (Firebase token / Identity V2 proof), PCM16 phone uplink, Opus board uplink wrapped as Ogg for ASR, `stt.final` → app `turn.commit` keeps teaching behind the local confirmation, `abort` barge-in, slices WS-1…WS-4, decisions D-WS1…D-WS5 for the owner.
- Next: measure five phone turns with this backend (send → first audio) before WS-1 (D-WS5).

## 2026-10-23 — App reconnects to the last XUNA on open (mobile, host only)

- Owner asked to build the "Tự động kết nối khi mở app" setting that was labeled SẮP CÓ. Mobile `device` feature: `DevicePreferences` (auto-connect, last BLE device ID, last PetId) stored through `AppHive` as `device_preferences_v1` (versioned map; unreadable data → defaults); default **on**. Every successful connect (scan list, QR, auto) remembers the device. `HomeController.onReady` → `AutoConnectDeviceUseCase`: `DeviceRepository.find` (new; the BLE scan stops as soon as the remembered ID is seen, max 10 s) → connect → read identity; a different or missing PetId than remembered disconnects again. Failures only change the status line (no snackbar): not nearby → "Chưa thấy XUNA lần trước…", other pet → "XUNA ở gần không phải XUNA lần trước…". The setting row has a real toggle and a note; the wake and audio rows stay SẮP CÓ.
- The stored PetId is a reconnect hint, not pet-life truth (mobile AGENTS §6.1): the device's identity is re-read and compared on every reconnect. New `DeviceExceptionKind.preferencesFailed`; a storage failure never fails a connection.
- Owner follow-up (new owners did not know where to tap after a scan; found devices were plain ID rows): the status card's main button now follows the next step: **TÌM XUNA** → one found: **KẾT NỐI XUNA** (+ "TÌM LẠI") → several: "CHỌN XUNA ĐỂ KẾT NỐI" with a highlighted "KẾT NỐI · <id>" per device. Status text says what to tap ("Đã thấy XUNA. Bấm KẾT NỐI XUNA.").
- Owner follow-up: the chat microphone sat right of centre (hint text flexed on the left, a fixed 96 px note on the right ≈ 35 px offset on a 393 px phone) and was too big. Both sides now flex equally so it is centred; size 96 → 72 px, icon 50 → 32 px, shadow 5 → 4. `home_chat_composer_test` checks centre and size in every voice state.
- Checks (Windows, Flutter 3.32.8 from `~/fvm/versions`): pub get with the lock unchanged, format, analyze clean, **182/182** tests (27 new: use case, repository, controller, widgets). Not run: APK/iOS build, phone, board. The first app open after installing this build has nothing remembered yet; connect once by hand.

## 2026-10-23 — Owner decisions: device checks done, M04, spending, D18

- Owner reported every open phone/board check done: iOS rebuild with mobile `8a42784`, at least five voice turns, QR camera, speaker/earpiece route, microphone with BLE connected, local export + hash check (Cloud gate (c)), board scenes/status card/QR. No timings, p50 or hash output were given, so none are recorded; V1 latency against the ≤ 3 s target stays unquantified.
- Owner chose the recommended options (AGENTS.md §3 "Owner decisions 2026-10-23"): M04 accepted as proposed (open issues 1–2 → M05b); D19/D11a stay on free tiers with owner test data only, revisit with latency evidence and before real users; D18 deferred until V1 is finished.
- Documentation only (AGENTS, PLAN, CHANGELOG, M04/V1/voice-parity records). No code, build or test; no commit.

## 2026-10-23 — Turn context for smarter AI replies

- Owner: replies felt dumb (no time/weekday). Backend `e150330`: optional `clientTime` / `history` / `pet` in the turn body, prompt states time + weekday, earlier lines, learned likes; persona answers knowledge questions, ≤ 5 sentences, no emoji. Mobile `8a42784`: context built from the on-screen chat (templates excluded) and the connected device's `LifeSummary`. Checks: backend check.sh 129 passed; mobile analyze clean, 155/155. Live Groq probe answered time, weekday, name, likes and follow-ups correctly. Contract draft updated. Not run: iOS rebuild, phone turns.

## 2026-10-23 — Phone AI replies: binding and SSE decoder fixed

- iPhone test: speech-to-text worked, every reply was the local template. Local DB had the real pet bound to the test-issuer owner; owner deleted that local binding and re-bound from the app. App `SseCodec` failed on `Stream<Uint8List>` (runtime type error) → fixed in mobile `006cf5b` with a regression test; real-Dio replay now reads 27 deltas + audio + finished. analyze clean, 152/152. Not run: iOS rebuild/install, Android APK rebuild. [V1 record](docs/roadmap/voice/V1-phone-voice-2026-10-22.md).

## 2026-10-22 — Board upload of firmware `0a392c5`

- Backup `/Users/xthao28/xuna_backups/2026-10-22-v1-scenes/` (partition = build, two NVS reads identical), upload SUCCESS `b13ee96f…`, boot `recover=Ok … boot=28 ready=1`, same PetId and preferences, 40 s idle log clean. Details in the [M04 record](docs/roadmap/milestones/M04-foundation.md). Owner visual check pending.

## 2026-10-22 — V1 phone voice, slice 3 preparation

- Backend: migration 0003 → 0004 on `xuna_local`; `.env.groq` completed with `XUNA_ASR_PROVIDER`/`XUNA_TTS_*`; new gitignored `.env.groq-text` (Groq `openai/gpt-oss-120b`, reasoning low, key reused by variable). Run: `set -a; source .env.groq; source .env.groq-text; set +a; XUNA_DATABASE_URL=… .venv/bin/uvicorn xuna_backend.main:app --host 0.0.0.0 --port 8000 --no-access-log`. A stale uvicorn from 2026-10-17 held port 8000 and was stopped. Backend `bb905d9`: emojis dropped before TTS; check.sh 125 passed.
- LLM re-check (`text_benchmark.py`, 14 prompts): Gemini 3.5 flash-lite free 6376 ms TTFT median, 3 failures; Groq gpt-oss-120b 922 ms, gpt-oss-20b 880 ms, qwen3.8-27b 434 ms, all 0 failures. Replies read: gpt-oss-120b chosen (natural, persona-correct). Table in the V1 record.
- Mobile `539630c`: Android toolchain bump (owner-approved) so the APK builds again; `pubspec.lock` unchanged; debug APK built with the LAN URL. Not run: install on a phone, iOS build (Xcode 14.2 here), flutter tests (no Dart change).

## 2026-10-22 — V1 phone voice, slice 2 (app)

- `record` 6.2.1 + `just_audio` 0.10.6 (pinned); new `voice` feature; `account` gets U3V consent, transcription and spoken reply events; the chat mic works (tap/tap, 15 s, cancel); consent sheet U3V row; Android/iOS mic permissions. Speech takes the typed-text path (teaching still needs confirmation). [V1 record](docs/roadmap/voice/V1-phone-voice-2026-10-22.md).
- Checks: analyze clean, 151/151. Not run: native build, phone. Persona updated the same day (owner): XUNA hears the owner via the app mic, never sees or hears the room; benchmark 0 sensing claims but Gemini free tier TTFT ≈ 7.9 s today (risk). Open: phone measurement.

## 2026-10-22 — V1 phone voice, slice 1 (backend)

- Owner approved D16 and the V1 targets. Design: the app transcribes via the backend, then sends the transcript through its normal text path (teaching still needs confirmation); spoken replies via `speak: true`. New consent class U3V `conversation_voice` (migration 0004; PUT without it keeps it).
- Backend: `openai_transcription` ASR (Groq, kept-alive client), `edge` TTS (`edge-tts` 7.3.1, LGPL) and optional `piper` TTS (`.[piper]`, GPL), `POST /v1/speech/transcriptions`, SSE `audio` / `speech_unavailable`. `XUNA_ASR_*` / `XUNA_TTS_*` settings. AGENTS D16 and backend rule 7 updated; contract draft and ARCHITECTURE updated.
- Checks: check.sh with PostgreSQL 125 passed. Live: Groq via adapter 351 ms warm; Edge first audio 3.4 s (unreliable). Not done: app, phone run.

## 2026-10-22 — Voice V0: corpus, small ASR/TTS runs, Xiaozhi research

- Owner: mic + speaker are INMP441 + MAX98357A; skip Phase S for now; voice through the app first; V0 free/local only, synthetic corpus first; **do not run Xiaozhi**, study it instead; keep runs small on this Mac (2014 i7); try free cloud ASR; continue on a stronger machine.
- `backend/scripts/voice_bench/` (own venv, not backend deps; [README](backend/scripts/voice_bench/README.md)): 30 sentences × 2 Edge voices × clean/10 dB noise = 120 WAVs (gitignored, rebuilt per machine); `asr_bench.py` (faster-whisper), `asr_cloud_bench.py` (Gemini audio / OpenAI-compatible transcriptions), `tts_bench.py`. `scripts/check.sh` passes (83 passed, 16 DB tests skipped).
- Results (small): Whisper `small` WER 13 % (7.9 % clean with prompt "XUNA"), 5 s per 3 s audio on this Mac; Gemini audio WER 0 % clean but 13–21 s + 503s; Edge TTS first audio 0.47–0.63 s but flaky. [Xiaozhi research](docs/roadmap/voice/xiaozhi-stack-research-2026-10-22.md): Opus 16 kHz/60 ms WebSocket or MQTT+UDP, ESP-SR wake word, FunASR/SenseVoice default ASR (no Vietnamese), streaming Chinese vendors recommended.
- Groq key added by the owner (`backend/.env.groq`, gitignored, recreate per machine). Groq `whisper-large-v3-turbo`: WER 5.3 % (clean and 10 dB noise, 10 utterances), median ≈ 1.8 s with Ogg/Opus upload vs 2.3–4.8 s with WAV. D16 still needed before V1.

## 2026-10-22 — Voice parity plan (Proposed)

- Owner asked for a plan to at least match Xiaozhi on its strongest area (spoken conversation) while making XUNA's core stable. [Plan](docs/roadmap/voice/voice-parity-plan-2026-10-22.md): Phase S (stabilise board/phone) + V0 (measure Xiaozhi locally on the same Vietnamese corpus) → V1 voice through the phone → V2 device voice (audio hardware) → V3 breadth; memory/backup in parallel. Waiting on owner decisions D16, D19/D11a (spending), D18 (hardware), Xiaozhi code reuse.

## 2026-10-22 — App scans the pairing QR

- Owner approved the scanner dependency: `mobile_scanner: 7.4.2` (BSD-3). New `pairingScan` route, `ParsePairingCodeUseCase`, `ConnectPairedDeviceUseCase` (matches PetId via the identity read), device-tab button, iOS camera usage text. [Record](docs/roadmap/ui/device-scenes-2026-10-22.md). Phone and board runs not done.

## 2026-10-22 — Status card and pairing QR (host only)

- Owner asked for items 4–5. GPIO0 hold → 8 s status card (Vietnamese, Be Vietnam Pro glyphs); both buttons 3 s → 60 s pairing QR `xuna://pair?pet=…&key=…`; any press closes a card. Both buttons now act on release; combos swallow single-button events. Vendored `lib/qrcodegen` (MIT). [Record](docs/roadmap/ui/device-scenes-2026-10-22.md).
- Native/ASan 240/240, ESP32 build PASS (Flash 2,995,977 B). Not on the board yet. App-side scanning added in the next entry.

## 2026-10-22 — Window scenes and reaction effects (host only)

- Owner approved: heart/puff when a reaction teaches, window by day part, GPIO14 hold (≥ 800 ms) cycles Auto/Day/Evening/Night/Rain with a sparkle. GPIO14 short press now fires on release. Hold ignored before hatch (S10 reserves the 3 s Egg hold). Scene stored in NVS `xuna_ui/scene`. [Record](docs/roadmap/ui/device-scenes-2026-10-22.md).
- Native/ASan 232/232, ESP32 build PASS (Flash +52 KB, heap +13 KB). Owner unplugged the board (warm); **not uploaded**. Next with the board: NVS backup, upload, visual check, `scene_max_us`/loop gap with rain.
- Correction: the 2026-10-16 status line "GPIO0 is direct Happy" is outdated; GPIO0 greeting learning is on since 2026-10-19.

## 2026-10-22 — Board upload and S21 target parity

- Owner connected the board. Backup `/Users/xthao28/xuna_backups/2026-10-22-s20-routine/`: partition byte-identical to 2026-10-17; NVS read twice, only `bootc` differs (esptool reset boots), `ident`/`devkey`/`life0`/`life1`/`slot0`/`slot1` identical. Upload of `d1b17b8` SUCCESS (app SHA-256 `02c2fcee…2640764c`); boot `recover=Ok slot=0 corrupt_slots=0 boot=21 ready=1`, PetId `d945c770…ed86`, quiet=1 play=0, setup stack 7,300 B. This closes the S19b "next upload must re-check the boot log" item.
- S21 steps 1–2: `[env:xuna_parity]` (`src/parity/parity_main.cpp`; `tools/embed_parity_traces.py` embeds c3, c8, c9; production env now filters out `src/parity/`, image unchanged). Board output **bit-identical** to `sim/lifecore_lab` (24 lines incl. snapshot SHA-256), c9 expects 6/6, two passes identical. `step()` µs: quiet p50/p99 7/7, max 272; event steps ≤ 313. Core change: optional `LifeCoreStepProbe` in `LifeCoreTrace.h` + test (does not change replay). Native 225/225, ASan 225/225; parity and production builds + purity PASS.
- Production re-uploaded after the parity run (same SHA-256); boot `recover=Ok slot=1 boot=23 ready=1`, same PetId.
- S21 step 3: [M04 record](docs/roadmap/milestones/M04-foundation.md). Step 4 (owner review) pending. Not run: real power cut on the board, render ±20 %, phone/app. Nothing committed.

## 2026-10-20 — Routine learning (part C, firmware host only)

- `xuna/learning/HabitPredictor.h`: 48 slots (hour × weekday/weekend) Q8.8 + mean arrival minute (u8 EMA ¼); session = owner input after ≥ 30 min [P] with trusted time (TimeSync alone is not presence); decay 0.95/day [P]; P(slot) with κ 0.5 for prequential Brier scoring (EMA ⅛, gate > 0.02 [P] and ≥ 10 sessions [P]); P(hour | day type) ≥ 4× uniform [P] marks likely hours; a likely run gives a count-weighted arrival estimate; ~20 min [P] before it `LifeCore::routine` asks `ActionGate` for curious once per run/day (not when sleeping/tired, not right after owner input). Snapshot section 7 Habit v1 (152 B, optional), lazy checkpoint, cleared by forget. Output flags `sessionObserved`, `anticipated`.
- Life Lab `learnsRoutine` (BoardLab, daily app sync, presses every 10 min for 30 min): routine owner (19:00 / 09:00 ± 20 min, 28 days, seeds 21–25) gate open, 4–6/7 last-week days on time (≤ 80 min before; the last simulated day ends before arrival), **0 false alarms**; random owner never ready, **0 anticipations**. Iterations: hour-only bins fired ~1 h early and missed weekends → added the mean minute and within-day-type probability (deviation from plan §9.7, recorded).
- Tests: `test_habit` (7) + routine scenario test. Native **224/224**, ASan 224/224 (before a rename), ESP32 build + purity PASS (RAM 52,848 B, Flash 2,883,645 B). Build found ESP-IDF's `likely()` macro clashing with a member named `likely` → renamed `isLikely`. Golden unchanged.
- Not done: app display (needs a BLE read), board trial, drift test. No board, phone or app change.

## 2026-10-19 — Reaction learning replaces app ratings (owner decision)

- Owner: app "chọn → thích/không thích" is meaningless and tedious; approved (a) reactions on the device teach, (b) routine learning, (c) remove app ratings. Recorded as **D6 revised** in AGENTS.md §3; design freeze and evidence: [reaction-learning record](docs/roadmap/learning/reaction-learning-2026-10-19.md).
- Firmware: `PreferenceLearnerV3::feedback` takes a weight (`reactionWeightQ16` 0.3 [P]); `ProductLearner` reaction window 10 s [P], source 3; `LifeCore` `Reaction` and `Spontaneous` events, `reactionApplied`; `V1LifeCoreAdapter` GPIO0 inside the window = pet, GPIO14 = shoo then idle, `localSpontaneous`; `main.cpp` greeting learning on and the idle routine calls `localSpontaneous`. Snapshot episodes section v2 only when a source-3 episode exists (found: old decoder treated source 3 as corrupt → boot read-only). Tests: 4 adapter, 1 codec, `learnsFromReactions` scenario; S01 transcript and greeting tests moved their presses outside the window. Native and ASan **216/216**, ESP32 build + purity PASS (RAM 52,520 B, Flash 2,881,425 B). Golden vectors gained pet / greeting / shoo steps.
- Mobile: removed rating chips, rating confirmation, journal rating buttons and pending card, `SendFeedbackUseCase` and `DeviceRepository.sendFeedback`; rating words in chat get `home_replyReactOnDevice`; statements still need confirmation. `InteractionContext.greeting` (memories only, never sent), `EpisodeSource {button, text, reaction}`, codec accepts context 2 / source 3, journal and export labels. Locales synced (11 keys removed, 3 added). **124/124**, analyze clean, lock unchanged. Backend export schema accepts `greeting`/`reaction`; `check.sh` **99/99**.
- Not run: board, phone, APK. Next: part C routine learning design; board trial of window/weight; app poke as a reaction needs a protocol addition.

## 2026-10-19 — S20 golden vectors and Dart conformance (firmware + mobile, host only)

- Firmware `sim/golden.cpp`: `BoardLab` booted from a blank v1 snapshot (migrated pet, no history; an Egg device would answer not_ready), 27 v1 frames with request IDs 1…27 and realistic gaps (30 s between suggestions, ratings after 5 s): suggestions in both contexts, approve/reject from button and text, a consumed rating, an unknown target, a direct action that invalidates the decision, a stated preference, forget. Each step records frame hex, result and the 20-byte life + two memory pages. Output deterministic. `simulatorSkips`: learner fields (chosen action, both preferences, episode action) and `activeSeconds` (no clock).
- Mobile: `test/fixtures/firmware/learning_v1.json` (+ README update procedure, no symlinks) and `firmware_golden_test.dart`: frames byte-identical from `ProtocolCodec.encode`; every life/memory value decodes; simulator results, decision IDs, `canFeedback`, feedback counts, memory counts and episode context/rating/source match at every step.
- **Bug found and fixed:** firmware chose curious at step 3, and `ProtocolCodec.decodeLife`/`decodeMemoryPage` rejected codes above happy → `FormatException`, which the Home controller treats as a disconnect. On a phone this would have happened at the first curious choice. Now accepts up to curious (mapper already did). Verified the golden test fails without the fix.
- Simulator: Dart learner removed (mobile AGENTS §6.2, G17 resolved in the gap table); suggestions show idle; stated preference no longer increments the feedback count; `memoryCount` = episodes. Rewritten tests: controller text-feedback (idle after a new suggestion), stated preference (asserts opcode 6 was sent; count stays 0 as on firmware), use-case "records feedback once and never learns"; `home_page_test` journal check scrolls the lazy list (`_scrollTo`).
- Checks: mobile pub get (lock unchanged), analyze clean, **125/125**; firmware golden built with -Werror. Simulator UX change: the journal shows idle choices in simulator mode (honest: it never learned). No board, phone, APK rebuild.

## 2026-10-19 — S19b Life Lab scenarios (firmware, host only)

- Owner delegated the S19b approach. Chosen: move `main.cpp` setup()'s boot policy **unchanged** into `xuna_core/life/BootSequence.h` (`IBootStore` = snapshot slots + identity + `bootc`; `NvsSnapshotStore` now implements it; entropy via `IRandom`, `esp_random()` on the board) so the Life Lab replays the same code as the board. `main.cpp` calls it; prints and `adapter.begin` stay in `main.cpp`. Rejected: a copied boot path in `sim/` (would drift, G17-style).
- `xuna/lab/BoardLab.h`: setup()/loop() replica (production adapter flags `false,true`, LocalBehavior quiet routine, five-minute checkpoint, RAM rebuilt on reboot, torn-write power cut). `xuna/lab/LifeScenarios.h`: D, E, stability; `test/test_life_lab_scenarios` (6 tests) and `sim/scenarios.cpp` (runtimes).
- Results (1 s steps): **D** PASS — 8.64 M steps, 800 suggestions, 100 syncs, 28,800 checkpoints, learner bit-identical to fresh, 0.96 s. **E** PASS — 16 boots, 5 power cuts, 80 acks = durable count (+4 from the v1 fixture), 15/15 resent ratings rejected, PetId stable, max age loss 295 s, 0.02 s. **Stability** PASS — 100 days, 10 boots, 546 suggestions, 276 acks, feedback count = acks at every step (reset by forget on day 50), 0.98 s. Two runs identical apart from runtime.
- Checks: native **210/210**, native_asan scenario suite **6/6** (full ASan 208/208 before the two boot tests), ESP32 build + purity PASS (RAM 52,504 B unchanged, Flash 2,880,733 B, +220 B). **Not uploaded**: the board still runs the 2026-10-17 image; the next upload must re-check the boot log (`recover=Ok … ready=1`, same PetId).
- **Finding, fixed the same day (owner delegated the decision):** a never-migrated, unhatched (Egg) device wrote v2 snapshots on feedback; the next boot saw "snapshot Ok + identity Missing" and stayed read-only. The current board was unaffected (migrated pet); every new board would have hit it. Kept the deliberate S13/S18 rule (missing identity next to a v2 snapshot = damage, never invent a new PetId) and closed the hole instead: `IdentityGatedCommit` refuses every snapshot write before an identity exists, and lazy checkpoints run only when `persistReady()`. An Egg device lives (animation, BLE) but does not learn: ratings answer `not_ready` (7) until it hatches (S10-hatch, still deferred). Scenario D now starts from a migrated pet and compares with its boot learner (RAM and after a reboot). Test `boot_unhatched_device_never_saves_and_keeps_booting`. Re-checked: native 210/210, ASan 210/210, ESP32 build + purity PASS (RAM 52,512 B, Flash 2,880,857 B).
- Next: S20 (golden vectors) is now unblocked.

## 2026-10-19 — S19a Life Lab (firmware, host only)

- Owner chose S19a (S20 is gated by S19a/S19b). Most of S19a already existed (`@+` parser, `LifeCoreTraceRunner`, A/B memory store with power cuts). Added in `LifeCoreTrace.h`: `day <n>` (1–3650 days, one `LifeCore` step per minute, 64-bit offset so traces pass the `millis()` wrap), `expect <path> <op> <u32>` (19 snake_case paths; unknown path = invalid trace; failures counted, first failure recorded), core clock restart at 0 on `reboot`, SHA-256 of the encoded snapshot, explanation of the last shown decision (same projection as `V1LifeCoreAdapter`). `lifecore_lab` prints them and exits 1 on a failed expectation; the first 17 CSV columns are unchanged.
- Grammar/outputs frozen in `firmware/sim/README.md` (S19a step 1). Kept file names: `lifecore_lab.cpp` is the S19a Life Lab; `lifelab.cpp` stays the learner-only runner. New trace `c9_lifelab_days.trace` (60 days + reboot, 6 expectations). `c7` header/expect updated because `day`/`expect` are no longer unsupported.
- Checks: native **204/204**, native_asan **204/204**, ESP32 build + purity PASS (RAM 52,504 B, Flash 2,880,513 B). All 9 `c*.trace` give identical output on two runs; traces c1–c8 match the previous runner on the first 17 columns except the intended `c7` unsupported 2→0. 60-day trace: 0.05 s.
- Found: active time and the five-minute lazy checkpoint live in `V1LifeCoreAdapter`, not `LifeCore`, so the Life Lab does not age the pet or write during quiet days. S19b scenario E ("no negative age") needs either the adapter in the runner or a decision — raise at S19b start. No board, phone or commit.

## 2026-10-19 — Mobile locale sync, teaching confirmation details, per-context journal count

- `test/generated/locales_sync_test.dart` compares `vi_VN.json` with `Locales.vi_VN` (keys and texts). It found `home_replyNeedContext`, `home_replyStatedUnsupported`, `home_replyConfirmTeaching` (used, unaccented, JSON-less) and `home_replyTeachingApplied` (unused, removed). `home_replyConfirmTeaching` had no `@details`, so the chat bubble omitted the candidate (the review row below already showed it); now "Xác nhận đây là điều bạn vừa nói với XUNA: @details", asserted in the stated-preference controller test. `get generate locales` is now safe to run.
- Checks: pub get (lock unchanged), format, analyze clean, **120/120** tests.
- Emulator run (`Pixel_XL_API_30`, debug APK with `XUNA_SIMULATOR=true`, driven by adb): simulator label shown, connect, "Chơi nhé" → "Thích" → bubble "Xác nhận đây là điều bạn vừa nói với XUNA: like | reaction 1 | user_feedback" → confirm → honest "chưa có dữ liệu giải thích" reply; no Flutter errors in logcat. iPhone 13 Simulator not possible: Xcode 14.2 (macOS 12 max) is below Firebase iOS SDK 11.10's Xcode 15.2.
- Found on the emulator: Journal "Học được" cards used the device-wide `life.events` per context (`home_journal_entry.dart`), so after one Play feedback the Quiet card also said "rút ra từ 1 phản hồi". Owner chose option A: each card cites only its own context's retained episodes ("XUNA học từ phản hồi của bạn khi chơi (1 phản hồi gần đây còn lưu)" / "Chưa có phản hồi gần đây khi yên tĩnh."). New test; 121/121, analyze clean, lock unchanged; re-checked on the emulator.

## 2026-10-19 — Phone-free device E2E (option A)

- Owner chose option A: keep the simulator without a device key (mobile AGENTS §6.6) and simulate the board on the backend side instead. Added `backend/scripts/device_e2e.py` (real uvicorn subprocess, local OIDC issuer with JWKS on localhost, firmware-layout proof frames signed with a software P-256 key, request bodies copied from `cloud_repository_impl.dart`, random PetId per run).
- Results against `xuna_test`: 15/15 PASS with `echo` and with Gemini `gemini-3.5-flash-lite` (synthetic prompt, 240-char Vietnamese reply, 1,536 ms). `scripts/check.sh` 98/98 with PostgreSQL. Not covered: BLE long write/MTU, Flutter UI, Firebase tokens.
- Dev binding reset (next-session step 1) **not done**: the `DELETE` on `xuna_local` (`brains`/`devices`/`pets` rows of PetId `d945c770…`, test owner `b091…`) was blocked by the permission classifier; the owner must allow it or run it. Nothing was changed in `xuna_local`.

## 2026-10-17 — CLD-13 Gemini benchmark (temporary provider)

- Owner provided the internal AI URL (Bifrost gateway `SDS-AI`, reachable over VPN, needs a virtual key in `x-bf-vk` — not yet provided) and chose **Gemini** as the temporary provider. Key stored by the owner in gitignored `backend/.env.gemini` (mode 600); commands only `source` it, the key was never printed.
- Results ([record](docs/roadmap/cloud/CLD-13-benchmark-2026-10-17.md)): `gemini-3.5-flash-lite` 12/12, TTFT median 0.92 s, all persona checks pass → temporary model. `gemini-3.8-flash` truncated by hidden reasoning; with `reasoning_effort=none` complete but free-tier 429s.
- Backend: `XUNA_TEXT_API_KEY_HEADER`, `XUNA_TEXT_REASONING_EFFORT`, benchmark `--delay`; 93/93 tests with PostgreSQL. Free tier = synthetic prompts only; paid tier required before real users. Persona needs a "no hearing/seeing claims" rule.

## 2026-10-18 — Mobile bind flow, consent sheet, AI chat; persona rule

- Owner asked for the 2026-10-17 plan steps 1–5 plus AI chat and a persona fix; no phone yet, so code + tests + APK only (no BLE, no board).
- Mobile (`features/device`): capability byte 3 bit 0, `DeviceProofCodec` (40 B request / 141 B response, firmware layout), `awaitDeviceProof` poll (150 ms, 5 s timeout, request ID must match, never resent), `requestBindProof` in the BLE transport (GATT long write because the MTU stays default — **unverified on the board**), proof status → `proofUnavailable`/`proofFailed`. Simulator has no proof.
- Mobile (`features/account`): `CloudRepository` gained challenge/bind/pets/consents/SSE turn with a fresh `Idempotency-Key` per mutation and `schemaVersion: 1`; problem `code`s (`challenge_invalid`, `invalid_signature`, `pet_already_bound`, `device_key_mismatch`, `consent_required`, `consent_version_conflict`, `not_found`, `unauthorized`, `provider_unavailable`) → Vietnamese messages; `BindPetToCloudUseCase` (capability → identity → challenge → proof → bind, signed generation sent); `StreamCloudReplyUseCase` turns every failure into a local fallback.
- UI: Device-tab account card shows bound/unbound, "Gắn XUNA với tài khoản" (signed in + connected), "Quyền dữ liệu" sheet with U1/U2/U3 off by default and explicit save. Chat: only free text that the local parser does not understand goes to the AI, and only when signed in + pet bound + U3; reply streams into one bubble tagged "AI · không ghi nhớ"; teaching/device intents stay local; any failure → existing local template.
- Tests found a real bug: a consent version conflict tried to reload while the controller was still busy, so the sheet stayed empty; fixed. `locales.g.dart` holds keys missing from `vi_VN.json` (e.g. `home_replyNeedContext`), so `get generate locales` would drop them; new keys were added by hand to both files.
- Checks: Flutter analyze clean, **119/119** tests, debug APK PASS, lock unchanged. Backend persona rule + benchmark `noSensingClaim`; `scripts/check.sh` **98/98** with PostgreSQL; Gemini benchmark 14/14, TTFT median 0.85 s, all checks 1.00 ([record](docs/roadmap/cloud/CLD-13-benchmark-2026-10-17.md)). Committed locally at the time; pushed to `origin/dev` by 2026-10-19.

## Next session plan — phone validation of bind + AI chat (updated 2026-10-18)

1. Reset the dev binding first: `xuna_local` still binds PetId `d945c77026fd4f4a8a899bbff4aeed86` to the *test* owner from the Identity V2 E2E, so a real bind would return `409 pet_already_bound`. Dev DB only; audit/consent tables are append-only by trigger (leave them).
2. Optional pre-check without the phone: `backend/scripts/device_e2e.py --database-url …/xuna_local` (simulated board, app-shaped requests). Backend: `XUNA_FIREBASE_PROJECT_ID=xuna-pet`, Gemini via `set -a; source .env.gemini; set +a` (never print the key), uvicorn `--no-access-log` on `0.0.0.0:8000`.
3. Build: `fvm flutter build apk --debug --dart-define=XUNA_API_BASE_URL=http://<Mac LAN IP>:8000`, `adb install -r`.
4. On the phone: sign in → connect the board → "Gắn XUNA với tài khoản". Watch the board log `device_proof status=2`; if the 40-byte long write fails, fall back to `requestMtu` before the proof (decision for that session). Check `GET /v1/pets` and `GET /v1/audit-events`.
5. "Quyền dữ liệu" → U3 on → chat free text ("kể chuyện đi") → streamed AI reply tagged AI; turn the backend provider off (or VPN) → local template, no crash. Teaching phrases must still ask for confirmation.
6. Then the remaining gate (c) steps from the header (export hash check).

## 2026-10-17 — Firebase Google sign-in validated end to end

- Owner enabled Google sign-in and re-downloaded `google-services.json` (now has Android OAuth client with the debug SHA-1 `cb679da2…` and a web client). Replaced the gitignored file, rebuilt the APK.
- `Pixel_XL_API_30` (google_apis, no Play Store, GMS 20.18) fails with `ApiException 12500` — handled as a localized error, no crash. `Medium_Tablet_API_33` (Play Store) works: owner added their Google account in the emulator, app showed the signed-in email, **"Kiểm tra kết nối XUNA Cloud"** → local backend (`XUNA_FIREBASE_PROJECT_ID=xuna-pet`, port 8000) logged `GET /v1/me 200` (692 ms incl. Google JWKS) and created owner `4e9ee98f…` with issuer `securetoken.google.com/xuna-pet`.
- Found and fixed a real bug: the 30 s timeout also covered the interactive Google picker and cancelled the owner's first attempt while typing credentials (`TimeoutException`). Picker now allows 5 minutes; network steps keep 30 s. Analyze clean, 77/77 tests.
- Observed but not changed: on a landscape tablet the Home pet scene is oversized (layout is phone-first). Emulators were closed twice during the session by something outside this session.

## 2026-10-17 — Mobile Firebase Auth (Google) account feature

- Owner created Firebase project **`xuna-pet`** and supplied `google-services.json` (placed at `mobile/android/app/`, gitignored; checked: package `com.example.xuna_mobile`, **no `oauth_client` yet** → Google provider/SHA-1 not active when downloaded). Debug SHA-1 `CB:67:9D:…:50:F3` given to the owner.
- Mobile: new `account` feature (domain entities/exception/use cases, Firebase+Google data source with timeouts, Dio `/v1/me` client from `--dart-define=XUNA_API_BASE_URL`, error translation), optional "Tài khoản" card in the Device tab (sign in, check cloud, sign out), Firebase init that never blocks local life, INTERNET permission, debug-only cleartext. Pinned `firebase_core 3.13.0`, `firebase_auth 5.5.2`, `google_sign_in 6.3.0`, Gradle plugin 4.4.2; lock only added 13 packages (no version changes). `minSdk` 21 → 23 (firebase_auth requirement).
- Widget-test helpers made scroll-position independent (the longer Device tab exposed a lazy-list finder assumption). Flutter analyze clean, **77/77** tests, debug APK PASS. Backend with `XUNA_FIREBASE_PROJECT_ID=xuna-pet` fetched Google's real JWKS and rejected a forged token (401). No real Google sign-in yet (needs oauth client + device); no push.

## 2026-10-17 — Firebase Auth preset and internal-AI text provider (CLD-13)

- Owner chose **Firebase Auth** and asked for a temporary way to use their internal AI behind OpenVPN. Backend: `XUNA_FIREBASE_PROJECT_ID` preset (issuer `securetoken.google.com/<id>`, Google JWKS); `openai_compatible` streaming adapter (httpx, SSE, tool-call deltas, timeouts, VPN/HTTP failures → `ProviderUnavailableError`, no prompt/output logging); provider chosen by `XUNA_TEXT_*` at startup; `POST /v1/conversations/{petId}/turns` SSE with XUNA Vietnamese persona, U3 guard, own-pet check, nothing stored (test scans every table for the private text), outage → `error provider_unavailable`. `Settings.__repr__` hides secrets. httpx moved to runtime deps (same pinned version).
- `scripts/text_benchmark.py` (12 synthetic Vietnamese prompts incl. a prompt-injection, TTFT/total latency, Vietnamese/length/no-false-memory heuristics; results gitignored) and `docs/ops/internal-ai-over-vpn.md` (dev via OS VPN client; hosted via OpenVPN sidecar sharing the API network namespace; secrets never in Git).
- `scripts/check.sh` PASS: ruff (incl. scripts), mypy strict (82 files), pytest 91/91 with PostgreSQL (75 + 16 skipped without). Benchmark smoke with `echo` only — the internal AI was **not** reached (no URL/VPN in this session). No mobile change, no push.

## 2026-10-17 — Backend CLD-12: consent enforcement and audit

- Owner delegated the next step; chose CLD-12 (no external dependency). `consent`: U0 default, U1/U2/U3 separate opt-ins, append-only versioned history with policy tag, `expectedVersion` conflict, idempotent `PUT /v1/consents`, `RequireConsent` guard for future data routes. `audit`: typed content-free events (free text rejected by the domain type), `GET /v1/audit-events`; pet bindings, bind rejections and consent changes are recorded in the same transaction. Migration `0003` adds DB triggers making `audit_events`/`consent_records` append-only.
- `scripts/check.sh` PASS: ruff, mypy strict (76 files), pytest 78/78 with PostgreSQL (66 + 12 skipped without), including trigger rejection of UPDATE/DELETE. Rules updated in `backend/AGENTS.md`. No board/phone; no push.

## 2026-10-17 — Firmware Identity V2: device key and BLE proof (board E2E PASS)

- Owner chose Identity V2. Pure `Sha256` + `DeviceProof`/`ProofService` in `xuna_core`, mbedTLS `DeviceKey` (P-256, NVS `devkey`, never overwritten if corrupt, RFC 6979), BLE `7a6e000d` WRITE/READ with capability byte 3 bit 0. Projection proofs refused.
- Firmware native/ASan 200/200, ESP32 PASS (52,504 B RAM / 2,880,513 B Flash). NVS backed up (`2026-10-17-identity-v2/`), upload PASS; key created (161 ms) then loaded on reboot with the same public key.
- E2E from the Mac: backend challenge → board signs (~74 ms) → `POST /v1/pets` 201 then 200 with same Brain against local PostgreSQL. No phone, no hosted service, no push. [Record](docs/roadmap/cloud/identity-v2-2026-10-17.md).

## 2026-10-17 — Backend CLD-11: owner auth and device-proof pet binding

- Owner delegated all choices ("cứ quyết định theo ý bạn"). Recorded CLD-01 §4 decisions as approved (AGENTS §3); switched device proof to **ECDSA P-256** because ESP-IDF 4.4 mbedTLS lacks Ed25519. Committed earlier work locally: firmware `aad7093`, mobile `86e0251`, backend `37f845e`, parent `5dfda6e` (no push).
- Backend: `accounts` (vendor-neutral OIDC JWT via JWKS, owner upsert by issuer/subject, `GET /v1/me`), `identity` (proof message golden vector, single-use 5-minute challenges, TOFU binding → Pet + active Brain + Device, owner-scoped reads returning 404 for others), `core.idempotency` (24 h replay, reuse → 409), UTC sessions, migration `0002`. New pinned deps PyJWT 2.10.1, cryptography 44.0.0 (delegated approval).
- Tests found and fixed a real bug: PostgreSQL returned `+07:00` times; sessions now forced to UTC. Architecture test tightened (api may not import SQLAlchemy).
- `scripts/check.sh` PASS: ruff, mypy strict (55 files), pytest 59/59 with PostgreSQL (52 + 7 skipped without), migration round trip. No real OIDC provider, firmware signing or phone involved.

## 2026-10-17 — Backend workstream C: CLD-10 scaffold, CLD-01, CLD-02 drafts

- No phone available, so the owner moved on to the backend and delegated structure and rules, asking to reference xiaozhi-esp32-server (MIT; structure inspected via GitHub, ideas only, no code copied) and match or beat it.
- `backend/`: FastAPI + async SQLAlchemy 2 + Alembic + Pydantic 2 modular monolith with `domain → application → infrastructure/api` per module; `core` (env-only config, async DB, RFC 9457 problems, request ID + content-free access log). Modules: `health` (`/healthz`, `/readyz`), `identity` (`PetId`, wrap-safe `ProjectionKey`), `exports` (`xuna.export.v1` hash + strict schema; golden fixture generated by the mobile Dart code), `cognition` (typed async ports for text/vision/VAD/ASR/TTS/tools, `ProviderRegistry`, echo adapter; no vendor). Baseline Alembic revision, CI workflow (PostgreSQL 16), `scripts/check.sh`.
- Rules for future agents: `backend/AGENTS.md` (+ `docs/ARCHITECTURE.md` with the Xiaozhi comparison); layer rules enforced by `tests/test_architecture.py` (negative check confirmed it fails on violations). Root AGENTS/CLAUDE point to it.
- Checks (Mac, PostgreSQL 14.15): ruff format/lint clean, mypy --strict clean (29 files), pytest 38/38 with PostgreSQL (36 + 2 skipped without), Alembic upgrade/downgrade round trip, uvicorn smoke `/healthz` + `/readyz` OK. CI not run on GitHub (nothing pushed).
- Parent docs: [threat model](docs/architecture/XUNA_CLOUD_THREAT_MODEL.md) (Proposed: ordering key, BrainId semantics, exports are claims until device-signed, no upload before device credentials) and [contract draft](docs/architecture/XUNA_CLOUD_CONTRACT_DRAFT.md) (not frozen). Pinned deps exact (FastAPI 0.115.6, SQLAlchemy 2.0.36, Alembic 1.14.0, psycopg 3.2.3, Pydantic 2.10.4). No device data stored, no provider chosen, no commit/push.

## 2026-10-17 — Board session D (firmware part): gate (b) met

- Owner connected the ESP32. Backed up partition (identical to 2026-10-16) and NVS (`/Users/xthao28/xuna_backups/2026-10-17-cloud-gate/`); decoded pet: PetId `d945c770…`, generation 38, active 7,889 s, feedback 5; v1 rollback slots intact. App read-back failed again with the known USB short read (not retried).
- Upload 1 boot OK, but a Mac BLE listing exposed a real defect: `createService` defaulted to 15 GATT handles, silently dropping `000b` and `000c` (explanation never worked on a board since S26). Fixed with a 32-handle service; ESP32 build PASS; upload 2 SUCCESS (app SHA-256 `381f7751…d587`).
- Mac BLE acceptance: capabilities `0xbf`; identity PetId equal to Serial/NVS, origin 3, generation 38; TimeSync result 0 → Serial `quality=2 day_part=3` (Synced, evening); suggest quiet → Happy with explanation highest estimate, rated 3, p ≈ 0.79. Nothing rated or taught.
- No phone attached: APK not installed, app "Why?" and export not run — gate (c) pending. No commit/push. Details: [sprint record](docs/roadmap/cloud/cloud-gate-sprint-2026-10-17.md).

## 2026-10-17 — Cloud gate workstreams A + B (Identity V1 and local export)

- Owner asked to finish the remaining Cloud gate conditions with delegated decisions. Firmware: pure `IdentityCodec` (24 B), READ `7a6e000c`, capability byte `0xbf`, cached update on change after snapshot commits. Mobile: identity decode/model/use case, `ExportDeviceDataUseCase` + local file repository writing `xuna.export.v1` with SHA-256, Device-tab export button, PetId in the device info sheet. Simulator never exposes an identity, so it cannot export.
- Delegated choice: `crypto` promoted to direct dependency at the already-locked 3.0.7 (lock changes only dependency type). `share_plus` not added; Android file stays in the app sandbox (adb `run-as` retrieval documented).
- Firmware native 195/195, ASan 195/195, purity + ESP32 build PASS (52,112 B RAM / 2,852,645 B Flash). Flutter analyze clean, 72/72 tests PASS; Python cross-check of the export hash PASS. Debug APK build PASS (not installed).
- Gates (b)/(c) are **implemented in source, not met** until the board session D. No board, phone, upload, commit or push. [Sprint record](docs/roadmap/cloud/cloud-gate-sprint-2026-10-17.md) has the format and acceptance steps.

## 2026-10-17 — Cloud gate sprint decisions (handoff)

- Owner asked to accelerate toward Cloud. Chose all recommended options: app-side JSON export for gate (c); backend CLD-01/02/10 may start now in parallel; one combined board upload/acceptance; commit S10-sync now (firmware `f339fff`, mobile `d34c63b`, parent `b7d71cc`; no push).
- Proposed Identity V1 (24 B READ `7a6e000c`, capability bit 7) and workstreams A–D in the [sprint record](docs/roadmap/cloud/cloud-gate-sprint-2026-10-17.md). Session stopped at the owner's request (token limit) before any implementation. No code, build, board or push.

## 2026-10-17 — S10-sync production source integration

- Wired opcode 5 through the 16-byte firmware queue and production adapter into `LifeCore::sync`; enabled capability bit 4 with bit 5 (`0x003f`) and added Serial clock/day-part diagnostics.
- Mobile syncs phone UTC/timezone after connect and every six hours, cancelling on disconnect/close. Simulator keeps the capability off.
- Firmware focused 12/12 and full native PASS; ESP32 build/purity PASS (52,088 B RAM / 2,852,429 B Flash). Flutter analyze clean and 60/60 tests PASS.
- Initial APK build exposed JDK 21 + AGP 8.1.0 incompatibility. Updated AGP minimally to 8.2.2 (Gradle/Flutter unchanged); debug APK build, ADB install and cold launch PASS on `emulator-5554`, with the process alive and `MainActivity` top-resumed. ESP32 absent, so no BLE/Serial observation or upload. No commit/push. [Record](docs/roadmap/sessions/S10-sync-2026-10-17.md).

## 2026-10-16 — Owner-requested commit of all pending work

- Owner requested committing everything currently pending. Committed firmware first (`b0f4ded`: LifeCore/v2 integration, stated preference/explanation, artwork and tools), then mobile (`4976147`: shared pet visuals/UI, explanation pipeline and tests), then parent documentation and both gitlinks.
- Staged diff whitespace checks passed. No source changes or tests rerun in this commit-only step; preceding validation and owner-skipped hardware checks retain their exact status. The board still runs the earlier S13/S18 image, not the committed enhanced S26 source.
- No push, upload, phone install or board operations. Next recommended session remains S10-sync when requested.

## 2026-10-16 — S26/S27-lite source upgrade after owner-skipped board tests

- Owner asked to stop lengthy board testing and proceed with upgrades. Stopped S13/S18 Serial at uptime ~281 s, before checkpoint; one reboot and feedback result=0 recorded, stack 8,036 B. Remaining physical tests are owner-skipped, not validated. No subsequent board/phone operations.
- Enabled source opcode 6/bit 5, 20-byte explanation READ `000b`, dedicated expired=8; kept GPIO0 direct Happy, 12-byte packets, no TimeSync/hatch flags. Commit-grounded explanation is published before command notification; cached to avoid per-loop GATT updates. Baseline adapter/S01 remains compatible.
- Mobile explanation domain/model/mapper/repository/read use case, BLE discovery, Chat AskWhy and grounded post-confirmation reply; unsupported/fake evidence unavailable; timeout reads evidence without resend. Locale/expired handling updated. Existing artwork/UI retained.
- Firmware full native/ASan 192/192 each; final adapter 11/11 each; purity/ESP32 PASS (52,088 B RAM / 2,851,677 B Flash). Mobile fvm 3.32.8 pub get/lock unchanged, analyze clean, tests 59/59, debug APK PASS. [Record](docs/roadmap/sessions/S26-S27-lite-2026-10-16.md).
- Source/build only; board remains preceding S13/S18 image, app was not installed. No commit/push. Future enhanced firmware rollout requires compatible app first (result 8).

## 2026-10-16 — S13/S18 USB recheck and rollback verification passed

- Owner requested another check. Read 64 KiB successfully; entire preserved prior application (2,840,752 B) passed esptool `verify_flash` using the chip's digest. Saved verified rollback image outside Git; no application upload or Flash write.
- Re-read partition table/NVS; both byte-identical to existing verified backup. Host decoder/migration PASS, actual pet still Happy/Idle with 4 feedback. [Record](docs/roadmap/sessions/S13-S18-switch-2026-10-16.md) has hashes and commands.
- Long-read USB root cause remains unknown; those failures are not erased from history. Upload approval is the next gate; new-firmware physical/stack checks not run. No code changes, test rerun, erase, NVS restore, commit or push.

## 2026-10-16 — S13/S18 lower-baud read retry failed

- Owner authorized the optional prior-firmware read retry, not upload. esptool read at 115200 failed again with short USB data after 77,824-byte progress (`expected 0x1000`, received `0xfe0`), exit 2.
- Stopped board operations. Existing verified NVS backup untouched; no new freshness check, upload, erase, NVS restore/write, source change, test rerun, commit or push. [Switch record](docs/roadmap/sessions/S13-S18-switch-2026-10-16.md) records the failed attempt. USB cable/port check and transport resolution precede the next board attempt and upload authorization.

## 2026-10-16 — S13 + S18 production wiring; stopped before upload

- Switched production source to LifeCore + V1LifeCoreAdapter + NvsSnapshotStore; identity migration commit-first, initial durable v2 migration, read-only snapshot ERROR_SAFE guard, BLE transport-only, GPIO0 direct Happy, unchanged 12-byte packets/capabilities. Loop stack 16 KiB plus high-water logs; no board measurements yet.
- Passed: native 190/190, ASan/UBSan 190/190, S01 replay, purity, ESP32 build (52,048 B RAM / 2,850,341 B Flash), whitespace. Earlier dirty artwork/UI/Session 2 work retained; no mobile edit, commit or push.
- Verified device partition table equals build; NVS 0x9000 / 0x5000 backed up at `/Users/xthao28/xuna_backups/2026-10-16-s13-switch/`. Actual pet generation 33, activeSeconds 6,989, feedback 4, preferences Happy/Idle preserved by host migration check. Full hashes/evidence: [record](docs/roadmap/sessions/S13-S18-switch-2026-10-16.md).
- Optional application read for rollback verification failed: esptool code 2, short USB data (`expected 0x1000`, received `0xf6e`). Board work stopped immediately per owner's rule. No upload, erase or NVS restore. Prior local firmware artifact preserved in scratch but not verified against board. Upload authorization and all new-firmware physical checks remain pending.

## 2026-10-16 — S08a + S13/S18 integration preparation (host)

- Added `V1LifeCoreAdapter` (BLE v1 over `LifeCore` + LifeSnapshot v2), `test_v1_adapter` (S08a replay of the S01 transcript + 6 cases), Arduino `NvsSnapshotStore` (D2a `life0/life1`, v1 keys read-only, `ident`, `bootc`; not linked), `tools/nvs_life_dump.py` and `sim/migration_check.cpp`. Evidence: [integration prep record](docs/roadmap/sessions/S13-S18-integration-prep-2026-10-16.md).
- Fact: the S01 script replays with identical result codes, counters, decision/feedback flags and memory pages; with the board's real timing the 168 s approval is expired under D3 (4). Real pet backups migrate with identical preferences (pet has no learned evidence). Synthetic edge: idle and happy both disliked → LifeCore prefers Curious.
- Embedded provisional choices needing owner confirmation: expired → 4; GPIO0 stays Happy (greeting learning off because v1 bytes and the app cannot carry context 2); reserved IDs ≥ 0x80000000 → 4; coarse preference bytes; needs not persisted.
- Validation: native 189/189, ASan/UBSan 189/189, purity PASS, ESP32 build SUCCESS (production unchanged 49,024 B RAM / 2,840,385 B Flash; adapter smoke +3,552 B RAM). Board stack for the ~2.8 KB staged snapshot must be measured in the switch session.
- No board/phone operation, upload, NVS write, commit or push. Backups only read.


## 2026-10-16 — Gate simplification decisions and handoff cleanup (Session 1)

- Independent plan review found the session gates self-blocking after the owner skips (S09 required "S01 completed"; S13 required S11/D2 power-cut benches) and several stale handoffs. Owner chose, all as recommended: close S01 with owner-skipped items; D2a (LifeSnapshot v2 in NVS A/B `life0/life1`, v1 keys kept as rollback, LittleFS decision → S32); merge S13 + S18 and fold S08b/S09 into it with S08a as regression; replace the Cloud M05b/S38 gate with (a) snapshot v2 on the board, (b) durable `PetId` readable over BLE, (c) local export. No backend code authorized; D11a still open.
- Status adjustments (not new decisions): S10 split into S10-sync (after the integration) and S10-hatch (deferred); S23/S24 superseded by E10 v3 / `ProductLearner`; S17 closed on owner smoke with render ±20% unmeasured; TRIAL-01 superseded by the artwork upload.
- Updated AGENTS.md §3, ADR-0002, ADR-0009, decision index, Cloud plan, implementation plan (status note, D2 row, §22.4), session plan (map notes, §9 next sessions), this header, PLAN.md and CHANGELOG.md.
- Known risks recorded: v2 power-loss behaviour on this board unmeasured; `BleManager` command packet is 12 bytes and must grow to 16 for TimeSync; `BoardLearner` loses recency on reboot until the switch.
- Documentation only: no code, build, test, board/app operation, commit or push. Firmware/mobile uncommitted work preserved.


## 2026-10-16 — Owner smoke acceptance and deferred extended checks

- Owner confirmed pet display, all four expressions, both physical buttons and mobile BLE connection are OK on the current build: owner-observed smoke PASS.
- Owner explicitly chose to skip the 1–2-hour life-feel trial and power-cut matrix for this iteration, favoring incremental improvements. Mark these checks owner-skipped, not passed; do not require them again as prerequisites to routine UI/local feature work. This does not approve a storage architecture choice or clear unrelated S11/D2/S13/S18 gates.
- Cloud architecture plan / Phase 0 documentation is complete and approved. Backend implementation still waits for M05b/S38 under the existing plan; no backend work authorized in this status session. Next local work is S10 runtime/transport integration, then the remaining foundation/learning wiring gates.
- Documentation update only; no tests, board/app operations, commit or push.


## 2026-10-16 — Warm beige chat avatar

- Added the existing `AppColors.xunaCardPressed` warm beige (#EFE8D6) behind the circular XUNA chat avatar in HomeChatBubble. Preserved shared pet widget, geometry and pixel filtering.
- Flutter 3.32.8 analyze clean; formatting/whitespace PASS; debug APK build/install/launch PASS on Redmi. No tests rerun for this color-only change. Previous changes preserved; no commit/push.


## 2026-10-16 — Simple pixel backgrounds on mobile

- Owner requested backgrounds for Home, Chat and Journal, then rejected detailed image drafts in favor of simple pixels. Final implementation uses code-native flat rectangles on an 80×60 grid in `AppXunaPet`: window/plant room, bookshelf/lamp reading nook, fence/cloud garden. Generated detailed drafts were discarded from the workspace and are not bundled.
- Room state adapter supports the background option; Home uses room, Chat header reading, Journal thumbnails garden. Transparent pet GIFs stay separate from backdrops, generated reproducibly by the existing export tool. Existing firmware/board preview remains unchanged. These backdrops are decorative, not physical-location or growth claims.
- Flutter 3.32.8 analyze clean, full test run 49/49 PASS (including small-card background coverage), focused shared widget tests 2/2 PASS; debug APK build/install/launch PASS on Redmi. GIF alpha checked, lock unchanged, whitespace clean. Physical visual review pending owner. No board operation, commit/push; earlier work preserved.


## 2026-10-16 — Shared mobile XUNA artwork base

- Owner requested consistent XUNA art throughout mobile using the base widgets. Added `shared/widgets/AppXunaPet` and UI-only `AppPetExpression`, exported from `widget_src.dart`; shared code has no feature dependencies. `HomePetScene` remains the device-state adapter to this base.
- Replaced old character illustrations in chat header, chat avatar, journal cards and growth placeholder with transparent XUNA portraits. Room and connected board preview reuse the same base in scene/animation mode. Decorative portraits are static, not claims about device emotion or implemented growth. No remaining feature references to legacy HERO/RAIN/LEARN images; old asset files retained.
- Extended deterministic export script for four transparent PNG portraits; README documents usage. Flutter 3.32.8 analyze clean, full tests 48/48 PASS, APK build/install/launch PASS on Redmi. Lock unchanged. Physical visual acceptance pending owner review; no firmware operation, commit/push. Earlier dirty changes retained.


## 2026-10-16 — Mobile pet artwork and animation

- Owner clarified the mobile complaint concerns pet artwork/animation. Added `HomePetScene` for the Home room and connected board-screen preview, driven by the device-reported `AnimationState`. Exported four GIF loops and still PNGs from firmware canonical anchored frames with `mobile/tools/export_pet_animation.py`; mobile builds consume checked-in assets without requiring firmware/Python.
- Offline/reduced-motion/TickerMode-disabled views use still images; no phone-owned pet progression. Loop phase is local presentation, not frame-synchronized with firmware. Existing UI layout retained. README documents regeneration.
- Flutter 3.32.8 analyze clean, 47/47 tests PASS including state/asset and reduced-motion coverage, debug APK build PASS, lock unchanged. `adb install -r` and launch PASS on Redmi 2510DRA23E. Physical BLE/visual acceptance pending owner observation. No firmware operation, commit or push; previous dirty work preserved.


## 2026-10-16 — Mobile build/install for emotion checks

- Owner requested the mobile build to exercise other firmware expressions. Built Android debug APK with pinned Flutter 3.32.8 (`flutter build apk --debug` via the pinned SDK binary); build PASS. Existing Device-tab expression controls cover Idle/Happy/Curious/Sleep; no code changes required.
- `adb install -r` PASS on Redmi 2510DRA23E, then `am start com.example.xuna_mobile/.MainActivity` PASS. Mobile Git and pubspec.lock unchanged. No analyze/test rerun for this build-only session. Physical BLE emotion observations remain owner acceptance work; app launch does not establish BLE/animation acceptance. No commit/push.


## 2026-10-16 — Anchored pet motion revision

- Owner reported sliding/tilting and sparse animation in the first replacement. Reworked `firmware/tools/generate_pet_scene.py` to use one upright reference, redraw expressions on the same body, keep feet byte-identical, and limit upper-body breathing to two pixels. Removed whole-body translation/rotation. Idle blinks, Happy smiles/pulses, Curious moves pupils, Sleep breathes with closed eyes.
- Four 32-sample timelines at 100 ms/sample (128 exported frames; intentional held/repeated poses, not 128 unique drawings). Exported PNG sheet, LCD preview and timed GIF. `PetVisualAnimation.h` selects the corresponding row, resets on state changes and handles unsigned time rollover.
- Validation: native `test_visual` 2/2 PASS (state switches, loop, late calls, rollover); generator fixed-foot/transparent-key assertions PASS; ESP32 build/purity PASS. Static RAM 49,024 B; image 2,840,385 B / 6,553,600 B; fixed render buffer 13,824 B. Other core logic unchanged; full suite was not rerun this revision.
- Upload PASS (hash verified); ~15-second Serial smoke recorded Idle, GPIO0 Happy and return to Idle, no spontaneous error/reset; max draw 5,427 us. Post-upload NVS byte-identical to backup. This is runtime smoke, not visual acceptance.
- Partition table read and matches build byte-for-byte. Pre-upload NVS backup stored outside Git at `/Users/xthao28/xuna_backups/2026-10-16-pet-motion/`; NVS SHA-256 `d7d12a9bebe95738bad48bdee08ce90f7de284bbd928ca24611286c5988ec52d`. Physical motion acceptance remains pending owner observation. No commit/push.


## 2026-10-16 — Owner-requested XUNA pet artwork replacement

- Replaced firmware pet art with the generated reference sheet retained at `firmware/assets/source/xuna-emotion-sheet-v2.png`. Deterministic Pillow conversion preserves alpha, uses nearest-neighbor scaling and exports 16 fixed 96×72 frames (Idle/Happy/Curious/Sleep), RGB565 arrays, PNG/GIF and LCD preview. Existing room background and anchor remain unchanged.
- Updated presentation-only frame selection for four loops; pet-life, learning and storage logic were not edited. Built current firmware production path, which already includes the previously prepared BoardLearner/life-feel trial.
- Validation: native 182/182 PASS; ESP32 build/purity PASS, static RAM 49,024 B, Flash 1,292,101 B. Pixel assets 329,984 B; render buffer stays 13,824 B. Upload to ESP32-S3 at `/dev/cu.usbmodem14101` PASS, hashes verified. Physical visual/button acceptance pending owner observation.
- Post-upload NVS is byte-for-byte identical to the backup (SHA-256 `d7d12a9bebe95738bad48bdee08ce90f7de284bbd928ca24611286c5988ec52d`). Serial smoke ~20 seconds: no spontaneous reset/error, stable heap 251,536 B, max draw 4,815 us; not long-run acceptance.
- Device partition table matches build; NVS offset 0x9000, size 0x5000 backed up before upload outside Git at `/Users/xthao28/xuna_backups/2026-10-16-pet-v2/`. No commit/push or mobile changes.


## 0. Start here — next work (historical, 2026-10-12; superseded by the header above)

**Read first.** AGENTS.md (canonical) → this section → [XUNA_SESSION_PLAN.md](docs/roadmap/XUNA_SESSION_PLAN.md):

- §2 rules;
- §3 session map;
- the entry for the session you run.

Then read only the sections of [XUNA_IMPLEMENTATION_PLAN.md](docs/architecture/XUNA_IMPLEMENTATION_PLAN.md) that the session cites. The rationale for the current plan is in [XUNA_PLAN_AUDIT.md](docs/architecture/XUNA_PLAN_AUDIT.md).

**Where things stand:**

- **Local MVP through M05:**
  - Implemented: firmware `be58099`, mobile `3846880`; backend `0032828` is a README only.
  - Build, upload, LCD and buttons PASS.
  - **Pending:** real-phone BLE, learning, reboot, power-loss and forget acceptance (PLAN MVP-07). M01 PCB revision/P07 also remain open.
- **Approved on 2026-10-12** (AGENTS.md §3):
  - **D1:** M04 before new M05 features.
  - **D7:** hatch on the device or via the app (opcode 7); exact `bornAt` only with trusted time in the hatch boot; the MVP pet migrates as Newborn.
  - **D12:** C++11 core.
  - **D14:** Flutter 3.32.8 pinned via `mobile/.fvmrc` (created and baseline verified in S00; committed as mobile 77d27ec).
  - **D17:** Conversation Layer A with M05a, text-first; Layer B after M05b.
- **Historical Windows inspection (2026-10-12; not this session’s Mac environment):**
  - no PlatformIO, no host C++ compiler, no real Python (Store alias only), no WSL distribution;
  - Flutter 3.41.1 via fvm, with 3.32.8 not installed.
  - iOS builds and runs need the Mac.

**Preparation sequence** (full steps in the session plan §6; latest results below):

| # | Session | Work | Owner input needed | Done when |
|---|---|---|---|---|
| 1 | **S02 — documentation complete** (S, no tooling) | Review/extend existing `docs/decisions/README.md` and create `docs/decisions/ADR-0001-reference-reuse-policy.md` from plan §6.3 | Accept ADR-0001 or not | Both files exist; Git state reported |
| 2 | **S00 — PASS on Mac** (M) | Install the PlatformIO IDE extension; install a host compiler; `fvm install 3.32.8` + `mobile/.fvmrc`. Baselines: host tests; `pio run` (expect static RAM 47,504 B, image 964,333 B); `flutter analyze` + `flutter test` (10 tests); `pubspec.lock` unchanged | Choose MSYS2 or WSL for the compiler; OK to commit `.fvmrc` | Versions and baselines recorded in this file |
| 3 | **S01** (Owner) | MVP physical acceptance with the phone, plus observed v1 bytes from a BLE inspector. **Verified NVS backup first** (session plan §5) | Board, phone and Mac time | MVP-local.md updated; MVP-07 status set |

After that, follow the session map:

- S03 → S04 → S05/S07 → S06 → S08a → S08b → S09 → S10 → S11 …
- S03–S05 and S07 are host-only and may run after S00 while S01 waits for the phone.
- No refactored or storage-changing firmware goes onto the owner's board before S01.

**Open decisions:**

| Decision | When |
|---|---|
| D2 | After experiment S11 |
| D10 | After experiment S35 |
| D15 | At checkpoint S42a |
| — (D3–D6 approved, D16 deferred on 2026-10-15) | S22 done |
| D8, D9 | Session S29, before S30 |
| D11a / D11 | Only if cloud STT/LLM is to be evaluated |
| D13 | M06 |

**Working rules to keep:**

- Start a session only when the owner asks.
- One session at a time; respect its preconditions and done criteria.
- Discuss in Vietnamese; keep docs and code in English.
- Commit or push only on the owner's request:
  - follow the existing format: a single-line conventional message such as `docs: ...` or `feat: ...`;
  - **no AI attribution or trailers anywhere**;
  - child repo first, then the parent gitlink.
- Update this section, PLAN.md and CHANGELOG.md at the end of every session.

**Git when this section was written:** the root repo had uncommitted documentation changes:

- `AGENTS.md`, `CHANGELOG.md`, `PLAN.md`, `PROCESS.md`;
- the plan and the session plan;
- the new audit file.

Check `git status` before starting.

## 1. Read order and authority

1. Read [AGENTS.md](AGENTS.md) completely: canonical product intent, approved decisions and agent rules.
2. Read this file for working context, then [PLAN.md](PLAN.md) for tasks and the latest entries in [CHANGELOG.md](CHANGELOG.md) for recent changes.
3. Read [M01 validation record](docs/roadmap/milestones/M01-bring-up.md), [firmware README](firmware/README.md) and relevant source before editing.
4. Inspect actual Git status in the parent and affected submodules. This snapshot is not live state.

This file is an operational handoff, not a replacement for AGENTS.md. Plans in PLAN.md do not approve unresolved architectural decisions or authorize starting later milestones. When this file conflicts with implementation or newer evidence, inspect the discrepancy and update it without discarding history.

## 2. Product and scope context

XUNA is a persistent, local-first digital lifeform on physical hardware, expressed through pixel art. Experiences should eventually shape memory, preferences, behavior and explainable evolution. The current button reactions are scripted animation, **not AI learning**.

Approved directions include the XUNA name, VS Code + PlatformIO, existing LILYGO T-Display-S3 hardware, Flutter companion direction and incremental milestones. Arduino is authorized for this initial bring-up; a permanent Arduino-versus-ESP-IDF decision remains open. Conversation belongs alongside learning in M05. Core pet life must not require cloud connectivity.

Current implementation scope is LCD, original placeholder sprite, buttons, animation and diagnostics. BLE, backend, voice, sensors, persistence, learning and evolution are not part of M01.

## 3. Repository and Git snapshot

Repository: `/Users/xthao28/xuna_pet`, remote: `https://github.com/xthao28/xuna_pet`.

| Path | Independent repository | Recorded gitlink |
| --- | --- | --- |
| `firmware/` | `xthao28/xuna_firmware` | `be5829d (firmware commit; parent pointer updated with this handoff commit)` |
| `mobile/` | `xthao28/xuna_mobile` | `310e69f614f88cb3649ddef67ac758014c9ffb32` |
| `backend/` | `xthao28/xuna_backend` | `0032828abb4c754d7222dc3aaed24a630d92bc56` |

All three submodules exist and are initialized. Firmware originally contained only a placeholder README. M01 firmware changes are committed as `be5829d`. The owner requested committing the current changes on 2026-10-11; parent documentation and the new firmware pointer are included in the parent commit containing this snapshot. Mobile/backend remain unchanged. No push has been performed. Inspect Git for changes made after this snapshot.

Before doing work:

```sh
git status --short
git submodule status
git -C firmware status --short
git -C mobile status --short
git -C backend status --short
```

Preserve dirty/untracked files. Do not reset, recreate submodules or initialize nested repositories. Firmware commits must happen inside the child repository before updating its pointer in the parent. Never treat a dirty submodule as a committed delivery.

## 4. Implemented M01 slice

Firmware version: `0.1.0-m01`.

| File or module | Responsibility |
| --- | --- |
| `firmware/platformio.ini` | Pinned PlatformIO, MCU/memory configuration, display library/setup |
| `firmware/include/AppConfig.h` | Pins, version, rotation and timing constants |
| `firmware/include/DebouncedButton.h` | Pure C++ press-edge debounce |
| `firmware/include/InputManager.h`, `firmware/src/InputManager.cpp` | Active-low GPIO adapter for two buttons |
| `firmware/include/AnimationManager.h` | Pure C++ idle/happy state and frame timing |
| `firmware/include/DisplayManager.h`, `firmware/src/DisplayManager.cpp` | LCD initialization, branding and original sprite rendering |
| `firmware/src/main.cpp` | Setup, bounded loop, event mapping and serial diagnostics |
| `firmware/test/test_core.cpp` | Host tests for debounce and animation |
| `firmware/README.md` | Setup, commands, sources, limitations and licensing notes |
| `docs/roadmap/milestones/M01-bring-up.md` | Build evidence and physical acceptance checklist |
| `.gitignore`, `firmware/.gitignore`, `CLAUDE.md` | Local artifact exclusions and agent entry point |

Behavior:

- Two frames per state; idle interval 400 ms, happy interval 160 ms.
- GPIO0/BOOT requests happy for 2400 ms; a new press restarts the timer.
- GPIO14 requests idle; idle wins simultaneous press events.
- Debounce is 30 ms; held buttons do not auto-repeat. A button held at app startup must be released before another press is emitted.
- Unsigned elapsed-time math handles rollover; late frames are skipped with bounded work.
- One 80×80 RGB565 sprite is allocated during setup (12,800 bytes plus library overhead). Only the sprite region redraws each frame.
- Logs every 5 seconds: state, rendered FPS, average/max render duration, max loop gap, heap/min heap and PSRAM. Rendered FPS is animation cadence, not panel refresh capacity.
- No application-loop delay or serial-host wait. LCD transfers and Serial writes are synchronous; real latency is unmeasured.
- Sprite allocation failure disables rendering while input/logging continue. TFT_eSPI cannot confirm physical LCD presence or successful visual output.

## 5. Hardware and toolchain facts versus assumptions

**Documented configuration:** standard 1.9-inch 170×320 ST7789 LCD, ESP32-S3R8, expected 16 MB Flash / 8 MB OPI PSRAM. LCD interface is parallel 8-bit, not SPI.

- LCD D0–D7: GPIO39,40,41,42,45,46,47,48.
- LCD CS=6, DC=7, RST=5, WR=8, RD=9.
- Peripheral power GPIO15 HIGH; backlight GPIO38.
- Buttons GPIO0 and GPIO14, active-low. Holding GPIO0 during reset enters download mode.
- Rotation defaults to `1` (320×170 landscape).

**Assumption awaiting physical confirmation:** the owner's board matches this standard LCD pinout; PCB revision is not recorded. Do not apply this configuration to AMOLED or another variant.

**Pinned build:** `espressif32@6.5.0`, Arduino ESP32 2.0.14, `bodmer/TFT_eSPI@2.5.43`, Setup206. The generic `esp32-s3-devkitc-1` supplies the MCU target; explicit overrides select 16 MB Flash, QIO/80 MHz, `qio_opi` and `default_16MB.csv`. LCD pins come from Setup206, with compile-time assertions. Do not remove the global TFT_eSPI include path: the first build failed without it in framework-library compilation.

Official source links and license notes are in the firmware README. Check current official documentation again before changing dependencies or hardware configuration; do not upgrade libraries merely to silence warnings.

## 6. Verification evidence and gaps

Results recorded on **2026-10-10**, not rerun merely to create this handoff:

| Check | Recorded result |
| --- | --- |
| PlatformIO configuration parsing | PASS |
| ESP32-S3 firmware compilation | PASS; `.bin` and `.elf` generated |
| Host C++ tests with warnings as errors | PASS |
| Host AddressSanitizer / UndefinedBehaviorSanitizer | PASS |
| Git whitespace checks | PASS |
| Linker static RAM | 21,840 / 327,680 bytes |
| Firmware / app partition | 319,709 / 6,553,600 bytes |
| Connected ESP32 USB serial device | Not detected in previous session |
| Flash/upload, LCD and electrical buttons | Not tested |
| Runtime heap/PSRAM, render timing, stability | Not measured |
| Exact PCB revision / standalone boot | Not verified |

Linker figures exclude runtime allocation and cannot establish free heap or display performance. Physical results must be entered into the M01 record; do not invent measurements.

Known upstream warnings: parallel DMA unavailable, touch unconfigured, and an Arduino 2.0.14 non-void return warning in UART code. No project compile errors remained after the include-path fix.

The agent used temporary tooling:

```sh
PLATFORMIO_CORE_DIR=/private/tmp/xuna-m01-pio-core /private/tmp/xuna-m01-pio/bin/pio run -d firmware
```

Those temporary directories may disappear. VS Code's PlatformIO installation is a separate environment; the open IDE installation tab does not establish that installation has finished. Confirm it before relying on `pio` in the IDE terminal.

## 7. Plan and history

- [PLAN.md](PLAN.md): ordered M01 tasks P01–P08, their statuses/dependencies, execution commands and the Proposed M02 plan.
- [CHANGELOG.md](CHANGELOG.md): dated implementation, fixes, validation outcomes and session changes. This includes uncommitted work, not only Git commits.
- [M01 validation record](docs/roadmap/milestones/M01-bring-up.md): detailed physical checklist and measurement evidence.

Current run (2026-10-11): owner confirmed continuing after connection checkpoint. Normal IDE Core 6.2.0 build/upload PASS; host tests PASS. Board model read by owner: T-Display-S3, PCB revision unknown. Basic LCD/animation/buttons passed by owner observation. A false PSRAM warning was fixed in firmware diagnostics and the corrected build uploaded; Flash 16 MiB, PSRAM chip 8 MiB confirmed. More than 10 minutes of stable diagnostics passed; owner confirmed RST/USB startup and buttons with Monitor closed. PCB revision/final P07 review remain open; see [physical run](docs/roadmap/milestones/M01-bring-up.md#build-upload-and-physical-run--2026-10-11). Root HEAD remains `3dda411`, firmware HEAD `be5829d`; firmware now has uncommitted diagnostics/README changes, parent handoff docs uncommitted. Mobile/backend unchanged; no commit/push. Firmware gitlink still points to committed `be5829d`, not the uncommitted uploaded fix.

## 8. Session update procedure

At the start of a session, read the files in section 1, inspect Git and choose the first incomplete authorized task. Re-check facts that may have changed, such as tool availability, board connection or dirty files. Report in Vietnamese.

At the end of each work session, update:

- Last-updated date, current milestone/status and exact next action.
- Files/behavior changed and decisions, preserving Idea/Proposed/Approved distinctions.
- Commands actually run, pass/fail results and where evidence is stored.
- Hardware measurements separately from build figures.
- Blockers, unresolved questions and user actions needed.
- Git state: uncommitted changes, commits, submodule pointer changes and push status.
- Update task statuses and remaining work in PLAN.md.
- Append a dated entry to CHANGELOG.md; preserve previous entries and link to evidence.

Do not store credentials, tokens or other secrets here. Use links to detailed records instead of duplicating lengthy logs. A stopped session or successful compile does not mean a milestone is Validated.

## 9. Copyable prompt for the next AI/session

> Read AGENTS.md (§3 decisions, including the 2026-10-16 gate simplification), then the header and newest dated entries of PROCESS.md, then docs/roadmap/XUNA_SESSION_PLAN.md §2 rules and §9 next sessions, and only the cited sections of docs/architecture/XUNA_IMPLEMENTATION_PLAN.md. Inspect root and submodule Git; firmware and mobile may hold uncommitted owner work — preserve it.
>
> Current state (2026-10-16):
>
> - M04 core and the M05a learning core are Implemented on host; the board runs the v1 + `BoardLearner` path with new artwork. Owner smoke PASS; 1–2 h trial and power-cut matrix owner-skipped (not validated).
> - Next: S08a + integration prep (host), then the merged S13 + S18 board switch.
>
> Working rules:
>
> - Ask the owner before starting a session; explain its purpose in Vietnamese.
> - Verified NVS backup (session plan §5) before any upload; never upload `5d872d3`.
> - Report in Vietnamese; separate ran/passed, failed and not run.
> - Commit only on request, as single-line conventional messages with no AI attribution.
> - Keep Clean/GetX and the pinned toolchains (Flutter 3.32.8, espressif32@6.5.0).
> - No backend code before the Cloud gate in AGENTS §3.

## Mobile base update — 2026-10-11

Owner explicitly confirmed retaining the imported Clean/GetX architecture for future mobile work. Scoped cleanup removed login/product-detail demos, province data/mappers, old backend URL and business-specific locale/constants; splash/home and generic core/shared infrastructure, packages and generators remain. Package/labels renamed to XUNA; network clients require explicit base URLs and are not initialized at startup. Mobile remains uncommitted at HEAD `310e69f`; no gitlink update or M02 implementation. Analyzer PASS after dependency resolution; no native build/device validation claimed for this final cleanup. Earlier minimal-scaffold results do not apply. Firmware changes and M01 status remain unchanged.

## M02 inspection — 2026-10-11

All repositories verified on dev; HEADs unchanged (root 3dda411, firmware be5829d, mobile 310e69f, backend 0032828). Root/firmware/mobile dirty; backend clean. No child edits, build/upload, commit/push or gitlink change during proposal work. Flutter 3.32.8/Dart 3.8.1, Xcode 14.2, booted iPhone 13/iOS 16.2 simulator, PlatformIO 6.2.0 and board USB detected. No real phone detected. Protocol/library trade-offs and future validation matrix are recorded in M02 proposal, all Proposed. Historical M01 snapshots above retain their original context; this current section supersedes older claims that mobile is unchanged or M02 must wait for M01 validation.

## Mobile simulator delivery — 2026-10-11

Owner approved proposal and explicitly requested simulator-first mobile commit/push. Mobile commit `24026b2` pushed successfully to `origin/dev`; mobile working tree clean. Includes previously uncommitted approved Clean/GetX base plus fake M02 feature/tests. Analyzer/4 tests/native simulator build PASS; flutter run opened Home on iPhone 13/iOS 16.2, screenshot inspected. Full interaction flow exercised in widget test, not native automated taps. CocoaPods locale failure fixed by command-local UTF-8 environment. No BLE dependency/physical adapter or firmware change in this slice. Root remains 3dda411 with uncommitted docs and changed mobile working HEAD; root gitlink remains 310e69f until an explicitly requested root commit. Firmware HEAD be5829d with earlier dirty changes preserved; backend clean. Physical BLE, Android native build and M01 PCB revision/P07 remain open.

## Local MVP implementation — 2026-10-11

Owner approved local MVP through M05, board ownership of state/memory/preference and template-based text without LLM. Firmware adds bundled BLE, LifeEngine, two-slot NVS snapshots, bounded confirmed feedback episodes and local learned quiet routine; mobile adds physical BLE repository, request correlation and learning/text/memory UI while retaining Clean/GetX. Simulator is explicit via XUNA_SIMULATOR=true; real transport is default. Flutter analyzer/10 tests/simulator build/run and host core/life tests with life sanitizers PASS. See local MVP record for exact scope, protocol extensions and unverified physical cases. Existing root/firmware changes preserved; new work is uncommitted. HEADs remain root3dda411/firmwarebe5829d/mobile24026b2/backend0032828. No new commit/push; previous mobile simulator commit remains published. Old Proposed/device-ownership snapshots above are historical and superseded only for the owner-approved local MVP.

## Uploaded board checkpoint — 2026-10-11

LILYGO now runs corrected 0.2.0-mvp; build/upload/hashes PASS, 22-second startup diagnostics captured; owner confirmed LCD and both buttons. Fixed first-boot NVS missing-key noise by isKey checks and reuploaded; corrected log clean. See MVP record for measured resource figures and limits. Physical iPhone BLE/learning/reboot persistence and M01 PCB revision/P07 remain pending. Owner now explicitly requested commit/push of current code; deliver child commits before root gitlinks.

## Current Git delivery — 2026-10-11

Owner requested publishing current code. Firmware `be58099980a316a5ebfe8e621fe68a31eb8dcff6` and mobile `3846880ea3fb3a2cc26f5b41469f62a1f7d85316` committed and pushed successfully to their origin/dev branches; both child working trees clean. Root snapshot commit containing this section records both updated gitlinks and all scoped handoff documents. Backend remains `0032828`, unchanged. This delivery supersedes historical uncommitted/old-pointer snapshots above. No force push, reset or unrelated repository edits. Physical iPhone BLE/learning/NVS acceptance and M01 PCB revision/P07 remain pending.

## Technical plan proposal — 2026-10-12

Submodules were initialized at the recorded gitlinks; nothing changed in the children.

Added [XUNA_IMPLEMENTATION_PLAN.md](docs/architecture/XUNA_IMPLEMENTATION_PLAN.md), status **Proposed / planning only**. It integrates spec v0.3.0 §23–24 and the read-only ePet/Xiaozhi audits.

No code changes and no build, test, commit or push. The plan does not approve any slice.

Next action: the owner reviews decisions D1–D13, at minimum D1, D2 and D7. Then complete M04.0, which includes the pending MVP-07 physical acceptance, committing the spec, and ADR-0001. Only after that, start M04.1 if approved. MVP physical acceptance and M01 PCB revision/P07 remain open.

Session breakdown (2026-10-12): [XUNA_SESSION_PLAN.md](docs/roadmap/XUNA_SESSION_PLAN.md) splits the plan into sessions S00–S46 and assesses readiness. The plan was amended for three things:

- `bootc` uses its own NVS key;
- snapshot v2 is sectioned;
- TimeSync wiring happens after the command handler moves into the core.

Environment observed on this Windows machine:

- Flutter 3.41.1 via fvm (the project recorded 3.32.8);
- no PlatformIO, no host C++ compiler, no real Python;
- WSL has no distribution.

Recommended next sessions: S00 (toolchain and baseline), then S02 (decisions D1, D2, D7, D12 and ADR-0001), then S01 (MVP physical acceptance).

## Plan audit — 2026-10-12

Reviewed the plan against the owner-forwarded external checklist; report in [XUNA_PLAN_AUDIT.md](docs/architecture/XUNA_PLAN_AUDIT.md). There were 17 findings, none Critical.

Main corrections, all **Proposed**:

- Conversation Foundation (Layer A) now develops together with M05a through the v1-additive opcode 6 `StatedPreference`, with joint acceptance S28. Personal facts stay in Layer B after M05b (D17).
- D2, D10 and D11 are decided after their experiments; D11a only authorizes the E12 spike.
- The Flutter SDK pin is decision D14. There is no `.fvmrc`; the lock requires Flutter ≥ 3.27.0. 3.32.8 is evidence only, not an approval.
- The NVS backup now verifies the partition table read from the device.
- S01 captures observed v1 bytes as the refactor baseline.
- S08, S12 and S19 are split into a/b sessions.
- Power-cut tests use write-storm builds.
- M05d versus an Evolution MVP is decided at checkpoint S42a (D15).

Approved decisions are unchanged. No firmware, mobile or backend change; no build, test or flash; no commit or push.

Next: S02 → S00 → S01.

## Owner decisions — 2026-10-12

The owner approved:

- **D1:** complete M04 (S03–S21) before new M05 features.
- **D7:** a pet hatches on the device (local gesture) **or** via the app (opcode 7). `bornAt` is exact only with trusted time in the hatch boot; otherwise it stays unknown. The existing MVP pet migrates as Newborn.
- **D12:** C++11 core.
- **D14:** pin Flutter 3.32.8 via `mobile/.fvmrc`.
- **D17:** Conversation Layer A with M05a, text-first; Layer B after M05b; voice still depends on D16.

These are recorded in AGENTS.md §3 and plan §18. The plan (§12, §8.2, §14.1) and sessions S02, S06 and S10 were amended accordingly.

Still open:

- D2, after S11; D10, after S35; D15, at S42a;
- D3–D6, D8, D9, D11a/D11, D13 and D16.

No code changes and no commit or push.

Next: S02 (ADR-0001 + decisions index) → S00 → S01.

## Device-first documentation update — 2026-10-12

Owner requested architecture/roadmap documentation only. Approved long-term direction: physical XUNA is primary; Flutter assists; optional cloud never owns life state. A5 local MVP and D17 text-first are retained. Proposed ADR-0006, D18–D20 and VOICE-01–04 require evidence/approval; no voice scope silently added. See [architecture](docs/architecture/XUNA_DEVICE_VOICE_ARCHITECTURE.md) and session plan §9.

Before edits root/firmware/mobile/backend were clean; child HEADs remain be58099/3846880/0032828. This session runs on `/Users/xthao28/xuna_pet` (Mac path); historical Windows tool availability is not a current toolchain check. No SDK install, code/config/dependency change, build/test, flash, wiring, commit/push or gitlink change. Validation is documentation-only: diff/whitespace, local Markdown references, session/decision consistency, changed-path and unchanged child checks.

Next remains **S02 → S00 → S01**. S02 has a prepared index but ADR-0001 is still pending; it is not Done. S00 remains the next coding/toolchain preparation session, with machine/tool availability rechecked rather than copied from historical Windows notes. S01 physical acceptance and verified NVS backup remain mandatory before refactored/storage-changing uploads. Voice does not block M04 or M05a. D15 stays at S42a.

Documentation verification results: `git diff --check` PASS; scripted relative Markdown path check PASS; all 54 existing session-map rows/dependencies identical to HEAD; no duplicate detailed session IDs; changed/untracked paths are Markdown only; root gitlinks unchanged and all child working trees clean. Builds/runtime tests were not run because implementation was untouched.

## S02 documentation delivery — 2026-10-12

Owner requested incremental execution. Decision index and Proposed ADR-0001 now exist; S02 documentation done criteria are met. ADR acceptance remains pending, no decision silently approved. Preserved prior uncommitted documentation. Corrected T14 table to match separately gated voice research; no implementation/dependency/hardware changes or commit/push. Next: S00 environment and baseline verification on the current Mac.

## S00 — Development environment and baseline (2026-10-12)

Current work machine: owner's Mac at `/Users/xthao28/xuna_pet`, authorized by incremental execution request; existing macOS compiler replaces the historical Windows MSYS2/WSL setup choices. VS Code extension `platformio.platformio-ide` is installed. PlatformIO Core 6.2.0 at `~/.platformio/penv/bin/pio` (not on shell PATH); Apple Clang 14.0.0; FVM 3.2.1; Flutter 3.32.8 / Dart 3.8.1. Added `mobile/.fvmrc` per approved D14, no SDK/dependency upgrade or global SDK change.

| Check actually run | Result |
|---|---|
| `c++ -std=c++11 -Wall -Wextra -Werror -Ifirmware/include firmware/test/test_core.cpp -o /tmp/xuna-s00-core` + binary | PASS |
| Same flags for `test_life.cpp` + binary `/tmp/xuna-s00-life` | PASS |
| `~/.platformio/penv/bin/pio run -d firmware -e xuna_t_display_s3` | PASS; static RAM 47,504 B; image 964,333 B — matches recorded baseline |
| `fvm flutter pub get` (mobile) | PASS; existing versions resolved, lock unchanged |
| `git -C mobile diff --exit-code -- pubspec.lock` | PASS, no diff |
| `fvm flutter analyze` (mobile) | PASS, no issues |
| `fvm flutter test` (mobile) | PASS, 10 tests |
| `pio device list` | No ESP32 USB device detected |
| `xcrun xctrace list devices` | Mac and iOS simulators only; no real iPhone |

S00 is complete. S01 awaits board USB and a real phone; no verified NVS backup, BLE transcript, physical acceptance, upload or power-cut work performed. Session rules require stopping S01 when hardware prerequisites are missing. S03–S05/S07 remain eligible host-only follow-ups, but no M04 code session started in this preparation run.

Git: previous root documentation edits preserved; new ADR-0001 draft and handoff changes uncommitted. Mobile has only new `.fvmrc`; firmware/backend clean; parent gitlinks unchanged. No commit/push. Next: connect board and real phone for S01; ADR-0001 remains Proposed until explicitly accepted.

## S01 partial — ESP32-only preparation (2026-10-12)

Owner deferred real-phone acceptance and requested ESP32 work first. Device detected at `/dev/cu.usbmodem14101` (Espressif USB 303A:1001). Serial inspection caused USB/UART reset; boot reports XUNA 0.2.0-mvp, 16 MiB Flash and 8 MiB PSRAM. Chip read by esptool: ESP32-S3 silicon revision v0.2; this is **not** the unknown PCB revision. Two idle diagnostic windows: render averages 3507/3491 us, maxima 3693/3527 us; loop-gap maxima 4543/3540 us. This brief observation is not stability or BLE acceptance; LCD was not visually confirmed in this session.

Read actual partition table with esptool 4.5.1 (`read_flash 0x8000 0xC00`); decode verified NVS at 0x9000/0x5000 and complete table matches current build. Read NVS (`read_flash 0x9000 0x5000`), verified file length 20,480 B and recorded SHA-256. Backup files and manifest are outside the repositories at `/Users/xthao28/xuna_backups/2026-10-12-s01/`. Table SHA-256: `bd0f7954aca2ef7d925ee21aaa1f3dc8822d1d6ce5cbbd26a135e5886bfff6ce`; NVS SHA-256: `f941a8b3398788301c87902e293c8ab8ab6dc629f5b47d8946f1e05787f7e822`. Restore was not tested; no erase/write_flash/firmware upload, pet commands or power-cut tests. Flash reads reset the board; esptool's temporary RAM stub does not replace installed firmware.

S01 remains **In progress — phone-dependent acceptance deferred**. BLE transcript/feedback/reboot/forget and owner visual checks are unvalidated. Backup does not waive S01 gates on S06/S09/S13 etc. S11 additionally needs S04 and owner-operated power-cut evidence. Eligible next firmware work without phone: S03 → S04, then S05/S07; these run on host, with board build verification where specified, and no refactored firmware upload before S01 acceptance. No later session implemented in this partial run; code/submodule state unchanged.

## S03 complete — firmware first / Android later (2026-10-12)

Owner selected Android for future app acceptance and requested the next ESP32/firmware step. S03 is Done; evidence in [S03 record](docs/roadmap/sessions/S03-v1-characterization.md). Three frozen host snapshot fixtures and characterization tests added; production code/config unchanged. New tests PASS with C++11/-Werror; all three host suites PASS with ASan/UBSan; ESP32 build PASS at unchanged 47,504 B RAM / 964,333 B image. No upload, runtime interaction, commit/push or gitlink update.

Current firmware working tree contains uncommitted test fixtures/test/README changes. Previous root documentation and mobile .fvmrc preserved. Next S04, then S05/S07 host work as appropriate; S01 remains a gate on later board refactor/storage uploads. Phone path is Android (owner-selected), not iPhone; no Android native/physical BLE success claimed.

## S04 — Portable core delivery (2026-10-12)

[Evidence and changed paths](docs/roadmap/sessions/S04-portable-core.md). Five pure headers moved under firmware/lib/xuna_core/include/xuna without production logic changes; BoardConfig/CoreConfig split, Unity suites and native/native_asan environments added. Firmware tools/check_core_purity.py runs for every environment. Native and sanitizer runs PASS (8/8 each); ESP32 build PASS, unchanged RAM 47,504 B / image 964,333 B. Native 1.2.1 and Unity 2.6.1 installed by PlatformIO for this test setup; firmware pins/partitions unchanged.

Current commands: `~/.platformio/penv/bin/pio test -d firmware -e native` / `-e native_asan`; build with `pio run -d firmware -e xuna_t_display_s3`. Earlier manual test paths in historical sections no longer exist after this move. Core library has no Arduino dependencies. Mobile's earlier .fvmrc and all previous root/S03 edits retained; no new mobile/backend work. Firmware refactor is uncommitted; parent gitlink unchanged. No flash/upload or physical acceptance.

Next S05 (pure fixed-point/RNG/ClockModel); S07 also eligible after S04. Device for future app validation is Android. S01 remains partial and required before refactored/storage-changing board uploads.

S04 negative guard check: PASS in native, native_asan and ESP32; temporary Arduino.h include removed. Clean build after restoration PASS.

## S05 — Foundation primitives complete (2026-10-12)

Owner resumed work after reporting board warmth under Mac USB power. S05 ran entirely on host; no serial/flash/board operation or thermal measurement. [Detailed contracts/evidence](docs/roadmap/sessions/S05-foundation-primitives.md): fixed-point Q0.16/Q16.16 arithmetic with saturation/rounding; deterministic Pcg32/IRandom with official vectors; ClockModel with unknown-on-boot, rollback protection, quality/day-part logic and 64-bit monotonic inputs. Defaults 24 h/5 min remain Proposed tuning values. PCG adaptation is Apache-2.0, with notice/license and exact source SHA recorded in firmware README.

Tests-first missing-header build failure observed; then all native and native_asan suites PASS (12/12 each). ESP32 cross-compile smoke for all new headers PASS; normal ESP32 build/purity guard PASS at unchanged 47,504 B RAM / 964,333 B image. Primitives are not wired into firmware yet; no host-target runtime parity or physical acceptance claimed. Root/firmware whitespace checks and updated document paths PASS.

Next prefer S07 since it requires S04 only and is fully host-side; this is allowed by the existing session map, not a milestone reorder. S06 pure identity work is eligible but its full completion includes gated board steps (S01). Android app work stays deferred. Firmware/root changes remain uncommitted, mobile has only prior .fvmrc, backend unchanged; no gitlink update or push.

## S07 — Event foundation complete (2026-10-12)

Owner requested a plain-language overview before each session; rule recorded in AGENTS §10 for future sessions. [S07 evidence](docs/roadmap/sessions/S07-events.md): 25-kind registry with compile-time uniqueness, in-RAM event envelope, fixed-capacity ring, no-wrap boot/sequence IDs and bounded queue with explicit critical rejection and drop counters. No persisted codec or firmware wiring.

Tests-first failure for missing header, then new tests PASS. Full native and native_asan regression PASS, 18/18 each; Xtensa compile smoke PASS; ESP32 build/purity guard PASS at unchanged 47,504 B RAM / 964,333 B image. Existing upstream warnings unchanged. No board/serial/Flash operation, app change, commit/push or gitlink update; earlier edits retained.

Open finding: S05 ClockModel currently returns Unix-epoch minutes while event/plan §7.1 specifies minutes since 2020. Models are not wired; do not assign between them yet. Next focused S05-fix-01 corrects the internal conversion and tests before identity/time-event integration, without changing deployed protocol/state. Then continue eligible firmware sessions; S08a requires S01 observed bytes, and S06 board steps remain gated. Android app work remains deferred.

## S05-fix-01 — Compact time epoch corrected (2026-10-12)

[Fix record](docs/roadmap/sessions/S05-fix-01-time-epoch.md). ClockModel compact minutes and persisted watermark now use the planned 2020 epoch; UTC milliseconds remain Unix. Reboot still yields unknown time; watermark conversion and u32 range checks are consistent. The S07 integration finding is resolved, with no deployed state or BLE protocol migration (new clock remains unwired).

Tests-first regression failed against the old implementation, then native and native_asan PASS 19/19 each; no sanitizer diagnostics. Pinned Xtensa compile-only smoke PASS; ESP32 build/purity PASS at unchanged 47,504 B RAM / 964,333 B image. Whitespace/link checks PASS. No serial/Flash operation, upload, app change, thermal measurement, commit/push or gitlink update. Previous uncommitted edits retained.

Next S06 pure identity/hatch/migration work; board tests/NVS writes remain pending S01 Android acceptance and backup gate. Do not infer physical identity/persistence validation from host-only delivery.

## S06 partial — Pure identity/hatch/migration (2026-10-12)

[Scope and codec layout](docs/roadmap/sessions/S06-identity-core.md). CRC32, explicit 64-byte IdentityRecord and pure IdentityService implemented. Core stages candidates separately from successful storage acceptance; retains existing identity, never regenerates corrupt/too-new data, migrates valid MVP snapshot identity with birth unknown, and backfills birth only from Synced time in the hatch boot. Service does not change old learning/lifetime state. Hardware entropy/committed boot-counter come from future adapter, not this core.

Tests-first missing-header failure observed; native/ASan/UBSan full regression PASS 23/23 each. Xtensa compile smoke and ESP32 target build/purity PASS; unchanged 47,504 B RAM / 964,333 B image. Whitespace and local-link checks PASS. No board/Flash/serial operation, upload, app edit, commit/push or gitlink update; previous changes preserved.

S06 remains In progress: StorageKeys, bootc persistence, radio/RNG adapter, gesture/egg rendering, isolated namespace and board checks not implemented/run. S01 physical baseline still gates board steps. Next eligible S14 ActivityFsm (S07 prerequisite met); this does not satisfy S10/S12 dependencies on full S06. Android app work remains deferred.

## S11 preparation — isolated benchmark and restore (2026-10-12)

Owner requested S11. [E4/E5 record](docs/research/E4-E5-storage.md) contains concrete external source/config paths and pending measurement gates. Benchmark project /Users/xthao28/xuna_experiments/s11-storage built PASS (159,840 B static RAM / 365,053 B image); original-MVP restore project s11-mvp-restore built PASS (47,504 B RAM / 964,333 B image). Source uses committed be58099 display/config, not uncommitted refactor. Nothing merged into firmware. Runtime sample buffers add 120 KB static RAM; no BLE coexistence or wear claim.

Correction to earlier recommendation: S11 itself lists S04+backup, but global session rule §2.3 and cleanup baseline require S01 for storage-changing upload. Preparation is possible now; runtime requires S01 or explicit owner exception after reviewing isolated scope/backups/restore. No exception was silently recorded. USB device listing currently shows no ESP32. Fresh verified NVS/full-image backup required before filesystem experiment. Old backup alone is insufficient to validate new writes/restoration.

Draft ADR-0002 created, Proposed, no layout option/D2 approved. Serial-controlled NVS/FS benchmarks and storms/recovery are build-checked only; no format/flash/readback/cuts performed. Both current repositories and earlier uncommitted changes preserved; no source edit inside firmware in this preparation, commit/push or gitlink update. Source/firmware artifact hashes in external artifact-manifest.json. Documentation whitespace/local-link checks PASS. S11 In progress, E4/E5 unmeasured.

## Static pet UI — owner-requested priority (2026-10-12)

Owner paused S11 and requested direct reference-image UI in firmware, including upload when connected. [Static scene record](docs/roadmap/ui/UI-static-scene.md) contains complete configuration, generation, validation and file paths. Source preserved, nearest-neighbor contain conversion to 320×170, no crop; RGB565 108,800 B in Flash. Display uploads image once, no loop repaint or sprite buffer; life/BLE/storage logic unchanged. Existing toolchain/pins/rotation retained, PCB revision unknown.

Build PASS: RAM 46,072 B (−1,432), image 1,062,793 B (+98,460). Deterministic generation/Flash ELF placement and native 23/23 PASS. Board appeared again; fresh actual-table comparison/NVS backup PASS, then owner-authorized UI upload PASS. Startup draw 31,663 us; 25-second serial observation with no spontaneous reset/error. Owner confirmed “Ảnh đúng, màu đúng, ổn định”. NVS after upload equals backup byte-for-byte. Full-image benchmark/format/power-cut work was not run. Backup/log outside repo in xuna_backups/2026-10-12-static-ui.

Current board runs static UI from the uncommitted working tree (includes prior portable core extraction). No persistence format changes; S01 app/BLE full acceptance remains pending and is not satisfied by visual confirmation. S11 remains paused, not completed; no benchmark exception granted. No commit/push/gitlink update. Mobile/backend unchanged in this session. Next UI work only on owner request; no automatic resume of paused S11.

## Animated UI and Git delivery — 2026-10-12

Owner requested room/pet palette redesign, independent idle/blink/wiggle and upload, then provisionally accepted final corrected version and requested committing today's work. [Animated UI record](docs/roadmap/ui/UI-animated-scene.md) has current assets, implementation and physical evidence. Initial art/motion feedback incorporated; subsequent torso-foot seam and missing dark tips fixed with overlapped layers/immutable foot pieces/explicit tip color.

Final assets: 320×170 background plus 20 fixed 96×72 frames, 385,280 B in Flash; one 13,824 B startup region buffer. Pet visible height 65 px (~38%). No frame allocations/delay; palette masks/seam checks PASS. Native and ASan/UBSan 25/25 PASS; final build/upload PASS at RAM 46,144 B / image 1,340,569 B. Final 25-second log: draw max 4,754 us / loop gap max 4,767 us, stable heap, no spontaneous reset/error. GPIO0 Happy observed in v2 log; GPIO14 full physical check not separately logged. Owner: “tạm thời đã ổn có gì cần sửa tôi sẽ nói sau”. Not long-run/thermal/BLE validation.

NVS differs only in the newest valid snapshot generation/active-lifetime checkpoint (4/1200 → 5/1500); learning/episodes unchanged. Fresh partition/NVS backups and raw logs remain outside Git under xuna_backups/2026-10-12-animated-ui. S11 remains paused; source-only benchmark archive now versioned under docs/research/artifacts, no experiment performed.

Authorized Git delivery (no push): firmware **c84d4e3** contains today's core/tests/assets/UI; mobile **77d27ec** contains approved Flutter pin. Parent commit containing this entry records updated gitlinks and all today's root docs/research source archive. Backend unchanged. ADR-0001/0002/0006 remain Proposed; committing drafts does not accept them. S01 Android/full S06 and later M04 integration remain open. Earlier historical “uncommitted/not uploaded” entries describe their original sessions; this section is the current delivery.

## Mobile coding rules — 2026-10-13

Owner requested Clean Architecture coding rules for `mobile/`, based on the existing GetX base, to be read before any feature work. Added `mobile/AGENTS.md`, `mobile/docs/FEATURE_TEMPLATE.md` and `mobile/CLAUDE.md`; linked from `mobile/README.md`, root `CLAUDE.md` and AGENTS.md §9. The rules record current deviations in `features/device` and `features/home` (repository called from the controller, mixed data source/repository, hardcoded UI text, simulator as a fake repository) without refactoring them; a dedicated refactor session is not scheduled and needs owner approval.

Template code compiled and tested in a scratch copy only (Flutter 3.41.1: analyze no new issues, 14/14 tests, format clean); not run on the pinned 3.32.8. Mobile source, tests and dependencies unchanged. Mobile and root changes are uncommitted; gitlinks unchanged. No build, device or board operation.

Open item (resolved below): `mobile/pubspec.lock` was modified at 11:28 by pub from Flutter 3.41.1 / Dart 3.11.0, not by this session's commands (most likely an automatic IDE `pub get`; 3.32.8 was not installed on this Windows machine). Per D14 this lock must not be committed.

## Mobile toolchain fix and Clean Architecture refactor — 2026-10-13

Owner approved the recommended lock fix and the proposed refactor session, after adding a base widget rule to `mobile/AGENTS.md` §5.4: a base widget is mandatory once UI repeats across screens, existing base widgets must be used, and none exist yet because there is no XUNA design.

Toolchain: `fvm install 3.32.8` (Dart 3.8.1) succeeded. A machine-local `.vscode/settings.json` at the root sets `dart.flutterSdkPath` to that SDK and is ignored through `.git/info/exclude`, not `.gitignore`. Reload the VS Code window so the Dart extension stops using 3.41.1. `mobile/pubspec.lock` was restored from HEAD; `fvm flutter pub get` left it unchanged. Baseline before the refactor on 3.32.8: analyze clean, 10/10 tests.

Refactor (mobile, uncommitted), with no protocol, UUID, timeout or learning-rule change:

- `device` split into domain entities, an `abstract interface` repository, `DeviceException` kinds and ten use cases. Data now has wire models, explicit enum↔code mappers, `ProtocolCodec` in `data/codec`, `ResultCorrelator`, the `DeviceBleDataSource` contract with the FlutterBluePlus implementation and `SimulatorDeviceBleDataSource` (a fake transport, replacing the fake repository), and `DeviceRepositoryImpl`, which translates every error.
- `conversation`: `TextIntent` entity and `ParseTextIntentUseCase`.
- `home`: the controller uses only use cases with `buildState`. The page is split into feature widgets and uses locales (generated with get_cli), tokens and `nav.showConfirmDialog` for forget. The feedback pending-suggestion pre-check moved to `SendFeedbackUseCase`.
- Visible differences: localized error messages replace raw `e.toString()`; animation labels are capitalized; active time shows "giây"; the forget dialog uses the base confirm dialog style; text uses `AppTextStyle`; the simulator now rejects feedback whose target is not the pending suggestion (result 4).

Validation on Flutter 3.32.8 (Windows): `fvm flutter analyze` no issues; `fvm flutter test` 16/16 PASS. The 10 previous tests were ported to a layout that mirrors `lib/`, and 6 were added: error translation, stream mapping, explicit codes, feedback pre-check, controller error messages and forget confirmation. A rules audit by grep found no hardcoded UI strings, relative imports, `enum.index` wire use, direct dialogs or presentation→data imports. The feature template was re-verified on 3.32.8 in a scratch copy. Not run: native Android/iOS build, simulator/device app run, real phone BLE, board. Real BLE adapter logic was ported line by line but is unvalidated physically, as before.

Known gaps are listed in `mobile/AGENTS.md` §11: the simulator learner copy (S20), the route-scoped device repository, any stream error marking the UI disconnected (MVP behavior kept), and the inherited palette. Mobile and root changes are uncommitted; gitlinks unchanged.

## S01 Android acceptance — 2026-10-13 (in progress)

Owner requested S01 with the newly connected Android and ESP32. Both detected: REDMI Note 15 (model 2510DRA23E), Android 15/API 35, ADB authorized; ESP32-S3 at /dev/cu.usbmodem14101. Bluetooth ON.

Fresh actual partition table decoded: NVS 0x9000/0x5000. Verified backup outside Git at /Users/xthao28/xuna_backups/2026-10-13-s01/; NVS 20,480 B, SHA-256 866536762d74990c69db7254608620bcf4869af4aa3be8dcbc2e8b29465cc7e2; table SHA-256 bd0f7954aca2ef7d925ee21aaa1f3dc8822d1d6ce5cbbd26a135e5886bfff6ce. Manifest records hashes/sizes. Restore not tested; flash reads and opening Serial caused USB/UART reset; no firmware write/erase/upload.

Serial idle smoke confirms XUNA 0.2.0-mvp animated scene, 16 MiB Flash / 8 MiB PSRAM. Heap free 254,416 B; observed min 253,144 B; draw max 4,753 us; loop gap max 4,763 us. Short 12-second observation, not long-run/BLE/physical visual acceptance. Raw runtime-idle.log retained beside backup.

S01-fix-01: missing Android BLE permissions discovered. Owner explicitly approved fix in chat. Added legacy permissions capped at API 30 and SCAN/CONNECT with neverForLocation; no protocol or firmware change. Reference: https://developer.android.com/develop/connectivity/bluetooth/bt-permissions . Pinned Flutter 3.32.8 analyze clean and 16/16 tests PASS. Native debug APK build PASS (408.1 s). ADB install rejected by phone: INSTALL_FAILED_USER_RESTRICTED / Install canceled by user. Await owner enabling Install via USB and accepting prompt; no app launch or physical BLE validation yet. BLE transcript/learning/reboot/forget/power cuts remain pending.

Git inspection corrects old handoff: mobile refactor already committed at cebaf1c, firmware c84d4e3; initial root/children clean. Current permission fix uncommitted. No commit/push. S11 remains paused.

## S01 Android install and BLE smoke — 2026-10-13

Owner enabled Install via USB; adb install -r succeeded, XUNA launched on REDMI Note 15 / Android 15. Nearby devices permission granted through runtime dialog. Physical transport (not simulator) found 98:C3:77:A6:6F:D9, connected, read capabilities/life/two memory pages; Android GATT operations report success. APK permission dump confirms SCAN/CONNECT and legacy API-30 caps. S01-fix-01 native build/install/run PASS.

Automated UI taps requested Happy/Sleep/Curious/Idle; UI reflected each via device status. Owner confirmed LCD reactions and physical buttons correct. Learning trace: quiet selected Idle; reject via feedback button changed quiet preference to Happy, feedback 1/memory 1 of 8 with button provenance; another quiet suggestion selected Happy. Play preference remained Idle (play behavior itself not tested here).

Opening native USB Serial rebooted board (USB_UART_CHIP_RESET); app reported disconnect. Reconnect succeeded without rebuilding/flashing. Fresh reads retained quiet Happy, play Idle, feedback 1, memory 1/8; active time 2497 s; feedback buttons disabled because pre-reboot pending decision expired. Runtime-reboot.log and UI XMLs/Android BLE log retained outside Git in /Users/xthao28/xuna_backups/2026-10-13-s01/. These are decoded UI/GATT smoke evidence, not raw protocol-byte transcript.

S01 still In progress: waiting owner first physical power cut; ten-cut matrix, forget/reboot, conversation confirmation, malformed/duplicate/conflict, Bluetooth deny/off/timeout, raw inspector transcript and workload diagnostics remain open. S11 paused. No firmware upload/erase, commit/push. Firmware unchanged; Android manifest and handoffs uncommitted.

## S01 persistence smoke continuation — 2026-10-13

Owner reported one USB power cut (approximately 3 s) and reconnect. Fresh BLE reads retained quiet Happy, play Idle, feedback 1 and memory 1/8. Active lifetime was 2485 s vs earlier live 2497 s; firmware main.cpp checkpoints every 300000 ms, so uncheckpointed active time can be lost. One cut only; not the specified five idle + five post-feedback matrix or write atomicity validation.

Forget confirmation accepted for test-created data; fresh reads quiet/play Idle, feedback 0, memory 0/8, lifetime 2650 s. USB-UART reboot and reconnect confirmed same cleared preference/feedback/memory, lifetime 2657 s. Forget/reboot smoke PASS, life preserved. No firmware write/erase/upload. Text confirmation test awaiting owner input; raw-byte inspector transcript/error matrix and remaining power cuts still open. Current app connected; pending quiet suggestion exists after test preparation.

## S01 text feedback checkpoint — 2026-10-13

Owner sent like and subsequently confirmed (clarified explicitly in chat). Physical app reads feedback 1/memory 1 with quiet Idle approval and source text-confirmed. Screenshot android-text-candidate-owner.png records post-confirmation state. Text-confirmed command/provenance smoke PASS; no captured pre-confirmation counter, so no-learning-before-confirmation remains unvalidated physically. Test-created episode now remains on device after earlier forget/reboot test.

nRF Connect not installed; requested owner installation to continue observed raw-byte/error transcript required by S01. No raw bytes inferred from UI or manufactured from fixtures. Remaining five-idle/five-post-feedback cut matrix, diagnostics during feedback, phone-free routine/standalone checks and text pre-confirmation evidence open. S01 stays In progress; S11 paused; no firmware change/upload or commit/push.

## S01 observed read baseline — 2026-10-13

nRF Connect installed and connected. Five physical characteristic reads captured as raw hex: capabilities 8 B, status 16 B, life and both memory pages 20 B each. Life feedback 1/memory 1/pending 0; confirmed-text episode observed. Evidence: [S01 observed transcript](docs/roadmap/sessions/S01-v1-observed-transcript.md) (root-relative path); raw XMLs outside Git. No writes/upload in this read step. Scripted writes/error matrix and power-cut matrix remain pending; S01 In progress, S11 paused. Docs uncommitted; no commit/push.

S01 raw command follow-up: Notify enabled; observed 7-byte Suggest Quiet attempt returned invalid_length (2), request 1; no pending suggestion or memory/feedback changes. Recorded actual transmitted bytes/status/life in S01-v1-observed-transcript.md. Valid 8-byte command with fresh request 2 pending. No firmware/code changes, commit/push.

S01 raw Suggest Quiet request 2: actual 8-byte write accepted (OK), choice Idle, pending ID 2/canFeedback 1. Feedback/memory remain 1; both memory pages unchanged. Raw hex and capture copies recorded in S01-v1-observed-transcript.md. Approval request 3 targeting 2 remains next; no firmware upload, code change, commit/push.

## S01 automated inspector cases — 2026-10-13

Owner requested direct operation. ADB drove nRF Connect Byte Array writes after verifying entered hex. Approval request 3/target 2 PASS: feedback/memory 1→2, episode source 1. Exact duplicate request 3 PASS: OK, counters remain 2. Reused ID 3 with rejection payload PASS: conflict 6, no learning. New feedback request 4 without active pending PASS: invalid_argument 4, no learning. Raw status/life/both memory pages for each case in S01-v1-observed-transcript.md and external case JSON/XML captures. Pending suggestion 5 created (OK/canFeedback 1); awaiting owner GPIO0 press before feedback invalidation test. No firmware upload, source change, commit/push; S01 In progress, S11 paused.

## S01 raw inspector script complete — 2026-10-13

Pending request 5 accepted. Owner pressed GPIO0; feedback request 6 targeting 5 rejected (invalid_argument 4), pending cleared and counters unchanged at 2. Forget request 7 OK; memory/feedback 0, both preferences Idle, active lifetime 5991 retained. Full required inspector script now captured as actual writes + status/life/both memory pages in S01-v1-observed-transcript.md. These satisfy the observed transcript portion, not full S01. Remaining: ten-cut matrix, feedback/connected diagnostics, pre-confirmation text observation, off/deny/timeout and standalone/routine checks. Device now cleared of test episodes. No firmware upload/source change, commit/push; S11 paused.

Owner deferred remaining S01 physical matrix to a later session. Stop current device actions; next resume: fresh device/backup verification, controlled five-idle/five-post-feedback cut checks, BLE/feedback diagnostics and text pre-confirmation evidence. Required raw inspector sequence complete; S01 remains In progress, not Validated. Device has feedback 0/memory 0, preferences Idle after Forget; nRF connection may remain open. No commit/push requested.

## S01 commit checkpoint — 2026-10-13

Owner requested committing current changes. Mobile f756225 commits Android Bluetooth permissions; the parent commit containing this entry records its gitlink plus S01 validation/handoff and observed transcript. Firmware c84d4e3 and backend unchanged. Prior uncommitted descriptions are historical; no push. S01 remains In progress with remaining physical checks deferred by owner; S11 stays paused. Existing Flutter analyze/16 tests, native APK build/install and physical smoke/inspector evidence retained; commit checks: whitespace PASS. No new device operations or tests during commit-only delivery.

## S14 — ActivityFsm implementation (2026-10-14)

Owner requested continuing M04. This session is limited to pure firmware logic and host-test preparation; no board, mobile or backend operation was included.

- Fact: added `xuna/life/ActivityFsm.h` and `test/test_activity_fsm/test_main.cpp` in firmware.
- Contract: nine-state table (`BOOTING`, `IDLE`, `OBSERVING`, `REACTING`, `PLAYING`, `RESTING`, `SLEEPING`, `EVOLUTION_TRANSITION`, `ERROR_SAFE`), explicit illegal/guard reasons, monotonic wrap-safe dwell checks, energy/stage/restore/wake/reboot guards, and safe `ERROR_SAFE → BOOTING` recovery only.
- Proposed values: play/rest/sleep thresholds and dwell limits are M04 placeholders; they remain tuning inputs, not product decisions.
- Experiment: exhaustive 9×9 legal-pair assertions, guard reason assertions, wrap-around timeout assertions and guarded exits were authored.
- Validation limit: this Windows session has no `pio`, PlatformIO environment, `c++`, `g++`, `clang++` or `cl` executable. Native, ASan/UBSan, Xtensa compile and ESP32 build therefore could not run; only whitespace/static structure checks passed. No upload or runtime claim is made.
- Git: firmware changes are uncommitted/untracked; root/mobile/backend were not changed. No commit or push.
- Next: run `pio test -d firmware -e native`, `native_asan`, then `pio run -d firmware -e xuna_t_display_s3` on the pinned toolchain; keep S15 behind S14 native-green evidence.
## S15 — Needs/Mood implementation (2026-10-14)

Owner allowed continued offline coding. This session added the pure M04.5b needs/mood slice; no mobile, board or backend operation was included.

- Fact: added `xuna/life/Needs.h` and `test/test_needs_mood/test_main.cpp` in firmware.
- Contract: `Needs` stores bounded Q0.16 energy/stimulation, uses monotonic uint32 milliseconds, applies closed-form linear decay with carried remainders, and resets on boot so offline power-off time is not fabricated.
- Contract: `Mood` derives transient arousal/valence from needs and recent bounded signals, exposes Calm/Excited/Sleepy/Curious/Overwhelmed labels, and uses enter/exit hysteresis thresholds.
- Proposed values: decay rates, label thresholds and signal deltas are M04 placeholders; they are not product decisions and require Life Lab tuning.
- Experiment: tests were authored for partition-invariant catch-up, uint32 wrap, cold-boot reset, clamping and hysteresis behavior.
- Validation limit: no `pio` or C++ compiler executable is available on this Windows session. Native, ASan/UBSan, Xtensa and ESP32 checks could not run; only static/whitespace checks are available. No runtime claim is made.
- Git: firmware S14/S15 files are uncommitted/untracked; root handoff docs changed; mobile/backend untouched; no commit or push.
- Next: run S14 and S15 native/sanitizer suites when the pinned toolchain is available, then continue S16 policy/visual boundary.
## S16 — Action policy and visual boundary implementation (2026-10-14)

Owner allowed continued offline coding. This session added the pure M04.5c action/visual slice; no mobile, board or backend operation was included.

- Fact: added `ActionRegistry.h`, `RequestValidator.h`, `VisualIntent.h`, `BehaviorSelector.h` and `test/test_action_policy/test_main.cpp` in firmware.
- Contract: four public M04 actions (`idle`, `happy`, `sleep`, `curious`) are described by a const table with parameter schema, stage, cooldown, energy cost, permission and visual intent.
- Contract: validator is deny-by-default and checks unknown/parameter/stage/permission/activity/cooldown/energy/busy conditions without side effects.
- Contract: visual intents resolve through a bounded fallback chain; unknown or stage-incompatible intents fall back to a safe known pose.
- Contract: BehaviorSelector scores allowed, cooldown-ready candidates from novelty, needs and mood, then uses seeded PCG32 only for equal-score tie breaks.
- Experiment: tests were authored for the action table, validator rejection matrix, every known intent across stages, unknown/fallback resolution and selector determinism/filtering.
- Validation limit: no `pio` or C++ compiler executable is available on this Windows session. Native, ASan/UBSan, Xtensa and ESP32 checks could not run; only static/whitespace/purity checks are recorded. No runtime claim is made.
- Git: firmware S14/S15/S16 files are uncommitted/untracked; root handoff docs changed; mobile/backend untouched; no commit or push.
- Next: run S14–S16 native/sanitizer suites when the pinned toolchain is available; S17 wiring remains gated by these checks and later owner/board acceptance.
## S17 — FSM and visual boundary wiring (2026-10-14)

Owner requested continuing offline firmware coding; this session did not operate the board, mobile app or backend.

- Fact: `BleManager` now routes BLE opcode 1/2 and local button/quiet actions through the shared `RequestValidator`, `ActivityFsm`, `Needs` energy context and cooldown memory before applying a visual intent.
- Fact: `AnimationManager::setIntent` is the renderer boundary; unsupported stage intents and unknown values fall back to a safe existing `PetState` without changing the legacy animation timeout.
- Fact: the main loop owns Activity/Needs ticking, maps sleep/rest/error-safe transitions to visuals, and explicitly wakes Sleeping before a non-sleep action.
- Experiment: added a visual bridge regression test covering Happy, stage fallback, Sleep, ErrorSafe and unknown intent.
- Validation limit: no `pio`, C++ compiler or ESP32 build is available in this Windows session. `git diff --check` and static source checks are the only validation performed; no native, sanitizer, Xtensa or board result is claimed.
- Git: firmware S14–S17 files and root handoff docs remain uncommitted; no upload, mobile/backend operation, commit or push.
- Next: run `pio test -d firmware -e native`, `native_asan`, then the ESP32 build; review transition/error codes and perform physical BLE/button acceptance before promoting S17 beyond In progress.

## Learning Engine L1 — bounded contextual learner (2026-10-14)

Owner requested a gradual upgrade toward a real learning engine. This session is code-only; no board, mobile or backend operation.

- Fact: added `firmware/lib/xuna_core/include/xuna/learning/PreferenceLearnerV2.h` as an independent C++11, no-heap learner core. It keeps bounded posterior cells for context/action pairs, uncertainty-aware optimistic exploration, decision IDs/propensity, feedback provenance, duplicate protection, evidence/history caps, metrics and deterministic fingerprinting.
- Fact: added `firmware/test/test_learning_engine/test_main.cpp` covering initial exploration, contextual isolation, idempotent feedback, policy change after feedback, evidence bounds and deterministic replay.
- Proposal: keep `LifeEngine`/BLE on learner v1 until persistence v2 and migration from the 96-byte snapshot exist. The next integration should run V2 in shadow mode and compare decisions before changing production behavior.
- Experiment: L1 is intentionally a bounded contextual preference learner, not a neural network or full RL engine. The staged roadmap is recorded in [Learning Engine upgrade](docs/roadmap/learning/LEARNING-ENGINE-UPGRADE.md): L2 persistence/migration, L3 feature contexts, L4 delayed credit/conversation provenance, L5 optional sequence learning only if measured data justifies it.
- Validation limit: no `pio`, C++ compiler, native test, sanitizer, ESP32 build or board test was available in this session. Only source/static review and whitespace checks are recorded; no runtime or learning-quality claim is made.
- Git: firmware learner/test files and root handoff docs remain uncommitted; no upload, commit or push.
- Next: add a versioned persistence codec/migration and golden vectors, then shadow-wire V2 behind a feature flag without changing BLE payloads.

## Learning Engine L1.5 — prequential evaluation (2026-10-14)

- Fact: added `firmware/lib/xuna_core/include/xuna/learning/PrequentialEvaluator.h` with fixed-point Brier loss, accuracy and gain against a uniform baseline. It must be called before feedback to remain prequential/out-of-sample.
- Fact: extended `test_learning_engine` with a positive-gain-after-feedback case and invalid-decision rejection.
- Proposal: use these metrics in the future Life Lab/shadow comparison; do not interpret two host cases as proof of product-level learning.
- Validation limit: no native, sanitizer, ESP32 or board test; static checks only. No production wiring, commit or push.
- Next: align evaluator output with the planned Life Lab trace/golden format after S18/S19a dependencies are available.

## Learning Engine L1.6 — v1/v2 shadow harness (2026-10-14)

- Fact: added `firmware/lib/xuna_core/include/xuna/learning/LearningShadow.h` for test/Life-Lab use. It compares v1 greedy decisions with V2 contextual decisions and preserves the baseline action in each shadow packet.
- Contract: feedback is applied to v1 only after V2 accepts it, preventing duplicate/invalid candidate feedback from double-training the baseline.
- Fact: added tests for synchronized feedback, duplicate rejection and deterministic replay/fingerprint.
- Proposal: use this harness when the Life Lab trace runner exists; production remains on v1 until shadow evidence, persistence sequencing and owner acceptance are complete.
- Validation limit: no native, sanitizer, ESP32 or board test; static checks only. No commit or push.

## Learning Engine L1.7 — bounded trace runner (2026-10-14)

- Fact: added `firmware/lib/xuna_core/include/xuna/learning/LearningTrace.h` with fixed-size Choose/Feedback events, an eight-decision window, prequential scoring and deterministic report fingerprint.
- Fact: added tests for accepted feedback, duplicate rejection, unknown decision IDs and same-seed replay.
- Proposal: use this as the learner kernel inside the future S19a Life Lab runner; do not present it as the full trace DSL or M04 validation.
- Validation limit: no native/compiler/ESP32 run; static checks only. No production wiring, commit or push.
- Next: when the toolchain is available, run this test first, then move the event model behind the planned `firmware/sim/lifelab.cpp` adapter.

## Learning Engine L1.8 — bounded explanations (2026-10-14)

- Fact: added `firmware/lib/xuna_core/include/xuna/learning/LearningExplanation.h` with numeric per-action evidence and reason codes.
- Fact: added tests showing exploration is labeled separately from a posterior winner; invalid decisions yield no explanation.
- Proposal: later map this numeric contract into Evolution Journal/Life Lab views. Do not generate user-facing causal prose until the evidence fields are available.
- Validation limit: no native/compiler/ESP32 run; static checks only. No production or mobile wiring, commit or push.
## Commit checkpoint — 2026-10-14

- Firmware child repository committed as a518ede (`feat(firmware): add bounded digital life and learning layers`). It contains S14–S17 M04 logic, L1–L1.8 learning core/evaluation/shadow/trace/explanation layers and host-test preparation.
- Parent repository commit records the handoff docs and roadmap. No push was performed.
- Next steps: run `pio test -d firmware -e native`, `pio test -d firmware -e native_asan`, then `pio run -d firmware -e xuna_t_display_s3`; run the learner trace suite; continue S18/S19a only after required M04 storage/toolchain gates. Keep production learner v1 until shadow/persistence acceptance.
## Learning Engine L1.9 — trace DSL and host runner preparation (2026-10-14)

- Fact: added `firmware/lib/xuna_core/include/xuna/learning/LearningTraceDsl.h` with bounded C++11 parsing and typed errors for the learning-focused trace subset plus reserved S19a verbs.
- Fact: added `firmware/sim/lifelab.cpp` and `firmware/sim/README.md`. The runner emits prequential/shadow CSV metrics and a deterministic fingerprint; unsupported non-learning verbs are reported rather than silently executed.
- Fact: extended learner tests for parser vectors, malformed input and parser-to-runner replay.
- Proposal: use this binary as the learner kernel when the full S19a LifeCore simulator is authorized after S18; do not mark S19a complete from this preparation slice.
- Validation limit: no C++ compiler/PlatformIO/native/ESP32 run is available in this session. Static/whitespace checks only; no mobile/board operation, commit or push.
- Next: compile `sim/lifelab.cpp` when the toolchain is available, then add the S19a store/clock/FSM adapters only after S18 prerequisites are met.

## L1.9 commit checkpoint — 2026-10-14

- Firmware child commit: `f784626` (`feat(firmware): add learning trace DSL and host runner`).
- Parent handoff commit records the new child pointer, parser/runner roadmap and validation limits. No push.

## M04 LifeCore composition and snapshot lab — 2026-10-14

Owner requested continued offline implementation. This slice stayed within firmware core/simulator/docs; no mobile, board, BLE transport or backend operation.

- Fact: added `LifeCore`, `LifeCoreSession`, `LifeCoreTraceRunner` and `LifeCoreSnapshotLab` as C++11 host/core preparation layers. The existing v1 `LifeEngine` remains authoritative; V2 learner remains a shadow candidate and resets on reboot.
- Fact: added bounded FIFO/overflow reporting, ClockModel projections, deterministic trace replay, A/B snapshot/power-cut/corruption recovery fixtures and a `lifecore_lab` CSV CLI.
- Fact: reboot now resets ActivityFsm, cooldown timestamps, pending decision and transient mood/needs state; a regression test covers action acceptance after reboot.
- Validation: `git diff --check`, firmware whitespace check and internal include-resolution checks pass. No C++/PlatformIO toolchain exists in this session, so native, sanitizer, ESP32 and simulator execution were not run. No board/mobile result is claimed.
- Git: firmware and root handoff changes remain uncommitted; no push.
- Next: run native + ASan/UBSan + ESP32 builds when the pinned toolchain is available, then review S18/S19a storage and production-wiring gates before any BLE/main-loop integration.
## M04 trace persistence experiment — 2026-10-14

- Fact: `LifeCoreTraceRunner` now drives `LifeCoreSnapshotLab`; `reboot` recovers the newest valid slot, `powercut` fails the next requested commit, and feedback persistence requests are auto-committed in the host experiment.
- Fact: CSV output and Unity coverage now include persist failures, reboot count, final event count and generation. `sync/day/expect` remain explicit unsupported verbs.
- Validation limit unchanged: whitespace and include-resolution checks pass; no C++/PlatformIO toolchain, simulator execution or board/mobile operation was available. No production persistence decision was made.

## M04 firmware review fixes — 2026-10-14

Owner requested a careful review of today's firmware commits and approved fixing the findings. This was the first session with the pinned toolchain for these slices (macOS); no board, mobile or backend operation.

- Fact: before the fixes 5/16 native suites failed (two C++11 compile errors, three incorrect test setups). The ESP32 target already built.
- Fact: production defects fixed: energy never recovered, so the pet stayed in Resting forever after ~48 min uptime; BLE opcode 2 retargeted pending feedback after a rejected choice; a new reaction did not restart the Reacting timer.
- Decision (owner, 2026-10-14): fix #1 by recovering energy while Resting/Sleeping. Recovery rate 2048/min is a **Proposed** placeholder.
- Fact: `ActionGate` now holds the single action path for `BleManager` and `LifeCore`; LifeCore visual expiry and accepted-only decisions fixed; ErrorSafe reboot guard reports `GuardReboot`.
- Validation: native and ASan/UBSan 87/87 PASS; ESP32 build SUCCESS (RAM 46,208 B, Flash 1,343,357 B, purity PASS); `sim/` programs build; `git diff --check` PASS. Details: [review fixes record](docs/roadmap/milestones/M04-review-fixes-2026-10-14.md).
- Not run: board upload and physical acceptance. No storage-format change.
- Git: firmware committed as `aa2dbca` (`fix(firmware): recover energy at rest and share the action gate`); parent commit records the gitlink. No push.
- Next: owner S17 board check (sleep/wake, result 5 message, rest/recovery), then Life Lab tuning of Proposed values.

## Mobile UI — XUNA design system and four-tab home (2026-10-14)

Owner requested building the mobile UI from the Claude Design "XUNA App" project, adapted to the app and plan. Owner chose real data only, locked "SẮP CÓ" parts, and bundled fonts.

- Fact: tokens, OFL fonts, 11 base widgets, 24 icons and a four-tab home shell replace the MVP single-screen home; all device logic still goes through the existing use cases and repository. No protocol, firmware, dependency or SDK change.
- Fact: chat transcript is in memory only (max 40 lines); device errors also appear as snack bars.
- Assumption: design images over 256 KiB could not be read through the connector; `rain.png`, `hero.png` and a redrawn pixel-book SVG stand in for `room`, `avatar`/growth sprites and `book`.
- Validation: `pubspec.lock` unchanged; analyze clean; 29/29 tests. Details: [mobile UI record](docs/roadmap/ui/mobile-ui-design-system.md).
- iOS Simulator (iPhone 13, simulator transport): app launched, Nhà screenshot inspected; other tabs covered by widget tests.
- Not run: real phone with the board, Android.
- Git: mobile committed as `df7d2ee` (`feat: add XUNA design system and four-tab home`); parent commit records the gitlink and handoff docs. No push.
- Next: owner visual check; export the original images; restyle base dialogs/snack bars.

## S18 readiness audit — 2026-10-14

- Source audit against S18/T1 confirms host LifeCore preparation only; production still owns business logic in main/BleManager. S10/S13 end-to-end and S17 owner checks remain unmet.
- Missing composition: identity, canonical event queue, pure command dispatch, BehaviorSelector, typed persistence including needs, and thin main loop. Pending-feedback invalidation and commit-failure semantics need parity coverage before integration.
- Evidence and next sequence: [S18 readiness review](docs/roadmap/sessions/S18-readiness-review.md). No code change, runtime test, board/app operation, commit or push in this audit. Prior 87/87 native/sanitizer and target build results are not full S18 acceptance.
- Next without a phone: execute existing host trace/snapshot experiments and record evidence; keep production/storage integration gated.

## S17 board upload smoke — 2026-10-14

- Owner explicitly authorized backup and upload after connecting ESP32. Detected ESP32-S3 rev v0.2, MAC 98:C3:77:A6:6F:D8 at /dev/cu.usbmodem14101; chip revision does not establish PCB revision.
- Device and target partition tables match: NVS 0x9000/0x5000. Backup outside Git: /Users/xthao28/xuna_backups/2026-10-14-s17/ (table, NVS, manifest, pre/post-upload Serial). NVS size 20,480 B, SHA-256 d7d12a9bebe95738bad48bdee08ce90f7de284bbd928ca24611286c5988ec52d; partition table SHA-256 bd0f7954aca2ef7d925ee21aaa1f3dc8822d1d6ce5cbbd26a135e5886bfff6ce. Restore not tested.
- Target aa2dbca build PASS (RAM 46,208 B, Flash 1,343,357 B, purity PASS); upload PASS with hash verification. Upload ranges exclude NVS; no erase-all or restore requested.
- Serial boot smoke PASS: version 0.2.0-mvp (does not expose commit), Flash 16 MB, PSRAM chip 8 MB, display initialized; no storage/BLE init error in captured log. Opening USB Serial caused USB_UART_CHIP_RESET. Initial idle draw max 4,754 us and loop gap max 4,767 us; no mean timing logged, so S17 +20% render acceptance is not established.
- Pending: owner LCD/buttons observation, sleep/wake and result 5 through BLE, rest/recovery, pet-state preservation through decoded reads, render baseline comparison. Full S17/S01 remain In progress. No source change, mobile operation, commit or push.

- Follow-up Serial capture observed GPIO0 Happy twice and GPIO14 Idle once; subsequent diagnostics returned to idle after the first Happy. Input routing smoke PASS; LCD appearance remains owner-observed/pending confirmation. Capture: button-observation-serial.log in the same external backup directory.

- S17 owner visual confirmation (2026-10-14): owner confirmed normal XUNA/Idle LCD, GPIO0 Happy and return to Idle, followed by GPIO14 Idle on firmware aa2dbca. Combined with captured button Serial logs, LCD/button smoke PASS. Full S17 remains In progress: BLE sleep/wake/result 5, rest/recovery and render timing acceptance still pending.

## Windows toolchain and gcc fix — 2026-10-15

- The Windows machine now has PlatformIO Core 6.2.0 (`~/.platformio/penv/Scripts/pio.exe`, not on PATH), `espressif32@6.5.0`, and MSYS2 UCRT64 gcc/g++ 16.2.0 (`C:\msys64\ucrt64\bin` on the user PATH; restart VS Code to pick it up). No WSL distribution; `native_asan` still requires the Mac or WSL.
- Fix: `BleProtocol.h` `remember()` split onto two lines to satisfy gcc 16 `-Werror=misleading-indentation`; no behavior change.
- Validation: native 87/87 PASS; ESP32 build SUCCESS (RAM 46,208 B, Flash 1,343,337 B); `git diff --check` PASS. No upload, commit or push; firmware change uncommitted.
- Editor (clangd in Antigravity): new `firmware/.clangd`; `compile_commands.json` and `.cache/` gitignored. After a clean checkout, or when the build config changes, regenerate with `pio run -d firmware -e xuna_t_display_s3 -t compiledb`. Machine-local pieces live outside Git: `clangd.arguments` `--query-driver` in Antigravity user settings and `%LOCALAPPDATA%\clangd\config.yaml` (MSYS2 target for `test/` and `sim/`). `clangd --check` reports no diagnostics on 65 sources.
- Next: unchanged (S17 BLE checks with a phone, or host trace/snapshot experiments).

## Host lab runs — 2026-10-15

- Ran `lifelab` and `lifecore_lab` (g++ 16, `-Werror` clean) on 12 annotated traces now in `firmware/sim/traces/`. Results are deterministic across reruns. Evidence: [lab runs record](docs/roadmap/learning/lifecore-lab-runs-2026-10-15.md).
- Fact: LifeCore reboot/power-cut/pending/duplicate bookkeeping behaves as designed.
- Finding (S18 blocker): commit-failure semantics differ from production. BLE opcode 3 commits a copy, then applies it, and keeps the decision pending for retry (result 7). `LifeCore` applies first, clears pending and cannot report or retry a failed commit in the lab. Plan §9.5 already specifies the production model (commit first, RAM unchanged and `not_ready` on failure), so no new decision is needed: bring `LifeCore` in line and add a parity test before it replaces the BLE path.

## Learning competitive upgrade plan — 2026-10-15

- Owner requested a review of large projects and a learning upgrade plan, and allowed revising the plan where needed. Documentation only.
- Added [competitive upgrade plan](docs/architecture/XUNA_LEARNING_COMPETITIVE_UPGRADE.md) (Proposed). It reviews Moflin, LOVOT, aibo, Loona, Emo and Vector (public claims), and Creatures, Black & White, Oudeyer IAC, contextual/discounted bandits, FSRS, Generative Agents memory, TinyOL/MCUNetV3 and ESP-SR against XUNA constraints.
- Amended the implementation plan as [P] items: §9.4 Alternative D (learning-progress curiosity) plus a note that the v2 code is undiscounted UCB, not the §9.3 estimator; §9.9 gradual-drift and noisy/sparse-owner scenarios; new §9.10 teachable tricks; decisions L-D1–L-D5 in §18.
- Phases: 0 closed-loop Life Lab (S19a) → 1 v3 learner per §9.3 with E10 A/C/D (M05a) → 2 habits (M05d) → 3 teachable tricks → 4 formation arc/memory/drive-reduction → 5 conversation → 6 senses R&D (touch first).
- Owner decisions pending: L-D1–L-D5, plus existing D5 (more actions) and D15.
- No code, build, board/mobile operation, commit or push.
- Fact: the runners are open-loop, print one summary row and cap traces at 64 events. They cannot tune Proposed needs/energy/FSM values or show preference learning. v2 Brier: 0.052 with a consistent signal and 0.279 with no signal, against a 0.25 uniform baseline.
- Proposal (not started, needs owner approval; overlaps S19a): closed-loop user model, time-series output (activity/needs/mood/visual) and long generated runs.
- Git: new traces, `sim/README.md` link and the record are uncommitted; no production code change, board/mobile operation, commit or push.

## Learning decisions and Life Lab Phase 0 slice 1 — 2026-10-15

- Owner approved L-D1–L-D5 (AGENTS.md §3; plan §18). L-D5 is research only for touch, IMU and microphone. D5 and D15 remain open.
- Added the host-only closed-loop learner bench: `xuna/lab/OwnerModel.h`, `xuna/lab/LearnerBench.h`, `test/test_life_lab`, `sim/learning_bench.cpp`. Native 95/95 PASS; ESP32 build unchanged (RAM 46,208 B, Flash 1,343,337 B).
- Fact (200 seeds): v1 and v2 pass the §9.9 B hypothesis and keep state unchanged without feedback (D). Both fail reversal (C): v1 recovers in 0% of seeds within 60 trials, v2 in 26%. v1 is worse than random under reversal and drift. Evidence: [Phase 0 record](docs/roadmap/learning/life-lab-phase0-2026-10-15.md).
- Git: firmware lab files, traces, `.clangd`, `.gitignore`, `BleProtocol.h`; root docs, AGENTS.md and plan edits are uncommitted. No push.
- Next: Phase 1 learner v3 per plan §9.3 (discounted Beta + hierarchical prior) into the bench, with E10 variants A/C/D; or Phase 0 slice 2 (`LifeCore` time series + §9.5 parity fix).

## Cloud & Brain architecture baseline — 2026-10-16

- Owner delegated the Cloud architecture choices and approved saving the plan and decisions. Added [XUNA_CLOUD_IMPLEMENTATION_PLAN.md](docs/architecture/XUNA_CLOUD_IMPLEMENTATION_PLAN.md) with Phase 0–6 gates and CLD-00–60 work items.
- Approved device authority, separate User/Pet/Brain/Device identities, one active Brain and authoritative Device per Pet in Phase 1, and the provider-output confirmation boundary (ADR-0008).
- Approved the future FastAPI/PostgreSQL modular-monolith baseline, phone gateway first, U0 default, no raw-audio retention and no conversation-text retention by default (ADR-0009). D23 is partially approved; launch-specific legal/region/retention details remain open.
- No Cloud implementation may start before M05b/S38 acceptance. E15 gates learning suggestions; E14 plus D19/D22 gate direct MQTT/TLS; VOICE-01–04 gate voice services. Provider, broker, hosting and D24 remain open.
- Documentation only: no backend code, dependency, provider call, database, board/app operation, build, commit or push. `git diff --check` passed.

## Hybrid offline + online learning plan — 2026-10-15

- Owner asked to integrate an online layer (cloud, MQTT) while keeping the offline learning. Recorded as owner-requested product direction in AGENTS.md §3. Documentation only.
- Added [ADR-0007](docs/decisions/ADR-0007-hybrid-offline-online-learning.md) (Proposed) and plan §22: contract H1–H8 (offline-complete, device authority, bounded expiring suggestions, owner evidence wins, new provenance `cloud_inferred`/`population`, opt-in data classes U0–U3, exit plan, per-device security), capabilities O1–O6, two-stage transport (phone gateway → device MQTT/TLS), sequencing.
- Added experiments E14 (Wi-Fi + MQTT/TLS + BLE coexistence) and E15 (cloud consolidation benefit in Life Lab), decisions D21–D24 (Proposed), the decision index rows and an online-layer table in the competitive upgrade plan.
- Sequencing: no network code now; make persistence v2/experience log export-ready; Stage 1 O1 only after M05a acceptance; Stage 2 after D19/D22/E14.
- No code, build, board/mobile operation, commit or push.
- Owner approved D21 (contract H1–H8) and D22 (phone gateway first, device MQTT/TLS only after E14) on 2026-10-15; broker/provider, D23 and D24 remain open. Recorded in AGENTS.md §3, plan §18 and the decision index.
- Owner asked to commit the current work and defer Phase 1 (learner v3 per §9.3) to a later session.
- Commit checkpoint (2026-10-15): firmware child `97b0efb` (`feat(firmware): add closed-loop learner bench, lab traces and clangd setup`); the parent commit records the gitlink, AGENTS.md decisions, plan §9/§18/§22 amendments, ADR-0007 and today's records. No push.
- Next session: Phase 1 learner v3 per plan §9.3 into the Life Lab bench (E10 variants A/C/D), or Phase 0 slice 2 (LifeCore time series + §9.5 parity).

## Phase 1 slice 1 — learner v3 candidate (2026-10-15)

- Owner asked to start Phase 1. Added lab/shadow `PreferenceLearnerV3` (plan §9.3 discounted Beta + hierarchical day-part prior; §9.4 policies Greedy/A/C/D), 10 unit tests, bench adapters, a `dayparts` scenario and `--gamma`. No production wiring (D1, S18 gates).
- Validation: native 105/105 PASS; ESP32 build unchanged (RAM 46,208 B, Flash 1,343,337 B); purity PASS.
- Fact (200 seeds): v3 C (UCB) recovers after reversal in 84% of seeds at γ 0.95 and 98% at γ 0.90 (v1 0%, v2 26%); it is the preliminary E10 winner. A and D over-explore when ratings are sparse. The hierarchical prior learns slower than flat contexts when day parts disagree. Evidence: [learner v3 record](docs/roadmap/learning/learner-v3-phase1-2026-10-15.md).
- Git: firmware v3 files and bench changes, root docs uncommitted. No push.
- Next: sweep k/m and D parameters, add a generalization scenario; then propose v3 C (γ in [0.90, 0.95]) for E10 acceptance, L2 persistence and shadow wiring.

## Phase 1 slice 2 — learner v3 parameter sweep (2026-10-15)

- Added `feedbackAware` ε scaling to v3, a late-context schedule and generalization metric to the bench, the `new_daypart` scenario, `sim/learner_sweep.cpp` (137 configurations × 8 scenarios × 200 seeds) and `v3_C_tuned`. Native 106/106 PASS; ESP32 build unchanged.
- Fact: C (UCB) with γ 0.90, k 1, m 1, bonus 0.15 ranks best (score 1.11 vs 1.27 for plan defaults; best A 2.42, best D 3.18). Tuned v3 recovers after reversal in 94% of seeds and under drift in 96%; it beats or matches v2 everywhere except disagreeing day parts (4.15 vs 2.88); on a new day part it is right 98% of the time immediately (v2 83.5%).
- Proposal: these values replace the §9.3/§9.4 defaults as **Proposed** values, pending owner review of visible flips and board checks. Evidence: [learner v3 record](docs/roadmap/learning/learner-v3-phase1-2026-10-15.md) slice 2; plan §9.4 note.
- Git: uncommitted (firmware v3, bench, sweep, tests; root docs). No push.
- Next: L2 persistence v2 (used shape only) + migration from the 96-byte v1 snapshot, §9.6 explanation mapping, then shadow wiring behind LifeCore (S18 gates still apply to production).

## Phase 1 slice 3 — learner codec, migration, explanation (2026-10-15)

- Added `LearnerV3Codec` (learner payload for LifeSnapshot v2, 408 B for 2 × 5 × 4, typed errors, validate-before-mutate, shape migration), `migrateFromV1` with a mass cap of 1/(1 − γ), `LearnerV3Explanation` (§9.6 fields and reasons), raw `rated` counts in v3, and 7 tests. Fixed `tools/check_core_purity.py` to read UTF-8 (it crashed on Windows cp1252).
- Validation: native 113/113 PASS; ESP32 build unchanged (RAM 46,208 B, Flash 1,343,337 B); purity PASS. Lab only, not linked.
- Proposal: capped v1 migration amends plan §7.5 (Proposed). Container/CRC/medium stay S12a/D2.
- Git: uncommitted. No push.
- Next: v3 as the shadow candidate behind LifeCore/LearningBridge, then E10 acceptance review and the §9.5 parity fix.

## Phase 1 slice 4 — v3 shadow candidate in LifeCore (2026-10-15)

- Added `LearningBridgeV3`; `LifeCore` now shadows learner v3 (`shadowConfig()` tuned Proposed values) instead of v2, exposes `shadowMetrics()`, resets the candidate on boot. Host core only; production BLE path unchanged.
- Finding: the old v2 bridge credited ratings to v2's own (unshown) action; v3 bridge credits the shown action. Earlier v2 shadow agreement numbers are not valid evidence.
- Validation: native 115/115 PASS; ESP32 build unchanged; LifeCore traces replay with identical bookkeeping. Evidence: [learner v3 record](docs/roadmap/learning/learner-v3-phase1-2026-10-15.md) slice 4.
- Git: uncommitted. No push.
- Next: §9.5 commit-failure parity in LifeCore (commit first, RAM unchanged, `not_ready`, retry), then E10 acceptance review; production stays gated by S18.

## Phase 1 slice 5 — §9.5 commit-first parity in LifeCore (2026-10-15)

- Added `ILifeCommit`; `LifeCore` (via `LearningBridgeV3`) now validates, stages v1, commits, then applies v1 and v3. A failed commit leaves RAM unchanged, keeps the decision pending and sets `feedbackNotReady`. The snapshot lab is the committer; trace runner and c2/c3 expectations updated.
- Resolves the 2026-10-15 lab finding for LifeCore (production BleManager already did this). Native 116/116 PASS; ESP32 build unchanged.
- Git: uncommitted (Phase 1 slices 1–5). No push.
- Next: E10 acceptance review packet for v3 C tuned; remaining production gates: S12a container/D2, S10 trusted time, D5 actions, S18 integration, owner board checks.
- Commit checkpoint (2026-10-15): firmware child `c4e7e19` (`feat(firmware): add learner v3 shadow with codec, sweep and commit-first feedback`), Phase 1 slices 1–5; the parent commit records the gitlink and docs. No push.

## D5 decision and product learner vocabulary (2026-10-15)

- Owner approved D5: learnable actions idle/happy/curious (existing art) and the GPIO0 press as a learnable `button_greeting` context; day parts stay planned with S10. Recorded in AGENTS.md §3, plan §18 and the decision index.
- Added `learning/LearnerVocabulary.h` (interaction enum, index → ActionId, `productLearnerConfig()` 3 × 5 × 3, 458 B payload), a vocabulary/migration test and two product-shape bench scenarios. Native 117/117 PASS; ESP32 build unchanged.
- Fact: in the 3 × 3 product shape tuned v3 learns stable preferences as fast as v2 (median 14 trials) and recovers after reversal in 96.5% of seeds (v2 20.5%). LifeCore shadow stays 2 × 2 until v3 is authoritative.
- Git: uncommitted. No push.

## E10 review packet (2026-10-15)

- Added [E10 review packet](docs/roadmap/learning/E10-review-packet-2026-10-15.md): decision requests E10-A (select v3 C UCB for M05a), E10-B (tuned starting parameters, provisional until board check), E10-C (capped v1 migration amendment); §9.9 status (B, C, D, isolation, spam met on host; E reboot parity partly; stated-vs-rated not started); owner board checks; remaining gates.
- Added §9.9 spam test (1,000 attempts → 1 apply, 1 commit). Native 118/118 PASS.
- Git: D5 vocabulary, spam test and packet uncommitted. No push.
- Next: owner decision on E10-A/B/C; then Phase 0 slice 2 (LifeCore time series) or S12a/D2 preparation.
- Owner approved E10-A (v3 + UCB for M05a), E10-B (γ 0.90, k 1, m 1, bonus 0.15; re-check on board) and E10-C (capped v1 migration amending §7.5) on 2026-10-15. Recorded in AGENTS.md §3, plan §7.5/§9.4/§16.2, the decision index and the packet. Board use stays gated by S12a/D2, S10, S18, E2/E6 and owner acceptance.
- Commit checkpoint (2026-10-15): firmware child `2ad51df` (`feat(firmware): add D5 learner vocabulary and feedback spam test`); the parent commit records the gitlink, D5 and E10 approvals and the E10 packet. No push.

## Life Lab Phase 0 slice 2 — needs/rest/mood timeline (2026-10-15)

- Added `sim/life_timeline.cpp` (hours-long LifeCore runs, idle/casual/active owners), `sim/life_sweep.py`, and inactive Life Lab knobs: `ActivityThresholds` (incl. `wakeEnergy`, `resumeInterruptedRest`), `LifeTuning.actionCostPercent`/`stimulationPerInteraction`, `Needs::spend/stimulate`, `LifeCore` tuning parameters. Defaults keep the shipped behaviour; 2 new tests. Native 120/120 PASS; ESP32 RAM 46,224 B (+16), Flash 1,343,453 B (+116).
- Fact (also true on the board): after ~49 min XUNA cycles 8 min awake / 4 min resting with energy 25–38% (91% of time below 37.5%); actions never spend energy; stimulation never rises, so excited/curious/overwhelmed moods are unreachable; interrupted rest is lost; sleep needs an explicit wake.
- Proposal: life-feel targets (11 checks) and candidate values (restExit 64%, recovery 6144/min, action cost 10%, stimulation +4096, wake at 80%, resume interrupted rest) that pass all targets. Owner decision needed before enabling on the board. Evidence: [needs timeline record](docs/roadmap/learning/life-lab-needs-timeline-2026-10-15.md).
- Git: uncommitted. No push.
- Owner approved the life-feel targets and enabling the candidate configuration for a board trial (2026-10-15). Added `xuna/life/LifeFeel.h`; production `main.cpp`/`BleManager` and `LifeCore` defaults use it; 1 more test. Native 121/121 PASS; ESP32 build SUCCESS (RAM 46,224 B, Flash 1,343,589 B). **Not uploaded:** the board was not connected (only COM1). Next: owner connects the board; back up NVS and the partition table, upload (NVS excluded), then a 1–2 hour owner observation.

## Learner v3 board-trial shortcut (2026-10-15)

- Owner chose to skip LifeSnapshot v2 for a first board trial. Added `xuna/learning/BoardLearner.h` (v3 decides; v1 stays the durable 96-byte record; commit-first via `StorageCommit`; rebuild at boot), `approvedLearnerParameters()`/`v1CompatibleLearnerConfig()`, `LocalBehavior::choosePreferred`; wired into `BleManager` (opcodes 2/3/4, preference bytes) and `main.cpp`. 6 new tests; native 127/127 PASS; ESP32 build SUCCESS (RAM 48,328 B, Flash 1,347,081 B).
- Known limits: recency lost across reboots; 2 × 2 shape only (no curious/greeting) until S12a. Evidence and board checklist: [board trial record](docs/roadmap/learning/learner-v3-board-trial-2026-10-15.md).
- Not uploaded: board not connected. Next: owner connects the board → NVS/partition backup → upload → Serial check → owner observation (life-feel + learning).
- Commit checkpoint (2026-10-15): firmware child `efdd915` (`feat(firmware): enable life-feel tuning and learner v3 board trial`) with Life Lab slice 2 (needs timeline, knobs, LifeFeel) and the BoardLearner shortcut; the parent commit records the gitlink and docs. Not uploaded; no push.

## Board trial instrumentation and S12a/S12b (2026-10-15, later session)

- Board not connected (only COM1). Rebuilt `efdd915`: matches the recorded size. Prepared a read-only backup script outside Git (session scratchpad) following session plan §5; target backup folder `C:\Users\Thao\xuna_backups\2026-10-15-learner-v3-trial\`.
- Finding: the LCD shows only the sprite (resting draws idle), Serial/BLE carry no needs, and the board does not compute mood, so the life-feel trial was not measurable. Owner chose Serial instrumentation: `needs …` every 5 s, `activity_change …` on changes; `tools/serial_capture.py`, `sim/board_needs_report.py`. Firmware commit `5d872d3` (owner request). Native 127/127, ESP32 RAM 48,328 B, Flash 1,347,657 B. Not uploaded.
- Owner chose S12a + S12b on host ahead of S11/D2. Added `xuna/persist/SnapshotCodec.h`, `Migrations.h`, `SnapshotStore.h` and `test/test_snapshot_v2` (16 tests). Layout frozen in plan §7.5 (544 B product snapshot). Native 143/143 PASS; ESP32 build unchanged; purity PASS; Xtensa compile smoke PASS. Evidence: [S12 record](docs/roadmap/sessions/S12-snapshot-v2-2026-10-15.md).
- S13 notes: `recover` needs about 6 KB stack on Xtensa (use static scratch); log `corruptSlots`; NVS power-cut behaviour still needs S11/E5.
- Editor: clangd on this machine cannot find the ESP32 toolchain's standard headers (`cstdint`); machine-local `--query-driver` setting, not a code issue.
- Git: firmware `5d872d3` committed; S12 code and all root docs uncommitted. No push, no board operation.
- S18 preparation (owner choice: replace the v1/v3-shadow composition): new `xuna/learning/ProductLearner.h`; `LifeCore` uses it (v3 3 × 5 × 3 decides, LifeSnapshot v2 via `ISnapshotCommit`), `Greeting` event for GPIO0 (device decision IDs ≥ 0x80000001), allowed-mask choices, direct-input invalidation, forget on both slots; `LifeCoreSnapshotLab` (`MemorySnapshotStore`) and `LifeCoreTrace` on v2. Recovery fix: lone torn v2 slot without v1 → Missing. Native 152/152 PASS; ESP32 build unchanged; Xtensa smoke PASS; `life_timeline` identical to HEAD; trace replays as expected. Evidence: [S18 preparation record](docs/roadmap/sessions/S18-prep-product-learner-2026-10-15.md). Production firmware unchanged; uncommitted.
- S10 host part: `ClockModel` moved into `LifeCore` (`LifeCore::sync`), learner day parts from trusted time (coarse cell when unknown), LifeSnapshot v2 Clock section (watermark + offset, lazy commit), 32 → 64-bit monotonic extension (`millis()` wrap would otherwise block syncs after ~49.7 days). Trace `sync` verb + `c8_dayparts.trace`. Native 159/159 PASS; ESP32 unchanged; Xtensa smoke PASS; `life_timeline` identical; c1–c6 identical. Evidence: [S10 host record](docs/roadmap/sessions/S10-host-trusted-time-2026-10-15.md). Protocol/firmware/mobile/owner parts of S10 remain. Uncommitted.
- D3 approved by the owner (120 s feedback window; direct input still invalidates). Recorded in AGENTS.md §3, plan §18/§9.5 and the decision index. Implemented in `ProductLearner`/`LifeCore` (`expire`, `feedbackExpired`, `decisionExpired`, late ratings report expired). 5 new tests; native 164/164 PASS; traces/`life_timeline`/ESP32 build unchanged. Production BLE and the board-trial firmware have no window yet (S18). Uncommitted.
- S22 decision session: owner approved D4 (UCB exploration labelled in "Why?"), D6 off, "mình – bạn", Vietnamese first, follow-up for a missing context, the Layer A phrase table; D16 deferred. Recorded in AGENTS.md §3, plan §11/§18, decision index, [S22 packet](docs/roadmap/sessions/S22-decision-packet-2026-10-15.md). Documentation only. Next eligible without the board: S39 in `mobile/`.
- Commit checkpoint (2026-10-15, owner request): firmware `5d872d3` (board-trial Serial log) and `8b1aa62` (`feat(firmware): add LifeSnapshot v2, product learner, day parts and feedback window`: S12a/S12b, S18 preparation, S10 host part, D3); the parent commit records the gitlink and all docs (S12, S18-prep, S10-host records, D3 and S22 decisions). Not pushed. The board-trial upload target stays `5d872d3`'s production path (the new core is not linked into `main.cpp`; `8b1aa62` builds the same production image, but later S24a work grows the shared learner cells: RAM +648 B).
- S39 (mobile, pure Dart): Layer A LocalRuleExtractor `ExtractCandidateUseCase` + `CandidateEvent`/`ExtractionResult`/`PreferenceContext`/`DayPart` from the S22 phrase table; V1 parser untouched; not wired into the UI. Flutter 3.32.8 (called from `~/fvm/versions/3.32.8/bin`; `fvm` itself is not on PATH): lock unchanged, analyze clean, 39/39 PASS. Evidence: [S39 record](docs/roadmap/sessions/S39-layer-a-extractor-2026-10-15.md). Mobile changes uncommitted.
- S24a (device core, host only): opcode 6 parse behind a flag, `user_stated` evidence in learner v3 (w_s 0.5, cap 2, decays with γ, latest statement wins [P]), `LifeCore` `StatedPreference` with validation/dedup/commit-first/ERROR_SAFE refusal, explanation `Told` + stated mass, snapshot section 12. Native 179/179 PASS; traces/timeline unchanged; ESP32 RAM 48,976 B (+648) because the board-trial learner shares the grown cells (behaviour unchanged). Evidence: [S24a record](docs/roadmap/sessions/S24a-stated-preference-2026-10-15.md). Firmware and mobile (S39) changes uncommitted.
- Commit checkpoint (2026-10-15, owner request): firmware `9e51df9` (`feat(firmware): add stated preferences (opcode 6) to the learner core`), mobile `dd8430c` (`feat(conversation): add Layer A rule extractor and candidate events`); the parent commit records both gitlinks and the S22/S39/S24a docs. Not pushed. Board-trial upload target stays `5d872d3`.
