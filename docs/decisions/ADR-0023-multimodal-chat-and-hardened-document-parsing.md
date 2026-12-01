# ADR-0023 — Multimodal Inbox, Consent U3M, Zero-Retention Vision Turns & Hardened Document Parsing

Date: 2026-11-27. **Status: Approved (owner-approved 2026-11-27: D2, D4, D5, D9 in `docs/roadmap/XUNA_WAVE5_UTILITY_PLAN_2026-11-27.md`).** Extends [ADR-0009](ADR-0009-cloud-platform-sequencing-and-privacy.md), [ADR-0011](ADR-0011-owner-knowledge-documents.md), and [ADR-0022](ADR-0022-away-from-desk-push-and-ephemeral-artifacts.md); amends [ADR-0011](ADR-0011-owner-knowledge-documents.md) §2.3 (`MAX_DOCUMENT_BYTES` and supported `DocumentMediaType`s).

## Context

- XUNA's Wave 5 Phase W5-2 (`docs/roadmap/XUNA_WAVE5_UTILITY_PLAN_2026-11-27.md` §2) closes four gaps for everyday multimodal interaction (invoices, contracts, error screenshots, PDF/Word/Excel files):
  1. Conversation turns previously accepted only text (or internal Wave C/D tool screenshots via `Message.image_base64`) and had no consent boundary dedicated to owner-uploaded chat photos and documents (`D2`).
  2. Knowledge document extraction in `knowledge/application/documents.py` supported only `text/markdown`, `text/plain`, and a naive regex/zlib PDF extractor (`_extract_pdf_text_stdlib`) with a `2 MiB` cap and `knowledge_documents.media_type` column width `String(32)` (which cannot hold DOCX or XLSX MIME strings).
  3. Accepting compressed Office archives (`DOCX`/`XLSX`), PDFs, and photos introduces zip-bomb, XML External Entity (XXE), macro execution, indirect prompt-injection (`S6`), privacy/EXIF metadata leakage (`S3`), and persona honesty (`H6`) risks.
  4. Existing `backend/src/xuna_backend/modules/conversation/api/routes.py` (`955` LOC, `turn()` `577` LOC / CC `72`), `chat_turn.py` (`1088` LOC), `openai_compatible.py` (`661` LOC), `knowledge/api/routes.py` (`458` LOC), and mobile's `cloud_remote_data_source.dart` (`744` LOC) / `cloud_repository_impl.dart` (`1099` LOC) are frozen at `+0` headroom in `code_budget_baseline.json` (`XUNA_CODE_STANDARDS.md` §5).
- All contracts in this ADR enforce Honest-Code Rules `H1`–`H8`, Security Rules `S3` and `S6`, and Teamwork Contract Lock `T2` before Stage 1 parallel fan-out.

## Decision (Owner-Approved 2026-11-27: D2, D4, D5, D9)

### 1. Consent Class U3M (`conversation_media`, Migration `0026`)

- **Separate opt-in (`D2`):** Add `ConsentClass.CONVERSATION_MEDIA = "conversation_media"` (`U3M`), defaulting to `False` under `U0` (`ConsentState.conversation_media: bool = False`).
- **Wire & backward-compatibility contract:**
  - `GET /v1/consents` returns `"conversationMedia": bool`.
  - `PUT /v1/consents` (`ConsentBody`) accepts optional `conversationMedia: bool | None = None`. Omitting `conversationMedia` preserves the existing state so older clients never accidentally revoke `U3M`.
  - `update_consent` emits `consent.changed` audit metadata key `"conversationmedia"` (`c.value.replace("_", "")[:31]`).
- **Migration `0026` (`backend/migrations/versions/0026_consent_u3m.py`, `revision = "0026"`, `down_revision = "0025"`):**
  - `upgrade()`: adds `consent_records.conversation_media` (`BOOLEAN NOT NULL DEFAULT false`), and alters `knowledge_documents.media_type` from `String(32)` to `String(128)` (matching `ephemeral_artifact_tickets.mime_type` and fitting 71-char DOCX / 65-char XLSX MIME types).
  - `downgrade()`: reverses `knowledge_documents.media_type` to `String(32)` and drops `consent_records.conversation_media`.

### 2. Multimodal Turn Endpoint Contract (Option A: `POST /v1/conversations/{petId}/multimodal-turns`, SSE)

