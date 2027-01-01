#!/usr/bin/env python3
"""Single-entrypoint CLI for running the UI model benchmark one model at a time."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = ROOT_DIR / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

from common import (  # noqa: E402
    CHECKS_DIR,
    MODELS_CONFIG_PATH,
    MODELS_EXAMPLE_PATH,
    PERTURBATIONS_CHECKS_DIR,
    RUNS_DIR,
    get_model_runner,
    list_run_models,
    load_check_spec,
    load_dotenv,
    load_models_config,
    load_prompts,
    read_json,
)
from run_api import ping_model  # noqa: E402
from run_opencode import get_opencode_version, resolve_opencode_binary  # noqa: E402


def _run_subprocess(cmd: list[str], *, cwd: Path = ROOT_DIR) -> int:
    proc = subprocess.run(cmd, cwd=cwd, check=False)
    return proc.returncode


def cmd_list_prompts(args: argparse.Namespace) -> int:
    prompts = load_prompts(category=args.category, skill=args.skill, suite=args.suite)
    if not prompts:
        print("No prompts found.")
        return 0
    print(f"{'ID':<32} {'CAT':<8} {'DIFF':<7} {'SKILL':<20} {'PROBES':<7} TITLE")
    print("-" * 108)
    for p in prompts:
        chk = load_check_spec(p.id) or {}
        n_probes = len(chk.get("logic_probes") or [])
        print(f"{p.id:<32} {p.category:<8} {p.difficulty:<7} {p.skill:<20} {n_probes:<7} {p.title}")
    print(f"\nTotal: {len(prompts)} prompt(s) (suite={args.suite})")
    return 0


def cmd_list_models(args: argparse.Namespace) -> int:
    cfg_path = getattr(args, "config", None)
    try:
        models = load_models_config(cfg_path)
    except FileNotFoundError:
        print(f"No {MODELS_CONFIG_PATH.relative_to(ROOT_DIR)} found yet. Example profiles in {MODELS_EXAMPLE_PATH.relative_to(ROOT_DIR)}:")
        models = load_models_config(MODELS_EXAMPLE_PATH)
    rf = getattr(args, "runner", "all") or "all"
    print(f"{'SLUG':<26} {'RUNNER':<10} {'PROVIDER':<14} {'API KEY ENV':<20} MODEL")
    print("-" * 102)
    shown = 0
    for slug, cfg in models.items():
        runner = get_model_runner(cfg)
        if rf != "all" and runner != rf:
            continue
        prov = "opencode" if runner == "opencode" else str(cfg.get("provider", "openai-compat"))
        print(f"{slug:<26} {runner:<10} {prov:<14} {str(cfg.get('api_key_env') or '(none)'):<20} {cfg.get('model', '')}")
        shown += 1
    print(f"\nTotal: {shown} model(s)" + (f" (runner={rf})" if rf != "all" else ""))
    return 0


def cmd_prompt(args: argparse.Namespace) -> int:
    prompts = load_prompts(prompt_ids=[args.prompt_id], suite="all")
    sys.stdout.write(prompts[0].body)
    return 0


def cmd_render(args: argparse.Namespace) -> int:
    rc = 0
    if not args.skip_web and args.category in (None, "web"):
        if not shutil.which("node"):
            print("Warning: 'node' not found on PATH; skipping web render.", file=sys.stderr)
            rc = 1
        else:
            cmd = ["node", str(SCRIPTS_DIR / "render_web.mjs")]
            if args.model:
                cmd.extend(["--model", args.model])
            if args.prompts:
                cmd.extend(["--prompt", args.prompts])
            if args.overwrite:
                cmd.append("--overwrite")
            if args.allow_network:
                cmd.append("--allow-network")
            if getattr(args, "web_timeout", None):
                cmd.extend(["--timeout", str(args.web_timeout)])
            print("\n==> Rendering Web outputs...")
            rc = max(rc, _run_subprocess(cmd))

    if not args.skip_flutter and args.category in (None, "flutter"):
        cmd = [sys.executable, str(SCRIPTS_DIR / "render_flutter.py")]
        if args.model:
            cmd.extend(["--model", args.model])
        if args.prompts:
            cmd.extend(["--prompt", args.prompts])
        if args.overwrite:
            cmd.append("--overwrite")
        if args.skip_analyze:
            cmd.append("--skip-analyze")
        if getattr(args, "flutter_timeout", None):
            cmd.extend(["--timeout", str(args.flutter_timeout)])
        print("\n==> Rendering Flutter outputs...")
        rc = max(rc, _run_subprocess(cmd))
    return rc


def cmd_run_all(args: argparse.Namespace) -> int:
    cmd = [sys.executable, str(SCRIPTS_DIR / "run_parallel.py")]
    if args.config:
        cmd.extend(["--config", str(args.config)])
    if getattr(args, "models", None):
        cmd.extend(["--models", args.models])
    if getattr(args, "runner", None) and args.runner != "all":
        cmd.extend(["--runner", args.runner])
    if getattr(args, "max_workers", None):
        cmd.extend(["--max-workers", str(args.max_workers)])
    if getattr(args, "strict_keys", False):
        cmd.append("--strict-keys")
    if getattr(args, "suite", None):
        cmd.extend(["--suite", args.suite])
    if args.category:
        cmd.extend(["--category", args.category])
    if args.skill:
        cmd.extend(["--skill", args.skill])
    if args.prompts:
        cmd.extend(["--prompts", args.prompts])
    if args.limit:
        cmd.extend(["--limit", str(args.limit)])
    if args.overwrite:
        cmd.append("--overwrite")
    if args.delay is not None:
        cmd.extend(["--delay", str(args.delay)])
    if args.timeout is not None:
        cmd.extend(["--timeout", str(args.timeout)])
    if args.retries is not None:
        cmd.extend(["--retries", str(args.retries)])
    if args.no_stream:
        cmd.append("--no-stream")
    if args.dry_run:
        cmd.append("--dry-run")
    if args.only_generate:
        cmd.append("--only-generate")
    if args.skip_web:
        cmd.append("--skip-web")
    if args.skip_flutter:
        cmd.append("--skip-flutter")
    if args.skip_analyze:
        cmd.append("--skip-analyze")
    if args.allow_network:
        cmd.append("--allow-network")
    if getattr(args, "web_timeout", None):
        cmd.extend(["--web-timeout", str(args.web_timeout)])
    if getattr(args, "flutter_timeout", None):
        cmd.extend(["--flutter-timeout", str(args.flutter_timeout)])
    if args.notes:
        cmd.extend(["--notes", args.notes])
    return _run_subprocess(cmd)


def cmd_run(args: argparse.Namespace) -> int:
    if getattr(args, "all", False):
        return cmd_run_all(args)
    if not args.model:
        print("Error: specify a model slug or pass --all (or use `python3 bench.py run-all`).", file=sys.stderr)
        return 2
    gen_cmd = [sys.executable, str(SCRIPTS_DIR / "run_api.py"), args.model]
    if args.config:
        gen_cmd.extend(["--config", str(args.config)])
    if getattr(args, "suite", None):
        gen_cmd.extend(["--suite", args.suite])
    if args.category:
        gen_cmd.extend(["--category", args.category])
    if args.skill:
        gen_cmd.extend(["--skill", args.skill])
    if args.prompts:
        gen_cmd.extend(["--prompts", args.prompts])
    if args.limit:
        gen_cmd.extend(["--limit", str(args.limit)])
    if args.overwrite:
        gen_cmd.append("--overwrite")
    if args.delay is not None:
        gen_cmd.extend(["--delay", str(args.delay)])
    if args.timeout is not None:
        gen_cmd.extend(["--timeout", str(args.timeout)])
    if args.retries is not None:
        gen_cmd.extend(["--retries", str(args.retries)])
    if args.no_stream:
        gen_cmd.append("--no-stream")
    if args.dry_run:
        gen_cmd.append("--dry-run")
    if args.notes:
        gen_cmd.extend(["--notes", args.notes])

    print(f"==> Step 1: Generating outputs for model '{args.model}'...")
    gen_rc = _run_subprocess(gen_cmd)
    if args.dry_run or args.only_generate or gen_rc == 2:
        return gen_rc

    render_rc = cmd_render(args)

    print("\n==> Building summary & blind review bundle...")
    rep_rc = _run_subprocess([sys.executable, str(SCRIPTS_DIR / "build_report.py")])
    return 0 if (gen_rc == 0 and render_rc == 0 and rep_rc == 0) else 1


def cmd_report(args: argparse.Namespace) -> int:
    cmd = [sys.executable, str(SCRIPTS_DIR / "build_report.py"), "--seed", str(args.seed), "--suite", args.suite]
    if args.preserve_existing:
        cmd.append("--preserve-existing")
    if args.reshuffle:
        cmd.append("--reshuffle")
    return _run_subprocess(cmd)


def cmd_repair(args: argparse.Namespace) -> int:
    models = [args.model] if args.model else list_run_models()
    if not models:
        print("Error: no models found under runs/ to repair.", file=sys.stderr)
        return 2
    rf = getattr(args, "runner", "all") or "all"
    if rf != "all" and not args.model:
        try:
            cfg_models = load_models_config(args.config)
            models = [m for m in models if m in cfg_models and get_model_runner(cfg_models[m]) == rf]
        except FileNotFoundError:
            pass
    if not models:
        print(f"Error: no models under runs/ matched runner={rf!r}.", file=sys.stderr)
        return 2
    rc_max = 0
    for m in models:
        cmd = [sys.executable, str(SCRIPTS_DIR / "repair_pass.py"), m, "--threshold", str(args.threshold), "--suite", args.suite]
        if args.config:
            cmd.extend(["--config", str(args.config)])
        if args.category:
            cmd.extend(["--category", args.category])
        if args.prompts:
            cmd.extend(["--prompts", args.prompts])
        if args.overwrite:
            cmd.append("--overwrite")
        if args.delay is not None:
            cmd.extend(["--delay", str(args.delay)])
        if args.timeout is not None:
            cmd.extend(["--timeout", str(args.timeout)])
        if args.retries is not None:
            cmd.extend(["--retries", str(args.retries)])
        if args.no_stream:
            cmd.append("--no-stream")
        if args.dry_run:
            cmd.append("--dry-run")
        if args.skip_render:
            cmd.append("--skip-render")
        rc_max = max(rc_max, _run_subprocess(cmd))
    return rc_max


def cmd_analyze(args: argparse.Namespace) -> int:
    cmd = [sys.executable, str(SCRIPTS_DIR / "analyze_models.py")]
    if args.rankings:
        cmd.extend(["--rankings", str(args.rankings)])
    if args.out_json:
        cmd.extend(["--out-json", str(args.out_json)])
    if args.out_md:
        cmd.extend(["--out-md", str(args.out_md)])
    if args.out_html:
        cmd.extend(["--out-html", str(args.out_html)])
    return _run_subprocess(cmd)


def cmd_score(args: argparse.Namespace) -> int:
    cmd = [sys.executable, str(SCRIPTS_DIR / "score_summary.py"), str(args.scores)]
    if args.blind_map:
        cmd.extend(["--blind-map", str(args.blind_map)])
    if args.out_json:
        cmd.extend(["--out-json", str(args.out_json)])
    if args.out_md:
        cmd.extend(["--out-md", str(args.out_md)])
    return _run_subprocess(cmd)


def cmd_doctor(args: argparse.Namespace) -> int:
    load_dotenv()
    ok_all = True

    def row(label: str, ok: bool, detail: str) -> None:
        nonlocal ok_all
        if not ok:
            ok_all = False
        badge = "OK  " if ok else "MISS"
        print(f"[{badge}] {label:<22} {detail}")

    # 1. Python
    py_ver = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    row("Python 3", sys.version_info >= (3, 10), py_ver)

    # 2. Prompts & check specs
    prompts = load_prompts(suite="core")
    web_n = sum(1 for p in prompts if p.category == "web")
    fl_n = sum(1 for p in prompts if p.category == "flutter")
    row("Core prompts", len(prompts) >= 50, f"{len(prompts)} loaded ({web_n} web, {fl_n} flutter)")
    checks_ok = sum(1 for p in prompts if (CHECKS_DIR / f"{p.id}.json").is_file())
    row("Logic check specs", checks_ok == len(prompts) and len(prompts) >= 50, f"{checks_ok}/{len(prompts)} matching checks/*.json")
    cf_prompts = load_prompts(suite="counterfactual")
    cf_checks_ok = sum(1 for p in cf_prompts if (PERTURBATIONS_CHECKS_DIR / f"{p.id}.json").is_file())
    row("Counterfactual suite", len(cf_prompts) >= 6 and cf_checks_ok == len(cf_prompts), f"{len(cf_prompts)} paired anti-memorization benchmarks ({cf_checks_ok}/{len(cf_prompts)} checks)")

    # 3. Node + Playwright + Chromium
    node_path = shutil.which("node")
    if node_path:
        pw_check = subprocess.run(
            [
                "node",
                "-e",
                (
                    "import('playwright').then(async ({chromium}) => {"
                    "const exe = chromium.executablePath();"
                    "const fs = await import('node:fs');"
                    "console.log(fs.existsSync(exe) ? 'READY:' + exe : 'NO_BROWSER:' + exe);"
                    "}).catch(e => { console.log('NO_PKG:' + e.message); process.exit(1); })"
                ),
            ],
            cwd=ROOT_DIR,
            capture_output=True,
            text=True,
            check=False,
        )
        out = (pw_check.stdout or "").strip()
        if pw_check.returncode == 0 and out.startswith("READY:"):
            row("Web (Playwright)", True, f"Chromium ready ({out[6:]})")
        elif out.startswith("NO_BROWSER:"):
            row("Web (Playwright)", False, "Playwright installed, Chromium missing — run: npm run setup:web")
        else:
            row("Web (Playwright)", False, "Not installed — run: npm run setup:web")
    else:
        row("Web (Playwright)", False, "'node' not found on PATH")

    # 4. Flutter SDK + runner
    fl_path = shutil.which("flutter")
    runner_pub = ROOT_DIR / "flutter_runner" / "pubspec.yaml"
    runner_fonts = ROOT_DIR / "flutter_runner" / "assets" / "fonts" / "Roboto-Regular.ttf"
    if fl_path and runner_pub.is_file() and runner_fonts.is_file():
        row("Flutter runner", True, f"{fl_path} (flutter_runner + Roboto/MaterialIcons ready)")
    elif fl_path:
        row("Flutter runner", False, f"{fl_path} found, runner not initialized — run: ./scripts/setup_flutter.sh")
    else:
        row("Flutter runner", False, "'flutter' not found on PATH")

    # 4b. OpenCode CLI
    oc_bin = resolve_opencode_binary()
    if oc_bin:
        oc_ver = get_opencode_version(oc_bin) or "installed"
        row("OpenCode CLI", True, f"{oc_ver} ({oc_bin})")
    else:
        print(f"[INFO] {'OpenCode CLI':<22} not found on PATH (optional; needed only for runner='opencode')")

    # 5. Config & API keys / runners
    cfg_path = args.config or MODELS_CONFIG_PATH
    if cfg_path.is_file():
        models = load_models_config(cfg_path)
        ready_models = []
        not_ready = []
        for slug, cfg in models.items():
            runner = get_model_runner(cfg)
            env_name = cfg.get("api_key_env")
            if runner == "opencode" and not resolve_opencode_binary(cfg):
                not_ready.append(f"{slug} (opencode missing)")
            elif env_name and not os.environ.get(str(env_name)):
                not_ready.append(f"{slug} ({env_name})")
            else:
                ready_models.append(f"{slug}[{runner}]")
        row("Models config", True, f"{cfg_path.relative_to(ROOT_DIR) if cfg_path.is_relative_to(ROOT_DIR) else cfg_path} ({len(models)} profiles)")
        print(f"       Ready to run ({len(ready_models)}): {', '.join(ready_models) if ready_models else 'none'}")
        if not_ready:
            print(f"       Not ready ({len(not_ready)}):    {', '.join(not_ready)}")
    else:
        row(
            "Models config",
            False,
            "config/models.json missing — run: cp config/models.example.json config/models.json",
        )

    # 6. Optional live API ping
    if args.ping:
        print(f"\nPinging '{args.ping}'...")
        ping_ok, detail = ping_model(args.ping, config_path=args.config)
        row(f"Ping {args.ping}", ping_ok, detail)

    return 0 if ok_all else 1


def cmd_status(_args: argparse.Namespace) -> int:
    prompts = load_prompts()
    models = list_run_models()
    if not models:
        print("No runs yet. Run: python3 bench.py run <model-slug>")
        return 0
    print(f"{'MODEL':<26} {'GEN':<8} {'RENDERED':<10} {'AVG /100':<10} {'UI /30':<8} {'LOGIC /50':<10} MISSING")
    print("-" * 102)
    for model in models:
        gen = ren = 0
        totals: list[int] = []
        uis: list[int] = []
        logics: list[int] = []
        missing: list[str] = []
        for p in prompts:
            rdir = RUNS_DIR / model / p.id
            meta = read_json(rdir / "meta.json")
            if not isinstance(meta, dict) or not meta.get("extract_ok"):
                missing.append(p.id.split("-", 2)[0] + "-" + p.id.split("-", 2)[1])
                continue
            gen += 1
            rep = read_json(rdir / ("web-report.json" if p.category == "web" else "flutter-report.json"))
            if isinstance(rep, dict) and rep.get("ok"):
                ren += 1
            if isinstance(rep, dict) and isinstance(rep.get("scores"), dict):
                totals.append(int(rep["scores"].get("total", 0)))
                uis.append(int(rep["scores"].get("ui", 0)))
                logics.append(int(rep["scores"].get("logic", 0)))
        avg_t = f"{sum(totals)/len(totals):.1f}" if totals else "—"
        avg_u = f"{sum(uis)/len(uis):.1f}" if uis else "—"
        avg_l = f"{sum(logics)/len(logics):.1f}" if logics else "—"
        miss_str = ", ".join(missing[:6]) + (f" (+{len(missing)-6})" if len(missing) > 6 else "") if missing else "none"
        print(f"{model:<26} {gen}/{len(prompts):<6} {ren}/{len(prompts):<8} {avg_t:<10} {avg_u:<8} {avg_l:<10} {miss_str}")
    return 0


def cmd_serve(args: argparse.Namespace) -> int:
    cmd = [
        sys.executable,
        str(SCRIPTS_DIR / "review_server.py"),
        "--host",
        args.host,
        "--port",
        str(args.port),
    ]
    if args.rankings_file:
        cmd.extend(["--rankings-file", str(args.rankings_file)])
    if args.trust_proxy:
        cmd.append("--trust-proxy")
    return _run_subprocess(cmd)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="bench.py",
        description="UI + Logic model benchmark CLI (Web HTML/CSS + Flutter), supporting single or concurrent multi-model runs.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_lp = sub.add_parser("list-prompts", help="List all benchmark scenarios")
    p_lp.add_argument("--suite", choices=["core", "counterfactual", "all"], default="core")
    p_lp.add_argument("--category", choices=["web", "flutter"], default=None)
    p_lp.add_argument("--skill", default=None, help="Filter by skill tag")
    p_lp.set_defaults(func=cmd_list_prompts)

    p_lm = sub.add_parser("list-models", help="List configured model profiles and their runners")
    p_lm.add_argument("--config", type=Path, default=None)
    p_lm.add_argument("--runner", choices=["all", "api", "opencode"], default="all", help="Filter by runner")
    p_lm.set_defaults(func=cmd_list_models)

    p_pr = sub.add_parser("prompt", help="Print a clean prompt (no frontmatter) for copy-paste")
    p_pr.add_argument("prompt_id", help="Prompt ID (e.g. web-01-saas-pricing)")
    p_pr.set_defaults(func=cmd_prompt)

    p_run = sub.add_parser("run", help="Run one model (or --all concurrently) end-to-end")
    p_run.add_argument("model", nargs="?", default=None, help="Model slug from config/models.json (omit with --all)")
    p_run.add_argument("--all", action="store_true", help="Run all configured models concurrently with live logs")
    p_run.add_argument("--models", default=None, help="Comma-separated models when using --all")
    p_run.add_argument("--runner", choices=["all", "api", "opencode"], default="all", help="Filter runner when using --all")
    p_run.add_argument("--max-workers", type=int, default=0, help="Max concurrent model workers (0 = all)")
    p_run.add_argument("--strict-keys", action="store_true", help="Fail instead of skipping models without API keys")
    p_run.add_argument("--config", type=Path, default=None)
    p_run.add_argument("--suite", choices=["core", "counterfactual", "all"], default="core")
    p_run.add_argument("--category", choices=["web", "flutter"], default=None)
    p_run.add_argument("--skill", default=None, help="Run only prompts matching a skill tag")
    p_run.add_argument("--prompts", default=None, help="Comma-separated prompt IDs")
    p_run.add_argument("--limit", type=int, default=None, help="Run at most N matching prompts")
    p_run.add_argument("--overwrite", action="store_true")
    p_run.add_argument("--delay", type=float, default=1.5)
    p_run.add_argument("--timeout", type=int, default=300)
    p_run.add_argument("--retries", type=int, default=2)
    p_run.add_argument("--no-stream", action="store_true", help="Disable SSE streaming for openai-compat providers")
    p_run.add_argument("--dry-run", action="store_true")
    p_run.add_argument("--only-generate", action="store_true", help="Skip rendering and report generation")
    p_run.add_argument("--skip-web", action="store_true")
    p_run.add_argument("--skip-flutter", action="store_true")
    p_run.add_argument("--skip-analyze", action="store_true")
    p_run.add_argument("--allow-network", action="store_true")
    p_run.add_argument("--web-timeout", type=int, default=None, help="Playwright timeout in ms (default: 30000)")
    p_run.add_argument("--flutter-timeout", type=int, default=None, help="Flutter timeout in s (default: 120)")
    p_run.add_argument("--notes", default="")
    p_run.set_defaults(func=cmd_run)

    p_rall = sub.add_parser("run-all", help="Run all models in config/models.json concurrently with live simultaneous logs")
    p_rall.add_argument("--config", type=Path, default=None)
    p_rall.add_argument("--models", default=None, help="Optional comma-separated subset of model slugs")
    p_rall.add_argument("--runner", choices=["all", "api", "opencode"], default="all", help="Run only models configured for this runner (e.g. opencode or api)")
    p_rall.add_argument("--max-workers", type=int, default=0, help="Max concurrent model workers (0 = all)")
    p_rall.add_argument("--strict-keys", action="store_true", help="Fail instead of skipping models without API keys")
    p_rall.add_argument("--suite", choices=["core", "counterfactual", "all"], default="core")
    p_rall.add_argument("--category", choices=["web", "flutter"], default=None)
    p_rall.add_argument("--skill", default=None, help="Run only prompts matching a skill tag")
    p_rall.add_argument("--prompts", default=None, help="Comma-separated prompt IDs")
    p_rall.add_argument("--limit", type=int, default=None, help="Run at most N matching prompts per model")
    p_rall.add_argument("--overwrite", action="store_true")
    p_rall.add_argument("--delay", type=float, default=1.5)
    p_rall.add_argument("--timeout", type=int, default=300)
    p_rall.add_argument("--retries", type=int, default=2)
    p_rall.add_argument("--no-stream", action="store_true")
    p_rall.add_argument("--dry-run", action="store_true")
    p_rall.add_argument("--only-generate", action="store_true")
    p_rall.add_argument("--skip-web", action="store_true")
    p_rall.add_argument("--skip-flutter", action="store_true")
    p_rall.add_argument("--skip-analyze", action="store_true")
    p_rall.add_argument("--allow-network", action="store_true")
    p_rall.add_argument("--web-timeout", type=int, default=None)
    p_rall.add_argument("--flutter-timeout", type=int, default=None)
    p_rall.add_argument("--notes", default="")
    p_rall.set_defaults(func=cmd_run_all)

    p_ren = sub.add_parser("render", help="Render existing generated artifacts (all models or one)")
    p_ren.add_argument("model", nargs="?", default=None, help="Optional model slug")
    p_ren.add_argument("--category", choices=["web", "flutter"], default=None)
    p_ren.add_argument("--prompts", default=None, help="Comma-separated prompt IDs")
    p_ren.add_argument("--overwrite", action="store_true")
    p_ren.add_argument("--skip-web", action="store_true")
    p_ren.add_argument("--skip-flutter", action="store_true")
    p_ren.add_argument("--skip-analyze", action="store_true")
    p_ren.add_argument("--allow-network", action="store_true")
    p_ren.add_argument("--web-timeout", type=int, default=None, help="Playwright timeout in ms (default: 30000)")
    p_ren.add_argument("--flutter-timeout", type=int, default=None, help="Flutter command timeout in seconds (default: 120)")
    p_ren.set_defaults(func=cmd_render)

    p_rep = sub.add_parser("report", help="Rebuild summary.md, blind-map.json, and review-data.json")
    p_rep.add_argument("--seed", type=int, default=42)
    p_rep.add_argument("--suite", choices=["auto", "core", "counterfactual", "all"], default="auto")
    p_rep.add_argument("--preserve-existing", action="store_true", help="Keep prior blind IDs instead of re-shuffling all models")
    p_rep.add_argument("--reshuffle", action="store_true", help="Re-shuffle all models per prompt from --seed (default)")
    p_rep.set_defaults(func=cmd_report)

    p_fix = sub.add_parser("repair", help="Run Pass@1 + 1-Fix self-correction evaluation on sub-threshold runs")
    p_fix.add_argument("model", nargs="?", default=None, help="Model slug (omit to repair all models under runs/)")
    p_fix.add_argument("--config", type=Path, default=None)
    p_fix.add_argument("--runner", choices=["all", "api", "opencode"], default="all", help="Filter by runner when repairing all models")
    p_fix.add_argument("--suite", choices=["core", "counterfactual", "all"], default="all")
    p_fix.add_argument("--category", choices=["web", "flutter"], default=None)
    p_fix.add_argument("--prompts", default=None, help="Comma-separated prompt IDs")
    p_fix.add_argument("--threshold", type=int, default=95, help="Repair prompts scoring below this (default: 95)")
    p_fix.add_argument("--overwrite", action="store_true")
    p_fix.add_argument("--delay", type=float, default=1.5)
    p_fix.add_argument("--timeout", type=int, default=300)
    p_fix.add_argument("--retries", type=int, default=2)
    p_fix.add_argument("--no-stream", action="store_true")
    p_fix.add_argument("--dry-run", action="store_true")
    p_fix.add_argument("--skip-render", action="store_true")
    p_fix.set_defaults(func=cmd_repair)

    p_ana = sub.add_parser("analyze", help="Generate deep intelligence report (BT Elo, taxonomy, efficiency, dashboard.html)")
    p_ana.add_argument("--rankings", type=Path, default=None, help="Optional user_rankings.json or scores.json")
    p_ana.add_argument("--out-json", type=Path, default=None)
    p_ana.add_argument("--out-md", type=Path, default=None)
    p_ana.add_argument("--out-html", type=Path, default=None)
    p_ana.set_defaults(func=cmd_analyze)

    p_sc = sub.add_parser("score", help="Unblind an exported scores.json and print rankings")
    p_sc.add_argument("scores", type=Path, help="Path to scores.json")
    p_sc.add_argument("--blind-map", type=Path, default=None, help="Path to blind-map.json")
    p_sc.add_argument("--out-json", type=Path, default=None, help="Output JSON path")
    p_sc.add_argument("--out-md", type=Path, default=None, help="Output Markdown path")
    p_sc.set_defaults(func=cmd_score)

    p_st = sub.add_parser("status", help="Show progress across all recorded model runs")
    p_st.set_defaults(func=cmd_status)

    p_doc = sub.add_parser("doctor", help="Check setup (Playwright, Flutter, API keys) and optionally ping a model")
    p_doc.add_argument("--config", type=Path, default=None, help="Path to models.json")
    p_doc.add_argument("--ping", metavar="MODEL", default=None, help="Send a tiny live test call to verify a model profile")
    p_doc.set_defaults(func=cmd_doctor)

    p_sv = sub.add_parser("serve", help="Start local HTTP server for blind review with per-IP JSON storage")
    p_sv.add_argument("--host", default="127.0.0.1", help="Host to bind (use 0.0.0.0 for LAN/multi-IP ranking)")
    p_sv.add_argument("--port", type=int, default=8765)
    p_sv.add_argument(
        "--rankings-file",
        type=Path,
        default=None,
        help="Path to store per-IP rankings JSON (default: ./user_rankings.json)",
    )
    p_sv.add_argument(
        "--trust-proxy",
        action="store_true",
        help="Read client IP from X-Forwarded-For / X-Real-IP headers",
    )
    p_sv.set_defaults(func=cmd_serve)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
