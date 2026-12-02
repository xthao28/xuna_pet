# ADR-0033 — Private Local LLM Fallback, Live Agent Eval Harness & 1-Command Bootstrap (`W7-0`)

- **Date:** 2026-12-02
- **Status:** Approved (`W7-D2`, `S16`, 2026-12-02 via `/grill-me`); Contract Locked for Phase `W7-0`
- **Extends:** [ADR-0008](ADR-0008-cloud-brain-authority-and-identity.md), [ADR-0009](ADR-0009-cloud-platform-sequencing-and-privacy.md), [ADR-0023](ADR-0023-multimodal-chat-and-hardened-document-parsing.md), [ADR-0028](ADR-0028-deep-multimodal-workspace-and-multi-doc-reasoning.md)
- **Related rules:** [XUNA_HONEST_CODE_RULES.md](../architecture/XUNA_HONEST_CODE_RULES.md) (`H1–H10`), [XUNA_SECURITY_AND_TEAMWORK_RULES.md](../architecture/XUNA_SECURITY_AND_TEAMWORK_RULES.md) (`S6`, `S16`, `T1–T6`), [XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md](../roadmap/XUNA_WAVE7_UPGRADE_PLAN_2026-12-02.md)

---

## 1. Context

After completing Wave 6 (`W6-0..W6-6`, `ADR-0027..0032`, Alembic `0030`, `4,676/4,676` host/CI tests PASS across all 5 repositories), Wave 7 begins with Phase `W7-0` to close three operational and privacy gaps before adding new stateful capabilities:

1. **Private / offline opt-in inference (`W7-D2`, `S16`):** Owners who want sensitive turns processed strictly on their own machine (e.g., via a loopback Ollama or OpenAI-compatible local server) need an opt-in **"Private Local-Only Mode"** that NEVER silently falls back to cloud LLM, cloud code-specialist, cloud vision, or cloud embedding providers when the local server is absent or fails.
2. **Real-world 4-tier AI evaluation:** Wave 6 added `cu.act_batch`, Set-of-Mark grounding, `web__research` prompt-injection isolation, `semantic_diff` state extraction, and `meeting` Map-Reduce synthesis. We need a repeatable CLI harness (`backend/scripts/live_agent_eval.py`) that supports deterministic `--dry-run` validation in CI and live evaluation against the owner's 4-tier provider chain.
3. **Zero-Docker 1-command local bootstrap & honest Wave 6 live acceptance:** Owners running Windows/macOS locally should be able to verify PostgreSQL, `.env.local`, Alembic head, and provider readiness with one script (`scripts/xuna_bootstrap.py`) without requiring Docker, paired with an honest `H8` acceptance log (`docs/roadmap/wave6-live-acceptance.md`).

---

## 2. Scope Boundaries (`W7-0`)

- **Database migrations:** `0` (Alembic remains strictly at `0030`).
- **Dependencies:** `0` new packages (`backend/pyproject.toml`, `mobile/pubspec.yaml`, `mobile/pubspec.lock` unchanged).
- **Submodules touched:** `backend/`, `mobile/`, and root `scripts/` + `docs/`.
- **Submodules untouched (`0` diff):** `desktop/`, `desktop/packages/xuna_xtp/`, `firmware/`.

---

## 3. Contract Decisions

### 3.1 Environment Configuration (`XUNA_LOCAL_LLM_*`)

All fields are optional and disabled by default (`""`):

| Variable | Default | Validation / Contract |
|---|---|---|
| `XUNA_LOCAL_LLM_BASE_URL` | `""` | Empty = unconfigured. When non-empty, MUST pass strict loopback guard (`http://` or `https://`, no userinfo, no query/fragment, host strictly `localhost` or a loopback IP `127.0.0.0/8` / `::1`). Any non-loopback hostname/IP (LAN, RFC1918, cloud metadata, `0.0.0.0`, public domain) fails closed with `ValueError` (`S6`/`S16`). |
| `XUNA_LOCAL_LLM_MODEL` | `""` | Local model identifier (e.g. `qwen2.5:7b`). Required together with `BASE_URL` for `configured = true`. |
| `XUNA_LOCAL_LLM_API_KEY` | `""` | Optional bearer token for loopback servers requiring one; never logged. |
| `XUNA_LOCAL_LLM_TIMEOUT_S` | `45.0` | Strict bounds `(0, 120]`. |
| `XUNA_LOCAL_LLM_PROBE_TIMEOUT_S` | `1.5` | Strict bounds `(0, 10]`. |

### 3.2 Loopback Health Probe & Capabilities Contract (`GET /v1/conversations/capabilities`)

`GET /v1/conversations/capabilities` (authenticated, `schemaVersion: 1`) adds four backward-compatible fields:

```json
{
  "schemaVersion": 1,
  "vision": false,
  "scheduleProposals": false,
  "localLlm": false,
  "localLlmConfigured": false,
  "localLlmModel": null,
  "localLlmReason": "not_configured"
}
```

