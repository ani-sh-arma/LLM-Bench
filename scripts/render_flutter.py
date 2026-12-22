#!/usr/bin/env python3
"""Render Flutter UI benchmark entries via golden tests and analyze diagnostics."""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

MAX_RUNTIME_ERRORS = 50

SCREENSHOT_PATHS = {
    "phone": "screens/phone.png",
    "tablet": "screens/tablet.png",
}

ANALYZE_ERROR_RE = re.compile(r"^\s*error\s*[•\-\u2013\u2014]", re.IGNORECASE | re.MULTILINE)
ANALYZE_WARNING_RE = re.compile(r"^\s*warning\s*[•\-\u2013\u2014]", re.IGNORECASE | re.MULTILINE)
ANALYZE_INFO_RE = re.compile(r"^\s*info\s*[•\-\u2013\u2014]", re.IGNORECASE | re.MULTILINE)
ANSI_ESCAPE_RE = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")
BENCH_ERROR_PREFIX = "BENCH_FLUTTER_ERROR:"
RENDERFLEX_OVERFLOW_RE = re.compile(r"RenderFlex overflowed", re.IGNORECASE)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Analyze and render Flutter benchmark runs under runs/<model>/<prompt>/."
    )
    parser.add_argument(
        "--model",
        help="Render only this model slug under runs/<slug>",
    )
    parser.add_argument(
        "--prompt",
        help="Render only these prompt IDs (comma-separated)",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Re-render even if flutter-report.json has ok: true and both PNGs exist",
    )
    parser.add_argument(
        "--skip-analyze",
        action="store_true",
        help="Skip running `flutter analyze --no-pub lib/main.dart`",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=120,
        help="Timeout in seconds for flutter commands (default: 120)",
    )
    return parser.parse_args()


def is_cached_run(run_dir: Path) -> bool:
    report_path = run_dir / "flutter-report.json"
    if not report_path.is_file():
        return False
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return False
    if report.get("ok") is not True:
        return False
    return all((run_dir / rel).is_file() for rel in SCREENSHOT_PATHS.values())


def discover_runs(
    runs_root: Path, model_filter: str | None, prompt_filter: str | None
) -> list[tuple[str, str, Path, Path]]:
    if not runs_root.is_dir():
        return []

    prompt_set: set[str] | None = None
    if prompt_filter:
        prompt_set = {p.strip() for p in prompt_filter.split(",") if p.strip()}

    discovered: list[tuple[str, str, Path, Path]] = []
    for model_dir in sorted(p for p in runs_root.iterdir() if p.is_dir()):
        model = model_dir.name
        if model_filter and model != model_filter:
            continue
        for prompt_dir in sorted(p for p in model_dir.iterdir() if p.is_dir()):
            prompt = prompt_dir.name
            if prompt_set is not None and prompt not in prompt_set:
                continue
            main_dart = prompt_dir / "main.dart"
            if main_dart.is_file():
                discovered.append((model, prompt, prompt_dir, main_dart))
    return discovered


def ensure_flutter_runner(root_dir: Path) -> Path:
    if shutil.which("flutter") is None:
        print(
            "Error: 'flutter' was not found on PATH. Install Flutter and run scripts/setup_flutter.sh.",
            file=sys.stderr,
        )
        sys.exit(1)

    runner_dir = root_dir / "flutter_runner"
    pubspec = runner_dir / "pubspec.yaml"
    template_test = root_dir / "templates" / "bench_golden_test.dart"
    runner_test = runner_dir / "test" / "bench_golden_test.dart"
    setup_script = root_dir / "scripts" / "setup_flutter.sh"

    if not template_test.is_file():
        print(
            f"Error: missing golden test template at {template_test}",
            file=sys.stderr,
        )
        sys.exit(1)

    if not pubspec.is_file() or not runner_test.is_file():
        if not setup_script.is_file():
            print(
                "Error: flutter_runner/ is not initialized and scripts/setup_flutter.sh is missing.",
                file=sys.stderr,
            )
            sys.exit(1)
        print("flutter_runner/ is not initialized; running scripts/setup_flutter.sh...")
        proc = subprocess.run(["bash", str(setup_script)], cwd=str(root_dir))
        if proc.returncode != 0 or not pubspec.is_file():
            print(
                "Error: scripts/setup_flutter.sh failed. Fix the Flutter setup and retry.",
                file=sys.stderr,
            )
            sys.exit(1)

    runner_test.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(template_test, runner_test)
    widget_test = runner_dir / "test" / "widget_test.dart"
    if widget_test.exists():
        widget_test.unlink()

    return runner_dir


