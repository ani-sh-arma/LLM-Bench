#!/usr/bin/env python3
"""Unblind exported scores.json using results/blind-map.json and produce final rankings."""

from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path
from typing import Any

from common import RESULTS_DIR, load_prompts, read_json, utc_now_iso, write_json

DEFAULT_BLIND_MAP = RESULTS_DIR / "blind-map.json"
DEFAULT_SUMMARY_JSON = RESULTS_DIR / "summary.json"
DEFAULT_OUT_JSON = RESULTS_DIR / "final-rankings.json"
DEFAULT_OUT_MD = RESULTS_DIR / "final-rankings.md"
AXES = ("adherence", "visual", "responsive", "overall")


def _avg(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 2) if values else None


def _fmt(val: float | None) -> str:
    return f"{val:.2f}" if val is not None else "—"


def _iter_user_submissions(scores_data: dict[str, Any]) -> list[tuple[str, dict[str, Any], str | None]]:
    """Support both single-user scores.json and multi-IP user_rankings.json."""
    users_by_ip = scores_data.get("users_by_ip")
    if isinstance(users_by_ip, dict):
        subs: list[tuple[str, dict[str, Any], str | None]] = []
        for ip, udata in sorted(users_by_ip.items()):
            if not isinstance(udata, dict):
                continue
            bstate = udata.get("blind_state")
            if isinstance(bstate, dict) and isinstance(bstate.get("prompts"), dict):
                subs.append((ip, bstate["prompts"], bstate.get("blind_map_id") or udata.get("blind_map_id")))
        return subs
    prompts_obj = scores_data.get("prompts")
    if isinstance(prompts_obj, dict):
        return [("local", prompts_obj, scores_data.get("blind_map_id"))]
    return []


