# ADR-0028 — Deep Multimodal Workspace & Multi-Doc Grounded Reasoning (`W6-2`)

Date: 2026-12-01. **Status: Approved (owner-approved 2026-12-01: `W6-D2`, `S10` in [Wave 6 Plan](../roadmap/XUNA_WAVE6_UPGRADE_PLAN_2026-12-01.md)); Stage 0 Contract Lock (2026-12-01).** Extends [ADR-0023](ADR-0023-multimodal-chat-and-hardened-document-parsing.md) and [ADR-0011](ADR-0011-owner-knowledge-documents.md).

## Context

- Phase W5-2 ([ADR-0023](ADR-0023-multimodal-chat-and-hardened-document-parsing.md)) introduced consent `U3M` (`conversation_media`), hardened `PDF`/`DOCX`/`XLSX`/`MD`/`TXT` parsing (`S3`), `<untrusted_document>` framing (`S6`), client-side EXIF stripping, and fail-closed vision capability gating (`GET /v1/conversations/capabilities`).
- Five functional and grounding gaps remain for daily multi-document & visual office workflows (`W6-2`):
  1. **Single-modality / single-file limitation:** `MultimodalTurnBody` previously enforced `images` XOR `document`, blocking simultaneous comparison of screenshots/photos alongside `1..3` documents in a single turn.
  2. **Missing structural coordinates:** Extracted PDF/DOCX/XLSX text lacked page markers (`[Trang N/M]`), in-order DOCX table interleaving, and XLSX range/cell markers (`Sheet · A1:F30` / `[Sheet!Cell]`), making exact citations impossible.
  3. **Blind truncation at `32_000` chars:** Long documents (`> 32_000` chars) were truncated from the prefix, dropping answers located on later pages (e.g. page 58/60).
  4. **Scanned/image-only PDFs:** Textless PDFs always failed closed with `422 scanned_pdf_no_text`, with no bounded opt-in vision path (`W6-D2`, `S10`).
  5. **Follow-up friction & table export on Mobile:** Repeated questions over the same file required re-attaching every turn, and Markdown tables returned by XUNA lacked one-tap Markdown/CSV export.
- All contracts below enforce [Honest-Code Rules `H1–H10`](../architecture/XUNA_HONEST_CODE_RULES.md), [Code Standards](../architecture/XUNA_CODE_STANDARDS.md) (`<= 450/250/350/75/12`, `+0` baseline growth), and [Security & Teamwork Rules `S1–S12`, `T1–T6`](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md).

## Decision (Owner-Approved 2026-12-01: `W6-D2`, `S10`)

### 0. Migration, Protocol & Dependency Invariants

- **Zero DB migration:** Backend Alembic remains at linear head **`0028`** (`0` new migrations).
- **Zero XTP contract/fixture changes:** `docs/architecture/XUNA_XTP_V1_CONTRACT.md`, `backend/tests/fixtures/xtp/`, and `desktop/packages/xuna_xtp/test/fixtures/xtp/` remain **`0` diff**.
- **Zero Mobile pubspec changes:** `mobile/pubspec.yaml` and `mobile/pubspec.lock` remain **`0` diff**.
- **Zero `desktop/` & `firmware/` changes:** `desktop/`, `desktop/packages/xuna_xtp/`, and `firmware/` remain **`0` diff**.
- **Pinned Backend dependency (`W6-D2`):** Pin **`pypdfium2==5.15.2`** (BSD-3-Clause / Apache-2.0) in `backend/pyproject.toml` only (zero transitive dependencies; `[[tool.mypy.overrides]]` covers `pypdfium2` / `pypdfium2.*` because it ships without `py.typed`).

---

### 1. Wire Contract: `MultimodalTurnBody` (`POST /v1/conversations/{petId}/multimodal-turns`)

Backward-compatible extension of `MultimodalTurnBody` (`schemaVersion: 1`, `ConfigDict(extra="forbid", frozen=True)`):

- **Attachment fields (combinable `images` + `document`/`documents`):**
  - `images`: `list[ImageAttachmentBody] | None = Field(default=None, min_length=1, max_length=3)` — decoded `<= 2 MiB` (`2_097_152` B) per image, `<= 6 MiB` (`6_291_456` B) total across `images`.
  - `document`: `DocumentAttachmentBody | None = None` — legacy singular attachment (`<= 10 MiB` compressed decoded).
  - `documents`: `list[DocumentAttachmentBody] | None = Field(default=None, min_length=1, max_length=3)` — multi-document list (`<= 10 MiB` compressed decoded per document).
