# XUNA Wave 6 — Kế Hoạch Nâng Cấp Toàn Diện Các Tính Năng Wave 5 (Teamwork-Ready)

Ngày lập & phê duyệt: **2026-12-01** (Asia/Ho_Chi_Minh).  
Trạng thái: **Approved by owner on 2026-12-01 (`W6-D1..W6-D13` & `S8–S12` đã chốt toàn bộ theo phương án khuyến nghị — thứ tự triển khai: `W6-0 → W6-1 → W6-6 → W6-2 → W6-3 → W6-4 → W6-5`).** Chưa viết mã nguồn cho `W6-0..W6-6`; mỗi Phase (`W6-1..W6-6`) mở bằng Chặng 0 Contract Lock (`ADR-0027..0032`) trước khi fan-out `/teamwork` song song.

Tài liệu quy tắc **BẮT BUỘC** đọc trước khi code (`T1–T6`):
- [Root AGENTS.md](../../AGENTS.md)
- [XUNA Honest-Code Rules (`H1–H10`)](../architecture/XUNA_HONEST_CODE_RULES.md)
- [XUNA Code Standards & Modularity Guardrails](../architecture/XUNA_CODE_STANDARDS.md)
- [XUNA Security, Privacy & Teamwork Rules (`S1–S12`, `T1–T6`)](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md)
- Submodule rules: [backend/AGENTS.md](../../backend/AGENTS.md) · [desktop/AGENTS.md](../../desktop/AGENTS.md) · [mobile/AGENTS.md](../../mobile/AGENTS.md) · [firmware/AGENTS.md](../../firmware/AGENTS.md)

---

## 0. Mục tiêu & Phạm vi Wave 6

Sau khi hoàn tất nền tảng Wave 5 (`W5-1..W5-5`, `ADR-0022..0026`) và lắp xong cấu hình Firebase cục bộ (`xuna-pet`), **Wave 6** nâng cấp toàn bộ 5 trụ cột Wave 5 cùng năng lực điều khiển thiết bị (`W6-6`) từ mức "chạy được độc lập" lên thành **hệ sinh thái liên thông có chứng thực phần cứng cục bộ, điều khiển đa thiết bị chuẩn SOTA, mã hóa đầu-cuối, xử lý tài liệu/cuộc họp chuyên sâu, và kết nối trở lại với thân xác vật lý ESP32-S3** — giữ trọn `H1–H10`, `S1–S12`, `U0` mặc định, và Code Budget (`<= 450/250/350/75/12`, `+0` tăng baseline):

| Phase | Tên ngắn | Giá trị nâng cấp cốt lõi | ADR / Hợp đồng | Migration | Cỡ |
|---|---|---|---|---|---|
| **W6-0** | **Production Seal & Debt Closure** | Chốt commit nền Wave 5 (khi chủ yêu cầu), nâng Gradle wrapper `8.11.1 -> 8.14.3`, vá flake teardown WS `test_self_enrollment_and_local_action.py`, chuyển `HomeControllerCloudKnowledgeMixin` sang `boundPet`, chạy checklist smoke phần cứng thật (`H8`) | Không | Không (`0027`) | S |
| **W6-1** | **Hardware Safety Gate v2 (USB Offline Co-Sign + MCP Proxy + Diff + R2 Lease) & Deep Web Research** | Ký duyệt `R3` trực tiếp `Desktop <-> ESP32-S3` qua USB-Serial (`< 150 ms`, chạy offline), Unified Diff thật trên Mobile, Workspace-Scoped `R2` Lease `<= 15m` (cấm `R3`), Universal MCP Safety Proxy, PG-backed multi-worker external gate; Readability + PDF `web__fetch` + `web__research` có trích dẫn | **ADR-0027** + `XUNA_USB_SIGN_V1` | `0028` (`external_gate_requests`) | L |
| **W6-2** | **Deep Multimodal Workspace & Multi-Doc Grounded Reasoning** | Trộn `1..3` ảnh + `1..3` tài liệu (`<= 15 MiB` nén), gắn tọa độ `[Trang N]` / `[Sheet!Cell]` & bảng DOCX đúng thứ tự, In-RAM BM25 Retriever chống cắt mù ở 32K ký tự, Bounded Vision Fallback cho PDF scan (`<= 8` trang, `150 DPI`, RAM-only, `pypdfium2`), Pin ngữ cảnh RAM trên Mobile | **ADR-0028** | Không | M–L |
| **W6-3** | **Dual-Source Meeting Copilot (Windows WASAPI Loopback + Map-Reduce + Action Activation)** | Ghi họp không bot trên Windows 10/11 (tách phần cứng 2 kênh `owner_mic` + `remote_audio` WASAPI Loopback), Map-Reduce tổng hợp mượt 90 phút, 4 mẫu biên bản (Lenses), nút Bookmark & Rolling Recap 3 phút, Local Retry Spool chống rớt mạng, 1 chạm biến Action Item thành Lịch `W5-4` / `MemoryCandidate` *(macOS ScreenCaptureKit tách sang `W6-3b`)* | **ADR-0029** | Không | L |
| **W6-4** | **Semantic Watchers, Visual Schedule Studio & Morning Digest** | Tách JSON trạng thái chuẩn hóa khỏi văn phong LLM để tính `dedupe_hash` chống spam tuyệt đối + báo rõ **Delta Trước → Sau**, Trigger Conditions, `POST /dry-run`, Quiet-Hours Morning Digest (1 push duy nhất lúc `07:00` local), `ScheduleEditorSheet` trực quan + Voice WS `schedule_proposal` | **ADR-0030** | `0029` (semantic state/diff) | M |
| **W6-5** | **Zero-Knowledge E2EE Bidirectional Relay & Embodied Desk Loop** | Truyền file 2 chiều `PC <-> Phone` mã hóa đầu-cuối (ECDH P-256 + AES-256-GCM, backend mù plaintext), chiều ngược `fs.import_artifact` luôn đậu ở `DraftWorkspace` (`0` token LLM), In-App Quick Preview chống mất lượt tải, Tìm kiếm/Ghim lịch sử chat cục bộ (`D1`), và `AmbientActivityCue` RAM-only trên LCD ESP32-S3 + Evolution Journal trung thực | **ADR-0031** + XTP (`fs.import_artifact`) | `0030` (E2EE envelope cols) | M–L |
| **W6-6** | **SOTA Hybrid Control Engine (`ControlOS`)** | Đưa điều khiển thiết bị lên chuẩn **Microsoft UFO2 + Playwright MCP + Set-of-Mark + DroidRun**: Windows Native `captureScreen` + SoM `[1][2]` + Win32 `SendInput` (ngang macOS, `0` binary ngoài); Speculative Batching `cu.act_batch` (`<= 5` bước `R1/R2`, giảm `2–3×` độ trễ); Human-Priority Takeover HUD; Browser CDP `Accessibility.getFullAXTree` + Multi-Tab + HITL barrier handoff; Android `dev` `ui.observe_hybrid` (Accessibility + `takeScreenshot` tôn trọng `FLAG_SECURE`); Home Assistant LAN Bridge thật (`smarthome.*`/`tv.*` + Undo); iOS Shortcuts Registry khai báo (`H5`); Tự ghi nhớ Recipe ngữ nghĩa tái phát (`CapabilityEngine`) | **ADR-0032** + XTP (`cu.act_batch`, `web.tabs_list`, `web.tab_switch`, Android `ui.observe_hybrid`) | Không (`0` migration DB) | L–XL |

