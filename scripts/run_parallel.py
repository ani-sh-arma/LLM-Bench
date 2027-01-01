#!/usr/bin/env python3
"""Run all (or selected) models from config/models.json concurrently with live simultaneous logs.

Phase 1 (Generation): Runs one `run_api.py` worker per model in parallel, streaming
color-coded `[model-slug]` lines live to stdout AND saving clean per-model logs under
`logs/<timestamp>/<model-slug>.log`.
Phase 2 (Rendering): Runs Web (Playwright) and Flutter (golden + probes) renderers in
parallel with each other while keeping `flutter_runner/` single-writer safe.
Phase 3 (Report): Builds the unified 0-100 summary and blind review bundle.
"""

from __future__ import annotations

import argparse
import os
import queue
import signal
import shutil
import subprocess
import sys
import threading
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from common import (
    MODELS_CONFIG_PATH,
    ROOT_DIR,
    SCRIPTS_DIR,
    get_model_runner,
    load_dotenv,
    load_models_config,
)
from run_opencode import resolve_opencode_binary

LOGS_DIR = ROOT_DIR / "logs"

# Distinct readable ANSI colors for simultaneous model log streams.
ANSI_COLORS = [
    "\033[36m",  # cyan
    "\033[33m",  # yellow
    "\033[35m",  # magenta
    "\033[32m",  # green
    "\033[34m",  # blue
    "\033[96m",  # bright cyan
    "\033[93m",  # bright yellow
    "\033[95m",  # bright magenta
]
ANSI_RESET = "\033[0m"
ANSI_BOLD = "\033[1m"
ANSI_RED = "\033[31m"


class LiveLogger:
    """Thread-safe prefixed console logger + per-stream log file writer."""

    def __init__(self, labels: list[str], log_dir: Path | None) -> None:
        self._lock = threading.Lock()
        self._use_color = sys.stdout.isatty() and not os.environ.get("NO_COLOR")
        self._pad = max((len(lbl) for lbl in labels), default=12)
        self._colors = {
            lbl: ANSI_COLORS[idx % len(ANSI_COLORS)] for idx, lbl in enumerate(labels)
        }
        self._log_dir = log_dir
        self._files: dict[str, Any] = {}
        if log_dir is not None:
            log_dir.mkdir(parents=True, exist_ok=True)

    def _get_file(self, label: str) -> Any | None:
        if self._log_dir is None:
            return None
        fh = self._files.get(label)
        if fh is None:
            safe = label.replace(":", "-").replace("/", "_")
            fh = (self._log_dir / f"{safe}.log").open("a", encoding="utf-8", buffering=1)
            self._files[label] = fh
        return fh

    def log(self, label: str, text: str, *, error: bool = False) -> None:
        clean = text.rstrip("\r\n")
        if not clean:
            return
        with self._lock:
            fh = self._get_file(label)
            if fh is not None:
                fh.write(clean + "\n")
            padded = f"{label:<{self._pad}}"
            if self._use_color:
                col = ANSI_RED if error else self._colors.get(label, ANSI_COLORS[0])
                prefix = f"{col}{ANSI_BOLD}[{padded}]{ANSI_RESET}"
            else:
                prefix = f"[{padded}]"
            sys.stdout.write(f"{prefix} {clean}\n")
            sys.stdout.flush()

    def close(self) -> None:
        with self._lock:
            for fh in self._files.values():
                try:
                    fh.close()
                except OSError:
                    pass
            self._files.clear()


def _stream_process(
    label: str,
    cmd: list[str],
    logger: LiveLogger,
    active_procs: set[subprocess.Popen[str]],
    procs_lock: threading.Lock,
    stop_event: threading.Event,
) -> int:
    if stop_event.is_set():
        return 130

    env = dict(os.environ)
    env["PYTHONUNBUFFERED"] = "1"
    proc = subprocess.Popen(
        cmd,
        cwd=str(ROOT_DIR),
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf-8",
        errors="replace",
        bufsize=1,
        env=env,
    )
    with procs_lock:
        active_procs.add(proc)

    try:
        assert proc.stdout is not None
        for line in proc.stdout:
            logger.log(label, line)
        rc = proc.wait()
        return rc
    finally:
        with procs_lock:
            active_procs.discard(proc)


