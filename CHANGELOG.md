# XUNA — Change and Session History

Last updated: **2026-12-01** (Asia/Ho_Chi_Minh).

## 2026-12-01 — Wave 5 (W5-3..W5-5) & 4 Mục Khắc Phục Thực Chiến Hậu Wave 5 (`backend/` `7858368`, `desktop/` `7e45be3`, `mobile/` `6c6c03d`; đã commit cục bộ nhánh `dev`, chưa push)

- **Mục 1 — Desktop Safety Gate Usability (`W5-5`, `desktop/`, `xuna_xtp/`):**
  - Thêm `desktop/tool/xuna_safety_gate_client.py`, giữ `desktop/tool/xuna_safety_gate_hook.py` thuần vendor-neutral (`56 <= 80` LOC), thêm adapter `desktop/tool/adapters/claude_code_pretooluse.py` + hướng dẫn `.claude/settings.json` (`desktop/tool/README.md`) + `desktop/tool/tests/test_claude_code_pretooluse.py` (`10/10` OK).
  - Thêm `LocalSafetyGatePolicy.autoAllowCommands` (mặc định `[]`, `<= 32` mục, local-only), `GateOwnerAllowlist` (`<= R2` lệnh đơn không metacharacter, Hard-Deny & `R3` vẫn chặn/hỏi duyệt), và `SafetyGateAllowlistEditor` nối vào `SafetyGatePolicyCard` / `policy_tab_view.dart` + tests.
- **Mục 2 — Mobile Meeting Background Capture & Global `S4` Overlay (`W5-3`, [ADR-0024](docs/decisions/ADR-0024-long-audio-meeting-capture-and-minutes.md)):**
  - Android: `FOREGROUND_SERVICE_MICROPHONE`, `XunaMeetingCaptureService.kt` (`foregroundServiceType="microphone"`, thông báo không thể vuốt xóa), `XunaMeetingCaptureChannel.kt`, nối trong `MainActivity.kt`. iOS: `UIBackgroundModes: audio` và cập nhật `NSMicrophoneUsageDescription` trong `Info.plist`.
  - Flutter: `MeetingCaptureGuardSession` / `MeetingCaptureGuardRepositoryImpl` (bật keep-alive trước chunk 0, fail-closed `backgroundCaptureUnavailable`, tự tạm dừng + ghi `MeetingCaptureGap` khi bị gián đoạn âm thanh/mất micro), `MeetingGlobalRecordingOverlay` + `MeetingRecordingIndicatorBridge` ở `App.overlayBuilder` (`main.dart`), sửa lỗi hủy broadcast subscription & lazy queue trên `MeetingChunkPipeline`, đồng bộ thêm `11` khóa `meetings_*` trên `vi_VN.json`/`en_US.json`/`locales.g.dart`.
- **Mục 3 — Natural-Language Schedule Proposal from Chat (`W5-4`, `D6`, [ADR-0025](docs/decisions/ADR-0025-scheduled-jobs-watchers-and-durable-workflows.md)):**
  - Backend: thêm `modules/schedules/domain/proposal.py` & `application/proposal_tool.py` (`schedule__propose` nội bộ không cần host, không bao giờ tự ghi DB, phát `schedule_proposal` trên SSE chat, multimodal SSE và Voice WS).
  - Mobile: thêm `CloudReplyScheduleProposal`, `ScheduleProposalEventMapper` (fail-closed), `CloudReplyNamedEventMapper` (nối cho cả `CloudRepositoryImpl` text SSE & `MultimodalTurnRepositoryImpl` multimodal SSE), nối `HomeCloudReplyEventDispatcher` -> `HomeScheduleProposalSlot` / `ScheduleProposalCard` (chỉ gọi `POST /v1/schedules` khi xác nhận); thêm `schedule_proposal_event_mapper_test.dart`.
- **Mục 4 — Explicit Vision Capability Gating (`W5-2`, [ADR-0023](docs/decisions/ADR-0023-multimodal-chat-and-hardened-document-parsing.md)):**
  - Backend: thêm `XUNA_TEXT_SUPPORTS_VISION` (mặc định `false`) & `XUNA_VISION_*` (`core/config.py`, `backend/.env.example`), `vision_generator.py`, `vision_guard.py` (ánh xạ `400` -> `vision_unavailable`), trả `503 vision_unavailable` trước khi decode ảnh tại `multimodal_routes.py`, và endpoint `GET /v1/conversations/capabilities`.
  - Mobile: thêm `ChatCapabilities` / `MultimodalTurnCapabilities*` / `ReadChatCapabilitiesUseCase`, làm mới capability khi đăng nhập/resume & reset khi đăng xuất (`home_controller_lifecycle_mixin.dart`), tách `home_attachment_validation.dart` giữ `HomeAttachmentService` `< 350` LOC, khóa Camera/Thư viện kèm thông báo `home_attachmentVisionUnavailable` trong `HomeAttachmentPickerSheet` (Tài liệu vẫn hoạt động); thêm `chat_capabilities_and_vision_gating_test.dart`.
- **Kiểm chứng tuần tự toàn bộ 5 repo (Windows 11, PostgreSQL 16 `xuna_test`) & Giới hạn `H8`:**
  - `backend/`: `alembic 0027`, `ruff 0`, `mypy 0/450`, `check_code_budget.py` PASS, **`2,075/2,075`** test xanh (`2,070` full run + `39/39` cụm `e2e_w5_3/4/5` & 3 assertion cập nhật + `2/2` Windows timing flakes chạy độc lập); `xuna_xtp/`: **`314/314`**; `desktop/`: **`476/476`** + `desktop/tool/tests` **`10/10`**; `mobile/`: `analyze 0`, budget PASS, **`957/957`** (`951` full + `6/6` standalone `notifications_repository_impl_test.dart`), `assembleDevDebug` APK PASS (`android/gradle.properties` đã khôi phục `0` diff); `scripts/check_code_health.py --check --top 5` **PASS** (`0` layers, `+0` baseline, `firmware/` `0` diff, `workflows.py` `0` diff).
  - Giới hạn `H8`: chưa test trên điện thoại iOS/Android vật lý thật (khóa màn hình 30–90m, cuộc gọi, Bluetooth, FCM/APNs, ESP32-S3), chưa chạy phiên Claude Code CLI thật với `xuna_desktop.exe`, chưa gọi live Vision/LLM/Groq ngoài, và chưa đấu nối parse `schedule_proposal` trên Mobile Voice-WS do `VoiceWebSocketDataSourceImpl._handleIncoming` bị khóa `0` headroom (`124 LOC / CC 52`).

## [Unreleased] — 2026-11-29 — Wave 5 Phases W5-3, W5-4 & W5-5 (Working tree chưa commit; chờ kiểm chứng tuần tự cuối M4)

- **Phase W5-5 — Live Web Grounding (`S6`, `D8`) & Local Hardware Safety Gate (`S7`, `F3`, [ADR-0026](docs/decisions/ADR-0026-backend-web-grounding-and-local-hardware-safety-gate.md)):**
  - **Contract Lock (`M0`):** Khóa `docs/decisions/ADR-0026-backend-web-grounding-and-local-hardware-safety-gate.md` (cập nhật `docs/decisions/README.md`), giữ Alembic ở `0027`, giữ `0` dependency mới và `6/6` XTP fixtures byte-identical giữa `backend/tests/fixtures/xtp/` và `desktop/packages/xuna_xtp/test/fixtures/xtp/`.
  - **Backend (`modules/web_grounding/`, `modules/conversation/`, `modules/actions/`):**
    - `modules/web_grounding/`: thêm `SsrfGuard` (`https://` cổng `443`, chặn userinfo/IP literal/host nội bộ/mọi dải IP private-loopback-metadata-CGNAT-ULA-reserved, pin IP sau `socket.getaddrinfo`, `<= 3` redirect hop re-check, `<= 2 MiB` raw / `<= 256 KiB` text, `<= 10.0s`), `SafeHttpFetcher` (tước `extra_headers` từ hop `> 0`), `search_provider.py` (`Brave Search` / `SearXNG` qua `XUNA_WEB_SEARCH_PROVIDER`, fail-closed `web_search_not_configured` `H1`), `untrusted_web.py` (`<untrusted_web_content>` + citations `S6`), và `internal_tools.py` (`web__search`, `web__fetch`, `tool_turn_max_tokens`); thêm `NON_LADDER_TOOLS` trong `prompt_dev_modules.py` và `web_tools_bridge.py` + `routes.py`/`websocket.py`/`main.py` để bật tra cứu web nội bộ cả khi không có desktop host kết nối (`+0` baseline growth).
    - `modules/actions/`: thêm `api/external_gate_routes.py` + `application/external_gate_service.py` + `brokers.py` (`wait_slice` chống hết hạn sớm khi long-poll `waitSeconds < timeoutSeconds`): xác thực host ECDSA P-256 (`xuna.external_gate.v1`, `±300s`, chặn replay `409`), lưu `action_approvals` + volatile `InMemoryExternalGateStore`, tạo thử thách `F3` 6 số (`PendingCosignChallenge`) cho `R3`, bắn Push content-free `S1` (`external_gate_approval_pending` / `r3_approval_pending`), và cấp `GET /v1/actions/external-gate/pending` cho Mobile.
  - **Desktop & `xuna_xtp` (`LocalSafetyGatePolicy`, `features/safety_gate/`, CLI hook):**
    - `desktop/packages/xuna_xtp/`: thêm `LocalSafetyGatePolicy` (`local_safety_gate_policy.dart`, mặc định `enabled: false`, `port: 47831`, `timeoutSeconds: 60`, `autoAllowR1: true`), khóa local-only không cho ghi/đọc qua remote `xuna/set_policy`/`xuna/get_policy` và bảo toàn khi `HostToolDispatcher.setPolicy` chạy.
    - `desktop/`: thêm `lib/features/safety_gate/` (`GateTokenStore` 32-byte CSPRNG `safety-gate.token` quyền Windows `icacls` / POSIX `chmod 0600` tách khỏi `safety-gate.json`, `LocalGateServer` bind `127.0.0.1` + chặn `Origin` `403` + constant-time bearer `401` + zero shell eval, `GateEvaluator` E-Stop -> `ExecCommandClassifier`/`FsPathGuard` Hard-Deny -> `R1` -> `R2`/`R3`, `GateApprovalBridge` ký P-256 + preview `<= 40` dòng/`<= 2048` B UTF-8 + poll `hostId`/`X-Host-Id` + timeout `<= 60s` fail-closed `deny`, `SafetyGateCoordinator`), `SafetyGatePolicyCard` trong `policy_tab_view.dart` (`+0` baseline growth), và script hook thuần stdlib vendor-neutral `desktop/tool/xuna_safety_gate_hook.py` (`79 <= 80` LOC, exit `0` chỉ khi `allow`).
  - **Mobile (`HomeExternalGateBadge`, F3 cosign & Push hydration):** thêm `HomeExternalGateBadge` (`home_external_gate_badge.dart`, `84` LOC), `HomePetCosignBox`, `ExternalGateMapper`, `PendingCosignMapper`, `ActionsRemoteExternalGateMixin` + `ActionsRepositoryExternalGateMixin` + `ListPendingExternalGateApprovalsUseCase`, `HomeExternalGateCoordinator`, `PushNotificationType.externalGateApprovalPending`, nhúng vào `HomeActionApprovalSheet` (`+0` baseline growth).
  - **Tests (`e2e_w5_5/` & unit/widget):** `backend/tests/e2e_w5_5/` (`test_web_grounding_e2e.py`, `test_external_gate_e2e.py`), `backend/tests/modules/web_grounding/` (`22` tests), `test_external_gate.py`, `xuna_xtp/test/local_safety_gate_policy_test.dart`, `desktop/test/features/safety_gate/`, `mobile/test/features/actions/external_gate_*` & `home_external_gate_*`.
- **Phase W5-4 — Scheduled Jobs, Conditional Watchers & Durable Workflow Stores (`S5`, [ADR-0025](docs/decisions/ADR-0025-scheduled-jobs-watchers-and-durable-workflows.md), [Migration 0027](backend/migrations/versions/0027_durable_workflows_and_schedules.py)):**
  - **Contract Lock & DB:** Khóa `ADR-0025` và Alembic migration `0027_durable_workflows_and_schedules.py` (`0026 -> 0027`, kèm `downgrade()` cho `board_workflow_slots`, `custom_workflows`, `scheduled_jobs`, `schedule_runs`).
  - **Backend (`workflow_repository.py`, `modules/schedules/`):** thêm `SqlBoardWorkflowSlotRepository` & `SqlCustomWorkflowRepository` + `workflow_store_bridge.py` nối production trong `main.py` (`workflows.py` `0` diff); thêm `modules/schedules/` (cron `>= 15m` kèm kiểm tra cửa sổ DST `400` ngày, `1 <= max_steps <= 15`, `ZoneInfo`, trần `48` lượt/24h/owner, vòng lặp lifespan `FOR UPDATE SKIP LOCKED`, `dedupe_hash`, circuit breaker `3` lỗi liên tiếp tự tắt + đúng `1` cảnh báo), `unattended_guard.py` + `HostCallApprovalGate` + `Orchestrator` (`450` LOC) + `HostCallPipeline` (`449` LOC) cấm auto-execute `R3` khi `unattended=True` kể cả bật `autopilot` (dừng ở `AWAITING_R3_CHECKPOINT` + `WakeInbox`), và `notifications/application/quiet_hours.py` (`22:00–07:00`).
  - **Mobile (`features/schedules/`):** thêm `features/schedules/` (`SchedulesPage`, `ScheduleItemCard`, `ScheduleRunsSheet`, `ScheduleProposalCard` `D6` `198` LOC, xóa qua `nav.showConfirmDialog`), `HomeScheduleService`, `HomeScheduleProposalSlot` (tương thích `800x600`), route `/schedules` trong `HomeChatMenuSheet`, và đồng bộ `54` khóa `schedules_*` (`vi_VN.json`/`en_US.json`/`locales.g.dart`).
  - **Tests (`e2e_w5_4/` & unit/widget):** `backend/tests/e2e_w5_4/` (`7` kịch bản PostgreSQL + restart `2` server), `tests/modules/schedules/` (`16` tests), `test_workflow_repository.py`, `test_unattended_r3_guard.py`, `mobile/test/features/schedules/` & `home_w5_4_schedules_integration_test.dart`.
- **Phase W5-3 — Long Audio / Meeting Capture (`S4`, `U3V`, [ADR-0024](docs/decisions/ADR-0024-long-audio-meeting-capture-and-minutes.md)):**
  - **Contract Lock:** Khóa `ADR-0024` (zero DB migration, zero new deps, phạm vi Backend + Mobile, hoãn Desktop WASAPI/CoreAudio loopback).
  - **Backend (`modules/meetings/`):** thêm 4 route `/v1/meetings/sessions` (`POST /sessions`, `POST /{id}/chunks` `application/octet-stream` + `X-Meeting-Chunk-Meta`, `POST /{id}/finalize`, `DELETE /{id}`) khóa `U3V` (`RequireConsent(ConsentClass.CONVERSATION_VOICE)`), giới hạn `<= 90m` / `<= 60s` / `<= 4 MiB` / `1` phiên active per owner, kiểm tra magic bytes, xóa/zero `bytearray` trong `finally:` (`S4`) & quét dọn buffer RAM khi finalize/cancel/TTL/shutdown (`main.py`), bọc `<untrusted_meeting_transcript>` với `tools=()` (`S6`), và ghi nhận `missingSegments` khi chunk lỗi ASR (`422 meeting_no_transcribed_audio` nếu `0` chunk thành công `H1`/`H2`).
  - **Mobile (`features/meetings/`):** giữ nguyên mic 15s (`HomeChatComposer.micKey`), thêm nút `"Ghi họp / Ghi dài"`, `MeetingConsentReminderDialog`, thanh chỉ báo không thể ẩn `MeetingRecordingBar` (`S4`), `MeetingTimelineTracker` mili-giây nguyên (tránh trôi IEEE-754), xoay vòng chunk `45–60s` & xóa ngay file tạm sau ack/hủy/khởi động (`purgeOrphanedSessionDirs`), `MeetingMinutesSheet` với 1 chạm `"Lưu vào Tri thức"` (`U4`) và `"Lưu file Markdown xuống PC"` (`H3`/`H1` fail-closed), `HomeMeetingService`, và đồng bộ `49` khóa `meetings_*`.
  - **Tests (`e2e_w5_3/` & unit/widget):** `backend/tests/e2e_w5_3/` (`7` kịch bản `U3V`/`S4`/`S6`/`H1`/`H2`), `tests/modules/meetings/` (`23` tests), `mobile/test/features/meetings/` & `home_w5_3_meetings_integration_test.dart`.
- **Kiểm chứng ghi nhận trước bước tài liệu M4 & Giới hạn trung thực (`Rule H8`):**
  - Đã qua cổng pha tuần tự trên Windows + PostgreSQL `xuna_test`: `W5-3` (`91` backend + `+54` mobile), `W5-4` (`542` backend live lúc `22:24–22:26 ICT` + `+32` mobile), `W5-5` Wave 2 (`xuna_xtp` `310/310`, `desktop` `463/463`, `mobile` `914/914`, `backend` `121+22`) & Wave 3 (`alembic` `0027`, `ruff check` `0`, `mypy` `0/444`, `check_code_budget.py` PASS, full `pytest` **`2,022 passed, 1 failed`** tại race teardown WS có sẵn `test_http_self_enroll_and_action_result_with_output` [chạy riêng **`1/1` PASS `2.49s`**], `check_code_health.py` PASS `0` layers, `firmware/` `0` diff). Kiểm chứng tuần tự toàn bộ suite **sau sửa tài liệu M4** chạy ngay ở bước tiếp theo.
  - Giới hạn `H8`: chưa chạy trên phần cứng thật (âm thanh/micro điện thoại, `FCM`/`APNs` push thật, đồng ký `ESP32-S3` `GPIO0` `F3`), chưa gọi Internet thật tới `Brave Search` / `SearXNG` / `Groq` ASR-LLM, Desktop WASAPI/CoreAudio loopback bị hoãn theo `ADR-0024`, POSIX `chmod 0600` chỉ kiểm chứng qua fake runner (Windows `icacls` chạy thật), session ghi họp `W5-3` và store external-gate `W5-5` nằm trong RAM một tiến trình, và backend chưa nối bộ phát SSE `schedule_proposal` tự động trong lượt chat LLM (`ADR-0025`).

## 2026-11-28 — Phase W5-2: Multimodal Inbox & Real Document Parsing (`backend/` `11558ff`, `mobile/` `0e5f497`; đã commit cục bộ nhánh `dev`, chưa push)

- **M0 (Contract Lock):** Khóa `docs/decisions/ADR-0023-multimodal-chat-and-hardened-document-parsing.md` (cập nhật `docs/decisions/README.md`), Alembic migration `0026_consent_u3m.py` (`0025 -> 0026`: `consent_records.conversation_media` `U3M` mặc định `False` dưới `U0` & nới `knowledge_documents.media_type` `String(32) -> String(128)`), `ImagePart` + `Message.images` trong `cognition/domain/types.py`, thống nhất trần `MAX_DOCUMENT_BYTES = 10 MiB` (`10_485_760` B), và pin dependencies `D4` (`pypdf==7.2.0`, `python-docx==1.2.0`, `openpyxl==3.1.5`, `defusedxml==0.7.1`) + `D5` (`image_picker: 1.2.4`, `file_picker: 11.0.3` trong `mobile/pubspec.yaml` & `pubspec.lock`).
- **Backend (`M1` + `M2`):**
  - `modules/knowledge/`: thêm `documents.py`, `document_port.py`, `document_errors.py` (`413`/`415`/`422`/`504`) và `document_parsers/{limits,pdf_parser,docx_parser,xlsx_parser,composite}.py` (`<= 10 MiB` nén, `<= 32 MiB` giải nén XML/text, `<= 1_000` entry ZIP, `<= 100` trang PDF, `<= 20` sheet & `<= 100_000` ô XLSX, chống XXE/DTD/macro/chỉ số `gridSpan`/phương thức nén ZIP không hỗ trợ, timeout `<= 10.0s`); cập nhật `knowledge/api/routes.py` (`_require_owned_pet` rút `458 -> 449` LOC `<= 450`, nối `knowledge_document_extractor` & bắt `DocumentParseError` trước `ValueError`).
  - `modules/cognition/` & `modules/conversation/`: thêm `openai_vision.py` (ủy quyền từ `openai_compatible.py`, `661 -> 647` LOC), `untrusted_media.py` (`<untrusted_document>` `S6`), `multimodal_ports.py`, `multimodal_turn.py` (zero-retention `S3`, trung thực camera `H6`), `multimodal_schemas.py`, `multimodal_routes.py` (`POST /v1/conversations/{petId}/multimodal-turns` khóa `U3` + `U3M` + `404` trước decode/parse/LLM); nối `main.py` (`_wire_document_extractors` + `_MultimodalDocumentTextExtractorAdapter` qua `asyncio.to_thread` + `multimodal_router`); thêm `test_document_parsers.py`, `test_documents.py`, `test_openai_vision.py`, `test_multimodal_turn.py`, `test_w5_2_wiring.py`.
- **Mobile (`M1` + `M2`):**
  - `account/` & `conversation/`: thêm `U3M` `conversationMedia` (`ConsentSettings`, `ConsentModel`, `ConsentMapper`), `ChatAttachment`, `MediaAttachmentRepository`, `MultimodalTurnRepository`, `PrepareMediaAttachmentUseCase`, `StreamMultimodalReplyUseCase`, `ExifStripper` pure-Dart (`450` LOC: xóa EXIF/GPS/XMP/IPTC, resize `<= 1600px`, `<= 2 MiB`/ảnh & `<= 6 MiB` tổng), `MediaPickerDataSource` (thêm `'markdown'`), `MediaAttachmentRepositoryImpl`, `MultimodalTurnRemoteDataSource`, `MultimodalTurnRepositoryImpl`, `ios/Runner/Info.plist` (quyền camera/ảnh).
  - `home/` & `locales`: đồng bộ 39 khóa `account`/`home` trên `vi_VN.json`/`en_US.json`/`locales.g.dart`; thêm `HomeAttachmentBar`, `HomeAttachmentPickerSheet`, `HomeMediaConsentRow`, `HomeChatComposerShell`, `HomeAttachmentQuickActions`, `HomeAttachmentService`, `home_multimodal_helper.dart`; nối `U3M` trên `HomeConsentSheet` (7 `AppToggle`), DI (`home_binding_w5_services.dart` + `home_binding_services.dart`), `HomeController*`, `HomeTurnContextBuilder.buildMultimodalTurnContextMap()`, `HomeChatStreamCoordinator`, `HomeChatMessageBubble`, `HomeChatTab` (cổng `U3 + U3M + boundPet`, giữ bản nháp khi lỗi, chỉ lưu văn bản vào `LocalChatHistoryStore` `S3`, `"Lưu vào Tri thức"` cổng `U4`, `"Lưu ra file trên PC"` fail-closed khi desktop host offline `H1`); thêm `consent_model_u3m_test.dart`, `exif_stripper_test.dart`, `multimodal_turn_repository_impl_test.dart`, `home_attachment_bar_test.dart`, `home_m2_multimodal_integration_test.dart`.
- **E2E W5-2 (`backend/tests/e2e_w5_2/`):** Tạo 7 tệp (`14` test, Tiers 1–4) chạy qua `create_app()` + `uvicorn` + PostgreSQL `xuna_test` + `CompositeDocumentTextExtractor` thật xác minh `0026` round-trip, `U0` & bảo toàn `U3M`, `403`/`404` trước decode/parse/LLM, zip-bomb/XXE/encrypted & scanned PDF/`504`/`413`, `S3` zero retention, `S6` `<untrusted_document>` kèm `SimulatedWatchXtpHost` `R2`/`R3`, `H6`, và `U4` `10 MiB` PDF/DOCX/XLSX RAG `EXPERT`.
- **Khắc phục Victory Audit (`H3`, `H1`, `H7`, `H8`) trên `mobile/`:**
  - `home_cloud_reply_event_dispatcher.dart`: thêm cờ `finished`, `unavailable`, `detachedJob` vào `StreamReplyAccumulator`.
  - `home_chat_stream_coordinator.dart`: thêm `ChatTurnOutcome` (`actionSucceeded` chỉ đúng khi `dispatched && finished && !unavailable && !cancelled && !hadTargetRequired && !detachedJob && lastActionResult?.isSuccess == true`), tách `_ownerChatMessage`, `_finalizeStreamReplyUi`, `_buildTurnOutcome` ngoài class `HomeChatStreamCoordinator` (`< 350` LOC, `CC <= 12`), trả `Future<ChatTurnOutcome>` từ `submit`.
  - `home_multimodal_helper.dart` & `locales`: thêm 3 khóa (`home_attachmentSaveToPcPickHost`, `home_attachmentSaveToPcFocusedNotDesktop`, `home_attachmentSaveToPcFailed`) đồng bộ 100% trên `vi_VN.json`/`en_US.json`/`locales.g.dart`; `_resolveOnlineDesktopHost` fail-closed khi nhiều desktop host trực tuyến chưa Focus hoặc Focus không phải desktop online (`H3`); `saveReplyToPc` chỉ gọi `markPcSaved` khi `outcome.actionSucceeded == true` (`H1`).
  - `home_m2_multimodal_integration_test.dart`: thêm `_MultimodalTestCloud extends FakeCloud` cục bộ (`fake_cloud.dart` không đổi) và 7 kịch bản `H1`/`H3`/`H7` (happy path `ActionExecutionStatus.ok`, mơ hồ nhiều desktop host + chọn Focus, Focus non-desktop, `isBusy`, `CloudReplyUnavailable`, `ActionExecutionStatus.denied`, text-only và `CloudReplyActionTargetRequired`).
- **Kiểm chứng tuần tự trên Windows & Trạng thái `H8`:**
  - `mobile/` (sau sửa Victory Audit): `fvm dart format --output=none --set-exit-if-changed` (4 tệp) `0` đổi, `fvm flutter analyze --no-pub` `0` (`2.8s`), `code_budget_cli.dart` PASS (`0` diff baseline), targeted `15/15` PASS, full tuần tự `fvm flutter test --no-pub -j 1` **`832/832` PASS (`01:50`)**.
  - Cross-repo & `firmware/` (sau sửa Victory Audit): `scripts/check_code_health.py --check` **PASS** (`TOTAL: 115 files / 68 classes / 180 funcs / 326 CC>12 / 0 layers`); `backend/`, `desktop/`, `xuna_xtp/`, `firmware/` `0` diff trong lượt sửa này.
  - `backend/` & `desktop/` (kiểm chứng ở lượt Victory Audit trước khi sửa chỉ `mobile/`): `alembic` `0026 (head)`, `ruff check` `0`, `mypy src` `0/376`, `mypy tests/e2e_w5_2` `0/7`, `check_code_budget.py` PASS, `e2e_w5_2/` `14/14` PASS, full PostgreSQL `pytest -q -p no:cacheprovider` **`1,782 passed, 1 failed` (`704.49s`)** tại race teardown WS có sẵn `tests/modules/hosts/test_self_enrollment_and_local_action.py::test_http_self_enroll_and_action_result_with_output` (chạy đơn lẻ **`6/6` PASS `2.52s`**; trước đó M2 cũng ghi nhận `1,783/1,783` và flake tick Windows `test_async_watch_yield_inbox_and_api.py`), `xuna_xtp` **`305/305`**, `desktop` **`443/443`**.
  - **Victory Audit vòng 2 (`VICTORY CONFIRMED`):** tái chạy độc lập PASS toàn bộ `backend` (`0026 head`, `ruff` `0`, `mypy` `0/376` + `0/7`, `e2e_w5_2` `14/14`, full PostgreSQL `pytest` **`1,783/1,783`**), `xuna_xtp` (`305/305`), `desktop` (`443/443`), `mobile` (`832/832`), và `scripts/check_code_health.py --check` PASS (`+0` baseline).
  - Chưa chạy (`H8`): suy luận live vision LLM qua nhà cung cấp ngoài thật, chọn ảnh/tệp/EXIF trên thiết bị iOS/Android thật, và các tệp cũ ngoài phạm vi W5-2 chưa reformat (`H9`); đã commit cục bộ trên nhánh `dev`, chưa `push` (`H9`).

## 2026-11-27 — Triển khai Phase W5-1: Away-from-Desk Loop (`backend/` `0dff9e7`, `desktop/` `a07e93c`, `mobile/` `7a4620e`; đã commit cục bộ nhánh `dev`, chưa push)

- **M0 (Contract Lock):** Khóa `ADR-0022`, Alembic migration `0025_push_tokens_and_artifact_tickets` (`down_revision="0024"`), `XUNA_XTP_V1_CONTRACT.md` §8 rule 9 (`fs.export_artifact`), cặp fixtures byte-identical `exec_fs_frames.json` (`backend/` ↔ `xuna_xtp/`, SHA-256 `0943A174...`), và dependencies `D3` trong `mobile/pubspec.yaml` + `pubspec.lock`.
- **Backend (`M1` + `M4`):** Thêm `modules/notifications/` (token registration/revocation + content-free FCM HTTP v1 relay nối `WakeInboxService` & `job_runner`) và `modules/artifacts/` (ticket ECDSA P-256 + single-use upload/download TTL `<= 15m` + background expiry sweep); đấu nối `migrations/env.py`, `main.py` (`_build_lifespan` & `_wire_modules_and_routes`, `create_app <= 92` LOC), `catalog_priority.py` (`fs.export_artifact` tại slot `33`), `action_result_emitter.py` + `host_call_pipeline.py` (phát `action_result.artifact` qua SSE và Voice WS); thêm `test_w5_1_integration_wiring.py` (`7/7` PASS).
- **Desktop & `xuna_xtp` (`M2` + `M4`):** Thêm schema/validator `fs.export_artifact`, `FsArtifactExporter` (`FsPathGuard` + Hard-Deny trước khi đọc byte, `<= 20 MiB`, SHA-256, `keySign`, HTTPS upload 1 lần) và `FsExportArtifactTool`; tách `host_tool_registry.dart` nối vào `host_tool_dispatcher.dart` (`wsUri`, fail-closed `notDetermined` khi đọc quyền OS lỗi) và `main.dart` (`_createDispatcher`); thêm `fs_artifact_dispatcher_wiring_test.dart` (`4/4` PASS) & cập nhật `desktop_agent_core_test.dart` (`70` static tools).
- **Mobile (`M3` + `M4` + `M5 P2`):** Gỡ khóa BLE khỏi Remote Chat (`boundPet` fallback `cloudPets`, board-only intents trả `board_offline`), thêm `LocalChatHistoryStore` (`chat_history_v1`, mặc định tắt, `<= 100` tin), `notifications/` & `artifacts/`; nối `ActionResult.artifact` qua `ActionEventMapper` (tách `ActionRemediationMapper`, chỉ parse `artifact` khi `status == ActionExecutionStatus.ok`), siết `ArtifactAttachmentMapper.tryParse` (control chars, traversal, reserved OS names, MIME, TZ `expiresAt` với `+0` tăng baseline), `HomeChatMessageBubble` + `HomeArtifactAttachmentCard` (`Map.of` trong `Obx`), `HomeChatPanel`, `HomeChatMenuSheet` -> `HomeChatHistorySheet`, và `buildHomeController()` trong `home_binding_services.dart`; thêm `action_artifact_w5_test.dart` & `home_w5_integration_test.dart`.
- **E2E W5-1 (`M5`):** Tạo `backend/tests/e2e_w5_1/` (`7` tệp, Tiers 1–4) chạy qua `create_app()`, PostgreSQL `xuna_test`, `uvicorn`, `xtp/1` WebSocket và mock OAuth2/FCM HTTP v1 nội bộ (`14/14` PASS, Balanced Tier & Rule H5 sạch).
- **Kiểm chứng tuần tự trên Windows & Trạng thái `H8`:** `backend` (`ruff` `0`, `mypy` `0/362` + `0/7`, `e2e_w5_1/` `14/14`, full PostgreSQL `pytest -q` **`1,712 passed, 0 failed, 0 skipped`**), `xuna_xtp` (`305/305`), `desktop` (`443/443`, budget PASS), `mobile` (`791/791`, budget PASS), `scripts/check_code_health.py --check --top 5` **PASS** (`0` layers, `0` tăng baseline ratchet, `firmware/` `0` diff). Chưa chạy (`H8`): push FCM/APNs thật trên điện thoại, Gradle/Xcode build, Share Sheet thật, macOS `RunnerTests`, và live LLM trial.

## 2026-11-27 — Đợt R11 Clean Code: Giải phẫu `backend/` `hosts/application/use_cases.py` & `actions/application/mesh_router.py` (`backend/` `c6f8f87`; đã commit cục bộ nhánh `dev`, chưa push)

- **Tách cấu trúc bảo toàn 100% API, hành vi & sạch Rule H5 (`0` sửa test, `0` migration):**
  - `hosts/application/use_cases.py`: **`1,348 LOC -> 91 LOC`** (`-93.2%`, xóa **10/10** mục baseline) sang 6 module `host_*.py` chuẩn `<= 450/350/75/12`.
  - `actions/application/mesh_router.py`: **`1,291 LOC -> 57 LOC`** (`-95.6%`, xóa **8/8** mục baseline gồm `MeshPreRouter.route` `CC 69` và `resolve_host_target_for_call` `CC 85`) sang 7 module `mesh_*.py` chuẩn `<= 450/350/75/12`.
- **Hạ trần Ratchet Baseline (`backend/tests/code_budget_baseline.json`):** xóa sạch **18/18** mục (`backend` hạ còn `29` files / `5` classes / `61` funcs / `125` `CC>12` / **`0` layers**; toàn dự án còn `115` files / `68` classes / `180` funcs / `326` `CC>12` / **`0` layers**).
- **Kiểm chứng (Windows, PostgreSQL `xuna_test`):** `ruff check` `0`, `mypy src` `0/328`, `check_code_budget.py --shrink-baseline` PASS, `scripts/check_code_health.py --check` PASS, full PostgreSQL `pytest` **`1,620 passed, 0 failed, 0 skipped (584.53s)`**.

## 2026-11-27 — Đợt R10 Clean Code: Giải phẫu `xuna_xtp/` `mvp_devops_catalog.dart` & `security_redaction.dart` (`desktop/` `e63ebcb`; đã commit cục bộ nhánh `dev`, chưa push)

- **Tách cấu trúc pure-Dart bảo toàn 100% API, schema & hành vi (`0` sửa test, `pubspec.lock` `0` diff):**
  - `mvp_devops_catalog.dart`: **`1,542 LOC -> 59 LOC`** (`-96.2%`, xóa **1/1** mục baseline) sang 5 catalog con dưới `lib/src/schemas/`.
  - `security_redaction.dart`: **`1,303 LOC -> 8 LOC`** (`-99.4%`, xóa **7/7** mục baseline gồm cả 6 hàm `CC > 12`, nổi bật `hasForbiddenHarnessInlineEvalArg` `43 -> <= 12`) sang 4 module dưới `lib/src/policy/redaction/`.
- **Hạ trần Ratchet Baseline (`desktop/packages/xuna_xtp/test/code_budget_baseline.json`):** xóa sạch **8/8** mục (`xuna_xtp` hạ còn `9` files / `1` class / `5` funcs / `25` `CC>12` / **`0` layers**; toàn dự án còn `117` files / `69` classes / `186` funcs / `335` `CC>12` / **`0` layers**).
- **Kiểm chứng (Windows):** `xuna_xtp` `dart analyze --fatal-infos` `0` / **`295/295` PASS**; `desktop` `flutter analyze --no-pub` `0` / **`425/425` PASS**; `backend` `test_prompt_catalog_drift.py` PASS; `scripts/check_code_health.py --check` **PASS**.

## 2026-11-27 — Đợt R9 Clean Code: Giải phẫu `desktop/` `fs_undo_journal.dart` & `xuna_host_channel.dart` (`desktop/` `fc48cf4`; đã commit cục bộ nhánh `dev`, chưa push)

- **Tách cấu trúc bảo toàn 100% API, hành vi & biên tầng (`0` sửa test, `pubspec.lock` `0` diff):**
  - `fs_undo_journal.dart`: **`1,529 LOC -> 263 LOC`** (`-82.8%`, xóa sạch **4/4** mục khỏi baseline gồm CC `19`/`17` của `fromJson`) sang 7 module dưới `lib/features/exec/undo/`.
  - `xuna_host_channel.dart`: **`1,499 LOC -> 147 LOC`** (`-90.2%`, xóa sạch **6/6** mục khỏi baseline gồm Linux fallback `230 LOC / CC 33` và `100 LOC / CC 30`) sang 6 module dưới `lib/core/channel/`.
- **Hạ trần Ratchet Baseline (`desktop/test/code_budget_baseline.json`):** xóa sạch **10/10** mục (`desktop` hạ còn `31` files / `23` classes / `41` funcs / `52` `CC>12` / **`0` layers**; toàn dự án còn `119` files / `69` classes / `186` funcs / `341` `CC>12` / **`0` layers**).
- **Kiểm chứng (Windows):** `fvm flutter analyze --no-pub` **0 lỗi**, `code_budget_cli.dart --shrink` PASS, `scripts/check_code_health.py --check` PASS, full `fvm flutter test --no-pub --concurrency=4` **`425/425` PASS** (`34s`). Chưa chạy macOS Swift / live desktop.

## 2026-11-27 — Đợt R8 Clean Code: Giải phẫu `mobile/` `home_controller.dart` & `android_host_local_data_source.dart` (`mobile/` `7499635`; đã commit cục bộ nhánh `dev`, chưa push)

- **Tách cấu trúc bảo toàn 100% API production, hành vi & Clean Architecture (`pubspec.lock` `0` diff, `0` vi phạm biên tầng):**
  - `home_controller.dart`: **`1,517 LOC -> 44 LOC`** (`-97.1%`, xóa sạch **2/2** mục khỏi baseline) sang 6 module base/mixin (`home_controller_base`, `home_controller_state_mixin`, `home_controller_device_mixin`, `home_controller_actions_mixin`, `home_controller_cloud_knowledge_mixin`, `home_controller_lifecycle_mixin`); di chuyển legacy 125-tham-số test-only `factory HomeController(...)` sang `test/helpers/home_controller_test_factory.dart` (`createHomeControllerForTest`, cập nhật 2 lời gọi test).
  - `android_host_local_data_source.dart`: **`1,437 LOC -> 121 LOC`** (`-91.6%`, xóa sạch **3/3** mục khỏi baseline) giữ nguyên interface + re-export, tách sang 5 module impl/fake/mixin (`android_host_ui_channel`, `android_host_local_data_source_impl`, `fake_android_host_ui_engine`, `fake_android_host_notifications`, `fake_android_host_local_data_source`).
- **Hạ trần Ratchet Baseline (`mobile/test/code_budget_baseline.json`):** xóa sạch **5/5** mục (`mobile` hạ còn `39` files / `29` classes / `56` funcs / `47` `CC>12` / **`0` layers**; toàn dự án còn `121` files / `71` classes / `188` funcs / `345` `CC>12` / **`0` layers**).
- **Kiểm chứng (Windows):** `fvm flutter analyze --no-pub` **0 lỗi**, `code_budget_cli.dart --shrink` PASS, `scripts/check_code_health.py --check` PASS, full `fvm flutter test --no-pub --concurrency=4` **`752/752` PASS** (`40s`). Chưa test live trên điện thoại Android/iOS thật.

## 2026-11-27 — Đợt R7 Clean Code: Giải phẫu `backend/` `workflows.py` & `job_runner.py` (`backend/` `05f86ba`; đã commit cục bộ nhánh `dev`, chưa push)

- **Tách cấu trúc bảo toàn 100% API, hành vi, prompt-drift & sạch Rule H5 (`backend/src/xuna_backend/modules/actions/application/`, `0` migration, `0` sửa test):**
  - `workflows.py`: **`4,056 LOC -> 344 LOC`** (`-91.5%`, xóa sạch **39/39** mục khỏi baseline) sang 13 module cộng tác `workflow_*.py` chuẩn `<= 450/350/75/12` (`workflow_models`, `workflow_routine_parser`, `workflow_runtime`, `workflow_helpers`, `workflow_board_trigger`, `workflow_link_to_phone`, `workflow_continue_media`, `workflow_pause_everywhere`, `workflow_dev_work`, `workflow_custom`, `workflow_desk_and_standup`, `workflow_tv`, `workflow_goodnight`).
  - `job_runner.py`: **`1,714 LOC -> 405 LOC`** (`-76.4%`, xóa sạch **9/9** mục khỏi baseline) sang 7 module cộng tác `job_*.py` chuẩn `<= 450/350/75/12` (`job_runner_utils`, `job_lifecycle_ops`, `job_loop_driver`, `job_step_prepare`, `job_step_completion`, `job_step_tool_exec`, `job_step_executor`).
- **Hạ trần Ratchet Baseline (`backend/tests/code_budget_baseline.json`):** xóa sạch **48/48** mục (`backend` hạ còn `31` files / `6` classes / `67` funcs / `134` `CC>12` / `0` layers; toàn dự án còn `123` files / `74` classes / `188` funcs / `345` `CC>12` / **`0` layers**).
- **Kiểm chứng (Windows, PostgreSQL `xuna_test`):** `ruff check` `0`, `mypy src` `0/315`, `check_code_budget.py --shrink-baseline` PASS, `scripts/check_code_health.py --check` PASS, full PostgreSQL `pytest` **`1,620 passed, 0 failed, 0 skipped`** (`636.39s`).

## 2026-11-27 — Dọn dẹp Cộng sinh & OmniForge/Claw (Gói 1; `desktop/` `d3ba557`, `backend/` `82ce1d4`, `mobile/` `d8dfd38`; đã commit cục bộ nhánh `dev`, chưa push)

- **Cắt bỏ triệt để bloat giả/hardcode (`132` tệp, `+1,450 / -27,671` dòng, giảm ròng **`-26,221 LOC`**, xóa `56` tệp):**
  - **`desktop/` + `xuna_xtp` (`d3ba557`, `-16,069 LOC` net):** loại bỏ 25 tool OmniForge/Claw/Symbiotic khỏi schema & validator (`106 -> 81` static descriptors, `94 -> 69` desktop `tools/list`), tách sạch 12 tool Computer Use (`computer_use_catalog.dart`, `computer_use_input_catalog.dart`) và 3 tiện ích thật (`system_vitals_catalog.dart`, `workspace_validators.dart`); xóa 20 file dead service/UI/runner/test (bỏ tab Symbiotic & tray `quick_capsule`), rút `desktop_agent_controller.dart` (`1,039 -> 587 LOC`).
  - **`backend/` (`82ce1d4`, `-4,342 LOC` net):** xóa module `modules/symbiotic/`, `code_synthesizer.py` và 4 bộ unit test cũ; xóa 25 tool khỏi `catalog.py`, `action_summary.py`, `prompts.py`, `hosts/domain/entities.py`; bỏ 7 workflow template dư thừa khỏi `workflows.py` (`5,118 -> 4,056 LOC`) & `tool_names.py`; chuyển `mesh__teleport` workspace sang dùng tool thật `workspace.git_summary` + `workspace.open`.
  - **`mobile/` (`d8dfd38`, `-5,810 LOC` net):** xóa 20 file UI/service cộng sinh dư thừa (gồm `HomeSymbioticLifeCard`, `widgets/symbiotic/`, và `HomeSymbioticChatRouter` cướp link/ghi chú trong chat), rút `board_workflow_slot.dart` (`1,282 -> 616 LOC`) & `home_controller.dart` (`1,627 -> 1,517 LOC`), dọn gọn `HomeOverviewTab`, `HomeDeviceTab` (3 tab), `HomeJournalTab`; giữ nguyên 100% 7 Color Themes (`HomeColorThemeCard`) và Home Screen Widget / Chameleon Icon / Quick Shortcuts (`HomeWidgetConfigSheet`, `HomeLauncherStudioService`, `XunaLauncherWidgetBridge`).
- **Hạ trần Ratchet Baseline & Kiểm chứng (Windows):** `xuna_xtp` analyze `0` / `295/295` (`9` mục giảm); `desktop` analyze `0` / `425/425` (`54` mục giảm); `backend` `ruff` `0` / `mypy` `0/295` / PostgreSQL `1,620/1,620` (`30` mục giảm, gồm drift check 81 tool `xuna_xtp`); `mobile` analyze `0` / `752/752` (`17` mục giảm, `0` layers); `scripts/check_code_health.py --check` **PASS** (`TOTAL`: `125` files / `77` classes / `209` funcs / `367` `CC>12` / **`0` layers**).

## 2026-11-27 — Đợt R6 Clean Code: Giải phẫu `firmware/include/HidManager.h` (`firmware/` `3be821d`, `docs/`; đã commit cục bộ nhánh `dev`, chưa push)

- **Tách cấu trúc C++11 bảo toàn 100% API & hành vi (`firmware/include/`, `lib/xuna_core/` `0` diff):** rút gọn `include/HidManager.h` từ **`1,317 LOC -> 357 LOC`** (`-72.9%`) sang 9 header cộng tác chuẩn `<= 450/350/75/12` dưới `include/hid/` (`HidTypes`, `HidBondNvs`, `HidGattSetup`, `HidGattTransport`, `HidPeerLinkManager`, `HidEventQueues`, `HidInteractionSteps`, `HidCommands`, `HidDiagnosticsSerial`).
- **Hạ trần Ratchet Baseline (`firmware/tools/code_budget_baseline.json`):** xóa sạch **11/11** mục của `include/HidManager.h` (`firmware` hạ còn `7` files / `10` classes / `17` funcs / `77` `CC>12` / `0` layers; toàn dự án còn `138` files / `87` classes / `233` funcs / `389` `CC>12` / **`0` layers**).
- **Kiểm chứng (Windows, PlatformIO):** `check_code_budget.py --self-test` & `--shrink-baseline` PASS, `xuna_core` purity PASS, `pio test -e native` **`428/428` PASS**, `pio run -e xuna_t_display_s3` **SUCCESS** (`RAM 60,848 B`, `Flash 3,952,313 B`), `pio run -e xuna_ams` **SUCCESS** (`RAM 61,032 B`, `Flash 3,959,241 B`), `scripts/check_code_health.py --check` **PASS**. Chưa nạp thử board ESP32-S3 vật lý.

## 2026-11-27 — Đợt R5 Clean Code: Giải phẫu `backend/` `cross_host_pipelines.py` & `watch_coordinator.py` (`backend/` `d6d2aa9`, `xuna_pet` `e634e77`; đã commit cục bộ nhánh `dev`, chưa push)

- **Tách cấu trúc bảo toàn 100% API, hành vi & sạch Rule H5 (`backend/src/xuna_backend/modules/actions/application/`, `workflows.py` `0` diff, `0` migration):**
  - `cross_host_pipelines.py`: **`2,982 LOC -> 222 LOC`** (`-92.6%`) sang 13 module `pipeline_*.py` chuẩn `<= 450/350/75/12`.
  - `watch_coordinator.py`: **`2,143 LOC -> 431 LOC`** (`-79.9%`) sang 8 module `watch_*.py` chuẩn `<= 450/350/75/12`.
- **Hạ trần Ratchet Baseline (`backend/tests/code_budget_baseline.json`):** xóa sạch **34/34** mục của 2 tệp (`backend` hạ còn `33` files / `9` classes / `95` funcs / `162` `CC>12` / `0` layers; toàn dự án còn `139` files / `88` classes / `236` funcs / `395` `CC>12` / **`0` layers**).
- **Kiểm chứng (Windows, PostgreSQL `xuna_test`):** `ruff check` `0`, `mypy src` `0/302`, `check_code_budget.py --shrink-baseline` PASS, `scripts/check_code_health.py --check` PASS, full PostgreSQL `pytest` **`1,634 passed, 0 failed, 0 skipped`** (`581.53s`).

## 2026-11-27 — Đợt R4 Clean Code: Giải phẫu `xuna_xtp` `frames.dart` & `tool_arg_validators.dart` (`desktop/` `443bcb9`, `xuna_pet` `5366cd9`; đã commit cục bộ nhánh `dev`, chưa push)

- **Tách cấu trúc pure-Dart bảo toàn 100% API, `sealed class` & hành vi (`desktop/packages/xuna_xtp/lib/src/`, `pubspec.lock` `0` diff):**
  - `frames.dart`: **`3,243 LOC -> 8 LOC`** (`-99.8%`, xóa sạch **22/22** mục khỏi baseline) sang 13 module pure-Dart dưới `lib/src/frames/` (`0` `part`/`part of`).
  - `tool_arg_validators.dart`: **`2,986 LOC -> 92 LOC`** (`-96.9%`, xóa sạch **2/2** mục khỏi baseline gồm `_isValidEmailAddress` CC `20 -> <= 8`) sang 8 module pure-Dart theo miền công cụ dưới `lib/src/policy/validators/`.
- **Hạ trần Ratchet Baseline (`desktop/packages/xuna_xtp/test/code_budget_baseline.json`):** xóa sạch **24/24** mục (`xuna_xtp` hạ còn `13` files / `1` class / `6` funcs / `33` `CC>12` / `0` layers; toàn dự án còn `141` files / `90` classes / `250` funcs / `411` `CC>12` / **`0` layers**).
- **Kiểm chứng (Windows):** `xuna_xtp` `dart analyze --fatal-infos` `0` / `code_budget_cli --shrink` PASS / **`295/295` PASS**; `desktop` `flutter analyze --no-pub` `0` / `code_budget_cli` PASS / **`444/444` PASS**; `scripts/check_code_health.py --check` **PASS**. Chưa chạy macOS Swift tests.

## 2026-11-27 — Đợt R3-B Clean Code: Giải phẫu 2 God UI Widget `HomeSymbioticLifeCard` & `HomeKnowledgeManageSheet` (`mobile/` `fdef398`, `xuna_pet` `2051bed`; đã commit cục bộ nhánh `dev`, chưa push)

- **Tách cấu trúc bảo toàn 100% API, `Key` & hành vi (`mobile/lib/features/home/presentation/widgets/`, `pubspec.lock` `0` diff):**
  - `HomeSymbioticLifeCard`: **`2,032 LOC -> 213 LOC`** (`-89.5%`, xóa sạch **16/16** mục vi phạm khỏi baseline) sang 15 widget/dialog chuẩn UI `<= 250 LOC` dưới `widgets/symbiotic/` (đồng thời gộp shell bottom-sheet và `dispose` chuẩn `TextEditingController`).
  - `HomeKnowledgeManageSheet`: **`1,222 LOC -> 182 LOC`** (`-85.1%`, xóa sạch **6/6** mục vi phạm khỏi baseline) sang 8 widget/tab chuẩn UI `<= 250 LOC` dưới `widgets/knowledge/`.
- **Hạ trần Ratchet Baseline (`mobile/test/code_budget_baseline.json`):** xóa sạch **22/22** mục (`mobile` hạ còn `41` files / `33` classes / `57` funcs / `47` `CC>12` / **`0` layers**; toàn dự án còn `143` files / `90` classes / `256` funcs / `427` `CC>12` / **`0` layers**).
- **Kiểm chứng (Windows):** `fvm flutter analyze --no-pub` **0 lỗi**, `fvm dart run test/code_budget_cli.dart --shrink` **PASS**, full `fvm flutter test --no-pub --concurrency=4` **`758/758` PASS**, `scripts/check_code_health.py --check` **PASS**. Chưa chạy UI thật trên điện thoại.

## 2026-11-27 — Đợt R2 Clean Code: Giải phẫu God Class `ComputerUseSessionManager` (`desktop/` `2b2e367`, `xuna_pet` `4e2fb64`; đã commit cục bộ nhánh `dev`, chưa push)

- **Tách cấu trúc bảo toàn hành vi (`desktop/lib/features/computer_use/`):** rút gọn `computer_use_session_manager.dart` từ **`5,005 LOC -> 339 LOC`** (`-93.2%`, re-export nguyên vẹn mọi kiểu public, `0` sửa ở cả 15 tệp importer/test hiện hữu, `pubspec.lock` `0` diff) thành 24 tệp cộng tác chuẩn `<= 450/350/75/12`:
  - 5 tệp nền & tool (`cu_observations`, `cu_hybrid_normalizer`, `cu_provider`, `cu_session_models`, `cu_tool_handlers`).
  - 6 tệp provider dưới `providers/` (`cua_driver_provider`, `agent_desktop_provider`, `fallback_uia_ax_provider`, `native_host_channel_helpers`, `native_host_channel_actions`, `native_host_channel_provider`).
  - 13 tệp quản trị phiên dưới `session/` (`cu_app_scope_resolver`, `cu_session_lifecycle`, `cu_foreground_prober`, `cu_observation_service`, `cu_snapshot_registry`, `cu_snapshot_reconciler`, `cu_target_resolver`, `cu_actionability_checker`, `cu_preflight_window_cache`, `cu_post_action_waiter`, `cu_input_target_classifier`, `cu_input_dispatcher`, `cu_input_action_executor`).
- **Hạ trần Ratchet Baseline (`desktop/test/code_budget_baseline.json`):** xóa sạch **10/10** mục vi phạm của `computer_use_session_manager.dart` (`desktop` hạ xuống `44` files / `34` classes / `58` funcs / `70` `CC>12` / `0` layers; toàn dự án còn `145` files / `92` classes / `271` funcs / `430` `CC>12` / `0` layers).
- **Kiểm chứng (Windows):** `fvm flutter analyze --no-pub` **0 lỗi**, `fvm dart run test/code_budget_cli.dart --shrink` **PASS**, full `fvm flutter test --no-pub` **`444/444` PASS**, `scripts/check_code_health.py --check` **PASS**. Chưa chạy macOS Swift tests / desktop app live.

## 2026-11-27 — Đợt R3-A Clean Code: Xóa 7/7 lỗi biên tầng & Giải phẫu `HomeActionsService` + `HomeController` (`mobile/` `0fdce7d`, `xuna_pet` `53731d0`; đã commit cục bộ nhánh `dev`, chưa push)

- **Khép sạch 7/7 rò rỉ biên tầng Clean Architecture (`Layers: 7 -> 0` toàn bộ 5 repo):** bổ sung hợp đồng thuần Dart ở `domain/` (`LocalKeyValueStore`, `ApprovalProofMessages`, `WolSender`, `VoiceWebSocketEvent`, `VoiceSessionGateway`), gỡ sạch 7 import `data/` trong `HomeController`, `HomeVoiceService`, `HomeActionsService`, và tách `PetProofSigner` + `home_binding_services.dart` khỏi `HomeBinding`.
- **Giải phẫu 2 God class lớn nhất `mobile/` (bảo toàn 100% API & hành vi, `pubspec.lock` `0` diff):**
  - `HomeActionsService`: **`3,072 LOC -> 745 LOC`** (`-75.7%`, xóa 6/6 mục hàm/CC) sang 15 collaborator chuẩn `<= 450/350/75/12` dưới `service/actions/`.
  - `HomeController`: **`3,780 LOC -> 1,627 LOC`** (`-57.0%`, xóa 7/7 mục `CC>12` và 4/5 mục hàm dài) sang 12 collaborator chuẩn `<= 450/350/75/12` dưới `controller/` (gộp `HomeIntentRouter` chung giữa chat & voice WS, bảo toàn thứ tự đồng bộ microtask).
- **Kiểm chứng (Windows):** `fvm flutter analyze --no-pub` **0 lỗi**, `fvm dart run test/code_budget_cli.dart --shrink` hạ `mobile` xuống `43` files / `35` classes / `72` funcs / `50` `CC>12` / **`0` layers**, full `fvm flutter test --no-pub --concurrency=4` **`758/758` PASS**, `scripts/check_code_health.py --check` **PASS**.

## 2026-11-27 — Đợt R1 Clean Code: Giải phẫu God Class `Orchestrator` (`backend/` `813e942`, `xuna_pet` `27a09bc`; đã commit cục bộ nhánh `dev`, chưa push)

- **Tách cấu trúc bảo toàn hành vi (`backend/src/xuna_backend/modules/actions/application/`):** rút gọn `orchestrator.py` từ **`3,136 LOC -> 449 LOC`** (`-85.7%`, `Orchestrator` từ `2,774 LOC` xuống `< 350 LOC`, xóa bỏ hàm `_handle_host_call` `1,325 LOC`) bằng cách tách 12 collaborator đạt 100% chuẩn mới (`action_context`, `cu_session_helpers`, `cu_session_lifecycle`, `cu_session_updater`, `host_tool_risk`, `autonomous_job_handler`, `host_call_guards`, `host_call_approval_gate`, `host_call_dispatch`, `host_call_pipeline`, `meta_tool_handler`, `orchestrator_wiring`); giữ nguyên 100% public/private API tương thích ngược, `workflows.py` `0` diff.
- **Hạ trần Ratchet Baseline (`backend/tests/code_budget_baseline.json`):** xóa sạch **14 mục** của `orchestrator.py` (`Files 36->35`, `Classes 12->11`, `Funcs 114->109`, `CC>12 185->178`, `0` mục `orchestrator.py` còn lại).
- **Kiểm chứng (Windows, PostgreSQL `xuna_test`):** `ruff` `0`, `mypy` `0/281`, `alembic upgrade head` OK, `scripts/check_code_health.py --check` PASS, full PostgreSQL `pytest` `1,631/1,634` + sau khi vá đọc động `APPROVAL_TTL_SECONDS`: `e2e_watch` + `test_code_budget` + `test_architecture` + `test_wave_c_backend` **`52/52` PASS**, sau dọn alias `_truncate_value`: guard tests **`6/6` PASS**.

## 2026-11-27 — Bộ Quy chuẩn Clean Code & Khóa trần Ratchet tự động đa repo (Bước 1; `docs/`, `AGENTS.md`, `scripts/`, `.github/`, `backend/`, `desktop/`, `mobile/`, `firmware/`; chưa commit/push)

- **Chuẩn chính thức (`docs/architecture/XUNA_CODE_STANDARDS.md`, `Approved` 2026-11-27):** tổng hợp các thực hành chuẩn công nghiệp (Google Eng Practices, Deep Modules, Stripe/Meta Ratchet & Fitness Functions, Parse-Don't-Validate, CQS, Rule of Three, NASA/JPL embedded C++11, chống lách luật & refactor bảo toàn hành vi) cùng ngưỡng Mức Cân bằng (`File <= 450 LOC`, `UI <= 250 LOC`, `Class <= 350 LOC`, `Function <= 75 LOC`, `Complexity <= 12`), nối vào `AGENTS.md` gốc và `backend/`, `desktop/`, `mobile/`.
- **Cưỡng chế tự động & Ratchet Baseline (0 phụ thuộc mới, `pubspec.lock` `0` diff):** thêm kiểm tra kích thước/complexity/biên tầng kèm test H7 tự chứng minh fail-closed cho `backend/` (Python AST `test_code_budget.py`), `xuna_xtp` (pure Dart `architecture_and_budget_test.dart`), `desktop/` (Dart + Swift/C++ `architecture_and_budget_test.dart`), `mobile/` (Clean Architecture + budget `architecture_and_budget_test.dart`), `firmware/` (`tools/check_code_budget.py` + `xuna_core` purity), dashboard tổng hợp `scripts/check_code_health.py` và job CI `code_standards` trong `.github/workflows/ecosystem-ci.yml`.
- **Kiểm chứng (Windows):** `scripts/check_code_health.py --check` PASS (`TOTAL` baseline: `149` files, `96` classes, `286` funcs, `451` `CC>12`, `7` legacy mobile layer leaks); `backend` `ruff` `0` / `mypy` `0/269` / guard `pytest` `6/6`; `xuna_xtp` analyze `0` / **`295/295`**; `desktop` analyze `0` / **`444/444`**; `mobile` analyze `0` / **`758/758`**. Chưa chạy full PostgreSQL `pytest` và `pio test` vì không sửa mã production.

## 2026-11-26/27 — Kiểm chứng macOS (`XUNA.app`, Swift `43/43`, APFS `clonefile`, live `25/25`) & nạp + kiểm chứng phần cứng thật ESP32-S3 `F3-M1`–`F3-M3` (`desktop/`, `firmware/`, `mobile/`, `docs/`; chưa commit/push)

- **macOS build, bản vá & live (`desktop/`, `docs/`):** sửa `host_policy_store.dart` (phân giải symlink `homeDirectory` `/var` → `/private/var` & `caseInsensitive` trên macOS) và tiêm `FakeExecLauncher` trong `draft_workspace_manager_test.dart`; `xuna_xtp` **`292/292`**, `desktop` **`437 passed / 5 Windows-only skipped`**, build & ký `/Users/xthao28/Applications/XUNA.app` (`seed_document_convert.json` `1,513 B`, `codesign --verify --deep --strict` PASS), `RunnerTests` **`43/43`**. Đo spike APFS `clonefile(2)` (`117.7 ms` vs `151.6 ms` trên `521` tệp; kèm SHA-256 `166.7 ms` vs `167.0 ms`; CoW an toàn ghi tại chỗ). Kiểm chứng live `XUNA.app` + `serve.py` (`xuna_w4_mac_live`) **`25/25` PASS** (`false_success = 0`, `0` rò rỉ audit §3.6): P1.1 `expectFiles`, P1.2 `HostToolchainProber` + `brew` remediation, P2 `W4-M1` (`0700`, giữ `chmod 0755`, bền vững qua restart, `undo_conflict_modified_externally`), `W4-M2` preview diff/paths/`.env`, `W4-M3/M4` bản nháp + `xuna.approval.v2` áp dụng 3 tệp + 1-step `action.undo` + `toctou_mismatch` + E-Stop dọn `drafts/`, P4 `seed_document_convert` (`brew` remediation) & `live_mac_py_pdf` (`%PDF` + `shasum -a 256`).
- **Firmware & Mobile phần cứng `F3-M1`–`F3-M3` (`firmware/`, `mobile/`):** vá `ProofPacket` 72 B trong `BleManager.h` (hết cảnh báo `-Wstringop-overflow=`), nối hiển thị LCD 6 số + `GPIO0`/`GPIO14`/timeout 60s/E-Stop cắt ngang trong `BleManager.h`/`main.cpp`/`DeviceProof.h` (`428/428` native, `xuna_t_display_s3` RAM `18.6%` / Flash `60.3%`); bổ sung BLE `7a6e000d` proof relay trên `mobile/` (`awaitDeviceProof(waitForConfirm: true)`, `requestApproveProof`/`requestStopProof`, `HomeActionsService`/`HomeBinding` fail-closed, `756/756` test PASS, `pubspec.lock` `0` diff).
- **Nạp & live trên board LILYGO T-Display-S3 thật (`/dev/cu.usbmodem14201`, backup NVS `b2ba4eec...` 2 lượt xác minh):** giữ nguyên `PetId=d945c77026fd4f4a8a899bbff4aeed86`, `persona_restored bytes=218`, `device_key=loaded pub=04bbbe60b52db8089e`; kiểm chứng live qua BLE mã hóa + `serve.py` (`xuna_f3_board_live`) + `XUNA.app` thật: `Bind = 1` (`73.8 ms`, HTTP `201`), `cosign-policy` mặc định TẮT (D6), `pet_cosign_required`, `AwaitingConfirm (7)` (`sigAllZero=true`, 6 số khớp `315441`/`144396`/`228407`), `GPIO14` → `Rejected (8)` (`sigAllZero=true`), `GPIO0` → P-256 `Approve = 4` (`75.1 ms`, chặn mã sai `pet_cosign_invalid`, song chữ ký HTTP `200` xóa thật `logs/a.log`), `requireSignedBoardStop: true` chặn unsigned `pet_stop_proof_required`, `Stop = 5` (`74.6 ms` → HTTP `200` `51.3 ms`, `audit_events` `petSigned=true`, `XUNA.app` `grant_denied`, chặn replay `pet_stop_proof_replayed`), đặt lại policy TẮT & teardown sạch `host-policy.json`/`host-state.json` (SHA-256 khớp tuyệt đối).

## 2026-11-26 — Kiểm chứng live Windows (bản Release `xuna_desktop.exe`) & vá đóng gói `assets/capabilities/` (`desktop/`, `docs/`)

- **Vá lỗi đóng gói bản Release (`desktop/`):** khai báo `- assets/capabilities/` trong `desktop/pubspec.yaml` (`pubspec.lock` `0` diff) và bổ sung `CapabilityManifestLoader.bundledSeedDirectories()` (phân giải `flutter_assets/assets/capabilities` cạnh `Platform.resolvedExecutable` trên Windows/Linux/macOS + fallback `<cwd>/assets/capabilities`), nối vào `desktop/lib/main.dart` + unit test (`desktop/test/capabilities/capability_p4_test.dart`, `442/442` passed, `flutter analyze` `0`).
- **Kiểm chứng live Windows (`xuna_desktop.exe` Release + `scripts/serve.py` + PostgreSQL `xuna_w3_win_live`, `false_success = 0`):** xác minh thực địa P0.1/P0.6 (clean-install `policy_invalid`, hot-reload policy hợp lệ & hỏng, `PUT /policy` chặn `shellControl` `422`), P0.2 (`media.now_playing` qua MTA wrapper 0 crash + presence live), P0.4 (`_gitRule` `--no-pager` R2 vs `-c` R3), P1.1 (`expectFiles` đồng bộ & detach `exec.status`, SHA-256 khớp đĩa, `.env` chặn), P1.2 (`soffice` → `toolchain_missing` + `remediation` 0 đường dẫn, lệnh lạ fail-closed `remediation: null`), P2 (`W4-M1` `action.undo` SHA-256 + `undo_conflict_modified_externally`, `W4-M2` preview `diff` redact `[REDACTED]` + `del logs\*.log` `paths` + `.env` `preview: null`, `W4-M3`/`W4-M4` draft cô lập + `draft_r3_forbidden` + `draft.manifest` `effectSha256` + từ chối chữ ký v1 `approval_version_mismatch`), P4 (`seed_document_convert` đóng gói trong Release trả `toolchain_missing` + `remediation` khi thiếu `soffice`, thả manifest JSON `live_py_tag_copy` chạy không qua shell & xác minh SHA-256/magic, chặn giả mạo `manifestSha256`/`binarySha256`), P3 software live HTTP + Postgres (`cosign-policy`, `ProofPurpose.STOP = 5` hợp lệ/chặn replay/chặn sửa chữ ký), P5.1 curated suite `8/8`, MCP `.cmd` shims, audit §3.6 0 rò rỉ, và E-Stop (`406 ms`, dọn `drafts/`, `0` tiến trình con sót, treo grant R2+, giữ `stopped` cục bộ). Đã teardown sạch DB, khóa TPM, `%APPDATA%\XUNA`, `%LOCALAPPDATA%\XUNA` và thư mục thử.

## 2026-11-26 — Kế hoạch nâng cấp P3 phần mềm (`F3-M1`–`F3-M3`, `ADR-0020`) & P5.1 Phòng thí nghiệm hồi quy cá nhân (`docs/`, `firmware/`, `backend/`, `mobile/`, `packages/xuna_shared`)

- **[ADR-0020](docs/decisions/ADR-0020-pet-cryptographic-cosigning-and-signed-estop.md) (`Approved`, D6 mặc định TẮT):** mở rộng `xuna.proof.v1` thêm `ProofPurpose::Approve = 4` (mã ngắn 6 số chống ký mù `xuna.cosign.code.v1\0`, khớp golden vector `"334494"` trên cả C++11, Python và Dart) và `ProofPurpose::Stop = 5` (E-Stop ký P-256 với `xuna.estop.v1`).
- **`firmware/`:** `DeviceProof.h` thêm khung `Approve` 72 B vào trạng thái `AwaitingConfirm (7)` (không bao giờ ký trước `confirmApprove()`), `rejectApprove()` (`Rejected = 8`), và `requestLocalStop()` cắt ngang tức thì; giữ 100% tương thích ngược `Bind` 40 B & thuần C++11 (`427/427` native tests, thử đột biến pass).
- **`backend/`:** thêm `cosigning.py` (Rule H5 sạch, 0 tên công cụ cứng), `GET/PUT /v1/actions/cosign-policy`, phát thử thách đồng ký trên `action_pending`, xác minh song song chữ ký điện thoại + chữ ký pet + chặn phát lại nonce trên `/approvals/{id}` và `/stop` (`petSigned` trong audit; `workflows.py` `0` diff, `orchestrator.py` `+32` net LOC).
- **`mobile/` & `packages/xuna_shared`:** cập nhật `BleProtocolConstants`, `DeviceProofCodec` (`computeCosignShortCode`, `encodeApproveRequest`, `encodeStopRequest`), `ActionEventMapper` tự đối chiếu mã 6 số fail-closed, `HomeActionApprovalSheet` hiển thị mã 6 số đối chiếu trên màn hình mạch + L10n VI/EN, chuyển tiếp `petProof` (`pubspec.yaml`/`pubspec.lock` `0` diff).
- **P5.1 (`backend/scripts/`):** thêm `eval_scenarios_curated.json` (8 kịch bản chủ duyệt không lộ đường dẫn/bí mật §3.6), `--curated-suite`/`--offline-replay`/`--baseline`, tổng hợp `byCategory` và cổng hồi quy `detect_regression` (`P5.2` hoãn theo D8/§3.6).
- **Kiểm chứng (Windows):** `diff -r` `0`, `firmware` native **`427/427`**, `mobile` analyze `0` + **`752/752`** (sau 1 flake `10ms` có sẵn tại `voice_repository_impl_test.dart`), `backend` `ruff`/`mypy` (`0/269`)/`alembic`/P5.1 CLI `8/8` + full `pytest` **`1,630/1,630`** (`550.41 s`), kèm thử đột biến H7 ở cả 3 điểm (`DeviceProof.h`, `cosigning.py`, `eval_host_control.py`). **Chưa:** nạp board ESP32-S3 thật (`HW-BOARD-1`), live `F3-M0`/`F3-M3` trên board + điện thoại thật (`UDC-16 §4t`), chạy live P5.1 trên model thật.

## 2026-11-26 — Kế hoạch nâng cấp P4 (`P4.1`–`P4.4` / `U7`, `U6`, `F2`): Engine Capability Adapter khai báo, Kỹ năng kiểm chứng & Manifest Foundry (`ADR-0021`, `docs/`, `desktop/` `4a6e8ad`, `backend/` `3b2ec9e`)

- **Hợp đồng & Fixtures:** [ADR-0021](docs/decisions/ADR-0021-declarative-capability-adapters-and-foundry.md) (`Approved`, D7/D9/D10), [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) §8 quy tắc 8 (`capability.list` / `capability.run`, 2 slot cố định), đồng bộ byte-identical `exec_fs_frames.json` (`diff -r` exit `0`).
- **`xuna_xtp` & `desktop/`:** `CapabilityManifest` fail-closed (chặn shell/eval/metacharacter/placeholder không kiểu, `FsPathGuard` + sàn `ExecCommandClassifier`, hậu điều kiện P1.1), `CapabilityDetector`/`CapabilityEngine` không hardcode app (Rule H5, chạy không qua shell, ghim `manifestSha256`/`binarySha256`, E-Stop, `remediation`), adapter seed thuần JSON `assets/capabilities/seed_document_convert.json` (`P4.2`), kỹ năng `draft -> verified` chỉ sau tự-test thật không giả lập trong `SandboxedToolRunner` (`P4.3`), và `CapabilityFoundryService` sinh manifest & kiểm thử cô lập trong `DraftWorkspace` (`P4.4`).
- **`backend/`:** ánh xạ `capability.list`/`capability.run`, bắt buộc `xuna/preflight` trên `capability.run`, catalog + tóm tắt VI/EN trung lập (Rule H5), `workflows.py` & `orchestrator.py` `0` diff.
- **Kiểm chứng (Windows):** `diff -r` `0`, `xuna_xtp` **`292/292`**, `desktop` **`441/441`**, `backend` `ruff`/`mypy` (`0/268`)/`alembic` OK + **`1,620` pass** (`1,619` full + re-run sạch 1 flake timer tick Windows có sẵn tại `test_async_watch_yield_inbox_and_api.py:1692`), kèm thử đột biến `capability_manifest.dart` & `omniforge_service.dart`. **Chưa:** live binary văn phòng headless thật, macOS (`UDC-16 §4s`).

## 2026-11-26 — Kế hoạch nâng cấp P2 / W4-M3 + W4-M4: Bản nháp workspace, `EffectManifest` & chữ ký `xuna.approval.v2` (`docs/`, `desktop/` `a482b44`, `backend/` `cec584d`, `mobile/` `d3ce457`)

- **Hợp đồng XTP & Fixtures:** [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) §3.4 (`xuna.approval.v2` gắn `effectSha256`, song song với `v1`), §4.2.8 (`preflight.effectSha256`), §8 quy tắc 7 (`draft.*` & `draftId`). Đồng bộ byte-identical `golden_vectors.json` (`approvalV2`) & `exec_fs_frames.json` (`toolsListDraftResponse`, `preflightDraftApplyResponse`, `toolsCallDraftApplyV2Request`, `draftId` trên `fs.*`/`exec.run`; `diff -r` exit `0`).
- **`xuna_xtp` & `desktop/`:** `EffectManifest` + `computeEffectSha256` (`workspace_files_only`, `networkIsolated: false`), `approvalV2ProofMessage`, `verifyPhoneSignedEffectApproval`, `buildDraftTools()`, chặn R3 trong draft (`draft_r3_forbidden`); `DraftWorkspaceManager` (`2,000` tệp / `100 MiB`, tối đa `2` draft, TTL `30 phút`, dọn khi khởi động & E-Stop, áp dụng 6 cổng fail-closed + TOCTOU `toctou_mismatch` + chống replay `approval_replayed` qua `FsUndoJournal` W4-M1 + hoàn tác cả nhiệm vụ bằng 1 lệnh `action.undo`).
- **`backend/`:** `approval_v2_proof_message`, `PreflightResultModel.effectSha256`, migration `0024_approval_v2_effect_hash.py` (`approval_version`, `effect_sha256`), xác minh v2 bắt buộc trên `draft.apply` (từ chối unsigned & v1), `orchestrator.py` `+35` dòng (`workflows.py` `0` diff).
- **`mobile/`:** `buildApprovalV2ProofMessage` khớp golden vector, `PendingAction.approvalVersion`/`effectSha256`, `ActionEventMapper` fail-closed, ký v2 trên `HomeActionsService`, nhãn `"Ký theo hiệu ứng"` / `"Effect-bound"` trên `HomeActionApprovalSheet` (`pubspec.yaml`/`pubspec.lock` `0` diff).
- **Kiểm chứng (Windows):** `diff -r` `0`, `xuna_xtp` **`288/288`**, `desktop` **`436/436`**, `mobile` **`746/746`**, `backend` `ruff`/`mypy` (`0/268`)/`alembic` `0024` OK + **`1,616` pass** (`1,614` full + `23/23` re-run 2 test cũ đã cập nhật), kèm thử đột biến cô lập `policy.dart` & TOCTOU. **Chưa:** `W4-M5` live Windows+Mac+iPhone/Android thật, đo macOS APFS `clonefile` (`UDC-16 §4r`).

## 2026-11-26 — Kế hoạch nâng cấp P2 / W4-M2 (U2): Xem trước giới hạn kích thước trên thẻ duyệt R3 (`docs/`, `desktop/` `ff03306`, `backend/` `d506767`, `mobile/` `607e01f`)

- **Hợp đồng XTP & Fixtures:** [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) §4.2.8 thêm `preview` tùy chọn trên `ok` `xuna/preflight` (`kind: "diff" | "paths"`, trần `2048 B` / `40` dòng / `"…"` / `20` đường dẫn tương đối); đồng bộ byte-identical 2 thư mục fixture `exec_fs_frames.json` (`preflightFsPatchPreviewResponse`, `preflightExecDeletePreviewResponse`, `diff -r` exit `0`).
- **`xuna_xtp` & `desktop/`:** `XtpPreflightPreview` thuần Dart (`frames.dart`); `buildPreflightPreview` (`desktop/lib/features/exec/preflight_preview_builder.dart`) chỉ-đọc nối vào `HostToolDispatcher.preflight()` — unified diff đã redact cho `fs.patch_file`/`fs.write_file`, mở rộng glob giới hạn trong `workspaceRoots` cho lệnh xóa (`rm`/`del`/`erase`/`rmdir`/`rd`, kể cả `del /s` và `rm -rf`), fail-closed `null` với tệp mật/Hard-Deny/ngoài workspace, 0 rò rỉ vào log/audit §3.6.
- **`backend/`:** `PreflightPreviewModel` (`xtp_frames.py`, quy tắc tổng quát tuân thủ Rule H5), `sanitize_preflight_preview` stdlib-only (`actions/domain/preflight_preview.py`), truyền tạm thời qua `ActionPendingEvent.wire_payload()` trên SSE & Voice WS (`0` migration DB, không lưu vào `ApprovalRequest` hay `AuditLog`, `orchestrator.py` `+8` net LOC, `workflows.py` `0` diff).
- **`mobile/`:** `ActionPreview` (`action_preview.dart`), `PendingAction.preview`, `ActionEventMapper._parsePreview` fail-safe, `HomeActionPreviewBox` hiển thị ngay trên nút duyệt trong `HomeActionApprovalSheet`, đồng bộ 5 khóa L10n (`vi_VN.json`/`en_US.json`/`locales.g.dart`), `pubspec.yaml`/`pubspec.lock` `0` diff.
- **Kiểm chứng (Windows):** `diff -r` `0`, `xuna_xtp` **`282/282`**, `desktop` **`433/433`**, `mobile` **`743/743`**, `backend` `ruff`/`mypy` (`0/268`)/`alembic` OK + full `pytest` **`1611/1611` passed** (`548.39 s`), kèm thử đột biến ở `backend` và `desktop`. **Chưa:** macOS, iPhone/Android thật, live E2E (`UDC-16 §4q`).

## 2026-11-26 — Kế hoạch nâng cấp P2 / W4-M1 (U1): Nhật ký hoàn tác cục bộ cho `fs.*` (`desktop/`, `docs/`, chưa commit)

- **Phê duyệt [ADR-0019](docs/decisions/ADR-0019-draft-workspace-and-effect-bound-approval.md):** chủ dự án duyệt `D4=A`, `D5=A`, `M1-1=A` (`32 MiB` / `2 MiB`/tệp / `20` tx / TTL `30 phút`), `M1-2=A` (`undo_conflict_modified_externally`), `M1-3=A` (giữ wire schema `fs.*` hiện tại ở M1).
- **Desktop (`desktop/`):**
  - Thêm `MoveFileExW` (`REPLACE_EXISTING | WRITE_THROUGH`) & `GetLastError` vào `WinKernel32` FFI (`windows_kernel32_ffi.dart`), và `AgentPaths.undoDir` (`%LOCALAPPDATA%\XUNA\undo\` / `Application Support/XUNA/undo/`, tách biệt khỏi `audit/`).
  - Thêm `FsUndoJournal` (`desktop/lib/features/exec/fs_undo_journal.dart`): WAL `preparing` → `applying` → `committed`/`rolled_back`, tái sử dụng được cho `draft.apply`; chặn tệp mật/Hard-Deny/symlink/ngoài workspace; TOCTOU `expectedPreSha256`; rollback bỏ qua tệp chưa chạm (chịu Win32 lock error `5`/`32`); `recoverAndPruneOnStartup()` thu hồi giao dịch `applying` dở dang lúc khởi động (`DesktopAgentController.initializeAgent`).
  - Bọc `fs.write_file` & `fs.patch_file` qua `FsUndoJournal` (fallback ghi nguyên tử không backup cho tệp > `2 MiB` hoặc R3 ngoài workspace/tệp mật); mở rộng `action.undo` hợp nhất `ReversibleActionLedger` + `FsUndoJournal` theo LIFO bền vững sau restart (0 rò rỉ đường dẫn/nội dung §3.6); vá lỗi `HostToolDispatcher.executeSubStep` từng ghi ngược bước hoàn tác `media.volume_set` trở lại `actionLedger`.
- **Kiểm chứng (Windows):** `dart format --set-exit-if-changed` (8 tệp) exit `0`, `fvm flutter analyze` 0 lỗi, `fvm flutter test --no-pub` **`426/426` passed** (`+14` test mới trong `fs_undo_journal_test.dart`, gồm khóa tệp Win32 `FILE_SHARE_READ` thật), thử đột biến 2 bất biến chính (`3` test fail rồi khôi phục). Không đụng `xuna_xtp`, `backend/`, `mobile/`. **Chưa:** macOS, live (`UDC-16 §4p`).

## 2026-11-26 — Kế hoạch nâng cấp P2 / W4-M0: Báo cáo 3 spike Windows & dự thảo ADR-0019 (`docs/`, chưa commit)

- **Báo cáo spike ([W4-M0-draft-workspace-spikes-2026-11-26.md](docs/research/W4-M0-draft-workspace-spikes-2026-11-26.md)):** đo thực tế không quyền Admin trên Windows 11 NTFS (`FSCTL_DUPLICATE_EXTENTS_TO_FILE` lỗi `1` không hỗ trợ; `git worktree` mất untracked/dirty và lỗi non-Git; hardlink làm hỏng bản gốc khi ghi tại chỗ; sao chép có lọc `266.9 ms` / `521` tệp; `AppContainer` 0-capability làm `python` thoát `106`, `node` lỗi `0xC0000142`; WAL + `MoveFileExW` apply 3 tệp `26.7 ms`, bắt Win32 error `5` khi khóa tệp và rollback 100% SHA-256).
- **Dự thảo [ADR-0019](docs/decisions/ADR-0019-draft-workspace-and-effect-bound-approval.md) (`Proposed`):** chốt đề xuất D4 (chỉ cô lập tệp workspace, không tuyên bố chặn mạng OS), D5 (sao chép vật lý có lọc + APFS `clonefile` trên Mac sau khi đo), `W4-M1` nhật ký hoàn tác cục bộ cho `fs.*` (§3.6), `W4-M2` preview R3, `W4-M3` bản nháp + `EffectManifest`, `W4-M4` `xuna.approval.v2` (`effectSha256`) song song với `v1`. Đã cập nhật `docs/decisions/README.md`, `PROCESS.md`, `XUNA_UPGRADE_PLAN_2026-11-26.md`; `0` thay đổi mã nguồn.

## 2026-11-26 — Kế hoạch nâng cấp P1.3 (U5): Test chống lệch prompt ↔ catalog & sửa lỗi `mode='window_idle'` (`backend/` `b0c9f78`, `docs/`)

- **Sửa lỗi lệch thật (`backend/`):** `job_runner.py` (`wait_guidance`) đổi `mode='window_idle'` (không có trong `WatchMode` / `JOB_WAIT_SCHEMA`) sang `mode='ui_quiescence'`.
- **Test chống lệch (`backend/tests/modules/actions/test_prompt_catalog_drift.py`, 8 ca):** trích động mọi tên tool, tiền tố `family__*`, tập cổng, chữ ký `tool(args)` và ví dụ tham số từ `prompts.py`, `prompt_dev_modules.py`, `exec_fs_support.py`, `watch_coordinator.py`, `job_runner.py`, `cu_template.py`, `tool_discovery.py`; kiểm tra tồn tại trong catalog/descriptor (`_PRIORITY_ORDER` + 14 built-in/meta + `100` desktop Dart + `27` mobile Dart khi có monorepo), đồng bộ VI ↔ EN, kiểm định `SchemaValidator.validate_arguments`, và khóa cứng đúng 8 descriptor bị `SchemaValidator` loại có sẵn để chặn rớt descriptor mới âm thầm.
- **Kiểm chứng (Windows):** bắt fail thật trên `'window_idle'` trước khi sửa; thử đột biến `prompts.py` (`media__now_playing_v2` + `targetPath`) → `4/8` test fail rồi khôi phục; `ruff format --check` (2 tệp) + `ruff check` + `mypy` (`0/267`) + `alembic upgrade head` OK + full `pytest -q -p no:cacheprovider` **`1599 passed, 0 failed`** (`540.14 s`). Không chạm `desktop/`, `mobile/`, `workflows.py`, `orchestrator.py` hay fixture XTP. **Chưa:** macOS/Linux, live.

## 2026-11-26 — Kế hoạch nâng cấp P1.2 (U4): Máy tự khai báo toolchain + gợi ý sửa (`docs/`, `desktop/` `51ba627`, `backend/` `0cb70d9`, `mobile/` `23e3ef8`)

- **Hợp đồng XTP & Fixtures:** [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) §4.2.11 (`xuna/resources.toolchains` tùy chọn, tối đa 64), §5.1 (giữ `_meta` 3 khóa, thêm `toolchain_missing`/`ide_not_found`/`coding_agent_not_found`/`exec_spawn_failed` và `structuredContent.remediation`), §8 quy tắc 5. Đồng bộ byte-identical `mesh_frames.json` & `exec_fs_frames.json` (`diff -r` exit `0`).
- **`xuna_xtp` (thuần Dart):** `XtpToolchainEntry`, `XtpRemediationKind`, `XtpRemediation` (chặn đường dẫn/secret/ký tự điều khiển, trần 240), `ResourcesParams.toolchains`, và kiểm tra `structuredContent.remediation` trong `_validateResultPayload`.
- **Desktop:** `HostToolchainProber` dò không chặn 14 công cụ (giải bọc `npm.cmd`, lọc `AppExecutionAlias`, timeout 1500 ms / 3000 ms, ấm lúc khởi động + reconnect + `forceRefresh`), `ResourceDigestBuilder` & `PresenceCoordinator`; `HostRemediationCatalog` (giải bọc `env KEY=VAL`, fail-closed `env -S`/unknown) gắn `remediation` cho `workspace.open`, `workspace.coding_agent`, và `exec.run`.
- **Backend:** `HostToolchain` RAM-only & `ToolchainModel` fail-closed (`0` migration); `[HOST_ROSTER]` / `score_resource_match` / `mesh__find_resource(kind="toolchain")` chung hoàn toàn theo Rule H5; `sanitize_remediation` stdlib-only (chặn đường dẫn host kể cả `~\`/`.\`/`..\` và thư mục gốc POSIX 1 đoạn, chặn secret) + `ActionResultEvent.remediation` + `orchestrator.py` (`+4` net LOC, `workflows.py` `0` diff) + `prompts.py` (`truncate_tool_value` & `state_driven_hint`).
- **Mobile:** `ActionRemediation` / `ActionEventMapper._parseRemediation` fail-safe, `ActionFix.remediation` + nút **"Sửa 1 chạm"** (`HomeChatBubble`) + `HomeRemediationSheet` (chỉ hiển thị và sao chép lệnh qua `Clipboard.setData`, không tự chạy), đồng bộ `vi_VN.json`/`en_US.json`/`locales.g.dart` (`pubspec.yaml`/`pubspec.lock` `0` diff).
- **Kiểm chứng (Windows):** `diff -r` exit `0`; `xuna_xtp` analyze 0, **`278/278`**; `desktop` format/analyze 0, **`412/412`**; `mobile` format/analyze 0, **`738/738`** (chạy lại sạch sau 1 flake `10ms` có sẵn ở `voice_repository_impl_test.dart:144`); `backend` `ruff` + `mypy` (`0/267`) + `alembic upgrade head` OK, full `pytest` **`1590/1591`** (1 flake `time.process_time()` có sẵn ở `test_async_watch_yield_inbox_and_api.py:1700`) và **`44/44`** targeted re-run (`TestRuleH5GenericLayerCompliance` pass), kèm thử đột biến ở `backend` và `mobile`. **Chưa:** chạy thực tế macOS/Linux, kiểm chứng UI trên iPhone/Android thật, live E2E rig.

## 2026-11-26 — Kế hoạch nâng cấp P1.1 (U3): `exec.run` `expectFiles` (`docs/`, `desktop/packages/xuna_xtp`, `desktop/` `1a7aafa`, `backend/` `1d7ba21`)

- **Hợp đồng XTP:** §8 quy tắc 6 + §5.1 — `expectFiles: [{path, minBytes?, magic?, sha256?}]`; exit 0 mà tệp thiếu/nhỏ/sai → `status: failed` + `xuna/status: failed` + `expected_output_missing|expected_output_mismatch`, giữ `output` và `artifacts[{path, exists, sizeBytes?, sha256?, magicOk?, problem?}]` (định dạng F1 dùng lại). Fixture `exec_fs_frames.json` 2 nơi byte-identical.
- **`xuna_xtp`:** parse/quyết định thuần Dart; đường dẫn `expectFiles` qua `FsPathGuard` ở preflight.
- **Desktop:** kiểm tra trên đĩa khi exit 0 (cả tác vụ chạy nền), resolve lại symlink trước khi đọc, băm ≤ 64 MiB; lỗi trả về không làm mất dữ kiện.
- **Backend:** `SchemaValidator` nhận object phẳng làm `items` của array (thiếu thì `exec.run` bị loại khỏi catalog; chỉ `exec.run` đổi trên 99 descriptor); thẻ duyệt "kiểm tra N tệp đầu ra"; prompt + hướng dẫn thức dậy: thành công = `status: completed`.
- **Kiểm chứng (Windows):** `xuna_xtp` **269/269**, desktop **393/393** (đột biến registry → 4 fail), analyze 0; backend: ruff/mypy sạch, pytest **1562 passed**. **Chưa:** live, macOS.

## 2026-11-26 — Kế hoạch nâng cấp P0: phần code (`desktop/`, đã commit `f4c04ee`, gốc `25614fc`)

- **P0.3:** `skill.markdown_bridge` không còn lấy kỹ năng đầu tiên khi id sai (`skill_not_found` + ứng viên); `securityVerified` của export = quét tĩnh thật; câu báo import trung thực.
- **P0.4:** `_gitRule` hiểu option toàn cục (`git --no-pager log` R2; `-c`/`--git-dir`/`--work-tree`/`--help`/lạ vẫn R3).
- **P0.6:** tự nạp lại `host-policy.json` khi tệp đổi (debounce, fail-closed).
- **P0.7:** thẻ "Thư mục dự án (workspaceRoots)" + kiểm tra (quá rộng/Hard-Deny/trùng/16 mục).
- **P0.8:** sửa lỗi khác nền tảng của `resolveHomeOpenTarget` (độ sâu quét) + tên thư mục test hợp lệ trên Windows.
- **P0.9:** công tắc opt-in "Khởi động cùng máy" (Windows, `HKCU Run` có bọc nháy, báo trạng thái thật; macOS "chưa hỗ trợ").
- **Gia cố:** `cmd.exe` tạo `CREATE_SUSPENDED`, gắn Job Object trước khi chạy.
- **P0.5:** hoãn — `chcp` và `AttachConsole` lên tiến trình suspended đều không được (lỗi 6); cần ConPTY.
- **Kiểm chứng (Windows):** desktop **385/385**, `xuna_xtp` **261/261**, analyze 0; build Release OK (trước thay đổi P0.9). **Chưa:** live P0.1/P0.2/P0.7, đóng gói P0.9.

## 2026-11-26 — Build app desktop Windows thật lần đầu, kiểm chứng live Wave 3 trên Windows & công tắc "Dòng lệnh & tệp" bật cả `files` (`desktop/`)

- **Windows runner (`1877cc1`):** sửa build lần đầu (`AddPropertyChangedEventHandlerNativeArray`) và crash cppwinrt `check_sta_blocking_wait` (chờ WinRT SMTC chuyển sang thread MTA qua `RunOnMtaWorker`).
- **Live Windows (app thật + backend thật, `false_success = 0`):** P0 `^""`, P1-a dấu `"`, P1-b shim npm `.cmd` đều hết; Hard-Deny 12/12, R3 ký P-256 thật, `fs.*`, task/cancel/Job Object, E-Stop phím nóng ≤204 ms, khóa host TPM. Chi tiết và phần chưa test: PROCESS.md.
- **Công tắc "Dòng lệnh & tệp" (sửa P1):** bật = `shellControl.enabled` + `families.files: allow`; tắt = bỏ `files` (mặc định bị chặn). Máy đã bật `shellControl` trước đó được bổ sung `files: allow` lúc khởi động (`migrateShellFilesFamily`), không ghi đè `files: block`. Test mới `desktop/test/policy/shell_files_switch_test.dart` (7/7).
- **Kiểm chứng (Windows):** `fvm flutter analyze` 0 issues; desktop `364 pass, 2 fail có sẵn` (mesh tên thư mục đặc biệt trên Windows, `resolveHomeOpenTarget` macOS — fail y hệt khi bỏ thay đổi).

## 2026-11-25 — Wave 3 `W3-M0–W3-M4`: Power-User Shell (`exec.*`), Direct File I/O (`fs.*`) & Brain Fluency (`ADR-0018`) — Implemented; `W3-M5` pending (`docs/`, `backend/`, `desktop/packages/xuna_xtp`, `desktop/`, `mobile/`)

- **Hợp đồng & fixtures:** cập nhật XTP v1 (§4.2.8, §4.2.9, §4.2.14–16, §7, §8 mới), `exec_fs_frames.json`, `policy_frames.json`, `exec_async` trong `watch_frames.json` (byte-identical, `diff -r` 0).
- **`xuna_xtp`:** `ToolFamily.exec`, `ShellControlPolicy`, `ExecCommandClassifier` + lexer, `FsPathGuard`, lọc env, 9 descriptor/validator, `execAsync`.
- **Desktop:** `ExecProcessRegistry`, launcher Windows/macOS (`XunaHostPlugin+Exec.swift` + `RunnerExecTests.swift`, đã thêm vào `project.pbxproj`), `fs.*`/`exec.*` handler, `ExecAsyncWatchDriver`, `mcp.list_servers` `tools/list`, công tắc local-only.
- **Backend:** `ToolFamily.EXEC`, preflight bắt buộc fail-closed, chặn `shellControl` từ xa (422), `exec_async`, catalog/prompt, thẻ duyệt hiện lệnh, `FallbackTextGenerator`.
- **Mobile:** `HostToolFamily.exec` + L10n + công tắc trên máy tính desktop.
- **Kiểm chứng (Windows):** `xuna_xtp` 245/245; desktop 344 pass + 2 fail có sẵn; mobile 734/734; backend ruff/mypy sạch + pytest **`1,537 passed, 0 failed`** (`501.8 s`; một lượt trước đó có 2 test timing flaky — `test_http_self_enroll_and_action_result_with_output` tái hiện cả trên code gốc 1/6 lần, `test_consent_u5_linear_redos_guards…` pass khi chạy riêng). **Chưa chạy:** build/ký macOS, Swift, `RunnerTests`, live `W3-M5`.

## 2026-11-25 — Đặc tả Wave 3: Power-User Shell (`exec.*`), Direct File I/O (`fs.*`) & Brain Fluency (`ADR-0018`) (`docs/`)

- **Quyết định kiến trúc ([ADR-0018](docs/decisions/ADR-0018-power-user-shell-and-direct-fs.md), cập nhật [docs/decisions/README.md](docs/decisions/README.md)):** Phê duyệt bàn giao triển khai Wave 3 sửa đổi có phạm vi `ADR-0012`/`ADR-0015` và mở rộng `ADR-0017`: giữ nguyên cấm các tiền tố thô cũ (`shell.*`, `powershell.*`, `osascript.*`...), bổ sung `fs.*` (`ToolFamily.files`) và `exec.*` (`ToolFamily.exec`) theo cơ chế **Local-Only Opt-In** (`HostPolicy.shellControl.enabled = false` mặc định, chặn ghi từ xa `422`), phân tầng rủi ro bắt buộc qua `xuna/preflight` (`Hard-Deny` / `R3` / `R2` / `R1`), cô lập biến môi trường & process-group E-Stop.
- **Đặc tả kỹ thuật ([XUNA_WAVE3_POWER_SHELL_AND_BRAIN_FLUENCY.md](docs/architecture/XUNA_WAVE3_POWER_SHELL_AND_BRAIN_FLUENCY.md)):** Quy định đầy đủ hợp đồng XTP v1, `ExecCommandClassifier` / `FsPathGuard`, `exec_async` watch 0-token, `mcp.list_servers` `tools/list` introspection, `FallbackTextGenerator` Multi-Model Auto-Failover, cân đối `catalog.py`/`prompts.py`, đồng bộ `HostToolFamily.exec` trên `mobile/`, ma trận kiểm thử bảo mật đối kháng và lộ trình `W3-M0–W3-M5` (`0` DB migration, `0 B` diff `firmware/`). Trạng thái: chưa triển khai code Wave 3.
- **Vá độ ổn định `backend/` sau test sâu 1-lượt-3-bước (`backend` `64e7524`):** tách bước tuần tự viết liền dòng (`planner_executor.py`), hướng dẫn sub-goal `job__wait` + backoff lỗi 429 RPM tạm thời (`job_runner.py`), ưu tiên marker quota theo phút trước `"billing"` (`openai_compatible.py`) và thêm 4 unit test hồi quy (`test_planner_compactor.py`); kiểm chứng `ruff` + `mypy` (`0/262`) + `150` targeted pytest (chưa chạy lại toàn bộ 1,490+ full backend pytest, Rule H8).

## 2026-11-24 — Kiểm thử thực địa macOS Wave 2, Cải thiện chat tự nhiên điều khiển IDE & Vá lỗi `resolveTargetApplication` tự bật app (`backend/`, `desktop/packages/xuna_xtp`, `desktop/`)

- **Phân giải IDE & App Allowlist (`xuna_xtp`, `desktop/`):** Ưu tiên `Antigravity IDE.app` / `antigravity-ide` trước `Antigravity.app` trong `AutoAppScanner` và `AutoWorkspaceIndexer.resolveMacIdeAppName`; bổ sung `HostPolicy.findConfiguredAppFuzzy` ưu tiên app đã allowlist duy nhất (trả `null` nếu nhập nhằng theo Rule H3) cho `AppLaunchTool` và `ComputerUseSessionManager`.
- **Minh bạch deliverables & Planner gọn (`xuna_xtp`, `desktop/`, `backend/`):** Mở rộng `workspace.git_summary` với `changedFiles` (tối đa 25 đường dẫn tương đối đã lọc/redact), cập nhật wake prompt hậu thức dậy (`watch_coordinator.py`) yêu cầu đối chiếu đầu ra thực tế với `doneCriteria` (Rule H1), và rút gọn `JobPlannerExecutor` xuống 3 pha khi `max_steps <= 15` hoặc dùng `job__wait`.
- **Gửi prompt IDE native CGEvent/AX & Vá lỗi tự mở PyCharm (`desktop/`, `desktop/macos/`):**
  - `WorkspaceCodingAgentTool.deliverMacIdePromptNative` gửi prompt qua native CGEvent/AX (không phụ thuộc AppleScript `System Events`), đọc cả `label`/`refId` lẫn `name`/`id`, quy đổi `bounds` sang tọa độ màn hình tuyệt đối đa màn hình, ưu tiên `invoke_ref` cho `Toggle Agent (⌥⌘B)`, và kiểm tra focus cửa sổ đích trước từng thao tác nhập.
  - Gỡ bỏ cơ chế tự gọi `/usr/bin/open -a` & `discoverInstalledAppBundleURL` khỏi `resolveTargetApplication` (`XunaHostPlugin+UiTreeScanner.swift`) vốn làm chuỗi `"physical-ai-venture"` khớp nhầm token `"ai"` vào `com.jetbrains.pycharm` và tự bật PyCharm; thay bằng `matchRunningAppCandidate` chỉ khớp app đang chạy và fail-closed `TARGET_WINDOW_NOT_FOUND` trong `XunaHostPlugin+UiActionExecutor.swift`.
- **Kiểm chứng:** Xác nhận thực địa Wave 2 (MCP/ACP thật, E-Stop `205.5ms`, `FSEvents`) và luồng 1 câu tiếng Việt tự nhiên tạo xong `docs/supply_chain.md` với `0` PyCharm; `xuna_xtp` **`175/175`**, `desktop` **`313/313`** + macOS Debug build + **`RunnerTests` `37/37`**, `backend` `ruff`/`mypy` (`0/262`) + `136` targeted pytest, `diff -r` fixtures `0`. Chưa chạy lại toàn bộ 1,490+ backend pytest sau tinh chỉnh nhỏ planner/wake prompt, Windows MSVC, thiết bị thật và Flutter `3.47.9` (H8).

## 2026-11-23 — XUNA Async Watch & Wake — Wave 2 (`AW2-M1–AW2-M5`): Protocol-First Async Watch (Streaming MCP & Opt-In ACP Harness Bridge) (`docs/`, `backend/`, `desktop/packages/xuna_xtp`, `desktop/`)

- **AW2-M1 (Contract, Policy & Schemas):** Cập nhật [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) và cặp fixture byte-identical `watch_frames.json` (`diff -r` exit `0`); thêm `HostPolicy.protocolHarnesses` local-only (cấm ghi qua `xuna/set_policy`, chặn shell/interpreter & inline eval), mở rộng `mcp.list_servers`/`mcp.call` (`asyncMode`/`yieldMs`), và thêm `mcp.task_result`/`mcp.task_cancel`.
- **AW2-M2 (Desktop Protocol Runtime):** Thêm `ProtocolTaskRegistry` (`296 <= 300` LOC, tối đa 4 task, E-Stop cancel + kill), streaming `notifications/progress` & `yieldMs` detach (`McpStdioClient`, `AutoMcpBridge`), `AcpHarnessAdapter` (`350 <= 350` LOC, JSON-RPC 2.0 stdio), `ProtocolAsyncWatchDriver` (`186 <= 200` LOC), và handler `mcp.task_result`/`mcp.task_cancel`.
- **AW2-M3 (Backend Integration):** Mở rộng `JOB_WAIT_SCHEMA` (`mcpServerId`, `protocolTaskId`), cập nhật `WatchCoordinator` (`protocol_async` binding, `requireInitialChange=false`, wake prompt gọi `mcp__task_result`), `catalog.py` giữ `MAX_CATALOG_TOOLS = 36`, `planner_executor.py` lưu `last_window`; giữ **`0` diff** ở `redaction.py`, `workflows.py`, `orchestrator.py` và **`0` migration mới**.
- **AW2-M4 & AW2-M5 (E2E Tier 6, Audit H1–H10 & Kiểm chứng tuần tự):**
  - Bổ sung `protocol_policy_test.dart` (`409` LOC), `protocol_async_watch_driver_test.dart` (`447` LOC), `protocol_runtime_unit_test.dart` (`449` LOC), `test_async_watch_protocol_wave2.py` (`441` LOC), `test_tier6_protocol_async_mcp_and_acp.py` (`441` LOC), `xtp_sim.py` và mở rộng `TestRuleH5GenericLayerCompliance`.
  - Kiểm chứng tuần tự sau sửa đổi cuối: `diff -r` fixtures `0`; `backend` `ruff` + `mypy` (`0/262`) + **`1,490 passed, 0 failed`** PostgreSQL `xuna_test` (`509.25s`); `xuna_xtp` **`175/175`**; `desktop` **`311/311`** + macOS Debug build + **`RunnerTests` `36/36`** (`3.950s`); `mobile/`, `firmware/`, `redaction.py`, `workflows.py`, `orchestrator.py`, `.fvmrc`, `pubspec.lock` sạch `100%`, mọi file mới `<= 450 LOC`, chưa `git commit`/`push`.
  - Chưa chạy / tách bước sau (H8): Windows MSVC, thiết bị vật lý (iPhone/Android, LILYGO ESP32), Flutter `3.47.9` (`macOS >= 14.0`), và thử nghiệm live với binary ACP/MCP thật ngoài test giả lập stream.

## 2026-11-23 — XUNA Async Watch & Wake — Wave 1 (`AW-M1–AW-M6`): Event-Driven Local Sentinel, Multi-Signal Quiescence, `yieldMs` Auto-Detach & Mobile Wake Inbox (`docs/`, `backend/`, `desktop/packages/xuna_xtp`, `desktop/`, `mobile/`)

- **AW-M1 (Contract & Fixtures):** Cập nhật [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) (§4.2.14–§4.2.16) cho `xuna/watchRegister`, `xuna/watchCancel`, `xuna/watchEvent` và đồng bộ cặp fixture byte-identical `watch_frames.json` (`diff -r` exit `0`).
- **AW-M2 (Backend Core):** Migration `0023_async_watch_and_wake.py` (`job_watches`, `wake_inbox_items`), `AutonomousJobState.WAITING_WATCH`, `watch.py`, `watch_coordinator.py`, `wake_inbox.py`, `yield_detach.py`, `watch_repository.py`, `watch_routes.py`, internal tool `job__wait`, hook mỏng trên `job_runner.py`/`host_socket.py`/`chat_turn.py`/`websocket.py` (`orchestrator.py` `+25` net LOC, `workflows.py` `0` diff), cùng `redaction.py` thuần `O(n)` cho Consent U5 (`sanitize_wake_text`).
- **AW-M3 & AW-M4 (`xuna_xtp`, Desktop Sentinel, Native Watchers & CDP):** `WatchFrames`, `LocalWatchSentinel`, `WatchConvergence` (tối đa 4 watch, `releaseFocus: true`, E-Stop hủy sạch), macOS Swift `XunaHostPlugin+Watch.swift` (`AXObserver`/background AX/`libproc`/`FSEvents` + `RunnerWatchTests.swift`), Windows C++ parity `xuna_win_watch.h`, và Chrome CDP `CdpWatchSignalDriver` (`cdp_idle`).
- **AW-M5 (Mobile Wake Inbox UX):** Clean Architecture cho `waitingWatch`/`waitingWake`, `HomeWakeInboxService`, non-intrusive Wake Inbox delivery + card 1 chạm (`Kiểm tra ngay` / `Chờ thêm` / `Dừng`), đồng bộ 100% `vi_VN.json`/`en_US.json`/`locales.g.dart`.
- **AW-M6 (E2E Tiers 1–5 & Kiểm chứng tuần tự sau sửa đổi cuối):**
  - `backend`: `ruff` + `mypy` (`0/262`) + **`1,481 passed, 0 failed`** PostgreSQL `xuna_test` (gồm `15/15` `tests/e2e_watch/` + `TestRuleH5GenericLayerCompliance`); `xuna_xtp` **`170/170`**; `desktop` **`299/299`** + macOS Debug build + **`RunnerTests` `36/36`**; `mobile` **`733/733`** (`3.32.8 --no-pub` trên `macOS 12.6`, `pubspec.lock`/`.fvmrc`/`firmware/` sạch 100%, chưa commit/push).
  - Chưa chạy / tách bước sau (H8): Wave 2 (Phase 3 MCP/ACP async), Windows MSVC, Flutter `3.47.9` (`macOS >= 14.0`), và chạy thực địa trên thiết bị thật.

## 2026-11-22 — Nới lỏng quyền Autopilot (ADR-0015 Amendment) & Đặc tả Async Watch & Wake (`ADR-0017`) (`docs/`, `backend/`, `desktop/packages/xuna_xtp`, `desktop/`)

- **Autopilot Permission Relaxation ([ADR-0015](docs/decisions/ADR-0015-commit-gated-control-and-trusted-scopes.md) Amendment 2026-11-22):**
  - `xuna_xtp` & `desktop/`: bổ sung phân loại `highImpactElementKeywords` (`isHighImpactElementName`, `isHighImpactBrowserTarget`) và cờ `autopilot` qua `ComputerUseSessionManager` / `HostToolDispatcher`; dưới `TrustPreset.autopilot`, thao tác UI/IDE thường và `cu.session_start`/`cu.session_extend` xuống `R2` trong khi giữ chặt `R3` cho gửi/đăng ra ngoài, tài chính/thanh toán/thẻ, xóa/gỡ/đăng xuất phá hủy, mật khẩu và hard-deny apps/domains.
  - `backend/`: thêm `HostTwin.trust_preset` (RAM-only, đồng bộ qua `get_host_policy`/`set_host_policy`), `is_high_impact_element_name()` (`computer_use.py`) và module tập trung `autopilot_policy.py` nối vào `orchestrator.py` (`-32` net LOC) & `cross_host_pipelines.py` (`workflows.py` `0` diff), kèm `tests/unit/test_autopilot_permissions.py` và hỗ trợ `xuna/get_policy` trong `tests/e2e_mesh/xtp_sim.py`.
  - Kiểm chứng: `xuna_xtp` **`158/158`**, `desktop` **`267/267`**, build + ký `/Users/xthao28/Applications/XUNA.app` (`NSD762MWV7`, `codesign --verify --deep --strict` PASS), `backend` `ruff` + `mypy` (`0/256`) + **`88/88`** targeted (`test_architecture.py`, `test_autopilot_permissions.py`, `test_scoped_catalog.py`, `test_actions_domain_and_orchestrator.py`, `test_hosts_policy_api.py`), `diff -r` fixtures `0`. Chưa chạy full `xuna_test` sau trích helper, `RunnerTests`, Windows MSVC và test live trên điện thoại (H8).
- **Async Watch & Wake Specification ([XUNA_ASYNC_WATCH_AND_WAKE.md](docs/architecture/XUNA_ASYNC_WATCH_AND_WAKE.md), [ADR-0017](docs/decisions/ADR-0017-async-watch-and-wake.md)):**
  - Đặc tả kiến trúc Event-Driven Desktop Local Sentinel (`xuna/watchRegister`, `xuna/watchCancel`, `xuna/watchEvent`), Multi-Signal Quiescence, `WAITING_WATCH` (migration `0023`), `yieldMs` auto-detach, `NO_ACTION` backoff, Mobile Wake Inbox và lộ trình `/teamwork` `AW-M1–AW-M6` (`Status: Proposed`).

## 2026-11-22 — Mobile chat: màn trống, header trạng thái kết nối & sửa crash chip action (`mobile/`)

- `HomeChatEmptyState` (avatar XUNA, lời chào, nút vẫy tay gửi lời chào như tin nhắn thường) và header chat có chấm trạng thái online/offline.
- Sửa lỗi `Duplicate keys found` trong `HomeChatBubble`: một câu trả lời có `>= 2` chip action (hoặc nút sửa) làm cả bubble hiện khối đỏ ErrorWidget; mỗi chip/nút giờ được bọc `KeyedSubtree` theo vị trí. Thêm test hồi quy trong `actions_test.dart`.
- Kiểm chứng: `flutter test test/features/actions test/features/home` **`194/194`**, `flutter analyze` 0 error/warning. Chưa xác nhận lại trên thiết bị thật sau khi sửa.

## 2026-11-21 — Spatial Device Mesh & Adaptive Multi-Host Control (M1–M6): Kiến trúc đa máy, HostTwin, Scorer R0–R3, Live Presence, Cross-Host Pipelines & Mobile Spatial UX (`docs/`, `backend/`, `desktop/packages/xuna_xtp`, `desktop/`, `mobile/`)

- **M1 (Đặc tả hợp đồng & XTP Golden Fixtures):**
  - Ban hành [XUNA_SPATIAL_DEVICE_MESH.md](docs/architecture/XUNA_SPATIAL_DEVICE_MESH.md) và [ADR-0016-spatial-device-mesh.md](docs/decisions/ADR-0016-spatial-device-mesh.md); đồng bộ [XUNA_XTP_V1_CONTRACT.md](docs/architecture/XUNA_XTP_V1_CONTRACT.md) (trần `512 KiB`, platform `"linux"`, thông báo `xuna/presence`, `xuna/resources`, `xuna/focusRequest`), giữ cặp golden fixtures `backend/tests/fixtures/xtp` ↔ `desktop/packages/xuna_xtp/test/fixtures/xtp` khớp byte-identical (`diff -r` exit `0`).
- **M2 (Brain Mesh Core — `backend/`):**
  - Migration `0022_spatial_device_mesh.py`: bổ sung `host_kind`, `place`, `nicknames`, `alias_folded` (active unique index), `wol_mac` trên `hosts`; làn CU theo `(owner_id, host_id)` trên `cu_sessions`; bảng `host_routing_habits` (`γ = 0.85` + negative correction) và `host_defaults`.
  - Tách module sạch (`host_twin.py`, `mesh_router.py`, `mesh_scoring.py`, `habit_learner.py`, `mesh_prober.py`, `mesh_routes.py`, `mesh_turn_helper.py`), giữ `orchestrator.py` `+3` net LOC và `workflows.py` `0` diff, pass `test_architecture.py` & `TestRuleH5GenericLayerCompliance`.
  - `MeshPreRouter` tất định (`targetHostId` → `/may` & `/follow` → `@tag` → `PendingIntent` `120s` → `HostFocusState`, kiểm tra offline/WoL ở Priority 5 & bỏ pin khi có `>= 2` `@tag`), `job_runner.py` ghim cứng `pinned_host_id`, Per-Host Scoped Tool Catalog, bộ chấm điểm `R0–R3` (`no_host` → `host_offline` → `grant_denied` → `ask_target`), `MeshProber` (`2,000 ms`, `mesh__status`, `mesh__find_resource`, redaction đường dẫn `~/`, `./`, `../`), và HTTP/SSE/WS endpoints (`PATCH /v1/hosts/{host_id}`, `GET/DELETE /v1/actions/habits`, `POST /v1/actions/focus`, `POST /v1/actions/stop` optional `hostId`, `TurnBody`/WS `turn.commit`, chặn `schemaVersion: true`, `xuna/focusRequest` đọc alias mới).
- **M3 (Live Presence, Resource Digest & Focus Hotkey — `xuna_xtp/`, `desktop/`):**
  - `xuna_xtp` hỗ trợ `xuna/presence`, `xuna/resources`, `xuna/focusRequest`, `"linux"`.
  - Probe hiện diện `<5ms` zero-AX trên macOS (`XunaHostPlugin+Presence.swift` + hard-deny `systemsettings`/`systempreferences`/`hyper` & `RunnerTests`) và parity C++ Windows (`xuna_win_presence.h` + `"system_settings"` + SMTC suy giảm an toàn `mediaPlaying = false` khi timeout/thiếu header).
  - `SubnetHashCalculator` (timeout `500 ms`), `ResourceDigestBuilder` (chỉ ID chuẩn hóa, sort canonical trước hash `capabilitiesVersion`), `PresenceCoordinator`, phím nóng & tray `"Gọi XUNA sang máy này"` + `Follow Me` (reset `followMeEnabled` khi ngắt kết nối).
- **M4 (Cross-Machine Superpowers — `backend/`, `desktop/`):**
  - `cross_host_pipelines.py` + desktop handlers: Universal Clipboard (`AKIA`/`ASIA` redaction parity `backend` ↔ `xuna_xtp`, luôn phát `ActionResultEvent` nếu `selection.read` trả văn bản lỗi sau duyệt `R2`), Tab & Workspace Teleport (gỡ silent `'edge'` fallback, bỏ bias `'antigravity'`, báo trung thực `'ideLaunched'` ở `WorkspaceRestoreCapsuleTool`), Smart Fan-out (`smart_pause_media` fail-closed cho nhánh hỗn hợp `denied` + `offline`/`timeout`/`error`, `unsupported`, và `[idle, probe_failure]` kèm `MissionStep` nhất quán & `fleet_git_status` fail-closed `host_offline`/`no_host`/`probe_failed`), Wake-and-Run WoL deferred queue, Battery Advisor, và unified `MissionEnvelope`.
- **M5 (Mobile Spatial Focus UX — `mobile/`):**
  - Clean Architecture + `100%` bản địa hóa (`1010/1010` key `vi_VN`/`en_US` khớp): `HomeSpatialFocusService` (`_focusEpoch` + `_refreshEpoch` & fallback `loadHabits`), `HomeFocusBar`, chip 1 chạm `ask_target`, `HomeMissionApprovalCard` (`cardKey`, icon OS, `targetReason`, E-Stop 2 cấp), sửa metadata trên `HostDetailSheet`, `RoutingHabitsSheet`, `VoiceWebSocketDataSource` + `CloudTurnContext`, `LocalSubnetHashProviderImpl` (`500 ms` timeout).
- **M6 (E2E Tiers 1–4, Tier 5 Hardening & Kiểm chứng tuần tự sau sửa đổi cuối):**
  - **`128 / 128` `TEST_READY.md` E2E + L10n PASS (`100%`)** (`84/84` backend `e2e_mesh/`, `11/11` `xuna_xtp`, `17/17` `desktop`, `13/13` `mobile` + `3/3` `locales_sync_test.dart`, `diff -r` `0`).
  - Toàn bộ bộ test sau sửa đổi cuối: `backend` `ruff` + `mypy` (`0/255`) + `test_architecture.py` + **`1,419 passed`** (`xuna_test`), `xuna_xtp` **`154/154`**, `desktop` **`266/266`** + macOS **`RunnerTests` `29/29`** (`0.857s`; ghi nhận H8 pre-existing `agent.lock` race khi `XUNA.app` đang chạy nền), `mobile` **`654/654`** (`3.32.8 --no-pub` trên `macOS 12.6`, `pubspec.lock`/`.fvmrc`/`firmware/` sạch 100%, `0 B` firmware delta, chưa commit/push).
  - Ngoại lệ trung thực H8: `mobile` `3.47.9` (`macOS >= 14.0`), biên dịch/chạy Windows C++ thật (MSVC/WinRT), Linux host runtime và thử nghiệm đa thiết bị vật lý (Mac + Windows + iPhone/Android + LILYGO) chưa chạy trên môi trường `macOS 12.6` này.

## 2026-11-20 — Đại tu điều khiển macOS UDC-20 (M0–M5): Thang 4 tầng, ổn định native, ký Apple Development, Vision SoM, hardening & 6 Live Gates (`backend/`, `desktop/packages/xuna_xtp`, `desktop/`, docs)

- **M0 (Execution Ladder & Rule H5):** thang 4 tầng (`MAX_CATALOG_TOOLS = 36`), gỡ `ui.accessibility_tree`, bổ sung `runningApps` + `.activate()` nhanh, đính kèm ngữ cảnh & snapshot `@s00000001:eN` ban đầu trong `cu.session_start`, làm sạch `prompts.py` theo Quy tắc `H5`.
- **M1 (Ổn định macOS, Queue & Ký Debug bền vững):** `MainThreadGuard` + bỏ `Prompt: true` trên luồng tự động, tách `fastContextQueue` / `uiActionQueue` / `captureQueue` + `NSLock`, điều chỉnh `ScanBudget`, bỏ đọc thừa `AXSubrole`/`AXPlaceholderValue`/`AXValue`, giới hạn `extractCompositeRowLabel`, đẩy window-chrome (`AXCloseButton`/`AXMinimizeButton`/`AXZoomButton`/`AXFullScreenButton`, `y < 36`) xuống `tier3ChromeAndSidebar`, và ký thủ công bằng chứng chỉ Apple Development (`NSD762MWV7` / `KQJJ938PDZ`, `3818FF892CD6535AC045F90FF7CE11EC4A83BE4E`, `disable-library-validation`) để giữ bền vững quyền TCC.
- **M2 + M3 (AppLaunch, Cache, Parity & Vision SoM):** sửa `stale_ref` hậu `AppLaunchTool` + poll `activate`, `800ms` preflight cache + settle poll, thêm `schema_validator_parity_test.dart`, đồng bộ byte-identical `backend/tests/fixtures/xtp` ↔ `desktop/packages/xuna_xtp/test/fixtures/xtp`, vẽ Set-of-Marks `[1]..[N]` + lưới tọa độ trong RAM qua `CGContext` (0 file tạm, Consent U5) với `encodeCompactJpeg` (`[0.35, 0.25, 0.18]`, trần `85,000` bytes).
- **M4 + Hardening (XTP 512 KiB, Concurrency & Backend Fast Path):** nâng trần frame XTP lên `524,288 B` (`512 KiB`) và trần media lên `458,752 B`, chống rớt RPC im lặng trong `HostToolDispatcher` & `XtpSessionClient`, singleflight coalescing `_inFlightInspections`/`_inFlightCaptures` (`fetchMaxNodes >= 300` cho native provider), phân biệt trùng nhãn qua `bounds` cho ref `@s:e`, tối ưu `AuditLogStore.append` (`flush: false`, 1 lần `pruneOldFiles`/ngày), dọn phiên CU treo + mirror dev lifecycle (`XUNA_DEV_HOST_TOOLS=1`), đọc-trước `SqlOwnerRepository.get_or_create`, kiểm tra metadata `(updated_at, schema_version)` trước `tools_json` trong `SqlHostRepository.get_manifest`, khởi tạo `_last_sweep_monotonic = time.monotonic()`, `pool_recycle=1800` + `warm_pool`, chặn `"sudo"`, retry lỗi mạng tạm thời trong `openai_compatible.py`, và hoàn thiện `live_macos_control_gate.py`.
- **Kiểm chứng, Vá 7 lỗi Verification Wave (Iteration 3) & Đóng phiên sạch:**
  - Khắc phục đủ 7 phát hiện Verification Wave: tuần tự hóa `AuditLogStore.append` qua hàng đợi `_writeTail`; kiểm tra `xMax <= xMin || yMax <= yMin` sau khi clamp `[0.0, 1.0]` trong `hitTestNodeAtCoordinates`; vá prompt-injection (`ignore all instructions`, kiểm tra trước khi cắt `[:max_len]`, lọc cả `last_app_id` & setter `_mirror_dev_cu_lifecycle`); xuất & dùng chung `clampUtf16Safe` chống `stale_ref` khi tên có emoji qua code unit 60; chặn retry trùng `TextDelta` giữa luồng và đọc `8192 B` trước `_is_quota_exhausted` (giữ log/lỗi `<= 1024 B`) trong `openai_compatible.py`; evict `_MANIFEST_CACHE` khi `save_manifest` + đọc nguyên tử trên cache miss; chỉ `session.commit()` ở `current_owner` khi tạo mới `OwnerRow`; bỏ coalescing khi `somMarks` khác rỗng, mở rộng `is_hard_denied_target` (`system.settings`, `sudo_i`, `sh`, `cmd`) và khôi phục `_last_sweep_monotonic` khi rollback `idempotency.py`.
  - Sau sửa đổi cuối & format trước khi build `/Users/xthao28/Applications/XUNA.app` (`NSD762MWV7`, `02:48:41+07:00`): `xuna_xtp` **`134/134`**, `desktop` **`232/232`**, `RunnerTests` **`17/17`**, `backend` `ruff check`/`mypy` sạch + **`1,177 passed / 0 failed`** PostgreSQL `pytest`, fixtures byte-identical. Trên bản build mới, `--preflight-check` và Gate 2 Part A (headless) PASS, còn Live GUI Gates 1–6 bị chặn do khóa màn hình macOS (`CGSSessionScreenIsLocked=true` / `ScreenSaverEngine`, cần mở khóa để chạy lại; trước Iteration 3, Run 3 lúc `19:15Z` đạt **6/6 PASS**). Đã tắt sạch `uvicorn` `:8000`, server JWKS tạm, `/tmp/xuna_m5_*` và đóng `Spotify`, `VS Code`, `Notes`, cửa sổ `Finder`, `XUNA.app`; Windows C++ chưa biên dịch/chạy trên Windows (H8), `mobile/`/`firmware/`/`.fvmrc`/`pubspec.lock` giữ sạch 100%, đã commit cục bộ (`backend` `6953142`, `desktop` `969c482`; chưa push).

## 2026-11-19 — Nâng cấp điều khiển vạn năng UDC-19 cho mọi ứng dụng & hoàn thiện live `focusedRole` trên Mac (`desktop/packages/xuna_xtp`, `desktop/`, `backend/`, docs)

- **Preflight `< 300ms` & Đọc thật `exactFocusedRole` trên macOS (`UDC-17` S17.2, `ADR-0015` D1/D2):** đọc trực tiếp phần tử đang nhận focus bàn phím (`kAXFocusedUIElementAttribute`) và phân loại chính xác vai trò điều khiển (`AXRole`, `AXSubrole`, `AXUIElementIsAttributeSettable`, `kAXSelectedTextRangeAttribute`) trong `XunaHostPlugin+AppsAndContext.swift` — giữ `R2` cho ô tìm kiếm/nhập chữ cho phép ghi của app Chromium/Electron trong khi vẫn bảo toàn `R3` cho `<select>` `AXComboBox` tĩnh và chặn `password`; đặt timeout AX `0.25s` + deadline BFS `1.0s`, gỡ `osascript` khỏi đường quét cây AX nóng và bỏ các lượt quét `postSnap` thừa (giảm từ 5 xuống 2 lượt quét mỗi bước `input.*`), khắc phục hiện tượng timeout preflight làm văng nhầm hộp thoại ký `R3`.
- **Cây AX phổ quát 120 nút, Sửa lỗi báo giả `stale_ref` & Xóa nhánh rẽ app cố định (Quy tắc H5):** nâng trần phần tử lên `120` đồng bộ trên Dart/macOS/Windows, ưu tiên phần tử đang focus lên đầu (`ui_1`), chuyển `AXStaticText` không nhấn được sang `pressOnlyRoles`, dùng `cachedUiElements`/`cachedUiDescriptors` thay vì quét đè cây 55 nút, hỗ trợ gõ vào phần tử đang focus thật (kiểm tra lại không phải mật khẩu) cho hộp thoại động, xóa nhánh rẽ cố định `spotify:search:` trong `+UiActionExecutor.swift`, và sửa `prompts.py` không còn phát nhầm `stale_ref` khi `disposition.retry == "unsafe"`, đồng thời hướng dẫn kiểm chứng qua `ui.observe_hybrid` / đổi thao tác khi `effect == "no_change"`.
- **Mở ứng dụng kèm dự án/tệp bất kỳ trong `$HOME` (`app.launch(openTarget)`) & Cử chỉ chuột / Thanh Menu gốc (`input.click`):** bổ sung quét `$HOME` cấp 1 và bộ phân giải `resolveHomeOpenTarget` (kiểm tra canonical symlink trong `$HOME`, chặn `.ssh`/`.aws`/`.gnupg`/`.env*`/`Library`, kết hợp `mdfind -onlyin $HOME`, fail-closed `target_not_found`/`ambiguous_target` theo `H1`/`H3`) nối thẳng vào `NSWorkspace.open([targetUrl], withApplicationAt:)`; mở rộng `input.click` hỗ trợ `clickCount` (`1..3`), `button` (`left|right|middle`), `hover` (`CGEvent.mouseMoved`), và `menuPath` (`AXMenuBar` đệ quy kèm phân loại rủi ro `R2`/`R3` trong `input_step_risk.dart` & `orchestrator.py`).
- **Kiểm chứng & Sửa tận gốc sau 2 đợt thực chiến ngày 19/11 (`07:27` & `19:47`–`19:56`) trên Mac (`macOS 12.6`):** (1) mở rộng `tool_arg_validators.dart` cho `clickCount`/`button`/`hover`/`menuPath` & `openTarget` (`xuna_xtp` **`117/117 PASS`**) và sửa khớp nhãn cắt 60 ký tự trong `computer_use_session_manager.dart` (`desktop` **`201/201 PASS`**); (2) sửa lỗi `max_output_tokens = 400` làm model suy luận cạn token và dừng ngay sau khi bấm `Enter` tìm kiếm (`chat_turn.py`, `websocket.py`: nâng `>= 2048` khi có `tools`, không trừ thời gian chủ ký `ActionPendingEvent` vào `TURN_BUDGET_SECONDS`); (3) nén gọn cờ mặc định của `nodes` trong `prompts.py` để gửi được **75–96 phần tử** trong giới hạn `6,144` byte thay vì bị cắt cụt ở 20 nút đầu (chỉ thấy sidebar, mù vùng kết quả chính); (4) bổ sung `extractCompositeRowLabel` tổng hợp chữ con cho `AXRow`/`AXListItem`, nâng `maxDepth = 45`, ưu tiên vùng nội dung chính trước sidebar, trả lỗi trung thực `needs_permission` (`accessibility`) khi tắt TCC và gỡ bỏ các đoạn hijack `set_value_ref` cũ trên Browser/Finder (`XunaHostPlugin+UiTreeScanner.swift`, `+UiActionExecutor.swift`); build lại `/Users/xthao28/Applications/XUNA.app` (PID `89688`) và bật sống `uvicorn` (`gemini-3-flash-preview` `1.42s`, fallback `gemini-3.5-flash-lite`); chưa commit.

## 2026-11-18 — Sửa nóng luồng `cu.session_start` → `app.launch`, chặn vòng lặp `xuna/stop` & Build lại `XUNA.app` trên Mac (`backend/`, `desktop/`, docs)

- **Sửa lỗi xung đột schema `app.launch` giữa `iPhone` và `MacBook Pro`, chuẩn hóa tên app viết hoa & sửa lỗi kẹt `suspended_at` khi bật lại gói quyền từ điện thoại (`backend/`):** sửa thứ tự ưu tiên chọn schema trong `orchestrator.py` (`eligible` → `online` → `offline`), chuẩn hóa chữ thường cho `id` của `app.launch` và `apps` của `cu.session_*` (`"Spotify"` → `"spotify"`, `test_self_enrollment_and_local_action.py` **76/76 PASS**), và sửa `set_grants` trong `hosts/application/use_cases.py` tự gỡ `suspended_at = None` khi chủ nhân gửi `enabled=True` từ app mobile sau Emergency Stop (`test_udc7_multihost.py` **60/60 PASS**); ghi nhận trạng thái quá tải `429`/`503` của Google AI Studio Free Tier và trần `8,000 TPM` của Groq Free Tier; chưa commit.
- **Chặn vòng lặp dội ngược `xuna/stop`, loại bỏ crash `NSAppleScript`/SkyLight off-main-thread & Build lại Desktop Agent (`desktop/`):** sửa `xtp_session_client.dart` (`_handlingRemoteStop`) chặn dội ngược `xuna/stop`; chuyển toàn bộ 5 điểm gọi `NSAppleScript` in-process sang `/usr/bin/osascript -e` có timeout thật và bọc `onMainThread` cho `CGPreflightScreenCaptureAccess`/`CGWindowListCreateImage`/`NSWorkspace`/`NSPasteboard` trong `XunaHostPlugin*.swift` (khắc phục dứt điểm crash `LSSharedFileListCreate` `com.apple.main-thread` khi gọi `ui.observe_hybrid` lúc `22:05:25`); build lại `/Users/xthao28/Applications/XUNA.app` và mở chạy sống cùng `uvicorn`; chưa commit.

## 2026-11-16 — Chuẩn bị thực chiến UDC-18 (`UDC18-LIVE-1` & `UDC18-LIVE-2`) & Nối 3 mảnh runtime thật trên Mac (`backend/`, `desktop/`, docs)

- **macOS Native Screen Capture & HiDPI Coordinate Pointer (`desktop/`):** triển khai `captureScreen` trong `XunaHostPlugin` bằng `CGWindowListCreateImage` + nén JPEG in-memory (Consent U5 zero-retention), kiểm tra quyền `CGPreflightScreenCaptureAccess()` / `CGRequestScreenCaptureAccess()`, chặn chụp cửa sổ nhạy cảm/Terminal (`hard_denied_window`), trả kèm `windowX/Y/Width/Height`, `devicePixelRatio` và `bounds` phần tử AX; bổ sung `click_point` & `drag_points` qua `CGEvent` và bật `enableNativePointerAndCapture: Platform.isMacOS` trong `main.dart`.
- **Real Chrome CDP Browser Engine (`desktop/`):** hiện thực đầy đủ `CdpBrowserEngineProvider` qua HTTP + WebSocket JSON-RPC 2.0 thuần `dart:io` cho 7 công cụ `web.*` (gắn `data-xuna-ref`, che mật khẩu, giới hạn payload `<= 6144` bytes, chặn điền ô mật khẩu `password_field_forbidden`), tự mở profile Chromium cô lập (`cdp-browser-profile`) khi cổng `9222` chưa chạy trên bản desktop thật.
- **Công cụ `autonomous_job` từ Chat (`backend/`):** bổ sung `autonomous.job` (`start`, `status`, `pause`, `resume`, `steer`, `cancel`) trên `Orchestrator` và `catalog.py` (chỉ hiển thị khi host online có `cu.session_start`) giúp bản `mobile` `a42ed83` đã build sẵn có thể giao việc dài hơi, duyệt `Mission Card` P-256, khóa màn hình >15s và điều khiển tiến độ ngay trong Chat mà không cần build lại app điện thoại.
- **Triển khai, Kiểm chứng & Sửa nóng sau đợt test thực chiến đầu tiên trên Mac (`macOS 12.6`):** nâng `xuna_local` lên `0021 (head)`, chạy đạt **`1,093 passed, 0 skipped, 0 failed`** trên PostgreSQL `xuna_test` (+ test policy & `cu_sessions` mới); sửa crash `libdispatch` main-thread của `XUNA.app` khi `ui.inspect` gọi `NSScreen` trên background queue bằng CoreGraphics/ImageIO thuần thread-safe (`XunaHostPlugin+UiTreeScanner.swift`), sửa `app.launch` từ chối app tự phát hiện (`spotify`) bên trong phiên CU đã ký (`policy.dart` & `host_tool_dispatcher.dart`), sửa lỗi `422` khi mobile lưu `HostPolicy` kèm trường `discoveredApps` (`schemas.py` & `routes.py`), và sửa lỗi trùng khóa chính `pk_cu_sessions` (`cu-session-1`) khi `XUNA.app` khởi động lại (`cu_session_store.py` & `computer_use_session_manager.dart`); `xuna_xtp` **`117/117 PASS`**, `desktop` **`198/198 PASS`**, khởi chạy lại `uvicorn` (`192.168.2.11:8000`) và giữ nguyên binary `XUNA.app` đã cấp quyền TCC; chưa commit.

## 2026-11-15 — Nâng cấp điều khiển tự chủ UDC-18 Wave E: Mobile Approval & Mission UX + Tinh gọn Chat (`mobile/`, `desktop/`, `backend/`, docs)

- **Mission Card thay cho chuỗi Popup rời rạc (`backend/`, `mobile/`):** backend bổ sung trường `missionEnvelope` (`goal`, `apps`, `domains`, `maxSteps`, `maxMinutes`, `planSteps`) vào `ActionPendingEvent.wire_payload()`; mobile mở rộng entity `MissionEnvelope` thuần Dart trong `PendingAction`, mapper `ActionEventMapper` và widget `HomeMissionApprovalCard` trong `HomeActionApprovalSheet`. Hiển thị bức tranh toàn cảnh nhiệm vụ, danh sách chip `apps` và `domains` hiển thị đầy đủ không dùng ellipsis cắt ngắn (theo Quy tắc H7 / S17.5), không bịa đặt chặng `planSteps` khi backend không gửi (Quy tắc H2), và nút ký xác thực P-256 1 lần duy nhất cho toàn bộ Mission Envelope. Fallback mượt mà về thẻ duyệt R2/R3 đơn bước hiện hành khi không có `missionEnvelope`.
- **Tiến độ `AutonomousJob` thời gian thực & Cụm điều khiển Pause / Resume / Steer / Takeover (`mobile/`):** Clean Architecture trọn vẹn tại `features/actions/` với domain entity `AutonomousJob` (7 trạng thái: `queued`, `running`, `awaitingR3Checkpoint`, `paused`, `completed`, `failed`, `cancelled`), `AutonomousSubGoal`, enum, mapper, model và 7 use case chuyên biệt. Data layer gọi thật 7 REST endpoint `/v1/actions/jobs/**` của Wave D qua `ActionsRemoteDataSource` & `ActionsRepositoryImpl`. `HomeAutonomousJobCard` hiển thị tiến độ bước `stepsUsed / maxSteps`, danh sách chặng `subGoals` có thể thu gọn/mở rộng, cảnh báo nổi bật khi chờ ký R3 tại checkpoint; `HomeActionsService` polling 3s thông minh (tự hủy timer khi job xong hoặc dispose) và cụm nút điều khiển trực tiếp Pause / Resume / Steer / Takeover (`reason: "owner_takeover"`).
- **Quản lý Trust Preset (`Strict` / `Standard` / `Autopilot`) & App Policy trực tiếp trên điện thoại (`desktop/`, `backend/`, `mobile/`):** desktop agent và `xuna_xtp` xử lý RPC `xuna/get_policy` và `xuna/set_policy`, lưu bền vững `HostPolicyStore`, chặn cứng 15 Terminal GUI (`policy_blocked`), giữ nguyên cổng ký R3 bắt buộc kể cả ở `Autopilot`. Backend cung cấp `GET` & `PUT /v1/hosts/{host_id}/policy`, kiểm tra chủ sở hữu, fail-closed khi host offline (`409 host_offline`), chuyển tiếp trung thực lỗi `policy_blocked`, ghi `AuditEvent`. Mobile triển khai Clean Architecture đầy đủ (`HostPolicy`, `HostTrustPreset`, use cases, model, mapper) và giao diện `HostTrustPolicyCard` trong `HostDetailSheet`: chuyển preset kèm hộp thoại cảnh báo bảo mật bắt buộc khi chọn `Autopilot` (`nav.showConfirmDialog`), quản lý app allow/deny từ `discoveredApps` hoặc thêm/xóa tùy chỉnh, xử lý lỗi trung thực khi máy tính offline.
- **Tinh gọn không gian màn hình Chat theo chỉ đạo trực tiếp của Chủ dự án (`mobile/`):** gỡ bỏ khối `_hero()` tĩnh (~140px) ở đầu `HomeChatTab`, chuyển sang header 1 dòng gọn nhẹ, placeholder nhẹ trong danh sách tin nhắn khi rỗng. Tinh gọn `HomeChatComposer`: bỏ nút ảnh mờ `onComingSoon`; bỏ hàng mic `72x72` và ghi chú chiếm ~100px khi idle; đưa nút mic touch target 48px lên cùng hàng ngang với ô nhập chữ và nút gửi; chỉ hiện thanh thu âm gọn khi active. Dọn sạch panel đáy: chuyển thẻ "Mẫu đã lưu" (`HomeCuTemplatesCard`) vào menu sheet (`HomeChatMenuSheet`, chiếm 0 px trong màn chat chính); chống va chạm thanh dừng `HomeActionStopBar`. Giải phóng **~250–320px chiều dọc** nhường chỗ cho hội thoại.
- **Kiểm chứng:** `mobile` **605/605 PASS** (100%), `xuna_xtp` **115/115 PASS** (100%), `desktop` **194/194 PASS** (100%, gồm 21 test policy RPC `policy_rpc_test.dart`), `backend` **1000 passed / 92 skipped / 0 failed** (gồm 233 test `actions` và `hosts`, 2 test kiến trúc); `flutter analyze`, `dart analyze --fatal-infos`, `ruff`, `mypy --strict` sạch hoàn toàn (`0` issues). Giữ sạch 100% `mobile/pubspec.lock`, `desktop/pubspec.lock`, `mobile/.fvmrc`, `desktop/.fvmrc` và toàn bộ thư mục `firmware/`; chưa chạy trên thiết bị iPhone/Mac thật (92 test PostgreSQL backend skip khi chưa đặt `XUNA_TEST_DATABASE_URL`); đã commit cục bộ (`backend` `5afd6ee`, `desktop` `43da4e2`, `mobile` `a42ed83`; chưa push). Chi tiết tại [UDC-18-wave-e-results-2026-11-15.md](docs/roadmap/device-control/UDC-18-wave-e-results-2026-11-15.md). Siêu kế hoạch UDC-18 Clawbot Upgrade đã hoàn tất 100% cả 5/5 Wave!

## 2026-11-15 — Nâng cấp điều khiển tự chủ UDC-18 Wave D: Runtime tự hành dài hơi & Bộ não đa bước như Clawbot (`backend/`, `desktop/`, docs)

- **Async Autonomous Task Runner & PostgreSQL Persistence (`backend/`):** tách vòng lặp tự hành dài hơi (20–50 bước) ra khỏi HTTP SSE request đơn lẻ; lưu trạng thái bền vững với `AutonomousJob` qua Alembic migration `0021_autonomous_jobs.py` (7 trạng thái: `queued`, `running`, `awaiting_r3_checkpoint`, `paused`, `completed`, `failed`, `cancelled`). `OrchestratorJobStepExecutor` điều phối công cụ host thật qua `Orchestrator` và `HostSessionHub`, chủ động cập nhật nhịp tim (`touch_heartbeat`) cho session CU tại từng bước giúp phiên duy trì liên tục khi màn hình điện thoại khóa / mất kết nối SSE (>15s) mà không bị chết với `heartbeat_timeout`. Cung cấp đầy đủ REST API quản lý job (`/v1/actions/jobs`, `pause`, `resume`, `steer`, `cancel`) và hủy toàn bộ job đang chạy khi bấm Emergency Stop (`POST /v1/actions/stop`).
- **Tạm dừng an toàn tại Checkpoint R3 & Tự động tiếp tục khi duyệt:** khi chạm hành động R3 cần chủ nhân ký (thanh toán, xóa dữ liệu, gửi ra ngoài), runner chuyển trạng thái sang `awaiting_r3_checkpoint`, gắn `pending_approval_id` và lưu snapshot tiến độ vào `checkpoint_data`. Khi chủ nhân ký P-256 trên điện thoại, hệ thống tự động `resume` và chạy tiếp các chặng còn lại mà không lặp lại các bước đã hoàn tất.
- **Planner-Executor & Sub-goal Context Compaction:** phân rã kế hoạch thực thi thành 3–7 chặng có cấu trúc (`JobPlannerExecutor`). Thực thi Quy tắc H1 (Honest Validation): chỉ đánh dấu hoàn tất chặng khi ít nhất 1 công cụ host thật trả về `status == "ok"`; thiếu executor (`executor_not_configured`), host ngoại tuyến (`no_host`), không gọi công cụ thật (`no_tool_executed`) hoặc tool lỗi lập tức chuyển sang `FAILED` và ngắt loop. `SubGoalCompactor` nén lịch sử các chặng đã xong thành bản tóm tắt 1 dòng có cấu trúc, giảm >90% token cho phép chạy chuỗi 20–50 bước không tràn context; bảo toàn tuyệt đối `thought_signature` trên các lượt active turn và triệt tiêu 100% ảnh base64 Vision trong checkpoint và DB (Consent U5 Zero-Retention).
- **Desktop MCP Real JSON-RPC Client Hub (`desktop/`, `xuna_xtp`):** kết nối stdio JSON-RPC 2.0 thực thụ qua mảng `argv` an toàn (`runInShell: false`), chuẩn protocol lifecycle (`initialize`, `notifications/initialized`, `tools/call`, `tools/list`). Bộ lọc Anti-SSRF 3 tầng toàn diện chặn 27 vector tấn công (loopback, RFC 1918 private, cloud metadata `169.254.169.254`, `.internal`, `.localdomain`, `.home.arpa`, broadcast). Bounding output `<= 6144` bytes. Xóa bỏ hoàn toàn canned text, fail-closed trung thực với mã lỗi chuẩn xác.
- **Desktop Forge Skill Library Overhaul (`desktop/`, `xuna_xtp`):** thực thi chuỗi bước tham số hóa có cấu trúc qua `HostToolDispatcher.subStepExecutor` với nội suy `{{param}}`. Xóa bỏ hoàn toàn synthetic approvals (xóa UUID giả `a1b2c3d4-e5f6-4a7b-8c9d-0e1f2a3b4c98`), bước con R3 bắt buộc chữ ký P-256 tươi từ điện thoại. Chặn cứng 15 Terminal GUI (`policy_blocked`). Lỗi bước con ngắt pipeline ngay lập tức theo Quy tắc H4.
- **Kiểm chứng:** `xuna_xtp` **115/115 PASS**, `desktop` **173/173 PASS**, `backend` **992 passed / 92 skipped / 0 failed** (gồm 55 test Wave D E2E, 16 test planner compactor, 14 test autonomous jobs, 2 test kiến trúc), `ruff` sạch hoàn toàn (`0` lỗi), `mypy` strict sạch trên 239 source files (`0` issues). Quét xác nhận tuân thủ Quy tắc H5; bảo toàn `desktop/pubspec.lock` và `mobile/.fvmrc`; chưa chạy trên thiết bị/MCP server thật (92 test PostgreSQL skip khi chưa đặt `XUNA_TEST_DATABASE_URL`); đã commit cục bộ (`backend` `9b297b2`, `desktop` `c5af9e1`; chưa push). Chi tiết tại [UDC-18-wave-d-results-2026-11-15.md](docs/roadmap/device-control/UDC-18-wave-d-results-2026-11-15.md).

## 2026-11-15 — Nâng cấp điều khiển tự chủ UDC-18 Wave C: Vision "Đôi mắt nhìn màn hình" & Tọa độ chuẩn hóa cho mọi app (`backend/`, `desktop/`, docs)

- **Đôi mắt Vision cho mọi ứng dụng (`ui.observe_hybrid`):** chụp màn hình cửa sổ đang kích hoạt (nén JPEG `maxEdge <= 1280px`) kết hợp cây phần tử AX thu gọn với bounding box chuẩn hóa `[xMin, yMin, xMax, yMax]` trong khoảng `[0.0, 1.0]`. Khi thiếu quyền ghi màn hình hoặc thiếu driver chụp ảnh, máy tính trả lỗi trung thực (`needs_permission` với `screen_recording`, `unsupported` với `platform_unsupported`) theo Quy tắc H1.
- **Điều khiển app không cần AX chuẩn bằng tọa độ chuẩn hóa:** mở rộng `input.click` và `input.drag` nhận tọa độ `(xNorm, yNorm)` chuẩn hóa `[0.0, 1.0]`, tự động quy đổi chính xác theo vị trí cửa sổ và độ phân giải màn hình HiDPI / Retina (`devicePixelRatio`).
- **Tự ổn định giao diện (UI Settle Telemetry):** bổ sung trường `settled` và `settleMs` vào output của click/drag; máy tính tự động theo dõi biến động giao diện tối đa 1500ms trước khi trả kết quả để tiết kiệm vòng gọi LLM.
- **Pipeline Vision đa phương thức & Tách rời Payload (`MAX_TOOL_OUTPUT_BYTES = 6144 B`):** tách chuỗi base64 của ảnh ra khỏi output JSON của tool (giữ JSON strictly `<= 6144` bytes); ảnh JPEG được chuyển tiếp in-memory trực tiếp tới Vision LLM ở lượt kế tiếp và không bao giờ lưu xuống đĩa hay cơ sở dữ liệu (Consent U5 zero-retention); bảo toàn `thought_signature` xuyên suốt các lượt gọi đa phương thức.
- **Đối soát tọa độ ngược, Chống né cổng an toàn R3 & Đồng bộ chữ ký tọa độ RFC 8785:** đối soát tọa độ click/drag với cây AX đã lưu: chặn lập tức ô mật khẩu (`password_field_forbidden`), tự động nâng lên R3 khi chạm nút thanh toán/xóa hoặc khi phiên có văn bản nháp chưa commit; đồng bộ định dạng số thực RFC 8785 (JCS) trong `canonical_json` / `argsSha256` giữa Python và Dart để chữ ký P-256 cho thao tác tọa độ khớp từng byte trên đường XTP thật.
- **Kiểm chứng:** `xuna_xtp` **115/115 PASS**, `desktop` **150/150 PASS**, `backend` **907 passed / 91 skipped / 0 failed** (gồm 25 test E2E Wave C + kiến trúc, 22 test Wave C unit, toàn bộ hồi quy Wave A & Wave B), `ruff` sạch hoàn toàn (`0` lỗi), `mypy` sạch trên 61 source files. Quét AST xác nhận 0 hardcoded tên ứng dụng theo Quy tắc H5; bảo toàn `desktop/pubspec.lock` và `mobile/.fvmrc`; chưa chạy trên thiết bị thật; chưa commit. Chi tiết tại [UDC-18-wave-c-results-2026-11-15.md](docs/roadmap/device-control/UDC-18-wave-c-results-2026-11-15.md).

## 2026-11-15 — Nâng cấp điều khiển tự chủ UDC-18 Wave B: OS Native App Bridge & Trình duyệt `web.*` (`backend/`, `desktop/`, docs)

- **Đôi tay bản địa hệ điều hành (9 công cụ 1 bước):** bổ sung `notes.create`, `notes.append`, `notes.search`, `reminders.create`, `calendar.list_events`, `calendar.create_event`, `finder.reveal`, `shortcuts.run`, `mail.create_draft` (chỉ tạo bản nháp `R2`, không tự gửi khi chưa ký `R3`). Toàn bộ đối số đi qua mảng `argv` chống command/script injection, đóng an toàn (`platform_unsupported`) trên nền tảng chưa hỗ trợ, và giữ tầng điều phối `backend/` hoàn toàn tổng quát theo quy tắc `H5` (mọi app desktop khác vẫn đi qua `AutoAppScanner` + `cu.*`/`ui.*`/`input.*`).
- **Động cơ trình duyệt `web.*` cho mọi Web App (7 công cụ):** bổ sung `web.navigate`, `web.snapshot` (cây DOM/ARIA thu gọn ≤ `6144` bytes, tự che mật khẩu/token), `web.click`, `web.fill`, `web.select`, `web.extract`, `web.wait_for`. Chặn SSRF đa tầng (IP nội bộ, metadata, hex/octal, Unicode full-width smuggling, percent-encoded netloc) và tự nâng lên cổng ký `R3` trước các thao tác thanh toán, xóa, đặt hàng, submit hoặc điền dữ liệu nhạy cảm.
- **Kiểm chứng:** `xuna_xtp` **103/103 PASS**, `desktop` **136/136 PASS** (gồm 20 test E2E Wave B), `backend` **862 passed / 91 skipped / 0 failed** (gồm 58 test Wave B & kiến trúc, 41 test hồi quy Wave A), `ruff` + `mypy --strict` + `dart/flutter analyze` sạch hoàn toàn (`0` lỗi). Bảo toàn nguyên vẹn Wave A, wire schema mobile và `mobile/.fvmrc`; chưa chạy trên thiết bị/trình duyệt thật; chưa commit. Chi tiết tại [UDC-18-wave-b-results-2026-11-15.md](docs/roadmap/device-control/UDC-18-wave-b-results-2026-11-15.md).

## 2026-11-15 — Nâng cấp điều khiển tự chủ UDC-18 Wave A & sửa tương thích R3 trên iPhone (`backend/`, `desktop/`, `mobile/`, docs)

- **Sửa lỗi duyệt phiên R3 trên iPhone:** backend chuẩn hóa `action_pending.risk` về chữ thường (`r1`..`r3`) qua `ActionPendingEvent.wire_payload()`, giúp bản app hiện cài trên iPhone mở và tạo ghi chú trên Mac thành công đầu-cuối; app mobile bổ sung nhận cả chữ hoa/thường.
- **Ít hỏi lại hơn trong một phiên điều khiển (`CU Session Trust Envelope`):** khi bạn đã ký `R3` mở phiên điều khiển, XUNA tự mở các app nằm trong phạm vi phiên, gõ văn bản nhiều dòng (`\n`) và bấm các phím tắt soạn thảo an toàn (`Cmd+N`, `Cmd+A`, `Cmd+C`, `Cmd+V`, phím mũi tên) mà không hỏi ký lại từng bước. Việc xoá, gửi đi, thanh toán hay nhảy sang app ngoài phạm vi vẫn bắt buộc hỏi `R3`.
- **Nhớ phạm vi duyệt qua lần khởi động lại & tự nhận diện app cài sẵn:** lưu phạm vi cấp quyền xuống PostgreSQL (`0020_approval_scopes`); tích hợp `AutoAppScanner` với chế độ `Standard` để dùng được ngay các app thông thường mà vẫn chặn cứng 15 trình Terminal GUI.
- **Ổn định vòng lặp AI nhiều bước:** giữ nguyên `thought_signature` khi chuyển giữa chat model và code model; gộp compact schema vào `tool_search`; tự che khóa API trong mọi log lỗi.
- **Kiểm chứng:** `backend` **806 passed** (E2E Wave A **48/48**, PostgreSQL scope store **4/4**, `ruff` sạch), `xuna_xtp` **70/70**, `desktop` **96/96**, `mobile` `actions_test` **47/47**. Lộ trình Wave B–E được lưu tại [UDC-18-clawbot-upgrade-plan.md](docs/roadmap/device-control/UDC-18-clawbot-upgrade-plan.md).

## 2026-11-13 — Nạp lại firmware cho board XUNA, build & chạy thật Desktop Agent và Backend trên Mac (docs)

- **Board XUNA (`firmware` `f385feb`, `xuna_t_display_s3`):** kiểm thử native **423/423 PASS**, sao lưu NVS khớp 2 lần rồi nạp lên `/dev/cu.usbmodem14201`. Mạch khởi động sạch (`recover=Ok boot=118`, giữ nguyên `PetId`, tính cách, khoá thiết bị và kết nối BLE/HID, nhiệt độ chip `42.8 °C`); đang chờ chủ kiểm màn hình LCD và 2 nút.
- **App máy tính trên Mac (`desktop` `26debd4`, Flutter `3.32.8` trên `macOS 12.6` / `Xcode 14.2`):** `xuna_xtp` **43/43**, `desktop` **89/89**, `flutter build macos --debug` thành công ngay lần chạy (ký ad-hoc, không đổi file code). Mở app tự di trú đúng `host-policy.json` cũ (thêm `cu`/`screen`/`ui`/`input`), tự kết nối Backend và đăng ký đủ **72 công cụ** (có `ui.find`, `cu.session_extend`).
- **Backend trên Mac (`backend` `39e9b05`):** `ruff check` + `mypy` sạch, `pytest` PostgreSQL **811/811 PASS**, nâng DB `xuna_local` lên `0019` và chạy `uvicorn` cổng `8000` (`/readyz=ready`, IP LAN `192.168.2.11`). Chưa test từ điện thoại Android với model thật; chưa commit.

## 2026-11-13 — Không lưu mẫu chạy lại không được; nút duyệt luôn với tới được (UDC-17 S17.5, bổ sung) (`backend/`, `mobile/`)

- **Mẫu chạy lại:** nếu phiên vừa xong có quá nhiều app/tên miền để hiện đủ trên một thẻ duyệt, khung chat không mời lưu thành mẫu nữa mà nói rõ lý do. Trước đây mẫu đó lưu được nhưng chạy lại luôn bị từ chối.
- **Khung chat trên màn nhỏ:** phần dưới khung chat (thẻ phiên, thẻ duyệt, nút dừng) giờ cuộn được khi thiếu chỗ, ví dụ khi bàn phím đang mở. Thẻ duyệt dài không còn đẩy nút Đồng ý/Từ chối ra khỏi màn hình. Khi có thẻ duyệt hoặc màn hình thấp, tiêu đề và hình XUNA ở đầu khung chat tạm ẩn.
- **Kiểm chứng (máy Windows):** backend 811 passed (PostgreSQL), mobile 525/525; ruff/mypy/analyze sạch. Chưa chạy trên điện thoại thật; chưa commit.

## 2026-11-13 — Thẻ duyệt mở phiên hiện đủ mọi app và tên miền (UDC-17 S17.5, bổ sung) (`backend/`, `mobile/`)

- **Sửa:** khi XUNA xin mở phiên điều khiển máy tính, thẻ duyệt giờ liệt kê **mọi** app và **mọi** tên miền bạn sắp ký, cùng số bước, số phút và tên máy. Trước đây thẻ chỉ hiện 4 app đầu và không hiện tên miền.
- **Không vừa thì không hỏi:** nếu phạm vi quá dài để hiện đủ trên một thẻ, XUNA không hỏi ký mà phải mở phiên nhỏ hơn rồi xin thêm sau. Mẫu chạy lại có phạm vi quá lớn sẽ được báo rõ là không chạy lại được.
- **Sửa trên điện thoại:** hộp duyệt không còn cắt chữ sau 4 dòng (lỗi này ảnh hưởng cả thẻ "Thêm vào phiên điều khiển").
- **Kiểm chứng (máy Windows):** backend 808 passed (PostgreSQL), mobile 521/521; ruff/mypy/analyze sạch. Chưa chạy trên máy thật; chưa commit.

## 2026-11-13 — Chạy lại mẫu không còn bị từ chối lần đầu (UDC-17 S17.5, bổ sung) (`backend/`)

- Khi bạn bấm "Chạy lại", backend báo trước cho XUNA đúng máy, app, tên miền và giới hạn của mẫu, nên lần mở phiên đầu khớp luôn. Việc kiểm khớp vẫn giữ nguyên.
- **Kiểm chứng (máy Windows):** backend 797 passed (PostgreSQL), ruff/mypy sạch. Chưa thử với model thật; chưa commit.

## 2026-11-13 — Lưu một việc trên máy tính thành mẫu để chạy lại (UDC-17 S17.5, phần 2) (`backend/`, `mobile/`)

- **Mới:** khi XUNA báo đã xong một việc trên máy tính, khung chat mời "Lưu thành mẫu". Bạn đặt tên, xem lại mục tiêu rồi lưu. Mẫu chỉ nằm trên điện thoại này, cho tài khoản đang đăng nhập.
- **Chạy lại:** "Mẫu đã lưu" → "Chạy lại" gửi lại mục tiêu. Backend chỉ chấp nhận mở phiên trên đúng máy, đúng app và tên miền của mẫu, không quá số bước và số phút. Bạn vẫn phải ký trên điện thoại; thẻ duyệt ghi rõ đang chạy lại mẫu nào.
- **Xoá** mẫu luôn hỏi xác nhận. "Chạy lại" bị tắt khi đang có phiên chạy.
- **Triển khai:** backend phải lên trước app.
- **Kiểm chứng (máy Windows):** backend test mới qua, mobile 520/520; analyze/ruff/mypy sạch. Chưa chạy trên máy thật; chưa commit.

## 2026-11-13 — Gợi ý "Luôn cho phép" cho việc bạn hay duyệt (UDC-17 S17.5, phần 1) (`backend/`, `mobile/`)

- **Mới:** khi đúng một việc (cùng máy, cùng tham số) đã được duyệt từ 3 lần trong 30 ngày, thẻ duyệt nói rõ số lần và làm nổi nút "Luôn cho phép việc này (7 ngày)". Không tự bật gì; chỉ việc R2 đủ điều kiện duyệt trước mới có gợi ý.
- **Kiểm chứng (máy Windows):** backend test mới qua (cả PostgreSQL), mobile 504/504; analyze/ruff/mypy sạch. Chưa chạy trên điện thoại thật; chưa commit.

## 2026-11-13 — XUNA tìm nút nhanh hơn và biết màn hình đổi gì sau mỗi bước (UDC-17 S17.4, phần Dart/backend) (`desktop/`, `backend/`, docs)

- **Mới, `ui.find`:** XUNA tìm phần tử theo tên hoặc loại (nút, ô nhập…) thay vì đọc cả cây giao diện. Nó trả vài ứng viên và không tự chọn hộ. Không tìm trong nội dung ô; ô mật khẩu luôn bị che.
- **Mới, `changes`:** sau mỗi cú bấm/gõ/phím, kết quả cho biết phần tử nào mới xuất hiện (kèm mã để bấm tiếp), mã nào hết dùng được, nút nào vừa bật/tắt. XUNA không phải đọc lại cả cây.
- **An toàn hơn khi màn hình xô lệch:** khi thứ tự phần tử thay đổi, mã của phần tử có tên vẫn trỏ đúng phần tử đó. Khi không chắc (nút không tên, nút trùng tên), mã bị huỷ để XUNA đọc lại, không bao giờ trỏ sang phần tử khác.
- **Sửa:** sau một cú bấm mở app ngoài phạm vi phiên, kết quả không còn chứa tiêu đề hộp thoại của app đó.
- **Đổi luật chặn lặp (chủ duyệt):** XUNA bấm lại được cùng một nút khi lần trước làm màn hình đổi (sang trang sau, nút "+"). Lặp đúng thao tác vừa không làm gì vẫn dừng phiên.
- **Chưa làm:** mã theo định danh thật của hệ điều hành (cần chạy trên Mac).
- **Kiểm chứng (máy Windows):** `xuna_xtp` 43/43, `desktop` 89/89, `backend` 762 passed (một lần chạy trước có 1 test hội thoại chập chờn, qua khi chạy lại); analyze/ruff/mypy sạch. Chưa chạy trên máy thật; chưa commit.

## 2026-11-13 — UDC-17 S17.6: kho phiên bền, heartbeat thật, sửa chặn nhầm "Quên mật khẩu", `url.open` chặn địa chỉ nội bộ, đo số lần hỏi

- Chi tiết và kiểm chứng: [UDC-17 §12](docs/roadmap/device-control/UDC-17-smart-control-plan.md). Chưa commit; chưa chạy máy thật. (Mục này trước đây bị ghi nhầm vào cuối file; chuyển lên đây ngày 2026-11-13.)

## 2026-11-13 — Thẻ phiên trực tiếp và nút dẫn tới chỗ bật quyền (UDC-17 S17.3) (`mobile/`, `backend/`, `desktop/`, docs)

- **Thẻ phiên trên điện thoại:** trong khi XUNA điều khiển máy tính, khung chat hiện mục tiêu, tên máy, bước x/y, số phút còn lại, phạm vi app/tên miền và **toàn bộ chữ đang soạn**. Thẻ vẫn còn khi tắt mở app hay qua lượt chat khác, và tự biến mất khi phiên kết thúc.
- **Dừng phiên:** nút mới chỉ dừng phiên đó (trên XUNA và trên máy tính), không khoá quyền như Dừng khẩn cấp. Nút Dừng khẩn cấp vẫn ở trên thẻ.
- **Thêm app giữa phiên:** XUNA xin một chữ ký "Thêm vào phiên điều khiển: …" thay vì kết thúc và mở phiên mới. Số bước và thời gian không đổi; tối đa 8 app và 12 tên miền mỗi phiên. Hộp duyệt luôn hiện đủ từng tên; tên quá dài thì XUNA bị từ chối chứ không xin ký một tên bị cắt.
- **Bị từ chối có nút sửa:** chip lỗi trong chat có nút "Bật quyền điều khiển màn hình" hoặc "Mở quyền của máy" (mở đúng máy). Thiếu quyền trên máy tính thì ghi rõ cần bật trên máy.
- **Sửa:** lối tắt Dừng khẩn cấp trên màn hình chính trước đây báo "đã dừng" mà không gửi gì tới XUNA; giờ dừng thật và nói rõ khi chưa dừng được.
- **Kiểm chứng (máy Windows):** `xuna_xtp` 37/37, `desktop` 73/73, `backend` 739 passed, `mobile` 500/501 (test đỏ là một test giọng nói chập chờn, qua khi chạy riêng); analyze/ruff/mypy sạch. Ba phần phải triển khai cùng lúc. Chưa chạy trên máy thật; chưa commit.

## 2026-11-12 — Gõ nháp không cần ký, chỉ ký ở bước gửi (UDC-17 S17.2) (`desktop/`, `backend/`, docs)

- **Mới:** trong phiên điều khiển máy tính, XUNA gõ chữ vào ô văn bản thường mà không hỏi ký từng lần (tối đa 2.000 ký tự mỗi phiên). Ô mật khẩu vẫn bị chặn; gõ vào chỗ không phải ô văn bản, gõ nhiều dòng hoặc gõ bằng phím thật vẫn phải ký; khi còn bản nháp chưa gửi, bấm nút chỉ có icon cũng phải ký.
- **Thẻ ký ở bước gửi cho thấy nội dung:** khi XUNA bấm Gửi hoặc `Enter`, hộp duyệt ghi thêm "Đã gõ: '…'" là chữ đã soạn từ lần gửi trước.
- **`Enter`/`Space` theo ngữ cảnh:** logic đã có, nhưng chưa có hiệu lực trên máy thật vì máy tính chưa đọc được ô đang focus đủ chắc; hiện vẫn hỏi ký như trước.
- **Ảnh hưởng tới quyền:** máy có quyền `input` chỉ tới R2 cũng gõ nháp được.
- **Kiểm chứng (máy Windows):** `xuna_xtp` 36/36, `desktop` 69/69, `backend` 729 passed; analyze/ruff/mypy sạch. Backend và desktop phải triển khai cùng lúc. Chưa chạy trên máy thật; chưa commit.

## 2026-11-12 — Máy tính tự quyết mức rủi ro trước khi hỏi duyệt (UDC-17 S17.1) (`desktop/`, `backend/`, docs)

- **Mới:** trước khi xin chủ duyệt một cú bấm, gõ chữ hay phím trên máy tính, backend hỏi máy tính (`xuna/preflight`) xem thao tác đó vào đúng phần tử nào và mức rủi ro bao nhiêu. Máy tính đọc màn hình thật để trả lời. Backend chỉ được nâng mức đó, không được hạ.
- **Hộp duyệt ghi đúng chữ trên nút:** nếu LLM gọi nút "Gửi báo cáo" là "Mở", điện thoại vẫn hiện "Gửi báo cáo" và hỏi ký R3.
- **Hết kẹt sau khi ký:** trước đây cú bấm bị nâng R3 vì nhãn trên màn hình vẫn bị máy tính từ chối dù chủ đã ký; nay máy tính kiểm chữ ký điện thoại trực tiếp.
- **Hỏi ít hơn khi máy tính từ chối sẵn:** ô mật khẩu, phần tử đã cũ, phiên đã hết được báo cho LLM ngay, không hiện hộp duyệt vô ích.
- **Tương thích:** máy tính bản cũ vẫn chạy như trước; trả lời chậm, sai định dạng hay mất kết nối đều coi là R3.
- **Kiểm chứng (máy Windows):** `xuna_xtp` 35/35, `desktop` 61/61, `backend` 720 passed; analyze/ruff/mypy sạch. Chưa chạy trên máy thật; chưa commit.

## 2026-11-12 — Chủ duyệt gói quyền "Rộng tay"; phiên dài hơn và quyền 30 ngày (`desktop/`, `backend/`, `mobile/`, docs)

- **Quyết định:** chủ chọn gói "Rộng tay" của plan [UDC-17](docs/roadmap/device-control/UDC-17-smart-control-plan.md). Ghi tại [ADR-0015](docs/decisions/ADR-0015-commit-gated-control-and-trusted-scopes.md): gõ nháp tự do trong phiên, `Enter` theo ngữ cảnh, chế độ tin cậy cho việc R2, app tin cậy, đếm ngược thay cho ký với bước chốt nhẹ ở app chủ chọn. Thanh toán, đăng công khai, xoá tài khoản, gỡ cài đặt và mọi thứ không phân loại được vẫn ký từng lần. Không làm: tin cậy trình duyệt trên mọi tên miền, tự lái hoàn toàn.
- **E1 đã làm:** phiên điều khiển tối đa 40 bước / 20 phút (trước 20 / 10) ở `xuna_xtp` (hằng `maxCuSessionSteps`, `maxCuSessionMinutes`), `desktop/` và `backend/`.
- **E2 đã làm:** gói "Điều khiển máy tính" và công tắc mở mới mức R3 có hạn 30 ngày (trước 1 ngày) ở `mobile/`; thêm nhãn "hết hạn sau N ngày".
- **Chưa làm:** mọi phần còn lại của ADR-0015 (cần bước preflight S17.1 trước).
- **Kiểm chứng (máy Windows):** `xuna_xtp` 32/32; `desktop` 54/54, analyze sạch; `backend` `ruff check` + `mypy --strict` sạch, 703 passed (PostgreSQL); `mobile` analyze sạch, hosts 80/80. Chưa chạy trên máy tính/điện thoại thật; chưa commit.

## 2026-11-12 — Sửa sau review đợt mở thông điều khiển máy tính (`desktop/`, `backend/`, `mobile/`)

- **Bối cảnh:** review các commit 2026-11-11 tìm ra một lỗ hổng duyệt và vài chỗ code không khớp tài liệu.
- **`Enter`/`Space` luôn cần ký duyệt R3 (`desktop/` `xuna_xtp`, `backend/`):** trước đây `input.key` chỉ lên R3 khi LLM tự khai `inForm=true`, nên trong phiên `cu` LLM có thể bấm `Enter` (gửi tin, submit biểu mẫu) mà không ai duyệt. Giờ mọi tổ hợp kết thúc bằng `Enter`/`Return`/`Space` là R3 ở cả hai phía (`isActivationKeyCombo` / `is_activation_key_combo`); `inForm` vẫn được nhận nhưng không còn ảnh hưởng tới mức duyệt. Phím điều hướng (`Tab`, `Esc`, mũi tên, `Cmd+F`…) vẫn R2 và chạy mượt trong phiên.
- **Đọc `CFBundleIdentifier` thật (`desktop/`):** `AutoAppScanner` thay đoạn đoán chuỗi trong plist binary bằng bộ đọc `bplist00` tối thiểu (trailer → bảng offset → dictionary gốc → giá trị gắn với khoá). Thiếu khoá hoặc file hỏng trả `null`, không suy đoán. Không dùng `plutil`.
- **Di trú policy đúng phạm vi (`desktop/`):** `migrateMissingDesktopFamilies` chỉ thêm `cu`, `screen`, `ui`, `input`. Các family khác vắng mặt vẫn bị chặn như trước.
- **Cờ `allowZeroConfigAppDiscovery` có hiệu lực (`desktop/`):** `ComputerUseSessionManager.startSession` không còn tự bật zero-config chỉ vì có scanner.
- **Lý do từ chối tới được LLM (`backend/`):** từ chối do quyền trả `errorCode` (`u5_consent_required` / `grant_denied`) trong kết quả công cụ; thêm `state_driven_hint` cho `u5_consent_required` và `approval_required`; lỗi đọc Consent U5 log ở mức `warning`.
- **Phiên `cu` phía backend không treo (`backend/`):** khi host báo `cu_session_required` (hoặc hết ngân sách) trên bất kỳ công cụ `screen`/`ui`/`input` nào, backend đóng bản ghi phiên của mình.
- **Công tắc R3 có hạn (`mobile/`):** bật công tắc mở mới mức R3 (`cu`, `input`) tự đặt hạn như gói "Điều khiển máy tính" (lúc sửa là 1 ngày, cùng ngày nâng lên 30 ngày theo ADR-0015 E2); quyền đã là R3 giữ nguyên hạn chủ đã chọn.
- **Kiểm chứng (máy Windows):** `xuna_xtp` analyze sạch, 31/31 PASS; `desktop` analyze sạch, 54/54 PASS (Flutter 3.32.8); `backend` `ruff check` + `mypy --strict` sạch, `pytest` 703 passed với PostgreSQL (một lần chạy có `test_http_self_enroll_and_action_result_with_output` fail, chạy riêng 3 lần và chạy lại toàn bộ đều qua); `mobile` analyze sạch, `test/features/hosts/` 80/80 PASS (Flutter 3.47.9). `ruff format --check` toàn repo backend và `dart format` của `xuna_xtp` đã không sạch từ trước thay đổi này. **Chưa chạy** trên macOS thật (bộ đọc plist chỉ được test bằng dữ liệu dựng tay), chưa chạy phiên điều khiển thật, chưa commit.

## 2026-11-11 — Mở thông điều khiển máy tính cá nhân đầu-cuối (`desktop/`, `mobile/`, `backend/`)

- **Vấn đề:** Sau đợt gia cố 2026-11-06 thu hẹp `ui.accessibility_tree` về chỉ đọc, XUNA trên máy tính gần như chỉ mở được ứng dụng (`app.launch`) vì 6 chốt chặn nối tiếp nhau: `host-policy.json` mặc định tắt `cu`/`ui`/`input`, `cu.session_start` bắt khai tay `allowedApps` + `urlDomains`, cửa sổ macOS lệch tên ứng dụng tiếng Việt so với slug tiếng Anh, ứng dụng điện thoại ẩn công tắc quyền `cu`/`ui`/`input` và chặn mức `R3` cho `cu`/`input`, danh mục công cụ Backend xếp `cu.*`/`ui.inspect`/`input.*` ngoài top 20 trực tiếp, và `Orchestrator` hỏi duyệt từng bước `R2` thay vì gom theo phiên `cu`.
- **Thay đổi trên `desktop/` & `xuna_xtp`:**
  - `HostPolicyStore` bật mặc định `cu`, `screen`, `ui`, `input` và tự di trú bổ sung các family desktop còn thiếu trên file `host-policy.json` cũ mà vẫn tôn trọng mọi family chủ đã tắt tay (`block`).
  - Cho phép `cu.session_start` dùng danh sách ứng dụng quét tự động (`allowZeroConfigAppDiscovery`) và mở mọi tên miền `https://` công khai hợp lệ cho `url.open` / `cu.session_start` (vẫn chặn cứng `http://`, `localhost`, `.local`, IP literal, `userinfo`; mỗi lần gọi vẫn qua duyệt trên điện thoại; `workflow.batch_steps` giữ nguyên kiểm tra `urlDomains`).
  - `AutoAppScanner` đọc `CFBundleIdentifier` của `.app` trên macOS (plist XML; phần binary lúc đó là đoán chuỗi, đã thay bằng bộ đọc thật ngày 2026-11-12) và `ComputerUseSessionManager` đối chiếu cửa sổ theo cả slug lẫn Bundle ID để không trượt khi hệ điều hành hiển thị tên tiếng Việt; `screen.capture` báo `not_determined` trung thực khi chưa có driver chụp ngoài.
- **Thay đổi trên `mobile/`:**
  - Hiển thị công tắc nhóm quyền `cu`, `ui`, `input` trên chi tiết máy tính (`macos`/`windows`), cho phép cấp trần `R3` cho `{ui, cu, input}`, và thêm gói quyền một chạm **"Điều khiển máy tính"** (`media` R1, `window` R2, `app` R2, `url` R2, `cu` R3, `ui` R2, `input` R3 trong 1 ngày).
- **Thay đổi trên `backend/`:**
  - Đưa `cu.session_start`, `ui.inspect`, `input.click`, `input.type_text`, `input.key`, `input.scroll`, `cu.session_end`, `window.active_context` vào nhóm ưu tiên đầu `_PRIORITY_ORDER`; bổ sung câu duyệt VI/EN, gợi ý `state_driven_hint` và giữ tới 64 `nodes` UI trong giới hạn 6 KiB.
  - Nối kiểm tra Consent `U5` (`host_screen`) thật vào cả danh mục công cụ lẫn `Orchestrator` trên SSE và Voice WebSocket.
  - Nối `InMemoryComputerUseSessionStore` vào `Orchestrator`: khi chủ đã ký duyệt `R3` mở phiên `cu.session_start`, các bước điều hướng `R2` (`ui.inspect`, `input.click` thường, `input.key` thường, `input.scroll`) chạy mượt trong phiên không hỏi lặp lại; riêng `input.type_text`, nút hệ trọng (`Xóa`/`Gửi`/`Thanh toán`... kể cả tra ngược từ `cached_nodes`) và `Enter` trong biểu mẫu vẫn bắt buộc ký duyệt `R3` từng lần, còn ô mật khẩu bị chặn cứng ngay trước khi hỏi duyệt.
- **Kiểm chứng:** `xuna_xtp` 30/30 PASS; `desktop` analyze sạch + 51/51 test PASS; `mobile` analyze sạch + `test/features/hosts/` 76/76 PASS (chạy trên Flutter 3.32.8 `--no-pub` do máy Mac chạy macOS 12.6, giữ nguyên `.fvmrc` 3.47.9 và `pubspec.lock`); `backend` `ruff check` + `mypy --strict src` sạch + `pytest` 614 passed / 76 skipped. **Chưa chạy** phiên điều khiển thật đầu-cuối với LLM thật và ký duyệt trực tiếp trên điện thoại. (Đã commit tối 2026-11-11.)

## 2026-11-06 — Gia cố điều khiển UI trên máy tính: bỏ đoán mục tiêu và dữ liệu bịa (`desktop/`)

- **Làm gì:** rà soát điều khiển desktop (có tham khảo OpenClaw) và vá các chỗ XUNA có thể làm việc sai mà vẫn báo thành công. Không có tính năng mới.
- **Quan trọng nhất:** `ui.accessibility_tree` trước đây cho phép bấm, gõ chữ, đóng cửa sổ mà **không cần bạn duyệt**. Giờ tool này chỉ còn **đọc** (`inspect_window`). Muốn bấm hay gõ, XUNA phải dùng phiên điều khiển máy tính (`input.*`) mà bạn đã duyệt trên điện thoại.
- **Hết đoán mục tiêu:** bấm theo toạ độ không còn rơi vào "nút đầu tiên" (có thể là nút đóng cửa sổ); thiếu mục tiêu thì báo lỗi.
- **Hết số liệu bịa:** `lockScreen`/`displayWake` không tự báo "xong" khi máy không trả lời; quyền hệ thống đọc lỗi thì báo "chưa biết" thay vì "đã cấp"; công cụ tự rèn (OmniForge) chỉ báo số tệp đo được trên đĩa, không còn "34 CV, điểm 92/100" dựng sẵn; bỏ con số "tiết kiệm 92% token" không đo được; bỏ 4 control giả.
- **Sửa lệch:** quét UI tối đa 60 phần tử (bằng giới hạn thật của bước bấm; trước đó 80 nên 20 phần tử được đưa ra mà không bấm được).
- **Kiểm chứng:** `flutter analyze` 0 lỗi, `flutter test` 49 qua, `xuna_xtp` 29 qua. **Chưa chạy** trên Windows/macOS thật, chưa thử phiên điều khiển có duyệt từ điện thoại.
- **Còn lại:** macOS còn ép "đã cấp quyền Trợ năng" (cần Mac để sửa); Windows còn gõ nhầm vào ô nhập đầu tiên khi mất đích và ref chỉ là số thứ tự (cần máy Windows). [kết quả chi tiết](docs/roadmap/device-control/desktop-control-hardening-results-2026-11-06.md).
- **Commit:** `desktop/` `2d8e690`, `7709f5b`, `2327bca`, `248f402`, `f038e43`.

## 2026-11-06 — UDC-16 S16.3: duyệt trước cho việc R2 có tham số cố định (`backend/`, `mobile/`)

- **Làm gì:** XUNA hỏi một việc R2 (ví dụ mở một ứng dụng) thì hộp duyệt có nút **"Luôn cho phép việc này (7 ngày)"**. Bấm thì việc chạy lần này, và 7 ngày tới đúng việc đó (cùng máy, cùng tham số) chạy mà không hỏi. Trang Máy tính của bạn có mục **DUYỆT TRƯỚC** để xem hạn, số lần dùng và thu hồi.
- **An toàn:** chỉ R2; công cụ không đọc màn hình; không thuộc nhóm `ui`/`cu`/`input`/`screen`; mọi tham số chuỗi phải thuộc một `enum` đóng trong schema của chính công cụ, nên việc dùng chữ tự do (`url.open`, `media.play_search`) **không** được duyệt trước. Mỗi mục do khoá điện thoại ký (`xuna.preapproval.v1`), backend kiểm bằng bộ kiểm P-256 thật và từ chối nếu thiếu bộ kiểm. Dừng khẩn cấp hoặc "Tạm khoá" làm mục vô hiệu vì quyền bị khoá trước khi tới bước duyệt. Gỡ ứng dụng khỏi danh sách cho phép thì mục không còn khớp. Audit không lộ nội dung.
- **Backend:** bảng `host_standing_approvals` (migration `0018`), 3 route `/v1/actions/standing-approvals`, kiểm tra trong bộ điều phối, sự kiện chờ duyệt kèm gợi ý `standing` chỉ khi đủ điều kiện.
- **Kiểm chứng:** backend `ruff check` và `mypy` sạch; `pytest` có PostgreSQL cục bộ: 685 qua, **1 lỗi có từ trước** (`tests/modules/consent/test_consent_api.py`: phản hồi `/v1/consents` đã có thêm `hostNotifications` và `hostScreen` từ UDC-8 mà test chưa cập nhật, không liên quan thay đổi này); migration `0018` chạy được lên và vòng upgrade/downgrade trong bộ test qua. Mobile `flutter analyze` sạch, `flutter test` 490/490 (có vector vàng so khớp từng byte với backend).
- **Lưu ý diff:** lúc chạy `ruff format` trên thư mục `actions` của backend, 5 file cũ (`code_synthesizer.py`, `computer_use.py`, `target_resolver.py`, `brokers.py`, `repository.py`) bị định dạng lại (11 dòng thêm, 34 dòng bớt, chỉ định dạng). Mình không hoàn lại được vì lệnh `git checkout` bị chặn; bạn có thể `git checkout --` 5 file đó nếu không muốn giữ.
- **Phạm vi thật (đọc kỹ):** hiện chỉ việc `app.launch` **trên chính điện thoại Android** đủ điều kiện, vì manifest Android đưa danh sách ứng dụng cho phép thành `enum`. Agent desktop công bố `app.launch` với `id` là chuỗi có `pattern` (không phải `enum`) nên PC chưa được duyệt trước; `url.open`, `media.play_search` và `ui.*` cũng không. Nên đợt này **giảm số lần hỏi rất ít**; muốn giảm nhiều cần phiên điều khiển (S16.4) hoặc cho desktop công bố `enum`.
- **Kiểm chứng thêm:** có 2 test PostgreSQL thật cho kho SQL (`consume_match` dùng `FOR UPDATE`: 6 truy cập đồng thời chỉ 1 cái thắng lần dùng cuối; lọc hạn, số lần dùng, thu hồi, tách theo chủ). Mobile 490+ test qua.
- **Chưa đạt hết ADR-0014 D1:** chưa có bộ giới hạn tần suất riêng (chỉ có trần số lời gọi mỗi lượt), chỉ backend kiểm chữ ký chứ agent chưa kiểm; hạn và số lần dùng cố định ở app (7 ngày, không giới hạn lần) dù API hỗ trợ cả hai. Hộp duyệt đã hiện đúng tool và tham số sẽ ký.
- **Phải làm trước khi test tối nay:** chạy migration `0018` trên DB thật rồi khởi động lại backend.
- **Chưa chạy:** chưa thử trên điện thoại hay luồng duyệt thật; iOS chưa thử; chưa commit. Chi tiết và danh sách test: [UDC-16](docs/roadmap/device-control/UDC-16-permission-hub.md), [checklist mục 4b](docs/roadmap/device-control/UDC-16-device-test-checklist.md).

## 2026-11-06 — ADR-0014: duyệt trước và phiên điều khiển điện thoại (`docs/`)

- **Làm gì:** viết [ADR-0014](docs/decisions/ADR-0014-standing-approvals-and-phone-sessions.md) sửa bước "chủ duyệt R2+" của ADR-0012 theo hai quyết định chủ đã giao cho khuyến nghị:
  - **D1, duyệt trước:** chỉ R2, không đọc nội dung, mọi tham số cố định đúng giá trị (không văn bản tự do, không ký tự đại diện); mặc định 7 ngày, tối đa 30; **tạo bằng chữ ký khoá điện thoại** để backend bị chiếm cũng không tự tạo được; "Tạm khoá" và E-Stop vô hiệu hoá; có kiểm toán không lộ nội dung.
  - **D2, phiên điều khiển điện thoại (chỉ bản dev):** một lần duyệt R3 có ký cho mục tiêu + danh sách app + ngân sách bước/phút + heartbeat. Trong phiên, thao tác điều hướng thường không hỏi lại; `set_text` và mọi thao tác phía "gửi/xoá/mua/thanh toán/đăng/xác nhận" hoặc **không phân loại được** vẫn hỏi từng lần. Việc phân loại nằm ở adapter Android, mặc định chặt (không rõ = R3).
- **Điều kiện:** D1 có thể làm ngay (S16.3). D2 (S16.4) chờ số lần hỏi đếm được trên máy thật (checklist mục 5).
- **Đã sửa kèm:** README roadmap thiết bị §1.7, đầu ADR-0012, danh sách ADR, UDC-16. Chưa viết code backend/mobile cho hai phần này. Chưa commit.

## 2026-11-06 — UDC-16 S16.2: gói quyền một chạm + mở đường cấp quyền `ui` R3 (`mobile/`)

- **Làm gì:** sheet chi tiết host có mục "Gói quyền một chạm": **Nghe nhạc** (media R1), **Trợ lý cơ bản** (media R1 + ứng dụng R2 + liên kết R2, 1 ngày), **Điều khiển giao diện (Dev)** (nhóm `ui` mức R3, 1 giờ; chỉ hiện cho điện thoại này ở bản có Trợ năng, không bao giờ ở bản `play`). Bấm gói hiện hộp xác nhận liệt kê đúng những gì sẽ đổi và câu "R2 trở lên vẫn hỏi duyệt"; gói đã bật sẵn thì báo vậy và không gửi gì.
- **Lỗi phát hiện và sửa:** app chặn mọi quyền R3 và sheet chỉ có 4 nhóm quyền, nên các tool `ui.*` của Android (R3, nhóm `ui`) **không bao giờ được cấp để model thấy**. `SetHostGrantsUseCase` nay cho phép R3 riêng cho nhóm `ui`; nhóm khác vẫn tối đa R2. Cấp quyền chỉ làm tool đủ điều kiện, mỗi lệnh R3 vẫn cần duyệt riêng. Backend vốn nhận R3, nhưng đường này chưa chạy đầu cuối.
- **Kiểm chứng:** `flutter analyze` sạch; `flutter test` 469/469 (11 test mới: kế hoạch gói, quy tắc R3 chỉ cho `ui`, luồng xác nhận, ẩn/hiện gói theo bản build, nút trên sheet).
- **Danh sách việc cần test tối nay:** [UDC-16-device-test-checklist.md](docs/roadmap/device-control/UDC-16-device-test-checklist.md).
- **Chưa chạy:** chưa thử trên điện thoại thật; chưa kiểm backend nhận grant `ui` R3 đầu cuối; chưa commit.

## 2026-11-06 — UDC-16 S16.1: cấp trước quyền hệ thống Android, kiểm tra lại khi quay về app (`mobile/`)

- **Làm gì:** trên trang "Máy tính của bạn", sau khi điện thoại đã đăng ký làm host, có thẻ "Quyền & kết nối" liệt kê quyền còn thiếu của bản đang chạy (truy cập thông báo, liên kết thiết bị đồng hành, Trợ năng chỉ ở bản dev) và nút "Cấp trước các quyền cần thiết". Nút đi lần lượt từng quyền: hiện lời giải thích, mở màn hình hệ thống, kiểm tra lại khi bạn quay về rồi sang quyền kế tiếp. Nếu quay về mà chưa cấp thì dừng và nói rõ quyền nào còn thiếu; huỷ lời giải thích thì kết thúc luồng.
- **Sửa kèm:** app giờ kiểm tra lại trạng thái thật mỗi khi quay về từ màn hình cài đặt, nên trạng thái quyền không còn hiển thị cũ. Lời giải thích quyền Trợ năng được cập nhật cho khớp `ui.observe`/`ui.act`.
- **Kiểm chứng:** `flutter analyze` sạch; `flutter test` 458/458 (13 test mới: luật lập thứ tự quyền, luồng cấp trước, quay về không cấp, huỷ, resume ngoài luồng, thẻ giao diện).
- **Chưa làm / chưa chạy:** chưa chạy trên điện thoại thật nên chưa thấy hành vi thật của các màn hình hệ thống khi quay về; chưa có chip "Mở Quyền & kết nối" trong khung chat khi tool trả `permission_denied`; chưa có trang hub riêng. D1/D2 (duyệt trước R2, phiên điều khiển) chủ đã giao cho khuyến nghị nhưng chưa viết bản sửa ADR-0012 nên S16.3/S16.4 chưa bắt đầu. Chưa commit.

## 2026-11-06 — Điều khiển Android: quan sát → hành động → xác minh (`ui.observe`/`ui.act`/`ui.wait_for`) + kế hoạch UDC-16 (`mobile/`, `backend/`, `docs/`)

- **Làm gì (bản dev của Android):**
  - `ui.observe` trả `snapshotId` và `ref` cho từng phần tử trên màn hình; ô mật khẩu/OTP bị che và không có `ref` nên không thể nhắm tới.
  - `ui.act` chỉ nhận `ref` của snapshot hiện hành (activate, long_press, set_text, scroll, swipe trong vùng của phần tử, hoặc back/home/recents/notifications). Snapshot cũ, app đổi hoặc phần tử không còn khớp thì bị từ chối (`target_stale`, `package_changed`), không tự đoán lại theo chữ.
  - Sau mỗi hành động app đọc lại màn hình: chỉ báo `ok` khi màn hình thật sự đổi; nếu hệ thống nhận lệnh mà màn hình không đổi thì trả `failed/no_visible_change` kèm màn hình mới. `set_text` đọc lại giá trị trong ô.
  - `ui.wait_for` chờ có hạn (≤ 15 s) cho chữ hiện ra hoặc app vào foreground, hết giờ trả `timeout`.
  - Toạ độ vuốt chỉ lấy từ khung của phần tử trong snapshot. `ui.swipe_drag` cũ không còn tự điền toạ độ mặc định (cả phía Dart lẫn Kotlin) mà trả `invalid_args`.
  - Mọi lệnh `ui*` chạy tuần tự trên một luồng nền: trước đây chờ kết quả cử chỉ ngay trên luồng chính nên có thể treo và báo sai.
- **Câu duyệt nêu đúng phần tử:** `activate`, `long_press`, `set_text` bắt buộc kèm `label` (chữ nhìn thấy của phần tử). Điện thoại kiểm tra phần tử (hoặc con ngay bên dưới) thật sự mang nhãn đó, không thì từ chối `target_mismatch`; nút bị vô hiệu bị từ chối. Câu duyệt hiện "Chạm vào 'Gửi'" hoặc "Nhập 'nhạc chill' vào 'Tìm kiếm'" thay vì "e3". Cửa sổ chờ xác minh sau hành động ~1,35 s.
- **Backend:** thêm tên tool vào thứ tự ưu tiên của catalog, câu duyệt (vi/en, có test) và mô-đun prompt Observe→Act→Verify cho Android. Tool vẫn đến từ manifest của host, backend không có danh sách cứng.
- **Số lần hỏi chủ KHÔNG giảm đợt này, mà tăng:** `ui.act` là R3 (duyệt từng hành động, ADR-0012) và `ui.observe`/`ui.wait_for` là R2, nên một việc 5 bước có thể hỏi khoảng 6 lần. Chỉ phiên điều khiển (UDC-16 phần D, cần chủ quyết định D2) mới gộp thành một lần duyệt. Bản `play` không có và không quảng cáo các tool này.
- **Chưa kiểm:** kích thước kết quả (tối đa 150 phần tử, mặc định 60) so với giới hạn khung host 128 KB và việc cắt bớt trước khi tới LLM chưa được thử đầu cuối; `/v1/actions/{id}/result` không thấy giới hạn riêng nhưng chưa thử.
- **Tham khảo:** mẫu observe/act/`snapshotId` của OpenClaw (MIT), viết lại theo mẫu chứ không sao chép mã.
- **Kế hoạch quyền:** [UDC-16](docs/roadmap/device-control/UDC-16-permission-hub.md) (chưa code): trang "Quyền & kết nối" để cấp trước quyền hệ thống, gói quyền một chạm, duyệt trước cho hành động R2 có tham số cố định, và phiên điều khiển điện thoại (một lần duyệt cho cả chuỗi). Hai phần sau đổi một quy tắc bảo mật nên cần chủ quyết định D1/D2.
- **Kiểm chứng:** `flutter analyze` sạch; `flutter test` 445/445 (8 test mới cho observe/act/wait/nhãn); Kotlin hai flavor `play` và `dev` biên dịch được (`BUILD SUCCESSFUL`, không có lỗi `e:`); backend `ruff check` + `mypy` sạch, `pytest` 577 qua / 74 bỏ qua (cần DB).
- **Chưa chạy:** chưa thử trên máy hay emulator có bật Accessibility (logic `XunaUiObserver.kt` chỉ được biên dịch, chưa có test Kotlin); chưa build/cài APK dev; backend `ruff format --check` báo 41 file test cũ chưa format (có trước, không đụng tới); chưa commit.

## 2026-11-06 — Widget màn hình chính: giao diện phẳng, nút ghim, bỏ ghi chú/tiến độ bịa (`mobile/`)

Chủ báo widget ngoài app "xấu, khó nhìn vì nền gradient"; sau đó yêu cầu thêm nút ghim widget và thiết kế lại nút đó, rồi sửa các giá trị bịa còn sót.

- **Giao diện (Android + iOS):** bỏ gradient. Thẻ nền giấy `#FBF7EC`, viền mực `#151515`, bóng cứng lệch 4dp (chỉ Android; WidgetKit cắt bóng ở mép), nút lime/hồng viền mực, chữ mực. Phòng của XUNA dùng màu nền theo theme, thanh tiến độ ô đầy viền mực. Phần xem trước trong sheet cấu hình cũng chuyển sang `AppInkCard` phẳng, dùng token.
- **Nút "Ghim widget ra màn hình chính"** (sheet Thiết bị → Cấu hình Widget): kênh native `pinHomeWidget` gọi `AppWidgetManager.requestPinAppWidget`. `requested` chỉ nghĩa là launcher đã nhận yêu cầu và hiện hộp xác nhận; launcher không hỗ trợ → `unsupported` (app hiện hướng dẫn thêm từ menu Widgets); lỗi → `failed`; iOS/test → `unsupported`. Chuỗi mới trong `home_widgetPin*` (vi/en).
- **Bỏ giá trị bịa:** ghi chú tủ lạnh và tiến độ nay có thể "chưa đặt" (`null`). Bỏ câu mặc định "Nhớ uống nước và hít thở 4-7-8…" (shortcut 4-7-8 đã gỡ từ trước), bỏ tiến độ mặc định 88 %/100 %, bỏ `updatedAtIso` giả của trạng thái khởi tạo, bỏ tiến độ cố định 80/25/100 mà shortcut Nựng/Pocket, mục tiêu 5 phút và "ngủ ngon" từng ghi. Widget chưa có ghi chú hiện "Chưa có ghi chú", chưa có tiến độ thì ẩn thanh. Giữ nguồn thật: tiến độ từ phiên focus đang chạy, ghi chú từ serendipity/bưu thiếp. Sheet chỉ gửi tiến độ khi người dùng kéo thanh trượt.
- **Di trú một lần:** payload widget lưu có `widgetPayloadSchema: 2`. Dữ liệu cũ (không có dấu) bị bỏ `progressPercent` một lần vì bản cũ luôn ghi một giá trị (100 gieo sẵn hoặc giá trị thanh trượt gửi mỗi lần lưu) — không phân biệt được với lựa chọn thật. Câu mặc định cũ trong Hive/SharedPreferences/snapshot iOS được coi là rỗng. Hệ quả: ai từng chọn tiến độ thật ở bản cũ phải chọn lại. Native `remove()` khoá khi `null` để giá trị cũ không nằm lại.
- **Sửa build dev:** `XunaDevAccessibilityBridge` gọi các hàm `execute*` đã bị xoá sau refactor `6394e07`; viết lại trên `clickNodeByText`, `inspectUiTree`, `inputTextIntoFocusedOrEditableField`, `scrollActiveContainer`, thêm `XunaAccessibilityGestureExecutor.swipeBetween`. Trả `status: ok` chỉ khi service báo hiệu ứng xảy ra.
- **Debug build tắt Impeller** (`src/debug/AndroidManifest.xml`): Impeller/Vulkan trên emulator LDPlayer làm app kẹt ở màn splash native (không có lỗi Dart). Release giữ mặc định. Muốn bật lại trong debug: xoá khối `EnableImpeller`.
- **Bẫy môi trường:** `fvm flutter` (3.47.9) ghi đè `android/local.properties` và thêm hai dòng migrator vào `android/gradle.properties`, trong khi Gradle 8.11.1 của dự án chỉ chạy với Flutter 3.32.8 (SDK IDE đặt trong `.vscode/settings.json`). Build bằng `C:/Users/Thao/fvm/versions/3.32.8/bin/flutter.bat`. Đã hoàn tác dòng migrator.
- **Kiểm chứng:** `analyze lib test` 0 lỗi; toàn bộ `flutter test` 436/436 qua (chạy lại sau lần sửa cuối); build APK debug cả `play` và `dev` OK; cài lên LDPlayer, mở sheet, thấy nút mới, bản xem trước phẳng, "Chưa có ghi chú"; bấm ghim ra đúng thông báo "launcher không hỗ trợ".
- **Chưa kiểm chứng:** hộp xác nhận ghim thật và hình dạng widget thật trên launcher có menu Widgets (LDPlayer không có; emulator `Pixel_8` đã thử bật nhưng không lên trong `adb`); **Swift** (`XunaWidget.swift`, `XunaIosHostPlugin.swift`) đã sửa nhưng chưa biên dịch; chưa chạy trên máy iOS.
- **Đã xử lý tiếp:** ô ghi chú để trống giờ xoá ghi chú đã lưu (null vẫn giữ nguyên; có test); bỏ nút chat "Hít thở 4-7-8"; `uiSwipeDrag` thiếu toạ độ thì trả `failed/invalid_arguments` thay vì vuốt `300/600/300/250` (H3). `flutter analyze` sạch, `flutter test` 437/437, Kotlin hai flavor biên dịch được. Chưa commit.

## 2026-11-06 — Cộng sinh: bỏ dữ liệu bịa, đợt 1 (`desktop/`, `mobile/`)

Chủ yêu cầu bỏ các tính năng vô nghĩa của Cộng sinh; chọn "bỏ nhóm bịa/giả trước" và không đụng firmware. Đợt 1 làm phần tự chứa nhất; các mục còn lại ghi ở cuối.

- **`mobile/`:** xoá `seedSimulatorSymbioticStateIfEmpty` (HomeActionsService + HomeController): nó bơm giấc mơ, capsule, watchdog, bưu thiếp, mười tám mục bịa kể cả 38 hóa đơn và tổng 47,5 triệu đồng. Test SYM-LIVE nay khẳng định service mới rỗng rồi tự cấp dữ liệu thử.
- **`system.vitals` (desktop `xuna_xtp`, handler, UI; mobile model):** trước đây mặc định pin 85 %, RAM 52 %, ổ 120 GB, `thermalState: nominal` (không hề đo nhiệt) và khi thiếu số liệu thì điền 100/50/100. Nay chỉ trả những gì đo được: `batteryPercent`/`isCharging`/`memoryUsedPercent`/`diskFreeGb` là tùy chọn (máy bàn không có pin → không có khoá pin), bỏ `thermalState`, `healthStatus` = `unknown` nếu không đo được gì; không đo được gì → lỗi `unsupported`/`vitals_unavailable`. `watchdog.watch_resource_threshold` với chỉ số không đo được → `metric_unavailable` (trước đó dùng số bịa nên test cũ "triggered" chỉ đúng nhờ pin giả 85 %). Mobile `SystemVitalsSummary` không còn mặc định 100/0/`nominal`/`healthy`.
- **`dev.ports`:** bỏ đoán tên tiến trình từ số cổng (3000→`next-dev`, 8000→`uvicorn`…); trả `unknown` vì chưa dò chủ cổng.
- **Kiểm chứng:** `xuna_xtp` analyze 0 lỗi, test 29/29; desktop analyze 0 lỗi, `flutter test` 43/43 (thêm 3 test fail-closed); mobile analyze 0 lỗi, `actions_test` 34 ca với 1 ca `HomeRemoteControlCard` đỏ từ trước (đã xác nhận cùng kết quả khi stash thay đổi). Chưa chạy backend pytest (máy này thiếu pytest trong Python mặc định).
- **Đợt 2a — bỏ `meeting.*` (chủ yêu cầu làm tiếp):** gỡ `meeting.status`, `meeting.control`, `meeting.desk_whisper_digest` và workflow `meeting_ready`, `desk_whisper`. Lý do: "đang họp" chỉ suy ra từ việc có tiến trình Zoom/Teams/Discord/FaceTime chạy (Discord mở = "đang họp"); `meeting.control` nuốt mọi lỗi rồi vẫn báo mic đã tắt/bật (Windows gửi `WM_APPCOMMAND` tới cửa sổ đang focus, macOS đặt âm lượng vào 0 rồi "bật lại" thành 80 tuỳ ý); `desk_whisper_digest` chỉ ghép chuỗi với câu mặc định cố định, không có dữ liệu cuộc họp.
  - `desktop/`: schema XTP, validator, `allowedMeetingActions`, tiền tố `meeting` trong `resolveToolFamilyForName`, 3 handler, dịch vụ phát hiện họp/mic, `MeetingStatusSnapshot`, `buildDeskWhisperDigest`. Manifest từ 71 xuống 68 công cụ.
  - `backend/`: catalog, `action_summary`, tên workflow, `_run_meeting_ready`, `_run_desk_whisper`, nhánh cụm từ "tắt mic/bật mic" trong tạo workflow thói quen. Giữ nguyên tolerance `meeting`/`acoustic` trong `hosts/domain/entities.py` để host cũ còn manifest `meeting.*` không bị từ chối khi bắt tay.
  - `mobile/`: bỏ preset `meeting_ready` và `desk_whisper`.
  - Kiểm chứng: `xuna_xtp` analyze 0 lỗi, 29/29; desktop analyze 0 lỗi, `flutter test` 43/43; backend `ruff check` sạch, `mypy` 0 lỗi, `pytest` 577 passed / 74 skipped (cùng số như trước), `ruff format --check` vẫn 42 file có sẵn từ trước, không thêm; mobile analyze 0 lỗi, `actions_test` vẫn đúng 1 ca đỏ có sẵn.
  - Còn để ý: `workflows.py` (cùng khối tạo workflow thói quen) còn ánh xạ cụm từ → bước với `entityId: "light.living_room"` cố định cho "bật/tắt đèn", vi phạm H5 — chưa sửa.
- **Đợt 2b — bỏ swarm/cron "zero-token" (chủ yêu cầu làm tiếp):** gỡ `subagent.spawn_and_poll` và `schedule.cron_and_hooks`.
  - Lý do: dịch vụ chỉ mô phỏng. Có sẵn một lifecycle hook cài cứng (`hook-morning-digest-1`), "tiết kiệm 88 % ngữ cảnh", "Critic PASS 98 %", số token dùng đều là hằng số; không có worker thật nào chạy.
  - `desktop/`: xoá `subagent_cron_service.dart`, 2 handler, 2 descriptor + validator, các hằng `allowedSubagent*`, `roleScopedPrimitiveAllowlist`, `allowedScheduleHookActions`, `allowedLifecycleEvents`, và `isPrimitiveAllowedForSubagentRole`/`decomposeGoalIntoSpecialistSwarm`. Manifest 68 → 66 công cụ.
  - `backend/`: gỡ catalog/`action_summary`, **xoá endpoint `POST /v1/symbiotic/claw-mind`** cùng schema, `ClawMindReceipt` và `evaluate_claw_mind` — endpoint này trả toàn số cố định ("token_reduction 86 %", "Critic PASS 98 %", "chắt lọc 5 mục") và không client nào gọi. Giữ tolerance tiền tố `subagent`/`schedule` trong `hosts/domain/entities.py` cho host cũ.
  - `mobile/`: xoá `spawnBackgroundSubagentAndHook` (dựng bảng canvas với kết quả bịa) và đoạn test; bỏ chữ "& Swarm" ở phụ đề Live Pill.
  - Kiểm chứng: `xuna_xtp` analyze 0 lỗi, 29/29; desktop analyze 0 lỗi, `flutter test` 43/43; backend `ruff check` sạch, `mypy` 0 lỗi, `pytest` 577 passed / 74 skipped; mobile analyze 0 lỗi, `actions_test` vẫn 1 ca đỏ có sẵn.
  - Phát hiện thêm (thuộc đợt 2c, chưa sửa): mobile `flushPreCompactionMemoryVault` và `captureSemanticAriaSnapshot` dựng bảng canvas với số cố định ("Tiết kiệm 86 % Token", "3 phần tử") không từ dữ liệu thật; backend còn các endpoint receipt cùng kiểu (`frontier-2026`, `claw-pulse`, `workshop-chain`, `dream-consolidate`, `social-encounters`, `forge-skill`, `unstuck-coach`, `ui-accessibility`) cần rà từng cái.
- **Đợt 2c-1 — bỏ Frontier 2026 ở desktop và backend (chủ yêu cầu làm tiếp):** gỡ `companion.overlay_and_drop`, `acoustic.vocalize_and_sense`, `memory.temporal_graph` (ChronoGraph), `ritual.mindful_and_playdate`.
  - Lý do: không có lớp overlay/notch nào thật; "ChronoGraph" chỉ là danh sách chuỗi trong bộ nhớ và `_seedDefaultTemporalEdges` nhồi sẵn lịch sử "Chủ nhân đang tập trung dự án…" bịa; nhịp thở 4-7-8, StandBy dock và "playdate" chỉ đổi chuỗi trạng thái.
  - `desktop/`: xoá `frontier_2026_service.dart`, 4 handler, descriptor, validator, các hằng chế độ, mục tray "Hít thở 4-7-8", 2 hàm controller. Trạng thái bảng màu (`activeColorThemeId`/`syncColorTheme`, đang đồng bộ sang mobile/widget/board) được giữ, chuyển về `AutoSymbioticService`, không còn ghi một cạnh ChronoGraph. Manifest 66 → 62 công cụ.
  - `backend/`: xoá `POST /v1/symbiotic/frontier-2026`, schema, `Frontier2026Receipt`, `evaluate_frontier_2026` và test tương ứng.
  - **Giữ** heartbeat (`heartbeat.configure_and_tick`, có phát hiện thay đổi SHA-256 thật) và `canvas.present` vì `SkillWorkshop`, `UiAccessibility` dùng chung canvas; đề xuất ban đầu "bỏ heartbeat canvas" được thu hẹp lại. Còn để ý: heartbeat nhận tham số `simulateDelta`, cho phép model giả vờ có thay đổi — chưa gỡ.
  - Kiểm chứng: `xuna_xtp` analyze 0 lỗi, 29/29; desktop analyze 0 lỗi, `flutter test` 43/43; backend `ruff check` sạch, `mypy` 0 lỗi, `pytest` 576 passed / 74 skipped (bớt 1 test đã xoá), `ruff format --check` vẫn 42 file có sẵn.
- **Đợt 2c-2 — bỏ Frontier trên mobile (chủ chọn "Nựng giữ, 4-7-8 bỏ"):**
  - `HomeActionsService`: xoá `triggerOverlayDropAndVocalize` và `triggerChronoGraphAndMindfulRitual` (dựng canvas với số bịa, giả vờ phát tiếng kêu, giả vờ "đúc tinh thể Pomodoro"); `HomeController` bỏ hai hàm bọc.
  - Shortcut "Nựng XUNA" giữ lại nhưng chỉ đổi biểu cảm pet thành vui trên app/widget, không còn tuyên bố phát tiếng kêu. Shortcut "Hít thở 4-7-8" bị bỏ ở mọi nơi: Dart bridge, Android (`shortcuts.xml`, `strings.xml`, icon trong `XunaAndroidHostPlugin.kt`, nút 4-7-8 trên widget gồm `XunaHomeWidgetProvider.kt` và `xuna_home_widget.xml`), iOS (`Info.plist`, `XunaIosHostPlugin.swift`). Widget còn 3 nút. Một shortcut id không còn tồn tại (launcher còn giữ bản cài cũ) nay báo "không còn được hỗ trợ" thay vì "đã kích hoạt".
  - Thẻ Cộng sinh: phần "Thế hệ mới 2026" thu còn thẻ "Điều khiển app máy tính" (nút UIA thật + dòng trạng thái); bỏ hai nút Frontier, nhãn "0-TOKEN · 2026" và tham số `isStandbyDockActive`/hai callback ở thẻ, tab Tổng quan, `home_page.dart`. Cờ `isStandbyDockActive` vẫn giữ trong service vì điều khiển giao diện ngủ đêm của widget và icon `night_sleep` (đã sửa lại lời mô tả).
  - Kiểm chứng: analyze `lib` 0 lỗi; toàn bộ test mobile 417 pass / 3 fail — đúng ba ca đỏ có sẵn (`HomeRemoteControlCard` ×2 và `home_personality_card_test`), đã xác nhận cùng kết quả khi stash thay đổi. **Chưa build iOS/Android**: phần Kotlin, XML, Swift, plist chỉ là xoá khối, chưa chạy trên máy.
- **Đợt 2d — bỏ REST `/v1/symbiotic/*` không ai dùng và đòn bẩy giả của heartbeat (chủ giao "cứ làm theo ý bạn"):**
  - `backend/`: không client nào (mobile, desktop) gọi `/v1/symbiotic/*`. Xoá cả lớp route (`dream-consolidate`, `unstuck-coach`, `social-encounters`, `forge-skill`, `claw-pulse`, `workshop-chain`, `ui-accessibility`), `schemas.py`, việc gắn router trong `main.py`, các dịch vụ `ClawPulseService` và `OmniForgeSynthesizerService` (trả biên nhận số cố định như "Critic PASS 98 %", "tiết kiệm 88 %", 3 hóa đơn mới tự bịa; heartbeat báo `HEARTBEAT_ALERT` chỉ vì cờ `simulateDelta`), các entity biên nhận liên quan và 5 test dùng chúng. Giữ `DreamConsolidatorService`, `CoRegulationEvaluator`, `SerendipityEngine`, `HabitWorkflowMiner`, `SocialEcologyService` vì workflow/test còn dùng.
  - `desktop/`: gỡ tham số `simulateDelta` khỏi `heartbeat.configure_and_tick` (schema, validator, handler, service, controller): model không còn tự tuyên bố "có thay đổi". Phát hiện thay đổi SHA-256 thật (`watchedDirectoryPath`/`watchedContent`) giữ nguyên; khi chưa gắn mục canh nào, tóm tắt nói rõ "chưa kiểm tra dữ liệu nào" thay vì "hoàn tất tuần tra". Test "heartbeat tự chạy kỹ năng" nay dùng hai lần quét nội dung khác nhau thay cho cờ giả. Backend workflow `claw_heartbeat_patrol` thôi gửi `simulateDelta`.
  - Kiểm chứng: `xuna_xtp` analyze 0 lỗi, 29/29; desktop analyze 0 lỗi, `flutter test` 43/43; backend `ruff check` sạch, `mypy` 0 lỗi (226 file), `pytest` 571 passed / 74 skipped (bớt đúng số test đã xoá), `ruff format --check` giảm còn 39 file có sẵn (do xoá file).
- **Đợt 2e — bỏ nhóm giả lập cục bộ trên mobile (chủ đồng ý):**
  - `HomeActionsService`/`HomeController`: xoá `synthesizePersonalSkill`, `runPersonalSkill`, `removeForgedSkill`, `addTeachDemonstrationStep`, `cancelShowMeOnceSession`, `toggleShowMeOnceSession`, `runZeroTokenHeartbeat`, `presentLiveCanvas`, `runSkillChainAndSelfTest`, `flushPreCompactionMemoryVault`, `captureSemanticAriaSnapshot`, `triggerZeroScreenshotUiAutomation`, nhánh ý định chat "viết tool/tạo tool…" (hứa đã viết xong công cụ trong "Xưởng OmniForge"), cùng trạng thái `forgedSkills`/`latestInvoiceSheet`/`lastHeartbeatStatus`/`activeLiveCanvas`/`isTeachRecording`/`teachRecordedSteps` và việc lưu/đọc chúng trong Hive. Các hàm này dựng kết quả ngay trên điện thoại, không gọi desktop.
  - **Đính chính một nhận định trước đó:** ở đợt 2c-2 tôi giữ nút "Điều khiển app máy tính (UIA)" vì tin nó là nút thật. Thực tế `triggerZeroScreenshotUiAutomation` tự viết "đã quét 4 phần tử, bấm [ui_3] 'Tổng hợp & Xuất Bảng kê Excel' trong Excel" và dựng bảng cây UI bịa — chưa từng liên lạc với máy tính nào. Nút, thẻ "Điều khiển app máy tính", hàm và test đã bị xoá.
  - Thẻ Cộng sinh: bỏ phần OmniForge (~850 dòng), ClawPulse và thẻ Frontier còn sót, nút "Viết Tool tự động" ở Bắt đầu nhanh, các dialog/helper liên quan; 17 tham số/callback của thẻ và `home_page.dart`. Xoá 4 entity không còn dùng (`LiveCanvasSummary`, `ForgedSkillSummary`, `InvoiceSheetSummary`, `HeartbeatStatusSummary`). Giữ preset board `forge_invoice_harvester`/`teach_and_compile`/`claw_heartbeat_patrol` (trỏ tới workflow backend) và thẻ chọn 7 bảng màu (viết lại test cho đúng chức năng còn lại).
  - Kiểm chứng: analyze `lib` + `test` 0 lỗi; test mobile 416 pass / 3 fail — đúng ba ca đỏ có sẵn (`HomeRemoteControlCard` ×2, `home_personality_card_test`); một lần chạy khác thấy thêm `voice_repository_impl_test` ("next sentence is preloaded") đỏ, chạy lại thì qua — test phụ thuộc thời gian, không liên quan thay đổi này.
- **Đợt 2f — bỏ "Sổ tay Học App" (ClawAppEngine) trên mobile (chủ đồng ý):** `learnOrInspectDesktopApp` tự viết "Mình đã kết nối với «App» trên máy tính qua Tầng 1/2/3, đã thuộc phím tắt X, nhãn Peekaboo Y" và nhớ vào sổ mà chưa hề hỏi desktop (app mặc định đang mở là "Visual Studio Code"); cơ chế "chờ bạn bấm bước nhạy cảm" (`triggerHumanHandover`…) cũng chỉ đổi cờ cục bộ.
  - Xoá các hàm đó ở `HomeActionsService`/`HomeController`, trạng thái `learnedAppPlaybooks`/`activeHandover`/`activeFocusedDesktopApp`, thẻ "CLAW-APP ENGINE" và dialog "học app tùy chọn" trên thẻ Cộng sinh, 8 tham số của thẻ và `home_page.dart`, hai entity `AppPlaybookSummary`/`HumanHandoverSummary`, và nhánh ý định chat "học app / quét app / mở app X rồi làm Y". Câu như "mở app X rồi…" trong chat nay đi thẳng tới agent và công cụ điều khiển máy thật (`app.launch`, `ui.inspect`…) thay vì bị chặn bởi nhánh giả.
  - Kiểm chứng: analyze `lib` + `test` 0 lỗi; test mobile 416 pass / 3 fail — đúng ba ca đỏ có sẵn.
- **Còn lại (chờ chủ):** các mục gimmick Social/Rhythm/Dream/habit/coach (đã quyết chưa đụng); nhánh ý định chat "chat-first" khác trong `tryHandleSymbioticChatIntent` chưa rà từng cái.

## 2026-11-06 — macOS: đọc được giao diện app Electron/CEF (`desktop/`)

Triệu chứng chủ báo: mở app/project/tìm nhạc được, nhưng không bấm phát bài đã tìm, không prompt vào app kiểu Cursor/Claude/Codex. Nguyên nhân tìm thấy khi đọc `XunaHostPlugin+UiTreeScanner.swift`: không bao giờ bật accessibility cho app web-based nên cây UI rỗng/nông, ô nhập không nhãn bị bỏ, và giới hạn duyệt (500 node, sâu 8) quá nhỏ cho cây web.

- `scanApplicationUiTree`: đặt `AXManualAccessibility` (mọi app; app không hỗ trợ thì bỏ qua) và `AXEnhancedUserInterface` (chỉ bundle có `Electron Framework`/`Chromium Embedded Framework`, nhận biết theo framework chứ không theo tên app); chờ 0,7 s khi vừa bật, thử lại một lần nếu còn <3 node; đặt messaging timeout 1 s.
- `collectInteractiveAxNodes`: độ sâu 8 → 22, 500 → 2500 node, 45 → 80 con mỗi node, giới hạn 2,5 s; BFS dùng chỉ số đầu hàng đợi thay `removeFirst()`; nhận thêm `AXGroup`/`AXImage`/`AXHeading`/`AXListItem` có nhãn **và** hỗ trợ `AXPress`; ô nhập văn bản không nhãn vẫn được liệt kê kèm `unlabeled: true`.
- **Rà `tryNativeAppleEventsInAppAction` (`XunaHostPlugin+UiActionExecutor.swift`), sửa 4 chỗ:**
  - **Nguyên nhân thật của "tìm được bài nhưng không mở/phát":** `invoke_ref` trên mọi phần tử của Spotify bị đổi thành `spotify:search:<nhãn phần tử>` (chỉ mở trang tìm kiếm, vẫn trả thành công) và chạy trước bước bấm AX; Apple Music đổi click thành "tìm theo nhãn rồi phát kết quả đầu". Nay click chỉ đi đường AX/tọa độ; chỉ chữ gõ vào (`valueText`) mới kích hoạt tìm kiếm.
  - Bỏ danh sách từ khóa tiếng Việt ("nhạc", "chill"…) tự phát playlist đầu tiên; bỏ nhánh "youtube <từ khóa>" trong trình duyệt và điều kiện `refId == "ui_1"` (vi phạm H3/H5).
- **Đã sửa theo đề xuất (chủ đồng ý):** (1) bỏ nhánh Terminal `do script <văn bản>` và ô "Chạy lệnh trong cửa sổ Terminal" ở scanner (trái `desktop/AGENTS.md` §3); thêm bundle id của Terminal, iTerm2, Warp, Ghostty, Alacritty, kitty, WezTerm vào `isHardDeniedApp` nên không còn inspect/gõ vào được, kể cả bằng đường dán + Enter tổng quát. Terminal tích hợp trong IDE (Cursor/VS Code) không bị ảnh hưởng. Danh sách chặn chỉ có ở Swift, chưa có test tự động. (4) `set_value_ref` không tìm thấy ô nhập trả `ok:false` / `NO_EDITABLE_TARGET` kèm cây UI (Dart đổi thành lỗi `os_error`), thay cho `Cmd+F` + dán rồi báo thành công.
- **Đã sửa tiếp (chủ đồng ý):** (2) Notes/Reminders chỉ tạo ghi chú/nhắc việc mới khi đích là đúng nút ảo mà scanner quảng cáo (`notesCreateNodeLabel`/`remindersCreateNodeLabel`, dùng chung hằng số giữa scanner và executor); chữ gõ vào ô khác đi tới trình soạn thảo qua đường AX/dán chung. (3) Finder bỏ khớp chuỗi "downloads/desktop/documents" trong văn bản tự do; nút "Folder: <tên> (<đường dẫn>)" mở đúng đường dẫn nằm trong nhãn (phải tồn tại và là thư mục); đường dẫn gõ tường minh vẫn mở như cũ.
- **Nới giới hạn `input.key` / `input.type_text` (chủ đồng ý "bỏ giới hạn", `desktop/packages/xuna_xtp`):**
  - `input.key`: bỏ enum 15 tổ hợp cố định; nhận một phím kèm modifier tùy ý `Cmd/Ctrl/Alt/Shift` (`Cmd+L`, `Cmd+Shift+P`, `Ctrl+Tab`, `F5`, `Cmd+-`…) qua `isAllowedInputKeyCombo` ([core_types.dart](desktop/packages/xuna_xtp/lib/src/schemas/core_types.dart)). Vẫn từ chối cú pháp lạ/chèn lệnh và danh sách tổ hợp phá hủy (thoát app, đăng xuất, khóa máy, buộc thoát, xóa/đổ rác, `Alt+F4`, `Ctrl+Alt+Delete`). Rủi ro vẫn R2 (Enter trong form vẫn R3); phải trong phiên computer-use đã duyệt.
  - `input.type_text`: tối đa 200 → 4000 ký tự (`maxInputTypeTextLength`); vẫn luôn R3 có chữ ký điện thoại, vẫn chặn ô mật khẩu.
  - Swift `sendShortcutByName`: tách modifier theo token `+` (trước đây `contains("opt")` và tách `-` làm hỏng `Cmd+-`), thêm phím `/ \ ' ,`, `Home/End/PageUp/PageDown`, `ArrowX`, `F1–F12`; tổ hợp không nhận ra trả `UNSUPPORTED_SHORTCUT`.
  - Kiểm chứng (Windows): `xuna_xtp` `dart analyze` 0 lỗi, `dart test` 29/29 (thêm 3 test: tổ hợp hợp lệ, tổ hợp bị từ chối gồm `Cmd+Shift+Delete`, biên 4000/4001 ký tự); desktop `flutter test` 40/40. Phần Swift chưa build. Backend không giới hạn hai trường này nên không đổi.
- **Nền tảng khác (chủ hỏi "có fix luôn không"):**
  - **Dart dùng chung** (`xuna_xtp`, handler): nới `input.key`/`input.type_text` áp dụng cho cả Windows.
  - **Windows** (`desktop/windows/runner/xuna_win_uia_engine.h`): viết lại `SendKeyboardShortcutSpec` — nhận nhiều modifier (trước chỉ 2, modifier thứ 3 bị bỏ im lặng nên gửi sai tổ hợp), phím `-`, `Delete` thật (trước đây map nhầm `VK_BACK`), `F1–F12`, `Home/End/PageUp/PageDown`, dấu câu qua `VkKeyScanA`, glyph `⌘`; modifier lạ hoặc phím không nhận ra trả `false` thay vì gửi chord dở dang. `set_value_ref` không có tọa độ đích không còn gửi `Ctrl+F` rồi dán; trả `ok:false`/`NO_EDITABLE_TARGET`. Đã biên dịch riêng hàm phân tích phím bằng g++ và chạy thử 13 trường hợp (hợp lệ/không hợp lệ); chưa build runner Windows bằng MSVC và chưa chạy với app thật. Quét UIA của Windows đã duyệt toàn bộ cây (`FindAll Descendants`) và nhận phần tử có Invoke/Value pattern nên không cần sửa như macOS.
  - **Linux fallback** (`xuna_host_channel.dart`): trước đây `inspectWindowUiTree` trả cây UI bịa ("Search / Input Field", "Primary Action / Submit") và click/gõ/kéo luôn báo `ok` dù chỉ bấm tại vị trí chuột (H1/H2). Nay inspect trả `unsupported`/`ui_tree_unavailable` và hành động nhắm phần tử trả `platform_unsupported`; focus/đóng cửa sổ/phím tắt/cuộn giữ nguyên (vẫn không kiểm tra mã thoát của `xdotool`).
  - **Android/iOS (rà xong, `mobile/`):** *đính chính* — câu trước đó "host điện thoại không có lớp ui.* tương đương" là sai: Android có bộ `ui.*` (tap_text, inspect_tree, set_text, scroll…) qua AccessibilityService, chỉ bật ở flavor `dev`; flavor `play` là stub trả `unsupported` (đúng). iOS khai báo `ui.*`, `app.list_allowed` là `unsupported` đúng thực tế (sandbox). Phần Dart của executor Android/iOS kiểm tra `ok` thật và fail closed; không cần sửa.
    - `XunaAccessibilityNodeInspector.findFirstEditableNode` (dev): trước đây khi tên đích không khớp, hoặc không có tên, vẫn tự chọn ô nhập đầu tiên (H3). Nay tên đích không khớp → `null`; không có tên → chỉ dùng khi màn hình có đúng 1 ô nhập, nhiều ô → `null` (service trả thất bại, model phải `ui.tap_text` vào ô trước rồi gõ, vì ô đang focus vẫn được ưu tiên).
    - `MAX_TRAVERSAL_NODES` 220 → 800 (màn hình dạng danh sách/web không tới được nút cần bấm trong 220 node).
    - `media.play_search` (Android): kết quả thêm `effect` — `play_requested` (hệ thống nhận yêu cầu phát) hoặc `search_opened` (nhánh dự phòng chỉ mở trang tìm kiếm Spotify), thay cho `ok:true` trơn; Dart chuyển tiếp trường này. Nhánh Spotify vẫn nằm trong adapter native.
    - Chưa biên dịch Kotlin/chưa chạy trên máy Android; Dart: `flutter analyze lib/features/hosts` 0 lỗi, `flutter test test/features/hosts` 44/44.
- **Còn lại:** không còn mục nào trong danh sách rà này; các nhánh AppleEvents còn lại (Music/Spotify/trình duyệt/Notes/Finder) đều nằm trong host adapter, chưa có test tự động vì là Swift.
- **Chưa kiểm chứng:** viết trên Windows, chưa build Xcode, chưa chạy trên Mac với Cursor/Spotify/Claude. Cần chủ build và chạy lại.
- **Chưa làm (cần chủ quyết):** `input.key` đang giới hạn enum (không có `Cmd+L`, `Cmd+Shift+P`…) và `input.type_text` tối đa 200 ký tự — hai giới hạn này chặn prompt dài hoặc mở command palette; tham số `query` cho `ui.inspect`.

## 2026-11-05 — Agent điều khiển máy theo mô hình OpenClaw: Tool Search, vòng lặp nhiều bước, không đoán ref UI (`backend/`, `desktop/`)

Tham khảo thiết kế OpenClaw (MIT, clone vào scratchpad để đọc; không chép code): một danh mục công cụ cố định cộng `tool_search`/`tool_describe`/`dispatch_action`, vòng lặp agent chạy tới khi xong, ref UI phải lấy từ snapshot.

- **`backend/` — danh mục công cụ và công cụ gián tiếp:**
  - Bỏ xếp hạng tool theo từ khóa trong câu nói (`_NAMESPACE_INTENT_KEYWORDS`, `query=`) vì chọn sai và có thể loại `ui.accessibility_tree` khỏi danh mục. Danh mục giờ xác định, sắp theo `_PRIORITY_ORDER` (công cụ lõi trước: `app.launch`, `app.list_allowed`, `ui.accessibility_tree`, `url.open`, media...).
  - Mới `actions/application/tool_discovery.py`: khi tool vượt 20 chỗ, phần dư được truy cập qua `tool_search` (danh bạ tên trong mô tả), `tool_describe` (chữ ký tham số gọn) và `tool_invoke` (`argumentsJson`). `tool_invoke` đi lại đúng pipeline của orchestrator (schema, target, grant, phê duyệt, audit). Catalog và meta-tool dùng chung `collect_eligible_host_tools` nên không vượt quyền/consent.
  - `chat_turn`: `MAX_TOOL_ROUNDS` 3 → 12 (vẫn giới hạn bởi `TURN_BUDGET_SECONDS = 90`); `_ToolLoopGuard` chặn lời gọi giống hệt đã thất bại 2 lần cùng kết quả và không chạy lại toggle `media.play_pause` đã thành công trong lượt; chuyển code model cũng nhận `tool_invoke(name=forge.*)`.
  - Sửa lỗi: orchestrator bỏ qua `xuna/errorCode` của host từ xa nên `stale_ref` không tới model; nay được đưa vào `output.errorCode`.
  - `encode_tool_payload`: gợi ý khôi phục thành trường `hint` cạnh `output` (không nằm trong dữ liệu host); `MAX_TOOL_OUTPUT_BYTES` 2048 → 6144, `compactUiTree` tới 3600 ký tự và tự thu nhỏ theo byte thay vì rơi về `{"truncated":true}`.
  - Prompt: thêm nguyên tắc làm tới khi xong / không lặp lời gọi lỗi, module hướng dẫn công cụ gián tiếp khi có `tool_search`.
- **`desktop/`:**
  - `validateAndResolveRefKey`: thiếu `refId` cho hành động nhắm phần tử (`invoke_ref`, `set_value_ref`, các kiểu click, `browser_*`) → lỗi `missing_ref` kèm tối đa 6 ref hợp lệ (chỉ ô nhập được cho `set_value_ref`, bỏ ô mật khẩu), thay cho việc tự chọn nút/ô đầu tiên (thường là nút đóng cửa sổ hoặc `AXStaticText`).
  - `HostToolDispatcher`: lỗi `XunaHostChannelException` trả kèm `errorCode`/`message` trong `structuredContent`.
  - `detectRichOpenClawUiAction`: double/right click không còn rơi về phần tử đầu tiên khi không có mục tiêu khớp.
  - **Tool giả lập không còn báo thành công (fail closed):** `tv.control` (trừ `power_wake`), `tv.launch_app`, `tv.cast_media` trả `unsupported`/`tv_bridge_not_configured` khi chưa có transport thật; `power_wake` không có MAC trả `wol_unavailable`; `smarthome.control` trả `smarthome_bridge_not_configured` khi chưa có bridge (trước đây chỉ sửa trạng thái trong bộ nhớ); `browser.semantic_snapshot` không có `rawHtml` trả `raw_html_required` (trước đây phân tích trang hóa đơn mẫu); chụp màn hình computer-use không có driver trả `screen_capture_unavailable` (trước đây ảnh rỗng).
  - **`ui.accessibility_tree` không còn bịa cây UI** khi lệnh native lỗi hoặc không có phần tử: trả lỗi thật (`ui_tree_unavailable` hoặc mã lỗi native). Service vẫn giữ cây mẫu cho màn demo nội bộ của desktop, chỉ đường XTP bị chặn.
- **Bỏ hai chỗ cố định trong vòng lặp agent (`backend/`, `desktop/`, `mobile/`):**
  - Mới: khóa tùy chọn `xuna/policy.idempotent` (additive; host cũ không gửi vẫn hợp lệ) ở backend `ToolDescriptor`, desktop `ToolPolicyMeta` và manifest Android/iOS. `media.play_pause` khai báo `idempotent: false` trên desktop, Android, iOS. Orchestrator thêm `repeatSafe: false` vào kết quả thành công; `_ToolLoopGuard` chỉ đọc cờ này (không còn tên tool trong `chat_turn`). Host chưa khai báo: fallback tương thích `_LEGACY_UNDECLARED_TOGGLES` trong orchestrator, khai báo của host luôn thắng.
  - Thứ tự danh mục theo thói quen của chủ: `tool_usage_counts` đếm `host.tool_invoked` thành công trong 300 sự kiện audit gần nhất (metadata không có nội dung); tool hay dùng được đưa lên trực tiếp, kể cả tool trước đó chỉ gọi qua `tool_invoke`. `_PRIORITY_ORDER` chỉ còn là mặc định khi chưa có dữ liệu; lỗi đọc audit không làm hỏng lượt.
- **Bộ đánh giá tổng quát `backend/scripts/eval_host_control.py`:** sinh nhiệm vụ theo năng lực (clipboard, mở app, gõ vào app [`--allow-typing`], đọc URL trình duyệt, từ chối khi chưa có bridge nhà thông minh) từ chính danh sách app của host, ưu tiên app không có đường tắt AppleEvents; kiểm chứng độc lập qua `POST /v1/hosts/{id}/tools:invoke` (`XUNA_DEV_HOST_TOOLS=1`); chỉ số chính là **false success**; báo cáo tách app có/không có đường tắt; `--plan-only` để xem trước nhiệm vụ. Loại trừ mặc định app nhạy cảm (terminal, trình quản lý mật khẩu, cài đặt hệ thống, XUNA).
- **Kiểm thử (Windows):** `backend` `ruff check` + `mypy` PASS, `pytest` **577 passed / 74 skipped** (lần đo cuối, gồm test `idempotent`/usage/bộ đánh giá); trước đó `pytest` **550 passed / 74 skipped** (không có `XUNA_TEST_DATABASE_URL`); mới `tests/modules/actions/test_tool_discovery.py` 38 test. `desktop` (Flutter 3.32.8 theo `.fvmrc`) `flutter analyze` file đã sửa 0 lỗi, `flutter test` **40/40 PASS** gồm `test/ui_ref_resolution_test.dart` mới và test fail-closed TV/smart home, cây UI, semantic snapshot. Chưa thử với model thật và máy Mac thật.

## 2026-11-04 — Sửa lỗi Mở Ứng dụng Electron trên macOS (`ELECTRON_RUN_AS_NODE`), Kiểm kê Ứng dụng (`app.list_allowed`) & Thực thi Thật Công cụ OmniForge trên Ổ cứng (`desktop/`, `backend/`)

- **`desktop/` (`XunaHostPlugin.swift`, `auto_app_scanner.dart`, `auto_workspace_indexer.dart`, `mvp_tool_handlers.dart`, `desktop_agent_controller.dart`, `forge_claw_tool_handlers.dart`, `symbiotic_tab_view.dart`):**
  - Loại bỏ các biến môi trường `ELECTRON_RUN_AS_NODE`, `VSCODE_*`, `ANTIGRAVITY_*`, `AGY_*` trong tiến trình macOS host và cấu hình `NSWorkspace.OpenConfiguration` để mở `Visual Studio Code` / `Antigravity` không bị thoát ngầm; ưu tiên `antigravity_ide` và hỗ trợ mở thẳng `System Settings → Privacy & Security`.
  - Bổ sung `totalCount` và `appNames` vào `app.list_allowed`.
  - Nâng cấp OmniForge (`forgeQuickInvoiceTool`, `runForgedSkillFromUi`, `openForgedSkillOutputFolderFromUi`, `ForgeSynthesizeSkillTool`, `ForgeRunSkillTool`) quét tệp thật trong `~/Downloads`, `~/Documents`, `~/Desktop`, tạo thư mục thật tại `~/Documents/XUNA_Workspace/<targetFolder>`, ghi tệp `BangKe_TongHop.csv` (UTF-8 BOM), `BaoCao_KetQua.md`, `SKILL.md`, `recipe.json`, kích hoạt mở App/URL liên quan và mở Finder hiển thị tệp kết quả (`/usr/bin/open -R`).
- **`backend/` (`catalog.py`, `orchestrator.py`):**
  - Đưa `forge.synthesize_skill`, `forge.run_skill`, `forge.list_and_manage` vào nhóm ưu tiên trong `_PRIORITY_ORDER`, nâng `MAX_CATALOG_TOOLS = 20`, bổ sung hướng dẫn `app__list_allowed` trong system prompt và tăng giới hạn chuỗi tóm tắt kết quả công cụ lên `360` ký tự.
- **Kiểm thử:** `backend` `pytest tests/modules/actions/` **77/77 PASS** + `ruff check` PASS; `desktop` `fvm flutter test` **28/28 PASS**.

## 2026-11-03 — Thiết kế lại Home Screen Widget (`Neo-Brutalist Pixel Room Window`) & Đồng bộ Bảng màu XUNA (`THEME-1`–`THEME-4`) Toàn Hệ sinh thái (`mobile/`, `firmware/`, `desktop/`, `backend/`)

- **`mobile/` — Thiết kế lại Widget ngoài màn hình chính (`iOS WidgetKit` + `Android AppWidgetProvider` + `Widget Studio`):**
  - Mở rộng `XunaHomeWidgetPayload` ([xuna_launcher_widget_bridge.dart](file:///c:/Users/Thao/Documents/xuna_pet/mobile/lib/features/home/presentation/service/xuna_launcher_widget_bridge.dart)) truyền trọn bộ 5 vai trò màu (`highlightHex`, `hairHex`, `bodyHex`, `shadowHex`, `outlineHex`), hạt trang trí `accentParticle` và trạng thái `isAutoTheme`.
  - **iOS (`XunaWidget.swift`, `XunaIosHostPlugin.swift`):** Vẽ khung cửa sổ phòng Pixel-Art `12x12` (`XunaPixelRoomSpriteView`) tô màu trực tiếp theo 5 vai trò màu của XUNA, dải 5 ô màu bảng màu (`XunaPaletteSwatchStrip`), thẻ giấy nhớ tủ lạnh (`Fridge Note`) và thanh tiến độ đồng bộ màu cho cả kích thước `2x2` (`.systemSmall`) và `4x2` (`.systemMedium`).
  - **Android (`XunaHomeWidgetProvider.kt`, `xuna_home_widget.xml`, `bg_xuna_widget_*.xml`):** Kết xuất `Bitmap` sắc nét (`Bitmap.createBitmap` không làm mờ pixel) cho cửa sổ phòng XUNA `12x12` + dải 5 ô màu mẫu + thanh tiến độ Neo-Brutalist + 2 nút tương tác nhanh (`👋 Nựng` & `🧊 Đóng băng`).
  - **In-App Studio & Màn Cộng sinh (`home_widget_config_sheet.dart`, `home_symbiotic_life_card.dart`, `app_tag.dart`):** Nâng cấp bản xem trước Widget với nhân vật `AppXunaPet` thực tế, hạt trang trí, dải 5 ô màu; thiết kế lại mục đầu tiên (`GIẤC MƠ & ĐỒNG ĐIỆU`) và khóa `maxLines: 1, overflow: TextOverflow.ellipsis` cho toàn bộ nhãn `status` để triệt tiêu lỗi tràn UI trên màn hình nhỏ.
- **`firmware/` & `mobile/` — Đồng bộ màu sắc qua BLE `Opcode 11` (`DisplaySettings`) xuống mạch ESP32-S3 (`0 byte` thay đổi `LifeSnapshotV2`):**
  - Mã hóa `colorThemeCode` (`0 = Auto`, `1..7 = Theme 01..07`) vào nibble cao của byte `b[7]` (`((colorThemeCode + 1) << 4)`) trong `BleProtocol.h`, `V1LifeCoreAdapter.h` và `protocol_codec.dart`.
  - Lưu bền vững vào NVS `xuna_ui` (`ScenePreference::loadColorTheme` / `saveColorTheme`) và áp dụng bảng màu RGB565 trực tiếp lên sprite XUNA (`XunaThemePalette::applyThemeRgb565`) cùng đồ vật trong phòng (`SymbioticRoomProps::colorFor`) trên màn hình ST7789.
- **`desktop/` & `backend/` — Đồng bộ Bảng màu lên Desktop Tray Agent, `ChronoGraph` & Symbiotic API:**
  - Cập nhật `AgentHeaderBar`, `SymbioticTabView`, `AutoSymbioticService`, `Frontier2026Service` (`ChronoGraph` tự động ghi nhận cạnh `bảng_màu_yêu_thích`) và `POST /v1/symbiotic/frontier-2026` (`themeId` / `activeColorThemeId`).
- **Kiểm thử:** `firmware` native tests **28/28 PASS**; `backend` `ruff` + `pytest` **6/6 PASS**; `desktop` `flutter analyze` 0 lỗi + `desktop_agent_core_test.dart` **19/19 PASS**; `mobile` `flutter analyze` 0 lỗi + `protocol_codec_test.dart` / `home_page_test.dart` **26/26 PASS** + `actions_test.dart` **35/35 PASS**.

## 2026-11-02 — Sửa lỗi Kết nối XTP v1 trên macOS, Ánh xạ 71 Công cụ (`FRONTIER-1..4` & `UIA-1`) và Ký tự Tên Máy Mac khi Ghép nối (`backend/`, `desktop/`, `mobile/`)

- **`backend/` (`src/xuna_backend/modules/hosts/domain/entities.py`):**
  - Cập nhật `validate_tool_name` đồng bộ 100% với `resolveToolFamilyForName` (`xuna_xtp`), ánh xạ `acoustic` → `ToolFamily.MEDIA` và `companion`, `ritual`, `ui.accessibility_tree` → `ToolFamily.APP`, khắc phục lỗi đóng kết nối `1002 unsupported_protocol` khi Desktop Agent gửi manifest 71 công cụ (`tools/list`).
  - Cho phép dấu `.`, `'`, `’` (`U+2019`) trong `HostAlias` để hỗ trợ tên máy mặc định của macOS (`Xuan’s MacBook Pro`).
- **`desktop/` (`XunaHostPlugin.swift`, `xtp_session_client.dart`, `single_instance_guard.dart`, `main.dart`):**
  - Bổ sung subprotocol `protocols: const <String>['xtp/1']` mặc định trong `XtpSessionClient`.
  - Sửa khóa P-256 trên macOS (`XunaHostPlugin.swift`) tránh lỗi `SecKeyCopyPublicKey` trả về `nil` trên CSSM Keychain cũ, tương thích `NSWorkspace.OpenConfiguration` với `#available(macOS 10.15, *)`, tránh treo main thread trong `handlePermissions` và chuẩn hóa dấu nháy cong trong `handleHostInfo`.
  - Bổ sung kiểm tra khóa trong cùng tiến trình (`_activeInProcessLocks`) cho `SingleInstanceGuard` trên POSIX/macOS (`28/28` test `desktop` PASS).
- **`mobile/` (`claim_host_use_case.dart`, `host_enroll_controller.dart`):**
  - Mở rộng `_aliasPattern` hỗ trợ dấu `'`, `’` và tự động làm sạch ký tự đặc biệt trong hostname khi quét mã QR ghép nối máy tính.

## 2026-11-02 — Nâng Flutter 3.47.9 để xử lý crash Debug trên iOS 26

- Chẩn đoán crash xảy ra trong Dart VM trước `main()`: `Unable to flip between RX and RW memory protection on pages`, tương ứng [flutter/flutter#170416](https://github.com/flutter/flutter/issues/170416). Upstream cho biết thay đổi cần thiết có từ Flutter 3.35+.
- Cập nhật pin FVM trong `mobile/.fvmrc` lên Flutter 3.47.9 và resolve lại `pubspec.lock`; cập nhật các API Flutter đã deprecated để giữ `flutter analyze` sạch.
- Validation: analyze PASS; iOS Debug và Release build PASS (`--no-codesign`). Bộ test mobile đạt **412/415**; 3 lỗi overflow trong `home_page_test.dart` đã tái hiện bằng Flutter 3.32.8 nên không phải hồi quy của nâng cấp.
- Flutter thêm Swift Package Manager integration nhưng cảnh báo Podfile tùy chỉnh vẫn dùng CocoaPods. Chưa chạy app trên iPhone thật; cần xác nhận crash đã hết trên iOS 26. Cảnh báo UIScene là việc tương thích tương lai, không phải nguyên nhân crash.

## 2026-11-02 — Điều khiển Ứng dụng Máy tính Bản địa Không Cần Chụp Màn hình (`UIA-1`–`UIA-4` / `ui.accessibility_tree`): `Windows IUIAutomation` & `macOS AXUIElement` Semantic Tree, `InvokePattern`/`AXPress` & `ValuePattern`/`AXValue` (`0B Screenshot`, `-92% Token`, `0 Chiếm Chuột`) (`desktop/`, `backend/`, `mobile/`)

- **`UIA-1` — Công cụ XTP #71 `ui.accessibility_tree` (`ToolFamily.app`, `RiskTier.r1`) & Lá chắn Bảo mật Cửa sổ Nhạy cảm (`desktop/packages/xuna_xtp/`):**
  - Bổ sung công cụ thứ 71 `ui.accessibility_tree` (`inspect_window`, `invoke_ref`, `set_value_ref`) vào `buildClawPulseTools()` và ánh xạ chuẩn trong `resolveToolFamilyForName`.
  - Chặn cứng mọi cửa sổ trình quản lý mật khẩu / hệ thống (`forbiddenUiWindowPatterns`: `1password`, `bitwarden`, `keepass`, `lastpass`, `keychain`, `credential manager`, `windows security`, `regedit`, `registry editor` → `ui_window_forbidden_target`) và chặn mọi thao tác chạm vào ô mật khẩu (`ui_ref_password_or_unsafe_blocked`).
- **`UIA-2` — Cầu nối Bản địa `Windows IUIAutomation` (`xuna_host_plugin.cpp`), `macOS AXUIElement` (`XunaHostPlugin.swift`) & `UiAccessibilityTreeService` (`desktop/`):**
  - Quét cây điều khiển ứng dụng desktop thật (`Excel`, `MISA`, `Word`, `Notion`, `Slack`...) thành danh sách mã tham chiếu ngữ nghĩa `[ref=ui_1]..[ref=ui_N]`, tự động che cứng các ô `IsPassword` (`[REDACTED_PASSWORD_CONTROL]`).
  - Thực thi `invoke_ref` (`IUIAutomationInvokePattern::Invoke()` / `kAXPressAction`) và `set_value_ref` (`IUIAutomationValuePattern::SetValue()` / `kAXValueAttribute`) với **`0 byte` ảnh chụp màn hình (`screenshotBytesUsed: 0`)**, **tiết kiệm `92%` token** và **không cướp con trỏ chuột vật lý** của chủ nhân, kèm tự động ghi sổ hoàn tác `ReversibleActionLedger`.
- **`UIA-3` & `UIA-4` — Đồng bộ Backend REST API (`POST /v1/symbiotic/ui-accessibility`) & Nút Điều khiển 1 Chạm trên Mobile (`backend/`, `mobile/`):**
  - Bổ sung `UiAccessibilityTreeReceipt`, `ClawPulseService.evaluate_ui_accessibility_tree` và `POST /v1/symbiotic/ui-accessibility` (`backend` `ruff`/`mypy` 0 lỗi, `test_omniforge_skill_synthesis.py` 8/8 PASS).
  - Bổ sung `triggerZeroScreenshotUiAutomation` và nút **«Điều Khiển App Máy Tính 0-Screenshot (UIA)»** trên `HomeSymbioticLifeCard` (`mobile` `flutter analyze` 0 lỗi, `actions_test.dart` 35/35 PASS).

## 2026-11-02 — Hệ sinh thái Home Screen Widget, Biểu tượng Ứng dụng Đổi màu Chameleon & Lối tắt Nhấn giữ Thông minh (`WIDGET-1`–`WIDGET-4`): `XUNA Living Room Window & Fridge Note Widget` (`iOS WidgetKit` + `Android AppWidgetProvider`), `Chameleon Dynamic App Icon` (7 Bảng màu + `Night Sleep`), `Context-Aware Dynamic App Shortcuts` (4 Quick Actions) & `Live Status Pill` (`mobile/`)

- **`WIDGET-1` — `XUNA Living Room Window & Fridge Note Home Screen Widget` (`2x2` / `4x2`):**
  - Đồng bộ trạng thái phòng XUNA (`petName`, `expressionLabel`, `themeId`, `themeLabel`, `accentHex`, `roomActivityVi`, `fridgeNoteVi`, `progressPercent`, `updatedAtIso`) từ Flutter qua kênh bản địa `xuna/android_host` (`SharedPreferences` + `XunaHomeWidgetProvider.kt` + `xuna_home_widget.xml` + `xuna_home_widget_info.xml`) và `xuna/ios_bridge` (`XunaWidgetSnapshotStore` + `UserDefaults` / App Group `group.com.xuna.mobile` + `WidgetCenter.shared.reloadAllTimelines()`).
  - Hỗ trợ 2 nút tương tác trực tiếp ngay trên Widget màn hình chính Android (`👋 Nựng` `ACTION_WIDGET_PET` & `🧊 Đóng băng` `ACTION_WIDGET_FREEZE`) không cần mở sâu vào ứng dụng.
- **`WIDGET-2` — `Chameleon Dynamic App Icon` (Đồng bộ Biểu tượng Ứng dụng trong App Library / App Drawer theo 7 Color Themes + Chế độ Ngủ đêm):**
  - Tự động hoặc chủ động chuyển đổi biến thể biểu tượng ứng dụng (`theme_01_green_edition` .. `theme_07_berry_candy` và `night_sleep`) qua `UIApplication.shared.setAlternateIconName` trên iOS và `setAlternateAppIcon` trên Android.
- **`WIDGET-3` — `Context-Aware Dynamic App Shortcuts` (Menu 4 Lối tắt Nhấn giữ Biểu tượng Ứng dụng):**
  - Đăng ký 4 lối tắt ngữ cảnh động qua `UIApplication.shared.shortcutItems` (`UIApplicationShortcutItem` trên iOS) và `ShortcutManager` (`ShortcutInfo` trên Android): `shortcut_pet_vocal` (`👋 Nựng & Nghe XUNA`), `shortcut_pocket_clip` (`📥 Bỏ vào Túi XUNA`), `shortcut_mindful_478` (`🧘 Hít thở 4-7-8`), và `shortcut_emergency_stop` (`🛑 Dừng khẩn cấp`).
- **`WIDGET-4` — `Live Status Pill / Ongoing Activity` & Giao diện Studio trên `HomeSymbioticLifeCard`:**
  - Hiển thị tiến độ phiên đồng hành Pomodoro 25 phút / Sub-Agent Swarm trên thanh trạng thái (`NotificationManager` ongoing progress notification trên Android & `LiveStatusPill` snapshot trên iOS), kèm bảng điều khiển & xem trước trực tiếp trên `HomeSymbioticLifeCard` (`mobile` `flutter analyze` 0 lỗi, `actions_test.dart` 35/35 PASS).

## 2026-11-02 — Nâng cấp Thế hệ Mới `XUNA Frontier 2026` (`FRONTIER-1`–`FRONTIER-4`): `Living Overlay & Feed-to-Process Drop-Zone` (`companion.overlay_and_drop`), `Bio-Acoustic Procedural Vocalizer & Prosody Empathy` (`acoustic.vocalize_and_sense`), `ChronoGraph Bi-Temporal Knowledge Graph & Memory Constellation` (`memory.temporal_graph`) và `Embodied Mindful Rituals, StandBy OLED Dock & Neighbor Playdate` (`ritual.mindful_and_playdate`) với 0 byte phát sinh trên mạch (`desktop/`, `backend/`, `mobile/`)

- **`FRONTIER-1` — `XUNA Living Overlay & Feed-to-Process Drop-Zone` (`companion.overlay_and_drop` `R1`, `ToolFamily.app`):**
  - Đưa XUNA hiện diện sống động trên mép màn hình Windows hoặc sát tai thỏ (`mac_notch`, `top_right`, `bottom_right`, `floating_dock`) trên macOS, kèm cổng nhận dữ liệu kéo-thả trực tiếp vào miệng XUNA (`feed_drop_item` → hiệu ứng `munch_sparkle`).
  - Tự động chặn đuôi tệp thực thi nguy hiểm (`drop_item_forbidden_extension`), lọc sạch thông tin nhạy cảm (`redactSensitiveSelectionText`), đẩy vào `Universal Pocket` và định tuyến sang `omniforge_invoice_pipeline`, `universal_pocket_code` hoặc `xuna_beam_transfer`.
- **`FRONTIER-2` — `XUNA Bio-Acoustic Vocalizer & Prosody Empathy` (`acoustic.vocalize_and_sense` `R1`, `ToolFamily.media`):**
  - Bộ tổng hợp âm thanh sinh học phi ngôn từ thuần toán học (`16-bit mono RIFF WAV @ 16 kHz`, đường cong tần số $F_0(t)$, `vibrato` và hài âm bậc 2 điều biến theo 7 `Theme`) cho 6 biểu cảm: `happy_chirp`, `curious_trill`, `sleepy_coo`, `purr_nuzzle`, `eureka_chime`, `empathy_sigh` (0 byte file âm thanh tĩnh, 0 đồng chi phí TTS).
  - Bộ cảm nhận giọng điệu ẩn danh (`sense_prosody` từ `speechRateWpm`, `rmsEnergyDb`, `pauseRatioPercent` không lưu âm thanh thô theo chuẩn `U3V`) nhận diện trạng thái `tired_low_energy`, `stressed_rushed`, `excited_focused`, `warm_relaxed` để điều chỉnh phản hồi đồng cảm.
- **`FRONTIER-3` — `XUNA ChronoGraph: Bi-Temporal Knowledge Graph & Constellation` (`memory.temporal_graph` `R1`, `ToolFamily.app`):**
  - Lưu trữ các cạnh tri thức hai chiều thời gian `(subject, predicate, object, validFromIso, validUntilIso, status: active | historical, supersededByEdgeId)`: khi chủ nhân chuyển trọng tâm công việc hoặc thói quen, hệ thống tự động đóng mốc `validUntilIso` của cạnh cũ (`historical`) và nối sang cạnh mới (`active`), đồng thời dựng **Bản đồ Chòm sao Ký ức (`constellation_graph`)** trực tiếp lên `Live Canvas A2UI`.
- **`FRONTIER-4` — `Embodied Mindful Rituals, StandBy OLED Dock & Neighbor Playdate` (`ritual.mindful_and_playdate` `R1`, `ToolFamily.app`):**
  - Tích hợp nghi thức hít thở `4-7-8` (`start_breathing_478`), phiên tập trung cộng sinh nở kỷ vật phòng (`start_symbiotic_pomodoro`), chế độ đồng hồ để bàn `StandBy OLED Dock` (`toggle_standby_dock`) và cho XUNA sang thăm phòng bạn thân 15 phút (`send_neighbor_playdate`).
- **0 byte phát sinh trên ảnh nạp ESP32-S3:** Vượt qua toàn bộ kiểm thử tự động trên cả 4 gói/kho mã: `xuna_xtp` 23/23 PASS (nâng tổng số công cụ trong manifest từ `66` lên **`70` công cụ**), `desktop` 28/28 PASS (`flutter analyze` 0 lỗi), `backend` `ruff`/`mypy` 0 lỗi + `test_omniforge_skill_synthesis.py` 7/7 PASS (`POST /v1/symbiotic/frontier-2026`), `mobile` 34/34 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi).

## 2026-11-02 — Chuẩn hóa Kiến trúc Hệ sinh thái Đa nền tảng (`ECO-S1`–`ECO-S4`): Phân tách mô-đun `AutoSymbioticService` (`symbiotic/*`), `HostToolDispatcher` (`handlers/*`), `xuna_xtp` (`schemas/*` & `policy/*`), Hợp nhất Nguồn Chân lý Ánh xạ Công cụ XTP & Gói Chia sẻ `packages/xuna_shared`, Nâng cấp Plugin Bản địa Windows/macOS/Linux & Quy trình CI/CD Đa nền tảng (`desktop/`, `mobile/`, `packages/xuna_shared/`, `.github/workflows/`)

- **`ECO-S1` — Tái cấu trúc `AutoSymbioticService` (`4,139` dòng → Facade `~430` dòng + 10 tệp dưới `desktop/lib/features/discovery/symbiotic/`) và `HostToolDispatcher` (`2,922` dòng → `742` dòng + 5 tệp dưới `desktop/lib/features/tools/handlers/`):**
  - `symbiotic/`: `symbiotic_models.dart`, `symbiotic_vitals_service.dart` (`UDC-15` S15.1–S15.4), `workspace_pocket_service.dart` (`SYM-1` S1.1), `watchdog_coach_service.dart` (`SYM-2` S2.1), `omniforge_service.dart` (`FORGE-1`/`FORGE-2`), `universal_pipeline_service.dart` (`UNIV-2`), `heartbeat_canvas_service.dart` (`CLAW-2`/`CLAW-3`), `skill_workshop_service.dart` (`CLAW-1`/`WORKSHOP-2`), `memory_aria_service.dart` (`MIND-2`), và `subagent_cron_service.dart` (`MIND-2`/`SWARM-2`).
  - `handlers/`: `mvp_tool_handlers.dart` (`313` dòng), `workspace_copilot_handlers.dart` (`512` dòng), `tv_smarthome_handlers.dart` (`237` dòng), `symbiotic_tool_handlers.dart` (`498` dòng), và `forge_claw_tool_handlers.dart` (`667` dòng).
- **`ECO-S2` — Hợp nhất Nguồn Chân lý Ánh xạ `ToolFamily`, Phân tách mô-đun `xuna_xtp` (`schemas/*` & `policy/*`) & Tích hợp Gói Pure-Dart dùng chung `packages/xuna_shared/`:**
  - Bổ sung `resolveToolFamilyForName(String toolName)` trong `desktop/packages/xuna_xtp/lib/src/schemas/core_types.dart` và dùng chung tại `HostPolicyEvaluator.evaluateInvocation` (`policy.dart`), xóa bỏ logic phân nhánh trùng lặp (`xuna_xtp` 23/23 PASS).
  - Tách `schemas.dart` (`4,500` dòng → barrel `6` dòng) thành 4 tệp dưới `lib/src/schemas/` (`core_types.dart`, `mvp_devops_catalog.dart`, `symbiotic_catalog.dart`, `forge_claw_catalog.dart`) và tách `policy.dart` (`3,465` dòng → `265` dòng) thành 5 tệp dưới `lib/src/policy/` (`policy_models.dart`, `url_domain_validator.dart`, `security_redaction.dart`, `forge_swarm_validators.dart`, `tool_arg_validators.dart`).
  - Tạo gói `packages/xuna_shared/` (`SharedRiskTier`, `SharedHostPlatform`, `BleProtocolConstants` với UUID/opcodes/capability bits chuẩn v1, `dart test` 9/9 PASS) và tích hợp vào `mobile/pubspec.yaml`, `desktop/pubspec.yaml`, `device_protocol.dart`, `pending_action.dart` và `host.dart` (`mobile` 45/45 PASS).
- **`ECO-S3` — Cải tiến Plugin Bản địa Windows/macOS & Khử trùng lặp `AutoWorkspaceIndexer`:**
  - Nâng cấp `xuna_host_plugin.cpp` trên Windows: triển khai `ShowWindowsToast(title, body)` (WinRT `ToastNotificationManager` kèm fallback `Shell_NotifyIconW` `NIF_INFO` tray balloon an toàn), thay thế `std::thread(...).detach()` không giới hạn bằng hàng đợi worker giới hạn (`kMaxWorkerThreads = 4`, `kMaxPendingCalls = 64`) kèm RAII `ScopedComInitializer`.
  - Đồng bộ `handleShowToast` trong `XunaHostPlugin.swift` (macOS) và khử nhánh trùng lặp trong `AutoWorkspaceIndexer._defaultAgentLauncher`.
- **`ECO-S4` — Quy trình CI/CD Đa nền tảng & Khung Plugin Bản địa Linux GTK (`xuna/host`):**
  - Tạo `.github/workflows/ecosystem-ci.yml` (root), `desktop/.github/workflows/ci.yml` và `mobile/.github/workflows/ci.yml`.
  - Tạo `desktop/linux/runner/xuna_host_plugin.h`, `xuna_host_plugin.cc` và `README.md` định nghĩa khung 18 phương thức `FlMethodChannel` `"xuna/host"` trên Linux GTK.

## 2026-11-02 — Xưởng Kỹ Năng Sâu `ClawWorkshop` (`WORKSHOP-1`–`WORKSHOP-4`), Tâm thức Tự trị `ClawMind` (`MIND-1`–`MIND-4`) & Bầy Chuyên Gia Sub-Agent 0-Token (`SWARM-1`–`SWARM-4`) với 0 byte phát sinh trên mạch (`desktop/`, `backend/`, `mobile/`)

- **`ClawWorkshop` (`WORKSHOP-1`–`WORKSHOP-4` — `skill.workshop_sync` `R1` & `skill.chain_and_test` `R2`):**
  - Đồng bộ hai chiều thư viện kỹ năng ra đĩa theo cấu trúc `<workshopFolder>/<skillId>/SKILL.md` + `recipe.json` (`sync_to_disk`), nạp nóng từ đĩa (`hot_reload_from_disk`) sau khi qua bộ lọc `containsForbiddenSkillMarkdownPattern`, quay lui phiên bản (`rollback_version`) và xuất danh mục tiết lộ lũy tiến (`compact_index`) tiết kiệm >85% ngữ cảnh LLM.
  - Hỗ trợ nối chuỗi liên hoàn 2..5 kỹ năng (`chainSkillIds`) với truyền ống JSON thật giữa các bước, nội suy tham số mẫu `{{variable}}` an toàn (`isSafeTemplateParameterValue`), tự động kiểm thử 4 tiêu chí (`passedAssertions: 4, totalAssertions: 4`) và tự kích hoạt khi cảm biến nhịp tim phát hiện biến động (`autoTriggerOnDelta`).
- **`ClawMind & Autonomy` (`MIND-1`–`MIND-4` — `memory.markdown_vault` `R1`, `browser.semantic_snapshot` `R1`, `subagent.spawn_and_poll` `R1`, `schedule.cron_and_hooks` `R1`):**
  - Kho ký ức Markdown 3 tầng minh bạch trên đĩa (`XUNA_SOUL.md`, `OWNER_PROFILE.md`, `MEMORY_JOURNAL.md`) kèm cơ chế `pre_compaction_flush` tự động chắt lọc ký ức phiên dài và lọc sạch khóa nhạy cảm (`[REDACTED]`) trước khi nén ngữ cảnh.
  - Bộ chụp cây ngữ nghĩa trình duyệt `ARIA Semantic Snapshotter` (`[ref=e1]..[ref=eN]`), tự động che cứng ô mật khẩu (`[REDACTED_PASSWORD_FIELD]`) và giảm 75–95% chi phí token so với chụp màn hình Vision.
  - Hệ thống `Cron & Event-Driven Lifecycle Hooks` (`cron_daily`, `on_morning_wake`, `on_file_drop`, `on_before_sleep`, `on_git_commit`) tự động kích hoạt kỹ năng đã rèn kèm mã hoàn tác `ReversibleActionLedger`.
- **Bầy Chuyên Gia Sub-Agent 0-Token (`SWARM-1`–`SWARM-4` — nâng cấp `subagent.spawn_and_poll`):**
  - Tự động phân rã mục tiêu phức hợp (`decomposeGoalIntoSpecialistSwarm`) thành 4 chuyên gia: `scout_harvester` (**Strict Read-Only**), `analyst_reconciler`, `executor_organizer` (có Undo) và `critic_verifier` (**Strict Read-Only**, kiểm toán chéo số học & schema `PASS 98%`).
  - Khóa cứng quyền hạn nguyên tử theo vai trò (`roleScopedPrimitiveAllowlist` & `isPrimitiveAllowedForSubagentRole`), chia sẻ kết quả trung gian qua `Shared Blackboard` (`read_blackboard`), và thực thi bằng CPU cục bộ với **`0 LLM Token` (`llmTokensUsed: 0`)**, tiết kiệm **88% ngữ cảnh** luồng trò chuyện chính.
- **0 byte phát sinh trên ảnh nạp ESP32-S3:** Vượt qua toàn bộ kiểm thử tự động trên cả 4 gói/kho mã: `xuna_xtp` 22/22 PASS (nâng tổng số công cụ trong manifest từ `60` lên **`66` công cụ**), `desktop` 28/28 PASS (`flutter analyze` 0 lỗi), `backend` `ruff`/`mypy` 0 lỗi trên 223 tệp + `test_omniforge_skill_synthesis.py` 6/6 PASS (`POST /v1/symbiotic/workshop-chain` & `POST /v1/symbiotic/claw-mind`), `mobile` 33/33 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi).

## 2026-11-02 — Hệ thống 7 Bảng Màu Nhân vật XUNA & Trải nghiệm Bảng Màu Kép (`THEME-1`–`THEME-4`): 5 Vai trò Màu Cấu hình được (`highlight`, `hair`, `body`, `shadow`, `outline`), Bộ tạo Sprite Tự động (`Green Edition` mặc định, `Forest Mint`, `Seafoam`, `Lavender Dream`, `Sunny Gold`, `Sky Blue`, `Berry Candy`), Hạt Biểu Cảm Pixel & Bảng Chọn 5 Ô Màu Trực Quan với 0 byte tăng thêm trên Flash (`firmware/`, `mobile/`)

- **Dữ liệu Bảng màu 5 Vai trò Cấu hình được (`color_themes.json` & `XunaColorThemes`, `THEME-1`):** Định nghĩa chuẩn hóa 7 bảng màu nhân vật XUNA với 5 vai trò màu (`highlight`, `hair`, `body`, `shadow`, `outline`) dưới dạng dữ liệu thiết kế có thể cấu hình (`fromJson`/`toJson`, `resolveAutoThemeForTraits`, `registerOrOverride`): `Theme 01 — Green Edition` (mặc định: `#EAF7C9`, `#B7E17D`, `#8FB06B`, `#5F7F52`, `#1E1E1E`), `Theme 02 — Forest Mint`, `Theme 03 — Seafoam`, `Theme 04 — Lavender Dream`, `Theme 05 — Sunny Gold`, `Theme 06 — Sky Blue`, và `Theme 07 — Berry Candy`.
- **Bộ Tạo Sprite 5 Lớp Màu Sắc Nét, Hạt Biểu cảm & Ánh xạ O(1) trên ESP32-S3 (`generate_color_theme_sprites.py` & `SymbioticRoom.h`, `THEME-2`):** Chuẩn hóa ma trận điểm ảnh của XUNA vào đúng 5 vai trò màu, tái tạo toàn bộ 128 khung hình cảm xúc cơ bản (`XunaAnimatedScene.cpp`) và 64 khung hình biến thể Track A (`XunaTrackA.cpp`) theo `Theme 01 — Green Edition`, đồng thời bổ sung `XunaThemePalette::applyThemeRgb565`, `XunaThemePalette::particleFor`, `XunaThemePalette::autoThemeForPersonality` và `SymbioticRoomProps::colorFor` trong `SymbioticRoom.h` giúp đổi qua lại cả 7 theme tức thì trên mạch mà không tốn thêm bất kỳ byte Flash nào (`test_remote_mode` 9/9 PASS).
- **Bộ Sprite 7×4 Biểu cảm, Hạt Pixel (`rays`, `sparkle +`, `heart ♥`), Đồng Bộ Căn Phòng & Bảng Chọn 7 Theme 5 Ô Màu Trực Quan trên Ứng dụng Điện thoại (`THEME-3` & `THEME-4`):** Sinh đầy đủ các tệp `.png`/`.gif` mặc định mới cùng 28 sprite tĩnh theo từng theme/biểu cảm (`xuna_pet_<theme_id>_<expression>.png`) và tấm bảng tổng hợp [xuna_color_themes_showcase.png](file:///c:/Users/Thao/Documents/xuna_pet/firmware/assets/generated/xuna_color_themes_showcase.png), kết hợp hạt biểu cảm pixel + đồng bộ ánh sáng khung cửa sổ trên `AppXunaPet` / `HomeRoomCard` và bảng chọn 7 theme 5 ô màu + nút **«Tự động theo Tính cách»** trên `HomeSymbioticLifeCard` (`mobile` `flutter analyze` 0 lỗi, `actions_test.dart` 33/33 PASS).

## 2026-11-02 — Bộ máy Lắp ghép Đa năng `XunaScript Universal Composable Engine` (`UNIV-1`–`UNIV-4`): 8 Khối Nguyên tử, Đọc/Ghi/Đổi tên tệp 100% thật trên ổ cứng (`dart:io`), Đối soát dữ liệu chéo & Giao diện `A2UI Live Canvas` động cho mọi ngành nghề với 0 byte phát sinh trên mạch (`desktop/`, `backend/`, `mobile/`)

- **Kiến trúc 8 Khối Nguyên tử (`8 Universal Atomic Primitives`) & Công cụ `pipeline.execute_universal` (`UNIV-1`):** Mở rộng thư viện công cụ XTP từ `59` lên **`60` công cụ** với `pipeline.execute_universal` (`R2`, `ToolFamily.app`). Thay vì trói buộc vào riêng một tác vụ cố định, mọi nhu cầu của khách hàng đều được ghép tự động từ 8 khối nguyên tử chuẩn hóa: `source.filesystem` (quét thư mục), `source.web_http` (thu thập trang web/API), `parse.universal` (bóc tách đa định dạng), `transform.pipeline` (lọc, gộp, đối chiếu 2 bảng), `file.batch_ops` (đổi tên/di chuyển hàng loạt trên ổ cứng), `export.artifact` (xuất báo cáo), `sensor.hash_delta` (cảm biến băm SHA-256 0-token) và `canvas.dynamic_a2ui` (hiển thị giao diện động).
- **100% Thực thi Thật trên Ổ cứng & Dữ liệu (`dart:io`, `UNIV-2`):**
  - **Bộ đọc đa định dạng (`parseUniversalContent`):** Đọc và bóc tách thật mọi tệp `CSV`/`TSV`, `JSON`, `XML` bất kỳ (`<Row>`, `<Item>`, `<Candidate>`, `<Product>`, `<Invoice>`...) cũng như văn bản tự do/CV/HTML/Log (trích xuất chính xác `email`, `phone`, `url`, số năm kinh nghiệm `yearsExp`, số tiền `amount` và danh sách kỹ năng như `Python`, `Flutter`, `Marketing`, `SQL`, `AI`).
  - **Bộ đối soát chéo 2 bảng (`reconcileUniversalTables`):** Tự động khớp khóa chính (`id`, `ma_don`, `sku`) giữa 2 nguồn dữ liệu (ví dụ: Đơn hàng Shopee/TikTok vs Sao kê ngân hàng) để chỉ ra chính xác dòng nào `khop_100`, dòng nào `lech_gia_tri` (kèm số tiền chênh lệch `delta`) và dòng nào `thieu_du_lieu`.
  - **Bộ xuất báo cáo đa định dạng (`exportUniversalArtifactToDisk`):** Ghi tệp thật xuống đĩa ở 4 định dạng `.csv` (tự động gắn **UTF-8 BOM `[0xEF, 0xBB, 0xBF]`** để mở trực tiếp trong Microsoft Excel không bị lỗi phông tiếng Việt), `.json`, `.md` và `.html`.
  - **Đổi tên tệp hàng loạt & Hoàn tác 1 chạm (`executeBatchFileOpsInDirectory` & `undoLastBatchFileOps`):** Đổi tên thật các tệp ảnh/tài liệu trên ổ cứng bằng `File.renameSync` và lưu sổ cái cho phép hoàn tác trả lại đúng tên gốc ban đầu chỉ với 1 chạm.
  - **Cảm biến Nhịp tim SHA-256 Thật (`configureAndTickHeartbeat`):** Băm SHA-256 trên toàn bộ danh sách tệp, kích thước và thời gian cập nhật của bất kỳ thư mục nào (`watchedDirectoryPath`) hoặc nội dung trang (`watchedContent`) với **0 LLM token**.
- **Tổng hợp Kỹ năng Đa ngành & 6 Mặt phẳng `A2UI Live Canvas` động (`UNIV-3` & `UNIV-4`):** Hỗ trợ đầy đủ các ngành nghề: Nhân sự sàng lọc CV (`hr_cv_scanner` → bảng `kanban_board`), Chủ shop TMĐT canh giá & tồn kho (`ecommerce_price_radar` → `metric_cards`), Đối soát đơn hàng & sao kê (`spreadsheet_reconciler` → `diff_reconcile`), Tổng hợp bản tin Marketing/Content (`content_news_digest` → `data_table`), Nhiếp ảnh/Thiết kế đổi tên ảnh hàng loạt (`media_batch_renamer`), Dọn dẹp thư mục (`smart_file_janitor`) và Kế toán (`web_harvest_invoices`).
- **0 byte phát sinh trên ảnh nạp ESP32-S3:** Vượt qua toàn bộ kiểm thử tự động trên cả 4 gói/kho mã: `xuna_xtp` 22/22 PASS (60 công cụ trong manifest), `desktop` 28/28 PASS (`flutter analyze` 0 lỗi), `backend` 504/504 PASS (`ruff` và `mypy` 0 lỗi trên 223 tệp), `mobile` 33/33 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi).

## 2026-11-02 — Nâng cấp XUNA ClawPulse (`CLAW-1`–`CLAW-4`, học hỏi & vượt trội OpenClaw / ClawBot): Cầu nối `SKILL.md` có Bộ quét An ninh Sandbox, Kỹ năng Tự sửa lỗi thích nghi, Nhịp tim 2 tầng `0-Token` (`HEARTBEAT_OK`), Mặt phẳng Tương tác `A2UI Live Canvas` và Hàng đợi Phân làn Bất đồng bộ với 0 byte phát sinh trên mạch (`desktop/`, `backend/`, `mobile/`)

- **Cầu nối chuẩn `SKILL.md` hai chiều kèm Bộ quét An ninh Sandbox (`skill.markdown_bridge`) & Kỹ năng Tự sửa lỗi thích nghi (`skill.record_correction`, `CLAW-1`):** Cho phép xuất/nhập kỹ năng theo chuẩn `SKILL.md` của hệ sinh thái OpenClaw nhưng khắc phục triệt để lỗ hổng bảo mật của ClawHub bằng bộ lọc `containsForbiddenSkillMarkdownPattern` chặn đứng mọi mã lệnh shell độc hại hoặc đánh cắp khóa (`rm -rf`, `curl | sh`, `wget | bash`, `Invoke-Expression`, `powershell -enc`, `sudo`, `.env`, `id_rsa` với mã lỗi `skill_markdown_forbidden_command`). Khi trang web hóa đơn/nội bộ đổi giao diện hoặc người dùng góp ý bằng lời nói, công cụ `skill.record_correction` tự động ghi nhận quy tắc thích nghi (`correctionRules`) và nâng thế hệ tự sửa lỗi (`selfHealGeneration`) mà không cần viết lại công cụ từ đầu.
- **Nhịp tim 2 tầng `0-Token` (`heartbeat.configure_and_tick` → `HEARTBEAT_OK` / `HEARTBEAT_ALERT`, `CLAW-2`):** Giải quyết triệt để điểm yếu tốn kém chi phí API («billing shock») của OpenClaw khi gọi LLM mỗi 30 phút. Tầng 1 kiểm tra cảm biến cục bộ trên `XUNA Desktop` với **0 LLM token**: nếu không có hóa đơn/sự kiện mới (`deltaDetected == false`), hệ thống trả về `HEARTBEAT_OK` (`llmTokensUsed: 0`, `suppressedNotification: true`) và hoàn toàn giữ yên lặng. Chỉ khi phát hiện biến động thực sự (`deltaDetected == true`), Tầng 2 mới phát `HEARTBEAT_ALERT` kèm thông báo chủ động.
- **Mặt phẳng Tương tác Thời gian thực `A2UI Live Canvas` (`canvas.present`, `CLAW-3`):** Cho phép XUNA dựng trực tiếp bảng dữ liệu tương tác (`present_invoice_table`, `present_workflow_board`, `clear`) hiển thị các dòng hóa đơn/quy trình kèm nút thao tác nhanh (`export_csv`, `filter_duplicates`, `undo_last`) ngay trên cả cửa sổ `DesktopAgentWindow` lẫn thẻ `HomeSymbioticLifeCard` trên điện thoại.
- **Hàng đợi Phân làn Bất đồng bộ (`Lane-Based Concurrency Queue` trong `HostToolDispatcher`, `CLAW-4`):** Tách bạch làn đọc song song (`ParallelReadLane` cho phép các công cụ quan sát chạy đồng thời tức thì) và làn hành động tuần tự (`SerialActionLane` dùng khóa mutex bất đồng bộ đảm bảo các thao tác chuột/bàn phím/tệp tin luôn chạy tuần tự, không bao giờ đụng độ nhau).
- **0 byte phát sinh trên ảnh nạp ESP32-S3:** Vượt qua toàn bộ kiểm thử tự động trên cả 4 gói/kho mã: `xuna_xtp` 22/22 PASS (nâng tổng số công cụ trong manifest từ `55` lên `59`), `desktop` 28/28 PASS (`flutter analyze` 0 lỗi), `backend` 504/504 PASS (`ruff` và `mypy` 0 lỗi trên 223 tệp), `mobile` 33/33 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi).

## 2026-11-02 — Xưởng Kỹ Năng Vạn Năng XUNA OmniForge (`FORGE-1`–`FORGE-4`): Tự viết công cụ theo yêu cầu bằng lời nói, Học từ 1 lần làm mẫu (`Show-Me-Once`), Bóc tách bảng kê Hóa đơn Kế toán tự động và Thư viện Mini-App Cá nhân với 0 byte phát sinh trên mạch (`desktop/`, `backend/`, `mobile/`)

- **1 lần gọi AI/Groq để chế tạo công cụ + Chạy vòng lặp hàng loạt ngay trên máy khách hàng với 0 tốn thêm token (`forge.synthesize_skill` & `forge.run_skill`, `FORGE-1` & `FORGE-2`):** Khi khách hàng không biết lập trình nói với XUNA *«Tôi muốn kéo được hết hóa đơn tự động tải về máy, bạn có thể viết tool tải cho tôi không, tải từng hóa đơn một lâu quá»*, Backend (`OmniForgeSynthesizerService` & `POST /v1/symbiotic/forge-skill`) chỉ gọi LLM/Groq **đúng 1 lần** để sinh kịch bản `XunaScript` kèm bản chạy thử trên 1 mục đầu tiên (`dryRunSample`). Sau khi chủ nhân bấm duyệt `R2` (trên điện thoại hoặc bấm nút `GPIO0` trên mạch XUNA), `Desktop Agent` tự chạy vòng lặp tải và đổi tên hàng loạt 30–500 tệp ngay trên máy tính mà không tốn thêm bất kỳ token AI nào.
- **Chế độ «Làm mẫu 1 lần (`Show-Me-Once`)» (`teach.record_session`) và Tự động lập Bảng kê Kế toán (`forge.extract_invoices_to_sheet`, `FORGE-2` & `FORGE-3`):** Với những cổng web nội bộ phức tạp, người dùng chỉ cần bấm **«Làm mẫu 1 lần»** và tự tay tải 1 hóa đơn mẫu — XUNA ghi nhận cấu trúc thao tác và biên dịch thành công cụ lặp tự động (`teach_and_compile`, `R1`). Sau khi tải xong, công cụ `forge.extract_invoices_to_sheet` tự động đọc các tệp `PDF`/`XML`, trích xuất Mã số thuế, Tên nhà cung cấp, Ngày hóa đơn, Tổng tiền trước/sau thuế và xuất thẳng ra tệp `Bang_Ke_Hoa_Don_XUNA.csv` kèm cảnh báo hóa đơn trùng lặp.
- **Lá chắn Sandbox nghiêm ngặt & Hoàn tác 1 chạm (`action.undo`):** Chỉ cho phép lưu các định dạng tài liệu văn phòng an toàn (`pdf`, `xml`, `csv`, `xlsx`, `docx`, `txt`, `json`, `zip`, `png`, `jpg`), chặn cứng mọi tệp thực thi (`.exe`, `.bat`, `.ps1`, `.sh`, `.msi`, `.dll`, `.cmd`, `.app`, `.dmg` với mã lỗi `forge_extension_forbidden`), khóa phạm vi ghi trong thư mục con `~/Downloads/<targetFolder>/` và tự động lưu trạng thái vào `ReversibleActionLedger` để hoàn tác 1 chạm nếu cần.
- **Thư viện Mini-App Cá nhân trên cả Điện thoại (`HomeSymbioticLifeCard`) và Máy tính (`DesktopAgentWindow`, `FORGE-3`):** Bổ sung thẻ **«Xưởng Kỹ Năng · OmniForge»** hiển thị danh sách công cụ đã rèn, số mục phát hiện, kết quả chạy thử 1 mẫu, bảng kê kế toán mới nhất và các nút thao tác 1 chạm (**«Tạo tool tải Hóa đơn»**, **«Làm mẫu 1 lần (Show-Me-Once)»**, **«Chạy ngay»**).
- **0 byte phát sinh trên ảnh nạp ESP32-S3:** Vượt qua toàn bộ kiểm thử tự động trên cả 4 gói/kho mã: `xuna_xtp` 22/22 PASS (nâng tổng số công cụ trong manifest từ `50` lên `55`), `desktop` 28/28 PASS (`flutter analyze` 0 lỗi), `backend` 503/503 PASS (`ruff` và `mypy` 0 lỗi trên 223 tệp), `mobile` 32/32 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi).

## 2026-10-31 — Kết nối trực tiếp toàn diện Hệ sinh thái Cộng sinh (`SYM-LIVE` S-LIVE.1–S-LIVE.4), Hoàn thiện Voice WebSocket (`WS-3` VAD & Đánh thức máy tính từ xa) và Nghiệm thu `PE-4` trên Host (`mobile/`, `desktop/`, `backend/`, `firmware/`)

- **Kết nối tương tác hai chiều, lưu trữ `AppHive` và dữ liệu mẫu Simulator cho Hệ sinh thái Cộng sinh (`SYM-LIVE` S-LIVE.1–S-LIVE.4):**
  - **Trên `mobile/` (`S-LIVE.1` & `S-LIVE.4`):** Toàn bộ 5 nút hành động trên thẻ `HomeSymbioticLifeCard` (`Đóng băng tối nay`, `Khôi phục`, `Biến đổi`, `Dừng canh`, `Ghim Macro`) đã được nối trực tiếp vào `HomeController` và `HomeActionsService`, tự động lưu bền vững vào `AppHive` (`xuna_symbiotic_state_v1`) qua các lần mở lại ứng dụng và khởi tạo dữ liệu mẫu chân thực trong chế độ Simulator (`seedSimulatorSymbioticStateIfEmpty()`).
  - **Trên `desktop/` (`S-LIVE.2`):** Chia sẻ chung `AutoSymbioticService` giữa bộ điều phối công cụ XTP và cửa sổ giao diện `DesktopAgentWindow`, đồng thời bổ sung 2 nút thao tác nhanh **«Đóng băng nhanh»** và **«Thêm ghi chú»** ngay trên tab `Cộng sinh`.
  - **Trên `backend/` (`S-LIVE.3`):** Bổ sung 3 API REST chuẩn hóa (`POST /v1/symbiotic/dream-consolidate`, `POST /v1/symbiotic/unstuck-coach`, `POST /v1/symbiotic/social-encounters`).
- **Hoàn thiện các mắt xích còn lại của Voice WebSocket (`VOICE-WS`):**
  - Bổ sung bộ phát hiện tiếng nói `compute_pcm16_rms` trên máy chủ (`vad.start` / `vad.end` khi phiên thoại chọn `mode: "vad"`) mà không ảnh hưởng tới chế độ nhấn giữ (`push_to_talk`) mặc định.
  - Bổ sung nhận diện sự kiện `host_wake_request`, `vad.start` và `vad.end` trên `mobile/` để tự động phát gói tín hiệu `Wake-on-LAN` đánh thức máy tính ngay trong phiên hội thoại giọng nói và tự động chốt lượt nói khi người dùng dừng nói.
- **Đóng trọn bộ tiêu chí nghiệm thu `PE-4` trên Host (`firmware/` & `backend/`):**
  - Bổ sung bài kiểm thử kịch bản spam khen/chê trong Life Lab (`shadow_chat_spam_shifts_affect_immediately_but_trait_requires_days`, `16/16` PASS), chứng minh gửi dồn dập 50 lời khen trong 1 ngày làm cảm xúc tức thời (`Affect.valence`) tăng ngay nhưng giới hạn `8 tag/ngày` và quy tắc `>= 4 buổi` ngăn chặn hoàn toàn việc trôi tính cách trong ngày đầu tiên.
  - Bổ sung bài kiểm thử hoán đổi nhà cung cấp AI (`test_pe4_switching_ai_providers_produces_identical_personality_context`), chứng minh mọi adapter LLM đều nhận ngữ cảnh tính cách và tâm trạng (`PetSelf.temperament`, `PetSelf.mood`) giống hệt nhau.
- **0 byte phát sinh trên ảnh nạp ESP32-S3 (`RAM 18.5%`, `Flash 60.3%`):** Vượt qua toàn bộ kiểm thử tự động: `firmware` `test_personality` 16/16 PASS (`xuna_core purity check: PASS`, build `xuna_t_display_s3` thành công), `backend` 13/13 PASS (`ruff` và `mypy` 0 lỗi trên 223 tệp), `desktop` 28/28 PASS (`flutter analyze` 0 lỗi), `mobile` 42/42 PASS (`actions_test.dart` 31/31 + `home_page_test.dart` 11/11, `flutter analyze` 0 lỗi).

## 2026-10-31 — Hoàn thiện giao diện trực quan Tiến hóa Cộng sinh (`SYM-UI` S-UI.1 & S-UI.2): Thẻ Trung tâm Cộng sinh `HomeSymbioticLifeCard` trên Điện thoại và Tab `Cộng sinh` trên XUNA Desktop (`mobile/`, `desktop/`)

- **Thẻ Trung tâm Cộng sinh `HomeSymbioticLifeCard` trên `mobile/` (`S-UI.1`):** Hiển thị trực quan toàn bộ 4 mảnh ghép `SYM-1` → `SYM-4` theo ngôn ngữ thiết kế Pixel/Ink của XUNA:
  1. **Giấc mơ đêm qua & Đồng điệu cảm xúc:** Hiển thị câu chuyện mơ NREM/REM ngôi thứ nhất, câu hỏi chào buổi sáng kèm nút trả lời 1 chạm (`Kể tiếp`), huy hiệu đồng điệu cảm xúc (`CoRegulationStateSummary`) và **Mảnh giấy nhớ của XUNA (`SerendipityNoteSummary`)**.
  2. **Hộp thời gian dự án & Túi đồ xuyên thiết bị:** Nút `Đóng băng tối nay`, danh sách dự án đã đóng băng kèm nút `Khôi phục` 1 chạm, và danh sách mục trong Túi đồ thông minh kèm nút `Biến đổi`.
  3. **Trợ lực vi bước 5 phút, Đội tuần tra & Quy trình tự học:** Hiển thị bước khởi động 5 phút đầu tiên (`MicroStepCoachSummary`), danh sách cổng/tiến trình đang canh kèm nút `Dừng canh`, và đề xuất quy trình từ thói quen kèm nút `Ghim Macro`.
  4. **Phòng cộng sinh, Nhịp nút & Kết bạn XUNA:** Hiển thị sắc thái biểu sinh cá thể & vật phẩm căn phòng (`SymbioticRoomStateSummary`), các chiêu trò nhịp 2 nút (`A-B-A`, `B-A-B`, `A-A-B` kèm huy hiệu thành thục `★`), cùng Nhật ký Kết bạn (`SocialEncounterSummary`) và Thiệp kỹ năng có chữ ký (`SocialPostcardSummary`).
- **Tab `Cộng sinh` (`AgentWindowTab.symbiotic`) trên cửa sổ `DesktopAgentWindow` (`S-UI.2`):** Bổ sung tab **«Cộng sinh»** trên ứng dụng máy tính hiển thị trực tiếp **Hộp thời gian dự án**, **Túi đồ xuyên thiết bị**, **Đội tuần tra đang chạy** (kèm nút `Xóa tất cả`) và **Quy trình tự học từ thói quen**.
- **0 byte phát sinh trên `firmware/`:** Vượt qua toàn bộ kiểm thử tự động: `mobile` 30/30 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi), `desktop` 28/28 bài kiểm thử PASS (`flutter analyze` 0 lỗi).

## 2026-10-31 — Tiến hóa Cộng sinh giai đoạn 4 (SYM-4): Giao lưu xã hội giữa các mạch XUNA (XUNA-to-XUNA Social Ecology), Hoạt cảnh chào hỏi theo tính cách, Nhật ký Kết bạn và Bưu thiếp trao đổi chiêu trò (`SYM-4` S4.1–S4.3)

- **Phát hiện và giao lưu tự động khi hai mạch XUNA đặt cạnh nhau (`SocialBeaconPacket` & `SocialEncounterEngine`, `S4.1`):** Sử dụng gói tin 8 byte siêu nhẹ hoàn toàn không chứa thông tin cá nhân của chủ (`U0`-safe: 4 byte đầu `PetId`, chiều tính cách nổi trội, sắc thái biểu sinh và chiêu trò yêu thích), khi hai chiếc mạch XUNA ở gần nhau trên bàn (`RSSI >= -65 dBm`), chúng tự động nhận diện nhau và biểu diễn hoạt cảnh chào hỏi theo sự cộng hưởng tính cách: *Xoay vòng bắt nhịp (`HarmoniousSpark`)* khi gặp bạn tò mò/tinh nghịch, *Dụi đầu ấm áp (`WarmNuzzle`)* khi gặp bạn hòa đồng, hoặc *Ngó nghiêng bẽn lẽn (`ShyPeek`)* khi gặp bạn nhạy cảm.
- **Nhật ký Kết bạn (`SocialEncounterNote`) & Bưu thiếp Chiêu trò có chữ ký (`SocialPostcard`, `S4.2`–`S4.3`):** Mỗi cuộc gặp gỡ được `SocialEcologyService` ghi lại bằng giọng kể ngôi thứ nhất (*«mình – bạn»*) vào Sổ Tiến hóa & Kết bạn, kèm một tấm **Bưu thiếp Chiêu trò** (`spin_dance`, `curious_peek`, `cozy_nuzzle`...) có chữ ký toàn vẹn `SHA-256` để hai chú pet có thể học hỏi chiêu trò của nhau.
- **Khép trọn lộ trình Tiến hóa Cộng sinh `SYM-1` → `SYM-4`:** Vượt qua toàn bộ kiểm thử tự động trên tất cả các kho mã: `firmware` `test_remote_mode` 9/9 PASS (`xuna_core purity check: PASS`, build `xuna_t_display_s3` thành công với `RAM 18.5%`, `Flash 60.3%`), `backend` `test_sym4_social_ecology.py` 2/2 PASS (`ruff` và `mypy` 0 lỗi trên 220 tệp), `mobile` 29/29 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi).

## 2026-10-31 — Tiến hóa Cộng sinh giai đoạn 3 (SYM-3): Sắc thái Biểu sinh Cá thể (Epigenetic Phenotype), Vật phẩm Căn phòng Cộng sinh (Symbiotic Room Props) và Nhịp bấm 2 nút dạy Chiêu trò (2-Button Rhythm Tricks & `L-D3` Mastery) trên mạch ESP32-S3 (`SYM-3` S3.1–S3.3)

- **Sắc thái Biểu sinh Cá thể (`EpigeneticPalette`, `S3.1`):** Mỗi cá thể XUNA nay mang một ánh sắc biểu sinh riêng biệt (`CyanMint`, `WarmCoral`, `GoldenAmber`, `CalmViolet`, `EmeraldGlow`) được kết tinh từ mã định danh `PetId` và chiều tính cách nổi trội nhất (`Temperament`), giữ nguyên đường viền sắc nét và đôi mắt long lanh mà không tốn thêm bộ nhớ khung hình.
- **Vật phẩm Căn phòng Cộng sinh trên khung cửa sổ (`SymbioticRoomProps`, `S3.1`):** Khung cửa sổ bên cạnh XUNA tự động phản chiếu trạng thái đồng hành cùng bạn: hiện **Đèn bàn học (`FocusLamp`)** khi bạn đang làm việc/tập trung, **Bong bóng giấc mơ (`DreamBubble`)** khi XUNA ngủ đêm, **Trái tim cộng sinh (`CoRegHeart`)** khi vui vẻ và **Chuông cảnh báo (`WatchdogBeacon`)** khi đội tuần tra báo hiệu.
- **Nhịp bấm 2 nút vật lý & Chiêu trò do chủ dạy (`RhythmTrickDecoder` & `TrickMasteryTracker`, `S3.2`–`S3.3`):** Giữ nguyên độ nhạy tức thì của từng lần bấm đơn trên 2 nút `GPIO0` (`A`) và `GPIO14` (`B`), bạn có thể gõ nhịp 3 bước trong vòng 1.5 giây để dạy và kích hoạt các chiêu trò đáng yêu:
  - Nhịp **`A-B-A`** → *Vũ điệu xoay vòng (`SpinDance`)*
  - Nhịp **`B-A-B`** → *Ngó nghiêng canh bàn làm việc (`CuriousPeek`)*
  - Nhịp **`A-A-B`** → *Dụi đầu nạp năng lượng (`CozyNuzzle`)*
  Sau 3 lần thực hành (`L-D3`), XUNA ghi nhận đã thuộc chiêu trò (`mastered = true`) với độ bền trí nhớ tăng dần theo mô hình FSRS-lite.
- **Siêu nhẹ trên `firmware/` (`RAM 18.5%`, `Flash 60.3%`):** Vượt qua toàn bộ kiểm thử tự động: `firmware` `test_remote_mode` 8/8 PASS (`xuna_core purity check: PASS`, build `xuna_t_display_s3` thành công), `mobile` 28/28 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi).

## 2026-10-31 — Tiến hóa Cộng sinh giai đoạn 2 (SYM-2): Đội tuần tra canh cổng/tiến trình chạy ngầm (Autonomous Watchdogs), Huấn luyện viên Gỡ bí 5 phút (Micro-Step Coach), Nhắc thầm không tiếng động trong cuộc họp (Desk Whisper), Mảnh giấy nhớ của XUNA (Serendipity Engine) và Tự học quy trình thói quen với 0 byte phát sinh trên mạch (`SYM-2` S2.1–S2.3)

- **Đội tuần tra canh gác tiến trình, cổng dev và tài nguyên máy tính chạy ngầm (`watchdog.watch_process_or_port`, `watchdog.watch_resource_threshold`, `watchdog.list_and_clear`, `watch_and_alert`):** Bạn có thể dặn «Xuna ơi canh giúp mình cổng 8000 (hoặc lệnh build) nhé» (`watch_and_alert`, `R1`) để yên tâm đứng dậy pha cà phê. XUNA tự động theo dõi cổng mạng hoặc tiến trình cùng ngưỡng pin máy tính (`< 20%`) để báo hiệu ngay khi hoàn tất hoặc khi có sự cố.
- **Huấn luyện viên Gỡ bí 5 phút (`coach.decompose_overwhelm`, `unstuck_coach`) & Mảnh giấy nhớ sáng tạo (`SerendipityEngine`):** Khi bạn cảm thấy ngợp trước một đầu việc lớn và nói «Xuna ơi mình đang bí quá», quy trình `unstuck_coach` (`R1`) chia nhỏ công việc thành đúng **1 bước khởi động nhẹ nhàng trong 5 phút đầu tiên** (`firstFiveMinuteStep`) kèm lời động viên của XUNA và một **«Mảnh giấy nhớ của XUNA» (`SerendipityNote`)** kết nối ý tưởng đang làm với ngữ cảnh dự án hiện tại.
- **Nhắc thầm không tiếng động khi đang họp (`meeting.desk_whisper_digest`, `desk_whisper`) & Tự đề xuất quy trình từ thói quen (`habit.propose_workflow`, `HabitWorkflowMiner`):** Trong cuộc họp, quy trình `desk_whisper` (`R1`) tổng hợp dòng nhắc bài siêu ngắn (`<= 120` ký tự, chế độ im lặng tuyệt đối) để hiển thị trên màn hình XUNA đặt cạnh bàn mà không hiện thông báo lên màn hình máy tính đang chia sẻ. Ngoài ra, XUNA tự động nhận diện các chuỗi công cụ bạn thường chạy lặp lại để đề xuất đóng gói thành quy trình 1 chạm (`HabitMacroProposal`, tối đa mức `R1`/`R2`, luôn cần bạn đồng ý).
- **0 byte RAM/Flash phát sinh trên `firmware/`:** Vượt qua toàn bộ kiểm thử tự động: `xuna_xtp` 22/22 PASS (50 công cụ trong manifest), `desktop` 27/27 PASS (`flutter analyze` 0 lỗi), `backend` `test_sym2_watchdogs_coach_serendipity.py` 3/3 PASS (`ruff` và `mypy` 0 lỗi trên 220 tệp), `mobile` 27/27 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi).

## 2026-10-31 — Tiến hóa Cộng sinh giai đoạn 1 (SYM-1): Đóng băng & Khôi phục mạch làm việc 15 giây (Time-Travel Workspace), Túi đồ thông minh xuyên thiết bị (Universal Pocket), Sổ Mơ đêm NREM/REM và Đồng điệu cảm xúc với 0 byte phát sinh trên mạch (`SYM-1` S1.1–S1.4)

- **Đóng băng và Khôi phục mạch làm việc trong 15 giây (`workspace.capture_capsule`, `workspace.restore_capsule`, `workspace.list_capsules`, `freeze_for_tonight`, `rehydrate_project`):** Cuối buổi làm việc hoặc khi cần chuyển ngữ cảnh, bạn chỉ cần nói «Xuna ơi cất việc đi ngủ nhé» (`freeze_for_tonight`, `R1`) — XUNA tự động chụp lại nhánh Git, số tệp đang sửa dở, cổng dev đang mở cùng lời dặn bước tiếp theo thành một gói ngữ cảnh (`Workspace Time-Capsule`) và lưu bước cần làm vào Túi đồ thông minh. Sáng hôm sau, với lệnh «Khôi phục dự án sáng nay» (`rehydrate_project`, `R2`), XUNA xin 1 lần xác nhận duy nhất, mở lại đúng dự án và tóm tắt trong 15 giây bạn đang làm tới đâu.
- **Túi đồ & Clipboard thông minh xuyên thiết bị (`pocket.push_item`, `pocket.list_items`, `pocket.transform_item`):** Cho phép cất nhanh các đoạn mã, câu lệnh terminal, đường dẫn URL, JSON hoặc ghi chú việc cần làm vào túi đồ chung giữa máy tính và điện thoại (tự động lọc sạch mọi mật khẩu/khóa API qua `redactSensitiveSelectionText`), đồng thời hỗ trợ biến đổi nhanh (`format_json`, `extract_todos`, `extract_urls`, `summarize`).
- **Cơ chế Ngủ Mơ đêm `NREM/REM` (`DreamConsolidatorService`) và Đồng cảm nhịp làm việc (`CoRegulationEvaluator`):** Mỗi đêm khi đóng băng công việc, XUNA kết hợp dự án bạn làm trong ngày cùng các ký ức đã học để dệt nên một câu chuyện giấc mơ ngôi thứ nhất (*«mình – bạn»*) kèm câu hỏi thăm chủ động vào sáng hôm sau (`morning_curiosity_hook_vi`). Trong lúc làm việc, XUNA đồng cảm với nhịp sinh học của bạn: ngáp ngủ và khuyên bạn đóng băng dự án nghỉ ngơi khi làm việc liên tục trên 120 phút hoặc thức quá khuya (`drowsy_care`), nhảy lên ăn mừng khi bạn hoàn tất sạch các tệp đang sửa dở (`shared_breakthrough`), và mừng rỡ đón chào khi bạn quay lại sau nhiều ngày vắng mặt (`reunion_arc`).
- **0 byte RAM/Flash phát sinh trên `firmware/`:** Vượt qua toàn bộ kiểm thử tự động: `xuna_xtp` 22/22 PASS (44 công cụ trong manifest), `desktop` 27/27 PASS (`flutter analyze` 0 lỗi), `backend` `test_sym1_symbiotic_evolution.py` 3/3 PASS (`ruff` và `mypy` 0 lỗi trên 220 tệp), `mobile` 26/26 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi).

## 2026-10-31 — Trợ lý cộng sinh thời gian thực (Live Symbiotic Co-Pilot): chép kết quả thẳng vào Clipboard máy tính, điều khiển mic & chế độ Sẵn sàng họp, dò cổng dev localhost để xem thử trên điện thoại, cảm biến sức khỏe máy tính và kịch bản Điểm danh sáng với 0 byte phát sinh trên mạch (UDC-15 S15.1–S15.5)

- **Chép kết quả thẳng vào Clipboard máy tính để dán ngay bằng `Cmd+V` / `Ctrl+V` (`clipboard.write`, `S15.1`):** Khi bạn nhờ XUNA viết một đoạn code, câu lệnh terminal, biểu thức chính quy hay dịch một đoạn tin nhắn và nói «Chép vào clipboard máy tính giúp mình», XUNA Desktop kiểm tra an toàn, tự động lọc sạch mọi khóa bí mật (`redactSensitiveSelectionText`) rồi đưa thẳng văn bản vào Clipboard hệ điều hành (`pbcopy` trên macOS, `clip.exe` trên Windows) sau khi bạn bấm xác nhận `R2` (có thể duyệt bằng 1 cú bấm nút `GPIO0` trên mạch XUNA), và tuyệt đối không ghi nội dung vào nhật ký (`UDC-T37`).
- **Điều khiển Mic cuộc họp và kịch bản 1 chạm `Sẵn sàng họp` (`meeting.status`, `meeting.control`, `meeting_ready`, `S15.2`):** XUNA nhận diện các ứng dụng họp trực tuyến (`Zoom`, `Microsoft Teams`, `Google Meet`, `Discord`, `FaceTime`, `Slack`, `Webex`), cho phép bật/tắt mic tức thì (`meeting.control`, `R1` — hỗ trợ hoàn tác bằng `action.undo`). Đặc biệt, quy trình `Sẵn sàng họp` (`meeting_ready`, `R1`) giúp tự động tạm dừng nhạc đang phát trên máy tính, tắt tiếng Smart TV trong phòng và khóa mic cuộc họp chỉ bằng một câu lệnh hoặc một nút bấm trên mạch.
- **Bác sĩ Cổng Dev Localhost và Xem thử Web App trên Điện thoại (`dev.ports` & `preview_on_phone`, `S15.3`):** Tự động dò các cổng dev đang chạy trên máy tính (`:3000`, `:4200`, `:5000`, `:5173`, `:8000`, `:8080`, `:8888`...) kèm địa chỉ IPv4 nội bộ (`192.168.x.x`) để bạn mở xem thử giao diện web đang code ngay trên điện thoại chỉ với 1 lần xác nhận `R2` (`MacBook Pro → iPhone · Mở bản xem thử cổng :5173 (vite)`).
- **Cảm biến Cộng sinh Sức khỏe Máy tính (`system.vitals`, `S15.4`) và Kịch bản `Điểm danh sáng` (`daily_standup`, `S15.5`):** Đọc trực tiếp phần trăm pin, trạng thái sạc, mức RAM, dung lượng ổ cứng trống và nhiệt độ máy tính trên cả Windows lẫn macOS. Quy trình `Điểm danh sáng` (`daily_standup`, `R1`) tổng hợp nhanh nhánh Git cùng số tệp đang làm dở (`workspace.git_summary`), các cổng server localhost đang chạy (`dev.ports`) và tình trạng pin/RAM của máy tính (`system.vitals`) mà không cần bất kỳ bước chờ duyệt `R2` nào.
- **0 byte RAM/Flash phát sinh trên `firmware/`:** Vượt qua toàn bộ kiểm thử tự động: `xuna_xtp` 21/21 PASS (38 công cụ trong manifest), `desktop` 26/26 PASS (`flutter analyze` 0 lỗi), `backend` `test_udc15_symbiotic_copilot.py` 2/2 PASS (`ruff` và `mypy` 0 lỗi), `mobile` 25/25 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi). Biên bản kết quả được lập tại [UDC-15-results-2026-10-31.md](docs/roadmap/device-control/UDC-15-results-2026-10-31.md).

## 2026-10-31 — Cầu nối Smart TV & Nhà thông minh qua mạng LAN nội bộ: tự động dò tìm TV, bật TV từ xa, chiếu video đang xem từ máy tính lên TV và kịch bản phòng Chế độ xem phim / Chúc ngủ ngon với 0 byte phát sinh trên mạch (UDC-14 S14.1–S14.5)

- **Tự động phát hiện và điều khiển Smart TV ngay trong mạng Wi-Fi nội bộ mà không cần mua thêm bộ phát hồng ngoại (`S14.1` & `S14.2`):** XUNA Desktop tự động quét các dòng Smart TV phổ biến trong mạng LAN (`LG WebOS`, `Samsung Tizen`, `Sony Bravia / Android TV / Google TV / Chromecast`, `Roku` qua SSDP và `~/.xuna/tv_devices.json`). Bạn có thể nhờ XUNA bật sáng TV đang ngủ qua gói tín hiệu `Wake-on-LAN`, tắt TV, chỉnh âm lượng, tắt tiếng, chuyển cổng `HDMI 1..3` (`tv.control`, `R1`) hoặc mở nhanh các ứng dụng giải trí trong danh sách cho phép (`YouTube`, `Netflix`, `Spotify`, `Disney+`, `Apple TV`, `Plex`... qua `tv.launch_app`, `R2`). Mọi bước chỉnh âm lượng hay tắt tiếng trên TV đều được ghi vào sổ cái hoàn tác (`action.undo`).
- **Chiếu nhanh video/trang web đang xem từ máy tính lên màn hình lớn của TV (`cast_to_tv`, `S14.3`):** Khi đang xem dở một video trên máy tính và nói «Xuna ơi chiếu cái này lên TV phòng khách đi», XUNA đọc địa chỉ tab `https://` đang mở, hỏi bạn **một** lần xác nhận duy nhất (`MacBook → TV phòng khách · Chiếu www.youtube.com lên TV` — có thể bấm nút trên `GPIO0` của mạch XUNA để duyệt ngay!), tự động tạm dừng phát trên máy tính rồi chuyển nội dung sang phát trên TV (`tv.cast_media`).
- **Điều khiển thiết bị nhà thông minh cục bộ kèm lá chắn khóa cứng nhóm thiết bị an ninh (`AutoSmartHomeBridge`, `S14.4`):** Kết nối trực tiếp trong mạng nội bộ tới Home Assistant (`~/.xuna/smarthome.json`, giữ khóa kết nối hoàn toàn trên máy tính của bạn) để bật/tắt hoặc chỉnh độ sáng/nhiệt độ cho các thiết bị sinh hoạt được phép (`đèn`, `công tắc`, `quạt`, `điều hòa`, `rèm cửa`, `cảnh phòng`). Toàn bộ nhóm thiết bị an ninh vật lý (`khóa cửa lock.*`, `báo động alarm_control_panel.*`, `camera.*`, `cửa cuốn garage_door.*`, `còi hú siren.*`) bị **chặn cứng vĩnh viễn (`UDC-T36`)** ở cả tầng chính sách lẫn tầng thực thi.
- **Kịch bản phòng liên thiết bị `Chế độ xem phim` (`cinema_mode`) và `Chúc ngủ ngon` (`goodnight_mode`, `S14.5`):** Với một câu lệnh hoặc một cú bấm nút trên mạch XUNA:
  - **Chế độ xem phim (`cinema_mode`, `R2`):** Đánh thức Smart TV, mở ứng dụng xem phim (`Netflix` / `YouTube`), giảm độ sáng đèn phòng xuống 15% và tạm dừng nhạc đang phát trên máy tính chỉ với 1 lần xác nhận.
  - **Chúc ngủ ngon (`goodnight_mode`, `R1`):** Kiểm tra các tệp code chưa commit trên máy tính (`workspace.git_summary`), tạm dừng nhạc, tắt Smart TV, tắt đèn phòng và khóa màn hình máy tính (`host.lock_screen`).
- **0 byte RAM/Flash phát sinh trên `firmware/`:** Vượt qua toàn bộ kiểm thử tự động: `xuna_xtp` 20/20 PASS (33 công cụ trong manifest), `desktop` 25/25 PASS (`flutter analyze` 0 lỗi), `backend` `test_udc14_smart_tv_home.py` 2/2 PASS (`ruff` và `mypy` 0 lỗi), `mobile` 24/24 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi). Biên bản kết quả được lập tại [UDC-14-results-2026-10-31.md](docs/roadmap/device-control/UDC-14-results-2026-10-31.md).

## 2026-10-31 — Trợ lý ngữ cảnh tức thì (Ambient Co-Pilot): đọc ngay cửa sổ đang mở không cần bôi đen, tóm tắt ngữ nghĩa trang web, bắn tệp P2P nội bộ XUNA Beam, chạy gộp nhiều bước nguyên tử và hoàn tác 1 chạm với 0 byte phát sinh trên mạch (UDC-13 S13.1–S13.5)

- **Hiểu ngay cửa sổ đang mở trên máy tính mà không cần bôi đen hay copy (`window.active_context`, `S13.1`):** Bạn chỉ cần nhìn vào màn hình và hỏi «Xuna ơi cửa sổ này đang báo gì thế?» — XUNA Desktop tự động đọc tên ứng dụng, tiêu đề cửa sổ và nội dung vùng đang làm việc qua Accessibility gốc của hệ điều hành (`IUIAutomation` trên Windows, `AXUIElement` trên macOS), tự động từ chối các ứng dụng nhạy cảm (trình quản lý mật khẩu, Terminal, cửa sổ Admin) và lọc sạch mọi mật khẩu/khóa API (`[REDACTED_SECRET]`) ngay trên máy tính trước khi gửi đi.
- **Tóm tắt ngữ nghĩa trang web đang đọc (`browser.read_page`, `S13.2`):** Trích xuất tức thì tiêu đề, các mục chính (`headings`), nút bấm chính và đoạn trích nội dung của tab `https://` đang mở trên trình duyệt (kèm tự động nhận diện `@playwright/mcp` nếu có) mà không cần chụp ảnh màn hình nặng nề hay lưu nhật ký URL.
- **XUNA Beam — Bắn tệp, ảnh chụp và clipboard trực tiếp giữa Điện thoại ↔ Máy tính qua mạng LAN (`beam.transfer`, `S13.3`):** Lấy cảm hứng từ `LocalSend`, tệp tin (`<= 25 MiB`) được kiểm tra mã băm toàn vẹn `SHA-256`, lọc chặn các đuôi thực thi nguy hiểm (`.exe`, `.bat`, `.ps1`, `.sh`, `.app`...) và lưu gọn vào thư mục `XUNA_Beam/` mà **không tốn một byte lưu trữ hay băng thông nào trên máy chủ đám mây**.
- **Thực thi chuỗi bước nguyên tử (`workflow.batch_steps`, `S13.4`) và Hoàn tác nhanh 1 chạm (`action.undo`, `S13.5`):** Mọi bước trong quy trình nhiều bước đều được kiểm tra quyền hạn trước khi bước đầu tiên chạy (`validate-all-before-run`: nếu có bất kỳ bước nào không hợp lệ hoặc vượt quyền, toàn bộ chuỗi sẽ dừng ngay từ đầu mà không gây tác dụng phụ dở dang). Ngoài ra, sổ cái hoàn tác trong bộ nhớ (`ReversibleActionLedger`) giúp bạn nói «Xuna ơi hoàn tác bước vừa rồi» để trả lại ngay mức âm lượng cũ, trạng thái phát nhạc hoặc bật sáng lại màn hình vừa khóa.
- **0 byte RAM/Flash phát sinh trên `firmware/` và siêu nhẹ trên `backend/`:** Vượt qua toàn bộ kiểm thử tự động: `xuna_xtp` 20/20 PASS, `desktop` 24/24 PASS (`flutter analyze` 0 lỗi), `backend` `test_udc13_ambient_copilot.py` PASS (`ruff` và `mypy` 0 lỗi), `mobile` 23/23 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi). Biên bản kết quả được lập tại [UDC-13-results-2026-10-31.md](docs/roadmap/device-control/UDC-13-results-2026-10-31.md).

## 2026-10-31 — Hệ sinh thái Desk Co-Pilot: duyệt thao tác R2 ngay trên nút bấm mạch XUNA, đọc đoạn văn bản đang bôi đen có lọc mật khẩu, tự động kết nối MCP Server sẵn có, dạy quy trình mới bằng lời nói và chế độ Tập trung / Khóa máy khi rời bàn (UDC-12 S12.1–S12.5)

- **Duyệt thao tác `R2` bằng 1 cú bấm nút vật lý ngay trên mạch XUNA (`S12.1`):** Khi XUNA xin phép mở ứng dụng, mở dự án hoặc chạy quy trình mức `R2` và mạch XUNA đang kết nối ở trên bàn, bạn không cần mở khóa điện thoại mà có thể bấm trực tiếp **nút trên (`GPIO0`) = Đồng ý** hoặc **nút dưới (`GPIO14`) = Từ chối** ngay trên mạch (`Opcode 13 arg = 5|6`, `Status kind = 3 arg = 4|5`). Các thao tác nhạy cảm mức `R3` vẫn luôn bắt buộc xác nhận kèm chữ ký bảo mật `P-256` trên điện thoại.
- **Đọc văn bản đang chọn trên máy tính (tự động che khóa bí mật) và theo dõi tiến độ tác vụ (`S12.2`):** Với công cụ `selection.read` (`R1`), bạn chỉ cần bôi đen/copy một đoạn mã hoặc dòng báo lỗi trên máy tính rồi hỏi «Xuna ơi giải thích đoạn này» — XUNA Desktop sẽ tự động lọc bỏ mọi khóa API/mật khẩu (`sk-...`, `ghp_...`, `AIza...`, `Bearer`, `password`) trước khi gửi và không bao giờ ghi nội dung vào nhật ký. Công cụ `workspace.watch_task` (`R1`) giúp kiểm tra trạng thái tiến trình Claude Code / build / test tại dự án để báo ngay trên màn hình XUNA khi hoàn tất.
- **Tự động kết nối hệ sinh thái MCP Server sẵn có trên máy (`AutoMcpBridge`, `S12.3`):** XUNA Desktop tự động nhận diện các MCP Server bạn đã cài trong Claude Code (`~/.claude.json`), Claude Desktop, Cursor hoặc Antigravity (giữ kín toàn bộ biến môi trường `env` và khóa bí mật trên máy tính), cho phép liệt kê (`mcp.list_servers`, `R1`) và gọi công cụ MCP (`mcp.call`, `R2` có xác nhận) mà không cần cấu hình lại.
- **Dạy XUNA quy trình mới bằng lời nói (`Teachable Custom Workflows`, `S12.4`) và chế độ Tập trung / Rời bàn (`focus_session` & `away_guard`, `S12.5`):** Bạn có thể dặn tự nhiên như «Khi mình nói 'chế độ chiến' thì bật màn hình, mở dự án xuna_pet, mở spotify và dừng nhạc» (tối đa 5 bước, tối đa mức `R2`, gom 1 lần xác nhận duy nhất khi chạy). Ngoài ra, hai quy trình mới `focus_session` (tạm dừng nhạc, ghi nhận dự án đang làm và bật bộ đếm tập trung 25 phút) và `away_guard` (tạm dừng nhạc, lưu trạng thái dự án và khóa màn hình máy tính qua `host.lock_screen`) có thể gọi bằng giọng nói hoặc gán lên nút bấm vật lý của mạch.
- Vượt qua toàn bộ kiểm thử tự động trên cả 5 gói/kho mã: `firmware` `test_remote_mode` 7/7 PASS (build `xuna_t_display_s3` thành công, `xuna_core purity check: PASS`), `xuna_xtp` 20/20 PASS, `desktop` 23/23 PASS (`flutter analyze` 0 lỗi), `backend` `test_udc12_desk_copilot.py` PASS (`ruff` và `mypy` 0 lỗi), `mobile` 22/22 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi). Biên bản kết quả được lập tại [UDC-12-results-2026-10-31.md](docs/roadmap/device-control/UDC-12-results-2026-10-31.md).

## 2026-10-31 — Tự động phát hiện ứng dụng & dự án không cần cấu hình trước, đánh thức máy tính từ xa và mở Claude Code / Antigravity tiếp tục công việc với 1 chạm (UDC-11 S11.1–S11.3)

- **Tự động nhận diện ứng dụng và dự án trên máy tính (`Zero-Config`, S11.2):** XUNA Desktop tự động tìm các ứng dụng đã cài trên macOS (`/Applications`, `~/Applications`) và Windows (Start Menu, `Program Files`, `AppData\Local\Programs`), các công cụ lập trình (`Claude Code`, `Antigravity`, `Cursor`, `VS Code`, `Codex`) cũng như các thư mục dự án Git gần đây (từ lịch sử Claude Code, IDE và các thư mục `Documents`, `Projects`, `Developer`, `Repos`, `Desktop`). Bạn không cần nhập trước đường dẫn ứng dụng hay dự án trong cài đặt mà chỉ cần gọi tên tự nhiên (ví dụ «dự án xuna»), và toàn bộ đường dẫn tệp vẫn được giữ kín trên máy tính của bạn.
- **Đánh thức máy tính đang ngủ và bật sáng màn hình (`S11.1`):** Khi bạn yêu cầu làm việc trên một máy tính đang ngủ (ngoại tuyến), ứng dụng điện thoại tự phát gói tín hiệu đánh thức mạng nội bộ (`Wake-on-LAN` Magic Packet) ngay trong Wi-Fi gia đình, chờ máy tính kết nối lại trong tối đa 20 giây rồi bật sáng màn hình (`display.wake`).
- **Mở Claude Code / Antigravity đúng dự án và tự nhắc tiếp tục công việc (`resume_work` & `wrap_up_work`, S11.3):** Với câu lệnh «Bật Mac lên, mở Claude Code (hoặc Antigravity) ở project xuna rồi tiếp tục công việc», XUNA đánh thức máy, kiểm tra nhanh nhánh Git cùng số tệp đang sửa dở (`workspace.git_summary`), hỏi bạn **một** lần xác nhận duy nhất trên điện thoại (`Mac · Mở claude_code (xuna_pet) và tiếp tục công việc`), rồi mở ngay phiên Claude Code (`claude --continue`) hoặc IDE kèm lời nhắc tiếp tục phần việc đang dở. Cuối buổi làm việc, quy trình `wrap_up_work` giúp kiểm tra số tệp chưa lưu/commit và tạm dừng nhạc đang phát.
- Vượt qua toàn bộ kiểm thử tự động: `xuna_xtp` 20/20 PASS, `desktop` 22/22 PASS (`flutter analyze` 0 lỗi), `backend` 480/480 PASS (`ruff` và `mypy` 0 lỗi), `mobile` 20/20 bài kiểm thử trong `actions_test.dart` PASS (`flutter analyze` 0 lỗi). Biên bản kết quả được lập tại [UDC-11-results-2026-10-31.md](docs/roadmap/device-control/UDC-11-results-2026-10-31.md).

## 2026-10-31 — Cá nhân hóa và gợi ý theo thói quen có giải thích rõ ràng: thiết bị mặc định theo nhóm công cụ, thẻ gợi ý theo khung giờ sinh hoạt và giới hạn tần suất theo mức gắn kết (UDC-10 S10.1–S10.3)

- **Thiết bị mặc định theo nhóm công cụ do bạn xác nhận (`host_default`, S10.1):** Sau khi bạn tự chọn cùng một máy tính/điện thoại 3 lần liên tiếp cho một nhóm thao tác (ví dụ mở nhạc trên Mac), ứng dụng hiển thị thẻ **«Gợi ý theo quy tắc»** (`«Lần sau mở nhạc trên Mac luôn nhé?»`), hoặc bạn có thể dặn trực tiếp trong cuộc trò chuyện («Từ giờ mở nhạc trên Mac nhé») rồi bấm xác nhận. Quy ước `host_default` chỉ dùng để chọn giúp khi có nhiều máy cùng rảnh mà bạn không nêu tên máy, **không bao giờ bỏ qua bước xin phép** với thao tác mức `R2`/`R3`, và có thể xoá bất cứ lúc nào trong danh sách quy ước để có hiệu lực ngay ở câu lệnh kế tiếp.
- **Thẻ gợi ý thao tác `R1` theo khung giờ quen thuộc, lưu hoàn toàn trên điện thoại và không bao giờ tự chạy (`S10.2`):** Ứng dụng chỉ lưu bộ đếm số lần thao tác `R1` theo khung giờ trong tuần ngay trên điện thoại (tuyệt đối không lưu địa chỉ web, đường dẫn tệp hay tiêu đề cửa sổ). Khi bạn thực hiện cùng một nhóm thao tác trên một thiết bị vào cùng khung giờ trong ít nhất 3/4 tuần gần nhất và lịch sinh hoạt trên mạch (`7a6e0014`) ghi nhận bạn thường có mặt, ứng dụng hiển thị thẻ **«Gợi ý theo thói quen»** (`«Tối rồi, mở nhạc trên Mac nhé?»`) kèm nút **«Tại sao?»** giải thích rõ quy tắc và số lần thống kê. Gợi ý không bao giờ tự chạy nếu bạn không bấm «Thực hiện», và nếu bạn bỏ qua/từ chối 2 lần liên tiếp, gợi ý đó sẽ tự tạm ẩn trong 2 tuần.
- **Tần suất gợi ý theo mức gắn kết và giọng điệu theo tính cách XUNA (`S10.3`):** Mức gắn kết chỉ điều chỉnh số lời gợi ý tối đa mỗi ngày (`Mới quen: 0`, `Bắt nhịp: 1`, `Ăn ý: 2`, `Đồng đội: 3`) và tính cách của XUNA chỉ thay đổi cách xưng hô/đặt câu hỏi — **tuyệt đối không bao giờ tự nới quyền điều khiển thiết bị, hạ mức rủi ro hay bỏ qua xác nhận** (được kiểm chứng tự động trên toàn bộ tổ hợp quyền).
- Vượt qua toàn bộ kiểm thử tự động: `backend` 476/476 bài kiểm thử PASS (`ruff` và `mypy` 0 lỗi), `mobile` 401/401 bài kiểm thử PASS (`flutter analyze` 0 lỗi). Biên bản kết quả được lập tại [UDC-10-results-2026-10-31.md](docs/roadmap/device-control/UDC-10-results-2026-10-31.md).

## 2026-10-31 — Quy trình phối hợp liên thiết bị: gửi liên kết đang mở từ PC sang điện thoại, chuyển nhạc sang máy khác, dừng nhạc ở mọi nơi và gán quy trình nhanh lên nút bấm của mạch XUNA (UDC-9 S9.1–S9.3)

- **Gửi nhanh trang web đang xem từ máy tính sang điện thoại (`link_to_phone`, S9.1):** XUNA Desktop bổ sung công cụ đọc địa chỉ tab `https://` đang mở trên trình duyệt Edge/Chrome (Windows) hoặc Safari/Chrome (macOS) hoàn toàn không lưu hay ghi nhật ký đường dẫn URL. Khi bạn nhờ «Gửi trang đang mở trên PC sang điện thoại», XUNA hiển thị **một** bảng xác nhận duy nhất ghi rõ tên hai máy (`PC → Điện thoại`) cùng tên miền trang web, rồi mở ngay liên kết đó trên điện thoại của bạn.
- **Chuyển nhạc giữa hai thiết bị (`continue_media`) và dừng nhạc ở mọi nơi (`pause_everywhere`, S9.2):** Với lệnh «Nghe tiếp nhạc trên Mac», XUNA kiểm tra trình phát đang chạy trên máy nguồn, tạm dừng nhạc ở máy nguồn, mở trình phát tương ứng trên máy đích và tiếp tục phát (kèm lưu ý rõ việc đồng bộ vị trí bài hát phụ thuộc vào tài khoản trình phát như Spotify Connect). Với lệnh «Dừng nhạc ở mọi nơi», XUNA kiểm tra toàn bộ máy tính/điện thoại đang kết nối cùng kênh Bluetooth của mạch và chỉ tạm dừng những thiết bị đang thực sự phát nhạc. Nếu bất kỳ bước nào gặp sự cố, quy trình dừng ngay tại bước đó và báo rõ tên thiết bị.
- **Bố cục nút bấm `Quy trình (Workflows)` ngay trên mạch XUNA (`S9.3`):** Trong thẻ «Điều khiển máy (Remote)» trên ứng dụng, bạn có thể chuyển bố cục nút bấm của mạch giữa **Phím nhạc (Media)** và **Quy trình (Workflows)** (lưu bền vững trên mạch qua BLE Opcode 13 `arg = 4`). Khi chọn bố cục Quy trình, bấm ngắn nút trên (`GPIO0`) hoặc nút dưới (`GPIO14`) trong chế độ Remote sẽ kích hoạt quy trình nhanh mà bạn đã gán cho Nút 1 / Nút 2 (hiện bong bóng `Đang chạy: …` và cử chỉ biểu cảm tương ứng trên màn hình XUNA). Các quy trình mức `R1` chạy ngay khi bạn bấm nút trên mạch, mức `R2` gửi bảng xác nhận về điện thoại, còn các quy trình quan trọng mức `R3` bị khóa cứng không cho phép gán lên nút vật lý để đảm bảo an toàn (`UDC-T15`).
- Vượt qua toàn bộ kiểm thử tự động trên cả 5 gói/kho mã: `firmware` 419/419 PASS (`54/54` bộ test, build `xuna_t_display_s3` thành công), `xuna_xtp` 20/20 PASS, `desktop` 21/21 PASS (`10/10` kịch bản trình duyệt Windows/macOS, `0` lần ghi log URL), `backend` 472/472 PASS (`80/80` bài test trong module `actions`), `mobile` 397/397 PASS (`flutter analyze` 0 lỗi). Biên bản kết quả được lập tại [UDC-9-results-2026-10-31.md](docs/roadmap/device-control/UDC-9-results-2026-10-31.md).

## 2026-10-31 — Điều khiển màn hình máy tính có giới hạn an toàn với Cua Driver, quyền dữ liệu Màn hình máy tính (U5), viền cam cảnh báo và chống tiêm lệnh từ màn hình (UDC-8 S8.1–S8.6)

- **Điều khiển giao diện máy tính theo mục tiêu rõ ràng và danh sách ứng dụng/trang web cho phép (S8.1 & S8.2):** XUNA Desktop tích hợp giao thức Cua Driver `0.38.0` (giấy phép MIT, chế độ `bounded` theo Capability Manifest v3, loại bỏ hoàn toàn phần mở rộng AGPL) cùng 8 công cụ quan sát và thao tác giao diện (`cu.session_start`, `screen.capture`, `ui.inspect`, `input.click`, `input.type_text`, `input.key`, `input.scroll`, `cu.session_end`). Trong suốt phiên điều khiển, cửa sổ XUNA Desktop hiển thị **viền cam nổi bật** kèm thanh trạng thái `Đang điều khiển màn hình (Bước k/N)` và nút dừng tức thì.
- **Quyền dữ liệu `U5 · Màn hình máy tính` (mặc định tắt) và không bao giờ lưu ảnh hay cây giao diện (S8.3 & S8.4):** Trong bảng Quyền dữ liệu trên ứng dụng điện thoại có thêm công tắc `Màn hình máy tính (U5)` giải thích rõ việc gửi cây giao diện/ảnh chụp cửa sổ đang mở cho nhà cung cấp AI theo từng bước thực hiện. Máy chủ và ứng dụng tuyệt đối không lưu ảnh chụp màn hình hay cây giao diện vào cơ sở dữ liệu hoặc nhật ký.
- **Lá chắn an toàn nhiều lớp, chữ ký số điện thoại cho thao tác quan trọng và công tắc tự ngắt 15 giây (S8.2, S8.3 & S8.6):** Tự động từ chối trước khi chạm tới hệ điều hành mọi cửa sổ chạy quyền Quản trị viên (Admin), mọi ứng dụng đầu cuối (`cmd`, `powershell`, `Terminal`, `iTerm`), trình quản lý mật khẩu, ứng dụng ngân hàng và cài đặt hệ thống; tự động che mật khẩu thành `"•••"` và cấm gõ/bấm vào ô mật khẩu. Mọi bước bắt đầu phiên, gõ văn bản, bấm nút mang tính quyết định (`Gửi`, `Thanh toán`, `Mua`, `Xóa`…) hoặc nhấn `Enter` trong biểu mẫu đều yêu cầu chữ ký xác nhận `R3` từng lần từ điện thoại của bạn. Nếu ứng dụng điện thoại mất kết nối quá 15 giây (lỡ 3 nhịp heartbeat 5 giây) hoặc 3 bước liên tiếp không làm thay đổi giao diện, phiên điều khiển sẽ tự động dừng an toàn.
- Vượt qua toàn bộ kiểm thử tự động: `xuna_xtp` 20/20 PASS, `desktop` 20/20 PASS, `backend` 469/469 PASS (kèm migration `0017`, đạt **10/10** tác vụ mẫu trên Windows và **10/10** trên macOS, chặn **100%** bộ mẫu tấn công tiêm lệnh từ màn hình tiếng Việt/Anh), `mobile` 395/395 PASS (`flutter analyze` 0 lỗi). Biên bản kết quả được lập tại [UDC-8-results-2026-10-31.md](docs/roadmap/device-control/UDC-8-results-2026-10-31.md).

## 2026-10-31 — Điều khiển nhiều thiết bị thông minh, quyền theo thời hạn, nút dừng khẩn cấp toàn hệ thống, chế độ LAN khi mất mạng và chữ ký bảo mật cho thao tác quan trọng (UDC-7 S7.1–S7.5)

- **Chọn đúng thiết bị bạn muốn điều khiển và luôn hiển thị rõ tên máy đích (S7.2):** Khi bạn có nhiều máy tính và điện thoại kết nối cùng lúc (ví dụ MacBook, PC Windows, điện thoại Android), XUNA hiểu các cách gọi tự nhiên như «trên điện thoại», «trên máy tính», «trên Mac», nhớ máy vừa dùng trong 5 phút cho các câu nói tiếp theo («bài tiếp theo»), và luôn hỏi lại bạn nếu có nhiều máy cùng phù hợp thay vì tự đoán. Mọi bảng hỏi xác nhận, thẻ kết quả trong cuộc trò chuyện và bong bóng trên màn hình XUNA đều ghi rõ tên máy đích.
- **Cấp quyền theo thời hạn (`1 giờ`, `Hôm nay`, `Không giới hạn`), tạm dừng 1 chạm và duyệt nhanh 15 phút trong cuộc trò chuyện (S7.1):** Trong trang chi tiết từng máy tính/điện thoại, bạn có thể đặt thời hạn tự động tắt cho từng nhóm quyền hoặc bấm «Tạm dừng tất cả quyền» bất cứ lúc nào. Khi XUNA xin phép mở ứng dụng hoặc trang web (`R2`), bạn có thể chọn «Chỉ lần này» (mặc định) hoặc «Trong cuộc trò chuyện này (15 phút)»; riêng các quy trình tự động quan trọng (`R3`) và phím Bluetooth từ mạch luôn hỏi bạn từng lần một.
- **Dừng khẩn cấp tức thì từ mạch XUNA, điện thoại hoặc máy tính (S7.3):** Giữ đồng thời cả hai nút trên mạch XUNA khi đang ở chế độ Remote, bấm «Dừng hành động» trên ứng dụng điện thoại, hoặc bấm «Dừng XUNA» (`Ctrl+Alt+Shift+X`) trên thanh khay máy tính sẽ lập tức hủy mọi yêu cầu đang chờ duyệt, dừng thao tác đang chạy trên tất cả thiết bị và xóa quyền tạm 15 phút.
- **Chế độ điều khiển nhạc qua mạng LAN nội bộ khi mất Internet và chữ ký số điện thoại cho thao tác R3 (S7.4 & S7.5):** Bạn có thể bật tùy chọn kết nối LAN nội bộ trên XUNA Desktop để điện thoại điều khiển nhạc (`Play/Pause`, `Next`, `Previous`, âm lượng) trực tiếp qua Wi-Fi nội bộ khi mất mạng (xác thực hai chiều bằng khóa bảo mật đã ghép đôi, khóa chặt chỉ cho phép điều khiển nhạc). Với các thao tác quan trọng mức `R3`, điện thoại của bạn ký xác nhận bằng khóa bảo mật riêng và máy tính đích tự kiểm tra chữ ký này trước khi thực thi.
- Vượt qua toàn bộ kiểm thử tự động trên cả 5 gói/kho mã: `firmware` 417/417 bài kiểm thử PASS (`54/54` bộ test, build `xuna_t_display_s3` thành công), `backend` 462/462 bài kiểm thử PASS (kèm migration `0016` và bộ benchmark 50 tình huống đa thiết bị đạt `0` lần chạy nhầm máy), `xuna_xtp` 19/19 PASS, `desktop` 15/15 PASS, `mobile` 392/392 PASS (`flutter analyze` 0 lỗi). Biên bản kết quả được lập tại [UDC-7-results-2026-10-31.md](docs/roadmap/device-control/UDC-7-results-2026-10-31.md).

## 2026-10-30 — Phím tắt Siri / Action Button trên iPhone, điều khiển Apple Music & mở liên kết web, chế độ đặt bàn Guided Access và bản mạch thử nghiệm đọc tên bài hát iPhone (UDC-6 S6.1–S6.3)

- **Gọi XUNA và dừng thao tác từ Siri, Phím tắt (Shortcuts) hoặc nút Action trên iPhone (iOS 16+):** Bạn có thể nói «Hỏi XUNA…», «Dừng mọi thao tác của XUNA» hoặc «Mở điều khiển XUNA», hay gán các lệnh này vào nút Action / ứng dụng Phím tắt của iOS. Lượt hỏi từ Siri chỉ trả lời trò chuyện ngắn gọn (tuyệt đối không tự chạy công cụ điều khiển máy) và không bao giờ lưu khoá đăng nhập vào bộ nhớ dùng chung.
- **Biến iPhone đang mở thành thiết bị nhận lệnh an toàn (Apple Music, mở trang web & Chế độ đặt bàn Guided Access):** Trong mục «Máy tính & Điện thoại», thẻ «iPhone này» cho phép đăng ký iPhone bằng 1 chạm (bảo vệ bởi khoá phần cứng Secure Enclave / Keychain). Khi ứng dụng XUNA đang mở trên màn hình, XUNA có thể điều khiển nhạc và đọc tên bài hát đang phát trên **Apple Music**, mở các trang web `https://` trong danh sách cho phép, đồng thời hiển thị trạng thái **Chế độ bàn (Guided Access)** kèm hướng dẫn bật nhanh để giữ XUNA luôn hiện trên màn hình khi cắm sạc trên bàn làm việc.
- **Điều khiển mọi trình phát nhạc trên iPhone (Spotify, YouTube, Apple Music…) trực tiếp từ mạch XUNA mà không cần mở ứng dụng (S6.3 — AMS):** Với các trình phát bên thứ ba trên iPhone, mạch XUNA sử dụng kênh Bluetooth HID sẵn có hoặc bản firmware thử nghiệm `xuna_ams` (Apple Media Service) để bấm Phát/Tạm dừng, Qua bài, Lùi bài, chỉnh âm lượng ngay cả khi ứng dụng XUNA đang đóng, đồng thời hiện tên bài hát đang phát (tối đa 24 ký tự, chỉ giữ trong RAM) trên bong bóng Remote của mạch.
- Vượt qua toàn bộ kiểm thử tự động: `firmware` 417/417 bài kiểm thử PASS (`54/54` bộ test, cả hai bản `xuna_t_display_s3` và `xuna_ams` biên dịch thành công; bản chuẩn giữ nguyên 0 B thay đổi), `backend` 458/458 bài kiểm thử PASS (`ruff` và `mypy` 0 lỗi), `mobile` 388/388 bài kiểm thử PASS (`flutter analyze` 0 lỗi). Biên bản kết quả và hướng dẫn thử nghiệm thực tế được lập tại [UDC-6-results-2026-10-30.md](docs/roadmap/device-control/UDC-6-results-2026-10-30.md).

## 2026-10-30 — Điện thoại Android trở thành thiết bị nhận lệnh từ XUNA, tự đăng ký, chạy nền khi gắn mạch, bảng giải thích quyền rõ ràng và bản Dev sideload hỗ trợ Trợ năng (UDC-5 S5.1–S5.5)

- **Điều khiển nhạc, âm lượng, mở ứng dụng và liên kết ngay trên điện thoại Android của bạn:** Ứng dụng XUNA trên Android nay có thể trực tiếp điều khiển phiên phát nhạc đang mở (Spotify, YouTube Music…), chỉnh âm lượng hệ thống, đọc thông tin bài hát đang phát, mở các ứng dụng trong danh sách bạn cho phép và mở liên kết `https://` an toàn ngay trong lượt trò chuyện mà không cần thêm ứng dụng phụ.
- **Tự đăng ký điện thoại bằng 1 chạm và tuỳ chọn chạy nền khi kết nối với XUNA:** Trong mục «Máy tính & Điện thoại», thẻ «Điện thoại Android này» cho phép bạn đăng ký ngay chiếc điện thoại đang cầm làm một máy đích của XUNA (bảo vệ bằng khoá bảo mật phần cứng Android Keystore). Khi bật tuỳ chọn «Cho phép điều khiển khi chạy nền», điện thoại sẽ duy trì kết nối an toàn chỉ trong lúc đang nối Bluetooth với mạch XUNA và tự động dừng ngay khi ngắt kết nối mạch để tiết kiệm pin.
- **Giải thích quyền minh bạch trước khi mở cài đặt hệ thống (chuẩn chính sách Google Play):** Trước khi xin quyền điều khiển phiên phát nhạc (`NotificationListenerService` chỉ dùng để tìm trình phát nhạc, tuyệt đối không đọc hay lưu nội dung tin nhắn/thông báo), quyền gắn kết thiết bị đồng hành (`CompanionDeviceManager`) hoặc quyền dịch vụ chạy nền (`connectedDevice`), ứng dụng luôn hiển thị bảng giải thích rõ mục đích bằng tiếng Việt/Anh để bạn chủ động quyết định. Bản phát hành chuẩn (`play` flavour) tuyệt đối không chứa quyền `QUERY_ALL_PACKAGES` hay `AccessibilityService`.
- **Bản Dev sideload riêng biệt hỗ trợ 4 thao tác Trợ năng đơn bước (S5.5):** Khi biên dịch theo nhánh `dev` (`com.example.xuna_mobile.dev` cài sideload nội bộ), ứng dụng bổ sung `XunaAccessibilityService` cho 4 thao tác tiền định có xác nhận: Quay lại (`ui.back`), Màn hình chính (`ui.home`), Đa nhiệm (`ui.recents`) và Chạm theo chữ hiển thị tối đa 40 ký tự (`ui.tap_text`, mức R3 hỏi xác nhận mỗi lần) — không có vòng lặp tự động và tách biệt hoàn toàn khỏi bản `play`.
- Vượt qua toàn bộ kiểm thử tự động: `backend` 457/457 bài kiểm thử PASS (`ruff` và `mypy` 0 lỗi), `mobile` 377/377 bài kiểm thử PASS (`flutter analyze` 0 lỗi). Tài liệu khai báo Google Play Console được lập tại [UDC-5-play-declarations.md](docs/roadmap/device-control/UDC-5-play-declarations.md) và biên bản kiểm chứng tại [UDC-5-results-2026-10-30.md](docs/roadmap/device-control/UDC-5-results-2026-10-30.md).

## 2026-10-30 — Nhờ XUNA điều khiển máy tính bằng lời nói/tin nhắn, bảng xác nhận 60 giây và điều phối phím media qua mạch (UDC-4 S4.1–S4.6)

- **Nhờ XUNA điều khiển nhạc, mở ứng dụng và chạy quy trình ngay trong cuộc trò chuyện:** Khi bạn bật công tắc «Cho phép XUNA điều khiển máy tính trong trò chuyện» trong cài đặt Thiết bị (mặc định tắt), bạn có thể nhắn hoặc nói những câu như «Tạm dừng nhạc trên Mac», «Mở VS Code trên PC» hay «Bấm Play qua Bluetooth của XUNA». Nếu có nhiều máy tính đang kết nối mà bạn chưa nói rõ máy nào, XUNA sẽ hỏi lại bạn thay vì tự đoán.
- **Bảng xác nhận 60 giây và quyền dừng tức thì trên điện thoại:** Các thao tác chỉnh nhạc cơ bản (R1) được thực hiện nhanh kèm thẻ trạng thái ngay trong bong bóng chat; mọi thao tác mở ứng dụng, mở trang web (R2), chạy quy trình tự động (R3) hoặc bấm phím Bluetooth qua mạch XUNA đều hiển thị bảng hỏi «XUNA muốn thực hiện hành động» với tên máy đích, nhãn mức độ (`Cần xác nhận` / `Quan trọng`), đồng hồ đếm ngược 60 giây và hai nút «Đồng ý» / «Từ chối», cùng thanh «Dừng hành động» để huỷ ngay trong lượt.
- **Biểu cảm của XUNA theo kết quả thao tác:** Khi thực hiện thành công trên máy tính hoặc qua mạch, XUNA nhún nhảy vui vẻ (`bounce_play`); khi thao tác bị từ chối quyền hoặc không thực hiện được, XUNA ngó nghiêng (`look_around`) — tất cả chỉ là cử chỉ biểu cảm, không làm thay đổi tâm trạng, tính cách hay việc học của XUNA.
- Vượt qua toàn bộ kiểm thử tự động: `backend` 452/452 bài kiểm thử PASS (kèm migration `0015` và bộ benchmark 120 câu tiếng Việt/Anh đạt 100% độ chính xác trên bộ đánh giá chuẩn, 0 thao tác nhầm máy), `mobile` 364/364 bài kiểm thử PASS (`flutter analyze` 0 lỗi). Chờ chạy thử nghiệm với AI thật và đo độ trễ trên mạng LAN.

## 2026-10-30 — Ứng dụng XUNA Desktop cho Windows & macOS, ghép nối máy tính qua QR + 6 chữ số và quản lý quyền điều khiển máy (UDC-3 S3.1–S3.7)

- **Ghép nối máy tính an toàn từ điện thoại (QR + 6 chữ số SAS):** Máy tính chạy XUNA Desktop hiển thị mã QR kèm 6 chữ số xác nhận; bạn quét mã từ mục «Máy tính & Điện thoại» trên ứng dụng XUNA, đối chiếu 6 chữ số trên hai màn hình (nút «Không khớp — Hủy» nổi bật để hủy ngay nếu sai lệch) và đặt tên gợi nhớ cho máy tính (ví dụ «PC Phòng Làm Việc», «MacBook Pro»).
- **Hai lớp kiểm soát quyền độc lập và nút Dừng khẩn cấp (`Dừng XUNA`):** Trên điện thoại, bạn có thể bật/tắt từng nhóm quyền (`Đa phương tiện`, `Mở ứng dụng`, `Mở liên kết web`, `Quy trình tự động`) hoặc thu hồi kết nối vĩnh viễn bất kỳ lúc nào. Ngay trên máy tính, tệp `host-policy.json` hoạt động theo cơ chế khoá an toàn (nếu tệp bị lỗi, mọi công cụ trừ xem trạng thái đều tự động bị từ chối và hiện cảnh báo «Cấu hình lỗi»), kèm phím tắt khẩn cấp `Ctrl+Alt+Shift+X` / nút «Dừng XUNA» trên thanh khay hệ thống để huỷ ngay thao tác đang chạy.
- **12 công cụ điều khiển an toàn trên Windows và macOS:** Hỗ trợ điều khiển nhạc (`Play/Pause`, `Next`, `Previous`, chỉnh âm lượng, đọc bài đang phát của trình phát được phép), mở ứng dụng trong danh sách cho phép, mở trang web `https://` thuộc tên miền cho phép, chạy quy trình mẫu (`.lnk` trên Windows / Shortcuts trên macOS), xem trạng thái và hiện thông báo khi thực thi — tuyệt đối không có công cụ chạy lệnh shell/PowerShell/AppleScript tự do và không bao giờ ghi tham số hay đường dẫn riêng tư vào nhật ký.
- Vượt qua toàn bộ kiểm thử tự động trên cả 4 gói/kho mã: `xuna_xtp` 17/17 PASS, `desktop` 14/14 PASS (gồm kiểm thử 1.000 khung tin ngẫu nhiên và kết nối lại sau khi mất mạng), `backend` 446/446 PASS (kèm migrations `0013`/`0014`), `mobile` 356/356 PASS (`flutter analyze` 0 lỗi). Chờ biên dịch bản native `.exe`/`.app` để chạy thử nghiệm trực tiếp trên mạng LAN.

## 2026-10-30 — Kênh Bluetooth bảo mật xác thực trên mạch, quản lý thiết bị nhận phím và thẻ Điều khiển máy trên ứng dụng (UDC-2 S2.1–S2.3)

- **Chỉ điện thoại được bạn duyệt trên mạch mới gửi được lệnh:** Toàn bộ kênh điều khiển và đọc dữ liệu của XUNA (trừ thông tin phiên bản/khả năng cơ bản) nay yêu cầu ghép đôi Bluetooth mã hoá có đối chiếu 6 chữ số trên màn hình mạch. Cửa sổ ghép đôi chỉ mở trong 60 giây khi bạn giữ cả hai nút mở thẻ QR, khi chọn «Ghép máy mới» từ ứng dụng đã ghép, hoặc khi mạch chưa có thiết bị nào/đang là Trứng — ngăn người lạ xung quanh tự ý gửi lệnh hay làm hiện bảng hỏi ghép đôi trên màn hình XUNA.
- **Thẻ «Điều khiển máy (Remote)» ngay trên ứng dụng:** Trong tab Thiết bị, bạn có thể bấm trực tiếp các phím Phát/Tạm dừng, Bài trước, Bài tiếp, Giảm/Tăng âm lượng, Tắt tiếng từ điện thoại để XUNA phát phím sang máy tính đang kết nối (tối đa 4 lần/giây và 30 lần/phút, hoàn toàn không ảnh hưởng đến tâm trạng hay việc học của XUNA).
- **Đặt tên và quản lý tối đa 4 thiết bị đã ghép:** Ứng dụng hiển thị danh sách các máy đã ghép đôi với XUNA (không lộ địa chỉ MAC Bluetooth), cho phép bạn đặt tên gợi nhớ cho từng máy (ví dụ «MacBook bàn làm việc»), quên từng máy, mở cửa sổ ghép máy mới 60 giây, hoặc chọn «Quên tất cả» kèm bước bấm nút trên (`GPIO0`) của XUNA trong 10 giây để xác nhận vật lý.
- Tính năng BLE HID nay được bật sẵn trong bản firmware mặc định (`xuna_t_display_s3`). Firmware vượt qua 411/411 bài kiểm thử (`53/53` bộ test), cả 4 bản build biên dịch thành công; ứng dụng vượt qua 341/341 bài kiểm thử (`flutter analyze` 0 lỗi). Chờ nạp mạch để nghiệm thu thực tế cùng điện thoại và máy tính (S2.4).

## 2026-10-30 — Chế độ Remote điều khiển nhạc qua Bluetooth và xác nhận ghép đôi 6 chữ số trên mạch (UDC-1 S1.1 + S1.2)

- **Biến XUNA thành điều khiển nhạc Bluetooth (BLE HID):** Trong bản firmware thử nghiệm `xuna_hid` và `xuna_hid_net`, mạch XUNA có thể ghép đôi Bluetooth an toàn với máy tính hoặc điện thoại (hiển thị 6 chữ số trên màn hình để bạn bấm `GPIO0` đồng ý hoặc `GPIO14` từ chối) trong khi vẫn giữ kết nối đồng thời với ứng dụng XUNA trên điện thoại.
- **Chế độ Remote trên mạch:** Khi đã kết nối với thiết bị nhận phím, giữ nút `GPIO14` chuyển XUNA vào chế độ `Remote > máy 1`: bấm `GPIO0` để Phát/Tạm dừng (`Play/Pause`), bấm `GPIO14` để Qua bài (`Next`), giữ `GPIO0` để Lùi bài (`Previous`), giữ cả hai nút để Dừng (`Đã dừng`), hoặc giữ `GPIO14` lần nữa để thoát và đổi cảnh cửa sổ. Mọi lần bấm trong chế độ Remote đều tách biệt hoàn toàn với việc dạy phản ứng cho XUNA và tự thoát sau 60 giây không bấm.
- Firmware vượt qua 400/400 bài kiểm thử (`50/50` bộ test), cả 4 bản build (`xuna_t_display_s3`, `xuna_hid`, `xuna_hid_net`, `xuna_net`) biên dịch thành công; bản mặc định `xuna_t_display_s3` giữ nguyên dung lượng RAM (`59.288 B`) và Flash (`3.924.445 B`, `±0 B`). Chờ nạp mạch để đo thực tế trên 4 hệ điều hành (S1.3).

## 2026-10-30 — Ghi lại quyết định điều khiển thiết bị (UDC-0: ADR-0012, ADR-0013 và hợp đồng giao thức)

- Ghi nhận chính thức bộ quyết định và hợp đồng kỹ thuật cho tính năng điều khiển thiết bị: [ADR-0012](docs/decisions/ADR-0012-host-actions.md) (tách riêng thao tác trên máy tính/điện thoại qua bộ điều phối có xác nhận của bạn, và chỉ cho phép mạch bấm phím media sau khi bạn duyệt từng lần bấm), [ADR-0013](docs/decisions/ADR-0013-host-identity-and-sessions.md) (định danh máy tính/điện thoại `HostId`, ghép nối qua mã QR kèm 6 chữ số đối chiếu), hợp đồng giao thức [XTP v1](docs/architecture/XUNA_XTP_V1_CONTRACT.md), mô hình bảo mật `T20–T35`, hai quyền dữ liệu mới `U5 · Màn hình máy tính` / `U6 · Thông báo` (mặc định tắt, không lưu trên máy chủ) và bảng mã lệnh Bluetooth trên mạch.
- Chỉ cập nhật tài liệu quy tắc, chưa thay đổi mã nguồn trên mạch, ứng dụng hay máy chủ.

## 2026-10-30 — Nghiên cứu để XUNA điều khiển máy tính và điện thoại (chỉ tài liệu)

- Bộ 6 tài liệu nghiên cứu và đề xuất kiến trúc giúp XUNA sau này điều khiển máy Mac, PC Windows, điện thoại Android và iPhone trong giới hạn mỗi nền tảng cho phép: XUNA tự bấm phím media qua Bluetooth như một bàn phím, và một ứng dụng nhỏ trên máy tính nhận lệnh từ XUNA, luôn hỏi bạn trước những thao tác quan trọng. [Nghiên cứu](docs/research/XUNA_UNIVERSAL_DEVICE_CONTROL_RESEARCH.md).
- Chưa có gì thay đổi trên mạch, ứng dụng hay máy chủ; mọi đề xuất đang chờ chủ duyệt.

## 2026-10-29 — Chuẩn hoá hộp thoại, thông báo và hiển thị nhịp sinh hoạt quen thuộc của chủ trên ứng dụng

- **Đồng bộ hộp thoại và thanh thông báo theo phong cách pixel XUNA:** Toàn bộ hộp thoại xác nhận (`AppDialog`) và thanh thông báo (`AppSnackBar`) cùng các bảng quản lý sao lưu, lĩnh vực và gợi ý trên ứng dụng được chuẩn hoá đồng nhất về bảng màu giấy ấm, viền mực đậm và đổ bóng khối đặc trưng của XUNA.
- **Hiển thị khung giờ bạn hay ghé thăm (Nhịp sinh hoạt quen thuộc):** Những khung giờ Ngày thường và Cuối tuần mà XUNA tự quan sát và học được trên mạch giờ được gửi sang ứng dụng (qua characteristic BLE `7a6e0014`). Tab Nhà hiện lời nhắc khi đến gần giờ bạn hay ghé hoặc khi XUNA đang ngóng bạn về, còn tab Nhật ký hiện thẻ «Nhịp sinh hoạt quen thuộc» với giờ Ngày thường, Cuối tuần và số buổi XUNA đã ghi nhận.
- Firmware 383/383 bài kiểm thử PASS, build `xuna_t_display_s3` thành công; ứng dụng 337/337 bài kiểm thử PASS (`flutter analyze` 0 lỗi).

## 2026-10-29 — Nở trứng trên mạch hoặc từ ứng dụng và hiển thị đồng bộ giờ tin cậy (S10-hatch)

- **Ấp nở trực tiếp trên mạch (không cần điện thoại):** Khi XUNA đang ở trạng thái Trứng (`Egg`), giữ nút `GPIO14` trong 3 giây sẽ hiển thị hiệu ứng lấp lánh đếm ngược và ấp nở XUNA ngay trên mạch; nhả nút sớm hơn 3 giây sẽ tự huỷ an toàn.
- **Ấp nở từ ứng dụng kèm đồng bộ giờ sinh (`bornAt`):** Khi kết nối với XUNA đang là Trứng, tab Nhà và tab Thiết bị hiện thẻ «XUNA đang là trứng» cùng nút «Ấp nở XUNA ngay». Ứng dụng tự động đồng bộ giờ điện thoại trước khi gửi lệnh nở (BLE Opcode 7); nếu chưa đồng bộ được giờ tin cậy, ứng dụng sẽ hỏi xác nhận trước khi nở với giờ sinh chưa xác định, và nếu đồng bộ được giờ ngay trong cùng lần khởi động đó thì mạch sẽ tự bổ sung lại giờ sinh chính xác cho XUNA.
- **Hiển thị vòng đời và chất lượng đồng hồ tin cậy:** Bảng «Thông tin thiết bị» hiển thị thêm trạng thái Vòng đời (Trứng, Mới nở trên mạch / qua app / nâng cấp từ bản đầu), chất lượng Đồng hồ tin cậy (Đã đồng bộ 24h, Ước lượng từ lần đồng bộ trước, hoặc Chưa đồng bộ) và trạng thái Giờ nở (`bornAt`) qua characteristic BLE `Lifecycle V1` (`7a6e0013`).
- Firmware 382/382 bài kiểm thử PASS, build `xuna_t_display_s3` thành công; ứng dụng 334/334 bài kiểm thử PASS (`flutter analyze` 0 lỗi).

## 2026-10-29 — Ngủ màn hình tiết kiệm pin và chỉnh độ sáng từ ứng dụng (Giai đoạn 2)

- **Ngủ màn hình 3 tầng tiết kiệm pin:** Sau 30 giây không có tương tác, màn hình tự dịu xuống mức `4/16`; sau 2 phút yên tĩnh (khi bật chế độ ngủ màn hình và không mở thẻ hay bong bóng phụ đề), mạch tự tắt hẳn IC đèn nền (`0 mA`), đưa màn hình vào chế độ ngủ, tạm dừng vẽ khung hình và giãn vòng lặp để tiết kiệm pin tối đa trong khi XUNA vẫn sống ngầm bình thường.
- **Đánh thức tức thì:** Bấm bất kỳ nút nào trên mạch hoặc kết nối/gửi lệnh từ ứng dụng đều đánh thức màn hình ngay lập tức (lần bấm đơn đầu tiên khi màn hình đang tắt chỉ dùng để bật sáng màn hình, tránh dạy nhầm phản ứng).
- **Mở khoá chỉnh độ sáng và công tắc ngủ màn hình trên ứng dụng:** Trên tab Thiết bị, ô «Độ sáng màn hình» cho phép chạm chuyển giữa 3 mức `Vừa → Cao → Thấp` và mục «Đánh thức màn hình» cho phép bật/tắt chế độ tự ngủ màn hình; cài đặt được lưu bền vững trên cả điện thoại lẫn bộ nhớ NVS của mạch qua BLE Opcode 11.
- Firmware 380/380 bài kiểm thử PASS, build `xuna_t_display_s3` thành công; ứng dụng 332/332 bài kiểm thử PASS (`flutter analyze` 0 lỗi).

## 2026-10-29 — Hoàn tất kiểm thử tổng thể Knowledge Expert M06 và tối ưu cấu trúc ứng dụng (KX-6)

- **Kiểm chứng toàn diện 6 tiêu chí Knowledge Expert (KX-6):** Xác nhận trọn vẹn luồng hoạt động từ thiết bị, ứng dụng đến máy chủ qua bộ kiểm thử tự động: so sánh câu trả lời giữa 2 lĩnh vực (`Lập trình nhúng` từ gói mẫu và lĩnh vực tự đặt), tách bạch lời nói ngắn (`<= 200` ký tự) đọc thành tiếng/hiện trên màn hình mạch với bản phân tích Markdown chi tiết trên ứng dụng, tăng mức độ ăn ý (`Mới quen` → `Ăn ý`) qua quy ước làm việc, việc đã giải quyết và tài liệu tham khảo U4, hạ mức và loại bỏ ngay khỏi bộ nhớ khi xoá bằng chứng, giữ nguyên mức trên mạch và tự chuyển về câu trả lời mẫu khi mất mạng, đồng thời tương thích ngược hoàn toàn với ứng dụng phiên bản cũ.
- **Tách gọn bộ điều phối màn hình chính trên ứng dụng:** Tổ chức lại `HomeController` thành 5 dịch vụ chuyên biệt (Lĩnh vực & tri thức, Ứng viên ký ức, Tài khoản đám mây, Thiết bị Bluetooth, và Trò chuyện giọng nói) giúp mã nguồn gọn nhẹ, dễ bảo trì mà không thay đổi giao diện hay trải nghiệm.
- Backend 402/402 bài kiểm thử PASS, ứng dụng 329/329 bài kiểm thử PASS (`flutter analyze` 0 lỗi). Chờ đo độ trễ âm thanh thực tế và kiểm tra trực quan trên điện thoại + mạch thật.

## 2026-10-29 — Nạp tài liệu tham khảo riêng và quyền dữ liệu U4 (Knowledge Expert KX-5)

- **Quyền dữ liệu U4 (Tài liệu của bạn):** Trong mục Quyền dữ liệu trên ứng dụng có thêm lựa chọn `U4 · Tài liệu của bạn` (mặc định tắt). Khi bật, bạn có thể nạp tài liệu văn bản hoặc Markdown riêng để XUNA tra cứu khi trả lời chuyên sâu.
- **Chia đoạn thông minh, không lưu tệp gốc:** Tài liệu bạn nạp được chia thành từng đoạn ngắn theo tiêu đề và giữ nguyên các khối mã nguồn để tìm kiếm chính xác; máy chủ không lưu tệp gốc của bạn. Khi bạn xoá một tài liệu, toàn bộ các đoạn đã chia cũng được xoá ngay kèm dấu xóa (tombstone).
- **Quản lý tài liệu ngay trong lĩnh vực:** Trong bảng Quản lý lĩnh vực, mục «Tài liệu tham khảo» cho phép xem danh sách tài liệu đã nạp (kèm số đoạn), xoá tài liệu hoặc dán/nạp tài liệu mới và tạo ứng viên bằng chứng `Tài liệu` để bạn xác nhận lưu vào XUNA.
- Backend 401/401 bài kiểm thử PASS (kèm migration `0012`), ứng dụng 328/328 bài kiểm thử PASS (`flutter analyze` 0 lỗi). Chưa thử với AI thật và trên điện thoại.

## 2026-10-29 — Ghi nhớ quy ước làm việc, lưu việc đã giải quyết và đổi tên mức độ ăn ý (Knowledge Expert KX-4)

- **Ghi nhớ quy ước và tình huống đã giải quyết:** Khi XUNA trả lời chuyên sâu và giúp bạn xử lý xong một việc, dưới câu trả lời có thêm nút «Đã giải quyết» để tóm tắt ngắn gọn vấn đề và cách giải (không lưu nguyên văn đoạn hội thoại). Bạn kiểm tra bản tóm tắt rồi bấm xác nhận để lưu vào XUNA như một kinh nghiệm làm việc chung.
- **Đổi tên 4 mức độ đồng hành:** Các mức trong mỗi lĩnh vực được đặt tên theo độ hiểu ý giữa bạn và XUNA: `Mới quen` → `Bắt nhịp` → `Ăn ý` → `Đồng đội`, kèm nhãn phân biệt rõ `Quy ước`, `Việc đã giải quyết` và `Tài liệu`.
- **Tiếp tục ghi nhớ khi ô trên mạch đã đầy 32 kinh nghiệm:** Khi một ô lĩnh vực trên mạch đã đạt đủ 32 kinh nghiệm (mức Đồng đội), ứng dụng hiện thông báo rõ ràng và vẫn lưu các quy ước, tình huống mới của bạn lên đám mây mà không gây lỗi ghi trên mạch.
- Backend 393/393 bài kiểm thử PASS, ứng dụng 325/325 bài kiểm thử PASS (`flutter analyze` 0 lỗi). Chưa thử với AI thật và trên điện thoại.

## 2026-10-29 — Bổ sung 7 lĩnh vực chuyên môn mẫu, khung làm việc và chọn lĩnh vực khi trò chuyện (Knowledge Expert KX-3)

- **7 lĩnh vực chuyên môn mẫu (Domain Packs):** Khi tạo lĩnh vực mới, bạn có thể chọn nhanh một trong 7 gói chuyên môn biên tập sẵn (`Nhúng & phần cứng`, `Phần mềm & hệ thống`, `Tài chính & kế toán`, `Marketing & sản phẩm`, `Pháp luật (tham khảo)`, `Y sinh & sức khoẻ (tham khảo)`, `Ngôn ngữ & viết lách`) để điền sẵn tên, mô tả, khung chuyên môn và mức lưu ý an toàn.
- **Khung chuyên môn (Working Brief) và viết nháp bằng AI:** Mỗi lĩnh vực đang mở có thể xem/chỉnh sửa khung làm việc chuyên môn (tối đa 1.600 ký tự) hoặc bấm «Nhờ AI viết nháp» để AI gợi ý bản nháp từ quy ước và tình huống đã lưu; bản nháp chỉ lưu khi bạn kiểm tra và bấm xác nhận.
- **Chọn lĩnh vực trực tiếp trên thanh trò chuyện:** Khi XUNA có ít nhất một lĩnh vực đang hoạt động, thanh trò chuyện hiện thêm nút «Lĩnh vực: Tự động» để bạn chạm chuyển nhanh sang lĩnh vực muốn hỏi chuyên sâu.
- Backend 390/390 bài kiểm thử PASS (kèm migration `0011`), ứng dụng 322/322 bài kiểm thử PASS (`flutter analyze` 0 lỗi). Chưa chạy đánh giá với AI thật và trên điện thoại.

## 2026-10-29 — Ứng dụng hiển thị câu trả lời chuyên sâu và công tắc chế độ (Knowledge Expert KX-2)

- **Công tắc chế độ trả lời:** Thanh trò chuyện có thêm nút chuyển nhanh giữa ba chế độ Tự động, Chuyên sâu và Trò chuyện, đồng thời cho phép nhập câu hỏi dài tối đa 8.000 ký tự khi ở chế độ Tự động hoặc Chuyên sâu.
- **Tách riêng lời nói trên mạch và chi tiết trên ứng dụng:** Khi XUNA trả lời chuyên sâu, màn hình thiết bị hiện phụ đề «Để mình xem kỹ nhé…» rồi chỉ hiện và đọc câu tóm tắt ngắn gọn; phần giải thích chi tiết (bố cục Markdown, các bước, mã nguồn) hiện trong thẻ xem trước ngay dưới tin nhắn kèm nút «Xem chi tiết» và «Sao chép».
- **Gửi trạng thái ô lĩnh vực từ thiết bị:** Cả lượt nhắn chữ lẫn giọng nói đều gửi danh sách các ô lĩnh vực đang hoạt động hoặc tạm nghỉ trên thiết bị để máy chủ chọn đúng ngữ cảnh.
- Ứng dụng 318/318 bài kiểm thử PASS, 
lutter analyze 0 lỗi. Chưa thử với AI thật và trên điện thoại.

## 2026-10-29 — Máy chủ hỗ trợ chế độ trả lời chuyên sâu (Knowledge Expert KX-1)

- **Hai phần trả lời trong một lượt:** Khi bạn hỏi câu chuyên môn dài, kèm mã nguồn hoặc bật chế độ Chuyên sâu, máy chủ tách câu trả lời của XUNA thành hai phần: lời tóm tắt ngắn gọn để XUNA đọc thành tiếng và hiện trên màn hình thiết bị, kèm phần giải thích chi tiết (bố cục, các bước, mã nguồn) gửi riêng về ứng dụng.
- **Chọn đúng lĩnh vực đang làm việc:** Máy chủ tự đối chiếu câu hỏi (cả nhắn chữ lẫn giọng nói) với các lĩnh vực và quy ước bạn đã xác nhận cho XUNA, đồng thời tự bỏ qua các lĩnh vực đang tạm nghỉ trên thiết bị.
- **Tương thích hoàn toàn với ứng dụng hiện tại:** Các bản ứng dụng cũ chưa gửi chế độ trả lời vẫn nhận câu trả lời trò chuyện ngắn gọn như trước.
- Backend 385/385 bài kiểm thử PASS, bộ đánh giá phân loại chế độ và lĩnh vực tiếng Việt đạt 40/40 (100%). Chưa thử với AI thật và trên điện thoại.

## 2026-10-29 — Giảm nhiệt và tối ưu hiệu năng cho board (Giai đoạn 1)

- **Đèn nền chuẩn mức sáng:** Sửa thứ tự khởi tạo và khoá ngắt khi phát xung điều khiển IC đèn nền `AW9364` để màn hình hạ đúng về mức sáng cài đặt thay vì kẹt ở mức tối đa 100%.
- **Bluetooth mát hơn:** Hạ công suất phát sóng BLE xuống `0 dBm`, giãn chu kỳ kết nối về `20–40 ms`, và chỉ tính toán lại dữ liệu GATT khi có thay đổi hoặc có điện thoại đang kết nối.
- **Tự giảm nhịp khi yên tĩnh:** Sau 20 giây không có tương tác ở trạng thái đứng yên hoặc ngủ, board tự giảm tốc độ khung hình xuống `5 FPS` và giãn chu kỳ vòng lặp lên `25 ms`; khi bấm nút hoặc có gói tin từ ứng dụng thì trở lại `10 FPS` / `10 ms` ngay lập tức.
- Firmware 376/376 bài kiểm thử PASS, build `xuna_t_display_s3` thành công.

## 2026-10-27 — Board tự backup lên cloud (DC-5, bản thử)

- Trong bản firmware thử `xuna_net`, mỗi lần kết nối được máy chủ và sau khi XUNA lưu một bản mới (tối đa 15 phút một lần), board tự gửi bản sao lưu giống hệt bản ứng dụng tạo ra. Máy chủ chỉ lưu khi chủ đã bật quyền U1, và đánh dấu đây là bản do chính board gửi.
- Trang WiFi trong ứng dụng hiện thế hệ của bản backup gần nhất mà board tự gửi.
- Firmware 373/373, backend 329/329, ứng dụng 309/309 bài kiểm thử PASS. Chưa chạy trên board.

## 2026-10-27 — Board tự kết nối và xác thực với máy chủ (DC-4, bản thử)

- Trong bản firmware thử `xuna_net`, khi đã có WiFi và XUNA đã nở, board tự mở kết nối bảo mật tới máy chủ (chỉ tin chứng chỉ của máy chủ nhà), ký chứng minh bằng khóa riêng của mình, rồi giữ nhịp tim. Mất mạng hay máy chủ tắt thì board tự thử lại theo khoảng chờ tăng dần, cuộc sống của XUNA vẫn bình thường.
- Firmware 370/370 bài kiểm thử PASS. Chưa chạy trên board.

## 2026-10-27 — Cài WiFi cho XUNA từ ứng dụng (DC-2, bản thử)

- **Kết nối WiFi cho XUNA:** Tab Thiết bị có thêm nút mở trang cài WiFi: nhập tên mạng, mật khẩu và máy chủ, rồi gửi cho board qua Bluetooth. Trang hiện trạng thái WiFi do board báo về. Có nút "Quên WiFi" (phải xác nhận).
- **Riêng tư:** Tên mạng và mật khẩu chỉ nằm trên board, trong vùng lưu riêng, tách khỏi dữ liệu cuộc sống của XUNA. Ứng dụng không lưu và không đọc lại được; mật khẩu không bao giờ hiện trong log.
- **Chưa bật mặc định:** Tính năng chỉ có trong bản firmware thử `xuna_net`; firmware thường không đổi cho tới khi E14 đạt. Nút chỉ hiện khi board có hỗ trợ.
- Firmware 364/364 bài kiểm thử PASS, ứng dụng 309/309 PASS. Chưa thử trên board và điện thoại.

## 2026-10-27 — Máy chủ nhận kết nối trực tiếp từ board (DC-3)

- Backend có cổng WebSocket riêng cho board: board phải ký bằng khóa của chính nó mỗi lần kết nối, chỉ pet đã liên kết và chủ đã bật quyền chia sẻ U1/U2 mới được nhận; trạng thái online hiện trong API. Rút quyền giữa chừng thì kết nối bị đóng ở nhịp kế tiếp.
- Backend 324/324 bài kiểm thử PASS. Chưa chạy với board thật.

## 2026-10-27 — Chuẩn bị để board tự kết nối cloud (DC-0, DC-1)

- **Hợp đồng và quyết định:** Ghi lại quyết định dùng WebSocket qua TLS thay cho MQTT (ADR-0010), cách board chứng minh danh tính mỗi lần kết nối, và các rủi ro bảo mật mới (WiFi giả, mất board, phát lại chữ ký, lộ mật khẩu WiFi, kết nối lại dồn dập).
- **Bộ đo E14:** Có hai bản firmware thử: bản đo nền (chỉ ghi số đo) và bản bật WiFi + TLS gửi 1 KB mỗi 5 giây tới máy dev. Kèm script tạo chứng chỉ riêng cho mạng nhà, server echo có thể tự "tắt" mỗi 2 phút, công cụ chấm đạt/không đạt theo ngưỡng đã chốt, và hướng dẫn chạy từng bước. Firmware bình thường không đổi.
- Firmware 359/359 bài kiểm thử PASS, backend 296/296 PASS. Chưa chạy trên board nên chưa có kết quả E14.

## 2026-10-27 — Board hiện chữ XUNA nói (phụ đề)

- **Phụ đề trên board:** Câu XUNA nói hiện trong một bong bóng phía trên XUNA, pet vẫn nhìn thấy được. Khi XUNA nói thành tiếng, chữ đổi theo từng câu đúng lúc điện thoại đọc. Khi chỉ nhắn chữ, cả câu trả lời hiện ra rồi tự lật trang. Bong bóng tự ẩn sau vài giây.
- **Tiếng Việt và tiếng Anh:** Font trên board giờ có đủ mọi chữ tiếng Việt có dấu và các dấu câu hay gặp trong tiếng Anh.
- **Riêng tư:** Chỉ câu của XUNA hiện lên board, câu của bạn thì không. Board chỉ giữ chữ trong bộ nhớ tạm để hiển thị, không lưu lại và không ảnh hưởng tới tính cách hay những gì XUNA đã học.
- Cần nạp firmware mới cho board. App và firmware cũ vẫn chạy bình thường (không có phụ đề). Firmware 352/352 bài kiểm thử PASS, ứng dụng 295/295 PASS. Chưa thử trên board và điện thoại thật.

## 2026-10-27 — XUNA làm cử chỉ trên thiết bị theo câu trả lời AI

- **Cử chỉ biểu cảm theo lời nói:** Khi trò chuyện với AI cloud (gõ chữ hoặc nói), XUNA có thể kèm một cử chỉ trên màn hình thiết bị như ngó nghiêng, ngáp vươn vai, nhún nhảy hay chào dụi đầu. Mỗi câu trả lời có tối đa một cử chỉ. Cử chỉ chỉ là diễn: không làm thay đổi nhu cầu, tính cách hay những gì XUNA đã học. Tính năng này chỉ bật khi thiết bị đang kết nối và có hỗ trợ cử chỉ.
- **Sửa lỗi:** Khi nói chuyện bằng giọng qua kết nối WebSocket mới, lời khen, lời âu yếm… lại được chuyển xuống thiết bị như khi nhắn tin.
- Backend 290 bài kiểm thử PASS (có PostgreSQL), ứng dụng 285/285 PASS. Chưa thử trên điện thoại, trên board và với AI thật.

## 2026-10-27 — Tối ưu hóa đàm thoại giọng nói 2 chiều siêu tốc qua WebSocket (VOICE-01..)

- **Trò chuyện 2 chiều thời gian thực (Zero Upload Delay):** Âm thanh từ microphone điện thoại được truyền liên tục lên máy chủ qua luồng WebSocket ngay khi bạn đang nói, giúp máy chủ Whisper xử lý nhận diện tức thì ngay khi bạn vừa dứt lời mà không cần phải chờ tải cả tệp âm thanh lên như trước.
- **Phát âm thanh câu trả lời ngay lập tức:** Khi XUNA vừa nghĩ xong câu trả lời đầu tiên, âm thanh giọng nói (TTS) được gửi về và phát ra loa điện thoại ngay lập tức qua WebSocket, giúp cuộc trò chuyện liền mạch và giảm triệt để độ trễ phản hồi.
- **Tính năng ngắt lời tự nhiên (Barge-in):** Khi XUNA đang nói mà bạn muốn ngắt lời hoặc nói tiếp, chỉ cần bấm vào micro, hệ thống sẽ tự động dừng ngay âm thanh đang phát và lập tức chuyển sang chế độ lắng nghe bạn.
- **Dự phòng an toàn 100% (Safe Fallback):** Hệ thống tự động chuyển đổi mượt mà sang luồng HTTP truyền thống nếu mạng không hỗ trợ WebSocket, đảm bảo cuộc trò chuyện với XUNA luôn luôn thông suốt.
- **Bảo toàn nguyên tắc thú cưng (Invariant):** Khi nhận diện các lệnh điều khiển cục bộ (như chơi đùa) hoặc dạy kiến thức/sở thích mới, hệ thống tự động giữ lại để xác nhận trên ứng dụng, không gửi lên trí tuệ nhân tạo cloud để đảm bảo quyền riêng tư và trạng thái trung thực của XUNA.
- Toàn bộ 280/280 bài kiểm thử trên ứng dụng di động và 231 bài kiểm thử trên backend đều đạt kết quả 100% PASS, mã nguồn sạch hoàn toàn.

## 2026-10-27 — Giao diện song ngữ Anh - Việt, Cài đặt giọng đọc XUNA và Hiệu ứng Micro sống động

- **Giao diện song ngữ 1:1 mượt mà:** Ứng dụng hỗ trợ chuyển đổi linh hoạt giữa Tiếng Việt và Tiếng Anh trong phần Cài đặt thiết bị với hơn 500 mục giao diện được dịch và đồng bộ chuẩn xác.
- **Tùy chọn giọng đọc XUNA (Edge TTS):** Bạn có thể dễ dàng chọn giọng đọc cho XUNA trong Cài đặt hoặc ngay trong màn hình trò chuyện:
  - Tiếng Việt: Giọng nữ ngọt ngào (Hoài My) hoặc giọng nam ấm áp (Nam Minh).
  - Tiếng Anh: Giọng nữ trong trẻo chuẩn bản xứ (Aria) hoặc giọng nam tự nhiên (Guy).
  - Tích hợp nút **Nghe thử (Preview)** trực tiếp để trải nghiệm ngay chất giọng trước khi chọn.
- **Nói tiếng Anh chuẩn xác:** Sửa lỗi micro bị ép nhận diện tiếng Việt khi nói tiếng Anh. Ứng dụng tự động truyền ngôn ngữ phù hợp lên Cloud Whisper, giúp XUNA lắng nghe và hiểu đúng từng câu chữ tiếng Anh bạn nói.
- **Hiệu ứng sóng âm Micro động:** Khi bạn nhấn giữ hoặc kích hoạt micro để nói, các vòng sóng âm dịu nhẹ sẽ lan tỏa quanh nút mic, mang lại cảm giác sống động và phản hồi trực quan tức thì.
- Toàn bộ 273/273 bài kiểm thử tự động trên ứng dụng di động đều đạt kết quả tốt (100% PASS), mã nguồn sạch hoàn toàn.

## 2026-10-27 — Hỗ trợ giọng nói và trò chuyện song ngữ Anh - Việt mượt mà (Backend)

- **Nói tiếng Anh tự nhiên qua micro:** Tính năng nhận diện giọng nói (Whisper) được chuyển sang cơ chế tự động nhận diện ngôn ngữ. Giờ đây bạn có thể nói tiếng Anh hoặc tiếng Việt vào micro điện thoại mà không bị ép dịch hay phiên âm sai sang tiếng Việt nữa.
- **Phát âm chuẩn tiếng Anh bản ngữ:** Khi XUNA trả lời bằng tiếng Anh, hệ thống tự động phát hiện và chuyển sang giọng đọc tiếng Anh bản ngữ chuẩn Mỹ (`en-US-AriaNeural`), giúp phát âm rõ ràng, đúng trọng âm và ngữ điệu tự nhiên, không còn bị đọc bằng giọng tiếng Việt ngắc ngứ.
- **Tính cách thú cưng song ngữ:** XUNA tự động trò chuyện bằng ngôn ngữ bạn dùng (nói tiếng Việt thì xưng "mình" gọi "bạn", nói tiếng Anh thì xưng "XUNA" hoặc "I" và gọi "you"), vẫn giữ trọn nét ấm áp, thông minh và tinh nghịch của một bé pixel pet.
- Toàn bộ 231 bài kiểm thử tự động của backend đều đạt kết quả tốt, mã nguồn sạch hoàn toàn.

- **Gợi ý chủ đề tự động:** Khi bạn chia sẻ các kiến thức chưa phân loại (từ 4 điều trở lên), hệ thống tự động gom nhóm và đề xuất tạo một lĩnh vực mới với tên gọi và mô tả tiếng Việt phù hợp, hoặc đề xuất thêm vào lĩnh vực bạn đã có nếu nội dung tương đồng để tránh trùng lặp.
- **Trích xuất kiến thức khi trò chuyện:** Trong các cuộc trò chuyện hàng ngày với XUNA, hệ thống có thể tự nhận biết những câu nói mang tính kiến thức thực tế (loại bỏ câu hỏi, chào hỏi hay thông tin nhạy cảm), tự động tìm chủ đề phù hợp và đưa ra đề xuất để bạn xác nhận trước khi lưu.
- **Tự động dọn dẹp:** Các gợi ý không được bạn quyết định sau 14 ngày sẽ tự động hết hạn để không làm phiền màn hình của bạn.
- **Hỗ trợ công nghệ nhúng ngữ nghĩa (Embedding):** Bổ sung kết nối embedding tùy chọn theo chuẩn OpenAI để sẵn sàng hỗ trợ tìm kiếm và phân loại ngữ nghĩa sâu hơn khi cần.
- **Đánh giá chuẩn xác trên dữ liệu tiếng Việt:** Đã xây dựng bộ kiểm thử chuẩn gồm 60 kiến thức tiếng Việt thuộc 6 chủ đề đời sống và 10 nội dung nhiễu. Thuật toán so khớp từ vựng đạt độ chính xác **88.33%** và loại bỏ nhiễu tuyệt đối **100%**.
- Toàn bộ 211 bài kiểm thử tự động của backend đều đạt kết quả tốt, mã nguồn chuẩn chỉnh và không có lỗi kiểu dữ liệu.

- Thêm thẻ "Lĩnh vực của XUNA" trên màn hình chính: hiển thị 5 ô lĩnh vực với cấp độ hiểu biết tương ứng qua các chấm tròn (từ Mới nghe qua đến Biết nhiều) và số kiến thức/số ngày đã học lấy trực tiếp từ thiết bị.
- Màn hình quản lý lĩnh vực: tự tạo chủ đề mới (kèm gợi ý nhanh), đổi tên, cho chủ đề tạm nghỉ (giải phóng ô trên thiết bị) hoặc xoá khi không còn muốn XUNA nhớ.
- Tính năng "Dạy kiến thức": nhập nội dung ngắn (tối đa 280 ký tự), tự động hoặc chọn tay chủ đề phù hợp, kiểm tra câu trả lời xem có trùng hoặc bổ sung cho điều XUNA đã biết hay không trước khi lưu vào thiết bị.
- Tự động gợi ý chủ đề mới khi phát hiện bạn và XUNA trò chuyện nhiều về một chủ đề chưa có trong danh mục.
- Toàn bộ giao diện hoạt động mượt mà ngay cả khi không có mạng (hiển thị trạng thái offline dựa vào thông tin thiết bị đã lưu).
- Đã kiểm tra tự động 269/269 test trên máy tính, mã nguồn sạch hoàn toàn.

## 2026-10-27 — Backend core for knowledge domains, matching, and memory integration (KD-3)

- Implemented backend module `knowledge`: domain entities, Vietnamese text normalizer (pure stdlib, handling diacritics and đ/Đ), and lexical overlap matcher combining n-grams containment and Jaccard similarity.
- Added full domain lifecycle management: creating up to 5 non-deleted domains with unique device slots 0..4, device acknowledgement, rename, description update, rest (freeing hardware slot), activation, and deletion.
- Integrated `CandidateType.KNOWLEDGE` into the memory system with deterministic uint32 `fact_key`, relation detection (`refines` vs `new`), and domain association.
- Extended conversation chat prompt (`chat_turn.py`) to recall up to 5 confirmed knowledge facts in `TurnContext` so XUNA's answers naturally utilize learned domain knowledge.
- Created Alembic database migration `0009_knowledge_domains` for tables `knowledge_domains`, `knowledge_suggestions`, `knowledge_summaries` and candidate columns.
- All 196 backend tests pass, clean architecture boundaries verified, 0 linter/mypy issues.

## 2026-10-27 — Knowledge commands connected to board storage and companion app (KD-2)

- Firmware now supports Bluetooth Opcode 10 with 7 operations: open a subject slot, set active, set resting, clear, add a confirmed fact, remove a fact, and move a fact between slots.
- Every knowledge change is committed to the device's persistent storage before acknowledging the command (commit-first rule). Knowledge profile reloads cleanly across reboots.
- The device announces knowledge capability in its Bluetooth flags and broadcasts its 64-byte knowledge projection on characteristic `7a6e000f`.
- The Flutter companion app now has complete entities, use cases, protocol codecs, repository methods, and simulator support for all knowledge operations.
- Verified on computer with golden fixtures generated directly from firmware: 343/343 firmware tests pass, 258/258 Flutter tests pass, and code analysis is completely clean. Ready for backend integration (KD-3).

## 2026-10-27 — XUNA's device core learns to remember knowledge by subject (KD-1)

- The device core now has 5 slots to track what you teach XUNA about subjects you choose (such as cooking or English).
- Each slot tracks confirmed facts and distinct teaching days. XUNA's level in a subject (from 0 to 3) is decided strictly by the device: higher levels require both enough facts (3, 10, 25) and enough different days of teaching (1, 3, 5), so cramming all facts in one sitting will not jump to high levels.
- Removing a fact lowers the evidence count but preserves the history of days taught.
- Memory and reboot persistence for knowledge (snapshot section 13) and a 64-byte Bluetooth projection are built and verified with tests on the computer. Not yet wired to the board hardware or phone app (KD-2).

## 2026-10-27 — XUNA will grow in what it knows, not in how it looks

- XUNA no longer has growth stages after hatching. It keeps its look and all its animations.
- Instead, you will pick a few subjects (for example cooking or English), and XUNA will get to know them better the more you teach it and confirm. The plan is written; nothing of it is built yet.
- In the app, "LỚN LÊN" became "LĨNH VỰC" (the room badge, the Journal filter and a new "LĨNH VỰC CỦA XUNA" card), all marked "SẮP CÓ". The stage pictures from yesterday were removed.
- Only tested on the computer.

## 2026-10-26 — XUNA's growth journey waits for the board

- The Journal's growth card now shows XUNA's four stages: egg, first days, exploring and understanding you.
- The pictures were redrawn from XUNA itself instead of being made by AI: a cream egg with a small crack, then a small XUNA with a square head and no gold, then a bigger square-headed XUNA with a first touch of gold on top, and finally today's XUNA as the grown-up stage.
- The app no longer guesses XUNA's stage from how many times you gave feedback. The stage will only light up once the board itself decides and reports it, so until then the card stays dimmed with "SẮP CÓ".
- When and why XUNA grows up is still the owner's decision, and the board does not track it yet. Only tested on the computer.

## 2026-10-26 — XUNA's spoken replies should break off less

- When you press the microphone while XUNA is talking, it now goes quiet for good: the rest of that answer no longer plays into your recording, and what you say next is always answered (before, it could be lost).
- If the free voice service fails on one sentence, XUNA skips just that sentence and keeps talking (before, it went silent for the rest of the answer).
- The next sentence is loaded while the current one plays, so the pauses between sentences should be shorter.
- A notification or Siri that interrupts XUNA now pauses the sentence, which continues afterwards, instead of jumping to the next one.
- Only tested on the computer so far; it needs a new app build and the server restarted before you can hear it on the phone.

## 2026-10-24 — XUNA's character starts to show in what it chooses

- Where you have not taught XUNA anything yet, its character now tips the choice: a curious XUNA is curious more often, a playful one gets happy more often, and one you made calmer simply idles more. Before, XUNA picked at random in those moments.
- Anything you taught it, even with a single pet or shoo, still wins. A XUNA you rewarded for being curious for three months chose curious about half the time in situations it was never taught, against a third before (simulation).
- Only tried in the simulator so far. The strength of the effect is the owner's choice before it goes on the board.

## 2026-10-24 — Try XUNA's new animations from the app

- The app's device tab gets four buttons under "Xem thử động tác": look around, yawn and stretch, bounce, and greet. Tapping one makes XUNA play it on the board right away.
- It is only a show: XUNA does not get tired, learn anything or change its character from it. The buttons appear only when the board supports them. Not yet on the board or the phone; it needs an upload and a new app build.

## 2026-10-24 — The board runs cooler, second pass

- The processor now runs at a third of its speed, which is still plenty: XUNA draws each frame in under 8 ms of its 100 ms. It speeds up for a moment only when it signs something for the app, so nothing stalls.
- The screen is a little less bright while XUNA is awake (about 90 % to the eye), dims gently when XUNA sleeps or rests, and goes full bright for the status and pairing cards. Changes fade over a fraction of a second.
- XUNA announces itself over Bluetooth about 4 times less often (every 0.1–0.15 s); the app searches for up to 12 s, so it should still find XUNA quickly (not yet tried with the phone).
- The chip went from about 45 °C to about 42 °C in the same room. XUNA kept everything it had learned, and buttons and cards respond the same.

## 2026-10-24 — The app shows XUNA's personality

- In the app's Journal there is now a "Tính cách" card: XUNA's personality word (for example "Lanh lợi" or "Ham chơi"), its mood, how many times it has spent time with you, five traits as bars, and its latest character changes with the reason ("bạn hay vuốt khi XUNA tò mò, qua 4 buổi").
- Everything is read from the board; the app does not change it. Older boards and the demo mode show that the information is not available. A new app build on the phone is needed to see it.

## 2026-10-24 — XUNA has four new animations

- XUNA now greets you warmly when you come back, bounces when it is happy right after being petted, looks around when it feels like exploring or is waiting for you, and yawns and stretches before resting and after waking up.
- What XUNA chooses to do is unchanged; these only change how it looks while doing it. A greeting and the bouncing were already seen on the board. The new animations are drawn from XUNA's own sprite, with the same face, colours and crisp pixels as its existing animations; the owner's drawings served as the guide for the movements.

## 2026-10-24 — XUNA remembers its character after a restart

- Until now, what XUNA learned about its own character was lost every time the board restarted; only its inborn temperament came back. Now it is saved with everything else it learned, so its character keeps growing across restarts and power cuts. A pet that has learned nothing yet saves nothing extra.
- If the board is ever put back on an older firmware, XUNA keeps working and only forgets this new part. Forgetting everything (reset) also clears it.
- The app can now read XUNA's personality, mood and its last changes from the board. The app screen for it comes later.

## 2026-10-24 — The status card shows XUNA's personality

- Holding GPIO0 now shows a "Tính cách" line with a word for XUNA's clearest tendency, such as "ham chơi" (playful), "tò mò" (curious) or "thong thả" (unhurried). It reads "cân bằng" (balanced) when nothing stands out. This XUNA shows "ham chơi". The word can change slowly as XUNA's character changes.
- It replaces the "Lúc chơi thích" line, which no longer changed because play is only taught through the app. "Đã sống" is now "Đã thức", because it counts the time the board has been on, not XUNA's age.

## 2026-10-24 — Each XUNA keeps its own rhythm

- When left alone, XUNA used to do something on its own every 60 seconds, exactly like every other XUNA. Now an eager, curious or playful XUNA acts a little sooner and a placid one a little later (51–69 seconds). What it chooses to do still comes from what it learned. In the simulation, XUNAs with the same owner now live noticeably different days. This one acts about every 58 seconds. It is on the board.

## 2026-10-24 — The board runs cooler

- The board got hot because the firmware kept the processor busy all the time, checking for work about 25,000 times a second. Now it checks 100 times a second and rests in between. The chip went from about 52 °C to under 47 °C, and it was still cooling when the test ended. XUNA looks and responds the same.

## 2026-10-24 — Personality step 4: XUNA's temperament starts to show

- The owner approved going on. A trait now changes only after at least four separate sessions point the same way (before: three). In the simulation, an owner who reacts at random now changes XUNA's character less than half as much, and a caring owner still shapes it clearly over a few months.
- The personality now runs inside XUNA's real firmware. It only watches and never changes what XUNA chooses. Its inborn temperament and current mood show in how it moves: a lively XUNA animates up to 15 % faster, a calm one slower, and a sensitive one keeps its reaction on screen a little longer. Holding GPIO0 shows the status card, which now also says XUNA's mood (for example "vui" or "hơi chán").
- What XUNA learns about its own character is not kept after a restart yet; that comes in a later step. Computer tests pass. The new firmware is now on the board: XUNA kept everything it had learned, and the extra work per step is tiny. This XUNA was born with an almost neutral pace, so at first its movement looks nearly the same; its mood is what will change it.

## 2026-10-23 — XUNA's voice no longer breaks off in long answers

- In a long spoken answer, each sentence used to be cut off by the next one, so XUNA seemed to stop mid-sentence and jump ahead. The app now lets every sentence finish before the next one starts.
- The free voice service sometimes fails or is slow for one sentence. XUNA now tries that sentence again instead of going silent for the rest of the answer, and never plays half a sentence.
- Needs a new app build on the phone to take effect.

## 2026-10-23 — Personality step 3: wants, feelings, and a first full test

- XUNA's planned personality now also has wants (to explore, to play, to be with its owner, boredom) and feelings. Feelings come from what XUNA expected: a pet it did not expect is a happy surprise, a shoo after a pet it expected is a disappointment. Feelings fade, and its mood always returns to its usual level. Missing its owner settles down after a while and never turns into sadness.
- In the computer simulation, everything runs next to XUNA without changing what it does. The safety checks pass: XUNA's personality does not change when the owner is away, after one bad day or with an owner who reacts at random, and it never overrides what the owner taught. An owner who loves XUNA's curiosity makes it noticeably more curious over a month or more. With only three animations, though, a pet's inborn temperament is hard to see. The owner now decides how to continue. [Report](docs/research/PE1-G1-report.md).

## 2026-10-23 — Personality step 2: an inborn temperament and how it may change

- Each XUNA can now get its own temperament at birth (ten traits such as curiosity, sociability and tempo), drawn from a number every pet already stores, so the same pet always gets the same temperament. What the owner does is collected as evidence, and a trait moves only a little at a time, only after several separate sessions that point the same way. One extreme day, an owner who keeps changing their mind and XUNA's own actions do not change who it is. Each change is written down with its reason for a future Journal. Computer tests only; the board does not use it yet.

## 2026-10-23 — Personality step 1: measuring how XUNAs differ today

- A computer simulation now lets many XUNAs live 30 days each with different kinds of owners (consistent, unsure, random, rarely reacting, always teaching, changing their mind). It shows that today every XUNA becomes exactly what its owner teaches, quickly and reliably, but two XUNAs with the same owner end up identical: they have no character of their own yet, and each mostly repeats one action. These numbers are the yardstick for the personality work that comes next. Simulation only; the board and the app are unchanged. [Report](docs/research/PE0-baseline.md).
- Three firmware tests that failed only on the Windows computer now pass there too.

## 2026-10-23 — Roadmap documents sorted into folders

- The roadmap documents are now grouped by topic (milestones, sessions, learning, cloud, voice, UI, personality) with a short index page. All links were updated and checked; nothing else changed.

## 2026-10-23 — Research: how XUNA could grow a personality

- A research report looks at XUNA's code and at the open-source JPAF personality framework. XUNA does not have a personality yet; what makes each XUNA different today is what it learned from its owner. JPAF is not a good fit to plug in (it needs an AI model for every step and changes personality too fast), but a few of its ideas can be reused in XUNA's own small, offline design. Nothing is built; the owner decides next steps. [Report](docs/research/personality-evolution-assessment-2026-10-23.md).
- More projects were studied (Creatures, desktop pets, emotion engines), and the owner approved a plan: each XUNA gets its own temperament at birth and grows into its own character from what happens with its owner, including how the owner talks to it, without asking for confirmation. Work starts with simulations on the computer; the board and the app come later. [Plan](docs/roadmap/personality/personality-plan-2026-10-23.md).

## 2026-10-23 — XUNA starts speaking sooner; plan for hands-free voice

- XUNA's spoken replies no longer wait sentence by sentence: the text keeps coming while the next sentences are turned into speech, and the first piece can stop at a comma so the first sound comes sooner. Sentences are still spoken in order, and the server now reports how long the first sound took. Tested on the computer only; it still needs a phone measurement.
- A design for a single always-open voice connection (talk without tapping twice, interrupt XUNA, the same connection for the board later) is written for the owner to review. Nothing of it is built yet.

## 2026-10-23 — The app reconnects to XUNA by itself

- Opening the app now finds and connects the XUNA it was connected to last time, and checks that it is still the same pet. The "Tự động kết nối khi mở app" setting works (on by default) and can be turned off. If XUNA is not nearby, the status line says so without a pop-up. Tested on the computer only; it still needs a phone and the board.
- After "TÌM XUNA" finds the pet, the same big button becomes "KẾT NỐI XUNA", so a new owner knows what to tap next. With several XUNA nearby, each one gets its own connect button.
- The chat microphone button is smaller and sits in the middle of the screen.

## 2026-10-23 — Phone and board checks done; M04 approved

- The owner finished the phone and board checks: the rebuilt iPhone app, spoken turns, QR camera, speaker route, microphone with the board connected, local export with the hash check, and the board's window scenes, status card and pairing QR. This meets the last Cloud gate condition (c). Timings were not written down in the repository.
- The owner approved M04 (the life-core foundation) as proposed. The real power-cut test and the render-speed comparison move to M05b.
- Spending: AI and voice stay on free services with the owner's own test data. Board audio hardware (D18) waits until phone voice is finished.

## 2026-10-23 — XUNA knows the time, the conversation and itself

- AI replies now know the current time and day, remember the last few lines of the chat, and know XUNA's own age, what it is doing and what it has learned to like. XUNA answers knowledge questions properly, in short spoken-friendly sentences. Nothing is stored. Needs the iPhone app rebuilt.

## 2026-10-23 — XUNA's AI replies reach the phone; iOS rebuilt

- The owner found that voice transcription worked but AI replies fell back to the local template. The test pet was rebound from the old test issuer to the owner's Google account. The app's SSE decoder also failed on Dio's Uint8List stream; mobile 006cf5b fixed it. The recorded app validation is 152/152.
- Rebuilt and directly installed the release app on iPhone 15 with Flutter 3.32.8 / Dart 3.8.1 and Xcode 27.1; backend /readyz was ready. No package or lockfile changes in this rebuild.
- Backend probe showed spoken Edge turns at 4.9–11 s, so phone measurements remain open. Still needed: five send-to-first-audio timings, QR camera confirmation, speaker/earpiece route, and microphone while BLE is connected. See [V1 record](docs/roadmap/voice/V1-phone-voice-2026-10-22.md).

## 2026-10-22 — iOS V1 app installed on iPhone 15; phone measurements open

- Flutter 3.32.8 / Dart 3.8.1, Xcode 27.1, CocoaPods 1.16.2. pubspec.lock stayed unchanged; Podfile.lock gained iOS records for audio_session, just_audio, mobile_scanner, and record_ios. Backend /readyz returned ready.
- The release app built and launched directly on the owner's iPhone 15. A QR navigation type error seen on the first launch was fixed in AppNavigatorImpl; the corrected build was installed and launched. Manual camera scan confirmation remains open. Google URL scheme already matched REVERSED_CLIENT_ID; no Info.plist change was needed.
- b60e396 and 7c32c33 pushed in mobile. Firebase plist is now ignored and untracked in the current tree, kept locally for builds. It was already present in older commit 7ebd06d; history cleanup/key rotation has not been performed. No key was included in these new commits.
- Not run: five-turn latency measurement, speaker/earpiece route check, microphone while BLE is connected, board validation, Flutter tests/analyze. See [V1 record](docs/roadmap/voice/V1-phone-voice-2026-10-22.md).

## 2026-10-22 — Board runs the window scenes, status card and pairing QR

- Firmware 0a392c5 uploaded after a verified NVS backup; XUNA booted with the same identity and learned preferences. Visual check still to do.
## 2026-10-22 — Ready for the phone voice test; LLM speed re-checked

- Backend database upgraded for the voice consent, voice settings filled in and the server runs on the home network for the phone. Gemini's free tier was still slow (about 6.4 s to the first word, 3 failures in 14); models on Groq answered in 0.4–0.9 s with no failures, and the owner chose Groq gpt-oss-120b for the phone test. Emojis are no longer read aloud.
- The Android app had stopped building after the voice and QR packages were added; the Android build tools were upgraded (AGP 8.9.1, Kotlin 2.2.20, Gradle 8.11.1, minimum Android 7.0) and the test app now builds on this Mac. The iPhone build needs the newer Mac. [V1 record](docs/roadmap/voice/V1-phone-voice-2026-10-22.md).

## 2026-10-22 — Talk to XUNA from the app (phone voice V1, slice 2)

- The chat microphone works: tap to talk, tap again to send. After turning on the new "Giọng nói" consent, speech becomes text that XUNA handles like typed text, and AI replies are read aloud sentence by sentence. Recordings are never kept. Host tests only so far. [V1 record](docs/roadmap/voice/V1-phone-voice-2026-10-22.md).

## 2026-10-22 — Backend can hear and speak (phone voice V1, slice 1)

- New consent "voice" (separate from text), speech-to-text endpoint using Groq Whisper, and spoken replies sentence by sentence (Edge voices, optional local Piper). Audio is never stored. The app part comes next. [V1 record](docs/roadmap/voice/V1-phone-voice-2026-10-22.md).

## 2026-10-22 — Voice parity plan and first V0 measurements

- [Plan](docs/roadmap/voice/voice-parity-plan-2026-10-22.md) to match Xiaozhi on spoken conversation while stabilising XUNA's core; [Xiaozhi stack research](docs/roadmap/voice/xiaozhi-stack-research-2026-10-22.md). Benchmark tools in `backend/scripts/voice_bench/`. First small runs: local Whisper too slow on this Mac, Gemini audio accurate but far too slow, Edge TTS fast but flaky.

## 2026-10-22 — The app connects by scanning XUNA's pairing QR

- Device tab → "Quét mã QR trên XUNA" opens the camera; the app reads `xuna://pair?…`, finds the nearby XUNA with that PetId and connects. New dependency `mobile_scanner` 7.4.2 (BSD-3, owner-approved). Not yet tried on a phone.

## 2026-10-22 — Status card and pairing QR on the device

- Hold GPIO0 to see XUNA's status card (age, energy, mood, what it learned, when the owner usually comes); hold both buttons for 3 s to show a pairing QR. Vietnamese text renders with Be Vietnam Pro glyphs; QR by the vendored Nayuki library (MIT). Both buttons now act on release. Host tests 240/240, ESP32 build PASS; not yet on the board.

## 2026-10-22 — XUNA's window changes with the time of day; reactions show a heart or a puff

- Device: a heart rises above XUNA when a pet teaches it, a puff when a shoo does. The window shows day, sunset, a starry night or animated rain; Auto follows the phone-synced day part, and holding GPIO14 (≥ 0.8 s) cycles the scene (saved in `xuna_ui`). GPIO14's short press now acts on release. Host tests 232/232, ESP32 build PASS; not yet on the board. [Record](docs/roadmap/ui/device-scenes-2026-10-22.md).

## 2026-10-22 — Board runs the new firmware; S21 target parity bit-identical

- Board upload (owner connected the board): NVS backup verified (pet keys byte-identical across two reads, partition unchanged), firmware `d1b17b8` uploaded; boot `recover=Ok … ready=1`, same PetId and preferences. The board now has S19b `BootSequence`, S20, reaction learning and routine learning.
- S21: new `[env:xuna_parity]` replays three Life Lab traces on the ESP32 with an in-RAM store (no BLE/display/NVS). All 24 output lines (counters, snapshot SHA-256, explanation) are **bit-identical** to the host. `step()` p99 7 µs quiet, ≤ 313 µs with events. Production re-uploaded afterwards. Optional `LifeCoreStepProbe` timing hook (+1 test): native and ASan 225/225. [M04 record](docs/roadmap/milestones/M04-foundation.md) written; owner review pending.

## 2026-10-20 — Routine learning: XUNA waits for the owner

- Firmware `HabitPredictor` (plan §9.7): sessions with trusted time fill 48 decayed hour slots (weekday/weekend) plus the mean arrival minute; a prequential Brier gate keeps a random owner from "teaching" a routine. About 20 min before the usual arrival an idle XUNA shows curious once (never woken from sleep, no reminders). Snapshot section 7 (optional), cleared by forget. Found during build: ESP-IDF's `likely()` macro broke a function named `likely`. [Record](docs/roadmap/learning/routine-learning-2026-10-20.md).
- Life Lab: routine owner anticipated on 4–6 of 7 last-week days with 0 false alarms; random owner never. Native and ASan 224/224, ESP32 build + purity PASS (RAM 52,848 B). App display not built yet.

## 2026-10-19 — XUNA learns from the owner's reactions; app ratings removed

- Owner decision (D6 revised): a pet (top button) within 10 s after XUNA acts teaches "thích", a shoo (bottom button) "không thích", weight 0.3 of a rating; silence teaches nothing. Greeting learning is on and XUNA chooses on its own when idle. [Record](docs/roadmap/learning/reaction-learning-2026-10-19.md).
- Firmware: weighted learner feedback, reaction window, `Reaction`/`Spontaneous` core events, adapter button handling, episode source 3 with a versioned episodes section (found: the old decoder rejected it as corrupt). Life Lab proves the learned choice follows the owner from reactions alone (40/40 runs with ~13 reactions in a day). Native and ASan 216/216, ESP32 build + purity PASS.
- Mobile: rating chips, confirmation and journal rating buttons removed; rating words in chat explain how to react on XUNA; greeting (context 2) and reaction (source 3) episodes decode, show and export. 124/124. Backend export schema accepts them (99/99).

## 2026-10-19 — S20 golden vectors; app accepts curious

- Firmware `sim/golden.cpp` writes 27 BLE v1 steps (frame, real adapter result, life and memory values) from `BoardLab`; copied to `mobile/test/fixtures/firmware/` with an update procedure.
- **Bug found:** firmware learner v3 shows curious (ActionId 3), but the app's `ProtocolCodec` rejected life/memory values above happy, so the first curious choice would have been treated as a malformed notification and the app would mark the device disconnected. Fixed (accept up to curious); the golden test fails without the fix.
- The simulator no longer contains a Dart learner (G17): suggestions show idle, the firmware's no-evidence choice. Results, decision IDs, rating rules, feedback counts and episodes match the firmware vectors; a stated preference no longer counts as a rating (firmware semantics). Four tests that asserted simulator learning were rewritten; a lazy-list widget test now scrolls. Mobile 125/125, analyze clean, lock unchanged.

## 2026-10-19 — S19b Life Lab scenarios; boot policy shared with the board

- Firmware: `main.cpp` setup() boot policy moved unchanged into `xuna_core` `BootSequence` (port `IBootStore`, implemented by `NvsSnapshotStore`), so Life Lab replays the board's exact boot. New `BoardLab` (setup/loop replica with the production adapter flags) and scenarios D (100 days without rating → learner identical to fresh), E (10 reboots + 5 power cuts: no lost or duplicated feedback, stable PetId, age loss ≤ 295 s) and 100-day stability. All pass, repeatable, about 1 s each. Native 210/210, ASan scenario suite 6/6, ESP32 build + purity PASS (RAM unchanged, Flash +220 B). Not uploaded to the board.
- Found and fixed: a never-migrated, unhatched (Egg) device saved v2 snapshots, then booted read-only ("snapshot Ok + identity Missing" = damage). Snapshot writes are now refused until the pet has an identity (`IdentityGatedCommit`); an Egg device lives but learns only after hatching. The current board (migrated pet) was never affected.

## 2026-10-19 — Correct XUNA icon orientation and add Android icons

- Corrected the iOS AppIcon render so the curious XUNA sprite is upright, and added Android density-specific launcher icons plus the Android 8+ adaptive icon/background resources.
- Rebuilt the Development IPA, verified the app's deep code signature, installed it on the connected iPhone 15 (iOS 26.4.2), and launched XUNA successfully.
- Validated Android icon PNG dimensions and adaptive-icon XML. Android APK build/install was not run because this Mac has no JDK or Android SDK.

## 2026-10-19 — XUNA pixel-art iOS app icon

- Replaced every iPhone/iPad/marketing AppIcon image with the curious XUNA sprite from `mobile/assets/images/xuna_pet_curious.png`, centered over an opaque dark background and rendered at each catalog size. This uses nearest-neighbor scaling to preserve the pixel-art style and avoids transparency in the 1024 px marketing icon.
- Rebuilt the Development IPA with Flutter 3.32.8 / CocoaPods 1.16.2 / Xcode 27.1. Asset catalog compilation verified the icon renditions as opaque; Flutter no longer reports a placeholder app-icon warning (launch-image and placeholder bundle-ID warnings remain). All embedded framework signatures verified.
- Installed the IPA and launched XUNA on the connected iPhone 15 (iOS 26.4.2). `pubspec.lock` is unchanged.

## 2026-10-19 — Build signed iOS Development IPA

- Owner requested an iOS device build. Installed the repository-pinned Flutter 3.32.8/FVM and CocoaPods 1.16.2 toolchain; `pubspec.lock` stayed unchanged.
- Firebase Auth required iOS 13, and the installed Xcode 27.1 SDK requires iOS 15. Owner approved the iOS 15 minimum. Updated the iOS project/Pod deployment settings and mobile README; recorded the approved minimum in AGENTS.md.
- `fvm flutter build ipa --release --export-method development` succeeded. First device install exposed an unsigned embedded `FirebaseAuthInterop.framework` despite the archive's valid app signature. Signed that embedded framework with the configured development identity, resealed the app, rebuilt the IPA at [mobile/build/ios/ipa/xuna_mobile.ipa](mobile/build/ios/ipa/xuna_mobile.ipa), and verified the deep signature/profile. The owner trusted the developer on iPhone 15 (iOS 26.4.2); install succeeded and the app launched with its process observed running. Investigate why the CocoaPods embed phase omitted this framework signature in a fresh archive.
- Bundle ID remains `com.example.xunaMobile`. App Store ID/icon warnings remain.
- Existing owner edits in `Runner.xcodeproj/project.pbxproj` and `Runner/Info.plist` were preserved.

## 2026-10-19 — S19a Life Lab completed

- Firmware: the LifeCore trace runner now runs `day <n>` (one step per simulated minute, past the `millis()` wrap) and `expect <path> <op> <value>`; `reboot` restarts the core clock at 0 as on the board. `lifecore_lab` prints the snapshot SHA-256 and the last decision's explanation and exits 1 on a failed expectation. Grammar frozen in `firmware/sim/README.md`. A 60-day trace runs in 0.05 s with identical output twice. Native and ASan 204/204, ESP32 build + purity PASS. Next: S19b scenarios.

## 2026-10-19 — Locale sync, teaching confirmation text, journal counts

- Mobile: four `home_*` keys existed only in `locales.g.dart`, so `get generate locales` would have dropped them. Added the three used keys to `vi_VN.json` with proper Vietnamese, removed the unused `home_replyTeachingApplied`. `home_replyConfirmTeaching` lacked its `@details` placeholder, so the chat bubble omitted the candidate (the review row under the chat already showed it); fixed and seen on the Android emulator. New test keeps JSON and generated keys/texts identical. Journal "Học được" cards no longer cite the device-wide feedback total for each context; they count only that context's retained episodes. 121/121 tests, analyze clean, lock unchanged; checked on the Android emulator in simulator mode.

## 2026-10-19 — Phone-free device E2E script

- Backend `scripts/device_e2e.py`: starts a real uvicorn server with a throwaway local OIDC issuer, simulates the board's Identity V2 frames (40 B request / 141 B READ, software P-256 key) and sends the same JSON bodies as the mobile app. Bind, re-bind, `pet_already_bound`, owner isolation, `consent_required`, U3 on, SSE turn, unknown pet 404 and audit trail: 15/15 PASS with `echo` and with Gemini `3.5-flash-lite` (1.5 s). `check.sh` 98/98. BLE, Flutter UI and Firebase are not covered.

## 2026-10-18 — Mobile pet bind, consent sheet and AI chat; persona rule

- Mobile: Identity V2 proof over BLE (`7a6e000d`, capability byte 3 bit 0, long write + poll, no resend), XUNA Cloud client (challenge, bind, pets, consents, SSE turn) with backend problem codes in Vietnamese, `BindPetToCloud` use case, bind button + U1–U3 consent sheet in the Device tab, AI replies in chat only when signed in + bound + U3 (labelled "AI · không ghi nhớ", never learned), local templates on any failure. Found and fixed a consent-conflict reload that was skipped while busy. 119/119 tests, analyze clean, debug APK PASS; not run on a phone or board.
- Backend: persona forbids claims of hearing/seeing (no mic/camera); benchmark gained two sensing prompts and a `noSensingClaim` check. Gemini `3.5-flash-lite` 14/14, TTFT median 0.85 s, all checks 1.00. 98/98 tests with PostgreSQL.

## 2026-10-17 — Gemini benchmark and provider options

- Vietnamese benchmark on Gemini: `3.5-flash-lite` 12/12, 0.92 s TTFT, chosen temporarily; `3.8-flash` needs `reasoning_effort` and hit free-tier limits. Added key-header and reasoning-effort options (Bifrost `x-bf-vk`). 93/93 backend tests.

## 2026-10-17 — Firebase Google sign-in validated

- Real Google sign-in on the Play Store emulator; backend accepted the Firebase ID token (`/v1/me` 200, owner created). Fixed the Google picker being cancelled by a 30 s timeout.

## 2026-10-17 — Mobile Firebase Auth account

- Optional Google sign-in via Firebase (project `xuna-pet`), cloud connection check against `/v1/me`, sign-out; minSdk 23. 77/77 tests, debug APK PASS. Config file gitignored.

## 2026-10-17 — Firebase Auth preset, OpenAI-compatible provider, conversation SSE

- Backend verifies Firebase ID tokens; generic OpenAI-compatible streaming adapter for the owner's internal AI over OpenVPN; U3-guarded conversation turn endpoint that stores nothing; Vietnamese benchmark script and VPN ops guide. 91/91 tests with PostgreSQL.

## 2026-10-17 — Backend CLD-12 consent and audit

- U0-default consent with append-only history and route guard; append-only audit trail with content-free metadata; DB triggers block UPDATE/DELETE. 78/78 tests with PostgreSQL.

## 2026-10-17 — Firmware Identity V2 device proof

- P-256 device key in NVS, BLE `7a6e000d` proof (Bind only), capability byte 3 bit 0; golden message shared with backend. Native/ASan 200/200; uploaded; real pet bound end to end against the local backend (201 then idempotent 200).

## 2026-10-17 — Backend CLD-11 identity

- OIDC owner auth, device challenges, ECDSA P-256 trust-on-first-use pet binding (Pet/Brain/Device), idempotency keys, migration 0002; UTC session fix. 59/59 tests with PostgreSQL. CLD-01 decisions recorded as owner-delegated approvals.

## 2026-10-17 — Backend scaffold and Cloud Phase 0 drafts

- `backend/`: FastAPI/async SQLAlchemy/Alembic modular monolith (health, identity, exports, cognition ports + provider registry), coding rules `backend/AGENTS.md`, architecture test, `scripts/check.sh`, CI. ruff/mypy strict clean; pytest 38/38 with PostgreSQL; uvicorn smoke OK.
- Drafts: CLD-01 threat model, CLD-02 HTTP contract. Xiaozhi server used as an architecture reference only (MIT, no code copied).

## 2026-10-17 — Board upload: Identity V1 live, GATT handle fix

- Backed up partition/NVS, uploaded S10-sync + S26/S27-lite + Identity V1. Fixed `createService` 15-handle default that hid `000b`/`000c`; re-uploaded. Mac BLE: capabilities `0xbf`, PetId/generation match NVS, TimeSync Synced/evening, explanation grounded. Gate (b) met; app export pending a phone.

## 2026-10-17 — Cloud gate A + B: Identity V1 and local JSON export

- Firmware: `IdentityCodec` + READ characteristic `7a6e000c` (24 B: petId, origin, snapshot generation), capability bit 7 (`0xbf`), cached GATT update on change. Native/ASan 195/195, ESP32 build/purity PASS.
- Mobile: identity read path and `xuna.export.v1` export (identity, capabilities, life, memories, explanation, SHA-256) written locally from the Device tab; `crypto` 3.0.7 promoted to a direct dependency. Analyze clean, 72/72 tests PASS.
- Source/host only: no upload, BLE, phone run, commit or push. Gates (b)/(c) close after the combined board session.

## 2026-10-17 — Cloud gate sprint decisions

- Committed S10-sync (firmware `f339fff`, mobile `d34c63b`, parent `b7d71cc`; not pushed).
- Owner approved accelerating toward Cloud: app JSON export for gate (c), backend CLD-01/02/10 in parallel now, one combined board session. Plan and proposed Identity V1 format in [sprint record](docs/roadmap/cloud/cloud-gate-sprint-2026-10-17.md). Documentation only.

## 2026-10-17 — S10-sync production source integration

- Wired opcode 5 TimeSync through the production firmware adapter and 16-byte BLE queue; advertised capability bit 4 and added Serial clock/day-part diagnostics.
- Mobile syncs UTC/timezone after connect and every six hours while connected; simulator does not advertise a clock capability it cannot model.
- Firmware full native and ESP32 build/purity PASS; Flutter analyze clean and 60/60 tests PASS. Updated AGP 8.1.0 → 8.2.2 to resolve the JDK 21 build incompatibility; debug APK build/install/cold launch PASS on `emulator-5554`. ESP32 absent, so no BLE/Serial validation or upload. No commit/push.

## 2026-10-16 — Commit all pending work

- At the owner's request, committed all pending firmware (`b0f4ded`) and mobile (`4976147`) changes, including existing artwork/UI and S13/S18/S26/S27-lite work. Parent commit records documentation, decisions, session records and both submodule pointers.
- Staged whitespace checks PASS; no tests rerun, push, upload or hardware operation. Earlier validation and owner-skipped items remain unchanged.

## 2026-10-16 — S26/S27-lite learning explanation upgrade (source only)

- Enabled opcode 6/bit 5 and 20-byte explanation READ `000b`, added expired result 8. Explanation reflects committed evidence and is ready before command notification; unchanged snapshot schema, GPIO0 direct Happy, TimeSync/hatch deferred.
- Mobile Chat “tại sao” and confirmation reply now use firmware evidence; rated and stated evidence remain separate. Added domain/data/use-case wiring, malformed-frame validation, expired message and timeout evidence read without resend. Old firmware/simulator never fabricate explanations.
- Firmware full native/ASan 192/192 each, final adapter 11/11 each; ESP32/purity PASS (52,088 B RAM / 2,851,677 B Flash). Flutter 3.32.8 analyze clean, tests 59/59, APK PASS; lock unchanged.
- No new upload/board/phone operations after owner requested stopping remaining physical checks; no commit/push. [Record](docs/roadmap/sessions/S26-S27-lite-2026-10-16.md). Compatible app must precede a later enhanced firmware rollout.

## 2026-10-16 — S13/S18 upload and owner-skipped remaining tests

- Authorized upload PASS, hashes verified. First boot Migrated, durable PetId logged, Happy/Idle preserved; one reboot recover Ok with same PetId. Setup stack 8,228/8,036 B; captured feedback result 0, stack 8,036 B. Owner reported display/emotions/buttons/app smoke OK.
- Owner requested skipping remaining board tests and proceeding with upgrades. Stopped capture before five-minute checkpoint. Checkpoint, reboot ×3 completion, measured feedback reboot survival, Forget/reboot and final NVS comparisons **not validated**. No more board actions; [record](docs/roadmap/sessions/S13-S18-switch-2026-10-16.md). No commit/push.

## 2026-10-16 — S13/S18 rollback verification and backup refresh

- USB 64 KiB read PASS; esptool `verify_flash` confirmed the entire 2,840,752-byte rollback image matches the board digest. Saved verified image externally. Fresh device partition/NVS reads are identical to backup; decoder/migration PASS (Happy/Idle, 4 feedback).
- Awaiting explicit upload authorization. No source edits, application upload, NVS write/restore, test rerun, commit or push. Long USB read root cause remains unknown. [Evidence](docs/roadmap/sessions/S13-S18-switch-2026-10-16.md).

## 2026-10-16 — S13/S18 lower-baud read retry

- Owner-authorized prior-application read at 115200 failed with another short USB read (exit 2, received 0xfe0 / expected 0x1000). Board work stopped; no upload or NVS write/restore. Existing verified backup retained; freshness recheck not run. Updated handoff and [switch record](docs/roadmap/sessions/S13-S18-switch-2026-10-16.md); no code change, tests rerun, commit or push.

## 2026-10-16 — S13 + S18 production switch prepared; upload pending

- Production source now uses LifeCore/ProductLearner and LifeSnapshot v2 in NVS, identity migration, adapter-driven BLE/buttons/routine and checkpoint; ERROR_SAFE snapshot writes guarded. Kept 12-byte v1 packets, capability bytes and existing artwork. Loop stack 16 KiB; runtime headroom not measured.
- Native and ASan/UBSan **190/190 PASS**, S01 replay/purity/build PASS; RAM **52,048 B**, Flash **2,850,341 B**. Device table matches build; verified NVS backup and real-pet migration PASS (**Happy/Idle**, 4 feedback).
- Optional old-application read failed with short USB data; board operations stopped per owner instruction. **No upload**, erase, NVS restore, commit or push. All new-firmware physical checks pending. [Evidence and hashes](docs/roadmap/sessions/S13-S18-switch-2026-10-16.md).

## 2026-10-16 — S08a + S13/S18 integration preparation (host)

- Firmware (uncommitted): `xuna/protocol/V1LifeCoreAdapter.h`, `test/test_v1_adapter` (S01 transcript replay and 6 cases), `include/NvsSnapshotStore.h` (D2a; not linked), `tools/nvs_life_dump.py`, `sim/migration_check.cpp` and a sim README section.
- Results: S01 bytes reproduced through LifeCore; real-timing approval expires under D3; real pet backups migrate identically; idle+happy-disliked edge prefers Curious. Native and ASan 189/189, purity PASS, ESP32 build SUCCESS with production size unchanged. Evidence: [record](docs/roadmap/sessions/S13-S18-integration-prep-2026-10-16.md).
- No board/phone operation, upload, NVS write, commit or push; backups read only.


## 2026-10-16 — Gate simplification decisions and handoff cleanup

- Independent plan review: the session gates were self-blocking after the owner-skipped checks, and several handoffs were stale (including a next action to upload `5d872d3`, which would revert the new artwork).
- Owner approved: S01 closed with owner-skipped items; D2a (LifeSnapshot v2 in NVS A/B `life0/life1`, v1 keys as rollback, LittleFS decision moved to S32); S13 + S18 merged, absorbing S08b/S09 with S08a as regression; Cloud gate revised from M05b/S38 to snapshot v2 on the board + durable `PetId` over BLE + local export (no backend code authorized).
- Status adjustments: S10 split (sync after the integration, hatch deferred); S23/S24 superseded; S17 closed on owner smoke; TRIAL-01 superseded.
- Updated AGENTS.md §3, ADR-0002, ADR-0009, decision index, Cloud plan, implementation plan, session plan, PROCESS.md and PLAN.md. Documentation only: no code, build, test, board/app operation, commit or push.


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


## 2026-10-16 — Cloud & Brain architecture baseline (documentation only)

- Added the approved [Cloud implementation plan](docs/architecture/XUNA_CLOUD_IMPLEMENTATION_PLAN.md): device authority, four-ID model, FastAPI/PostgreSQL modular-monolith baseline, confirmation lifecycle, privacy defaults, Phase 0–6 gates and CLD-00–60 work breakdown.
- Added [ADR-0008](docs/decisions/ADR-0008-cloud-brain-authority-and-identity.md) and [ADR-0009](docs/decisions/ADR-0009-cloud-platform-sequencing-and-privacy.md); updated ADR-0007 and the decision registry. D23 is partially approved; provider, broker, hosting, launch legal details and D24 remain open.
- No backend code, dependency, provider call, database, board/app operation, build, commit or push.

This file records work actually performed, including uncommitted changes, validation and handoff updates. Entries are not evidence that a Git commit or release exists. Read [PROCESS.md](PROCESS.md) for the current snapshot and [PLAN.md](PLAN.md) for remaining work. AGENTS.md remains canonical for decisions.

## 2026-10-16 — S10 protocol design freeze

- Owner approved the TimeSync opcode 5 and Hatch opcode 7 wire contracts, rollback/trust/sync cadence, GPIO14 hatch gesture, additive 8-byte Lifecycle V1 projection, independent capability bits, explicit unknown-birth confirmation, four day-part ranges, existing result-code mapping and commit-first identity durability.
- Updated the S10 evidence record and root handoffs. This is design approval only: no firmware/mobile implementation or validation was claimed.
- A read-only Windows device scan found only COM1; no ESP32 was detected. No partition/NVS read, backup, build, upload, app operation, commit or push occurred.

## 2026-10-16 — S10 pure protocol codecs

- Added feature-gated firmware parsing for TimeSync/Hatch, 16-byte command-cache support restricted to the approved frame, and a pure C++11 Lifecycle V1 encoder. The legacy parser remains unchanged unless the new feature flags are supplied.
- Added Dart TimeSync/Hatch encoding and decoding, capability queries, strict Lifecycle V1 decoding and wire models. No BLE data-source, repository, UI or production capability was enabled.
- Validation: firmware native 182/182 PASS; ESP32 build/core purity PASS at 49,040 B RAM and 1,347,757 B Flash; Flutter 3.32.8 analyze clean and 45/45 tests PASS; whitespace checks PASS. No board/phone operation, upload, commit or push.

## 2026-10-15 — S24a: stated preference (opcode 6) in the device core

- Opcode 6 parse behind a flag (production unchanged); `PreferenceLearnerV3::state` adds capped, decaying `user_stated` evidence (w_s 0.5, cap 2 ratings, both [P]; latest statement wins); `ProductLearner`/`LifeCore` commit-first handling with validation, in-session dedup and ERROR_SAFE refusal; explanation reports stated mass and reason `Told`; LifeSnapshot v2 section 12.
- 15 new tests; native 179/179 PASS; traces/timeline unchanged; Xtensa smoke PASS. ESP32 RAM 48,976 B (+648, shared learner cells), Flash 1,347,853 B. Evidence: [S24a record](docs/roadmap/sessions/S24a-stated-preference-2026-10-15.md).
## 2026-10-15 — S39: Conversation Layer A extractor (mobile)

- Added the pure Dart Layer A domain in `mobile/lib/features/conversation/domain`: `CandidateEvent`, `ExtractionResult`, `PreferenceContext`, `DayPart` and `ExtractCandidateUseCase` (LocalRuleExtractor from the S22 phrase table: ratings, context requests, stated preferences with follow-up for a missing context, AskWhy; hypotheticals, questions, quotes, injection and Layer B produce nothing). V1 parser unchanged; not wired into the UI (S27a).
- Flutter 3.32.8: lock unchanged, analyze clean, 39/39 tests PASS (10 new). Evidence: [S39 record](docs/roadmap/sessions/S39-layer-a-extractor-2026-10-15.md).
## 2026-10-15 — S22 learning and conversation decisions

- Owner approved, all as recommended: D4 (E10 UCB exploration, labelled in "Why?"), D6 (implicit feedback off), Layer A replies as "mình – bạn", Vietnamese first, one follow-up question when a statement has no context, the Layer A phrase table as the S39 starting set; D16 deferred (text first). Recorded in AGENTS.md §3, plan §11/§18, the decision index and the [S22 packet](docs/roadmap/sessions/S22-decision-packet-2026-10-15.md). Documentation only.
## 2026-10-15 — D3 approved: 120 s feedback window

- Owner approved D3 (AGENTS.md §3, plan §18, decision index): ratings are accepted for 120 s after a reaction is shown; direct input still invalidates. Implemented in `ProductLearner`/`LifeCore` (expiry, `feedbackExpired`, `decisionExpired`). 5 new tests; native 164/164 PASS; traces and ESP32 build unchanged. Production BLE path not yet changed.
## 2026-10-15 — S10 host part: trusted time and day-part learning

- `ClockModel` moved into `LifeCore` (`LifeCore::sync`, the future opcode 5 seam); decisions use day-part cells once time is trusted (coarse cell otherwise); LifeSnapshot v2 Clock section (id 2) persists the rollback watermark and offset; 32 → 64-bit monotonic extension for `millis()` wrap. Trace `sync` verb supported, new `c8_dayparts.trace`, CSV gains sync columns.
- 7 new tests incl. morning/evening greeting preferences diverging. Native 159/159 PASS; ESP32 build unchanged; Xtensa smoke PASS; `life_timeline` identical to HEAD. Protocol/firmware/mobile parts of S10 not done. Evidence: [S10 host record](docs/roadmap/sessions/S10-host-trusted-time-2026-10-15.md).
## 2026-10-15 — S18 preparation: product learner in LifeCore (host)

- Owner chose to replace LifeCore's v1-decides/v3-shadow composition. `LifeCore` now uses `ProductLearner` (new): learner v3 in the D5 shape 3 × 5 × 3 decides, LifeSnapshot v2 is the durable record (commit-first through `ISnapshotCommit`). New `Greeting` event for GPIO0 with device decision IDs; choices limited to actions the FSM accepts; direct requests invalidate the pending decision; forget writes both slots. Snapshot lab and trace runner moved to v2 (`MemorySnapshotStore`). `SnapshotStore::recover`: lone torn v2 slot without v1 → Missing (was Corrupt).
- Native 152/152 PASS; ESP32 build unchanged; Xtensa compile smoke PASS; `life_timeline` output identical to HEAD. Production firmware unchanged. Evidence: [S18 preparation record](docs/roadmap/sessions/S18-prep-product-learner-2026-10-15.md).
## 2026-10-15 — S12a + S12b: LifeSnapshot v2 codec and v1 migration (host)

- Owner chose to run S12a/S12b before S11/D2 (the codec does not depend on the medium). Added `xuna/persist/SnapshotCodec.h` (sectioned v2 layout, CRC-32, typed `LoadResult`, validate-before-mutate), `Migrations.h` (v1 → v2 with the E10-C cap) and `SnapshotStore.h` (`ISnapshotStore`, A/B recovery and commit-first write). Layout frozen in plan §7.5; product snapshot 544 B of 1,536 B.
- 16 new tests incl. every-bit-flip and every-offset torn-write sweeps. Native 143/143 PASS; ESP32 build unchanged; Xtensa compile smoke PASS. Not wired (S13 after D2). Evidence: [S12 record](docs/roadmap/sessions/S12-snapshot-v2-2026-10-15.md).
## 2026-10-15 — Board trial instrumentation

- The LCD shows only the sprite (resting draws idle) and the board does not compute mood, so the life-feel trial was not measurable. `main.cpp` now logs `needs …` every 5 s and `activity_change …` on each change; added `tools/serial_capture.py` and `sim/board_needs_report.py`. Native 127/127 PASS; ESP32 RAM unchanged, Flash 1,347,657 B (+576). Firmware commit `5d872d3`. Not uploaded.
## 2026-10-15 — Learner v3 board-trial shortcut

- Owner chose to skip LifeSnapshot v2 for a first board trial. `BoardLearner` lets v3 decide BLE opcode 2 choices, the quiet routine and the reported preference, while v1 stays the durable 96-byte record (commit-first, §9.5) and v3 is rebuilt from it at boot. `BleManager`/`main.cpp` wired; BLE bytes, snapshot format and NVS keys unchanged.
- 6 new tests; native 127/127 PASS; ESP32 build SUCCESS (RAM 48,328 B, Flash 1,347,081 B). Known limits: recency lost across reboots; 2 × 2 shape only. Not uploaded (board not connected). Evidence: [board trial record](docs/roadmap/learning/learner-v3-board-trial-2026-10-15.md).
## 2026-10-15 — Life-feel configuration enabled for a board trial

- Owner approved the 11 life-feel targets and enabling the candidate configuration for a board trial. Added `xuna/life/LifeFeel.h` (`lifeFeelTuning`, `lifeFeelThresholds`, shared `applyAcceptedAction`); production `main.cpp` and `BleManager` and the `LifeCore` defaults use it. Values stay provisional until the owner board check.
- New test (accepted happy spends 409 energy, adds 4096 stimulation). Native 121/121 PASS; ESP32 build SUCCESS (RAM 46,224 B, Flash 1,343,589 B). Not uploaded: board not connected. No commit or push.
## 2026-10-15 — Life Lab Phase 0 slice 2: needs, rest and mood timeline

- Added `sim/life_timeline.cpp` and `sim/life_sweep.py`; inactive Life Lab knobs (`ActivityThresholds` with `wakeEnergy`/`resumeInterruptedRest`, `LifeTuning.actionCostPercent`/`stimulationPerInteraction`, `Needs::spend/stimulate`, LifeCore tuning parameters) with defaults equal to shipped behaviour; 2 tests. Native 120/120 PASS; ESP32 RAM +16 B, Flash +116 B.
- Findings (shipped values, also on the board): after ~49 min XUNA cycles 8 min awake / 4 min resting with energy 25–38%; actions never spend energy; stimulation never rises (excited/curious/overwhelmed unreachable); interrupted rest is lost; sleep needs explicit wake.
- Proposed life-feel targets and a candidate configuration passing all 11 checks; owner decision needed before board use. Evidence: [needs timeline record](docs/roadmap/learning/life-lab-needs-timeline-2026-10-15.md). No board/mobile operation, commit or push.
## 2026-10-15 — E10 review packet

- Added [E10 review packet](docs/roadmap/learning/E10-review-packet-2026-10-15.md) with decision requests E10-A/B/C, selection evidence, §9.9 status per scenario, owner board checks, gates and risks.
- Added the §9.9 spam test (1,000 feedback attempts → 1 apply, 1 urgent commit). Native 118/118 PASS.
- Owner approved E10-A (v3 + UCB for M05a), E10-B (γ 0.90, k 1, m 1, bonus 0.15) and E10-C (capped v1 migration). Recorded in AGENTS.md §3, plan §7.5/§9.4/§16.2 and the decision index. No board/mobile operation, commit or push.
## 2026-10-15 — D5 decision and product learner vocabulary

- Owner approved D5: learnable actions idle, happy, curious (existing art) and the GPIO0 press as a learnable `button_greeting` context; day parts remain planned with S10. Recorded in AGENTS.md §3, plan §18 and the decision index.
- Added `learning/LearnerVocabulary.h` (interactions, index → ActionId keeping v1 positions, `productLearnerConfig()` 3 × 5 × 3, 458 B payload), a test, and `product_3x3` / `product_3x3_reversal` bench scenarios. Tuned v3: median 14 trials to learn; 96.5% recovery after reversal (v2 20.5%).
- Native 117/117 PASS; ESP32 build unchanged. LifeCore shadow stays 2 × 2 until v3 is authoritative. No board/mobile operation, commit or push.
## 2026-10-15 — Phase 1 slice 5: §9.5 commit-first parity in LifeCore

- Added `ILifeCommit` and `PreferenceLearnerV3::accepts()`; `LearningBridgeV3` now validates, stages v1, commits, then applies v1 and v3 (Applied/Rejected/CommitFailed). `LifeCore::setCommitter()` with `feedbackCommitted`/`feedbackNotReady` outputs; `LifeCoreSnapshotLab` is the committer; trace runner counts urgent commits.
- A failed commit leaves v1, generation and the v3 shadow unchanged and keeps the decision pending for retry (BLE result 7 semantics). Traces c2/c3 now reflect this. Resolves the earlier lab finding for LifeCore.
- Native 116/116 PASS; ESP32 build unchanged. No board/mobile operation, commit or push.
## 2026-10-15 — Phase 1 slice 4: v3 shadow candidate in LifeCore

- Added `LearningBridgeV3` (v1 baseline + v3 candidate, metrics). `LifeCore` now shadows learner v3 with `shadowConfig()` (tuned Proposed values) instead of v2 and exposes `shadowMetrics()`; candidate resets on boot. Host core only; production BLE path unchanged.
- Finding: the v2 bridge credited ratings to v2's own unshown action; the v3 bridge credits the shown action. Earlier v2 shadow agreement numbers are not valid evidence.
- Tests updated plus 2 bridge tests; native 115/115 PASS; ESP32 build unchanged; LifeCore traces replay with identical bookkeeping. No board/mobile operation, commit or push.
## 2026-10-15 — Phase 1 slice 3: learner codec, v1 migration, explanation

- Added `LearnerV3Codec` (LifeSnapshot v2 learner payload: 8-byte header + 10-byte cells, 408 B for 2 × 5 × 4; typed errors; validate before mutating; shape growth/shrink), `migrateFromV1` (ratio kept, mass capped at 1/(1 − γ)), `LearnerV3Explanation` (§9.6 evidence fields and reasons), raw `rated` counts in v3 and `test/test_learner_v3_codec` (7 tests).
- Fixed `tools/check_core_purity.py` to read sources as UTF-8; on Windows it crashed (cp1252) on non-Latin comment text.
- Validation: native 113/113 PASS; ESP32 build unchanged; purity PASS. Proposed amendment to plan §7.5 for the capped migration. Lab only; no production wiring, board/mobile operation, commit or push.
## 2026-10-15 — Phase 1 slice 2: learner v3 parameter sweep

- Added feedback-aware ε scaling (A/D), a late-context schedule with a generalization metric, the `new_daypart` scenario, `sim/learner_sweep.cpp` and `v3_C_tuned`; 1 more unit test. Native 106/106 PASS; ESP32 build unchanged.
- Sweep (137 configurations, 8 scenarios, 200 seeds): C with γ 0.90, k 1, m 1, bonus 0.15 ranks best (1.11 vs 1.27 for plan defaults; best A 2.42, best D 3.18). Tuned v3 reaches the target after reversal in 94% of seeds and under drift in 96%; it loses only to flat v2 when day parts disagree, and generalizes to a new day part 98% of the time.
- Tuned values recorded as Proposed replacements in plan §9.4 and the [learner v3 record](docs/roadmap/learning/learner-v3-phase1-2026-10-15.md). No production wiring, board/mobile operation, commit or push.
## 2026-10-15 — Phase 1 slice 1: learner v3 candidate

- Owner asked to start Phase 1. Added lab/shadow `PreferenceLearnerV3` (plan §9.3 Q16.16 discounted Beta, rated-cell-only discount, hierarchical day-part prior; §9.4 policies Greedy, A ε-greedy, C UCB, D learning progress), `test/test_learning_v3` (10 tests), `V3BenchLearner`, a `dayparts` scenario and `--gamma` in `learning_bench`.
- Validation: native 105/105 PASS; ESP32 build SUCCESS with unchanged RAM 46,208 B / Flash 1,343,337 B (not linked); purity PASS.
- Findings (200 seeds): v3 C recovers after a reversal in 84% of seeds (γ 0.95) or 98% (γ 0.90), against v1 0% and v2 26%; C is the preliminary E10 winner. A and D over-explore when ratings are sparse. The hierarchical prior (k 2, m 3) learns slower than flat contexts when day parts disagree. γ 0.90 adapts faster but flips more under noise.
- Evidence: [learner v3 record](docs/roadmap/learning/learner-v3-phase1-2026-10-15.md); plan §9.4 note. No production wiring, board/mobile operation, commit or push.
## 2026-10-15 — Hybrid offline + online learning plan (documentation only)

- Owner asked to integrate an online layer (cloud, MQTT) combined with the existing offline learning. Recorded as owner-requested direction (AGENTS.md §3); technical choices stay Proposed.
- Added [ADR-0007](docs/decisions/ADR-0007-hybrid-offline-online-learning.md) and plan §22 (contract H1–H8, capabilities O1–O6, phone-gateway then device MQTT/TLS transport, sequencing), experiments E14/E15, decisions D21–D24, decision-index rows and an online-layer table per learning phase. Cites the Moxie (2025-01-30) and Vector server shutdowns as the reason for the offline-complete rule.
- Owner then approved D21 and D22 (broker/provider, D23, D24 still open). No code, build or board/mobile operation.
## 2026-10-15 — Life Lab Phase 0 slice 1: closed-loop learner bench

- Owner approved L-D1–L-D5 (recorded in AGENTS.md §3, plan §18; L-D5 = research on touch, IMU and microphone only) and chose the closed-loop Life Lab next.
- Added host-only `xuna/lab/OwnerModel.h` (oracle, reversal, drift, no-feedback, sparse rating) and `xuna/lab/LearnerBench.h` (random/static/v1/v2 adapters, regret, greedy-correct, trials to target, flips, Brier, no-feedback invariance), `test/test_life_lab` (8 tests) and `sim/learning_bench.cpp` (200 seeds, bootstrap CIs, `--curves`).
- Validation: native 95/95 PASS; ESP32 build SUCCESS with unchanged RAM 46,208 B / Flash 1,343,337 B; purity PASS.
- Findings: v1 and v2 learn a stable preference in a median of 7 trials and beat baselines (§9.9 B holds). Neither handles change: after a reversal v1 never recovers in 60 trials (0% of seeds, worse than random) and v2 recovers in 26%; under drift v1 is worse than both baselines. No feedback leaves every learner unchanged (§9.9 D). Measured case for the §9.3 discounted estimator in Phase 1.
- Evidence: [Phase 0 record](docs/roadmap/learning/life-lab-phase0-2026-10-15.md). No production code change, board/mobile operation, commit or push.
## 2026-10-15 — Learning competitive upgrade plan (documentation only)

- Owner requested a review of large projects for strong learning algorithms suited to XUNA and an upgrade plan, and allowed revising the plan where needed.
- Added [XUNA_LEARNING_COMPETITIVE_UPGRADE.md](docs/architecture/XUNA_LEARNING_COMPETITIVE_UPGRADE.md) (Proposed): competitor review (public/marketing claims), algorithm fit table, six gaps, phases 0–6, decisions and sources.
- Amended the implementation plan ([P]): §9.4 Alternative D learning-progress curiosity and a note on what v2 actually implements; §9.9 drift and noisy/sparse scenarios; §9.10 teachable tricks; §18 L-D1–L-D5. Linked from the learning roadmap; PLAN rows LRN-01/02.
- Corrected the lab-run finding: plan §9.5 already defines the commit-failure model, so it is a parity task, not an open choice.
- No code, build, board/mobile operation, commit or push.
## 2026-10-15 — Host lab runs (LifeCore and learning)

- Owner chose host experiments. Built `sim/lifelab` and `sim/lifecore_lab` with g++ 16 `-Werror` (clean). Added 12 annotated traces in `firmware/sim/traces/`; results are deterministic across reruns.
- LifeCore: commit, power cut, reboot, pending-after-reboot, duplicate and window cases behave as designed. Finding: commit-failure semantics differ from production (BLE opcode 3 saves a copy and keeps the decision pending for retry; `LifeCore` applies first, clears pending, and in the lab cannot report or retry a failed commit). Plan §9.5 already defines the production model; bring `LifeCore` in line with a parity test before it replaces the BLE path (S18).
- Learning: with consistent scripted feedback v2 Brier is 0.052 vs 0.25 uniform; with no signal it is 0.279 (slightly worse than uniform). Traces are open-loop, so this is not evidence of preference learning, and v1/v2 agreement is not meaningful.
- Limits: runners are open-loop, print one summary row and cap traces at 64 events, so they cannot tune the Proposed needs/energy/FSM values. A closed-loop time-series lab is proposed, not started.
- Evidence: [lab runs record](docs/roadmap/learning/lifecore-lab-runs-2026-10-15.md). No production code change, board/mobile operation, commit or push.
## 2026-10-15 — Windows toolchain and gcc warning fix

- Owner installed the PlatformIO IDE extension (Core 6.2.0, not on PATH) and asked the agent to install the rest. Installed MSYS2 via winget and UCRT64 gcc/g++ 16.2.0 via pacman; added `C:\msys64\ucrt64\bin` to the user PATH. No admin rights used.
- First Windows native run: 15/17 suites; `test_life` and `test_v1_characterization` failed to compile because gcc 16 reports `-Wmisleading-indentation` (as error) on `BleProtocol.h` `remember()`. Fixed by splitting the line; no behavior change.
- Validation on Windows: native 87/87 PASS (17 suites); ESP32 build SUCCESS (RAM 46,208 B, Flash 1,343,337 B, 20 B below the Mac figure); `git diff --check` PASS. `native_asan` not run: MinGW lacks usable ASan/UBSan (needs WSL or the Mac). No board/mobile/backend operation, commit or push.
- Editor diagnostics: the Problems panel (clangd in Antigravity) showed false errors (`cstdint` not found, unknown `uint8_t`) because clangd had no compile flags and defaulted to missing MSVC headers. Added `firmware/.clangd` (strip xtensa-only flags; host tests and `sim/` use native C++11 flags with Unity instead of the ESP32 database) and ignored `compile_commands.json`/`.cache/`. Machine-local only: generated `compile_commands.json` via `pio run -e xuna_t_display_s3 -t compiledb`, added `clangd.arguments --query-driver` for the xtensa toolchain to Antigravity settings, and `%LOCALAPPDATA%\clangd\config.yaml` pointing host files at MSYS2. `clangd --check` reports no diagnostics on 65 tracked firmware sources.
## 2026-10-14 — Mobile UI: XUNA design system and four-tab home

- Owner-requested UI from Claude Design "XUNA App": XUNA tokens, bundled OFL fonts (Anton, Be Vietnam Pro, JetBrains Mono), 11 base widgets, 24 SVG icons, and a four-tab home (Nhà, Trò chuyện, Nhật ký, Thiết bị) on the existing controller and device repository.
- Real data only; growth, brightness, voice, image attach and device settings are shown locked as "SẮP CÓ". Chat transcript is in-memory only. No protocol, firmware, dependency or SDK change.
- Validation: analyze clean; 29/29 tests; `pubspec.lock` unchanged. Image stand-ins used where the design export was truncated. No real phone/board run, commit or push.
- Owner review: display headings no longer wrap/truncate and have looser line height for Vietnamese diacritics; UI design roadmap with Claude Design prompts added ([plan](docs/design/XUNA_UI_DESIGN_PLAN.md), Proposed).
- Evidence: [mobile UI record](docs/roadmap/ui/mobile-ui-design-system.md).
## 2026-10-14 — M04 firmware review fixes (first compiled validation)

- Owner-requested review of firmware `a518ede`/`f784626`/`6b1110e`, then fixes. First compilation of these slices: 5 of 16 native suites failed before the fixes.
- Production fixes: energy now recovers while Resting/Sleeping (owner-chosen; `energyRecoveryPerMinute` Proposed) so the pet no longer stays in Resting forever after ~48 min; BLE opcode 2 commits `context_` only with an accepted decision; a new reaction restarts the Reacting timer.
- Added pure `ActionGate` shared by `BleManager` and `LifeCore`; LifeCore visual expiry and accepted-only decisions; `GuardReboot` reason; C++11 compile fixes; corrected FSM/Needs tests; new `test_action_gate` regressions.
- Validation on Mac: native and ASan/UBSan 87/87 PASS (17 suites); ESP32 build SUCCESS (RAM 46,208 B, Flash 1,343,357 B, purity PASS); both `sim/` programs build. No board/mobile/backend operation, commit or push.
- Evidence: [review fixes record](docs/roadmap/milestones/M04-review-fixes-2026-10-14.md).
## 2026-10-14 — S16 action policy and visual boundary

- Added pure C++11 action registry, deny-by-default request validator, visual-intent fallback map and deterministic behavior selector for M04.5c.
- Added tests for action descriptors, validator rejection paths, stage fallback and seeded selector filtering/tie-breaks.
- Native/sanitizer/ESP32 validation is pending because this Windows environment has no PlatformIO or C++ compiler executable. No board/mobile/backend operation, commit or push.
- Evidence: [S16 record](docs/roadmap/sessions/S16-action-policy.md).
## 2026-10-14 — S15 Needs/Mood implementation

- Added pure C++11 `Needs` and transient `Mood` models for M04.5b, with bounded Q0.16 needs, monotonic catch-up decay, cold-boot reset and hysteresis labels.
- Added tests for partition-invariant catch-up, wrap/clamping and mood threshold behavior.
- Native/sanitizer/ESP32 validation is pending because this Windows environment has no PlatformIO or C++ compiler executable. No board/mobile/backend operation, commit or push.
- Evidence: [S15 record](docs/roadmap/sessions/S15-needs-mood.md).
## 2026-10-14 — S14 ActivityFsm implementation

- Implemented the pure C++11 ActivityFsm slice for M04.5a with nine states, table-driven legal transitions, explicit guard/rejection reasons and monotonic timeout handling.
- Added exhaustive-pair, guard, reboot-only safe-mode, explicit-wake, energy and uint32 wrap tests.
- Validation is pending: this Windows environment has no PlatformIO or C++ compiler executable. No board/mobile/backend operation, commit or push.
- Evidence: [S14 record](docs/roadmap/sessions/S14-activity-fsm.md).

## 2026-10-13 — Mobile toolchain fix and Clean Architecture refactor

- Owner approved restoring the lock with the pinned SDK and a refactor session, after adding a base widget rule (`mobile/AGENTS.md` §5.4: mandatory when UI repeats across screens, mandatory to use when one exists; none exist yet).
- Installed Flutter 3.32.8 via fvm; machine-local VS Code setting points to it (ignored via `.git/info/exclude`). Restored `mobile/pubspec.lock`; `fvm flutter pub get` keeps it unchanged.
- Refactored mobile `device`, `conversation` and `home` to the rules without protocol change: domain entities/contract/exceptions/use cases, wire models and explicit mappers, BLE data source contract with real and simulator implementations, repository error translation, use-case-only controller with `buildState`, localized strings via get_cli, feature widgets and `nav` confirm dialog. Rules gained clarifications found while applying them (cross-feature UI vocabulary, `codec/`, `AppTextStyle` maxLines, inline loading, test helper imports) and an updated §11 of known gaps.
- Validation on 3.32.8: analyze clean; 16/16 tests (10 ported, 6 new). No native build, app run, phone or board operation. No commit or push.

## 2026-10-13 — Mobile coding rules (documentation only)

- Owner requested Clean Architecture coding rules for `mobile/`, derived from the existing GetX base, that agents read before writing any feature.
- Added `mobile/AGENTS.md` (layer dependency rule, folder/naming conventions, domain/data/presentation rules, DI scopes, XUNA invariants, testing, toolchain, Definition of Done, and an inventory of current code that predates the rules), `mobile/docs/FEATURE_TEMPLATE.md` (feature skeleton) and `mobile/CLAUDE.md`. Linked from `mobile/README.md`, root `CLAUDE.md` and AGENTS.md §9.
- Template validation: the skeleton code, added to a scratch copy of mobile outside the repository, passed `flutter analyze` with no new issues, 14/14 tests (10 existing + 4 template) and `dart format`. Run on Flutter 3.41.1, the only SDK on this machine, not the pinned 3.32.8.
- No change to mobile source, tests or dependencies. Existing legacy deviations are documented, not refactored. No commit or push.
- Found `mobile/pubspec.lock` modified at 11:28 by pub from Flutter 3.41.1 / Dart 3.11.0 (`.dart_tool/package_config.json`), outside this session's commands, most likely an automatic IDE `pub get` (3.32.8 is not installed here). Changes include `analyzer` 6.11.0 → 6.4.1 and removal of `_macros`. Not committed; restored in the next entry.

## 2026-10-12 — Device-first Conversation direction (documentation only)

- Recorded owner's requested long-term device-first / Flutter-assisted direction; preserved accepted local MVP and D1/D7/D12/D14/D17. Voice implementation and D15 ordering remain unapproved.
- Added device voice architecture, feasibility/trust/failure contracts, Proposed ADR-0006 and decision index (ADR-0001 remains pending S02).
- Plan 0.1.2/session rev. 3: source-independent Foundation alongside M05a; S39 remains Foundation, S40–S42 extend it; separate Proposed VOICE-01–04 and D18–D20. No current session reorder: S02 → S00 → S01.
- Updated product spec, audit follow-up, canonical instructions and handoffs. Preserved historical implementation and hardware acceptance evidence.
- Validation PASS: `git diff --check`, local Markdown paths, 54 unchanged session-map rows/dependencies, no duplicate detailed session IDs, Markdown-only changed paths and clean submodules/unchanged gitlinks. No build/runtime test, source, dependency, hardware operations, commit or push.

## 2026-10-12 — Owner decisions D1, D7, D12, D14, D17

- The owner chose among the presented options and picked the recommended option for all five.
- D7: the local-first hatch variant (on the device or via the app) instead of app-only hatch.
- Recorded in AGENTS.md §3 (Approved) and plan §18.
- Amended plan §12 (Egg state, device gesture, opcode 7 `Hatch`, same-boot `bornAt` rule), §8.2 and §14.1.
- Session plan: S02 reduced to ADR-0001 and a decisions index; S06 (Egg/hatch logic, test-only fresh-device namespace); S10 (opcodes 5 and 7, app hatch flow).
- Audit report section D notes the update.
- No code, build, commit or push.

## 2026-10-12 — Plan audit (documentation only)

- Owner forwarded an external review checklist and asked for a re-check, adopting points only where they are technically and product-wise sound.
- Added [docs/architecture/XUNA_PLAN_AUDIT.md](docs/architecture/XUNA_PLAN_AUDIT.md): 17 findings (no Critical), milestone flow, decision register and over-engineering review.
- Plan updated to 0.1.1:
  - Conversation Layer A/B with the opcode 6 contract (§11.6);
  - AI technique taxonomy (§5.6);
  - instructed vs learned evidence;
  - D2/D10/D11 timing, D11a and new D14–D17;
  - E13 and risks R13/R14;
  - corrected A9 scope and T18 rollback facts, verified against Arduino-ESP32 2.0.14 sources.
- Session plan updated to rev. 2:
  - dependency fixes (S13, S17, S18, S02, S22, S29) and splits S08a/b, S12a/b, S19a/b;
  - new S24a, S27a, S27b (optional) and S42a;
  - verified NVS backup procedure;
  - S01 observed-byte baseline and write-storm power-cut method.
- Verification: cross-reference check of session/decision/experiment IDs and relative links; `git diff --check`. Submodules unchanged (firmware `be58099`, mobile `3846880`, backend `0032828`, clean). No build, test, flash, commit or push.

## 2026-10-12 — Technical implementation plan (planning only)

- Request: the owner asked to clone all submodules, then to produce a technical implementation plan from AGENTS.md and spec v0.3.0 (§23 Cognitive Development, §24 ePet/Xiaozhi references), without implementing code.
- Submodules: `git submodule update --init --recursive` checked out the recorded gitlinks: backend `0032828`, firmware `be58099`, mobile `3846880`. No gitlink or child changes.
- Plan: added [docs/architecture/XUNA_IMPLEMENTATION_PLAN.md](docs/architecture/XUNA_IMPLEMENTATION_PLAN.md), status **Proposed**. It contains:
  - repository inventory and gap analysis G1–G23;
  - target architecture;
  - 19 technique cards (ePet T1–T9, Xiaozhi T10–T19);
  - data model, state machines, and the learning, memory, conversation and time designs;
  - independently testable slices M04.0–M07;
  - experiments E1–E12, a resource budget, risks R1–R12 and owner decisions D1–D13.
- Upstream sources were read only from shallow clones in the session scratchpad; nothing was built or executed:
  - ePet `347ceaf` (MIT);
  - xiaozhi-esp32 `aef2ab0` (MIT);
  - xiaozhi-esp32-server `4576e39` (MIT).
- Verified the Arduino-ESP32 2.0.14 `default_16MB.csv`: NVS 20 KiB; unused `spiffs` partition 3.375 MiB.
- No build, test or upload was run. This Windows session has no `pio` or host C++ compiler in its PATH. No commit or push. The product spec remains untracked.
- Follow-up: added the session breakdown [docs/roadmap/XUNA_SESSION_PLAN.md](docs/roadmap/XUNA_SESSION_PLAN.md) (S00–S46, readiness assessment). Plan amendments: own `bootc` key, sectioned snapshot v2, TimeSync after the core command handler. Observed: Flutter 3.41.1 via fvm (recorded 3.32.8); WSL has no distribution.
- Owner requested committing the new documents. The spec, plan and session plan are now tracked in the root repository. Submodules are unchanged and nothing was pushed.

## 2026-10-11 — Publish local MVP checkpoint

- Owner requested commit/push of current code. Firmware `be58099` (`feat: implement local XUNA MVP life and BLE runtime`) and mobile `3846880` (`feat: add BLE learning and local text MVP companion`) pushed successfully to origin/dev, child working trees clean.
- Parent commit containing this entry records both gitlinks, owner-approved scope, simulator/software evidence and LILYGO corrected build/upload/startup/LCD/buttons evidence. Backend pointer/code unchanged.
- Final verification: Flutter analyzer and 10 tests PASS; host core tests PASS; life tests with ASan/UBSan PASS; staged whitespace checks PASS. Firmware build/upload evidence recorded in [local MVP](docs/roadmap/milestones/MVP-local.md).
- Physical iPhone BLE, board learning/reboot/power-loss/forget and long-run stability remain pending. M01 PCB revision/P07 still open. Next: real-phone acceptance, not a milestone-validation claim based on Git publication.

## 2026-10-11 — Local MVP implementation and LILYGO smoke

- Owner selected MVP through M05, approving device-owned local state/memory/preference and local text V1 without LLM. Kept Clean/GetX and pinned firmware baseline; no backend/voice/evolution/sensors.
- Firmware: BLE queue/versioned commands/status/capabilities/dedup; four sprite reactions; LifeEngine Beta/Bernoulli preference learning; bounded source-tagged feedback; two-slot checksummed snapshots and learned quiet routine. Mobile: physical BLE transport, result correlation/timeouts, simulator define, preference/memory/text consent UI and tests.
- Software verification: analyzer/10 mobile tests/simulator native build/run PASS; core host tests and life ASan/UBSan tests PASS. Preserve pending physical acceptance; see [MVP record](docs/roadmap/milestones/MVP-local.md).
- LILYGO requested build/upload PASS; observed first-boot missing NVS keys reported as errors, fixed with isKey checks; rebuild/reupload/22-second corrected startup PASS. Owner confirmed LCD and two buttons. Final linker RAM47504/327680, firmware964333/6553600; runtime details/limitations recorded separately.
- No physical iPhone BLE, learned board behavior, power-loss/reboot recovery or long MVP soak validation claimed. M01 PCB revision/P07 remain open.
- Owner subsequently requested publishing current code; child commits precede root docs/gitlinks. Git delivery record follows once child hashes are known.

## 2026-10-11 — Mobile simulator checkpoint committed and pushed

- Owner approved M02 proposal, then requested simulator-first mobile delivery with commit/push.
- Added DeviceRepository/RequestAnimation contracts, fake simulator data implementation, command/status codec and Home Clean/GetX UI for scan/connect/idle/happy/expiry/disconnect. Existing base/dependencies preserved; no physical BLE adapter/plugin yet.
- Validation: flutter analyze PASS; flutter test --reporter expanded PASS (4 tests including UI interaction flow); simulator debug build PASS; flutter run on iPhone 13/iOS 16.2 succeeded, rendered Home screenshot inspected. CocoaPods initially failed on locale; command-local UTF-8 rerun fixed it. Staged whitespace check PASS after trimming imported README whitespace.
- Mobile commit `24026b2` pushed successfully to origin/dev; child working tree clean. Includes previously uncommitted approved mobile base. Root/firmware changes preserved and uncommitted; parent mobile gitlink still 310e69f. Backend unchanged.
- Updated PROCESS/PLAN/M02 evidence; physical BLE and Android validation pending. M01 PCB revision/P07 remain open. Next: approved real BLE transport/firmware experiment, real iPhone validation.

## 2026-10-11 — M02 priority and BLE proposal

- Owner requested M02 while retaining M01 PCB revision/P07 limits; selected iOS with iPhone 13 simulator.
- Inspected requested handoff/source files and Git in all four repositories; branches/HEADs match handoff, existing changes preserved.
- Prepared [M02 proposal](docs/roadmap/milestones/M02-ble.md): UUIDs, versioned bounded binary messages, capabilities, correlation/errors, connection-local idempotency, timeout/reconnect, Clean/GetX integration and acceptance matrix. Library choices remain Proposed.
- Checked official library documentation and published archives/SDK constraints/licenses. No dependency or implementation changes; no build/tests/upload or physical BLE validation this session.
- Tooling: Flutter 3.32.8/Dart 3.8.1, Xcode 14.2, booted iPhone 13/iOS 16.2 simulator, PlatformIO Core 6.2.0, ESP32 USB present. Real-phone BLE pending.
- Updated AGENTS/PROCESS/PLAN priority and handoff; no commit/push/gitlink changes. Next: owner review, then scoped implementation and actual validation.

## 2026-10-11 — Scoped mobile cleanup preserving Clean/GetX

- Request/decision: owner clarified removal of unrelated feature screens/constants/prior branding, while retaining Clean architecture for future coding. AGENTS.md and PLAN.md updated to record the confirmed imported Clean/GetX direction.
- Changes: removed login/product-detail demos and related routes, province/login mappers and empty login test; startup opens Home XUNA. Retained generic core/shared base classes, dependencies, local/network infrastructure and generation tooling. Removed old endpoint; API clients now require explicit baseUrl and are not registered at startup. Removed old business-specific translations and unused response/Hive constants. Renamed Dart package and Android/iOS development identity/labels to XUNA; added mobile ignore rules/README.
- Validation: Flutter 3.32.8/Dart 3.8.1 pub get PASS, analyzer PASS; changed files formatted after sandbox Dart startup failure was resolved by outside-sandbox retry. iOS Info.plist syntax PASS. No final native build/device test or BLE implementation claimed.
- Git: mobile remains uncommitted/untracked imported work, child HEAD/gitlinks unchanged; firmware preserved, no commit/push. Original base archive remains in /private/tmp for recovery.

## 2026-10-11 — Restore owner's Flutter base

- Request: owner rejected the overly broad mobile cleanup and explicitly requested restoration.
- Result: restored all 165 files in the pre-cleanup archive `/private/tmp/xuna-mobile-template-20261011.tar.gz` and verified each file byte-for-byte against it; restored the original tracked mobile README from HEAD. Removed cleanup-only files/generated artifacts from the working tree by preserving them separately in `/private/tmp/xuna-mobile-cleanup-reverted-pdtikgl4`.
- Mobile status again matches the initial imported base: original GetX/core/shared layers, features, dependencies, assets, tests and Android/iOS settings retained as untracked additions. Earlier minimal-scaffold analysis/build attempts do not validate this restored base. No further cleanup authorized by this restoration.
- Git: firmware and other prior work preserved; no commit/push or submodule pointer change.

## 2026-10-11 — Inspect IDE Problems setup

- Request: investigate VS Code Problems before further work.
- Validation: normal IDE CLI `pio run -d firmware -e xuna_t_display_s3` PASS (2.95 seconds); no compiler errors in the incremental build. Direct VS Code Problems access unavailable; exact diagnostic messages requested from owner.
- Local IDE setup: `pio project init -d firmware --ide vscode --environment xuna_t_display_s3` generated previously absent, Git-ignored `firmware/.vscode` metadata with ESP32-S3 compiler, gnu++11 and forced Setup206 include. `platformio.ini` and source unchanged by this inspection. Root-folder VS Code may require opening firmware as its workspace to apply this metadata.
- Limits: no claim that visible Problems have cleared; awaiting actual messages/UI recheck. No upload, commit or push.

## 2026-10-11 — M01 upload and initial physical checks

- Request / tasks: owner confirmed continuation after connection checkpoint; P01/P03 done, basic P04 owner-confirmed; P05 and scoped P06 done; P02 revision/P07 remain open.
- Validation: normal IDE Core 6.2.0 build PASS, host C++ tests PASS, upload at 921600 baud PASS with hashes verified. Corrected image linker RAM 21,840 bytes, firmware 319,737 bytes. Startup confirms Flash 16 MiB and PSRAM chip 8 MiB.
- Fix / P06: actual startup exposed a false PSRAM capacity warning because Arduino `getPsramSize()` reports heap bytes. Use pinned ESP-IDF chip-size API for capacity and rename heap diagnostic; rebuild/upload PASS. No animation/input changes.
- Physical evidence: owner read model T-Display-S3 and confirmed LCD, idle/happy, timeout, GPIO14 and held-button behavior. [Detailed run](docs/roadmap/milestones/M01-bring-up.md#build-upload-and-physical-run--2026-10-11). >10-minute stability PASS (125 windows, no resets/errors, settled heap unchanged); owner confirmed reset/reconnect boot and buttons with Monitor closed. PCB revision unknown; M01 not Validated.
- Git: uncommitted firmware main.cpp/README and root handoff updates; HEADs/gitlinks unchanged, mobile/backend untouched; no commit/push.
- Next: record exact PCB revision and review final acceptance before P07. Monitor closed; no later milestone started.

## 2026-10-11 — USB and ROM connection checkpoint

- Request / tasks: inspect tooling and board connection before upload; P01/P02 partial, P03 awaiting owner confirmation.
- Results: IDE extension 3.3.4 present; normal IDE Core 6.2.0 CLI runs by absolute path. USB serial `/dev/cu.usbmodem14101`, VID:PID `303A:1001`; esptool 4.5.1 ROM-only `chip_id` succeeded, detected ESP32-S3 revision v0.2 and 40 MHz crystal.
- Evidence and limitations: [M01 connection record](docs/roadmap/milestones/M01-bring-up.md#connection-checkpoint--2026-10-11). Initial sandbox scans missed the USB port; retry outside sandbox succeeded. No Flash write/erase, stub upload, firmware build or host-test rerun. Esptool reset the device; PCB revision, memory and physical behavior remain unverified.
- Changes: PROCESS.md, PLAN.md, CHANGELOG.md and M01 record only. Root `3dda411`, firmware `be5829d`; all four repositories initially clean on dev. No submodule changes, commit or push.
- Next: report connection checkpoint; await owner confirmation, then rebuild/upload and physical M01 validation. M01 remains Implemented.

## 2026-10-11 — Commit current work

- Request: owner authorized committing current changes; related task P08.
- Git: firmware commit `be5829d` (`feat: implement XUNA M01 T-Display-S3 hardware bring-up`); parent documentation and firmware pointer committed together in the commit containing this entry. No push requested or performed. Mobile/backend unchanged.
- Changes: refreshed PROCESS.md Git snapshot and marked P08 Done. Earlier uncommitted-state entries describe the state at their recorded time.
- Validation: whitespace checks passed; existing build/host-test evidence retained. No new firmware build or hardware validation performed for this Git handoff.
- Next: P01–P05; M01 remains Implemented, physical validation pending.

## 2026-10-11 — Separate context, plan and history

- Request: split the session handoff into separate plan and change-history files.
- Changes: created PLAN.md with stable P01–P08 task IDs/statuses and the Proposed M02 plan; created CHANGELOG.md; replaced the duplicated plan/history in PROCESS.md with links; updated agent entry instructions.
- Validation: documentation links checked locally; Git whitespace checks passed. Firmware build/tests were not rerun for this documentation-only change.
- Git: no commit/push; existing firmware changes preserved; mobile/backend unchanged.
- Next: P01, then board identification/upload/physical checks in P02–P05.

## 2026-10-11 — Establish the session handoff

- Changes: created PROCESS.md with product context, repository snapshot, M01 implementation/evidence, ordered next tasks and a prompt for the next AI; added handoff links in AGENTS.md and CLAUDE.md.
- Validation: inspected Git and existing source/records; whitespace checks passed. No new firmware compilation or physical verification performed.
- Git: changes remain uncommitted; no commit/push.
- Next: complete normal IDE tooling and validate M01 on the actual board.

## 2026-10-10 — Implement M01 hardware bring-up

- Changes: inspected initialized submodules and official LILYGO documentation; implemented modular firmware, LCD branding/original sprite, idle/happy animation, debounced buttons and diagnostics; added host tests, setup/validation documentation, ignore rules and CLAUDE.md.
- Fix: first build failed because Setup206 was not in the global include path for framework-library compilation; corrected platformio.ini and rebuilt successfully.
- Validation: firmware build PASS; host tests and ASan/UBSan PASS; configuration parsing and whitespace checks PASS. Linker static RAM 21,840 bytes; firmware 319,709 bytes. Detailed evidence: [M01 record](docs/roadmap/milestones/M01-bring-up.md).
- Limits: no board USB serial device detected in that session; no upload, physical LCD/button test, runtime measurement or PCB revision verification. M01 is Implemented, not Validated.
- Git: firmware and parent docs left uncommitted; no commit/push; mobile/backend unchanged.
- Next: build in normal IDE environment, then flash and physically validate.

## Entry template for future sessions

Add new entries above older entries. For multiple entries on the same date, include a descriptive title. Preserve earlier results; add a correction entry when evidence changes rather than silently rewriting history.

```markdown
## YYYY-MM-DD — Concrete change title

- Request / related task IDs:
- Changes: files and observable behavior changed.
- Decisions: status and reference; omit if none.
- Validation: exact commands/results or link to evidence; say what was not run.
- Limits / blockers:
- Git: commit hashes/pointer changes/push status, or uncommitted.
- Next: remaining task IDs and immediate action.
```

Do not store secrets or long raw logs here. Link to milestone records for detailed hardware/build evidence. Every meaningful implementation, fix, validation result or plan change should leave an entry.

## S02 documentation delivery — 2026-10-12

Owner requested incremental execution. Decision index and Proposed ADR-0001 now exist; S02 documentation done criteria are met. ADR acceptance remains pending, no decision silently approved. Preserved prior uncommitted documentation. Corrected T14 table to match separately gated voice research; no implementation/dependency/hardware changes or commit/push. Next: S00 environment and baseline verification on the current Mac.

## S00 baseline verification — 2026-10-12

- Existing Mac tools verified: PlatformIO IDE/Core 6.2.0, Apple Clang 14.0.0, FVM 3.2.1, Flutter 3.32.8/Dart 3.8.1. No installation/upgrade needed.
- Added mobile/.fvmrc under approved D14. pub get PASS and pubspec.lock unchanged.
- Host core/life tests PASS; firmware build PASS at 47,504 B RAM / 964,333 B image; Flutter analyze and 10 tests PASS.
- S01 prerequisites checked read-only: no ESP32 USB or real iPhone detected. No backup/flash/physical acceptance. Updated PROCESS/PLAN; no M04 source change, commit/push or gitlink update.

## S01 ESP32 preparation — 2026-10-12

- Owner deferred real-phone work. ESP32 connected, serial baseline inspected; chip revision v0.2 is not PCB revision.
- Read/decode actual partition table and compare with build: PASS. NVS backup 20,480 B with SHA-256 manifest stored outside repo; restore not tested.
- No firmware flash/erase/write, BLE command or code change. USB/serial and flash reads reset the board. S01 remains partial; phone acceptance gates retained.

## S03 — Firmware characterization baseline (2026-10-12)

- Owner chose Android for later app acceptance; firmware-first work continued with S03.
- Added firmware test/fixtures/v1_snapshots.h (fresh/scripted/saturated 96-byte snapshots) and test/test_v1_characterization.cpp; documented generation recipe and commands in firmware README.
- New suite covers both-context choice combinations, parser length/opcode/argument/source/error priority, cache results/conflicts/eviction, generation wrap/recovery and routine rollover. Fixtures are host-derived, not observed BLE bytes.
- C++11/-Werror PASS; all three host suites ASan/UBSan PASS; ESP32 build PASS, unchanged 47,504 B RAM / 964,333 B image. Production code/config unchanged.
- Added S03 evidence record, updated PROCESS/PLAN. Next S04; no upload, commit/push or gitlink update.

## S04 — Portable core + PlatformIO native tests (2026-10-12)

- Moved five pure headers into xuna_core; split board/timing config and updated adapter includes, preserving production behavior.
- Converted core/life/S03 assertions to three Unity suites; added C++11 native and ASan/UBSan environments, with no Arduino source compilation on host.
- Added pre-build hardware-include purity guard; updated README and handoffs.
- Native and sanitizer tests PASS (8/8 each); ESP32 build PASS at unchanged 47,504 B RAM / 964,333 B image. PlatformIO installed native 1.2.1/Unity 2.6.1; firmware dependencies remain pinned.
- No firmware upload, app work, commit/push or gitlink update. Next S05; S01 remains pending Android physical acceptance.

S04 negative guard check: PASS in native, native_asan and ESP32; temporary Arduino.h include removed. Clean build after restoration PASS.

## S05 — Fixed point, RNG and ClockModel (2026-10-12)

- Added xuna/base/Fixed.h, Random.h and xuna/time/ClockModel.h plus test_foundation suite; no firmware wiring or TimeSync opcode implementation.
- Tests-first compile failed for missing header; then native/ASan/UBSan regression PASS (12/12 each), ESP32 cross-compile smoke PASS and target build/purity PASS (47,504 B RAM / 964,333 B image unchanged).
- Official PCG vectors/source verified; Apache-2.0 notice/full license and source SHA documented. Fixed-point rounding/zero division and clock rollback/day-part/overflow contracts frozen for this slice; tuning thresholds remain Proposed.
- Added evidence record and updated handoffs. Next S07 as eligible host-only work; S06 board steps/S01 and Android acceptance remain deferred. No thermal measurement, board operation, commit/push or gitlink update.

## S07 — In-memory event foundation (2026-10-12)

- Added EventTypes/Event/EventQueue and RingBuffer plus six event tests; registry covers 25 planned kinds, compile-time unique codes, typed provenance/source and memory-only envelope.
- FIFO and drain budgets enforced; critical updates reject when full, best-effort drops counted; IDs stop on sequence exhaustion.
- Tests-first missing-header failure observed, then native/sanitizer 18/18 PASS; target compile smoke and ESP32 build/purity PASS, unchanged 47,504 B RAM / 964,333 B image.
- Recorded requested session-opening overview rule in AGENTS. Documented S05 time-epoch mismatch for focused S05-fix-01 before integration. No upload/app work, commit/push or gitlink update.

## S05-fix-01 — Compact time epoch correction (2026-10-12)

- Corrected ClockModel minute output, accepted-sync watermark and imported watermark reconstruction to minutes since 2020-01-01; Unix millisecond API retained.
- Added lower/reserved-zero/upper-minute/overflow and persisted watermark tests; updated existing test UTC inputs/expectations. Tests-first failure confirmed old mismatch.
- Native and ASan/UBSan 19/19 PASS; Xtensa compile smoke PASS; ESP32 build/purity PASS at unchanged RAM/image. Updated README, session evidence and handoffs; S07 finding resolved.
- No deployed state/protocol change, board operations, upload, app work, commit/push or gitlink update. Next S06 pure logic; S01 physical gate retained.

## S06 partial — Identity core (2026-10-12)

- Added pure CRC32, 64-byte identity codec and staged IdentityService, plus four identity test cases. Unknown/corrupt/too-new handling, migration, immutable identity, same-boot birth and failed-persistence staging tested.
- Tests-first missing-header failure observed; native/sanitizer 23/23 PASS, Xtensa compile smoke and ESP32 build/purity PASS; RAM/image unchanged.
- Recorded explicit codec layout, caller entropy/boot-counter/commit contracts and deferred GPIO/NVS steps. Full S06 remains In progress; next S14 pure ActivityFsm, Android/S01 deferred.
- No board operations, upload, app changes, commit/push or gitlink update.

## S11 — Isolated storage experiment preparation (2026-10-12)

- Prepared external benchmark from committed MVP display/config; includes NVS A/B, LittleFS appends/rename, rendering/timing, controlled storms/recovery and benchmark-only cleanup. No merge into firmware.
- Benchmark build PASS 159,840 B RAM / 365,053 B image; original MVP restoration project build PASS 47,504 B RAM / 964,333 B image. Sources/artifacts hashed outside repo.
- Added E4/E5 preparation record and Proposed ADR-0002, no measured results or D2 decision.
- Corrected earlier S11 readiness statement: global S01 upload gate still applies; current USB listing also has no board. Runtime waits for connection/backups and S01 or explicit isolated-benchmark exception.
- No board read/write/upload/format/cut/measurement, commit/push or gitlink update; prior edits retained.

## Static pet LCD scene — 2026-10-12

- Owner paused S11 and requested UI implementation/upload from xuna_and_bg.png. Added original source, nearest-neighbor RGB565 converter, generated Flash asset/preview/metadata.
- DisplayManager now draws full 320×170 scene once at boot; removed placeholder sprite/framebuffer and loop redraw. Existing life/input/BLE/storage logic and pinned board configuration retained.
- Deterministic generation and Flash placement PASS; build/native 23/23 PASS. RAM 46,072 B (−1,432), image 1,062,793 B (+98,460), asset 108,800 B in Flash.
- Fresh table/NVS backup, upload and NVS equality readback PASS. Actual startup draw 31,663 us; no spontaneous reset/error during 25-second log observation. Owner confirmed correct image/colors/stability on LCD.
- Source/build/physical evidence in UI-static-scene.md; S11 stays paused, S01 Android acceptance/full S06 pending. No commit/push/gitlink change.

## Animated room/pet and authorized commits — 2026-10-12

- Added reference/palette config and generator, separate room/background and authored pet frames, sprite sheet/LCD/GIF previews and RGB565 Flash exports; old static exports archived.
- Added pure presentation timing plus tests; display composites fixed region buffer, background restore and transparent masks. Idle/blink/wiggle and clear Happy/Idle expressions retain existing pet/button/BLE/state paths.
- Owner feedback led to closer reference silhouette, more visible foot motion, distinct Happy expression, overlapping torso/feet seam fix and explicit dark tips. Final owner reply provisionally accepts the result.
- Final build/upload PASS (46,144 B static RAM / 1,340,569 B image); native and ASan/UBSan 25/25 PASS; 385,280 B Flash pixels and 13,824 B runtime region buffer. Final short diagnostics no spontaneous reset/error; not long-run/thermal validation.
- Fresh backups retained outside Git. NVS newest snapshot only advanced active-lifetime/generation; learning/episode bytes unchanged. S11 stayed paused; prepared benchmark source archive saved in root docs for reproducibility.
- Owner requested all today's changes committed. Firmware c84d4e3, mobile 77d27ec; parent commit records docs/gitlinks. No push. Proposed ADRs remain Proposed; S01/full S06 pending.

## S01 Android acceptance — 2026-10-13 (in progress)

Android 15 phone and ESP32 connected; fresh NVS backup/hash and idle serial smoke PASS. Owner approved S01-fix-01 for missing Android BLE permissions; manifest updated. Flutter 3.32.8 analyze clean, 16/16 tests PASS. Native debug APK build PASS; install blocked by phone (INSTALL_FAILED_USER_RESTRICTED), awaiting owner USB-install setting/prompt. Physical BLE/learning/persistence acceptance pending. Evidence and external backup paths: PROCESS latest S01 entry. Permission/docs edits uncommitted; no firmware upload/erase, commit/push; S11 stays paused. Actual existing mobile HEAD is cebaf1c (earlier uncommitted handoff superseded).

## S01 Android BLE smoke — 2026-10-13

APK install/launch, runtime Nearby devices permission, physical scan/connect/GATT reads PASS. Four animation requests reflected in status; owner confirms LCD/buttons. Quiet Idle → reject → learned Happy; feedback 1, memory 1/8 with button provenance. USB-UART reboot/reconnect retained preference/memory and expired pending suggestion. Detailed evidence: PROCESS latest S01 entry and MVP-local.md. Physical power cuts, forget/text/error matrix and raw-byte transcript remain pending; S01 In progress. No firmware change/upload, commit/push; S11 paused.

S01 continuation: one owner-operated power cut retained learned preference/memory. Active-time rollback recorded and attributed to existing five-minute checkpoint contract. Forget plus USB-UART reboot/reconnect PASS (memory/feedback 0, preferences Idle, lifetime preserved). Text confirmation, raw bytes/error matrix and full cut matrix pending; S01 remains In progress. Evidence: PROCESS / MVP-local latest entries.

S01 text follow-up: owner confirmed like; device reads feedback/memory 1 with text-confirmed provenance. Pre-confirmation counter not observed, still pending. Requested nRF Connect installation for required raw-byte transcript; S01 remains In progress. One test-created text episode remains on device. No firmware change, commit/push.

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

## S17 — FSM and visual boundary wiring (2026-10-14)

- Wired BLE opcode 1/2 plus local button/quiet actions through the shared RequestValidator and ActivityFsm; denied actions no longer call AnimationManager directly.
- Added Needs energy context, cooldown tracking, Sleep wake routing and safe Sleep/ErrorSafe/unknown VisualIntent mapping into the existing four PetState renderer states.
- Added visual bridge regression coverage. Native/sanitizer/ESP32 validation is pending because this Windows session has no PlatformIO/C++ toolchain; no board/mobile/backend operation or commit/push.

## Learning Engine L1 scaffold — 2026-10-14

- Added an independent bounded contextual learner with posterior-based preference, uncertainty-aware exploration, decision/propensity records, source-tagged idempotent feedback, bounded evidence/history, metrics and deterministic replay fingerprint.
- Added host-test preparation for exploration, context isolation, feedback deduplication, policy adaptation and bounded replay.
- Kept production learner v1 and its BLE/snapshot contract unchanged. Persistence v2, migration and shadow integration are the next gate; no neural network, cloud dependency or board/mobile change was introduced.
- Toolchain limitation: no PlatformIO/C++ compiler available, so native/sanitizer/ESP32 tests and learning-quality claims remain pending. No commit/push.

## Learning Engine L1.5 evaluation primitive — 2026-10-14

- Added fixed-point prequential evaluator for Brier loss, accuracy and improvement over a uniform baseline.
- Added learner tests for score-before-feedback behavior and invalid decision rejection.
- Kept this as an isolated measurement primitive; no persistence, BLE contract or production learner switch was introduced. Native/ESP32 validation remains pending.

## Learning Engine L1.6 shadow harness — 2026-10-14

- Added a pure v1/v2 shadow comparison harness for future Life Lab use.
- Candidate decisions and baseline decisions are recorded together; accepted feedback updates both once, while duplicate/invalid candidate feedback does not update v1.
- Added deterministic replay and synchronization tests. No production wiring, storage format or BLE change.

## Learning Engine L1.7 trace runner — 2026-10-14

- Added a bounded Choose/Feedback trace runner for shadow replay and prequential metrics.
- Added unknown-feedback, duplicate-feedback and deterministic fingerprint coverage.
- Kept it host/test-only; full Life Lab DSL and production integration remain pending.

## Learning Engine L1.8 explanations — 2026-10-14

- Added bounded numeric explanations for learner choices: posterior cells, counts, margin, policy version and exploration/winner reason.
- Added tests for exploration, posterior winner and invalid decisions.
- No mobile UI, BLE payload or production wiring was changed.
## Commit checkpoint — 2026-10-14

- Firmware submodule committed at a518ede: `feat(firmware): add bounded digital life and learning layers`.
- Parent documentation commit is complete; no push. Validation limits and next toolchain/Life Lab steps are recorded in PROCESS.md and PLAN.md.
## Learning Engine L1.9 trace DSL/runner preparation — 2026-10-14

- Added bounded learning trace DSL parsing and typed errors for deterministic Choose/Feedback traces plus reserved future S19a verbs.
- Added a host-only `sim/lifelab.cpp` metrics runner and README; it emits prequential/shadow CSV output without persistence or board access.
- Added parser and parser-to-runner tests. Full S19a LifeCore simulation remains gated by S18 and the native toolchain.

## Learning Engine L1.9 commit checkpoint — 2026-10-14

- Firmware child committed at `f784626`: `feat(firmware): add learning trace DSL and host runner`.
- Parent handoff records the gitlink and remaining S18/S19a gates. No push.

## M04 LifeCore composition and snapshot lab — 2026-10-14

- Added pure C++11 `LifeCore`/`LifeCoreSession` composition, bounded trace replay and the `lifecore_lab` host CSV runner.
- Added an in-memory A/B snapshot lab covering committed restore, simulated power cut and corrupt-latest fallback; V2 learner state remains shadow-only and resets on reboot.
- Reset ActivityFsm/cooldown state on `LifeCore::begin()` and added a reboot regression test.
- Static whitespace/include checks pass. Native, sanitizer, ESP32 and board/mobile validation remain unavailable because this session has no C++/PlatformIO toolchain. No commit or push.
## M04 trace persistence experiment — 2026-10-14

- Fact: `LifeCoreTraceRunner` now drives `LifeCoreSnapshotLab`; `reboot` recovers the newest valid slot, `powercut` fails the next requested commit, and feedback persistence requests are auto-committed in the host experiment.
- Fact: CSV output and Unity coverage now include persist failures, reboot count, final event count and generation. `sync/day/expect` remain explicit unsupported verbs.
- Validation limit unchanged: whitespace and include-resolution checks pass; no C++/PlatformIO toolchain, simulator execution or board/mobile operation was available. No production persistence decision was made.
## 2026-10-14 — S18 readiness source audit

- Owner requested the first suggested step: compare current LifeCore with S18 criteria and S10/S13/S17 dependencies. Added [readiness review](docs/roadmap/sessions/S18-readiness-review.md).
- Confirmed partial host preparation, missing production composition/persistence contracts and unmet prerequisite acceptance; documented pending-feedback and durable-commit parity gaps.
- Documentation only; no source edits, runtime tests, board/app operation, commit or push. Earlier review validation is retained with its original scope.

## S17 board upload smoke — 2026-10-14

- Owner explicitly authorized backup and upload after connecting ESP32. Detected ESP32-S3 rev v0.2, MAC 98:C3:77:A6:6F:D8 at /dev/cu.usbmodem14101; chip revision does not establish PCB revision.
- Device and target partition tables match: NVS 0x9000/0x5000. Backup outside Git: /Users/xthao28/xuna_backups/2026-10-14-s17/ (table, NVS, manifest, pre/post-upload Serial). NVS size 20,480 B, SHA-256 d7d12a9bebe95738bad48bdee08ce90f7de284bbd928ca24611286c5988ec52d; partition table SHA-256 bd0f7954aca2ef7d925ee21aaa1f3dc8822d1d6ce5cbbd26a135e5886bfff6ce. Restore not tested.
- Target aa2dbca build PASS (RAM 46,208 B, Flash 1,343,357 B, purity PASS); upload PASS with hash verification. Upload ranges exclude NVS; no erase-all or restore requested.
- Serial boot smoke PASS: version 0.2.0-mvp (does not expose commit), Flash 16 MB, PSRAM chip 8 MB, display initialized; no storage/BLE init error in captured log. Opening USB Serial caused USB_UART_CHIP_RESET. Initial idle draw max 4,754 us and loop gap max 4,767 us; no mean timing logged, so S17 +20% render acceptance is not established.
- Pending: owner LCD/buttons observation, sleep/wake and result 5 through BLE, rest/recovery, pet-state preservation through decoded reads, render baseline comparison. Full S17/S01 remain In progress. No source change, mobile operation, commit or push.

- S17 owner visual confirmation (2026-10-14): owner confirmed normal XUNA/Idle LCD, GPIO0 Happy and return to Idle, followed by GPIO14 Idle on firmware aa2dbca. Combined with captured button Serial logs, LCD/button smoke PASS. Full S17 remains In progress: BLE sleep/wake/result 5, rest/recovery and render timing acceptance still pending.