**Thứ tự triển khai đã duyệt (`W6-D9`):** **`W6-0 → W6-1 → W6-6 → W6-2 → W6-3 → W6-4 → W6-5`**.

---

## 1. Bảng Quyết Định Đã Chốt Bởi Chủ Dự Án (`W6-D1..W6-D8` — Approved 2026-12-01)

| ID | Nội dung quyết định | Kết quả đã chốt (2026-12-01) |
|---|---|---|
| **W6-D1** | **Thứ tự triển khai Wave 6** | **Approved** *(cập nhật tại `W6-D9`)*: `W6-0 → W6-1 → W6-6 → W6-2 → W6-3 → W6-4 → W6-5`. |
| **W6-D2** | **Đọc PDF scan bằng Vision (`W6-2`, `S10`)** | **Approved:** Bật với trần cứng `<= 8` trang đầu, `150 DPI`, RAM-only, opt-in từng lượt (`allowScannedPdfVision`, cần `U3M` + `visionAvailable`), dùng `pypdfium2` (Apache-2.0/BSD, ghim phiên bản cố định khi vào `W6-2` Chặng 0). |
| **W6-D3** | **Desktop System Audio Loopback (`W6-3`)** | **Approved:** Triển khai & kiểm chứng live **Windows 10/11 WASAPI Loopback** trước trong `W6-3`; tách **macOS ScreenCaptureKit** sang tiểu-pha `W6-3b` khi kiểm chứng trên máy Mac. |
| **W6-D4** | **Direct USB-Serial Hardware Co-Sign & Ambient Overlay trên ESP32-S3 (`W6-1`, `W6-5`, `S9`)** | **Approved:** Mở rộng giao thức USB CDC Serial trên `firmware/` (`XUNA_USB_SIGN_V1` tái dùng khóa P-256 & màn hình `F3` hiện có, `AmbientOverlay` RAM-only `0` ghi Flash). |
| **W6-D5** | **Workspace-Scoped `R2` Session Lease (`W6-1`, `S9`)** | **Approved:** Cho phép lease tạm `<= 15 phút` chỉ cho `R2` trong 1 thư mục workspace cố định; **cấm tuyệt đối** cho `R3` & Hard-Deny; tự hủy ngay khi E-Stop. |
| **W6-D6** | **Zero-Knowledge E2EE & Chiều ngược `fs.import_artifact` (`W6-5`, `S8`)** | **Approved:** Bật E2EE (ECDH P-256 + AES-256-GCM) cho cả 2 chiều `PC <-> Phone`, kèm `fs.import_artifact` luôn ghi vào `DraftWorkspace` (`FsPathGuard` + Hard-Deny). |
| **W6-D7** | **Phạm vi Adapter cho Local Safety Gate (`W6-1`)** | **Approved:** Xây **Universal MCP Safety Proxy (`mcp_safety_proxy.py`, thuần stdlib)** + giữ/mở rộng adapter CLI riêng biệt trong `desktop/tool/adapters/` (`0` tên vendor trong core engine `H5`). |
| **W6-D8** | **Chốt nền `W6-0` trước khi vào `W6-1`** | **Approved:** Chạy `W6-0` trước (dọn nợ kỹ thuật Gradle `8.14.3`, flake WS, `boundPet` cho Knowledge, smoke phần cứng thật, commit mốc sạch khi chủ dự án yêu cầu `H9`). |

---

## 2. Chi tiết thực thi từng Phase (`/teamwork` 3 chặng `T1–T6`)