def _select_models(
    all_models: dict[str, dict[str, Any]],
    *,
    requested: list[str] | None,
    runner_filter: str = "all",
    dry_run: bool,
    strict_keys: bool,
) -> tuple[list[str], list[tuple[str, str]]]:
    if requested:
        unknown = [m for m in requested if m not in all_models]
        if unknown:
            avail = ", ".join(sorted(all_models)) or "(none)"
            raise ValueError(f"Unknown model(s): {', '.join(unknown)}. Available: {avail}")
        candidates = requested
    else:
        candidates = list(all_models.keys())

    rf = (runner_filter or "all").lower()
    if rf != "all":
        candidates = [s for s in candidates if get_model_runner(all_models[s]) == rf]

    runnable: list[str] = []
    skipped: list[tuple[str, str]] = []
    for slug in candidates:
        cfg = all_models[slug]
        runner = get_model_runner(cfg)
        env_name = cfg.get("api_key_env")

        if dry_run:
            runnable.append(slug)
            continue

        if runner == "opencode" and not resolve_opencode_binary(cfg):
            skipped.append((slug, "opencode binary not found"))
            continue

        if env_name and not os.environ.get(str(env_name)):
            skipped.append((slug, f"missing {env_name}"))
            continue

        runnable.append(slug)

    if strict_keys and skipped:
        details = ", ".join(f"{s} ({reason})" for s, reason in skipped)
        raise RuntimeError(f"Models not ready (--strict-keys): {details}")

    return runnable, skipped