- **Dedicated sibling route (Option A):** Add `POST /v1/conversations/{pet_id}/multimodal-turns` in `backend/src/xuna_backend/modules/conversation/api/multimodal_routes.py` (wired in `main.py`) and sibling `MultimodalTurnRemoteDataSource` + `MultimodalTurnRepositoryImpl` on mobile. Existing `/v1/conversations/{petId}/turns`, `conversation/api/routes.py`, `cloud_remote_data_source.dart`, and `cloud_repository_impl.dart` remain untouched within their `+0` code-budget baselines.
- **Fail-closed consent & ownership gates:** FastAPI `Depends` enforces **both** `RequireConsent(ConsentClass.CONVERSATION_TEXT)` (`U3`) and `RequireConsent(ConsentClass.CONVERSATION_MEDIA)` (`U3M`) -> `403 consent_required` **before** decoding base64 attachments, parsing documents, or invoking any cognition provider. Ownership is verified via `get_owned_pet` -> `404 not_found`.
- **Identical SSE event protocol:** Emits the exact same SSE frame types as `POST /v1/conversations/{petId}/turns` (`mode`, `gesture`, `delta`, `detail`, `audio`, `action_*`, `finished`, `error`, `: keepalive`).
- **Request schema (`MultimodalTurnBody`, `ConfigDict(extra="forbid", frozen=True)`):**
  - `schemaVersion`: `Annotated[Literal[1], BeforeValidator(_require_int_schema_version)]`
  - `text`: `str = Field(min_length=1, max_length=MAX_EXPERT_INPUT_CHARS)` (`8000`; `chat` mode enforces stripped length `<= 500`)
  - `images`: `list[ImageAttachmentBody] | None = Field(default=None, min_length=1, max_length=3)` where `ImageAttachmentBody` (`extra="forbid", frozen=True`) has:
    - `mimeType`: `Literal["image/jpeg", "image/png", "image/webp"]`
    - `data`: `str = Field(min_length=4, max_length=2_800_000)` (base64 of decoded image `<= 2 MiB` / `2_097_152` B per image; decoded total across `1..3` images `<= 6 MiB` / `6_291_456` B)
  - `document`: `DocumentAttachmentBody | None = None` where `DocumentAttachmentBody` (`extra="forbid", frozen=True`) has:
    - `fileName`: `str = Field(min_length=1, max_length=120)` (sanitized basename before prompt framing)
    - `mediaType`: `Literal["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", "text/markdown", "text/plain"]`
    - `data`: `str = Field(min_length=4, max_length=14_000_000)` (base64 of `<= 10 MiB` / `10_485_760` B compressed)
  - **Mutual exclusion validator (`@model_validator`):** Rejects payloads where both `images` and `document` are present OR both are omitted (`422 validation_failed`).
  - **Optional context fields (matching `TurnBody`):** `locale`, `voice`, `speak`, `mode`, `domainId`, `clientTime`, `history`, `pet`, `gestures`, `knowledge`, `extractKnowledge`, `clientCapabilities`, `boardHid`, `selfHostId`, `cuTemplate`, `targetHostId`, `followMe`, `clientSubnetHash`.
- **Cognition `ImagePart` contract (`cognition/domain/types.py`):**
  - `ALLOWED_IMAGE_MIME_TYPES = frozenset({"image/jpeg", "image/png", "image/webp"})`, `MAX_IMAGES_PER_MESSAGE = 3`.
  - Frozen slotted `ImagePart(data_base64: str, mime_type: str = "image/jpeg")` validating non-empty/non-whitespace `data_base64` and `mime_type in ALLOWED_IMAGE_MIME_TYPES`.
  - `Message.images: tuple[ImagePart, ...] = ()` (`len <= 3`, valid only when `role is Role.USER`). Legacy `Message.image_base64` / `Message.image_mime_type` remain untouched for Wave C/D compatibility.

### 3. Hardened Document Parser & Knowledge Limit Unification (`S3`, `D4`, amends `ADR-0011` §2.3)

- **Amends `ADR-0011` §2.3 (Knowledge Limit Unification):**
  - Unify `MAX_DOCUMENT_BYTES` at **`10 MiB` (`10_485_760` B)** across both Knowledge RAG (`POST /v1/pets/{petId}/knowledge-documents`, `UploadDocumentRequest.data` `max_length = 14_000_000`) and ephemeral chat document attachments so quick-action **"Lưu vào Tri thức"** succeeds for valid `2–10 MiB` documents.
  - Expand `DocumentMediaType` to all 5 supported types: `text/markdown`, `text/plain`, `application/pdf`, `application/vnd.openxmlformats-officedocument.wordprocessingml.document`, and `application/vnd.openxmlformats-officedocument.spreadsheetml.sheet`.
  - Preserve `ADR-0011` §2.2–§2.3 bounds: chunk-only storage (zero raw file persistence), `MAX_DOCUMENTS_PER_PET = 20`, `MAX_CHUNKS_PER_DOCUMENT = 400`, `MAX_CHUNKS_PER_PET = 2000`, and `KnowledgeDocumentRow.media_type` `String(128)`.