### Phase W6-0 — Production Seal & Debt Closure
1. Nâng `mobile/android/gradle/wrapper/gradle-wrapper.properties` từ `8.11.1` → `8.14.3` (xác minh `fvm flutter build apk --debug --flavor dev` KHÔNG còn cần cờ `--android-skip-build-dependency-validation`).
2. Khắc phục timing race teardown WebSocket tại `backend/tests/modules/hosts/test_self_enrollment_and_local_action.py` để full PostgreSQL `pytest` đạt `0 failed` ổn định.
3. Chuyển `HomeControllerCloudKnowledgeMixin` & `HomeCloudKnowledgeOrchestrator` sang đọc `boundPet?.petId` thay vì `device.identity.value?.petId` (mở khóa toàn bộ thao tác Knowledge khi rời bàn / xa BLE).
4. Chạy checklist kiểm chứng phần cứng thật (`H8`: Android FCM push + Google Sign-In, ghi họp 2 phút trên phone, ESP32-S3 `GPIO0` co-sign, `web__search` live) và ghi nhận trung thực vào `docs/roadmap/wave5-hardware-acceptance.md`.
5. Chạy cổng kiểm chứng tuần tự 5 repo (`T5`) và commit sạch khi chủ dự án yêu cầu (`H9`).

### Phase W6-1 — Hardware Safety Gate v2 & Deep Web Research (`ADR-0027`, Migration `0028`)
- **Chặng 0:** Khóa `ADR-0027`, Migration `0028_external_gate_coordination.py` (`external_gate_requests` + `downgrade()`), giao thức khung `XUNA_USB_SIGN_V1` (CRC-16, nonce 32B, mã 6 số), mở rộng schema `POST /v1/safety-gate/evaluate` (`diffPreview` redacted `<= 40` dòng / `<= 2048` B).
- **Chặng 1 (Song song rời nhau):**
  - `Worker-Firmware`: `firmware/include/usb/{UsbSignProtocol.h,UsbSignHandler.h}` + `firmware/test/test_usb_sign.cpp` (tái dùng `DeviceProof.h` P-256 & renderer `F3` 6 số; `GPIO0` ký, `GPIO14` từ chối + E-Stop; `xuna_core` purity PASS, `<= 4 KB` RAM thêm).
  - `Worker-Desktop`: `desktop/lib/features/safety_gate/{usb_cosign_transport.dart,gate_session_lease.dart,gate_activity_stream.dart,gate_diff_builder.dart}`, `desktop/tool/mcp_safety_proxy.py`, `safety_gate_console_card.dart` (Dual-path USB offline `< 150 ms` → fallback Cloud/Push; Unified Diff redacted; Workspace-scoped `R2` lease `<= 15m` tự hủy khi E-Stop; content-free activity console).
  - `Worker-Backend`: `modules/actions/infrastructure/external_gate_repository.py` (PG + `LISTEN/NOTIFY`), `modules/web_grounding/domain/readability.py`, `modules/web_grounding/application/research_use_case.py` (`web__fetch` hỗ trợ PDF công khai `<= 2 MiB` qua `pdf_parser.py`, `web__research` tối đa 3 nguồn sạch song song trong `<= 15s`, cache công khai 5 phút RAM-only, mọi nội dung bọc `<untrusted_web_content>` `S6`).
  - `Worker-Mobile`: `home_diff_preview_box.dart`, `home_web_citations_strip.dart`, cập nhật `home_external_gate_badge.dart` (Unified Diff tô màu `+`/`-`, nút chọn duyệt 1 lần vs `R2` Lease 15m ẩn hoàn toàn với `R3`, dải trích dẫn nguồn web).
- **Chặng 2 (Cổng PASS):** Offline USB co-sign `GPIO0`/`GPIO14` + `R2` lease fail-closed (`R3`/ngoài workspace/sau E-Stop) + SSRF PDF/redirect đối kháng `S6` + `check_code_health.py --check`.

### Phase W6-2 — Deep Multimodal Workspace & Multi-Doc Grounded Reasoning (`ADR-0028`)
- **Chặng 0:** Khóa `ADR-0028` (`0` migration DB), pin `pypdfium2` trong `backend/pyproject.toml` (`W6-D2`), mở rộng `MultimodalTurnBody` (`images` `1..3` + `documents` `1..3` đồng thời `<= 15 MiB` nén, `outputFormat`, `allowScannedPdfVision`).
- **Chặng 1:**
  - `Worker-Backend (Parsers & Retriever)`: `structure_markers.py` (`[Trang N/M]`, bảng DOCX đúng thứ tự đọc, XLSX `Sheet · A1:F30`), `scanned_pdf_rasterizer.py` (`<= 8` trang, `<= 150 DPI`, RAM-only, wipe trong `finally:` `S10`), `ephemeral_doc_retriever.py` (In-RAM BM25/lexical retrieval cho tài liệu `> 32K` ký tự).
  - `Worker-Backend (Multimodal Turn)`: `multimodal_bundle.py`, cập nhật `multimodal_schemas.py` & `multimodal_routes.py` (gán nhãn `doc_1..doc_3` trong `<untrusted_document>` `S6`, bắt buộc trích dẫn tọa độ).
  - `Worker-Mobile`: đính kèm đa tệp + ảnh đồng thời trên `HomeAttachmentBar`, `home_multimodal_pin_chip.dart` (giữ tài liệu trong RAM phiên để hỏi nối tiếp, 1 chạm gỡ & tự xóa khi đóng app `S3`), nút 1 chạm kích hoạt đọc PDF scan bằng Vision khi `visionAvailable == true`, xuất bảng Markdown/CSV.
