#!/usr/bin/env python3
"""Ingest a manual web-UI response into runs/<model>/<prompt>/ using the same extractor as API runs."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from common import load_prompts, save_run_artifact, slugify_check, utc_now_iso


def _read_clipboard() -> str:
    candidates = [
        ["wl-paste", "--no-newline"],
        ["xclip", "-selection", "clipboard", "-o"],
        ["xsel", "--clipboard", "--output"],
        ["pbpaste"],
    ]
    for cmd in candidates:
        if shutil.which(cmd[0]):
            proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
            if proc.returncode == 0:
                return proc.stdout
    raise RuntimeError("No clipboard utility found (tried wl-paste, xclip, xsel, pbpaste). Use --file or stdin.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Save a manual web-UI response for a benchmark prompt.")
    parser.add_argument("model", help="Model slug (e.g. claude-web-opus)")
    parser.add_argument("prompt", help="Prompt ID (e.g. web-01-saas-pricing)")
    src = parser.add_mutually_exclusive_group()
    src.add_argument("--clipboard", action="store_true", help="Read response from system clipboard")
    src.add_argument("--file", type=Path, help="Read response from a file")
    parser.add_argument("--model-id", default=None, help="Display/exact model identifier for metadata")
    parser.add_argument("--notes", default="", help="Optional notes (e.g. web UI mode, reasoning setting)")
    args = parser.parse_args(argv)

    try:
        slugify_check(args.model)
        prompts = load_prompts(prompt_ids=[args.prompt])
        prompt = prompts[0]
        if args.clipboard:
            raw_text = _read_clipboard()
        elif args.file:
            raw_text = args.file.read_text(encoding="utf-8")
        else:
            if sys.stdin.isatty():
                print("Paste response, then press Ctrl-D:", file=sys.stderr)
            raw_text = sys.stdin.read()
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2

    meta = {
        "model_slug": args.model,
        "model_id": args.model_id or args.model,
        "provider": "web-ui",
        "source": "web",
        "prompt_id": prompt.id,
        "category": prompt.category,
        "timestamp_utc": utc_now_iso(),
        "latency_ms": None,
        "usage": {},
        "error": None,
        "notes": args.notes,
    }
    run_dir, extract_ok, note = save_run_artifact(args.model, prompt, raw_text, meta)
    status = "OK" if extract_ok else "EXTRACT FAIL"
    print(f"{args.model}/{prompt.id} -> {status} ({note}) saved to {run_dir}")
    return 0 if extract_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
