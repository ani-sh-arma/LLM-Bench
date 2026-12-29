#!/usr/bin/env python3
"""Threaded local review server with per-IP blind ranking persistence in user_rankings.json.

Security & blinding guarantees:
- Static GET only serves `/review/`, `/results/review-data.json`, and `/results/blind-assets/`.
- `.env`, `config/models.json`, `results/blind-map.json`, and `user_rankings.json` are NEVER
  exposed over HTTP.
- `GET /api/rankings` returns ONLY the requesting IP's blind state (blind IDs A/B/C...).
- `POST /api/rankings` saves the requesting IP's blind selections AND resolves them server-side
  against `results/blind-map.json` into `user_rankings.json` in the project root so the
  benchmark owner can inspect every unique IP's choices per real model.
"""

from __future__ import annotations

import argparse
import http.server
import json
import os
import sys
import threading
from collections import defaultdict
from pathlib import Path
from typing import Any

from common import RESULTS_DIR, ROOT_DIR, read_json, utc_now_iso

DEFAULT_RANKINGS_PATH = ROOT_DIR / "user_rankings.json"
BLIND_MAP_PATH = RESULTS_DIR / "blind-map.json"
MAX_BODY_BYTES = 2 * 1024 * 1024  # 2 MiB
AXES = ("adherence", "visual", "responsive", "overall")


def _avg(values: list[float]) -> float | None:
    return round(sum(values) / len(values), 2) if values else None


def _normalize_ip(raw_ip: str) -> str:
    ip = (raw_ip or "").strip()
    if ip.startswith("::ffff:"):
        ip = ip[len("::ffff:") :]
    if ip == "::1":
        return "127.0.0.1"
    return ip or "unknown"


def _resolve_user_choices(
    blind_state: dict[str, Any], blind_prompts: dict[str, dict[str, str]]
) -> tuple[dict[str, Any], dict[str, Any]]:
    """Map one user's blind selections to real model names for server-side storage."""
    choices_by_model: dict[str, dict[str, Any]] = {}
    per_prompt_choices: dict[str, dict[str, Any]] = {}

    def ensure_model(model: str) -> dict[str, Any]:
        if model not in choices_by_model:
            choices_by_model[model] = {
                "prompt_wins": [],
                "prompt_ties": [],
                "prompt_losses": [],
                "prompts": {},
                "pairwise": {"wins": 0, "losses": 0, "ties": 0},
            }
        return choices_by_model[model]

    prompts_data = blind_state.get("prompts") or {}
    if not isinstance(prompts_data, dict):
        return choices_by_model, per_prompt_choices

    for prompt_id, pdata in sorted(prompts_data.items()):
        if not isinstance(pdata, dict):
            continue
        mapping = blind_prompts.get(prompt_id) if isinstance(blind_prompts.get(prompt_id), dict) else {}
        all_models_in_prompt = [m for m in mapping.values() if isinstance(m, str)]

        winner_blind = pdata.get("winner")
        is_tie = winner_blind == "tie"
        winner_model = "tie" if is_tie else (mapping.get(winner_blind) if isinstance(winner_blind, str) else None)
        if is_tie:
            for m in all_models_in_prompt:
                ensure_model(m)["prompt_ties"].append(prompt_id)
                ensure_model(m)["prompts"][prompt_id] = {"outcome": "tie"}
        elif winner_model:
            ensure_model(winner_model)["prompt_wins"].append(prompt_id)
            ensure_model(winner_model)["prompts"][prompt_id] = {"outcome": "win"}
            for m in all_models_in_prompt:
                if m != winner_model:
                    ensure_model(m)["prompt_losses"].append(prompt_id)
                    ensure_model(m)["prompts"][prompt_id] = {"outcome": "loss"}

        scores_by_model: dict[str, Any] = {}
        raw_scores = pdata.get("scores") or {}
        if isinstance(raw_scores, dict):
            for blind_id, entry in raw_scores.items():
                if not isinstance(entry, dict):
                    continue
                model = mapping.get(blind_id)
                if not model:
                    continue
                clean_entry: dict[str, Any] = {}
                for ax in AXES:
                    val = entry.get(ax)
                    if isinstance(val, (int, float)) and val > 0:
                        clean_entry[ax] = int(val)
                note = str(entry.get("notes") or "").strip()
                if note:
                    clean_entry["notes"] = note
                if clean_entry or winner_model == model:
                    scores_by_model[model] = clean_entry
                    m_bucket = ensure_model(model)
                    m_bucket["prompts"][prompt_id] = {
                        **clean_entry,
                        "won_prompt": winner_model == model,
                    }

        if winner_model and prompt_id not in ensure_model(winner_model)["prompts"]:
            ensure_model(winner_model)["prompts"][prompt_id] = {"won_prompt": True}

        resolved_votes: list[dict[str, Any]] = []
        for vote in pdata.get("pairwise_votes") or []:
            if not isinstance(vote, dict):
                continue
            a_blind = vote.get("a")
            b_blind = vote.get("b")
            w_blind = vote.get("winner")
            ma = mapping.get(a_blind) if isinstance(a_blind, str) else None
            mb = mapping.get(b_blind) if isinstance(b_blind, str) else None
            if not ma or not mb:
                continue
            if w_blind == a_blind:
                w_model = ma
                ensure_model(ma)["pairwise"]["wins"] += 1
                ensure_model(mb)["pairwise"]["losses"] += 1
            elif w_blind == b_blind:
                w_model = mb
                ensure_model(mb)["pairwise"]["wins"] += 1
                ensure_model(ma)["pairwise"]["losses"] += 1
            elif w_blind == "tie":
                w_model = "tie"
                ensure_model(ma)["pairwise"]["ties"] += 1
                ensure_model(mb)["pairwise"]["ties"] += 1
            else:
                continue
            resolved_votes.append(
                {
                    "a_model": ma,
                    "b_model": mb,
                    "winner_model": w_model,
                    "at": vote.get("at"),
                }
            )

        if winner_model or scores_by_model or resolved_votes:
            per_prompt_choices[prompt_id] = {
                "winner_blind_id": winner_blind,
                "winner_model": winner_model,
                "models_in_prompt": sorted(set(all_models_in_prompt)),
                "scores_by_model": scores_by_model,
                "pairwise_votes_resolved": resolved_votes,
            }

    return choices_by_model, per_prompt_choices