- **Chặng 2:** Test tìm trúng Trang 58/60 PDF qua In-RAM Retriever, trộn 2 DOCX + 1 ảnh trong 1 lượt (`0` byte lưu DB/disk `S3`), PDF scan 20 trang chỉ render đúng 8 trang và báo trung thực `8/20` (`H1`/`H6`/`S10`).

### Phase W6-3 — Dual-Source Meeting Copilot (`ADR-0029`)
- **Chặng 0:** Spike quyền & resample `16 kHz mono` cho Windows WASAPI Loopback (`AUDCLNT_STREAMFLAGS_LOOPBACK`) + Mic; khóa `ADR-0029` (`0` migration DB; mở rộng `X-Meeting-Chunk-Meta.track`, `POST /{id}/marks`, `GET /{id}/recap`, `FinalizeMeetingRequest.template`, Host P-256 auth cho Desktop chunk stream).
- **Chặng 1:**
  - `Worker-Backend`: `map_reduce_synthesizer.py` (tự động chia chương 15 phút khi cuộc họp `> 20` phút, giữ `[MM:SS]`, `[BOOKMARK]`, `[Bạn]`/`[Phía đối tác]`), `templates.py` (4 mẫu biên bản), `live_recap.py` (tóm tắt 3 phút gần nhất, `tools=()`, xóa sạch `S4`).
  - `Worker-Desktop`: `desktop/windows/runner/xuna_audio_loopback.*` (C++ native Windows SDK, `0` gói Dart ngoài) + `desktop/lib/features/meetings/{desktop_meeting_controller.dart,desktop_recording_banner.dart,audio_chunk_spool.dart}` (Always-On-Top Recording Pill không thể ẩn `S4`/`S10`, phím tắt đánh dấu mốc, spool đệm `<= 5` chunk tự xóa sau ack/hủy/thoát).
  - `Worker-Mobile`: `meeting_bookmark_button.dart`, `meeting_template_picker.dart`, `meeting_action_activator.dart` (1 chạm biến Action Item thành `ScheduleProposalCard` `D6` hoặc `MemoryCandidate`), `meeting_chunk_retry_queue.dart` (`<= 5` chunk xóa ngay sau ack/hủy/khởi động `S4`).
- **Chặng 2:** Test 60 chunk Map-Reduce giữ đủ 100% bookmark + `0` byte tồn dư (`S4`), test rớt mạng 2 chunk tự phục hồi không hụt đoạn, live test Windows 11 WASAPI Loopback + Mic tách đúng 2 track. *(macOS ScreenCaptureKit chạy ở `W6-3b`.)*

### Phase W6-4 — Semantic Watchers, Visual Schedule Studio & Morning Digest (`ADR-0030`, Migration `0029`)
- **Chặng 0:** Khóa `ADR-0030`, Migration `0029_schedule_semantic_state.py` (`last_state_json`, `condition_json`, `daily_token_budget`, `state_diff_json`, `tokens_used` + `downgrade()`), endpoint `POST /v1/schedules/{id}/dry-run`.
- **Chặng 1:**
  - `Worker-Backend`: `semantic_diff.py`, `trigger_conditions.py`, `dry_run_use_case.py`, `briefing_digest.py`, `quiet_hours_digest.py` (tính `dedupe_hash` trên JSON trạng thái chuẩn hóa thay vì lời văn LLM, tính Delta Trước → Sau, gửi đúng 1 Push `morning_digest_ready` lúc kết thúc giờ im lặng `S1`).
  - `Worker-Mobile`: `schedule_editor_sheet.dart`, `schedule_cadence_picker.dart`, `schedule_diff_card.dart`, `schedule_stats_strip.dart`, nối từ `ScheduleRunsSheet` thẳng sang thẻ duyệt `DraftWorkspace`/`R3`, và tách parser sự kiện để nối `schedule_proposal` trên Voice WS (`+0` tăng baseline).
- **Chặng 2:** Test 2 lượt chạy cùng dữ liệu khác lời văn LLM + khác `stepsUsed` → `unchanged_suppressed` `0` spam; test đổi dữ liệu → báo đúng `stateDiff`; test giờ im lặng gom thành đúng `1` Push sáng `S1`.

### Phase W6-5 — Zero-Knowledge E2EE Bidirectional Relay & Embodied Desk Loop (`ADR-0031`, Migration `0030`)
- **Chặng 0:** Khóa `ADR-0031`, Migration `0030_artifact_e2ee_envelope.py` (`direction`, `e2ee_alg`, `ephemeral_pub_key_b64`, `iv_b64`, `ciphertext_sha256` + `downgrade()`), cập nhật `XUNA_XTP_V1_CONTRACT.md` + 2 thư mục fixtures byte-identical cho `fs.import_artifact`, khóa gói `AmbientActivityCue` RAM-only cho ESP32-S3.
- **Chặng 1:**
  - `Worker-Backend`: `e2ee_envelope.py`, `import_ticket_use_case.py` (backend mù plaintext `S8`), `experience_journal_hooks.py` (ghi nhận Evolution Journal thuần sự kiện đã được chủ xác nhận, không XP giả).
  - `Worker-Desktop & xuna_xtp`: `fs_import_artifact_catalog.dart`, `fs_artifact_importer.dart` (`FsPathGuard` + Hard-Deny trước khi giải mã → luôn ghi vào `DraftWorkspace`), `e2ee_box.dart`, `desk_ambient_bridge.dart`.
  - `Worker-Mobile`: `e2ee_artifact_cipher.dart`, `artifact_preview_sheet.dart` (xem trước in-app + handle tạm tối đa 15 phút chống mất lượt share `S2`), `push_file_to_pc_use_case.dart` (1 chạm đẩy file/biên bản/kết quả xuống PC không gọi LLM), `local_chat_search.dart` (tìm kiếm/ghim/xuất Markdown 100% cục bộ `D1`).
  - `Worker-Firmware`: `firmware/include/display/AmbientOverlay.h` + `firmware/test/test_ambient_overlay.cpp` (hiển thị icon `REC`/`!`/badge RAM-only, `0` ghi Flash, tự tắt sau 30s mất heartbeat).