- **Hard `S3` parser defenses (behind `DocumentTextExtractor` port):**
  - Compressed upload limit: `<= 10 MiB` (`10_485_760` B).
  - Unpacked XML/text stream limit: `<= 32 MiB` (`33_554_432` B) enforced via incremental bounded reads (64 KiB chunks) before full DOM/workbook construction.
  - Archive & structural caps: `<= 1_000` ZIP entries (`MAX_ZIP_ENTRIES`), `<= 100` PDF pages (`MAX_PDF_PAGES`), `<= 20` XLSX sheets (`MAX_XLSX_SHEETS`), `<= 100_000` XLSX cells (`MAX_XLSX_CELLS`).
  - XLSX opened strictly with `read_only=True, data_only=True`; macros, embedded JavaScript, OLE objects, and external formula links are never executed (`S3`).
  - XML/XXE defense: pre-scan Office ZIP XML/`.rels` parts with `defusedxml` to reject `<!DOCTYPE`, `<!ENTITY`, external DTDs, and entity expansion before `python-docx`/`openpyxl` parsing.
  - Per-file parse timeout: `<= 10.0` seconds (`PARSE_TIMEOUT_SECONDS = 10.0`).
  - Magic-byte / ZIP structure verification before parsing or LLM forwarding (`%PDF-` for PDF; `PK\x03\x04` + `[Content_Types].xml` + `word/` or `xl/` for DOCX/XLSX; JPEG `\xff\xd8\xff`, PNG `\x89PNG\r\n\x1a\n`, WebP `RIFF....WEBP` for images).
- **Stable HTTP status & RFC 9457 `application/problem+json` error codes:**
  - `413` (`document_too_large` for doc `> 10 MiB`, PDF `> 100` pages, XLSX `> 20` sheets or `> 100_000` cells; `image_too_large` for single image `> 2 MiB` or total `> 6 MiB`).
  - `415` (`unsupported_media_type` for MIME/magic-byte mismatch or unsupported type).
  - `422` (`encrypted_pdf`, `scanned_pdf_no_text`, `archive_bomb_rejected`, `malformed_document` for `0`-byte/whitespace-only/corrupt/XXE-DTD, `validation_failed` for schema/base64/mutual-exclusion errors).
  - `504` (`document_parse_timeout` when parsing exceeds `10.0s`).
  - Fail closed on errors (`H1`, `H4`); never emit fabricated fallback text (`H2`).
- **Pinned Backend `D4` dependencies (`backend/pyproject.toml`):**
  - `pypdf==7.2.0` (BSD-3-Clause)
  - `python-docx==1.2.0` (MIT)
  - `openpyxl==3.1.5` (MIT, pulls `et-xmlfile==2.0.0`)
  - `defusedxml==0.7.1` (PSF-2.0)

### 4. Untrusted Media Framing, Camera Honesty & Zero Retention (`S3`, `S6`, `H6`)

- **Zero raw media retention (`S3`):** Uploaded images and chat document payloads exist strictly in RAM for the duration of the turn and are **never** written to PostgreSQL, backend disk, `memory_candidates`, `audit_events`, or application logs. Memory candidate extraction runs on `body.text` only, never on attachment contents.
- **Untrusted delimiter framing (`S6`):** Extracted chat document text (bounded to `<= 32_000` chars) is wrapped in `<untrusted_document filename="..." media_type="..." truncated="...">...</untrusted_document>` with any literal `</untrusted_document>` escaped and explicit system instructions declaring the block untrusted data. Indirect instructions inside documents or images MUST NEVER auto-approve actions, lower risk tiers, trigger unauthorized `R2`/`R3` tools, or fabricate owner confirmation (`D6`).
- **Conditional camera honesty (`H6`):** `PERSONA_CORE_VI` / `PERSONA_VI` / `PERSONA_EXPERT_VI` in `chat_turn.py` remain unchanged so text-only and document-only turns (`has_images=False`) keep `"không có camera nên không nhìn thấy gì"`. Only when `has_images=True` (`1..3` verified user images) does the multimodal turn prompt swap that clause for honest still-image framing (acknowledging the attached images while still denying live camera streaming or ambient audio).

### 5. Mobile Client-Side EXIF Strip, Resize & Pinned Dependencies (`D5`)