def compute_rankings(scores_path: Path, blind_map_path: Path) -> dict[str, Any]:
    scores_data = read_json(scores_path)
    blind_data = read_json(blind_map_path)
    if not isinstance(scores_data, dict):
        raise FileNotFoundError(f"Could not read scores JSON at {scores_path}")
    if not isinstance(blind_data, dict):
        raise FileNotFoundError(f"Could not read blind map JSON at {blind_map_path}")

    blind_map_id = blind_data.get("blind_map_id")
    submissions = _iter_user_submissions(scores_data)
    if not submissions:
        scores_map_id = scores_data.get("blind_map_id")
        if scores_map_id and blind_map_id and scores_map_id != blind_map_id:
            raise ValueError(
                f"Blind-map mismatch: scores file was recorded against blind_map_id={scores_map_id!r}, "
                f"but {blind_map_path} has blind_map_id={blind_map_id!r}."
            )

    prompts_by_id = {p.id: p for p in load_prompts()}
    blind_prompts = blind_data.get("prompts") or {}

    stats: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "axes": {a: [] for a in AXES},
            "web_overall": [],
            "flutter_overall": [],
            "prompt_wins": 0,
            "prompt_ties": 0,
            "prompt_losses": 0,
            "pair_wins": 0,
            "pair_losses": 0,
            "pair_ties": 0,
            "scored_prompts": 0,
            "voters": set(),
            "notes": [],
        }
    )

    per_prompt_results: dict[str, dict[str, Any]] = {}

    for voter_id, scored_prompts, sub_map_id in submissions:
        if sub_map_id and blind_map_id and sub_map_id != blind_map_id:
            raise ValueError(
                f"Blind-map mismatch for voter {voter_id!r}: recorded against blind_map_id={sub_map_id!r}, "
                f"but {blind_map_path} has blind_map_id={blind_map_id!r}. "
                "Pass the matching --blind-map or re-score against the current review-data.json."
            )

        for prompt_id, pdata in scored_prompts.items():
            if not isinstance(pdata, dict):
                continue
            mapping = blind_prompts.get(prompt_id) or {}
            cat = prompts_by_id[prompt_id].category if prompt_id in prompts_by_id else "unknown"

            winner_blind = pdata.get("winner")
            all_models_here = [m for m in mapping.values() if isinstance(m, str)]
            if winner_blind == "tie":
                winner_model = "tie"
                for m in all_models_here:
                    stats[m]["prompt_ties"] += 1
                    stats[m]["voters"].add(voter_id)
            else:
                winner_model = mapping.get(winner_blind) if winner_blind else None
                if winner_model:
                    stats[winner_model]["prompt_wins"] += 1
                    stats[winner_model]["voters"].add(voter_id)
                    for m in all_models_here:
                        if m != winner_model:
                            stats[m]["prompt_losses"] += 1
                            stats[m]["voters"].add(voter_id)

            unblinded_scores: dict[str, Any] = {}
            for blind_id, entry in (pdata.get("scores") or {}).items():
                model = mapping.get(blind_id)
                if not model or not isinstance(entry, dict):
                    continue
                unblinded_scores[model] = entry
                has_any = False
                for axis in AXES:
                    val = entry.get(axis)
                    if isinstance(val, (int, float)) and val > 0:
                        stats[model]["axes"][axis].append(float(val))
                        has_any = True
                if has_any:
                    stats[model]["scored_prompts"] += 1
                    stats[model]["voters"].add(voter_id)
                overall = entry.get("overall")
                if isinstance(overall, (int, float)) and overall > 0:
                    if cat == "web":
                        stats[model]["web_overall"].append(float(overall))
                    elif cat == "flutter":
                        stats[model]["flutter_overall"].append(float(overall))
                note = str(entry.get("notes") or "").strip()
                if note:
                    stats[model]["notes"].append({"voter": voter_id, "prompt_id": prompt_id, "note": note})

            for vote in pdata.get("pairwise_votes") or []:
                if not isinstance(vote, dict):
                    continue
                ma = mapping.get(vote.get("a"))
                mb = mapping.get(vote.get("b"))
                w = vote.get("winner")
                if not ma or not mb:
                    continue
                stats[ma]["voters"].add(voter_id)
                stats[mb]["voters"].add(voter_id)
                if w == vote.get("a"):
                    stats[ma]["pair_wins"] += 1
                    stats[mb]["pair_losses"] += 1
                elif w == vote.get("b"):
                    stats[mb]["pair_wins"] += 1
                    stats[ma]["pair_losses"] += 1
                elif w == "tie":
                    stats[ma]["pair_ties"] += 1
                    stats[mb]["pair_ties"] += 1

            p_res = per_prompt_results.setdefault(
                prompt_id, {"category": cat, "winner": None, "winners_by_voter": {}, "scores": {}}
            )
            if winner_model:
                p_res["winners_by_voter"][voter_id] = winner_model
                p_res["winner"] = winner_model
            if unblinded_scores:
                p_res["scores"][voter_id] = unblinded_scores

    summary_data = read_json(DEFAULT_SUMMARY_JSON)
    auto_models = summary_data.get("models") if isinstance(summary_data, dict) else {}

    leaderboard: list[dict[str, Any]] = []
    for model, s in stats.items():
        axis_avgs = {a: _avg(s["axes"][a]) for a in AXES}
        valid_avgs = [v for v in axis_avgs.values() if v is not None]
        composite = _avg(valid_avgs)
        decided = s["prompt_wins"] + s["prompt_ties"] + s["prompt_losses"]
        win_rate = round((s["prompt_wins"] + 0.5 * s["prompt_ties"]) / decided * 100, 1) if decided else None
        pair_total = s["pair_wins"] + s["pair_losses"] + s["pair_ties"]
        pair_win_rate = round((s["pair_wins"] + 0.5 * s["pair_ties"]) / pair_total * 100, 1) if pair_total else None
        auto_m = auto_models.get(model) if isinstance(auto_models, dict) else None
        leaderboard.append(
            {
                "model": model,
                "unique_voters": len(s["voters"]),
                "scored_prompts": s["scored_prompts"],
                "auto_total_avg": auto_m.get("avg_total") if isinstance(auto_m, dict) else None,
                "auto_ui_avg": auto_m.get("avg_ui") if isinstance(auto_m, dict) else None,
                "auto_logic_avg": auto_m.get("avg_logic") if isinstance(auto_m, dict) else None,
                "prompt_wins": s["prompt_wins"],
                "prompt_ties": s["prompt_ties"],
                "prompt_losses": s["prompt_losses"],
                "win_rate_pct": win_rate,
                "pair_wins": s["pair_wins"],
                "pair_losses": s["pair_losses"],
                "pair_ties": s["pair_ties"],
                "pair_win_rate_pct": pair_win_rate,
                "composite_avg": composite,
                "overall_avg": axis_avgs["overall"],
                "adherence_avg": axis_avgs["adherence"],
                "visual_avg": axis_avgs["visual"],
                "responsive_avg": axis_avgs["responsive"],
                "web_overall_avg": _avg(s["web_overall"]),
                "flutter_overall_avg": _avg(s["flutter_overall"]),
                "notes": s["notes"],
            }
        )

    leaderboard.sort(
        key=lambda r: (
            r["win_rate_pct"] if r["win_rate_pct"] is not None else -1.0,
            r["prompt_wins"],
            r["composite_avg"] if r["composite_avg"] is not None else -1.0,
        ),
        reverse=True,
    )

    return {
        "generated_at": utc_now_iso(),
        "scores_file": str(scores_path),
        "blind_map_file": str(blind_map_path),
        "unique_voters": len(submissions),
        "leaderboard": leaderboard,
        "per_prompt": per_prompt_results,
    }


