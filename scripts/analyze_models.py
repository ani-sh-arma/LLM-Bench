#!/usr/bin/env python3
"""Deep Behavioral Intelligence & Statistical Analyzer for LLM-Bench (Python 3 stdlib only).

Computes and outputs `results/intelligence-report.md`, `results/intelligence-report.json`,
and a self-contained offline visual dashboard `results/dashboard.html`:
  1. Automated 0-100 UI + Logic & Web WCAG Accessibility Scores
  2. Reasoning Efficiency (Quality per 1K Output Tokens, Reasoning Tokens, Overthinking & Truncation Rates)
  3. Behavioral Failure Taxonomy (Contract Violations, API Hallucinations, Layout Collapse, Runtime Crashes, Logic Gaps)
  4. Code Craft & Architecture Telemetry (LOC, CSS custom props, semantic HTML, CustomPaint/LayoutBuilder, TODO stubs)
  5. Self-Correction Delta (`Pass@1` vs `Pass@1 + 1-Fix`, Recovery Rate, Regressions)
  6. Counterfactual Anti-Memorization Consistency (`cf-*` vs paired base prompts)
  7. Bradley-Terry Elo Ratings with 95% Bootstrap Confidence Intervals, Inter-Rater Agreement, & Auto-vs-Human Spearman rho
"""

from __future__ import annotations

import argparse
import html
import math
import random
import re
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from common import (
    RESULTS_DIR,
    ROOT_DIR,
    RUNS_DIR,
    PromptSpec,
    list_run_models,
    load_prompts,
    read_json,
    utc_now_iso,
    write_json,
)

DEFAULT_RANKINGS_PATH = ROOT_DIR / "user_rankings.json"
BLIND_MAP_PATH = RESULTS_DIR / "blind-map.json"
OUT_JSON_PATH = RESULTS_DIR / "intelligence-report.json"
OUT_MD_PATH = RESULTS_DIR / "intelligence-report.md"
OUT_HTML_PATH = RESULTS_DIR / "dashboard.html"

API_HALLUCINATION_RE = re.compile(
    r"(undefined_(getter|method|named_parameter|identifier|class|setter)|"
    r"isn't defined for the (type|class)|no named parameter with the name|"
    r"argument_type_not_assignable|extra_positional_arguments)",
    re.IGNORECASE,
)
TODO_STUB_RE = re.compile(r"\b(TODO|FIXME|PLACEHOLDER|lorem ipsum)\b", re.IGNORECASE)


def _avg(vals: list[float | int]) -> float | None:
    return round(sum(vals) / len(vals), 2) if vals else None


def _fmt(val: float | int | None, digits: int = 1, suffix: str = "") -> str:
    if val is None:
        return "—"
    if isinstance(val, int) and digits == 0:
        return f"{val}{suffix}"
    return f"{float(val):.{digits}f}{suffix}"


def _fit_bradley_terry(models: list[str], pairs: list[tuple[str, str, float]]) -> dict[str, float]:
    """Fit Bradley-Terry strengths via MM algorithm with mild Laplace smoothing (1500 Elo center).

    Each pair is (model_a, model_b, outcome_for_a) where outcome_for_a in {1.0, 0.5, 0.0}.
    """
    if len(models) < 2 or not pairs:
        return {}
    idx = {m: i for i, m in enumerate(models)}
    n = len(models)
    wins = [0.0] * n
    totals = [[0.0] * n for _ in range(n)]

    for a, b, s in pairs:
        if a not in idx or b not in idx or a == b:
            continue
        ia, ib = idx[a], idx[b]
        wins[ia] += s
        wins[ib] += 1.0 - s
        totals[ia][ib] += 1.0
        totals[ib][ia] += 1.0

    # Small Dirichlet-like prior against a virtual average player keeps ratings finite when a model is undefeated.
    prior = 0.25
    strength = [1.0] * n
    for _ in range(80):
        next_s = [1.0] * n
        for i in range(n):
            denom = prior / (strength[i] + 1.0)
            for j in range(n):
                if i != j and totals[i][j] > 0:
                    denom += totals[i][j] / (strength[i] + strength[j])
            num = wins[i] + prior * 0.5
            next_s[i] = max(1e-6, num / max(denom, 1e-9))
        # Normalize geometric mean to 1.0
        geo = math.exp(sum(math.log(x) for x in next_s) / n)
        strength = [x / geo for x in next_s]

    # Convert log-strength to chess-style Elo (400 / ln(10) scale centered at 1500)
    scale = 400.0 / math.log(10.0)
    return {m: round(1500.0 + scale * math.log(strength[idx[m]]), 1) for m in models}