def run_all_models(
    *,
    config_path: Path | None = None,
    model_slugs: list[str] | None = None,
    runner: str = "all",
    suite: str = "core",
    category: str | None = None,
    skill: str | None = None,
    prompts: str | None = None,
    limit: int | None = None,
    overwrite: bool = False,
    delay: float = 1.5,
    timeout: int = 300,
    retries: int = 2,
    no_stream: bool = False,
    dry_run: bool = False,
    only_generate: bool = False,
    skip_web: bool = False,
    skip_flutter: bool = False,
    skip_analyze: bool = False,
    allow_network: bool = False,
    web_timeout: int | None = None,
    flutter_timeout: int | None = None,
    max_workers: int = 0,
    strict_keys: bool = False,
    notes: str = "",
) -> int:
    load_dotenv()
    all_models = load_models_config(config_path)
    if not all_models:
        print("Error: no models defined in models config.", file=sys.stderr)
        return 2

    runnable, skipped = _select_models(
        all_models,
        requested=model_slugs,
        runner_filter=runner,
        dry_run=dry_run,
        strict_keys=strict_keys,
    )

    if skipped:
        print("Skipping unready models:")
        for slug, reason in skipped:
            print(f"  - {slug} ({reason})")

    if not runnable:
        hint = f" with runner='{runner}'" if runner != "all" else ""
        print(f"Error: 0 runnable models found{hint}. Check config/models.json, .env, or opencode CLI.", file=sys.stderr)
        return 2

    worker_cap = len(runnable) if max_workers <= 0 else min(max_workers, len(runnable))
    ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    log_dir = None if dry_run else (LOGS_DIR / f"run-{ts}")

    stream_labels = list(runnable) + ["render:web", "render:flutter", "report"]
    logger = LiveLogger(stream_labels, log_dir)

    active_procs: set[subprocess.Popen[str]] = set()
    procs_lock = threading.Lock()
    stop_event = threading.Event()

    def _handle_sigint(_signum: int, _frame: Any) -> None:
        if stop_event.is_set():
            return
        stop_event.set()
        print("\nInterrupted! Stopping active model workers...", flush=True)
        with procs_lock:
            for p in list(active_procs):
                try:
                    p.terminate()
                except OSError:
                    pass

    prev_sigint = signal.getsignal(signal.SIGINT)
    signal.signal(signal.SIGINT, _handle_sigint)

    print(
        f"==> Phase 1: Running {len(runnable)} model(s) concurrently "
        f"(max_workers={worker_cap}): {', '.join(runnable)}"
    )
    if log_dir is not None:
        print(f"    Per-model log files: {log_dir}/")

    work_q: queue.Queue[str] = queue.Queue()
    for slug in runnable:
        work_q.put(slug)

    gen_results: dict[str, tuple[int, float]] = {}
    res_lock = threading.Lock()

    def _build_gen_cmd(slug: str) -> list[str]:
        cmd = [sys.executable, str(SCRIPTS_DIR / "run_api.py"), slug]
        if config_path:
            cmd.extend(["--config", str(config_path)])
        if suite:
            cmd.extend(["--suite", suite])
        if category:
            cmd.extend(["--category", category])
        if skill:
            cmd.extend(["--skill", skill])
        if prompts:
            cmd.extend(["--prompts", prompts])
        if limit:
            cmd.extend(["--limit", str(limit)])
        if overwrite:
            cmd.append("--overwrite")
        if delay is not None:
            cmd.extend(["--delay", str(delay)])
        if timeout is not None:
            cmd.extend(["--timeout", str(timeout)])
        if retries is not None:
            cmd.extend(["--retries", str(retries)])
        if no_stream:
            cmd.append("--no-stream")
        if dry_run:
            cmd.append("--dry-run")
        if notes:
            cmd.extend(["--notes", notes])
        return cmd

    def _gen_worker() -> None:
        while not stop_event.is_set():
            try:
                slug = work_q.get_nowait()
            except queue.Empty:
                return
            t0 = time.monotonic()
            r_kind = get_model_runner(all_models[slug])
            logger.log(slug, f"Starting generation [{r_kind}] ({all_models[slug].get('model')})...")
            rc = _stream_process(slug, _build_gen_cmd(slug), logger, active_procs, procs_lock, stop_event)
            elapsed = time.monotonic() - t0
            logger.log(slug, f"Finished generation (exit={rc}, {elapsed:.1f}s)", error=(rc != 0))
            with res_lock:
                gen_results[slug] = (rc, elapsed)
            work_q.task_done()

    try:
        threads = [threading.Thread(target=_gen_worker, daemon=True) for _ in range(worker_cap)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        print("\n==> Phase 1 Summary (API Generation):")
        for slug in runnable:
            rc, elapsed = gen_results.get(slug, (-1, 0.0))
            status = "OK" if rc == 0 else ("INTERRUPTED" if stop_event.is_set() else f"EXIT {rc}")
            print(f"  - {slug:<26} {status:<12} ({elapsed:.1f}s)")

        if stop_event.is_set():
            return 130
        if dry_run or only_generate:
            return 0 if all(rc == 0 for rc, _ in gen_results.values()) else 1

        # Phase 2: Run Web renderer and Flutter renderer in parallel with each other
        # (1 Playwright pipeline + 1 Flutter pipeline = disjoint resources, no flutter_runner collision)
        render_rcs: dict[str, int] = {}
        render_threads: list[threading.Thread] = []

        if not skip_web and category in (None, "web"):
            if not shutil.which("node"):
                logger.log("render:web", "'node' not found on PATH; skipping web render.", error=True)
                render_rcs["web"] = 1
            else:
                def _web_worker() -> None:
                    rc_max = 0
                    for slug in runnable:
                        if stop_event.is_set():
                            break
                        cmd = ["node", str(SCRIPTS_DIR / "render_web.mjs"), "--model", slug]
                        if prompts:
                            cmd.extend(["--prompt", prompts])
                        if overwrite:
                            cmd.append("--overwrite")
                        if allow_network:
                            cmd.append("--allow-network")
                        if web_timeout:
                            cmd.extend(["--timeout", str(web_timeout)])
                        rc = _stream_process("render:web", cmd, logger, active_procs, procs_lock, stop_event)
                        rc_max = max(rc_max, rc)
                    render_rcs["web"] = rc_max

                render_threads.append(threading.Thread(target=_web_worker, daemon=True))

        if not skip_flutter and category in (None, "flutter"):
            def _flutter_worker() -> None:
                rc_max = 0
                for slug in runnable:
                    if stop_event.is_set():
                        break
                    cmd = [sys.executable, str(SCRIPTS_DIR / "render_flutter.py"), "--model", slug]
                    if prompts:
                        cmd.extend(["--prompt", prompts])
                    if overwrite:
                        cmd.append("--overwrite")
                    if skip_analyze:
                        cmd.append("--skip-analyze")
                    if flutter_timeout:
                        cmd.extend(["--timeout", str(flutter_timeout)])
                    rc = _stream_process("render:flutter", cmd, logger, active_procs, procs_lock, stop_event)
                    rc_max = max(rc_max, rc)
                render_rcs["flutter"] = rc_max

            render_threads.append(threading.Thread(target=_flutter_worker, daemon=True))

        if render_threads:
            print("\n==> Phase 2: Rendering & probing Web + Flutter outputs concurrently...")
            for t in render_threads:
                t.start()
            for t in render_threads:
                t.join()

        if stop_event.is_set():
            return 130

        # Phase 3: Unified report & blind bundle
        print("\n==> Phase 3: Building 0-100 summary & blind review dataset...")
        rep_rc = _stream_process(
            "report",
            [sys.executable, str(SCRIPTS_DIR / "build_report.py")],
            logger,
            active_procs,
            procs_lock,
            stop_event,
        )

        all_ok = (
            all(rc == 0 for rc, _ in gen_results.values())
            and all(rc == 0 for rc in render_rcs.values())
            and rep_rc == 0
        )
        return 0 if all_ok else 1
    finally:
        signal.signal(signal.SIGINT, prev_sigint)
        logger.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Run all configured models from models.json concurrently with live prefixed logs."
    )
    parser.add_argument("--config", type=Path, default=None, help="Path to models.json")
    parser.add_argument(
        "--models",
        default=None,
        help="Optional comma-separated subset of model slugs (defaults to all models in config)",
    )
    parser.add_argument(
        "--runner",
        choices=["all", "api", "opencode"],
        default="all",
        help="Run only models using this runner (default: all)",
    )
    parser.add_argument("--max-workers", type=int, default=0, help="Max concurrent model workers (0 = all)")
    parser.add_argument("--strict-keys", action="store_true", help="Fail instead of skipping models without API keys")
    parser.add_argument("--suite", choices=["core", "counterfactual", "all"], default="core", help="Prompt suite to run")
    parser.add_argument("--category", choices=["web", "flutter"], default=None)
    parser.add_argument("--skill", default=None)
    parser.add_argument("--prompts", default=None, help="Comma-separated prompt IDs")
    parser.add_argument("--limit", type=int, default=None, help="Run at most N matching prompts per model")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--delay", type=float, default=1.5)
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--no-stream", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--only-generate", action="store_true")
    parser.add_argument("--skip-web", action="store_true")
    parser.add_argument("--skip-flutter", action="store_true")
    parser.add_argument("--skip-analyze", action="store_true")
    parser.add_argument("--allow-network", action="store_true")
    parser.add_argument("--web-timeout", type=int, default=None)
    parser.add_argument("--flutter-timeout", type=int, default=None)
    parser.add_argument("--notes", default="")
    args = parser.parse_args(argv)

    model_slugs = [m.strip() for m in args.models.split(",") if m.strip()] if args.models else None
    try:
        return run_all_models(
            config_path=args.config,
            model_slugs=model_slugs,
            runner=args.runner,
            suite=args.suite,
            category=args.category,
            skill=args.skill,
            prompts=args.prompts,
            limit=args.limit,
            overwrite=args.overwrite,
            delay=args.delay,
            timeout=args.timeout,
            retries=args.retries,
            no_stream=args.no_stream,
            dry_run=args.dry_run,
            only_generate=args.only_generate,
            skip_web=args.skip_web,
            skip_flutter=args.skip_flutter,
            skip_analyze=args.skip_analyze,
            allow_network=args.allow_network,
            web_timeout=args.web_timeout,
            flutter_timeout=args.flutter_timeout,
            max_workers=args.max_workers,
            strict_keys=args.strict_keys,
            notes=args.notes,
        )
    except (FileNotFoundError, ValueError, RuntimeError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
