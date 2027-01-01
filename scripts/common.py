#!/usr/bin/env python3
"""Shared helpers for the UI model benchmark harness (Python 3 stdlib only)."""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
PROMPTS_DIR = ROOT_DIR / "prompts"
CHECKS_DIR = ROOT_DIR / "checks"
PERTURBATIONS_PROMPTS_DIR = ROOT_DIR / "perturbations" / "prompts"
PERTURBATIONS_CHECKS_DIR = ROOT_DIR / "perturbations" / "checks"
CONFIG_DIR = ROOT_DIR / "config"
RUNS_DIR = ROOT_DIR / "runs"
RESULTS_DIR = ROOT_DIR / "results"
SCRIPTS_DIR = ROOT_DIR / "scripts"
REVIEW_DIR = ROOT_DIR / "review"

MODELS_CONFIG_PATH = CONFIG_DIR / "models.json"
MODELS_EXAMPLE_PATH = CONFIG_DIR / "models.example.json"

WEB_VIEWPORTS = ["desktop", "desktop-full", "mobile", "mobile-full"]
FLUTTER_VIEWPORTS = ["phone", "tablet"]


@dataclass(frozen=True)
class PromptSpec:
    id: str
    title: str
    category: str
    skill: str
    difficulty: str
    expected_file: str
    code_lang: str
    body: str
    path: Path
    suite: str = "core"
    base_id: str | None = None

    @property
    def viewports(self) -> list[str]:
        return WEB_VIEWPORTS if self.category == "web" else FLUTTER_VIEWPORTS


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


def load_dotenv(env_path: Path | None = None) -> None:
    """Load simple KEY=VALUE lines from .env without overriding existing env vars."""
    path = env_path or (ROOT_DIR / ".env")
    if not path.is_file():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        if line.startswith("export "):
            line = line[len("export ") :].strip()
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if not key or key in os.environ:
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in ("'", '"'):
            value = value[1:-1]
        if value:
            os.environ[key] = value


def parse_frontmatter(text: str, path: Path) -> tuple[dict[str, str], str]:
    """Parse flat key: value YAML-like frontmatter delimited by ---."""
    normalized = text.replace("\r\n", "\n")
    if not normalized.startswith("---\n"):
        raise ValueError(f"Prompt {path} is missing opening '---' frontmatter delimiter.")
    end_idx = normalized.find("\n---\n", 4)
    if end_idx == -1:
        raise ValueError(f"Prompt {path} is missing closing '---' frontmatter delimiter.")
    header = normalized[4:end_idx]
    body = normalized[end_idx + 5 :].strip() + "\n"
    meta: dict[str, str] = {}
    for line_no, raw_line in enumerate(header.splitlines(), start=2):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(f"Malformed frontmatter in {path}:{line_no}: {raw_line!r}")
        key, val = line.split(":", 1)
        key = key.strip()
        val = val.strip()
        if len(val) >= 2 and val[0] == val[-1] and val[0] in ("'", '"'):
            val = val[1:-1]
        meta[key] = val
    return meta, body


def load_prompts(
    category: str | None = None,
    prompt_ids: list[str] | None = None,
    skill: str | None = None,
    limit: int | None = None,
    suite: str = "core",
) -> list[PromptSpec]:
    """Load and filter prompt specs from prompts/*.md and/or perturbations/prompts/*.md."""
    suite_norm = (suite or "core").lower()
    dirs: list[tuple[str, Path]] = []
    if suite_norm in ("core", "all") and PROMPTS_DIR.is_dir():
        dirs.append(("core", PROMPTS_DIR))
    if suite_norm in ("counterfactual", "all") and PERTURBATIONS_PROMPTS_DIR.is_dir():
        dirs.append(("counterfactual", PERTURBATIONS_PROMPTS_DIR))
    if not dirs:
        return []

    specs: list[PromptSpec] = []
    required = ("id", "title", "category", "skill", "difficulty", "expected_file", "code_lang")
    for suite_name, directory in dirs:
        for path in sorted(directory.glob("*.md")):
            meta, body = parse_frontmatter(path.read_text(encoding="utf-8"), path)
            missing = [k for k in required if not meta.get(k)]
            if missing:
                raise ValueError(f"Prompt {path} missing frontmatter keys: {', '.join(missing)}")
            specs.append(
                PromptSpec(
                    id=meta["id"],
                    title=meta["title"],
                    category=meta["category"].lower(),
                    skill=meta["skill"],
                    difficulty=meta["difficulty"].lower(),
                    expected_file=meta["expected_file"],
                    code_lang=meta["code_lang"].lower(),
                    body=body,
                    path=path,
                    suite=suite_name,
                    base_id=meta.get("base_id") or None,
                )
            )
    if category:
        cat = category.lower()
        specs = [s for s in specs if s.category == cat]
    if skill:
        sk = skill.lower()
        specs = [s for s in specs if s.skill.lower() == sk]
    if prompt_ids:
        wanted = [p.strip() for p in prompt_ids if p.strip()]
        by_id = {s.id: s for s in specs}
        unknown = [p for p in wanted if p not in by_id]
        if unknown:
            raise ValueError(f"Unknown prompt id(s): {', '.join(unknown)}")
        specs = [by_id[p] for p in wanted]
    if limit is not None and limit > 0:
        specs = specs[:limit]
    return specs


