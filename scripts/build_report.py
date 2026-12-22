#!/usr/bin/env python3
"""Aggregate runs into summary tables, blind-map.json, review-data.json, and anonymous blind-assets/."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import random
import shutil
import sys
from pathlib import Path
from typing import Any

from common import (
    RESULTS_DIR,
    RUNS_DIR,
    PromptSpec,
    list_run_models,
    load_prompts,
    read_json,
    utc_now_iso,
    write_json,
)

BLIND_MAP_PATH = RESULTS_DIR / "blind-map.json"
REVIEW_DATA_PATH = RESULTS_DIR / "review-data.json"
SUMMARY_JSON_PATH = RESULTS_DIR / "summary.json"
SUMMARY_MD_PATH = RESULTS_DIR / "summary.md"
BLIND_ASSETS_DIR = RESULTS_DIR / "blind-assets"


def _index_to_label(index: int) -> str:
    """0 -> A, 25 -> Z, 26 -> AA, ..."""
    chars: list[str] = []
    n = index
    while True:
        chars.append(chr(ord("A") + (n % 26)))
        n = n // 26 - 1
        if n < 0:
            break
    return "".join(reversed(chars))


def _link_or_copy(src: Path, dst: Path) -> None:
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.is_symlink() or dst.exists():
        dst.unlink()
    try:
        rel = os.path.relpath(src.resolve(), dst.parent.resolve())
        os.symlink(rel, dst)
    except OSError:
        shutil.copy2(src, dst)


def _evaluate_run_checks(prompt: PromptSpec, run_dir: Path, meta: dict[str, Any]) -> tuple[bool, dict[str, Any], dict[str, Path]]:
    """Return (render_ok, checks_dict, screenshot_paths_by_viewport)."""
    issues: list[str] = []
    shots: dict[str, Path] = {}

    if meta.get("error"):
        issues.append(f"API error: {str(meta['error'])[:180]}")
        return False, {"status": "fail", "summary": "API call failed", "issues": issues}, shots

    if not meta.get("extract_ok"):
        if meta.get("finish_reason") == "length":
            issues.append("Output truncated (finish_reason=length) — raise max_tokens in config/models.json")
        issues.append(f"Extraction failed: {meta.get('extract_note') or 'no code block'}")
        return False, {"status": "fail", "summary": "Code extraction failed", "issues": issues}, shots

    truncated = meta.get("finish_reason") == "length"
    if truncated:
        issues.append("Output truncated (finish_reason=length) — raise max_tokens in config/models.json")

    if prompt.category == "web":
        report = read_json(run_dir / "web-report.json")
        if not isinstance(report, dict):
            issues.append("Not rendered yet (run render_web.mjs)")
            return False, {"status": "fail", "summary": "Not rendered yet", "issues": issues}, shots

        for vp, rel in (report.get("screenshots") or {}).items():
            p = run_dir / rel
            if p.is_file():
                shots[vp] = p

        render_ok = bool(report.get("ok"))
        if not render_ok:
            issues.append(f"Render error: {str(report.get('error') or 'unknown')[:180]}")
            return False, {"status": "fail", "summary": "Web render failed", "issues": issues}, shots

        console_errs = report.get("consoleErrors") or []
        page_errs = report.get("pageErrors") or []
        blocked = report.get("blockedRequests") or []
        failed_reqs = report.get("failedRequests") or []
        broken_imgs = int(report.get("brokenImages") or 0)
        vps = report.get("viewports") or {}
        d_ov = (vps.get("desktop") or {}).get("horizontalOverflow", False)
        m_ov = (vps.get("mobile") or {}).get("horizontalOverflow", False)

        for e in page_errs[:5]:
            issues.append(f"Page error: {str(e)[:160]}")
        for e in console_errs[:5]:
            issues.append(f"Console error: {str(e)[:160]}")
        if d_ov:
            px = (vps.get("desktop") or {}).get("overflowPx", 0)
            issues.append(f"Desktop horizontal overflow (+{px}px)")
        if m_ov:
            px = (vps.get("mobile") or {}).get("overflowPx", 0)
            issues.append(f"Mobile horizontal overflow (+{px}px)")
        if broken_imgs:
            issues.append(f"{broken_imgs} broken <img> element(s)")
        if blocked:
            issues.append(f"{len(blocked)} blocked external request(s): {blocked[0][:100]}")
        if failed_reqs:
            issues.append(f"{len(failed_reqs)} failed request(s): {failed_reqs[0][:100]}")

        err_total = len(console_errs) + len(page_errs)
        ov_parts = [name for name, flag in (("desktop", d_ov), ("mobile", m_ov)) if flag]
        ov_text = f"overflow: {', '.join(ov_parts)}" if ov_parts else "no overflow"
        summary_bits = [f"{err_total} err", ov_text]
        if blocked:
            summary_bits.append(f"{len(blocked)} blocked net")
        if failed_reqs:
            summary_bits.append(f"{len(failed_reqs)} failed req")
        if broken_imgs:
            summary_bits.append(f"{broken_imgs} broken img")
        if truncated:
            summary_bits.append("truncated")

        status = "pass" if not issues else ("fail" if page_errs else "warn")
        return True, {"status": status, "summary": " · ".join(summary_bits), "issues": issues}, shots

    # Flutter
    report = read_json(run_dir / "flutter-report.json")
    if not isinstance(report, dict):
        issues.append("Not rendered yet (run render_flutter.py)")
        return False, {"status": "fail", "summary": "Not rendered yet", "issues": issues}, shots

    for vp, rel in (report.get("screenshots") or {}).items():
        p = run_dir / rel
        if p.is_file():
            shots[vp] = p

    a_err = int(report.get("analyze_errors") or 0)
    a_warn = int(report.get("analyze_warnings") or 0)
    ov_err = int(report.get("overflow_errors") or 0)
    rt_errs = report.get("runtime_errors") or []
    render_ok = bool(report.get("ok"))

    if report.get("error"):
        issues.append(f"Build/test error: {str(report['error'])[:180]}")
    if a_err:
        issues.append(f"{a_err} analyzer error(s)")
    if a_warn:
        issues.append(f"{a_warn} analyzer warning(s)")
    if ov_err:
        issues.append(f"{ov_err} RenderFlex overflow error(s)")
    for e in rt_errs[:5]:
        issues.append(f"Runtime: {str(e)[:160]}")

    summary_bits = [f"{a_err} analyze err", f"{a_warn} warn", f"{ov_err} overflow"]
    if truncated:
        summary_bits.append("truncated")
    if not render_ok:
        status = "fail"
        summary = "Build/render failed · " + " · ".join(summary_bits)
    elif a_err or ov_err or rt_errs or truncated:
        status = "warn"
        summary = " · ".join(summary_bits)
    else:
        status = "pass"
        summary = " · ".join(summary_bits)
    return render_ok, {"status": status, "summary": summary, "issues": issues}, shots


def _compute_blind_map_id(prompts_map: dict[str, dict[str, str]]) -> str:
    canonical = json.dumps(prompts_map, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()[:12]


def _assign_blind_ids(
    prompts: list[PromptSpec],
    present_by_prompt: dict[str, list[str]],
    *,
    seed: int,
    preserve_existing: bool,
) -> dict[str, Any]:
    existing = read_json(BLIND_MAP_PATH) if preserve_existing else None
    existing_prompts = (existing or {}).get("prompts") if isinstance(existing, dict) else {}
    if not isinstance(existing_prompts, dict):
        existing_prompts = {}

    effective_seed = int(existing.get("seed", seed)) if (preserve_existing and isinstance(existing, dict)) else seed
    out_prompts: dict[str, dict[str, str]] = {}

    for prompt in prompts:
        models = sorted(present_by_prompt.get(prompt.id, []))
        prev = existing_prompts.get(prompt.id) if (preserve_existing and isinstance(existing_prompts.get(prompt.id), dict)) else {}

        mapping: dict[str, str] = {}
        assigned_models: set[str] = set()
        used_labels: set[str] = set()
        if preserve_existing:
            for label, model in prev.items():
                if model in models and model not in assigned_models:
                    mapping[label] = model
                    assigned_models.add(model)
                    used_labels.add(label)

        unassigned = [m for m in models if m not in assigned_models]
        if unassigned:
            rng = random.Random(f"{effective_seed}:{prompt.id}")
            rng.shuffle(unassigned)
            label_idx = 0
            for m in unassigned:
                while _index_to_label(label_idx) in used_labels:
                    label_idx += 1
                lbl = _index_to_label(label_idx)
                mapping[lbl] = m
                used_labels.add(lbl)
                label_idx += 1

        out_prompts[prompt.id] = dict(sorted(mapping.items(), key=lambda kv: (len(kv[0]), kv[0])))

    return {
        "seed": effective_seed,
        "blind_map_id": _compute_blind_map_id(out_prompts),
        "generated_at": utc_now_iso(),
        "prompts": out_prompts,
    }


def _fmt_ms(ms: float | int | None) -> str:
    if ms is None:
        return "—"
    return f"{ms / 1000:.1f}s"


def build_report(*, seed: int = 42, preserve_existing: bool = False) -> int:
    prompts = load_prompts()
    if not prompts:
        print("Error: no prompts found in prompts/.", file=sys.stderr)
        return 2

    models = list_run_models()
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    # Scan runs
    present_by_prompt: dict[str, list[str]] = {p.id: [] for p in prompts}
    run_info: dict[tuple[str, str], dict[str, Any]] = {}

    for model in models:
        for prompt in prompts:
            run_dir = RUNS_DIR / model / prompt.id
            if not run_dir.is_dir():
                continue
            meta = read_json(run_dir / "meta.json")
            if not isinstance(meta, dict):
                continue
            present_by_prompt[prompt.id].append(model)
            render_ok, checks, shots = _evaluate_run_checks(prompt, run_dir, meta)
            web_rep = read_json(run_dir / "web-report.json") if prompt.category == "web" else None
            fl_rep = read_json(run_dir / "flutter-report.json") if prompt.category == "flutter" else None
            run_info[(model, prompt.id)] = {
                "run_dir": run_dir,
                "meta": meta,
                "render_ok": render_ok,
                "checks": checks,
                "shots": shots,
                "web_report": web_rep,
                "flutter_report": fl_rep,
            }

    blind_map = _assign_blind_ids(prompts, present_by_prompt, seed=seed, preserve_existing=preserve_existing)
    write_json(BLIND_MAP_PATH, blind_map)

    # Rebuild anonymous blind-assets/ directory
    if BLIND_ASSETS_DIR.exists():
        shutil.rmtree(BLIND_ASSETS_DIR)
    BLIND_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    review_prompts: list[dict[str, Any]] = []
    for prompt in prompts:
        mapping = blind_map["prompts"].get(prompt.id, {})
        candidates: list[dict[str, Any]] = []
        for blind_id, model in mapping.items():
            info = run_info[(model, prompt.id)]
            meta = info["meta"]
            run_dir: Path = info["run_dir"]
            asset_dir = BLIND_ASSETS_DIR / prompt.id / blind_id

            shot_urls: dict[str, str] = {}
            for vp, src_path in info["shots"].items():
                dst_name = f"{vp}{src_path.suffix or '.png'}"
                _link_or_copy(src_path, asset_dir / dst_name)
                shot_urls[vp] = f"../results/blind-assets/{prompt.id}/{blind_id}/{dst_name}"

            artifact_url: str | None = None
            artifact_src = run_dir / prompt.expected_file
            if artifact_src.is_file():
                _link_or_copy(artifact_src, asset_dir / prompt.expected_file)
                artifact_url = f"../results/blind-assets/{prompt.id}/{blind_id}/{prompt.expected_file}"

            candidates.append(
                {
                    "blind_id": blind_id,
                    "extract_ok": bool(meta.get("extract_ok")),
                    "render_ok": bool(info["render_ok"]),
                    "latency_ms": meta.get("latency_ms"),
                    "finish_reason": meta.get("finish_reason"),
                    "reasoning_chars": int(meta.get("reasoning_chars") or 0),
                    "checks": info["checks"],
                    "screenshots": shot_urls,
                    "artifact_path": artifact_url,
                }
            )

        review_prompts.append(
            {
                "id": prompt.id,
                "title": prompt.title,
                "category": prompt.category,
                "skill": prompt.skill,
                "difficulty": prompt.difficulty,
                "prompt_text": prompt.body,
                "viewports": prompt.viewports,
                "candidates": candidates,
            }
        )

    review_data = {
        "generated_at": utc_now_iso(),
        "blind_map_id": blind_map["blind_map_id"],
        "prompts": review_prompts,
    }
    write_json(REVIEW_DATA_PATH, review_data)

    # Per-model summary stats (for summary.json / summary.md)
    model_summaries: dict[str, dict[str, Any]] = {}
    for model in models:
        attempted = 0
        extracted = 0
        rendered = 0
        clean_pass = 0
        web_overflows = 0
        flutter_overflows = 0
        flutter_analyze_errs = 0
        latencies: list[int] = []
        sources: set[str] = set()
        per_prompt: dict[str, str] = {}

        for prompt in prompts:
            info = run_info.get((model, prompt.id))
            if not info:
                per_prompt[prompt.id] = "—"
                continue
            attempted += 1
            meta = info["meta"]
            if meta.get("source"):
                sources.add(str(meta["source"]))
            if meta.get("extract_ok"):
                extracted += 1
            if info["render_ok"]:
                rendered += 1
            status = info["checks"]["status"]
            per_prompt[prompt.id] = status
            if status == "pass":
                clean_pass += 1
            if isinstance(meta.get("latency_ms"), (int, float)):
                latencies.append(int(meta["latency_ms"]))
            if isinstance(info["web_report"], dict):
                vps = info["web_report"].get("viewports") or {}
                if (vps.get("desktop") or {}).get("horizontalOverflow") or (vps.get("mobile") or {}).get("horizontalOverflow"):
                    web_overflows += 1
            if isinstance(info["flutter_report"], dict):
                flutter_overflows += int(info["flutter_report"].get("overflow_errors") or 0)
                flutter_analyze_errs += int(info["flutter_report"].get("analyze_errors") or 0)

        avg_lat = round(sum(latencies) / len(latencies)) if latencies else None
        model_summaries[model] = {
            "source": ",".join(sorted(sources)) or "unknown",
            "attempted": attempted,
            "total_prompts": len(prompts),
            "extracted": extracted,
            "rendered": rendered,
            "clean_pass": clean_pass,
            "web_overflows": web_overflows,
            "flutter_overflows": flutter_overflows,
            "flutter_analyze_errors": flutter_analyze_errs,
            "avg_latency_ms": avg_lat,
            "per_prompt": per_prompt,
        }

    summary_payload = {
        "generated_at": utc_now_iso(),
        "total_prompts": len(prompts),
        "models": model_summaries,
    }
    write_json(SUMMARY_JSON_PATH, summary_payload)

    # Render summary.md
    lines = [
        "# UI Model Benchmark — Automated Summary",
        "",
        f"Generated: `{summary_payload['generated_at']}` · Prompts: {len(prompts)} · Models: {len(models)}",
        "",
    ]
    if not models:
        lines.append("_No model runs found yet under `runs/`._")
    else:
        lines.extend(
            [
                "| Model | Source | Done | Extracted | Rendered | Clean Pass | Web Overflow | Flutter Overflow | Analyze Errs | Avg Latency |",
                "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for model, s in model_summaries.items():
            lines.append(
                f"| `{model}` | {s['source']} | {s['attempted']}/{s['total_prompts']} | "
                f"{s['extracted']} | {s['rendered']} | {s['clean_pass']} | "
                f"{s['web_overflows']} | {s['flutter_overflows']} | "
                f"{s['flutter_analyze_errors']} | {_fmt_ms(s['avg_latency_ms'])} |"
            )
        lines.extend(["", "## Per-Prompt Matrix", ""])
        icon = {"pass": "PASS", "warn": "WARN", "fail": "FAIL", "—": "—"}
        header = "| Prompt | " + " | ".join(f"`{m}`" for m in models) + " |"
        sep = "|---|" + "|".join(":---:" for _ in models) + "|"
        lines.extend([header, sep])
        for prompt in prompts:
            row = [f"`{prompt.id}`"] + [icon.get(model_summaries[m]["per_prompt"][prompt.id], "—") for m in models]
            lines.append("| " + " | ".join(row) + " |")

    SUMMARY_MD_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"Report built for {len(models)} model(s) across {len(prompts)} prompt(s):")
    print(f"  - {SUMMARY_MD_PATH}")
    print(f"  - {SUMMARY_JSON_PATH}")
    print(f"  - {REVIEW_DATA_PATH} (blind assets in {BLIND_ASSETS_DIR})")
    print(f"  - {BLIND_MAP_PATH} (keep unopened until finished scoring!)")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build benchmark summary and blind review dataset.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed for per-prompt blind shuffling (default: 42)")
    parser.add_argument(
        "--preserve-existing",
        action="store_true",
        help="Keep existing blind-map.json labels instead of re-shuffling all models per prompt",
    )
    parser.add_argument(
        "--reshuffle",
        action="store_true",
        help="(Default behavior) Shuffle all models per prompt from --seed",
    )
    args = parser.parse_args(argv)
    preserve = args.preserve_existing and not args.reshuffle
    return build_report(seed=args.seed, preserve_existing=preserve)


if __name__ == "__main__":
    raise SystemExit(main())