def _bootstrap_bradley_terry(
    models: list[str],
    pairs: list[tuple[str, str, float]],
    *,
    n_boot: int = 400,
    seed: int = 42,
) -> dict[str, dict[str, float]]:
    point = _fit_bradley_terry(models, pairs)
    if not point:
        return {}
    rng = random.Random(seed)
    samples: dict[str, list[float]] = {m: [] for m in models}
    m_len = len(pairs)
    for _ in range(n_boot):
        boot_pairs = [pairs[rng.randrange(m_len)] for _ in range(m_len)]
        est = _fit_bradley_terry(models, boot_pairs)
        for m, val in est.items():
            samples[m].append(val)

    out: dict[str, dict[str, float]] = {}
    for m in models:
        arr = sorted(samples[m])
        lo = arr[int(0.025 * len(arr))] if arr else point[m]
        hi = arr[min(len(arr) - 1, int(0.975 * len(arr)))] if arr else point[m]
        out[m] = {"elo": point[m], "ci_low": round(lo, 1), "ci_high": round(hi, 1)}
    return out


def _spearman_rho(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) < 3 or len(xs) != len(ys):
        return None

    def _ranks(vals: list[float]) -> list[float]:
        indexed = sorted(enumerate(vals), key=lambda kv: kv[1])
        ranks = [0.0] * len(vals)
        i = 0
        while i < len(indexed):
            j = i
            while j + 1 < len(indexed) and indexed[j + 1][1] == indexed[i][1]:
                j += 1
            avg_r = (i + j) / 2.0 + 1.0
            for k in range(i, j + 1):
                ranks[indexed[k][0]] = avg_r
            i = j + 1
        return ranks

    rx = _ranks(xs)
    ry = _ranks(ys)
    mx = sum(rx) / len(rx)
    my = sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    sx = math.sqrt(sum((a - mx) ** 2 for a in rx))
    sy = math.sqrt(sum((b - my) ** 2 for b in ry))
    if sx == 0 or sy == 0:
        return None
    return round(cov / (sx * sy), 3)


def _extract_human_data(
    rankings_path: Path | None, blind_map_path: Path
) -> tuple[list[tuple[str, str, float]], dict[str, float], dict[str, Any]]:
    """Return (pairwise_outcomes, human_composite_by_model, inter_rater_stats)."""
    pairs: list[tuple[str, str, float]] = []
    human_axes: dict[str, list[float]] = defaultdict(list)
    by_pair_key: dict[tuple[str, str, str], list[str]] = defaultdict(list)
    voters: set[str] = set()

    if rankings_path is None or not rankings_path.is_file():
        return pairs, {}, {"unique_voters": 0, "total_pairwise_votes": 0, "agreement_pct": None}

    rdata = read_json(rankings_path)
    if not isinstance(rdata, dict):
        return pairs, {}, {"unique_voters": 0, "total_pairwise_votes": 0, "agreement_pct": None}

    if isinstance(rdata.get("users_by_ip"), dict):
        for ip, udata in rdata["users_by_ip"].items():
            if not isinstance(udata, dict):
                continue
            voters.add(ip)
            for pid, pinfo in (udata.get("per_prompt_choices") or {}).items():
                if not isinstance(pinfo, dict):
                    continue
                for model, sc in (pinfo.get("scores_by_model") or {}).items():
                    if not isinstance(sc, dict):
                        continue
                    vals = [float(sc[k]) for k in ("adherence", "visual", "responsive", "overall") if isinstance(sc.get(k), (int, float)) and sc[k] > 0]
                    if vals:
                        human_axes[model].append(sum(vals) / len(vals))
                explicit_votes = pinfo.get("pairwise_votes_resolved") or []
                for v in explicit_votes:
                    ma, mb, wm = v.get("a_model"), v.get("b_model"), v.get("winner_model")
                    if not ma or not mb or ma == mb:
                        continue
                    out = 1.0 if wm == ma else (0.0 if wm == mb else 0.5)
                    pairs.append((ma, mb, out))
                    canon = (pid, min(ma, mb), max(ma, mb))
                    by_pair_key[canon].append(str(wm))

                # Also derive pairwise outcomes from simple Winner / Tie selections when no explicit pairwise votes exist.
                if not explicit_votes:
                    wm = pinfo.get("winner_model")
                    models_in_p = pinfo.get("models_in_prompt") or []
                    if wm == "tie" and len(models_in_p) >= 2:
                        for i in range(len(models_in_p)):
                            for j in range(i + 1, len(models_in_p)):
                                ma, mb = models_in_p[i], models_in_p[j]
                                pairs.append((ma, mb, 0.5))
                                by_pair_key[(pid, min(ma, mb), max(ma, mb))].append("tie")
                    elif wm and wm != "tie" and len(models_in_p) >= 2:
                        for other in models_in_p:
                            if other != wm:
                                pairs.append((wm, other, 1.0))
                                by_pair_key[(pid, min(wm, other), max(wm, other))].append(str(wm))
    elif isinstance(rdata.get("prompts"), dict):
        bmap = read_json(blind_map_path)
        bprompts = bmap.get("prompts") if isinstance(bmap, dict) else {}
        voters.add("local")
        for pid, pdata in rdata["prompts"].items():
            mapping = bprompts.get(pid) if isinstance(bprompts, dict) else {}
            if not isinstance(pdata, dict) or not isinstance(mapping, dict):
                continue
            for bid, sc in (pdata.get("scores") or {}).items():
                model = mapping.get(bid)
                if not model or not isinstance(sc, dict):
                    continue
                vals = [float(sc[k]) for k in ("adherence", "visual", "responsive", "overall") if isinstance(sc.get(k), (int, float)) and sc[k] > 0]
                if vals:
                    human_axes[model].append(sum(vals) / len(vals))
            for v in pdata.get("pairwise_votes") or []:
                ma, mb = mapping.get(v.get("a")), mapping.get(v.get("b"))
                w = v.get("winner")
                if not ma or not mb or ma == mb:
                    continue
                out = 1.0 if w == v.get("a") else (0.0 if w == v.get("b") else 0.5)
                pairs.append((ma, mb, out))

    # Inter-rater agreement across overlapping pairs voted by >= 2 unique voters
    agree_pairs = total_overlap = 0
    for votes in by_pair_key.values():
        if len(votes) < 2:
            continue
        for i in range(len(votes)):
            for j in range(i + 1, len(votes)):
                total_overlap += 1
                if votes[i] == votes[j]:
                    agree_pairs += 1

    agreement_pct = round(100.0 * agree_pairs / total_overlap, 1) if total_overlap else None
    human_comp = {m: round(sum(v) / len(v), 2) for m, v in human_axes.items() if v}
    return pairs, human_comp, {
        "unique_voters": len(voters),
        "total_pairwise_votes": len(pairs),
        "overlapping_vote_pairs": total_overlap,
        "agreement_pct": agreement_pct,
    }