def render_markdown(data: dict[str, Any]) -> str:
    lb = data["leaderboard"]
    lines = [
        "# UI Model Benchmark — Final Unblinded Rankings",
        "",
        f"Generated: `{data['generated_at']}` · Ranked models: {len(lb)} · Unique voters: {data.get('unique_voters', 1)}",
        "",
    ]
    if not lb:
        lines.append("_No scores found in the exported file._")
        return "\n".join(lines) + "\n"

    lines.extend(
        [
            "| Rank | Model | Win Rate | Wins | Ties | Losses | Auto (/100) | Auto UI (/30) | Auto Logic (/50) |",
            "|---:|---|---:|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for rank, r in enumerate(lb, start=1):
        wr = f"**{r['win_rate_pct']:.1f}%**" if r.get("win_rate_pct") is not None else "—"
        auto_tot = f"{r['auto_total_avg']:.1f}" if r.get("auto_total_avg") is not None else "—"
        auto_ui = f"{r['auto_ui_avg']:.1f}" if r.get("auto_ui_avg") is not None else "—"
        auto_lg = f"{r['auto_logic_avg']:.1f}" if r.get("auto_logic_avg") is not None else "—"
        lines.append(
            f"| {rank} | `{r['model']}` | {wr} | {r['prompt_wins']} | {r['prompt_ties']} | {r['prompt_losses']} | "
            f"**{auto_tot}** | {auto_ui} | {auto_lg} |"
        )

    lines.extend(["", "## Per-Prompt Winners", ""])
    for prompt_id in sorted(data["per_prompt"]):
        w = data["per_prompt"][prompt_id].get("winner")
        lines.append(f"- `{prompt_id}`: `{w}`" if w else f"- `{prompt_id}`: _(no winner picked)_")

    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Unblind scores.json and output final rankings.")
    parser.add_argument("scores", type=Path, help="Path to exported scores.json from review/index.html")
    parser.add_argument("--blind-map", type=Path, default=DEFAULT_BLIND_MAP, help="Path to results/blind-map.json")
    parser.add_argument("--out-json", type=Path, default=DEFAULT_OUT_JSON, help="Output JSON path")
    parser.add_argument("--out-md", type=Path, default=DEFAULT_OUT_MD, help="Output Markdown path")
    args = parser.parse_args(argv)

    try:
        data = compute_rankings(args.scores, args.blind_map)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    write_json(args.out_json, data)
    md = render_markdown(data)
    args.out_md.parent.mkdir(parents=True, exist_ok=True)
    args.out_md.write_text(md, encoding="utf-8")

    print(md)
    print(f"Saved: {args.out_md} and {args.out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
