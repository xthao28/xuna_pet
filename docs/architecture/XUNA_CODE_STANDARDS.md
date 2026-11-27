# XUNA Code Standards & Modularity Guardrails

Status: **Approved** by the owner on **2026-11-27**. Applies to every coding agent (Claude Code, Codex, Cursor, Copilot, Antigravity, Gemini, …) and every engineer across all repositories: `xuna_pet`, `backend/`, `desktop/` (including `packages/xuna_xtp`), `mobile/`, `packages/xuna_shared`, and `firmware/`.

Companion rules: [Root AGENTS.md](../../AGENTS.md) · [XUNA Honest-Code Rules](XUNA_HONEST_CODE_RULES.md) · [Backend AGENTS.md](../../backend/AGENTS.md) · [Desktop AGENTS.md](../../desktop/AGENTS.md) · [Mobile AGENTS.md](../../mobile/AGENTS.md).

---

## 1. Proven Industry Foundations

These standards combine battle-tested practices from large production codebases, adapted to XUNA's multi-stack architecture (Python backend, Flutter/Dart desktop & mobile, pure-Dart protocol packages, C++11 embedded firmware):

1. **Google Engineering Practices & Style Guides:** single-purpose files and PRs; **never mix structural refactoring with feature/behavior changes**; guard clauses (flat control flow); explicit dependency injection over hidden globals.
2. **Deep Modules over Shallow Wrappers** (*A Philosophy of Software Design*, John Ousterhout): decompose by **cohesive capability**, not arbitrary line slicing. A good module exposes a small, clear interface that hides non-trivial internal logic; avoid chains of trivial pass-through wrappers.
3. **Stripe / Meta Monotonic Ratchet & Evolutionary Fitness Functions** (*Building Evolutionary Architectures*): architecture boundaries and complexity limits are **machine-enforced in tests and CI**, not just prose. Legacy debt is frozen in a per-repo baseline that may **only shrink, never grow**.
4. **Parse, Don't Validate (Make Illegal States Unrepresentable):** parse untrusted inputs once at system boundaries (`api/`, `frames.dart`, BLE codecs, `DeviceProof`) into immutable typed value objects (`@dataclass(frozen=True, slots=True)`, Pydantic `strict=True, extra="forbid"`, `const` Equatable entities, exhaustive enums). Inner domain/application code never re-parses raw maps.
5. **Command-Query Separation (CQS) & Pure Core:** separate deterministic business rules, risk classifiers, codecs, and formatters from I/O, DB transactions, and OS/network calls so core logic is fast and unit-testable without heavy mocks.
6. **Rule of Three (Pragmatic DRY):** tolerate one duplication rather than inventing a premature abstraction; extract a shared component on the third occurrence — or immediately when two places must share a security/protocol invariant.
7. **NASA/JPL "Power of 10" & Embedded C++ Discipline (`firmware/`):** bounded loops, fixed-size buffers, zero dynamic heap churn in hot render/event loops, strict `-Wall -Wextra -Werror`, checked error paths, hardware-free `xuna_core`.

---

## 2. Quantitative Code Budgets (Balanced Tier — Owner-Approved 2026-11-27)

Every **new** source file, class, and function — and every refactored unit once cleaned — MUST stay within these budgets:

| Scope | Hard Limit | Soft Review Limit | Notes |
| --- | ---: | ---: | --- |
| **Source file** (general) | **≤ 450 LOC** | ≤ 350 LOC | Non-test production source (`src/`, `lib/`, `include/`, native plugins) |
| **UI Widget / Page file** (Flutter) | **≤ 250 LOC** | ≤ 200 LOC | `mobile/` & `desktop/` UI files (`*_page.dart`, `*_widget.dart`, `*_card.dart`, `*_sheet.dart`, `*_dialog.dart`, `*/widgets/**`) |
| **Class / Struct / Extension / Mixin** | **≤ 350 LOC** | ≤ 12 public methods · ≤ 7 constructor deps | Excess constructor params = God-class smell; extract a cohesive collaborator |
| **Function / Method** | **≤ 75 LOC** | ≤ 40 LOC | Extract named helpers or strategy handlers before reaching 75 LOC |
| **Cyclomatic Complexity (McCabe)** | **≤ 12** | ≤ 10 | Counts branching points (`if`, `elif`, `for`, `while`, `except`/`catch`, `case`, `&&`/`||`/`and`/`or`, ternary `?:`) |
| **Control-Flow Nesting Depth** | — | **≤ 4 levels** | Use early returns / guard clauses instead of nested `if/else` ladders |
| **Function Parameters** | — | **≤ 5 parameters** | Group related arguments into a typed dataclass / Pydantic model / Dart record |