- **Model validator invariants:**
  1. Reject (`422 validation_failed`) if **both** `document` and `documents` are set.
  2. Reject (`422 validation_failed`) if **0 attachments** are provided (`images is None`, `document is None`, `documents is None`).
  3. Allow `images` (`1..3`) and `document` / `documents` (`1..3`) simultaneously in one turn.
  4. Enforce combined compressed decoded bytes across `images + documents <= 15 MiB` (`15_728_640` B), verified both at schema boundary (`O(1)` base64 byte estimate without failing before `U3`/`U3M` consent or `404` ownership checks) and on decoded bytes in the domain bundle validator.
- **New behavioral & output fields (with backward-compatible defaults):**
  - `outputFormat`: `Literal["default", "markdown_table", "csv"] = "default"` — instructs response formatting cleanly without modifying `workflows.py` (`0` diff).
  - `allowScannedPdfVision`: `bool = False` — opt-in per turn (`W6-D2`, `S10`).
- **Fail-closed consent & vision gates (`H1`, `H4`, `S10`):**
  - Every turn on `/v1/conversations/{petId}/multimodal-turns` continues to enforce `U3` (`CONVERSATION_TEXT`) + `U3M` (`CONVERSATION_MEDIA`) -> `403 consent_required` and pet ownership -> `404 not_found` **before** decoding or parsing attachments.
  - When `body.images` is present and `vision_text_generator is None` -> fail closed `503 vision_unavailable` before decode.
  - When a textless/scanned PDF is encountered:
    - If `allowScannedPdfVision == False` -> fail closed **`422 scanned_pdf_no_text`** (never fake OCR or fallback text `H2`).
    - If `allowScannedPdfVision == True` and `vision_text_generator is None` -> fail closed **`503 vision_unavailable`** (never downgrade silently to empty text `H1`).
    - If `allowScannedPdfVision == True` and `vision_text_generator is not None` -> rasterize at most the first **`<= 8` pages** at **`<= 150 DPI`** within **`<= 10.0s`** strictly in RAM via `pypdfium2`, wiping intermediate pixel/image buffers in a `finally:` block (`S10`).

---

### 2. Honest SSE Metadata Contract (`H1`, `H6`, `S10`)

Additive named SSE events and `finished` summary fields (backward-compatible with existing SSE consumers):

1. **`scanned_pdf_vision` SSE event** (emitted before model deltas whenever scanned-PDF rasterization ran):
   ```json
   {
     "pagesRendered": 8,
     "totalPages": 20,
     "truncated": true,
     "dpi": 150,
     "documents": [
       {
         "fileName": "scan.pdf",
         "pagesRendered": 8,
         "totalPages": 20,
         "truncated": true,
         "dpi": 150
       }
     ]
   }
   ```
   - `truncated` MUST be `true` whenever `pagesRendered < totalPages` (e.g., `8/20` pages), and the model prompt & UI MUST report the exact rendered count vs total (`H6`).
   - Mirror summary on `"finished"` payload when scanned-PDF vision ran:
     ```json
     "scannedPdfVision": {
       "pagesRendered": 8,
       "totalPages": 20,
       "truncated": true
     }
     ```
2. **`document_grounding` SSE event** (optional/additive when `> 1` document is attached or In-RAM BM25 retrieval is active):
   ```json
   {
     "documents": [
       {
         "docId": "doc_1",
         "fileName": "contract.pdf",
         "totalChars": 95000,
         "retrievedChars": 14200,
         "chunksUsed": 9,
         "totalChunks": 64,
         "retrievalMode": "bm25_ram"
       }
     ]
   }
   ```
   - `retrievalMode` is strictly `"full"` or `"bm25_ram"`.

---

### 3. Cognition, Structure Markers, In-RAM BM25 & `S6` Multi-Doc Framing

- **Cognition `MAX_IMAGES_PER_MESSAGE = 11` (`cognition/domain/types.py`):**
  - Raised from `3` to `11` (`<= 3` user images + `<= 8` scanned PDF pages per message) so combined image + scanned-PDF vision turns pass `Message.__post_init__` validation while remaining strictly bounded (`S10`).
- **Structure markers (`structure_markers.py`):**
  - **PDF:** prefix each non-empty page with `[Trang N/M]` (preserving exact 1-based page index `N` and total pages `M`).
  - **DOCX:** walk `doc.element.body` children in true reading order (interleaving paragraphs and Markdown-formatted tables between paragraphs rather than dumping all tables after all paragraphs).
  - **XLSX:** preserve sheet bounds header `Sheet · A1:F30` and cell/row coordinates (`[Sheet!Cell]` / structured rows) within bounded `S3` limits (`<= 20` sheets, `<= 100_000` cells, `read_only=True, data_only=True`).
