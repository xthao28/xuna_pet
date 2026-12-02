# XUNA Wave 6 & W7-0 — Biên Bản Nghiệm Thu Thực Chiến & Phần Cứng Thật (`Rule H8`)

Ngày lập: **2026-12-02** (Asia/Ho_Chi_Minh).  
Phạm vi: Ghi nhận **trung thực 100%** (`H1`, `H8`) trạng thái kiểm chứng toàn bộ **Wave 6 (`W6-0..W6-6`, commit gốc `eccf501`)** và nền **Wave 7 `W7-0` (`ADR-0033`)** trên phần cứng, hệ điều hành và dịch vụ live thật. **Tuyệt đối không đánh dấu "Validated" cho hạng mục chưa chạy thực tế.**

---

## 1. Nền Tự Động Đã Kiểm Chứng (`T5 Tier 2 Wave Full Gate` — Host Windows 11)

| Repo / Phạm vi | Mốc commit Wave 6 | Bằng chứng kiểm chứng tự động (`2026-12-02`) |
|---|---|---|
| **`backend/`** | `f40424f` | `ruff check`, `mypy src` (`0` lỗi / `474` tệp), Alembic `0030 <-> 0029`, full PostgreSQL `pytest` **`2,230/2,230` PASS** |
| **`desktop/packages/xuna_xtp/`** | `462e34b` | `fvm dart analyze --fatal-infos`, `code_budget_cli --check`, full `fvm dart test` **`329/329` PASS**, **`7/7`** XTP fixtures SHA-256 `0` mismatch |
| **`desktop/`** | `462e34b` | `fvm flutter analyze --no-pub`, `code_budget_cli --check`, full `fvm flutter test` **`579/579` PASS**, `tool/tests` **`17/17` OK**, `fvm flutter build windows --debug` **PASS** |
| **`mobile/`** | `d923bd7` | `fvm flutter analyze --no-pub`, `code_budget_cli --check`, full `fvm flutter test` **`1,076/1,076` PASS**, `fvm flutter build apk --debug --flavor dev` **PASS** |
| **`firmware/`** | `933f6f6` | `check_code_budget.py` PASS, `pio test -e native` **`445/445` PASS**, `pio run -e xuna_t_display_s3` & `xuna_ams` (`xuna_core` purity **PASS**) |
| **Cross-Repo Code Health** | `eccf501` | `scripts/check_code_health.py --check` **PASS** (`+0` tăng baseline trên cả `5` repo, `0` vi phạm layer) |

---

## 2. Hạng Mục Nghiệm Thu Thực Chiến Trên Phần Cứng & Dịch Vụ Sống (`Pending Owner Live Run`)

