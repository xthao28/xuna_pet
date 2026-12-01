# XUNA Wave 5 & W6-0 — Biên Bản Nghiệm Thu Phần Cứng & Dịch Vụ Thật (`Rule H8`)

Ngày lập: **2026-12-01** (Asia/Ho_Chi_Minh).  
Phạm vi: Ghi nhận **trung thực 100%** (`H1`, `H8`) trạng thái kiểm chứng Wave 5 (`W5-1..W5-5`) và bước chốt nền `W6-0` trên máy Windows 11 + các dịch vụ live + phần cứng thật. **Tuyệt đối không đánh dấu "Đã kiểm chứng" cho hạng mục chưa chạy trên thiết bị/dịch vụ thật.**

---

## 1. Hạng mục ĐÃ kiểm chứng live (Host Windows 11 + Dịch vụ thật)

| Hạng mục | Môi trường / Lệnh chạy | Kết quả thực tế |
|---|---|---|
| **PostgreSQL 16 + Alembic** (`0024 → 0027` & `downgrade`) | `backend/scripts/serve.py` + `postgresql+psycopg://xuna:xuna@localhost:5432/xuna_test` | **PASS** (2026-11-29 / 2026-12-01): lịch `W5-4` sống qua restart tiến trình, push token mã hóa AES-GCM (`0` plaintext), artifact 1 lần tải trả `410` và xóa blob trên đĩa. |
| **Firebase FCM HTTP v1 OAuth2 Live** | `FcmHttpV1Client._get_access_token()` với `backend/.env.local` (Service Account thật `xuna-pet`) | **PASS** (2026-12-01): đổi JWT RS256 lấy Google OAuth2 access token sống (`len=1024`). |
| **Multi-Provider AI 4 tầng (Chat + Tool + Vision)** | Live HTTP API trong `backend/.env.local`: `#1 SDS-AI/softdream`, `#2 Groq qwen/qwen3.8-27b`, `#3 Gemini gemini-3.5-flash-lite`, `#4 Gemini gemini-3.1-flash-lite` | **PASS** (2026-12-01): cả 4 tầng trả lời Chat + Tool + Vision (`>= 32px`) và failover sống 4/4 tầng qua `create_app()`. |
| **Groq Whisper ASR Live** | `OpenAITranscriptionRecognizer` → `https://api.groq.com/openai/v1` (`whisper-large-v3-turbo`) | **PASS** (2026-12-01): HTTP `200` với WAV mẫu. |
| **`SafeHttpFetcher` HTTPS thật & SSRF (`W5-5`)** | `SafeHttpFetcher` gọi `https://example.com` qua IP-pinned TLS SNI + 7 mục tiêu SSRF nội mạng/metadata | **PASS** (2026-11-29): `https://example.com` `200`, sai SNI bị từ chối, chặn `7/7` SSRF. |
| **Desktop Windows Native + Hook thật (`W5-5`)** | `xuna_desktop.exe` (VS 2022 + Win10 SDK) + `xuna_safety_gate_hook.py` trong sandbox `%APPDATA%` | **PASS** (2026-11-29): `icacls` xác nhận ACL user-only trên `safety-gate.token`, `rm -rf /` & `.ssh/id_rsa` → exit `2`, `fs_read` → exit `0`, offline `R2`/`R3` → exit `2` fail-closed. |
| **Android `dev` APK & Emulator (`emulator-5554`, API 34)** | Biên dịch `fvm flutter build apk --debug --flavor dev` (Gradle `8.14.3` + AGP `8.11.1`, không cờ bỏ qua validation) | **PASS** (2026-12-01, `190.1s`, xuất `build/app/outputs/flutter-apk/app-dev-debug.apk` gồm `google-services.json` `com.example.xuna_mobile.dev` đã đăng ký Firebase). |

---

## 2. Hạng mục CHƯA kiểm chứng trên phần cứng / dịch vụ thật (`Pending Owner Hardware Run`)