def load_check_spec(prompt_id: str) -> dict[str, Any] | None:
    """Load quantifiable check spec from checks/ or perturbations/checks/ if present."""
    for directory in (CHECKS_DIR, PERTURBATIONS_CHECKS_DIR):
        data = read_json(directory / f"{prompt_id}.json")
        if isinstance(data, dict):
            return data
    return None


SUPPORTED_RUNNERS = ("api", "opencode")


def get_model_runner(profile: dict[str, Any]) -> str:
    """Resolve where a model should run from ('api' or 'opencode')."""
    runner = str(profile.get("runner") or "").strip().lower()
    if runner:
        if runner not in SUPPORTED_RUNNERS:
            raise ValueError(
                f"Unsupported runner {runner!r}. Expected one of: {', '.join(SUPPORTED_RUNNERS)}."
            )
        return runner
    # Backwards-compatible inference if 'runner' was omitted in an older models.json
    provider = str(profile.get("provider") or "").strip().lower()
    if provider == "opencode":
        return "opencode"
    return "api"


def load_models_config(config_path: Path | None = None) -> dict[str, dict[str, Any]]:
    path = config_path or MODELS_CONFIG_PATH
    if not path.is_file():
        raise FileNotFoundError(
            f"Models config not found at {path}. "
            f"Copy {MODELS_EXAMPLE_PATH.relative_to(ROOT_DIR)} to {MODELS_CONFIG_PATH.relative_to(ROOT_DIR)} first."
        )
    data = json.loads(path.read_text(encoding="utf-8"))
    models = data.get("models")
    if not isinstance(models, dict):
        raise ValueError(f"Invalid models config at {path}: expected top-level 'models' object.")
    return models


_THINK_PAIR_RE = re.compile(r"<(think|thought)>(.*?)</\1>", re.DOTALL | re.IGNORECASE)
_FENCE_RE = re.compile(
    r"(^|\n)(?P<fence>`{3,})([a-zA-Z0-9_+-]*)[ \t]*\n(.*?)\n(?P=fence)(?=[ \t]*(?:\n|$))",
    re.DOTALL,
)
_OPEN_FENCE_RE = re.compile(r"(^|\n)`{3,}([a-zA-Z0-9_+-]*)[ \t]*\n")


def strip_thinking_blocks(raw_text: str) -> tuple[str, str]:
    """Strip inline <think>...</think> or <thought>...</thought> reasoning blocks.

    Returns (visible_answer, extracted_reasoning). Also handles server-injected
    opening <think> tags where only a closing </think> appears in the completion.
    """
    text = raw_text.replace("\r\n", "\n")
    thoughts: list[str] = []

    def _collect(match: re.Match[str]) -> str:
        inner = match.group(2).strip()
        if inner:
            thoughts.append(inner)
        return "\n"

    cleaned = _THINK_PAIR_RE.sub(_collect, text)

    # Handle completions that start mid-thought and only emit a closing </think>.
    for tag in ("</think>", "</thought>"):
        lowered = cleaned.lower()
        idx = lowered.rfind(tag)
        if idx != -1 and f"<{tag[2:]}" not in lowered[:idx]:
            prefix = cleaned[:idx].strip()
            suffix = cleaned[idx + len(tag) :].strip()
            if prefix and suffix:
                thoughts.append(prefix)
                cleaned = suffix

    return cleaned.strip(), "\n\n".join(thoughts).strip()