def _analyze_code_craft(prompt: PromptSpec, artifact_path: Path) -> dict[str, Any]:
    if not artifact_path.is_file():
        return {"loc": 0, "has_todo": False, "uses_css_vars": False, "uses_semantic": False, "uses_custom_paint": False, "uses_layout_builder": False}
    text = artifact_path.read_text(encoding="utf-8", errors="replace")
    loc = len([ln for ln in text.splitlines() if ln.strip()])
    return {
        "loc": loc,
        "has_todo": bool(TODO_STUB_RE.search(text)),
        "uses_css_vars": "--" in text and "var(" in text if prompt.category == "web" else False,
        "uses_semantic": bool(re.search(r"<(main|header|nav|section|article|table)\b", text, re.I)) if prompt.category == "web" else False,
        "uses_custom_paint": "CustomPaint" in text if prompt.category == "flutter" else False,
        "uses_layout_builder": ("LayoutBuilder" in text or "MediaQuery" in text) if prompt.category == "flutter" else False,
    }


def analyze_all(rankings_path: Path | None = None) -> dict[str, Any]:
    prompts = load_prompts(suite="all")
    core_prompts = [p for p in prompts if p.suite == "core"]
    cf_prompts = [p for p in prompts if p.suite == "counterfactual"]
    prompts_by_id = {p.id: p for p in prompts}
    models = list_run_models()

    rankings_file = rankings_path if rankings_path is not None else (DEFAULT_RANKINGS_PATH if DEFAULT_RANKINGS_PATH.is_file() else None)
    pairs, human_comp, rater_stats = _extract_human_data(rankings_file, BLIND_MAP_PATH)
    elo_map = _bootstrap_bradley_terry(models, pairs) if pairs else {}

    per_model: dict[str, dict[str, Any]] = {}

    for model in models:
        core_totals: list[int] = []
        core_ui: list[int] = []
        core_logic: list[int] = []
        web_totals: list[int] = []
        flutter_totals: list[int] = []
        a11y_scores: list[int] = []
        out_tokens: list[int] = []
        reason_tokens: list[int] = []
        reason_chars: list[int] = []
        latencies: list[int] = []
        locs: list[int] = []
        prompt_scores: dict[str, int] = {}

        # Failure taxonomy counters
        tax = {
            "contract_violation": 0,
            "api_hallucination": 0,
            "layout_collapse": 0,
            "runtime_crash": 0,
            "logic_gap": 0,
            "truncated": 0,
            "overthinking": 0,
            "todo_stubs": 0,
        }
        craft = {"css_vars": 0, "semantic_html": 0, "custom_paint": 0, "layout_builder": 0, "web_n": 0, "flutter_n": 0}

        # Self-correction metrics
        repair_p1: list[int] = []
        repair_p2: list[int] = []
        repair_improved = repair_regressed = 0

        # Counterfactual consistency metrics
        cf_scores: list[int] = []
        cf_base_scores: list[int] = []

        attempted = 0
        for prompt in prompts:
            run_dir = RUNS_DIR / model / prompt.id
            if not run_dir.is_dir():
                continue
            meta = read_json(run_dir / "meta.json")
            if not isinstance(meta, dict):
                continue
            attempted += 1

            usage = meta.get("usage") if isinstance(meta.get("usage"), dict) else {}
            if isinstance(usage.get("output_tokens"), int):
                out_tokens.append(usage["output_tokens"])
            if isinstance(usage.get("reasoning_tokens"), int):
                reason_tokens.append(usage["reasoning_tokens"])
            rchars = int(meta.get("reasoning_chars") or 0)
            if rchars > 0:
                reason_chars.append(rchars)
            if isinstance(meta.get("latency_ms"), (int, float)):
                latencies.append(int(meta["latency_ms"]))

            truncated = meta.get("finish_reason") == "length"
            if truncated:
                tax["truncated"] += 1

            extract_ok = bool(meta.get("extract_ok"))
            if not extract_ok:
                tax["contract_violation"] += 1

            rep_name = "web-report.json" if prompt.category == "web" else "flutter-report.json"
            rep = read_json(run_dir / rep_name)
            sc = rep.get("scores") if (isinstance(rep, dict) and isinstance(rep.get("scores"), dict)) else {}
            total = int(sc.get("total", 0))
            build_sc = int(sc.get("build", 0))
            ui_sc = int(sc.get("ui", 0))
            logic_sc = int(sc.get("logic", 0))
            prompt_scores[prompt.id] = total

            if prompt.suite == "core":
                core_totals.append(total)
                core_ui.append(ui_sc)
                core_logic.append(logic_sc)
                if prompt.category == "web":
                    web_totals.append(total)
                else:
                    flutter_totals.append(total)

            # Overthinking heuristic: heavy reasoning yet poor result or truncated
            heavy_think = (isinstance(usage.get("reasoning_tokens"), int) and usage["reasoning_tokens"] >= 3000) or rchars >= 12000
            if heavy_think and (total < 60 or truncated):
                tax["overthinking"] += 1

            if isinstance(rep, dict):
                if prompt.category == "web":
                    if rep.get("blockedRequests"):
                        tax["contract_violation"] += 1
                    vps = rep.get("viewports") or {}
                    if (vps.get("desktop") or {}).get("horizontalOverflow") or (vps.get("mobile") or {}).get("horizontalOverflow"):
                        tax["layout_collapse"] += 1
                    inter_errs = ((rep.get("checks") or {}).get("interaction_errors")) or []
                    if (rep.get("pageErrors") or []) or (rep.get("consoleErrors") or []) or inter_errs:
                        tax["runtime_crash"] += 1
                    a11y = rep.get("a11y")
                    if isinstance(a11y, dict) and isinstance(a11y.get("score"), (int, float)):
                        a11y_scores.append(int(a11y["score"]))
                else:
                    if int(rep.get("overflow_errors") or 0) > 0:
                        tax["layout_collapse"] += 1
                    inter_errs = ((rep.get("checks") or {}).get("interaction_errors")) or []
                    if (rep.get("runtime_errors") or []) or inter_errs:
                        tax["runtime_crash"] += 1
                    blog_path = run_dir / "build.log"
                    if blog_path.is_file() and API_HALLUCINATION_RE.search(blog_path.read_text(encoding="utf-8", errors="replace")):
                        tax["api_hallucination"] += 1

                p_tot = int(sc.get("probes_total", 0))
                p_pass = int(sc.get("probes_passed", 0))
                if build_sc >= 15 and ui_sc >= 20 and p_tot > 0 and p_pass < p_tot:
                    tax["logic_gap"] += 1

            # Code craft
            art_info = _analyze_code_craft(prompt, run_dir / prompt.expected_file)
            if art_info["loc"] > 0:
                locs.append(art_info["loc"])
                if art_info["has_todo"]:
                    tax["todo_stubs"] += 1
                if prompt.category == "web":
                    craft["web_n"] += 1
                    if art_info["uses_css_vars"]:
                        craft["css_vars"] += 1
                    if art_info["uses_semantic"]:
                        craft["semantic_html"] += 1
                else:
                    craft["flutter_n"] += 1
                    if art_info["uses_custom_paint"]:
                        craft["custom_paint"] += 1
                    if art_info["uses_layout_builder"]:
                        craft["layout_builder"] += 1

            # Repair delta
            repair_rep = read_json(run_dir / "repair" / rep_name)
            if isinstance(repair_rep, dict) and isinstance(repair_rep.get("scores"), dict):
                r_tot = int(repair_rep["scores"].get("total", 0))
                repair_p1.append(total)
                repair_p2.append(r_tot)
                if r_tot > total:
                    repair_improved += 1
                elif r_tot < total:
                    repair_regressed += 1

        # Pair counterfactual scores with base scores
        for cfp in cf_prompts:
            if cfp.id in prompt_scores and cfp.base_id and cfp.base_id in prompt_scores:
                cf_scores.append(prompt_scores[cfp.id])
                cf_base_scores.append(prompt_scores[cfp.base_id])

        avg_core = _avg(core_totals)
        avg_out_tok = _avg(out_tokens)
        pts_per_1k_tok = round(avg_core / (avg_out_tok / 1000.0), 1) if (avg_core is not None and avg_out_tok and avg_out_tok > 0) else None
        cf_avg = _avg(cf_scores)
        cf_base_avg = _avg(cf_base_scores)
        cf_consistency = round((cf_avg / cf_base_avg) * 100.0, 1) if (cf_avg is not None and cf_base_avg and cf_base_avg > 0) else None

        repair_delta = round((sum(repair_p2) - sum(repair_p1)) / len(repair_p1), 1) if repair_p1 else None

        per_model[model] = {
            "attempted": attempted,
            "core_avg": avg_core,
            "ui_avg": _avg(core_ui),
            "logic_avg": _avg(core_logic),
            "web_avg": _avg(web_totals),
            "flutter_avg": _avg(flutter_totals),
            "web_a11y_avg": _avg(a11y_scores),
            "human_composite": human_comp.get(model),
            "bradley_terry": elo_map.get(model),
            "efficiency": {
                "avg_output_tokens": round(avg_out_tok) if avg_out_tok is not None else None,
                "avg_reasoning_tokens": round(_avg(reason_tokens)) if reason_tokens else None,
                "avg_reasoning_chars": round(_avg(reason_chars)) if reason_chars else None,
                "avg_latency_s": round(sum(latencies) / len(latencies) / 1000.0, 1) if latencies else None,
                "score_per_1k_out_tokens": pts_per_1k_tok,
                "truncation_rate_pct": round(100.0 * tax["truncated"] / attempted, 1) if attempted else None,
                "overthinking_rate_pct": round(100.0 * tax["overthinking"] / attempted, 1) if attempted else None,
            },
            "taxonomy": tax,
            "code_craft": {
                "avg_loc": round(_avg(locs)) if locs else None,
                "css_vars_pct": round(100.0 * craft["css_vars"] / craft["web_n"], 1) if craft["web_n"] else None,
                "semantic_html_pct": round(100.0 * craft["semantic_html"] / craft["web_n"], 1) if craft["web_n"] else None,
                "custom_paint_pct": round(100.0 * craft["custom_paint"] / craft["flutter_n"], 1) if craft["flutter_n"] else None,
                "layout_builder_pct": round(100.0 * craft["layout_builder"] / craft["flutter_n"], 1) if craft["flutter_n"] else None,
            },
            "self_correction": {
                "repaired_count": len(repair_p1),
                "pass1_avg_on_subset": _avg(repair_p1),
                "after_fix_avg": _avg(repair_p2),
                "avg_delta": repair_delta,
                "improved": repair_improved,
                "regressed": repair_regressed,
                "recovery_rate_pct": round(100.0 * repair_improved / len(repair_p1), 1) if repair_p1 else None,
            },
            "counterfactual": {
                "paired_count": len(cf_scores),
                "base_avg": cf_base_avg,
                "perturbed_avg": cf_avg,
                "consistency_pct": cf_consistency,
                "drop_pts": round(cf_base_avg - cf_avg, 1) if (cf_base_avg is not None and cf_avg is not None) else None,
            },
        }

    # Auto vs Human Spearman rank correlation
    shared_models = [m for m in models if per_model[m]["core_avg"] is not None and per_model[m]["human_composite"] is not None]
    spearman = _spearman_rho(
        [float(per_model[m]["core_avg"]) for m in shared_models],
        [float(per_model[m]["human_composite"]) for m in shared_models],
    )

    ranked = sorted(
        models,
        key=lambda m: (
            (per_model[m]["bradley_terry"] or {}).get("elo", -1.0),
            per_model[m]["core_avg"] if per_model[m]["core_avg"] is not None else -1.0,
        ),
        reverse=True,
    )

    return {
        "generated_at": utc_now_iso(),
        "total_core_prompts": len(core_prompts),
        "total_counterfactual_prompts": len(cf_prompts),
        "ranked_models": ranked,
        "inter_rater": rater_stats,
        "auto_vs_human_spearman": spearman,
        "models": per_model,
    }