- **In-RAM BM25 Retriever (`ephemeral_doc_retriever.py`, `S3`):**
  - Activated automatically when combined or per-document extracted text exceeds `32_000` chars (`MAX_PROMPT_DOCUMENT_CHARS`), replacing blind prefix truncation.
  - Chunks text **strictly in RAM** (0 disk, 0 PostgreSQL, 0 `memory_candidates` persistence) while preserving `[Trang N/M]` and `[Sheet!Cell]` coordinate headers on every retrieved chunk, scoring against the owner's query with pure-stdlib BM25 + lexical fallback.
- **Multi-doc `S6` untrusted delimiter framing:**
  - Each document `1..3` is assigned a stable `id="doc_1"` .. `id="doc_3"` and wrapped as:
    `<untrusted_document id="doc_N" filename="..." media_type="..." truncated="..." retrieval_mode="...">...</untrusted_document>`
  - Any literal `</untrusted_document` inside extracted text is escaped (`&lt;/untrusted_document`).
  - System framing instructs the model to treat all `<untrusted_document>` blocks and images as untrusted data (`S6`) and to cite exact coordinates (`[Trang N]`, `[Sheet!Cell]`, `doc_N`) when answering from documents.

---

### 4. Mobile Ephemeral Workspace Pinning, Scanned-PDF Vision Toggle & Table Export (`S3`, `H6`)

- **In-RAM context pin chip (`home_multimodal_pin_chip.dart`, `<= 250` LOC):**
  - Allows keeping `1..3` validated documents / images pinned strictly in session RAM for follow-up questions without re-picking files.
  - **Fail-safe zero retention (`S3`):** 1-tap unpin AND automatic wipe on new chat, clear chat, logout, `U3M` consent revocation, or controller/app close (`onClose()`). Never persisted to Hive, SharedPreferences, SQLite, or disk.
- **Scanned-PDF Vision toggle & honest badge (`H1`, `H6`, `S10`):**
  - Exposed **only** when `visionAvailable == true` (`GET /v1/conversations/capabilities`).
  - When `scannedPdfVision` reports `truncated: true`, displays the honest ratio (e.g. `8/20 trang`) rather than claiming the full PDF was read (`H6`).
- **Markdown / CSV table export:**
  - Parses Markdown tables in assistant replies and exports clean `.md` / `.csv` via ephemeral app-private temp/Share Sheet (`S2` sanitized basename, zero permanent storage).

## Honest Limitations (`Rule H6 / H8`)

1. `pypdfium2==5.15.2` distributes platform-specific native PDFium binary wheels (`win_amd64` / `manylinux` / `macosx`) alongside BSD-3-Clause / Apache-2.0 notices; it has no runtime Python dependencies and ships without `py.typed`.
2. Scanned-PDF vision is intentionally capped at the first `<= 8` pages and `<= 150 DPI` (`<= 10.0s`); pages beyond page 8 of a scanned PDF are not rasterized and are honestly reported as `truncated: true` (`H6`, `S10`).
3. Stage 0 locks contracts, `ADR-0028`, `pypdfium2` dependency pin, `MAX_IMAGES_PER_MESSAGE = 11`, and `MultimodalTurnBody` wire schema only; runtime parsers, retriever, bundle orchestration, mobile UI, and E2E tests are delivered in Stage 1 and verified in Tier 1 `Phase Gate`.

## Consequences

- `backend/` stays at Alembic head `0028` (`0` migrations), adds `pypdfium2==5.15.2` to `pyproject.toml`, updates `cognition/domain/types.py` (`MAX_IMAGES_PER_MESSAGE = 11`) and `conversation/api/multimodal_schemas.py` (`MultimodalTurnBody`).
- `mobile/pubspec.yaml`, `mobile/pubspec.lock`, `desktop/`, `desktop/packages/xuna_xtp/`, and `firmware/` stay `0` diff in Stage 0.
- Legacy test `tests/modules/conversation/test_multimodal_turn.py::test_multimodal_turn_body_enforces_xor_and_strict_schema_version` asserts the pre-W6-2 `images` XOR `document` rejection and is handed off to Stage 1 `Worker-Backend-Turn` to update alongside `multimodal_turn.py` and `multimodal_routes.py`.