- **Chặng 2:** Kiểm chứng Zero-Knowledge (`0` byte plaintext trên đĩa backend `S8`), Hard-Deny `fs.import_artifact` trên `.env`/`~/.ssh/*`, `AmbientOverlay` tự tắt khi rút USB `0` ghi NVS, toàn bộ 5 repo + `check_code_health.py --check` PASS.

---

### Phase W6-6 — SOTA Hybrid Control Engine (`ADR-0032`, `S11–S12` — Approved 2026-12-01)

> **Cảm hứng kiến trúc từ các repo & chuẩn hàng đầu 2025–2026 (chọn lọc kỹ, không bê nguyên bloat hay vi phạm `H1–H10`/`H5`):**
>
> | Repo / Kiến trúc lớn | Điểm đắt giá nhất học hỏi | Chuyển hóa chuẩn XUNA (`H1–H10`, `S11–S12`) |
> |---|---|---|
> | **Microsoft UFO2 (Desktop AgentOS)** | Hybrid UIA + Vision grounding; **Speculative Multi-Action Planning** (gom nhiều bước gọn trên cùng snapshot để giảm `2–3×` độ trễ); ưu tiên **OS-API trước GUI**; không giành quyền chuột/bàn phím của người dùng | Bổ sung native Windows `captureScreen` + `SendInput` DPI-aware để ngang bằng macOS; thêm `cu.act_batch` (`<= 5` bước `R1/R2`, dừng ngay nếu đổi cửa sổ/focus/E-Stop); thêm **Desktop Control HUD + Human-Priority Takeover** (nhúc nhích chuột / bấm `Esc` / `GPIO14` lấy lại quyền trong `< 100 ms`). |
> | **Microsoft Playwright MCP & Browser-Use** | Dùng **CDP `Accessibility.getFullAXTree`** (`ref=e1..eN`, gọn hơn `~4×` token và chống vỡ CSS/Shadow DOM); quản lý nhiều tab (`target="_blank"`); **HITL hand-off** khi gặp login/2FA/CAPTCHA | Nâng cấp `CdpBrowserEngineProvider` từ JS DOM scraper sang `Accessibility.getFullAXTree`, thêm `web.tabs_list` / `web.tab_switch`, tự dừng trạng thái `needs_human_handoff` khi gặp login/thanh toán/CAPTCHA (**tuyệt đối không vượt CAPTCHA!**), tách rõ profile tạm vs profile opt-in của chủ. |
> | **Set-of-Mark (SoM) / OmniParser v2 / Anthropic Computer Use** | Đánh số trực quan `[1][2][3]` lên ảnh chụp cửa sổ để VLM (như `SDS-AI/softdream`, `Qwen3.8-27B`, `Gemini 3.5-flash-lite`) định vị chính xác widget custom/Canvas không có cây UIA | Tái sử dụng hợp đồng `somMarks` đã có trong `ComputerUseSessionManager` nhưng triển khai vẽ hộp + nhãn `[N]` **thuần C++ ngay trong `xuna_win_capture_som.h`** (không cần cài thêm Python/PyTorch/YOLO nặng!). |
> | **DroidRun / Mobilerun (Android)** | Kết hợp song song `AccessibilityNodeInfo` tree + ảnh chụp màn hình (`AccessibilityService.takeScreenshot()` từ Android 11+ không cần popup MediaProjection) | Thêm `ui.observe_hybrid` cho **Android `dev`** (RAM-only `S3`, tự động tôn trọng `FLAG_SECURE` nên app ngân hàng vẫn đen/an toàn `S12`) + trả **UI-Diff xác minh sau mỗi thao tác `ui.act`** (`H1`). |
> | **Home Assistant & Apple Shortcuts** | Điều khiển nhà thông minh/TV thật có đọc lại trạng thái (`H1`); tôn trọng sandbox iOS bằng đăng ký Shortcut minh bạch (`H5`) | Viết adapter **Home Assistant REST/WS cục bộ thật** trên Desktop nối thẳng vào `smarthome.*`/`tv.*` (và `action.undo` đã có sẵn!); trên iOS thêm **Shortcuts Registry** để chủ tự khai báo tên Shortcut → LLM thấy danh sách thật thay vì đoán mò. |
> | **UFO2 Trajectory RAG + `CapabilityEngine`** | Học công thức tái phát nhanh cho tác vụ lặp lại | Lưu quy trình đã chạy thành công & được chủ xác nhận thành **declarative recipe ngữ nghĩa** (`CapabilityEngine`, dùng neo UIA/AX thay vì tọa độ pixel cứng) → lần sau chạy lại trong `~1–2s`, tự chuyển sang Hybrid Vision chỉ khi UI thay đổi. |