- `localLlmReason` closed set: `"ready"`, `"not_configured"`, `"unreachable"`, `"model_not_found"`, `"invalid_url"`.
- When unconfigured, the probe performs `0` network I/O and returns `localLlm: false`, `localLlmConfigured: false`, `localLlmReason: "not_configured"`.
- When configured, `LocalLlmProvider.probe()` queries `{origin}/api/tags` (Ollama format) and falls back to `{origin}/v1/models` (OpenAI-compatible loopback format) within `XUNA_LOCAL_LLM_PROBE_TIMEOUT_S`.
- `localLlm` is `true` **only** when the loopback server responds `200 OK` and lists the configured model (exact match or `<model>:latest` when the configured name omits a tag). Never reports `true` when unreachable or missing the model (`H1`/`H6`).

### 3.3 Private Local-Only Turn Enforcement (`S16`, Fail-Closed)

Both `POST /v1/conversations/{petId}/turns` (`TurnBody`) and `POST /v1/conversations/{petId}/multimodal-turns` (`MultimodalTurnBody`) accept an optional boolean field:

- `privateLocalOnly: bool = False` (omitted by older clients → existing cloud behavior unchanged).

When `privateLocalOnly` is `true`:
1. Backend **MUST probe/resolve the local loopback provider first** before calling any cloud service. If unconfigured or unavailable, fail closed immediately with HTTP **`503 Service Unavailable`** and RFC 9457 problem code **`local_llm_unavailable`**.
2. Backend **MUST NOT** call any cloud text generator (`text_generator`, `expert_text_generator`, `code_text_generator`), cloud vision generator (`vision_text_generator`), or cloud embedder (`embedder` is bypassed for that turn; local lexical matching only).
3. On `/multimodal-turns` with `privateLocalOnly=true`:
   - In-RAM parsed text documents (PDF/DOCX/XLSX/MD/TXT) run 100% locally and are sent strictly to the local loopback model (`0` cloud calls).
   - Image attachments or `allowScannedPdfVision=true` fail closed with HTTP **`503 local_llm_unavailable`** (until a local vision-capable model is explicitly declared in a later ADR).
4. If the local loopback server fails during streaming, emit SSE `error` with `{"code": "local_llm_unavailable"}` and **NEVER** fail over to any cloud provider (`S16`).

### 3.4 Mobile UI Honesty Contract (`H1`/`H6`)

- Mobile reads `localLlm`, `localLlmConfigured`, `localLlmModel`, and `localLlmReason` from `GET /v1/conversations/capabilities` (older backends omitting those keys default fail-closed to `localLlm: false, localLlmReason: 'not_configured'`).
- The chat composer exposes an opt-in **"Riêng tư Cục bộ" (Local LLM)** pill/toggle:
  - When `localLlm == false`, the toggle cannot activate `privateLocalOnly` and transparently displays why it is unavailable (`not_configured` / `unreachable` / `model_not_found`) when tapped.
  - When `localLlm == true`, tapping enables `privateLocalOnly = true` on subsequent chat & document turns, visibly highlighted; if a turn returns `local_llm_unavailable`, Mobile maps it to `AccountExceptionKind.localLlmUnavailable`, resets availability fail-closed, and shows an honest localized message without silently resending to cloud.

### 3.5 Live Agent Eval Harness & 1-Command Bootstrap

- **`backend/scripts/live_agent_eval.py`**:
  - Evaluates 5 Wave 6 scenarios: `cu_act_batch`, `som_grounding`, `web_research_injection`, `semantic_diff`, and `meeting_map_reduce`.
  - `--dry-run` executes deterministic offline self-verification (all graders + fail-closed negative assertions + JSON/Markdown report output) with `0` network calls.
  - `--live` loads `backend/.env.local` (never printing API keys), runs configured tiers (and optional `--include-local-llm`), records pass rate, `false_success` count, and latency, and writes an honest `H8` report.
- **`scripts/xuna_bootstrap.py`**:
  - Pure Python stdlib; requires **no Docker**.
  - Supports `--check` (JSON/human diagnostics) and bootstrap setup: ensures `backend/.env.local` exists from `.env.example` (never overwriting secrets), validates PostgreSQL reachability, runs Alembic `upgrade head` when `.venv` is present, probes configured 4-tier AI endpoints and optional loopback Ollama (gracefully reporting unavailable without blocking bootstrap).

---

## 4. Consequences

- **Privacy & Security (`S6`, `S16`):** Guarantees zero silent cloud leakage when Private Local-Only Mode is active and blocks SSRF via loopback-only URL validation.
- **Zero Lockfile / Schema Churn:** Preserves `0030 (head)`, `0` new dependencies, and `0` diff on `desktop/`, `xuna_xtp/`, `firmware/`.
- **Baseline Ratchet:** Extracting `turn_provider_selector.py` from `conversation/api/routes.py` and `cloud_turn_context_json.dart` from `cloud_repository_impl.dart` keeps legacy baselines strictly non-growing (or shrinking).
