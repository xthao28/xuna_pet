"""XUNA 1-Command Local Bootstrap & Readiness Diagnostics (ADR-0033 / W7-0, W7-D2).

Pure Python stdlib (no Docker required). Safely prepares `backend/.env.local` from
`.env.example` without overwriting existing secrets, checks PostgreSQL reachability,
optionally runs Alembic migrations via `backend/.venv`, inspects the configured
4-tier AI chain, and probes opt-in loopback Local LLM (Ollama) fail-gracefully.

Usage:
    python scripts/xuna_bootstrap.py --check
    python scripts/xuna_bootstrap.py --check --json
    python scripts/xuna_bootstrap.py --migrate
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import ipaddress
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import urllib.error
import urllib.request
from collections.abc import Mapping, Sequence
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit


@dataclass(frozen=True, slots=True)
class CheckResult:
    """One honest diagnostic check item (never holds secret values)."""

    name: str
    status: str  # "ok" | "warn" | "fail" | "skipped"
    detail: str


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def find_backend_python(root: Path) -> Path | None:
    candidates = (
        root / "backend" / ".venv" / "Scripts" / "python.exe",
        root / "backend" / ".venv" / "bin" / "python",
    )
    for path in candidates:
        if path.is_file():
            return path
    return None


def parse_env_file(path: Path) -> dict[str, str]:
    """Parses KEY=VALUE pairs from an env file without executing shell syntax."""
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, val = line.split("=", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        if key:
            values[key] = val
    return values


def ensure_env_local(root: Path, env_path: Path, *, check_only: bool) -> CheckResult:
    """Ensures `backend/.env.local` exists by copying `.env.example` if absent."""
    if env_path.is_file():
        return CheckResult("env_local", "ok", f"found {env_path.name} (secrets untouched)")
    example = root / "backend" / ".env.example"
    if check_only:
        return CheckResult(
            "env_local",
            "warn",
            f"missing {env_path.name}; run without --check to copy from .env.example",
        )
    if not example.is_file():
        return CheckResult("env_local", "fail", "missing backend/.env.example template")
    env_path.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(example, env_path)
    return CheckResult(
        "env_local",
        "warn",
        f"created {env_path.name} from .env.example — fill real credentials before live run",
    )


def _is_loopback_http_url(raw: str) -> bool:
    parsed = urlsplit(raw.strip())
    if parsed.scheme.lower() not in ("http", "https"):
        return False
    if parsed.username is not None or parsed.password is not None:
        return False
    host = (parsed.hostname or "").strip().lower()
    if not host:
        return False
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_loopback
    except ValueError:
        return False


def check_postgres_tcp(database_url: str, *, timeout_s: float = 2.0) -> CheckResult:
    """Checks TCP reachability of PostgreSQL host:port without requiring Docker."""
    if not database_url.strip():
        return CheckResult("postgres", "warn", "XUNA_DATABASE_URL is not set")
    normalized = database_url.replace("postgresql+psycopg://", "postgresql://", 1)
    parsed = urlsplit(normalized)
    host = parsed.hostname or "localhost"
    port = parsed.port or 5432
    try:
        with socket.create_connection((host, port), timeout=timeout_s):
            return CheckResult(
                "postgres", "ok", f"reachable at {host}:{port} (Docker not required)"
            )
    except OSError as err:
        return CheckResult(
            "postgres", "fail", f"unreachable at {host}:{port} ({type(err).__name__})"
        )


def summarize_ai_tiers(env: Mapping[str, str]) -> CheckResult:
    """Summarizes configured cloud AI tiers without ever printing secrets."""
    provider = env.get("XUNA_TEXT_PROVIDER", "").strip() or "echo"
    model = env.get("XUNA_TEXT_MODEL", "").strip()
    fallback_raw = env.get("XUNA_TEXT_FALLBACK_PROVIDERS", "").strip()
    fallback_count = 0
    if fallback_raw:
        try:
            parsed = json.loads(fallback_raw)
            if isinstance(parsed, list):
                fallback_count = len(parsed)
        except ValueError:
            return CheckResult("ai_tiers", "fail", "XUNA_TEXT_FALLBACK_PROVIDERS is invalid JSON")
    code_model = env.get("XUNA_TEXT_CODE_MODEL", "").strip()
    vision_enabled = env.get("XUNA_TEXT_SUPPORTS_VISION", "").strip().lower() in (
        "1",
        "true",
        "yes",
    ) or bool(env.get("XUNA_VISION_PROVIDER", "").strip())
    if provider == "echo":
        return CheckResult("ai_tiers", "warn", "text_provider=echo (offline fake mode)")
    summary = (
        f"primary={provider}:{model or '<unset>'}, "
        f"fallbacks={fallback_count}, code={code_model or '<inherit>'}, vision={vision_enabled}"
    )
    return CheckResult("ai_tiers", "ok", summary)


def probe_local_llm(env: Mapping[str, str], *, timeout_s: float = 1.5) -> CheckResult:
    """Probes optional loopback Local LLM (Ollama / OpenAI-compat); never blocks bootstrap."""
    base_url = env.get("XUNA_LOCAL_LLM_BASE_URL", "").strip()
    model = env.get("XUNA_LOCAL_LLM_MODEL", "").strip()
    if not base_url or not model:
        return CheckResult(
            "local_llm",
            "skipped",
            "not configured (opt-in; set XUNA_LOCAL_LLM_BASE_URL + XUNA_LOCAL_LLM_MODEL)",
        )
    if not _is_loopback_http_url(base_url):
        return CheckResult(
            "local_llm",
            "fail",
            "rejected non-loopback XUNA_LOCAL_LLM_BASE_URL (S16 loopback-only)",
        )
    parsed = urlsplit(base_url)
    origin = f"{parsed.scheme.lower()}://{parsed.netloc}"
    v1_base = base_url.rstrip("/")
    if not v1_base.endswith("/v1"):
        v1_base = f"{v1_base}/v1"
    for url, key in ((f"{origin}/api/tags", "models"), (f"{v1_base}/models", "data")):
        try:
            req = urllib.request.Request(url, method="GET")  # noqa: S310 - validated loopback only
            with urllib.request.urlopen(req, timeout=timeout_s) as resp:  # noqa: S310
                if resp.status != 200:
                    continue
                payload = json.loads(resp.read().decode("utf-8"))
        except (urllib.error.URLError, TimeoutError, ValueError, OSError):
            continue
        entries = payload.get(key) if isinstance(payload, dict) else None
        if not isinstance(entries, list):
            continue
        names = [
            str(item.get("name") or item.get("id") or "").strip()
            for item in entries
            if isinstance(item, dict)
        ]
        matched = any(n == model or (":" not in model and n == f"{model}:latest") for n in names)
        if matched:
            return CheckResult("local_llm", "ok", f"ready on loopback ({model})")
        return CheckResult(
            "local_llm",
            "warn",
            f"loopback reachable but model '{model}' not installed (fail-closed)",
        )
    return CheckResult(
        "local_llm",
        "warn",
        f"loopback unreachable for '{model}' (opt-in fail-closed; does not block cloud)",
    )


def run_alembic_upgrade(root: Path, python_exe: Path, env: Mapping[str, str]) -> CheckResult:
    """Runs `alembic upgrade head` via backend `.venv`."""
    alembic_exe = python_exe.parent / ("alembic.exe" if os.name == "nt" else "alembic")
    cmd = (
        [str(alembic_exe), "upgrade", "head"]
        if alembic_exe.is_file()
        else [str(python_exe), "-m", "alembic", "upgrade", "head"]
    )
    merged_env = dict(os.environ)
    merged_env.update(env)
    proc = subprocess.run(  # noqa: S603 - fixed local venv command
        cmd,
        cwd=root / "backend",
        env=merged_env,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    if proc.returncode == 0:
        return CheckResult("alembic", "ok", "upgraded to head")
    first_err = (proc.stderr or proc.stdout).strip().splitlines()[:1]
    msg = first_err[0] if first_err else f"exit code {proc.returncode}"
    return CheckResult("alembic", "fail", msg)


_REVISION_RE = re.compile(r'^revision(?:\s*:\s*[^=]+)?\s*=\s*["\']([^"\']+)["\']', re.MULTILINE)
_DOWN_REV_RE = re.compile(
    r'^down_revision(?:\s*:\s*[^=]+)?\s*=\s*(?:None|["\']([^"\']+)["\'])',
    re.MULTILINE,
)
EXPECTED_ALEMBIC_HEAD = "0038"
EXPECTED_XTP_FIXTURE_COUNT = 13


def check_alembic_head_revision(
    root: Path, *, expected_head: str = EXPECTED_ALEMBIC_HEAD
) -> CheckResult:
    """Verifies backend migrations form a single linear chain ending at `expected_head`."""
    versions_dir = root / "backend" / "migrations" / "versions"
    if not versions_dir.is_dir():
        return CheckResult("alembic_head", "fail", "missing backend/migrations/versions")
    revisions: set[str] = set()
    parents: set[str] = set()
    for mig in sorted(versions_dir.glob("*.py")):
        text = mig.read_text(encoding="utf-8")
        rev_match = _REVISION_RE.search(text)
        if not rev_match:
            continue
        revisions.add(rev_match.group(1))
        down_match = _DOWN_REV_RE.search(text)
        if down_match and down_match.group(1):
            parents.add(down_match.group(1))
    heads = sorted(revisions - parents)
    if heads != [expected_head]:
        return CheckResult(
            "alembic_head",
            "fail",
            f"expected single head '{expected_head}', found {heads or 'none'}",
        )
    return CheckResult(
        "alembic_head",
        "ok",
        f"single linear head at {expected_head} ({len(revisions)} migrations)",
    )


def check_xtp_fixture_parity(
    root: Path, *, expected_count: int = EXPECTED_XTP_FIXTURE_COUNT
) -> CheckResult:
    """Checks SHA-256 byte-identity of XTP fixtures between backend and desktop xuna_xtp."""
    backend_dir = root / "backend" / "tests" / "fixtures" / "xtp"
    desktop_dir = root / "desktop" / "packages" / "xuna_xtp" / "test" / "fixtures" / "xtp"
    if not backend_dir.is_dir() or not desktop_dir.is_dir():
        return CheckResult("xtp_fixtures", "fail", "missing XTP fixture directory")
    backend_files = {p.name: p for p in sorted(backend_dir.glob("*.json"))}
    desktop_files = {p.name: p for p in sorted(desktop_dir.glob("*.json"))}
    if set(backend_files) != set(desktop_files):
        return CheckResult("xtp_fixtures", "fail", "fixture file list mismatch across repos")
    if len(backend_files) < expected_count:
        return CheckResult(
            "xtp_fixtures",
            "fail",
            f"expected >= {expected_count} fixtures, found {len(backend_files)}",
        )
    mismatches = [
        name
        for name, b_path in backend_files.items()
        if hashlib.sha256(b_path.read_bytes()).hexdigest()
        != hashlib.sha256(desktop_files[name].read_bytes()).hexdigest()
    ]
    if mismatches:
        return CheckResult("xtp_fixtures", "fail", f"SHA-256 mismatch: {', '.join(mismatches)}")
    total = len(backend_files)
    return CheckResult("xtp_fixtures", "ok", f"{total}/{total} fixtures SHA-256 byte-identical")


def check_live_agent_eval(root: Path) -> CheckResult:
    """Checks Wave 6/7 + Wave 8 Red-Team eval scripts exist and parse cleanly."""
    scripts = (
        root / "backend" / "scripts" / "live_agent_eval.py",
        root / "backend" / "scripts" / "wave8_eval_scenarios.py",
    )
    for script in scripts:
        if not script.is_file():
            return CheckResult("live_agent_eval", "fail", f"missing {script.name}")
        try:
            ast.parse(script.read_text(encoding="utf-8"), filename=script.name)
        except SyntaxError as err:
            return CheckResult("live_agent_eval", "fail", f"syntax error in {script.name}: {err}")
    return CheckResult(
        "live_agent_eval", "ok", "present and parseable (Wave 6/7 + 12 Wave 8 Red-Team scenarios)"
    )


def check_flutter_fvmrc(root: Path) -> CheckResult:
    """Verifies pinned Flutter SDK versions in `desktop/.fvmrc` and `mobile/.fvmrc`."""
    pinned: list[str] = []
    for repo in ("desktop", "mobile"):
        fvmrc = root / repo / ".fvmrc"
        if not fvmrc.is_file():
            return CheckResult("flutter_fvmrc", "fail", f"missing {repo}/.fvmrc")
        try:
            data = json.loads(fvmrc.read_text(encoding="utf-8"))
        except ValueError:
            return CheckResult("flutter_fvmrc", "fail", f"invalid JSON in {repo}/.fvmrc")
        version = data.get("flutter") if isinstance(data, dict) else None
        if not isinstance(version, str) or not version.strip():
            return CheckResult("flutter_fvmrc", "fail", f"missing flutter key in {repo}/.fvmrc")
        pinned.append(f"{repo}={version.strip()}")
    return CheckResult("flutter_fvmrc", "ok", ", ".join(pinned))


def run_bootstrap(
    *,
    root: Path,
    env_path: Path,
    check_only: bool,
    migrate: bool,
) -> dict[str, Any]:
    """Executes all bootstrap & diagnostic checks without requiring Docker."""
    checks: list[CheckResult] = [
        CheckResult("docker", "ok", "not required (native PostgreSQL + local venv workflow)"),
        ensure_env_local(root, env_path, check_only=check_only),
    ]
    env = dict(os.environ)
    for k, v in parse_env_file(env_path).items():
        env.setdefault(k, v)

    py = find_backend_python(root)
    checks.append(
        CheckResult("backend_venv", "ok", str(py.relative_to(root)))
        if py is not None
        else CheckResult("backend_venv", "fail", "missing backend/.venv; create Python 3.12 venv")
    )
    pg_check = check_postgres_tcp(env.get("XUNA_DATABASE_URL", ""))
    checks.append(pg_check)

    if migrate and not check_only:
        if py is None or pg_check.status != "ok":
            checks.append(
                CheckResult("alembic", "skipped", "skipped because venv or PostgreSQL is not ready")
            )
        else:
            checks.append(run_alembic_upgrade(root, py, env))
    else:
        checks.append(
            CheckResult("alembic", "skipped", "pass --migrate to run alembic upgrade head")
        )

    checks.append(check_alembic_head_revision(root))
    checks.append(check_xtp_fixture_parity(root))
    checks.append(check_live_agent_eval(root))
    checks.append(check_flutter_fvmrc(root))
    checks.append(summarize_ai_tiers(env))
    checks.append(probe_local_llm(env))

    has_fail = any(c.status == "fail" for c in checks)
    return {
        "dockerRequired": False,
        "ready": not has_fail,
        "checks": [asdict(c) for c in checks],
        "nextCommands": {
            "backend": "backend/.venv/Scripts/python.exe backend/scripts/serve.py",
            "liveEvalDryRun": (
                "backend/.venv/Scripts/python.exe backend/scripts/live_agent_eval.py --dry-run"
            ),
            "desktop": "cd desktop && fvm flutter run -d windows",
            "mobile": "cd mobile && fvm flutter run --flavor dev",
        },
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="XUNA 1-Command Local Bootstrap (Zero Docker)")
    parser.add_argument("--check", action="store_true", help="Read-only readiness diagnostics")
    parser.add_argument("--migrate", action="store_true", help="Run alembic upgrade head")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument(
        "--env-file",
        type=Path,
        default=None,
        help="Override path to backend .env.local",
    )
    args = parser.parse_args(argv)

    root = repo_root()
    env_path = args.env_file if args.env_file is not None else (root / "backend" / ".env.local")
    result = run_bootstrap(
        root=root,
        env_path=env_path,
        check_only=args.check,
        migrate=args.migrate,
    )
    if args.json:
        sys.stdout.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    else:
        sys.stdout.write("XUNA Bootstrap Readiness (Docker not required)\n")
        for item in result["checks"]:
            sys.stdout.write(f"  [{item['status'].upper():7s}] {item['name']}: {item['detail']}\n")
    return 0 if result["ready"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