def extract_code_block(raw_text: str, code_lang: str) -> tuple[str | None, str]:
    """Extract the best matching fenced code block from a model response.

    Strips inline <think>/<thought> reasoning blocks first so scratchpad snippets
    never override the final deliverable.
    """
    cleaned, _ = strip_thinking_blocks(raw_text)
    text = cleaned.strip()
    if not text:
        return None, "empty response"

    matches = [(m.group(3).strip().lower(), m.group(4)) for m in _FENCE_RE.finditer(text)]
    if matches:
        target = code_lang.lower()
        aliases = {
            "html": {"html", "htm", "xhtml"},
            "dart": {"dart", "flutter"},
        }.get(target, {target})

        exact = [code for lang, code in matches if lang in aliases]
        if exact:
            # Prefer the largest matching block when a model emits a tiny snippet plus the full file.
            best = max(exact, key=len)
            note = f"matched ```{target} block" if len(exact) == 1 else f"picked largest of {len(exact)} ```{target} blocks"
            return best.rstrip() + "\n", note

        unlabeled = [code for lang, code in matches if lang == ""]
        if unlabeled:
            best = max(unlabeled, key=len)
            return best.rstrip() + "\n", "fallback: largest unlabeled code fence"

        best_lang, best_code = max(matches, key=lambda pair: len(pair[1]))
        return best_code.rstrip() + "\n", f"fallback: largest fenced block (```{best_lang})"

    # If the model started a code fence that was never closed, treat it as truncated instead of corrupting the artifact.
    if _OPEN_FENCE_RE.search(text):
        return None, "unclosed code fence (likely truncated)"

    # Fallback when a model outputs raw HTML/Dart without fences.
    lowered = text.lower()
    if code_lang.lower() == "html" and ("<!doctype html" in lowered or "<html" in lowered):
        start = lowered.find("<!doctype html")
        if start == -1:
            start = lowered.find("<html")
        end = lowered.rfind("</html>")
        snippet = text[start : end + len("</html>")] if end != -1 else text[start:]
        return snippet.rstrip() + "\n", "fallback: raw HTML without code fence"

    if code_lang.lower() == "dart" and ("package:flutter/" in text and "BenchApp" in text):
        return text.rstrip() + "\n", "fallback: raw Dart without code fence"

    return None, "no matching code fence found"


def save_run_artifact(
    model_slug: str,
    prompt: PromptSpec,
    raw_text: str,
    meta: dict[str, Any],
    *,
    reasoning_text: str | None = None,
    subdir: str | None = None,
) -> tuple[Path, bool, str]:
    """Write raw.md, optional reasoning.md, extracted artifact (if found), and meta.json."""
    run_dir = RUNS_DIR / model_slug / prompt.id
    if subdir:
        run_dir = run_dir / subdir
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "raw.md").write_text(raw_text, encoding="utf-8")

    _, inline_reasoning = strip_thinking_blocks(raw_text)
    combined_reasoning_parts = [p.strip() for p in (reasoning_text or "", inline_reasoning) if p and p.strip()]
    combined_reasoning = "\n\n---\n\n".join(combined_reasoning_parts)
    if combined_reasoning:
        (run_dir / "reasoning.md").write_text(combined_reasoning + "\n", encoding="utf-8")

    code, note = extract_code_block(raw_text, prompt.code_lang)
    extract_ok = code is not None
    artifact_path = run_dir / prompt.expected_file
    if extract_ok and code is not None:
        artifact_path.write_text(code, encoding="utf-8")
    else:
        # Remove stale outputs from any previous run so failed overwrites don't reuse old renders.
        for stale in (artifact_path, run_dir / "web-report.json", run_dir / "flutter-report.json", run_dir / "build.log"):
            if stale.exists():
                stale.unlink()

    full_meta = dict(meta)
    full_meta["extract_ok"] = extract_ok
    full_meta["extract_note"] = note
    full_meta["expected_file"] = prompt.expected_file
    full_meta["reasoning_chars"] = len(combined_reasoning)
    write_json(run_dir / "meta.json", full_meta)
    return run_dir, extract_ok, note


def read_json(path: Path) -> Any | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def list_run_models() -> list[str]:
    if not RUNS_DIR.is_dir():
        return []
    return sorted(p.name for p in RUNS_DIR.iterdir() if p.is_dir() and not p.name.startswith("."))


def slugify_check(slug: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9._-]+", slug):
        raise ValueError(f"Invalid model slug {slug!r}: use only letters, digits, '.', '_', or '-'.")
    return slug