- **Client-side metadata stripping (`S3`):** Before any network upload, mobile runs pure-Dart `ExifStripper` on JPEG, PNG, and WebP bytes to strip 100% of EXIF, GPS IFD, XMP, and IPTC metadata segments/chunks and asserts zero residual metadata (`hasMetadata == false`).
- **Bounding & compression:** Mobile scales the longest image edge to `<= 1600px` and compresses each image to `<= 2 MiB` (`2_097_152` B) and combined payload to `<= 6 MiB` (`6_291_456` B) decoded across `1..3` images.
- **Pinned Mobile `D5` dependencies (`mobile/pubspec.yaml`):**
  - `image_picker: 1.2.4` (BSD-3-Clause)
  - `file_picker: 11.0.3` (MIT)

### 6. Explicit Vision Capability Gating & `GET /v1/conversations/capabilities` (Amendment 2026-12-01, `H1`/`H4`/`H6`)

- **Fail-closed vision configuration (`backend/src/xuna_backend/core/config.py`, `modules/cognition/infrastructure/vision_generator.py`):**
  - `XUNA_TEXT_SUPPORTS_VISION` defaults to `false` (strict boolean parsed at startup). No provider is ever probed or matched by model-name heuristics (`H5`).
  - Optional dedicated vision model via `XUNA_VISION_PROVIDER` (`openai_compatible` / registered `Capability.TEXT` adapter) + `XUNA_VISION_BASE_URL`, `XUNA_VISION_MODEL`, `XUNA_VISION_API_KEY`, `XUNA_VISION_API_KEY_HEADER` (default `authorization`). When `XUNA_VISION_PROVIDER` is set, image turns route to that dedicated generator; otherwise when `XUNA_TEXT_SUPPORTS_VISION=true`, image turns reuse the primary `text_generator`; otherwise `app.state.vision_text_generator` is `None`.
- **Fail-closed pre-decode rejection & runtime guard (`multimodal_routes.py`, `vision_guard.py`):**
  - When `body.images` is present and `app.state.vision_text_generator is None`, `POST /v1/conversations/{petId}/multimodal-turns` returns **`503 Service Unavailable`** with RFC 9457 `code: "vision_unavailable"` **before** decoding base64 image bytes or calling any provider. Document-only turns (`body.document`) remain unaffected.
  - When a configured vision generator rejects an image payload at runtime with HTTP `400`, `VisionRejectionGuard` maps the terminal stream error to `code: "vision_unavailable"` instead of generic `provider_unavailable` (`H4`), with zero retries and zero retained bytes.
- **Capabilities discovery (`GET /v1/conversations/capabilities`):**
  - Authenticated endpoint (Firebase Auth `CurrentOwner`; requires no consent class) returning `{schemaVersion: 1, vision: bool, scheduleProposals: bool}`.
  - Mobile (`HomeAttachmentService.visionAvailable`) initializes fail-closed to `false`, refreshes on sign-in / app resume / binding, disables Camera & Gallery pickers while `visionAvailable == false` (leaving Document attachment enabled), and surfaces a localized VI/EN notice (`home_attachmentVisionUnavailable`). If a `vision_unavailable` response arrives mid-session, mobile flips `visionAvailable = false` immediately.

## Honest Limitations (Rule H6 / H8)

1. `python-docx==1.2.0` pulls `lxml==6.1.3` (BSD-3-Clause), which distributes prebuilt binary C-extension wheels (`cp312-win_amd64` / `manylinux` / `macosx`) rather than a pure-Python wheel; `pypdf`, `openpyxl` (`et-xmlfile`), and `defusedxml` are pure-Python wheels.
2. `file_picker` is pinned at `11.0.3` instead of `13.4.1` because `file_picker >= 12.0.0` depends on `windows_file_picker` (`win32: ^6.3.0`), which conflicts with already-pinned `share_plus: 12.0.2` (`win32: ^5.5.3`).
3. Real iOS/Android camera, gallery picker, physical-device EXIF verification, and live external vision-capable LLM calls remain subject to real-device / live-provider validation (`H8`); host and PostgreSQL tests verify fail-closed `503 vision_unavailable`, runtime 400 mapping, `GET /v1/conversations/capabilities`, and mobile UI gating.

## Consequences

- `backend/` adds linear migration `0026`, `ConsentClass.CONVERSATION_MEDIA`, `KnowledgeDocumentRow.media_type` `String(128)`, `ImagePart` / `Message.images`, and `D4` dependencies while preserving all `code_budget_baseline.json` caps at `+0` growth.
- `mobile/` pins `image_picker: 1.2.4` and `file_picker: 11.0.3` in `pubspec.yaml` / `pubspec.lock` (`fvm` Flutter `3.47.9`).
- `firmware/` and `desktop/` have zero changes in Phase W5-2 Stage 0.