def _compute_aggregate_by_model(users_by_ip: dict[str, Any]) -> dict[str, Any]:
    agg: dict[str, dict[str, Any]] = defaultdict(
        lambda: {
            "voters": set(),
            "prompt_wins": 0,
            "prompt_ties": 0,
            "prompt_losses": 0,
            "pair_wins": 0,
            "pair_losses": 0,
            "pair_ties": 0,
            "axes": {ax: [] for ax in AXES},
        }
    )

    for ip, udata in users_by_ip.items():
        if not isinstance(udata, dict):
            continue
        by_model = udata.get("choices_by_model") or {}
        if not isinstance(by_model, dict):
            continue
        for model, mdata in by_model.items():
            if not isinstance(mdata, dict):
                continue
            bucket = agg[model]
            bucket["voters"].add(ip)
            bucket["prompt_wins"] += len(mdata.get("prompt_wins") or [])
            bucket["prompt_ties"] += len(mdata.get("prompt_ties") or [])
            bucket["prompt_losses"] += len(mdata.get("prompt_losses") or [])
            pw = mdata.get("pairwise") or {}
            bucket["pair_wins"] += int(pw.get("wins") or 0)
            bucket["pair_losses"] += int(pw.get("losses") or 0)
            bucket["pair_ties"] += int(pw.get("ties") or 0)
            for p_entry in (mdata.get("prompts") or {}).values():
                if not isinstance(p_entry, dict):
                    continue
                for ax in AXES:
                    val = p_entry.get(ax)
                    if isinstance(val, (int, float)) and val > 0:
                        bucket["axes"][ax].append(float(val))

    out: dict[str, Any] = {}
    for model in sorted(agg):
        b = agg[model]
        ax_avgs = {ax: _avg(b["axes"][ax]) for ax in AXES}
        valid = [v for v in ax_avgs.values() if v is not None]
        decided_total = b["prompt_wins"] + b["prompt_ties"] + b["prompt_losses"]
        win_rate_pct = (
            round((b["prompt_wins"] + 0.5 * b["prompt_ties"]) / decided_total * 100.0, 1)
            if decided_total
            else None
        )
        pair_total = b["pair_wins"] + b["pair_losses"] + b["pair_ties"]
        pair_win_pct = (
            round((b["pair_wins"] + 0.5 * b["pair_ties"]) / pair_total * 100.0, 1)
            if pair_total
            else None
        )
        out[model] = {
            "unique_voters": len(b["voters"]),
            "prompt_wins": b["prompt_wins"],
            "prompt_ties": b["prompt_ties"],
            "prompt_losses": b["prompt_losses"],
            "win_rate_pct": win_rate_pct,
            "pair_wins": b["pair_wins"],
            "pair_losses": b["pair_losses"],
            "pair_ties": b["pair_ties"],
            "pair_win_rate_pct": pair_win_pct,
            "avg_adherence": ax_avgs["adherence"],
            "avg_visual": ax_avgs["visual"],
            "avg_responsive": ax_avgs["responsive"],
            "avg_overall": ax_avgs["overall"],
            "composite_avg": _avg(valid),
        }
    return out