#### Chặng 0 — Contract Lock (Tuần tự)
- Soạn **`ADR-0032-sota-hybrid-control-engine-and-local-bridges.md`** (`0` DB migration, `0` dependency Python/Dart nặng mới).
- Cập nhật `docs/architecture/XUNA_XTP_V1_CONTRACT.md` + **2 thư mục fixtures byte-identical** (`backend/tests/fixtures/xtp/` & `desktop/packages/xuna_xtp/test/fixtures/xtp/`) cho 3 tool cộng thêm:
  1. `cu.act_batch` (`ToolFamily.computerUse`, `R2`, `observes: false`, `steps`: `1..5` hành động `R1/R2` gắn chung 1 `snapshotId`, **cấm tuyệt đối `R3`**, dừng fail-closed tại bước lỗi đầu tiên và trả `completedSteps` + `uiDiff`).
  2. `web.tabs_list` (`R1`, `observes: true`) & `web.tab_switch` (`R2`, chuyển tab theo `tabId` quan sát thật `H3`).
  3. Mở rộng `Android dev` manifest thêm `ui.observe_hybrid` (chỉ xuất hiện trên Android `dev` API `>= 30` khi AccessibilityService đang bật; `play` flavor giữ `0` AccessibilityService).
- Bổ sung trường local-only `homeAssistant` (`enabled: false`, `baseUrl`, `allowedDomains[]`, token lưu file `0600` / Windows ACL tách khỏi `host-policy.json`, không bao giờ đọc/ghi qua remote `xuna/set_policy`) vào `xuna_xtp` `HostPolicy`.

#### Chặng 1 — Chia việc song song (`/teamwork`, Disjoint Ownership)

| Worker | Phạm vi sở hữu file | Nhiệm vụ nâng cấp đột phá |
|---|---|---|
| **Worker-Desktop-WinNative (C++)** | `desktop/windows/runner/` (`xuna_win_capture_som.h`, `xuna_win_send_input.h`, nối gọn trong `xuna_host_plugin.cpp` `+0` baseline growth) | • Triển khai **`captureScreen` native Windows** (DXGI/PrintWindow/BitBlt DPI-aware PerMonitorV2, thu nhỏ cạnh dài `<= 1600px`, encode JPEG/PNG trong RAM, vẽ hộp **Set-of-Mark `[1][2]`** từ `somMarks` ngay trong C++).<br>• Triển khai **Win32 `SendInput`** (`click_point`, double/right click, `drag`, `scroll`, `key_combo`, `type_unicode_text` hỗ trợ đầy đủ tiếng Việt Unicode!) có phục hồi con trỏ và dừng ngay khi E-Stop.<br>• Hook phát hiện **Human-Priority Takeover (`S11`)**: người dùng bấm `Esc` hoặc di chuyển chuột mạnh → hủy tác vụ GUI ngay trong `< 100 ms`. |
| **Worker-Desktop-Control (Dart)** | `desktop/lib/features/computer_use/session/` (`cu_batch_executor.dart`, `cu_ui_diff.dart`) + `desktop/lib/features/browser_bridge/` (`cdp_ax_tree_snapshot.dart`, `cdp_tab_manager.dart`, `cdp_hitl_detector.dart`) + `desktop/lib/features/smarthome/` (`ha_local_bridge.dart`, `ha_token_store.dart`) + `desktop/lib/features/ui/widgets/` (`control_hud_overlay.dart`, `smarthome_policy_card.dart`) | • Bật `enableNativePointerAndCapture: true` trên Windows sau khi native sẵn sàng; triển khai `CuBatchExecutor` (`<= 5` bước `R1/R2`, kiểm tra foreground + focus trước mỗi bước, trả UI-Diff gọn `H1`).<br>• Nâng cấp `CdpBrowserEngineProvider` dùng **`Accessibility.getFullAXTree`** (`ref=e1..eN`), quản lý đa tab (`web.tabs_list`/`web.tab_switch`), phát hiện **HITL barrier** (login/2FA/payment/CAPTCHA → trả `needs_human_handoff`, tuyệt đối không bypass CAPTCHA!).<br>• Triển khai **Home Assistant Local Bridge** thật (REST/WS nội mạng, xác minh trạng thái sau lệnh `H1`, khóa `R3` cho thiết bị khóa cửa/báo động `S12`, hỗ trợ `action.undo`).<br>• Hiện **Desktop Control HUD** gọn khi đang thao tác GUI (`Esc` / chuột / `GPIO14` dừng ngay `S11`). |
| **Worker-Backend** | `modules/actions/application/` (`cu_batch_policy.py`, `recipe_learner_service.py`, cập nhật `catalog_priority.py` & `test_prompt_catalog_drift.py`; `workflows.py` `0` diff, `orchestrator.py` `< 50` net LOC) | • Đăng ký `cu.act_batch`, `web.tabs_list`, `web.tab_switch` trong catalog & bộ kiểm tra drift; cưỡng chế ở tầng orchestrator `cu.act_batch` chỉ được mang bước `R1/R2` (gặp `R3` chặn fail-closed).<br>• Chuẩn hóa xử lý `needs_human_handoff` từ trình duyệt → phát sự kiện sạch tới Mobile mời chủ tự đăng nhập/xác minh trên cửa sổ hiển thị rồi bấm "Tiếp tục".<br>• **Self-Healing Recipe Promotion (`D6`):** Khi chuỗi thao tác thành công và chủ bấm xác nhận lưu, sinh recipe khai báo cho `CapabilityEngine` với neo ngữ nghĩa UIA/AX để lần sau chạy lại nhanh gấp `3–5×`. |
| **Worker-Mobile** | `mobile/android/app/src/dev/kotlin/.../` (`XunaAccessibilityScreenshot.kt`) + `mobile/lib/features/hosts/` (`android_hybrid_observer.dart`, `ios_shortcuts_registry_store.dart`, `presentation/widgets/ios_shortcuts_manage_sheet.dart`) | • **Android `dev` (`API >= 30`):** Triển khai `AccessibilityService.takeScreenshot()` + vẽ khung SoM `[1][2]` trong RAM cho `ui.observe_hybrid` (`0` lưu đĩa `S3`, tôn trọng `FLAG_SECURE` `S12`) + trả **UI-Diff xác minh** sau `ui.act` (`H1`).<br>• **iOS Shortcuts Registry (`H5`/`H6`):** Màn hình gọn để chủ đăng ký danh sách **Apple Shortcuts** có thật trên iPhone (tên + mô tả ngắn) → đưa vào manifest `ios` để XUNA biết chính xác shortcut nào gọi được mà không đoán bừa (vẫn ghi rõ `foregroundOnly: true`). |