def run_cmd(cmd: list[str], cwd: Path, timeout: int) -> tuple[int, str, bool]:
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
        )
        return proc.returncode, proc.stdout or "", False
    except subprocess.TimeoutExpired as exc:
        partial = ""
        if exc.stdout:
            partial = (
                exc.stdout.decode("utf-8", errors="replace")
                if isinstance(exc.stdout, bytes)
                else str(exc.stdout)
            )
        return -1, f"{partial}\n[TIMEOUT after {timeout}s: {' '.join(cmd)}]\n", True


def parse_runtime_and_overflow_errors(test_output: str) -> tuple[list[str], int]:
    raw_bench_errors: list[str] = []
    for line in test_output.splitlines():
        idx = line.find(BENCH_ERROR_PREFIX)
        if idx != -1:
            msg = line[idx + len(BENCH_ERROR_PREFIX) :].strip()
            if msg:
                raw_bench_errors.append(msg)

    overflow_errors = sum(1 for msg in raw_bench_errors if "overflowed" in msg.lower())
    if overflow_errors == 0:
        overflow_errors = len(RENDERFLEX_OVERFLOW_RE.findall(test_output))

    deduped: list[str] = []
    seen: set[str] = set()
    for msg in raw_bench_errors:
        if msg not in seen:
            seen.add(msg)
            deduped.append(msg)
            if len(deduped) >= MAX_RUNTIME_ERRORS:
                break

    return deduped, overflow_errors