class RankingsStore:
    """Thread-safe atomic JSON store for per-IP blind rankings + resolved model choices."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self._lock = threading.Lock()

    def _load_unlocked(self) -> dict[str, Any]:
        existing = read_json(self.path)
        if isinstance(existing, dict) and isinstance(existing.get("users_by_ip"), dict):
            return existing
        return {
            "version": 1,
            "updated_at": None,
            "blind_map_id": None,
            "total_unique_ips": 0,
            "aggregate_by_model": {},
            "users_by_ip": {},
        }

    def _save_unlocked(self, data: dict[str, Any]) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name(f".{self.path.name}.tmp.{os.getpid()}.{threading.get_ident()}")
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.replace(tmp, self.path)

    def get_blind_state(self, ip: str) -> dict[str, Any]:
        blind_map = read_json(BLIND_MAP_PATH)
        current_map_id = blind_map.get("blind_map_id") if isinstance(blind_map, dict) else None
        with self._lock:
            store = self._load_unlocked()
            user = store["users_by_ip"].get(ip)
            if not isinstance(user, dict):
                return {
                    "ok": True,
                    "ip": ip,
                    "blind_map_id": current_map_id,
                    "blind_state": None,
                    "updated_at": None,
                }
            return {
                "ok": True,
                "ip": ip,
                "blind_map_id": current_map_id,
                "blind_state": user.get("blind_state"),
                "updated_at": user.get("updated_at"),
            }

    def save_blind_state(self, ip: str, payload: dict[str, Any]) -> dict[str, Any]:
        prompts_obj = payload.get("prompts")
        if not isinstance(prompts_obj, dict):
            raise ValueError("Payload must include a 'prompts' object.")

        blind_map = read_json(BLIND_MAP_PATH)
        blind_prompts = blind_map.get("prompts") if isinstance(blind_map, dict) else {}
        if not isinstance(blind_prompts, dict):
            blind_prompts = {}
        current_map_id = blind_map.get("blind_map_id") if isinstance(blind_map, dict) else None
        submitted_map_id = payload.get("blind_map_id") or current_map_id

        clean_blind_state = {
            "version": 1,
            "blind_map_id": submitted_map_id,
            "prompts": prompts_obj,
        }
        choices_by_model, per_prompt_choices = _resolve_user_choices(clean_blind_state, blind_prompts)
        now = utc_now_iso()

        with self._lock:
            store = self._load_unlocked()
            prev = store["users_by_ip"].get(ip) if isinstance(store["users_by_ip"].get(ip), dict) else {}
            store["users_by_ip"][ip] = {
                "first_seen_at": prev.get("first_seen_at") or now,
                "updated_at": now,
                "blind_map_id": submitted_map_id,
                "blind_state": clean_blind_state,
                "choices_by_model": choices_by_model,
                "per_prompt_choices": per_prompt_choices,
            }
            store["updated_at"] = now
            store["blind_map_id"] = current_map_id or submitted_map_id
            store["total_unique_ips"] = len(store["users_by_ip"])
            store["aggregate_by_model"] = _compute_aggregate_by_model(store["users_by_ip"])
            self._save_unlocked(store)

        return {
            "ok": True,
            "ip": ip,
            "updated_at": now,
            "saved_prompts": len(prompts_obj),
        }


def make_handler(store: RankingsStore, *, trust_proxy: bool) -> type[http.server.SimpleHTTPRequestHandler]:
    class BlindReviewHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *args: Any, **kwargs: Any) -> None:
            super().__init__(*args, directory=str(ROOT_DIR), **kwargs)

        def _client_ip(self) -> str:
            if trust_proxy:
                xff = self.headers.get("X-Forwarded-For")
                if xff:
                    first = xff.split(",", 1)[0].strip()
                    if first:
                        return _normalize_ip(first)
                xri = self.headers.get("X-Real-IP")
                if xri and xri.strip():
                    return _normalize_ip(xri.strip())
            return _normalize_ip(self.client_address[0] if self.client_address else "")

        def _send_json(self, code: int, body: dict[str, Any]) -> None:
            raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)

        def _is_allowed_static(self, raw_path: str) -> bool:
            norm = os.path.normpath(raw_path)
            return (
                norm in ("/", "/review", "/review/index.html", "/results/review-data.json")
                or norm.startswith("/review/")
                or norm.startswith("/results/blind-assets/")
            )

        def do_GET(self) -> None:
            raw = self.path.split("?", 1)[0].split("#", 1)[0]
            if raw == "/api/rankings":
                self._send_json(200, store.get_blind_state(self._client_ip()))
                return
            if raw in ("", "/"):
                self.send_response(302)
                self.send_header("Location", "/review/")
                self.end_headers()
                return
            if not self._is_allowed_static(raw):
                self.send_error(403, "Forbidden: only /review/ and anonymous blind assets are served.")
                return
            super().do_GET()

        def do_HEAD(self) -> None:
            raw = self.path.split("?", 1)[0].split("#", 1)[0]
            if raw == "/api/rankings":
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                return
            if not self._is_allowed_static(raw):
                self.send_error(403, "Forbidden")
                return
            super().do_HEAD()

        def do_POST(self) -> None:
            raw = self.path.split("?", 1)[0].split("#", 1)[0]
            if raw != "/api/rankings":
                self._send_json(404, {"ok": False, "error": "Not found"})
                return
            try:
                length = int(self.headers.get("Content-Length") or "0")
            except ValueError:
                self._send_json(400, {"ok": False, "error": "Invalid Content-Length"})
                return
            if length <= 0 or length > MAX_BODY_BYTES:
                self._send_json(413, {"ok": False, "error": f"Payload size out of range (max {MAX_BODY_BYTES} bytes)"})
                return
            try:
                body = self.rfile.read(length).decode("utf-8")
                payload = json.loads(body)
                if not isinstance(payload, dict):
                    raise ValueError("Expected JSON object.")
                res = store.save_blind_state(self._client_ip(), payload)
                self._send_json(200, res)
            except ValueError as exc:
                self._send_json(400, {"ok": False, "error": str(exc)})
            except Exception as exc:
                self._send_json(500, {"ok": False, "error": str(exc)})

        def log_message(self, format: str, *args: object) -> None:  # noqa: A002
            pass

    return BlindReviewHandler


def serve(
    *,
    host: str = "127.0.0.1",
    port: int = 8765,
    rankings_file: Path = DEFAULT_RANKINGS_PATH,
    trust_proxy: bool = False,
) -> int:
    store = RankingsStore(rankings_file)
    handler_cls = make_handler(store, trust_proxy=trust_proxy)

    class _ThreadedServer(http.server.ThreadingHTTPServer):
        allow_reuse_address = True
        daemon_threads = True

    with _ThreadedServer((host, port), handler_cls) as httpd:
        display_host = "127.0.0.1" if host == "0.0.0.0" else host
        print(f"Serving blind review UI at http://{display_host}:{port}/review/ (bind={host})")
        print(f"Saving per-IP user choices to: {rankings_file}")
        if host == "0.0.0.0":
            print("LAN/multi-IP mode enabled — each unique visitor IP is stored separately.")
        print("Press Ctrl-C to stop.")
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nStopped.")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Start the blind review server with per-IP JSON persistence.")
    parser.add_argument("--host", default="127.0.0.1", help="Host to bind (use 0.0.0.0 for LAN/multi-IP ranking)")
    parser.add_argument("--port", type=int, default=8765, help="Port to listen on (default: 8765)")
    parser.add_argument(
        "--rankings-file",
        type=Path,
        default=DEFAULT_RANKINGS_PATH,
        help="Path to store per-IP rankings JSON (default: ./user_rankings.json)",
    )
    parser.add_argument(
        "--trust-proxy",
        action="store_true",
        help="Read client IP from X-Forwarded-For / X-Real-IP headers (when behind a reverse proxy)",
    )
    args = parser.parse_args(argv)
    return serve(
        host=args.host,
        port=args.port,
        rankings_file=args.rankings_file,
        trust_proxy=args.trust_proxy,
    )


if __name__ == "__main__":
    raise SystemExit(main())