#### Chặng 2 — Cổng kiểm chứng bắt buộc (`W6-6`)
- **Windows Live Parity:** Chạy live `xuna_desktop.exe` trên Windows 11 → `screen.capture` + `somMarks` trả ảnh PNG có đánh số `[1][2]` khớp tọa độ DPI thật; `cu.act_batch` 3 bước (click → type tiếng Việt → Enter) thành công trong **1 lượt LLM** và dừng tức thì (`< 100 ms`) khi giả lập di chuột người dùng / bấm `Esc` (`S11`).
- **Playwright-Grade CDP:** Trang có Shadow DOM + link mở tab mới (`target="_blank"`) → `Accessibility.getFullAXTree` bắt đúng `ref=eN`, `web.tabs_list`/`web.tab_switch` chuyển tab chuẩn; gặp màn hình đăng nhập/CAPTCHA giả lập → trả `needs_human_handoff` (`0` hành động vượt CAPTCHA).
- **Android `dev` Hybrid (`emulator-5554` API 34):** `ui.observe_hybrid` trả đủ cây Accessibility + ảnh SoM RAM-only; thử trên Activity gắn `FLAG_SECURE` → fail-closed (`H1`/`S12`).
- **Home Assistant Bridge (`H1`/`S12`):** Không cấu hình → vẫn trả `smarthome_bridge_not_configured`; cấu hình mock HA cục bộ → `smarthome.control` bật đèn + đọc lại trạng thái xác nhận + `action.undo` tắt lại thành công; thiết bị khóa cửa `lock.*` bắt buộc `R3`.
- Toàn bộ 5 repo + `scripts/check_code_health.py --check` **PASS** (`+0` tăng baseline, `6+` XTP fixtures khớp SHA-256 100%).

---

## 3. Bảng Quyết Định Đã Chốt Cho `W6-6` (`W6-D9..W6-D13` — Approved 2026-12-01)

| ID | Nội dung quyết định | Kết quả đã chốt (2026-12-01) |
|---|---|---|
| **W6-D9** | **Vị trí chạy `W6-6` trong chuỗi Wave 6** | **Approved:** Chạy ngay sau `W6-1`: `W6-0 → W6-1 → W6-6 → W6-2 → W6-3 → W6-4 → W6-5`. |
| **W6-D10** | **Cơ chế chống giành chuột PC (`S11`)** | **Approved:** **Desktop Control HUD + Human-Priority Takeover** (`Esc` / di chuột / `GPIO14` nhả quyền `< 100 ms`, ưu tiên OS-API/CDP trước GUI). |
| **W6-D11** | **Trình duyệt nâng cao (`W6-6`)** | **Approved:** Nâng thẳng `CdpBrowserEngineProvider` sang `Accessibility.getFullAXTree` + Multi-Tab + HITL (`0` Node.js/Playwright ngoài). |
| **W6-D12** | **Cầu nối Nhà thông minh (`S12`)** | **Approved:** **Home Assistant Local REST/WS Bridge** (opt-in cục bộ trên Desktop, đọc lại state `H1`, khóa `R3` cho `lock.*`/`alarm.*`). |
| **W6-D13** | **Giới hạn trung thực cho iOS (`H6`)** | **Approved:** **iOS Shortcuts Registry** minh bạch (`foregroundOnly: true`, không lách sandbox Apple). |

### Giới hạn trung thực của `W6-6` (`Rule H6 / H8`)
1. **iOS vẫn bị Apple khóa ở tiền cảnh:** Dù có Shortcuts Registry dễ dùng hơn nhiều, XUNA trên iPhone vẫn **không thể** tự đọc màn hình hay bấm nút trong ứng dụng khác.
2. **Không vượt CAPTCHA / 2FA / khóa màn hình:** Mọi cổng xác minh người dùng trên web hoặc màn hình khóa PIN/vân tay điện thoại đều dừng trung thực ở `needs_human_handoff` để chính bạn thao tác.
3. **Không cần GPU cục bộ cho OmniParser:** Vẽ hộp **Set-of-Mark** dựa trên tọa độ UIA/AX + gửi ảnh cho Vision LLM sẵn có (`SDS-AI/softdream` `~300ms`, `Groq qwen3.8-27b` `~590ms`) nhanh và nhẹ hơn nhiều, nhưng với ứng dụng thuần Canvas/Game không phát ra bất kỳ hộp UIA nào thì độ chính xác click vẫn phụ thuộc vào khả năng nhìn tọa độ của VLM.

---

## 4. Chiến lược chạy `/teamwork` an toàn & Prompt mẫu chuẩn