### Explicit Exemptions (Never Abused for Business Logic)

Only the following categories are exempt from the file-LOC cap and MUST be explicitly excluded in the guard configuration:
- Auto-generated files (`*.g.dart`, `*.freezed.dart`, `assets.dart`, `generated_plugin_registrant.*`, Alembic migrations `migrations/versions/`).
- Static binary/pixel/font asset tables (`firmware/src/assets/XunaAnimatedScene.cpp`, `XunaTrackA.cpp`, `XunaUiFont.cpp`).
- Vendored third-party libraries (`firmware/lib/qrcodegen/`).
- Pure declarative tool/schema/fixture data catalogs (only if they contain zero branching business logic; new catalogs must still be split per tool family).

---

## 3. Architecture Boundary Enforcement (Machine-Checked)

| Repository | Enforced Boundaries | Enforcement Mechanism |
| --- | --- | --- |
| **`backend/`** | `domain` stdlib-only; `application` framework-free & `core`-free; `api` no direct SQLAlchemy/Alembic/psycopg; vendor SDKs only in `infrastructure/`; `core` never imports `modules/` | [test_architecture.py](../../backend/tests/test_architecture.py) + [test_code_budget.py](../../backend/tests/test_code_budget.py) (`pytest`, `scripts/check.sh`) |
| **`desktop/packages/xuna_xtp/`** | 100% pure Dart: zero `package:flutter/*`, zero `dart:io`, zero platform plugins | `architecture_and_budget_test.dart` (`dart test`) |
| **`desktop/`** | Non-UI feature/service/tool/policy/exec/watch/session code never imports `package:flutter/{material,cupertino,widgets}.dart`; OS calls behind `xuna/host` channel or dedicated platform adapters | `architecture_and_budget_test.dart` (`flutter test`) |
| **`mobile/`** | `domain/` pure Dart (no Flutter/GetX/Dio/Hive/BLE/data/presentation); `data/` no `presentation/` or `locales.g.dart`; `presentation/` (except `binding/`) no `data/`; `core/` & `shared/` no `features/` (except routes/app binding) | `architecture_and_budget_test.dart` (`flutter test`) |
| **`firmware/`** | `lib/xuna_core/` has zero Arduino/ESP-IDF/hardware includes; native C++11 `-Wall -Wextra -Werror` | `firmware/tools/check_core_purity.py` + `firmware/tools/check_code_budget.py` |

---

## 4. Required Decomposition Patterns (Preventing & Breaking God Classes)

When a class or function approaches the budget limits, apply one of these standard patterns instead of appending another branch:

1. **Strategy + Registry (Workflows, Pipelines, Tool Families, Watch Modes):**
   - Replace mega `if/elif`/`switch` runners (`CompositeWorkflowRunner`, `CrossHostPipelineRunner`, `HostToolDispatcher`) with a small typed protocol/interface and **one file per workflow or tool family**, registered in a thin registry/dispatcher (`<= 200 LOC`).
2. **Thin Coordinator + Focused Collaborators (Orchestrator, Session Managers, Controllers):**
   - Split orchestration responsibilities cleanly: **preflight/validation**, **approval/cosigning**, **execution/transport**, **watch/async lifecycle**, and **summary/error formatting** each belong in their own cohesive class/module.
   - Keep the top-level coordinator focused solely on high-level flow wiring.
3. **Thin Transport / API Layer (FastAPI Routes, WebSocket Endpoints, BLE Handlers):**
   - HTTP routes and WebSocket endpoints only: (a) parse & validate input schema, (b) enforce auth/consent/idempotency, (c) delegate to an application use case or dedicated session runner class, and (d) map domain exceptions to RFC 9457 Problem Details or stream frames. Never write multi-hundred-line route handlers.