Tại thời điểm kiểm tra thiết bị gắn vào máy Windows 11 ngày **2026-12-01** (`Get-CimInstance Win32_SerialPort` chỉ có `COM1`; `adb devices` chỉ có `emulator-5554`, không có điện thoại Android thật qua USB; `backend/.env.local` chưa cấu hình `XUNA_WEB_SEARCH_PROVIDER`):

| # | Hạng mục nghiệm thu phần cứng thật | Trạng thái (`H8`) | Điều kiện cần để chạy & tiêu chí PASS |
|---|---|---|---|
| **HW-1** | **Android vật lý: Google Sign-In + FCM Push thật (`W5-1`, `S1`)** | **Chưa kiểm chứng** | Cài bản `dev` (hoặc `play`) ký bằng debug keystore Windows/Mac đã đăng ký SHA-1/SHA-256 trên Firebase `xuna-pet` lên điện thoại Android thật → đăng nhập Google thành công → khóa màn hình / tắt app → bắn thử push `r3_approval_pending` & `wake_inbox_item` → nhận thông báo content-free `S1` và bấm mở đúng deep-link. |
| **HW-2** | **iOS vật lý: APNs Push + Google Sign-In** | **Bị chặn (chưa có APNs `.p8` / Apple Team trả phí)** | Cần Apple Developer Team ID + APNs Auth Key `.p8` tải lên Firebase Console và bật capability `aps-environment` trong `Runner.entitlements`. |
| **HW-3** | **Điện thoại vật lý: Ghi họp 2+ phút khi khóa màn hình (`W5-3`, `S4`)** | **Chưa kiểm chứng** | Chạy trên điện thoại Android/iOS thật, bấm bắt đầu ghi họp → khóa màn hình 2 phút (và thử có cuộc gọi/ngắt micro) → xác nhận thanh ghi âm luôn hiển thị, foreground service không bị OS giết, biên bản sinh đầy đủ và không còn tệp âm thanh sót lại. |
| **HW-4** | **Mạch ESP32-S3 thật: Ký duyệt `R3` bằng `GPIO0` / Hủy bằng `GPIO14` (`W5-5`, `F3`)** | **Chưa kiểm chứng** | Cắm mạch LILYGO T-Display-S3 (nối BLE với app điện thoại) → kích hoạt lệnh `R3` từ Desktop Safety Gate → xác nhận mã 6 số khớp trên màn hình LCD → bấm `GPIO0` ký P-256 cho phép lệnh chạy và thử `GPIO14` để chặn fail-closed. |
| **HW-5** | **Live `web__search` (`W5-5`, `S6`)** | **Chưa cấu hình provider** | Thêm `XUNA_WEB_SEARCH_PROVIDER=brave` (+ `XUNA_BRAVE_SEARCH_API_KEY`) hoặc `searxng` (+ `XUNA_SEARXNG_BASE_URL`) vào `backend/.env.local` → gọi thử truy vấn tiếng Việt live và xác nhận trả nguồn thật + nội dung bọc `<untrusted_web_content>`. |
| **HW-6** | **Claude Code CLI live với `claude_code_pretooluse.py` (`W5-5`)** | **Chưa kiểm chứng live** | Cấu hình `.claude/settings.json` theo `desktop/tool/README.md` trỏ vào `xuna_desktop.exe` đang chạy → thử chạy lệnh `R1`, `R2`, `R3` và lệnh Hard-Deny trong phiên Claude Code thật. |

---

## 3. Quy tắc cập nhật biên bản này

- Mỗi khi chủ dự án chạy xong một mục `HW-1..HW-6` trên phần cứng/dịch vụ thật, ghi rõ **ngày chạy, thiết bị/OS, kết quả thực tế (độ trễ / log lỗi nếu có)** và chuyển trạng thái sang **Validated**.
- Các mục `HW-1..HW-6` **không chặn** việc triển khai mã nguồn `W6-1` trên host/CI, nhưng **bắt buộc ghi rõ còn mở (`H8`)** cho đến khi có bằng chứng chạy thật.
