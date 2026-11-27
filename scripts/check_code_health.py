"""Unified XUNA code-health dashboard and cross-repo ratchet validator.

Reads every submodule's canonical `code_budget_baseline.json` (single source of
truth per repo) to:
1. Verify all baselines exist and preserve the approved Balanced-Tier budgets
   (docs/architecture/XUNA_CODE_STANDARDS.md).
2. Run live Python-based guards (`backend/`, `firmware/` + self-test) when
   invoked with `--check`.
3. Print a concise cross-repo technical-debt burn-down summary.
"""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
APPROVED_BUDGETS: dict[str, int] = {
    "fileMaxLoc": 450,
    "uiFileMaxLoc": 250,
    "classMaxLoc": 350,
    "functionMaxLoc": 75,
    "functionMaxComplexity": 12,
}
REPO_BASELINES: tuple[tuple[str, Path], ...] = (
    ("backend", ROOT / "backend" / "tests" / "code_budget_baseline.json"),
    (
        "xuna_xtp",
        ROOT
        / "desktop"
        / "packages"
        / "xuna_xtp"
        / "test"
        / "code_budget_baseline.json",
    ),
    ("desktop", ROOT / "desktop" / "test" / "code_budget_baseline.json"),
    ("mobile", ROOT / "mobile" / "test" / "code_budget_baseline.json"),
    ("firmware", ROOT / "firmware" / "tools" / "code_budget_baseline.json"),
)


def _validate_baseline_schema(
    name: str, path: Path
) -> tuple[dict[str, Any] | None, list[str]]:
    if not path.exists():
        return None, [f"[{name}] missing baseline: {path.relative_to(ROOT).as_posix()}"]
    data = dict(json.loads(path.read_text(encoding="utf-8")))
    errors: list[str] = []
    if data.get("schemaVersion") != 1:
        errors.append(
            f"[{name}] unsupported schemaVersion: {data.get('schemaVersion')}"
        )
    budgets = data.get("budgets")
    if not isinstance(budgets, dict):
        errors.append(f"[{name}] missing budgets object")
    else:
        for key, approved in APPROVED_BUDGETS.items():
            actual = budgets.get(key)
            if not isinstance(actual, int) or actual > approved:
                errors.append(
                    f"[{name}] budget {key}={actual} exceeds approved cap {approved}"
                )
    return data, errors


def _run_python_guard(script: Path, *extra_args: str) -> str | None:
    cmd = [sys.executable, str(script), *extra_args]
    proc = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout).strip()
        return f"{script.relative_to(ROOT).as_posix()} {' '.join(extra_args)} failed:\n{detail}"
    return None


def _print_dashboard(loaded: list[tuple[str, dict[str, Any]]], *, top_n: int) -> None:
    header = f"{'Repo':<10} {'Files':>6} {'Classes':>8} {'Funcs':>7} {'CC>12':>7} {'Layers':>7}"
    sys.stdout.write(header + "\n" + "-" * len(header) + "\n")
    totals = [0, 0, 0, 0, 0]
    for name, data in loaded:
        counts = [
            len(data.get("files", {})),
            len(data.get("classes", {})),
            len(data.get("functions", {})),
            len(data.get("complexity", {})),
            len(data.get("layerViolations", [])),
        ]
        for idx, value in enumerate(counts):
            totals[idx] += value
        sys.stdout.write(
            f"{name:<10} {counts[0]:>6} {counts[1]:>8} {counts[2]:>7} {counts[3]:>7} {counts[4]:>7}\n"
        )
    sys.stdout.write("-" * len(header) + "\n")
    sys.stdout.write(
        f"{'TOTAL':<10} {totals[0]:>6} {totals[1]:>8} {totals[2]:>7} {totals[3]:>7} {totals[4]:>7}\n"
    )
    if top_n <= 0:
        return
    sys.stdout.write(f"\nTop {top_n} oversized files per repo:\n")
    for name, data in loaded:
        files_map: dict[str, int] = dict(data.get("files", {}))
        if not files_map:
            continue
        ranked = sorted(files_map.items(), key=lambda kv: kv[1], reverse=True)[:top_n]
        sys.stdout.write(f"  {name}:\n")
        for rel, loc in ranked:
            sys.stdout.write(f"    {loc:>5} LOC  {rel}\n")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="XUNA cross-repo code health & ratchet check."
    )
    parser.add_argument(
        "--check", action="store_true", help="Run live checks & validate caps."
    )
    parser.add_argument(
        "--top", type=int, default=3, help="Show top N oversized files per repo."
    )
    args = parser.parse_args(argv)

    loaded: list[tuple[str, dict[str, Any]]] = []
    errors: list[str] = []
    for name, path in REPO_BASELINES:
        data, schema_errors = _validate_baseline_schema(name, path)
        errors.extend(schema_errors)
        if data is not None:
            loaded.append((name, data))

    if args.check:
        for script, extra in (
            (ROOT / "backend" / "scripts" / "check_code_budget.py", ()),
            (ROOT / "firmware" / "tools" / "check_code_budget.py", ("--self-test",)),
            (ROOT / "firmware" / "tools" / "check_code_budget.py", ()),
        ):
            failure = _run_python_guard(script, *extra)
            if failure:
                errors.append(failure)

    _print_dashboard(loaded, top_n=args.top)
    if errors:
        sys.stderr.write("\nCODE-STANDARDS CHECK FAILED:\n")
        for err in errors:
            sys.stderr.write(f"- {err}\n")
        return 1
    if args.check:
        sys.stdout.write("\ncode-standards cross-repo check: PASS\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