def main() -> int:
    args = parse_args()
    if args.timeout <= 0:
        print(f"Error: --timeout must be positive (got {args.timeout}).", file=sys.stderr)
        return 1

    root_dir = Path(__file__).resolve().parent.parent
    runs_root = root_dir / "runs"
    runs = discover_runs(runs_root, args.model, args.prompt)
    if not runs:
        print("No matching Flutter runs (with main.dart) found under runs/.")
        return 0

    runner_dir = ensure_flutter_runner(root_dir)
    runner_main = runner_dir / "lib" / "main.dart"
    goldens_dir = runner_dir / "test" / "goldens"
    goldens_dir.mkdir(parents=True, exist_ok=True)

    original_main_bytes: bytes | None = (
        runner_main.read_bytes() if runner_main.is_file() else None
    )

    passed = 0
    failed = 0
    skipped = 0

    try:
        total = len(runs)
        for idx, (model, prompt, run_dir, main_dart) in enumerate(runs, start=1):
            label = f"[{idx}/{total}] {model}/{prompt}"

            if not args.overwrite and is_cached_run(run_dir):
                skipped += 1
                print(f"{label} -> SKIP (already rendered)")
                continue

            start = time.monotonic()
            runner_main.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(main_dart, runner_main)

            for stale_png in goldens_dir.glob("*.png"):
                stale_png.unlink()

            log_sections: list[str] = []
            analyze_ok = True
            analyze_errors = 0
            analyze_warnings = 0
            analyze_infos = 0
            analyze_timed_out = False

            if not args.skip_analyze:
                rc, out, timed_out = run_cmd(
                    ["flutter", "analyze", "--no-pub", "lib/main.dart"],
                    cwd=runner_dir,
                    timeout=args.timeout,
                )
                analyze_timed_out = timed_out
                clean_out = ANSI_ESCAPE_RE.sub("", out)
                analyze_errors = len(ANALYZE_ERROR_RE.findall(clean_out))
                analyze_warnings = len(ANALYZE_WARNING_RE.findall(clean_out))
                analyze_infos = len(ANALYZE_INFO_RE.findall(clean_out))
                analyze_ok = (not timed_out) and (rc == 0) and (analyze_errors == 0)
                log_sections.append("=== flutter analyze --no-pub lib/main.dart ===\n" + out)
            else:
                log_sections.append("=== flutter analyze skipped (--skip-analyze) ===\n")

            test_rc, test_out, test_timed_out = run_cmd(
                ["flutter", "test", "--no-pub", "--update-goldens", "test/bench_golden_test.dart"],
                cwd=runner_dir,
                timeout=args.timeout,
            )
            test_ok = (not test_timed_out) and (test_rc == 0)
            log_sections.append("=== flutter test --no-pub --update-goldens test/bench_golden_test.dart ===\n" + test_out)

            runtime_errors, overflow_errors = parse_runtime_and_overflow_errors(test_out)

            screens_dir = run_dir / "screens"
            screens_dir.mkdir(parents=True, exist_ok=True)

            phone_src = goldens_dir / "phone.png"
            tablet_src = goldens_dir / "tablet.png"
            phone_dst = run_dir / SCREENSHOT_PATHS["phone"]
            tablet_dst = run_dir / SCREENSHOT_PATHS["tablet"]

            for stale_dst in (phone_dst, tablet_dst):
                if stale_dst.exists():
                    stale_dst.unlink()

            has_phone = phone_src.is_file()
            has_tablet = tablet_src.is_file()
            if has_phone:
                shutil.copyfile(phone_src, phone_dst)
            if has_tablet:
                shutil.copyfile(tablet_src, tablet_dst)

            ok = test_ok and has_phone and has_tablet

            error_msg: str | None = None
            if not ok:
                if test_timed_out:
                    error_msg = f"flutter test timed out after {args.timeout}s"
                elif analyze_timed_out:
                    error_msg = f"flutter analyze timed out after {args.timeout}s"
                elif not test_ok:
                    error_msg = f"flutter test exited with code {test_rc}"
                else:
                    missing = [
                        name
                        for name, present in (("phone.png", has_phone), ("tablet.png", has_tablet))
                        if not present
                    ]
                    error_msg = f"missing golden screenshot(s): {', '.join(missing)}"

            render_ms = int((time.monotonic() - start) * 1000)

            (run_dir / "build.log").write_text("\n".join(log_sections), encoding="utf-8")

            report = {
                "ok": ok,
                "analyze_ok": analyze_ok,
                "test_ok": test_ok,
                "analyze_errors": analyze_errors,
                "analyze_warnings": analyze_warnings,
                "analyze_infos": analyze_infos,
                "overflow_errors": overflow_errors,
                "runtime_errors": runtime_errors,
                "render_ms": render_ms,
                "screenshots": dict(SCREENSHOT_PATHS),
                "error": error_msg,
            }
            (run_dir / "flutter-report.json").write_text(
                json.dumps(report, indent=2) + "\n",
                encoding="utf-8",
            )

            elapsed_sec = render_ms / 1000.0
            if ok:
                passed += 1
                print(
                    f"{label} -> PASS ({elapsed_sec:.1f}s, "
                    f"{analyze_errors} analyze errors, {overflow_errors} overflow)"
                )
            else:
                failed += 1
                print(f"{label} -> FAIL ({elapsed_sec:.1f}s, {error_msg})")
    finally:
        if original_main_bytes is not None:
            runner_main.write_bytes(original_main_bytes)

    print(f"Done: {passed} passed, {failed} failed, {skipped} skipped ({len(runs)} total).")
    return 1 if failed > 0 else 0


if __name__ == "__main__":
    sys.exit(main())