**Nguyên tắc bắt buộc:** KHÔNG chạy 1 lệnh `/teamwork` gom toàn bộ `W6-0..W6-6` (tránh xung đột Alembic `0028 → 0029 → 0030`, lệch cặp XTP fixtures, tranh chấp các hub `main.py` / `home_binding.dart` / `locales.g.dart` / `xuna_host_plugin.cpp`, và quá tải vòng review). Chạy lần lượt **1 bước đơn (`W6-0`) + 6 phiên `/teamwork` tách sạch theo từng Phase**, áp dụng **cơ chế kiểm thử 2 tầng `T5` (owner-approved 2026-12-01)** để tiết kiệm ~70–80% thời gian chờ test:

1. **`W6-0` (1 agent đơn, không cần `/teamwork` — ĐÃ XONG):** Nâng Gradle `8.14.3` + AGP `8.11.1`, vá Windows flakes, chuyển Knowledge sang `boundPet`, tối ưu tốc độ `pytest`, verify full nền.
2. **Phiên `/teamwork` #1 (`W6-1`) — `T5 Tier 1 (Phase Gate)` — ĐÃ XONG & COMMIT CỤC BỘ:** `ADR-0027` + Migration `0028` + Firmware USB Co-Sign + Desktop Gate v2 & MCP Proxy + Backend Web Research + Mobile Diff/Citations.
3. **Phiên `/teamwork` #2 (`W6-6`) — `T5 Tier 2 (Wave Full Gate — Mốc giữa Wave)`:** `ADR-0032` + XTP `cu.act_batch`/`web.tabs_*` + Windows Native `captureScreen`/SoM/`SendInput` + CDP `AXTree`/HITL + Home Assistant Bridge + Android `dev` `ui.observe_hybrid` + iOS Shortcuts Registry. *(Chạy full regression cả 5 repo tại mốc giữa Wave, tự động commit cục bộ theo `T6` sau khi Victory Audit PASS, không `git push`.)*
4. **Phiên `/teamwork` #3 (`W6-2`) — `T5 Tier 1 (Phase Gate)`:** `ADR-0028` + pin `pypdfium2` + Multi-Attachment & In-RAM BM25 Retriever + Scanned-PDF Vision (`<= 8` trang) + Mobile Pin RAM. *(Bỏ qua `desktop`/`xuna_xtp`/`firmware` vì `0` diff; tự động commit cục bộ theo `T6`.)*
5. **Phiên `/teamwork` #4 (`W6-3`) — `T5 Tier 1 (Phase Gate)`:** Spike & `ADR-0029` + Windows WASAPI Loopback C++ + Map-Reduce 90m + Bookmarks/Recap/Spool + Action Item Activation. *(Bỏ qua `firmware`/`xuna_xtp` nếu `0` diff; tự động commit cục bộ theo `T6`.)*
6. **Phiên `/teamwork` #5 (`W6-4`) — `T5 Tier 1 (Phase Gate)`:** `ADR-0030` + Migration `0029` + Semantic State Dedupe & Delta Diff + Quiet-Hours Morning Digest + Mobile Visual Schedule Studio + Voice WS `schedule_proposal`. *(Bỏ qua `desktop`/`xuna_xtp`/`firmware` vì `0` diff; tự động commit cục bộ theo `T6`.)*
7. **Phiên `/teamwork` #6 (`W6-5`) — `T5 Tier 2 (Wave Full Gate — Chốt cuối Wave 6)`:** `ADR-0031` + Migration `0030` + XTP `fs.import_artifact` + Zero-Knowledge E2EE 2 chiều + In-App Preview + Local Chat Search + ESP32-S3 `AmbientOverlay` RAM-only. *(Chạy full 100% toàn bộ 5 repo trước khi chốt release Wave 6; tự động commit cục bộ theo `T6`.)*

**Quy tắc auto-commit cục bộ sau mỗi Phase (`T6`, owner-approved 2026-12-01):** Ngay sau khi mỗi Phase vượt qua cổng `T5` và Victory Audit, tự động commit cục bộ lần lượt từng submodule đã sửa rồi cập nhật `PROCESS.md` + commit root `xuna_pet` (không cần hỏi lại; **tuyệt đối không `git push`** nếu chủ dự án chưa yêu cầu).

**Mẫu lệnh khởi chạy `/teamwork` cho từng Phase (ví dụ `W6-1` dùng `T5 Tier 1 Phase Gate`; với `W6-6` và `W6-5` đổi `Tier 1 Phase Gate` thành `Tier 2 Wave Full Gate`):**

> `/teamwork [skip-interview] Triển khai Phase W6-1 theo docs/roadmap/XUNA_WAVE6_UPGRADE_PLAN_2026-12-01.md. BẮT BUỘC mọi worker đọc đủ 6 tệp quy tắc (AGENTS.md, XUNA_HONEST_CODE_RULES.md, XUNA_CODE_STANDARDS.md, XUNA_SECURITY_AND_TEAMWORK_RULES.md [S1–S12, T1–T6], và AGENTS.md của từng submodule) trước khi viết code. Chạy tuần tự Chặng 0 Contract Lock (ADR-0027 + Migration 0028 + giao thức XUNA_USB_SIGN_V1) trước khi fan-out song song đúng quyền sở hữu file rời nhau, sau đó tích hợp, Challenger review <= 2 vòng (chỉ chặn P0), và kiểm chứng theo T5 Tier 1 Phase Gate (chỉ repo có diff: static/architecture/budget/drift + toàn bộ test module bị chạm & test mới W6-1, kèm scripts/check_code_health.py --check; không chạy lại full regression các repo không đổi).`