| Mã | Phase | Hạng mục nghiệm thu thực tế | Trạng thái (`H8`) | Cách chạy & Tiêu chí PASS |
|---|---|---|---|---|
| **W6-L1** | `W6-1` | **ESP32-S3 USB-Serial Offline Co-Sign (`GPIO0`/`GPIO14`, `S9`) & Live `web__research` (`S6`)** | **Chưa kiểm chứng live** | Cắm trực tiếp LILYGO T-Display-S3 qua USB vào PC Windows chạy `xuna_desktop.exe` → kích hoạt lệnh `R3` qua MCP Safety Proxy (`mcp_safety_proxy.py`) → xác nhận mã 6 số hiện trên LCD trong `< 150 ms`, bấm `GPIO0` ký P-256 cho qua, bấm `GPIO14` từ chối + E-Stop; cấu hình `XUNA_WEB_SEARCH_PROVIDER` rồi thử `web__research` live kiểm tra trích dẫn URL `https://`. |
| **W6-L2** | `W6-2` | **Live Vision Scanned-PDF (`<= 8` trang) + Mobile Multi-Attachment & Share Sheet** | **Chưa kiểm chứng live** | Cài bản Android/iOS thật, đính kèm đồng thời `1` ảnh + `2` tài liệu (gồm `1` PDF scan `> 8` trang) → bật opt-in Scanned-PDF Vision → xác nhận badge trung thực `8/N` trang (`S10`), hỏi chéo tài liệu và xuất bảng Markdown/CSV qua OS Share Sheet (`S2`). |
| **W6-L3** | `W6-3` | **Windows 10/11 WASAPI Loopback (`owner_mic` + `remote_audio`) Live + Map-Reduce 20+ phút** | **Chưa kiểm chứng live** | Chạy `xuna_desktop.exe` trên Windows 11, bật cuộc gọi thử nghiệm phát âm thanh ra loa + nói vào mic → xác nhận Recording Pill Always-On-Top không thể ẩn (`S10`), tách đúng 2 track `[Bạn]` / `[Phía đối tác]`, bấm `[BOOKMARK]` & Rolling Recap 3 phút, xác nhận `0` tệp audio còn sót sau khi dừng (`S4`). *(macOS `ScreenCaptureKit` tách sang `W6-3b`.)* |
| **W6-L4** | `W6-4` | **FCM Push `morning_digest_ready` lúc `07:00` local + Visual Schedule Studio trên điện thoại thật** | **Chưa kiểm chứng live** | Tạo watcher trong `ScheduleEditorSheet`, kích hoạt sự kiện trong giờ im lặng (`22:00–07:00`) → xác nhận `0` spam ban đêm, nhận đúng `1` Push content-free (`S1`) lúc kết thúc giờ im lặng và mở `GET /v1/schedules/digest` trên điện thoại thật. |
| **W6-L5** | `W6-5` | **Live TLS E2EE Relay `PC <-> Phone` + Hardware KeyStore/Secure Enclave + ESP32 `AmbientOverlay`** | **Chưa kiểm chứng live** | Chạy backend + desktop + điện thoại thật qua mạng: gửi file 2 chiều mã hóa ECDH P-256 + AES-256-GCM (`S8`), xác nhận `fs.import_artifact` chỉ vào `DraftWorkspace`, và xác nhận LCD ESP32-S3 hiện icon `REC`/`!`/badge qua USB-Serial rồi tự tắt sau `30s` khi rút USB (`0` ghi NVS). |
| **W6-L6** | `W6-6` | **Windows Live SoM/`SendInput`/Takeover `< 100 ms` + Chrome CDP + Home Assistant LAN + Android `dev` `FLAG_SECURE`** | **Chưa kiểm chứng live** | Chạy `cu.act_batch` live trên màn hình Windows (nhúc nhích chuột/`Esc` xác nhận hủy `< 100 ms` `S11`), nối Chrome CDP `Accessibility.getFullAXTree` + tab switch + gặp login/CAPTCHA dừng ở `needs_human_handoff`, nối Home Assistant LAN thật kiểm chứng `smarthome.control` + `action.undo` + `lock.*` ép `R3`, và chạy Android `dev` APK (`API >= 30`) kiểm chứng `FLAG_SECURE` fail-closed (`S12`). |
| **W7-L0** | `W7-0` | **Live 4-Tier Eval (`live_agent_eval.py --live`) & Optional Local Ollama (`S16`)** | **Chưa kiểm chứng live** | Chạy `backend/.venv/Scripts/python.exe backend/scripts/live_agent_eval.py --live --include-local-llm` với `backend/.env.local` thật → ghi tỷ lệ PASS / `false_success == 0` / độ trễ p50/p95 của cả 4 tầng cloud và (nếu đã cài Ollama cục bộ) xác nhận chế độ **Riêng tư Cục bộ** trả lời khi Ollama chạy và chặn `503 local_llm_unavailable` (`0` rò ra cloud) khi tắt Ollama. |

---

## 3. Quy tắc cập nhật (`H1`, `H8`)

- Khi hoàn tất bất kỳ mục `W6-L1..W6-L6` hoặc `W7-L0` trên phần cứng/dịch vụ thật, ghi rõ **ngày chạy, cấu hình thiết bị/OS, kết quả đo thực tế (độ trễ / log lỗi nếu có)** trước khi đổi trạng thái sang **Validated**.
- Kết quả `--dry-run` và unit/E2E test trên host **không** thay thế cho biên bản nghiệm thu sống này.