def render_markdown(report: dict[str, Any]) -> str:
    models = report["ranked_models"]
    ms = report["models"]
    ir = report["inter_rater"]
    lines = [
        "# LLM-Bench — Model Intelligence & Behavioral Report",
        "",
        f"Generated: `{report['generated_at']}` · Models: {len(models)} · "
        f"Core Prompts: {report['total_core_prompts']} · Counterfactual Pairs: {report['total_counterfactual_prompts']}",
        "",
    ]

    if not models:
        lines.append("_No model runs found under `runs/` yet._")
        return "\n".join(lines) + "\n"

    # 1. Core + Elo + Human Overview
    lines.extend(
        [
            "## 1. Intelligence Overview (Automated + Blind Human + Bradley-Terry Elo)",
            "",
            "| Model | Auto (/100) | UI (/30) | Logic (/50) | Web a11y (/100) | Human (/5) | BT Elo (95% CI) |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for m in models:
        d = ms[m]
        bt = d.get("bradley_terry")
        bt_str = f"**{bt['elo']:.0f}** [{bt['ci_low']:.0f}–{bt['ci_high']:.0f}]" if bt else "—"
        lines.append(
            f"| `{m}` | **{_fmt(d['core_avg'])}** | {_fmt(d['ui_avg'])} | {_fmt(d['logic_avg'])} | "
            f"{_fmt(d['web_a11y_avg'])} | {_fmt(d['human_composite'], 2)} | {bt_str} |"
        )

    meta_bits = []
    if ir.get("unique_voters"):
        meta_bits.append(f"Unique human voters (IPs): **{ir['unique_voters']}** ({ir['total_pairwise_votes']} pairwise votes)")
    if ir.get("agreement_pct") is not None:
        meta_bits.append(f"Inter-rater agreement: **{ir['agreement_pct']}%** ({ir['overlapping_vote_pairs']} overlapping pairs)")
    if report.get("auto_vs_human_spearman") is not None:
        meta_bits.append(f"Auto vs. Human Spearman ρ: **{report['auto_vs_human_spearman']}**")
    if meta_bits:
        lines.extend(["", "> " + " · ".join(meta_bits), ""])

    # 2. Reasoning Efficiency
    lines.extend(
        [
            "## 2. Reasoning Efficiency & Latency",
            "",
            "| Model | Avg Out Tok | Avg Think Tok | Avg Latency | Score / 1K Out Tok | Truncation % | Overthinking % |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for m in models:
        e = ms[m]["efficiency"]
        lines.append(
            f"| `{m}` | {_fmt(e['avg_output_tokens'], 0)} | {_fmt(e['avg_reasoning_tokens'], 0)} | "
            f"{_fmt(e['avg_latency_s'], 1, 's')} | {_fmt(e['score_per_1k_out_tokens'])} | "
            f"{_fmt(e['truncation_rate_pct'], 1, '%')} | {_fmt(e['overthinking_rate_pct'], 1, '%')} |"
        )

    # 3. Failure Taxonomy
    lines.extend(
        [
            "",
            "## 3. Behavioral Failure Taxonomy (Incident Counts)",
            "",
            "| Model | Contract | API Halluc. | Layout Overflow | Runtime Crash | Logic Gap (Pretty Mockup) | TODO Stubs |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for m in models:
        t = ms[m]["taxonomy"]
        lines.append(
            f"| `{m}` | {t['contract_violation']} | {t['api_hallucination']} | "
            f"{t['layout_collapse']} | {t['runtime_crash']} | {t['logic_gap']} | {t['todo_stubs']} |"
        )

    # 4. Self-Correction (Pass@1 vs Pass@1+1-Fix)
    any_repair = any(ms[m]["self_correction"]["repaired_count"] > 0 for m in models)
    if any_repair:
        lines.extend(
            [
                "",
                "## 4. Self-Correction (`Pass@1` vs `Pass@1 + 1-Fix`)",
                "",
                "| Model | Repaired Runs | Pass@1 Avg | After 1-Fix Avg | Avg Delta | Improved | Regressed | Recovery % |",
                "|---|---:|---:|---:|---:|---:|---:|---:|",
            ]
        )
        for m in models:
            sc = ms[m]["self_correction"]
            if sc["repaired_count"] == 0:
                continue
            d_str = f"{sc['avg_delta']:+.1f}" if sc["avg_delta"] is not None else "—"
            lines.append(
                f"| `{m}` | {sc['repaired_count']} | {_fmt(sc['pass1_avg_on_subset'])} | "
                f"{_fmt(sc['after_fix_avg'])} | **{d_str}** | {sc['improved']} | {sc['regressed']} | "
                f"{_fmt(sc['recovery_rate_pct'], 1, '%')} |"
            )

    # 5. Counterfactual Anti-Memorization Consistency
    any_cf = any(ms[m]["counterfactual"]["paired_count"] > 0 for m in models)
    if any_cf:
        lines.extend(
            [
                "",
                "## 5. Counterfactual Consistency (Anti-Memorization)",
                "",
                "| Model | Paired Prompts | Base Avg | Perturbed Avg | Consistency % | Score Drop |",
                "|---|---:|---:|---:|---:|---:|",
            ]
        )
        for m in models:
            cf = ms[m]["counterfactual"]
            if cf["paired_count"] == 0:
                continue
            lines.append(
                f"| `{m}` | {cf['paired_count']} | {_fmt(cf['base_avg'])} | {_fmt(cf['perturbed_avg'])} | "
                f"**{_fmt(cf['consistency_pct'], 1, '%')}** | {_fmt(cf['drop_pts'])} |"
            )

    # 6. Code Craft
    lines.extend(
        [
            "",
            "## 6. Code Craft & Architecture Telemetry",
            "",
            "| Model | Avg LOC | CSS Vars % | Semantic HTML % | Flutter CustomPaint % | Flutter Responsive API % |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for m in models:
        c = ms[m]["code_craft"]
        lines.append(
            f"| `{m}` | {_fmt(c['avg_loc'], 0)} | {_fmt(c['css_vars_pct'], 1, '%')} | "
            f"{_fmt(c['semantic_html_pct'], 1, '%')} | {_fmt(c['custom_paint_pct'], 1, '%')} | "
            f"{_fmt(c['layout_builder_pct'], 1, '%')} |"
        )

    return "\n".join(lines) + "\n"


def render_dashboard_html(report: dict[str, Any]) -> str:
    models = report["ranked_models"]
    ms = report["models"]
    colors = ["#38bdf8", "#a78bfa", "#34d399", "#fbbf24", "#f87171", "#f472b6", "#2dd4bf", "#fb923c"]

    # Build inline SVG Bar Chart: UI (0-30) + Logic (0-50) + Build (0-20)
    bar_rows = []
    bar_h = 34
    svg_h = max(90, 30 + len(models) * bar_h)
    for i, m in enumerate(models):
        d = ms[m]
        tot = float(d["core_avg"] or 0)
        ui = float(d["ui_avg"] or 0)
        lg = float(d["logic_avg"] or 0)
        bld = max(0.0, tot - ui - lg)
        y = 18 + i * bar_h
        scale = 3.6  # 100 pts = 360px
        w_b, w_u, w_l = bld * scale, ui * scale, lg * scale
        bar_rows.append(
            f'<text x="165" y="{y + 15}" text-anchor="end" fill="#cbd5e1" font-size="12">{html.escape(m[:22])}</text>'
            f'<rect x="175" y="{y + 2}" width="{w_b:.1f}" height="18" rx="2" fill="#64748b"><title>Build {bld:.1f}/20</title></rect>'
            f'<rect x="{175 + w_b:.1f}" y="{y + 2}" width="{w_u:.1f}" height="18" rx="2" fill="#38bdf8"><title>UI {ui:.1f}/30</title></rect>'
            f'<rect x="{175 + w_b + w_u:.1f}" y="{y + 2}" width="{w_l:.1f}" height="18" rx="2" fill="#34d399"><title>Logic {lg:.1f}/50</title></rect>'
            f'<text x="{182 + w_b + w_u + w_l:.1f}" y="{y + 15}" fill="#f8fafc" font-size="12" font-weight="600">{tot:.1f}</text>'
        )

    # Scatter SVG: UI (/30) vs Logic (/50)
    scatter_pts = []
    for i, m in enumerate(models):
        d = ms[m]
        if d["ui_avg"] is None or d["logic_avg"] is None:
            continue
        x = 55 + (float(d["ui_avg"]) / 30.0) * 320
        y = 210 - (float(d["logic_avg"]) / 50.0) * 175
        col = colors[i % len(colors)]
        scatter_pts.append(
            f'<circle cx="{x:.1f}" cy="{y:.1f}" r="7" fill="{col}" fill-opacity="0.88" stroke="#0f172a" stroke-width="1.5"/>'
            f'<text x="{x + 10:.1f}" y="{y + 4:.1f}" fill="#e2e8f0" font-size="11">{html.escape(m[:18])}</text>'
        )

    # Elo SVG with 95% CI whiskers
    elo_models = [m for m in models if ms[m].get("bradley_terry")]
    elo_svg = ""
    if elo_models:
        all_vals = [v for m in elo_models for v in (ms[m]["bradley_terry"]["ci_low"], ms[m]["bradley_terry"]["ci_high"])]
        emin, emax = min(all_vals) - 30, max(all_vals) + 30
        erange = max(1.0, emax - emin)
        eh = max(90, 30 + len(elo_models) * 34)
        erows = []
        for i, m in enumerate(elo_models):
            bt = ms[m]["bradley_terry"]
            y = 22 + i * 34
            x_lo = 175 + ((bt["ci_low"] - emin) / erange) * 340
            x_hi = 175 + ((bt["ci_high"] - emin) / erange) * 340
            x_pt = 175 + ((bt["elo"] - emin) / erange) * 340
            col = colors[i % len(colors)]
            erows.append(
                f'<text x="165" y="{y + 4}" text-anchor="end" fill="#cbd5e1" font-size="12">{html.escape(m[:22])}</text>'
                f'<line x1="{x_lo:.1f}" y1="{y}" x2="{x_hi:.1f}" y2="{y}" stroke="{col}" stroke-width="3" stroke-linecap="round"/>'
                f'<circle cx="{x_pt:.1f}" cy="{y}" r="5.5" fill="#f8fafc" stroke="{col}" stroke-width="2"/>'
                f'<text x="{x_hi + 8:.1f}" y="{y + 4}" fill="#e2e8f0" font-size="11">{bt["elo"]:.0f} ({bt["ci_low"]:.0f}–{bt["ci_high"]:.0f})</text>'
            )
        elo_svg = f'''
        <section class="card">
          <h2>Bradley-Terry Elo (95% Bootstrap CI)</h2>
          <svg viewBox="0 0 620 {eh}" width="100%">{''.join(erows)}</svg>
        </section>'''

    table_rows = []
    for m in models:
        d = ms[m]
        t = d["taxonomy"]
        sc = d["self_correction"]
        cf = d["counterfactual"]
        repair_cell = f"{sc['avg_delta']:+.1f} ({sc['repaired_count']})" if sc["avg_delta"] is not None else "—"
        cf_cell = f"{cf['consistency_pct']:.0f}% ({cf['paired_count']})" if cf["consistency_pct"] is not None else "—"
        table_rows.append(
            f"<tr><td><code>{html.escape(m)}</code></td>"
            f"<td><strong>{_fmt(d['core_avg'])}</strong></td>"
            f"<td>{_fmt(d['ui_avg'])}</td><td>{_fmt(d['logic_avg'])}</td>"
            f"<td>{_fmt(d['web_a11y_avg'])}</td>"
            f"<td>{_fmt(d['efficiency']['score_per_1k_out_tokens'])}</td>"
            f"<td>{t['contract_violation']} / {t['api_hallucination']} / {t['layout_collapse']} / {t['logic_gap']}</td>"
            f"<td>{repair_cell}</td><td>{cf_cell}</td></tr>"
        )

    ir = report["inter_rater"]
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>LLM-Bench Intelligence Dashboard</title>
<style>
  body {{ margin:0; font-family: system-ui, -apple-system, sans-serif; background:#0b0f17; color:#e2e8f0; padding:24px; }}
  .wrap {{ max-width:1180px; margin:0 auto; }}
  h1 {{ margin:0 0 6px; font-size:22px; }}
  .sub {{ color:#94a3b8; font-size:13px; margin-bottom:20px; }}
  .grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(460px,1fr)); gap:16px; margin-bottom:16px; }}
  .card {{ background:#131a26; border:1px solid #243045; border-radius:12px; padding:18px; margin-bottom:16px; }}
  h2 {{ margin:0 0 12px; font-size:15px; color:#f1f5f9; }}
  .legend {{ display:flex; gap:14px; font-size:12px; color:#94a3b8; margin-bottom:8px; }}
  .dot {{ display:inline-block; width:10px; height:10px; border-radius:2px; margin-right:5px; vertical-align:middle; }}
  table {{ width:100%; border-collapse:collapse; font-size:13px; }}
  th, td {{ padding:8px 10px; border-bottom:1px solid #1e293b; text-align:left; }}
  th {{ color:#94a3b8; font-weight:600; font-size:12px; }}
  code {{ font-family: ui-monospace, monospace; font-size:12px; color:#7dd3fc; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>LLM-Bench — Model Intelligence &amp; Behavioral Dashboard</h1>
  <div class="sub">Generated {html.escape(report['generated_at'])} · Models: {len(models)} · Unique Voters: {ir.get('unique_voters', 0)} · Pairwise Votes: {ir.get('total_pairwise_votes', 0)} · Auto-Human Spearman ρ: {_fmt(report.get('auto_vs_human_spearman'), 3)}</div>

  <div class="grid">
    <section class="card">
      <h2>Automated Score Breakdown (Build 20 + UI 30 + Logic 50)</h2>
      <div class="legend">
        <span><i class="dot" style="background:#64748b"></i>Build (20)</span>
        <span><i class="dot" style="background:#38bdf8"></i>UI Craft (30)</span>
        <span><i class="dot" style="background:#34d399"></i>Logic Probes (50)</span>
      </div>
      <svg viewBox="0 0 600 {svg_h}" width="100%">{''.join(bar_rows)}</svg>
    </section>

    <section class="card">
      <h2>UI Craft (/30) vs. Logic Correctness (/50)</h2>
      <svg viewBox="0 0 460 245" width="100%">
        <line x1="55" y1="210" x2="390" y2="210" stroke="#334155"/>
        <line x1="55" y1="25" x2="55" y2="210" stroke="#334155"/>
        <text x="220" y="236" text-anchor="middle" fill="#94a3b8" font-size="11">UI Score (0 → 30)</text>
        <text x="16" y="120" text-anchor="middle" fill="#94a3b8" font-size="11" transform="rotate(-90 16 120)">Logic Score (0 → 50)</text>
        {''.join(scatter_pts)}
      </svg>
    </section>
  </div>

  {elo_svg}

  <section class="card">
    <h2>Behavioral Scorecard</h2>
    <div style="overflow-x:auto;">
      <table>
        <thead>
          <tr>
            <th>Model</th><th>Auto /100</th><th>UI /30</th><th>Logic /50</th><th>Web a11y</th>
            <th>Pts / 1K Tok</th><th>Failures (Contract / Halluc / Layout / LogicGap)</th>
            <th>1-Fix Delta</th><th>CF Consistency</th>
          </tr>
        </thead>
        <tbody>{''.join(table_rows)}</tbody>
      </table>
    </div>
  </section>
</div>
</body>
</html>
"""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate deep behavioral intelligence report & HTML dashboard.")
    parser.add_argument(
        "--rankings",
        type=Path,
        default=None,
        help="Optional path to user_rankings.json or scores.json (defaults to ./user_rankings.json if present)",
    )
    parser.add_argument("--out-json", type=Path, default=OUT_JSON_PATH)
    parser.add_argument("--out-md", type=Path, default=OUT_MD_PATH)
    parser.add_argument("--out-html", type=Path, default=OUT_HTML_PATH)
    args = parser.parse_args(argv)

    report = analyze_all(rankings_path=args.rankings)
    write_json(args.out_json, report)
    md = render_markdown(report)
    args.out_md.parent.mkdir(parents=True, exist_ok=True)
    args.out_md.write_text(md, encoding="utf-8")
    args.out_html.write_text(render_dashboard_html(report), encoding="utf-8")

    print(md)
    print(f"Saved:\n  - {args.out_md}\n  - {args.out_json}\n  - {args.out_html}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