4. **Composable UI & Scoped Controllers (Flutter Mobile & Desktop):**
   - Break large screens, sheets, and cards into small dumb `StatelessWidget` components (`const` constructors, data in / callbacks out).
   - Split fat GetX controllers into focused capability/tab coordinators (e.g., device lifecycle, chat/voice, host actions, knowledge) injected via bindings, never importing `data/` directly from presentation.
5. **Facade for Safe Incremental Refactoring:**
   - When splitting an existing God class, keep the original class as a thin **Facade** delegating to the extracted collaborators so existing call sites and tests stay 100% green without big-bang rewrites.

---

## 5. Monotonic Ratchet Policy (Khóa Trần Giảm Dần)

Legacy oversized files/classes/functions and pre-existing mobile layer leaks are frozen in each repository's `code_budget_baseline.json`:

1. **Zero new violations:** Any new file, class, function, complexity spike, or architecture-boundary import violating §2–§3 **fails tests/CI immediately**.
2. **Strict no-growth on legacy debt:** Any existing entry in `code_budget_baseline.json` that grows by **even +1 LOC or +1 complexity** fails tests/CI immediately. New features MUST live in clean sibling modules rather than growing a God class.
3. **Shrink-only updates:** After refactoring reduces a legacy item's LOC/complexity (or removes a layer violation), update the baseline downward in the same PR/commit. Once an item drops within budget, **delete its entry** from the baseline permanently.
4. **Exceptions require an ADR:** Increasing a baseline entry or adding a permanent exemption requires explicit owner approval documented with rationale.

---

## 6. Behavior-Preserving Refactoring Protocol

Follow Martin Fowler's disciplined refactor loop whenever dismantling a God class:

1. **Verify green baseline first:** Run the target repo's full test suite before touching code; confirm clean `git status`.
2. **Zero behavior drift:** Structural refactor PRs/commits MUST NOT add features, change wire contracts, alter DB schemas, or weaken security invariants (`H1–H8`).
3. **Extract one cohesive slice at a time:** Move one self-contained responsibility (with its private helpers) into a new focused module, delegate from the existing Facade, and add targeted unit tests for the extracted unit.
4. **Re-run full verification + shrink baseline:** Confirm analyzer/lint/typecheck/full tests pass with 0 regressions, then shrink `code_budget_baseline.json` in the same change.
5. **Respect H9 scope:** Never mix drive-by reformats of unrelated files into a refactor diff.

---

## 7. Anti-Gaming Rules (Strictly Forbidden)

Coding agents and engineers MUST NEVER bypass budgets by:
- Compressing multi-line code into unreadable single lines, stripping blank lines/docstrings, or bypassing formatters (`ruff format`, `dart format`).
- Adding `# noqa: C901`, `// ignore:`, or baseline entries for newly written code.
- Splitting one cohesive function into artificial `step1()`, `step2()`, `step3()` fragments that share 8 mutable arguments (fix the abstraction instead).
- Moving production logic into `tests/`, `scripts/`, or exempt catalog files to evade checks.

---

## 8. Pre-Report Clean Code Checklist

Run alongside the [Honest-Code Review Checklist](XUNA_HONEST_CODE_RULES.md#review-checklist-run-before-reporting):

- [ ] Every new/refactored file ≤ 450 LOC (UI widget ≤ 250 LOC), class ≤ 350 LOC, function ≤ 75 LOC, complexity ≤ 12.
- [ ] Code-budget & architecture-boundary tests pass (`pytest` / `flutter test` / `dart test` / `scripts/check_code_health.py`).
- [ ] Zero growth on any legacy baseline entry; any reduced legacy item has its baseline shrunk in the same change.
- [ ] No new layer boundary violations (`domain`/`application`/`data`/`presentation`/`xuna_xtp`/`xuna_core`).
- [ ] Structural refactors are isolated from feature changes and preserve 100% of existing test assertions (`H7`, `H9`).
