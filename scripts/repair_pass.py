#!/usr/bin/env python3
"""Pass@1 + 1-Fix Self-Correction Evaluator.

Feeds observed build/analyze/console/overflow/probe failures from a Pass@1 run back to
the model as a realistic developer bug report, saves the repaired artifact under
`runs/<model>/<prompt>/repair/`, re-renders/probes it, and reports exact repair delta.
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from common import (
    RUNS_DIR,
    SCRIPTS_DIR,
    PromptSpec,
    get_model_runner,
    load_dotenv,
    load_models_config,
    load_prompts,
    read_json,
    save_run_artifact,
    slugify_check,
    utc_now_iso,
)
from run_api import APIError, ProviderResult, call_provider_messages, check_profile_ready


def build_bug_report(prompt: PromptSpec, run_dir: Path) -> str | None:
    """Build a realistic developer bug report from Pass@1 diagnostics (no check-JSON leaks)."""
    meta = read_json(run_dir / "meta.json")
    if not isinstance(meta, dict):
        return None

    bullets: list[str] = []
    if meta.get("error"):
        return None  # Pass@1 never produced an answer (API failure), skip repair.

    if not meta.get("extract_ok"):
        note = meta.get("extract_note") or "no fenced code block found"
        bullets.append(
            f"I couldn't extract a complete `{prompt.expected_file}` from your previous response ({note}). "
            f"Please return the full, complete file inside a single ```{prompt.code_lang} code block."
        )

    if prompt.category == "web":
        rep = read_json(run_dir / "web-report.json")
        if isinstance(rep, dict):
            if not rep.get("ok"):
                bullets.append(f"The page failed to load in headless Chromium: {str(rep.get('error') or '')[:240]}")
            for err in (rep.get("pageErrors") or [])[:5]:
                bullets.append(f"Uncaught JS page error: {str(err)[:200]}")
            for err in (rep.get("consoleErrors") or [])[:5]:
                bullets.append(f"Browser console error: {str(err)[:200]}")
            blocked = rep.get("blockedRequests") or []
            if blocked:
                bullets.append(
                    f"The page tried to fetch {len(blocked)} external URL(s) (e.g. {blocked[0][:100]}), which are blocked offline. "
                    "Remove all external CDN/font/image URLs and keep everything self-contained."
                )
            vps = rep.get("viewports") or {}
            if (vps.get("desktop") or {}).get("horizontalOverflow"):
                px = (vps.get("desktop") or {}).get("overflowPx", 0)
                bullets.append(f"Desktop (1440px) has horizontal page overflow (+{px}px).")
            if (vps.get("mobile") or {}).get("horizontalOverflow"):
                px = (vps.get("mobile") or {}).get("overflowPx", 0)
                bullets.append(f"Mobile (390px) has horizontal page overflow (+{px}px).")
            if int(rep.get("brokenImages") or 0) > 0:
                bullets.append(f"{rep['brokenImages']} broken <img> element(s) detected — use inline SVG instead.")
            checks = rep.get("checks") or {}
            for item in checks.get("initial") or []:
                if isinstance(item, dict) and not item.get("passed"):
                    bullets.append(f"Missing expected initial UI content/element ({item.get('name')}): {item.get('detail')}")
            for item in checks.get("probes") or []:
                if isinstance(item, dict) and not item.get("passed"):
                    bullets.append(f"Interactive behavior failed ({item.get('name')}): {item.get('detail')}")
    else:
        rep = read_json(run_dir / "flutter-report.json")
        if isinstance(rep, dict):
            if not rep.get("ok"):
                bullets.append(f"Flutter build/test failed: {str(rep.get('error') or '')[:220]}")
            if int(rep.get("analyze_errors") or 0) > 0:
                blog = (run_dir / "build.log").read_text(encoding="utf-8", errors="replace") if (run_dir / "build.log").is_file() else ""
                err_lines = [ln.strip() for ln in blog.splitlines() if "error •" in ln.lower() or "error -" in ln.lower()][:10]
                if err_lines:
                    bullets.append("`flutter analyze` reported errors:\n  - " + "\n  - ".join(err_lines))
                else:
                    bullets.append(f"`flutter analyze` reported {rep['analyze_errors']} error(s).")
            if int(rep.get("overflow_errors") or 0) > 0:
                bullets.append(f"Layout overflowed at phone/tablet size ({rep['overflow_errors']} `RenderFlex overflowed` error(s)).")
            for err in (rep.get("runtime_errors") or [])[:5]:
                bullets.append(f"Flutter runtime error: {str(err)[:200]}")
            checks = rep.get("checks") or {}
            for item in checks.get("initial") or []:
                if isinstance(item, dict) and not item.get("passed"):
                    bullets.append(f"Missing expected initial UI content/element ({item.get('name')}): {item.get('detail')}")
            for item in checks.get("probes") or []:
                if isinstance(item, dict) and not item.get("passed"):
                    bullets.append(f"Interactive behavior failed ({item.get('name')}): {item.get('detail')}")

    if not bullets:
        return None

    joined = "\n".join(f"- {b}" for b in bullets[:14])
    return (
        "I ran your previous solution and hit these issues:\n\n"
        f"{joined}\n\n"
        f"Please fix all of these issues while keeping the UI polished and responsive, and return the complete, "
        f"updated `{prompt.expected_file}` inside a single ```{prompt.code_lang} code block."
    )


def _pass1_score(prompt: PromptSpec, run_dir: Path) -> int | None:
    rep = read_json(run_dir / ("web-report.json" if prompt.category == "web" else "flutter-report.json"))
    if isinstance(rep, dict) and isinstance(rep.get("scores"), dict):
        return int(rep["scores"].get("total", 0))
    meta = read_json(run_dir / "meta.json")
    if isinstance(meta, dict) and not meta.get("extract_ok"):
        return 0
    return None


def _repair_already_done(prompt: PromptSpec, run_dir: Path) -> bool:
    rdir = run_dir / "repair"
    meta = read_json(rdir / "meta.json")
    return bool(
        isinstance(meta, dict)
        and meta.get("extract_ok")
        and not meta.get("error")
        and (rdir / prompt.expected_file).is_file()
    )


def repair_model(
    model_slug: str,
    *,
    config_path: Path | None = None,
    suite: str = "core",
    category: str | None = None,
    prompt_ids: list[str] | None = None,
    threshold: int = 95,
    overwrite: bool = False,
    delay: float = 1.5,
    timeout: int = 300,
    retries: int = 2,
    no_stream: bool = False,
    dry_run: bool = False,
    skip_render: bool = False,
) -> int:
    load_dotenv()
    slugify_check(model_slug)
    models = load_models_config(config_path)
    if model_slug not in models:
        print(f"Error: model {model_slug!r} not found in config.", file=sys.stderr)
        return 2
    profile = models[model_slug]

    prompts = load_prompts(category=category, prompt_ids=prompt_ids, suite=suite)
    targets: list[tuple[PromptSpec, Path, int, str]] = []
    for p in prompts:
        rdir = RUNS_DIR / model_slug / p.id
        if not rdir.is_dir():
            continue
        sc = _pass1_score(p, rdir)
        if sc is None or sc >= threshold:
            continue
        bug_report = build_bug_report(p, rdir)
        if bug_report:
            targets.append((p, rdir, sc, bug_report))

    if not targets:
        print(f"No repair candidates for '{model_slug}' with Pass@1 score < {threshold}.")
        return 0

    if not dry_run:
        check_profile_ready(profile)

    runner = get_model_runner(profile)
    print(f"Running Pass@1 + 1-Fix repair for '{model_slug}' (runner={runner}) on {len(targets)} prompt(s) (threshold < {threshold})...")

    repaired_prompts: list[str] = []
    ok_n = skip_n = fail_n = 0

    for idx, (prompt, run_dir, p1_score, bug_report) in enumerate(targets, start=1):
        prefix = f"[{idx}/{len(targets)}] {prompt.id} (Pass@1={p1_score})"
        if not overwrite and _repair_already_done(prompt, run_dir):
            print(f"{prefix} -> SKIP (repair already exists)")
            repaired_prompts.append(prompt.id)
            skip_n += 1
            continue

        if dry_run:
            print(f"{prefix} -> DRY-RUN ({len(bug_report)} chars bug report)")
            continue

        raw_prev = (run_dir / "raw.md").read_text(encoding="utf-8", errors="replace") if (run_dir / "raw.md").is_file() else ""
        # Keep conversation concise if previous raw output was huge.
        if len(raw_prev) > 48000:
            raw_prev = raw_prev[:48000] + "\n... [truncated]"
        messages = [
            {"role": "user", "content": prompt.body},
            {"role": "assistant", "content": raw_prev},
            {"role": "user", "content": bug_report},
        ]

        prev_meta = read_json(run_dir / "meta.json") or {}
        prev_session_id = prev_meta.get("session_id") if runner == "opencode" else None

        last_err: str | None = None
        result = ProviderResult(text="", reasoning="", usage={}, finish_reason=None)
        latency_ms = 0
        for attempt in range(1, retries + 2):
            t0 = time.monotonic()
            try:
                result = call_provider_messages(
                    profile,
                    messages,
                    timeout,
                    force_no_stream=no_stream,
                    show_progress=True,
                    session_id=prev_session_id,
                    expected_file=prompt.expected_file,
                    code_lang=prompt.code_lang,
                )
                latency_ms = int((time.monotonic() - t0) * 1000)
                last_err = None
                break
            except APIError as exc:
                latency_ms = int((time.monotonic() - t0) * 1000)
                last_err = str(exc)
                if exc.retryable and attempt <= retries:
                    wait_s = exc.retry_after if exc.retry_after is not None else min(30.0, (2 ** attempt) * max(1.5, delay))
                    print(f"{prefix} -> retry {attempt}/{retries} after {last_err[:120]} ({wait_s:.1f}s)")
                    time.sleep(wait_s)
                else:
                    break
            except Exception as exc:
                latency_ms = int((time.monotonic() - t0) * 1000)
                last_err = str(exc)
                break

        meta = {
            "model_slug": model_slug,
            "model_id": profile.get("model"),
            "runner": runner,
            "provider": "opencode" if runner == "opencode" else profile.get("provider", "openai-compat"),
            "source": f"{runner}-repair",
            "session_id": result.session_id,
            "prompt_id": prompt.id,
            "category": prompt.category,
            "pass1_score": p1_score,
            "timestamp_utc": utc_now_iso(),
            "latency_ms": latency_ms,
            "usage": result.usage,
            "finish_reason": result.finish_reason,
            "error": last_err,
        }
        repair_dir = run_dir / "repair"
        repair_dir.mkdir(parents=True, exist_ok=True)
        (repair_dir / "bug_report.md").write_text(bug_report + "\n", encoding="utf-8")

        if last_err is not None:
            meta["extract_ok"] = False
            meta["extract_note"] = "api error"
            meta["expected_file"] = prompt.expected_file
            meta["reasoning_chars"] = 0
            (repair_dir / "meta.json").write_text(
                __import__("json").dumps(meta, indent=2) + "\n", encoding="utf-8"
            )
            print(f"{prefix} -> FAIL ({latency_ms/1000:.1f}s) {last_err[:180]}")
            fail_n += 1
        else:
            _, extract_ok, note = save_run_artifact(
                model_slug,
                prompt,
                result.text,
                meta,
                reasoning_text=result.reasoning,
                subdir="repair",
            )
            if extract_ok:
                print(f"{prefix} -> FIXED ARTIFACT ({latency_ms/1000:.1f}s, {note})")
                repaired_prompts.append(prompt.id)
                ok_n += 1
            else:
                print(f"{prefix} -> EXTRACT FAIL ({latency_ms/1000:.1f}s, {note})")
                fail_n += 1

        if idx < len(targets) and delay > 0:
            time.sleep(delay)

    if dry_run:
        return 0

    if not skip_render and repaired_prompts:
        plist = ",".join(repaired_prompts)
        has_web = any(p.category == "web" and p.id in repaired_prompts for p, _, _, _ in targets)
        has_fl = any(p.category == "flutter" and p.id in repaired_prompts for p, _, _, _ in targets)
        if has_web and shutil.which("node"):
            print("\n==> Rendering repaired Web artifacts...")
            cmd = ["node", str(SCRIPTS_DIR / "render_web.mjs"), "--model", model_slug, "--prompt", plist, "--subdir", "repair"]
            if overwrite:
                cmd.append("--overwrite")
            subprocess.run(cmd, check=False)
        if has_fl:
            print("\n==> Rendering repaired Flutter artifacts...")
            cmd = [sys.executable, str(SCRIPTS_DIR / "render_flutter.py"), "--model", model_slug, "--prompt", plist, "--subdir", "repair"]
            if overwrite:
                cmd.append("--overwrite")
            subprocess.run(cmd, check=False)

    # Print Self-Correction Summary
    deltas: list[int] = []
    improved = regressed = unchanged = 0
    print(f"\n==> Self-Correction Summary ({model_slug}):")
    for prompt, run_dir, p1_score, _ in targets:
        rep_file = run_dir / "repair" / ("web-report.json" if prompt.category == "web" else "flutter-report.json")
        rrep = read_json(rep_file)
        if isinstance(rrep, dict) and isinstance(rrep.get("scores"), dict):
            r_score = int(rrep["scores"].get("total", 0))
            d = r_score - p1_score
            deltas.append(d)
            if d > 0:
                improved += 1
            elif d < 0:
                regressed += 1
            else:
                unchanged += 1
            sign = f"+{d}" if d >= 0 else str(d)
            print(f"  - {prompt.id:<32} {p1_score:>3} -> {r_score:>3} ({sign})")

    if deltas:
        avg_d = sum(deltas) / len(deltas)
        print(f"Average repair delta: {avg_d:+.1f} pts ({improved} improved, {unchanged} unchanged, {regressed} regressed)")
    print(f"Done: {ok_n} generated, {skip_n} skipped, {fail_n} failed.")
    return 0 if fail_n == 0 else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run Pass@1 + 1-Fix self-correction evaluation for a model.")
    parser.add_argument("model", help="Model slug defined in config/models.json")
    parser.add_argument("--config", type=Path, default=None)
    parser.add_argument("--suite", choices=["core", "counterfactual", "all"], default="all")
    parser.add_argument("--category", choices=["web", "flutter"], default=None)
    parser.add_argument("--prompts", default=None, help="Comma-separated prompt IDs")
    parser.add_argument("--threshold", type=int, default=95, help="Repair prompts scoring below this (default: 95)")
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--delay", type=float, default=1.5)
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("--no-stream", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--skip-render", action="store_true")
    args = parser.parse_args(argv)

    pids = [p.strip() for p in args.prompts.split(",") if p.strip()] if args.prompts else None
    try:
        return repair_model(
            args.model,
            config_path=args.config,
            suite=args.suite,
            category=args.category,
            prompt_ids=pids,
            threshold=args.threshold,
            overwrite=args.overwrite,
            delay=args.delay,
            timeout=args.timeout,
            retries=args.retries,
            no_stream=args.no_stream,
            dry_run=args.dry_run,
            skip_render=args.skip_render,
        )
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
