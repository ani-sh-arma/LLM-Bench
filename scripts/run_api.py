#!/usr/bin/env python3
"""Run one model sequentially against the benchmark prompts via API (stdlib only).

Supports:
  - openai-compat (DeepSeek, Kimi/Moonshot, Qwen/DashScope, OpenRouter, Together, Ollama, vLLM, OpenAI)
  - anthropic     (Anthropic Messages API)
  - gemini        (Google Generative Language generateContent API)

Open-weight model features:
  - SSE streaming by default for openai-compat (prevents idle proxy timeouts on slow reasoning runs)
  - Captures reasoning_content / reasoning deltas separately into reasoning.md
  - Tracks finish_reason (flags 'length' truncation) and reasoning_tokens usage
  - Smart retries on transient HTTP 408/429/5xx & network errors (honoring Retry-After), fail-fast on 4xx
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import socket
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from common import (
    RUNS_DIR,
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
from run_opencode import call_opencode, resolve_opencode_binary

RETRYABLE_HTTP_CODES = {408, 429, 500, 502, 503, 504}


class APIError(RuntimeError):
    def __init__(self, message: str, *, retryable: bool = False, retry_after: float | None = None):
        super().__init__(message)
        self.retryable = retryable
        self.retry_after = retry_after


@dataclass
class ProviderResult:
    text: str
    reasoning: str
    usage: dict[str, Any]
    finish_reason: str | None
    session_id: str | None = None
    cost: float | None = None


def _parse_retry_after(exc: urllib.error.HTTPError) -> float | None:
    val = exc.headers.get("Retry-After") if exc.headers else None
    if not val:
        return None
    try:
        return max(1.0, min(60.0, float(val.strip())))
    except ValueError:
        return None


def _http_post_json(
    url: str,
    headers: dict[str, str],
    payload: dict[str, Any],
    timeout: int,
) -> dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
            return json.loads(raw)
    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")[:1200]
        except Exception:
            pass
        raise APIError(
            f"HTTP {exc.code} {exc.reason}: {err_body}",
            retryable=exc.code in RETRYABLE_HTTP_CODES,
            retry_after=_parse_retry_after(exc),
        ) from exc
    except (urllib.error.URLError, TimeoutError, socket.timeout, ConnectionError, http.client.HTTPException) as exc:
        raise APIError(f"Network/stream error: {exc}", retryable=True) from exc


def _resolve_api_key(profile: dict[str, Any]) -> str | None:
    env_name = profile.get("api_key_env")
    if not env_name:
        return None
    val = os.environ.get(env_name)
    if not val:
        raise RuntimeError(
            f"Missing environment variable {env_name!r} required by this model profile. "
            f"Export it in your shell or add it to .env."
        )
    return val


def check_profile_ready(profile: dict[str, Any]) -> None:
    """Validate that the configured runner ('api' or 'opencode') is ready to execute."""
    runner = get_model_runner(profile)
    if runner == "opencode":
        if not resolve_opencode_binary(profile):
            raise RuntimeError(
                "OpenCode CLI ('opencode') not found on PATH or ~/.opencode/bin/opencode. "
                "Install OpenCode CLI or set 'binary' in config/models.json."
            )
    _resolve_api_key(profile)


def _extract_openai_usage(raw_usage: dict[str, Any] | None) -> dict[str, Any]:
    if not isinstance(raw_usage, dict) or not raw_usage:
        return {}
    comp_details = raw_usage.get("completion_tokens_details") or {}
    usage: dict[str, Any] = {
        "input_tokens": raw_usage.get("prompt_tokens"),
        "output_tokens": raw_usage.get("completion_tokens"),
        "total_tokens": raw_usage.get("total_tokens"),
    }
    reasoning_tok = comp_details.get("reasoning_tokens") if isinstance(comp_details, dict) else None
    if reasoning_tok is not None:
        usage["reasoning_tokens"] = reasoning_tok
    return usage


def _parse_openai_nonstream(data: dict[str, Any]) -> ProviderResult:
    choices = data.get("choices") or []
    if not choices:
        raise APIError(f"No choices returned: {json.dumps(data)[:600]}", retryable=False)
    choice = choices[0] or {}
    message = choice.get("message") or {}
    content = message.get("content")
    if isinstance(content, list):
        parts = [p.get("text", "") for p in content if isinstance(p, dict) and p.get("type") == "text"]
        text = "".join(parts)
    else:
        text = str(content or "")
    reasoning = str(message.get("reasoning_content") or message.get("reasoning") or "")
    finish_reason = choice.get("finish_reason")
    usage = _extract_openai_usage(data.get("usage"))
    return ProviderResult(text=text, reasoning=reasoning, usage=usage, finish_reason=finish_reason)


def _call_openai_compat_stream(
    url: str,
    headers: dict[str, str],
    payload: dict[str, Any],
    timeout: int,
    *,
    show_progress: bool = False,
) -> ProviderResult:
    body = json.dumps(payload).encode("utf-8")
    stream_headers = dict(headers)
    stream_headers.setdefault("Accept", "text/event-stream")
    req = urllib.request.Request(url, data=body, headers=stream_headers, method="POST")

    content_parts: list[str] = []
    reasoning_parts: list[str] = []
    finish_reason: str | None = None
    usage: dict[str, Any] = {}
    t0 = time.monotonic()
    last_tick = t0

    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            ctype = (resp.headers.get("Content-Type") or "").lower()
            if "application/json" in ctype and "event-stream" not in ctype:
                return _parse_openai_nonstream(json.loads(resp.read().decode("utf-8")))

            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line or line.startswith(":"):
                    continue
                if not line.startswith("data:"):
                    continue
                data_str = line[5:].strip()
                if data_str == "[DONE]":
                    break
                try:
                    chunk = json.loads(data_str)
                except json.JSONDecodeError:
                    continue

                if isinstance(chunk.get("usage"), dict) and chunk["usage"]:
                    usage = _extract_openai_usage(chunk["usage"])

                choices = chunk.get("choices") or []
                if choices:
                    choice = choices[0] or {}
                    if choice.get("finish_reason"):
                        finish_reason = str(choice["finish_reason"])
                    delta = choice.get("delta") or {}
                    piece = delta.get("content")
                    if isinstance(piece, str) and piece:
                        content_parts.append(piece)
                    elif isinstance(piece, list):
                        for p in piece:
                            if isinstance(p, dict) and isinstance(p.get("text"), str):
                                content_parts.append(p["text"])
                    r_piece = delta.get("reasoning_content")
                    if not isinstance(r_piece, str) or not r_piece:
                        r_piece = delta.get("reasoning")
                    if isinstance(r_piece, str) and r_piece:
                        reasoning_parts.append(r_piece)

                if show_progress:
                    now = time.monotonic()
                    if now - last_tick >= 12.0:
                        r_len = sum(len(s) for s in reasoning_parts)
                        c_len = sum(len(s) for s in content_parts)
                        print(
                            f"    ... {now - t0:.0f}s elapsed (reasoning: {r_len} chars, answer: {c_len} chars)",
                            flush=True,
                        )
                        last_tick = now

    except urllib.error.HTTPError as exc:
        err_body = ""
        try:
            err_body = exc.read().decode("utf-8", errors="replace")[:1200]
        except Exception:
            pass
        raise APIError(
            f"HTTP {exc.code} {exc.reason}: {err_body}",
            retryable=exc.code in RETRYABLE_HTTP_CODES,
            retry_after=_parse_retry_after(exc),
        ) from exc
    except (urllib.error.URLError, TimeoutError, socket.timeout, ConnectionError, http.client.HTTPException) as exc:
        raise APIError(f"Network/stream error: {exc}", retryable=True) from exc

    return ProviderResult(
        text="".join(content_parts),
        reasoning="".join(reasoning_parts),
        usage=usage,
        finish_reason=finish_reason,
    )


def _call_openai_compat(
    profile: dict[str, Any],
    messages: list[dict[str, str]],
    timeout: int,
    *,
    force_no_stream: bool = False,
    show_progress: bool = False,
) -> ProviderResult:
    base_url = str(profile.get("base_url") or "https://api.openai.com/v1").rstrip("/")
    url = f"{base_url}/chat/completions"
    api_key = _resolve_api_key(profile)

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    headers.update({str(k): str(v) for k, v in (profile.get("extra_headers") or {}).items()})

    use_stream = False if force_no_stream else bool(profile.get("stream", True))

    payload: dict[str, Any] = {
        "model": profile["model"],
        "messages": messages,
    }
    if profile.get("max_tokens") is not None:
        token_key = profile.get("max_tokens_param") or "max_tokens"
        payload[token_key] = int(profile["max_tokens"])
    if profile.get("temperature") is not None:
        payload["temperature"] = float(profile["temperature"])
    if isinstance(profile.get("extra_body"), dict):
        payload.update(profile["extra_body"])

    if not use_stream:
        data = _http_post_json(url, headers, payload, timeout)
        return _parse_openai_nonstream(data)

    stream_payload = dict(payload)
    stream_payload["stream"] = True
    if profile.get("stream_include_usage", True):
        stream_payload.setdefault("stream_options", {"include_usage": True})

    try:
        return _call_openai_compat_stream(url, headers, stream_payload, timeout, show_progress=show_progress)
    except APIError as exc:
        # Some strict OpenAI-compat servers reject stream_options with HTTP 400; retry cleanly without it.
        if "HTTP 400" in str(exc) and "stream_options" in stream_payload and "stream_options" in str(exc):
            stream_payload.pop("stream_options", None)
            return _call_openai_compat_stream(url, headers, stream_payload, timeout, show_progress=show_progress)
        raise


def _call_anthropic(profile: dict[str, Any], messages: list[dict[str, str]], timeout: int) -> ProviderResult:
    base_url = str(profile.get("base_url") or "https://api.anthropic.com/v1").rstrip("/")
    url = f"{base_url}/messages"
    api_key = _resolve_api_key(profile)

    headers = {
        "Content-Type": "application/json",
        "anthropic-version": str(profile.get("anthropic_version") or "2023-06-01"),
    }
    if api_key:
        headers["x-api-key"] = api_key
    headers.update({str(k): str(v) for k, v in (profile.get("extra_headers") or {}).items()})

    payload: dict[str, Any] = {
        "model": profile["model"],
        "max_tokens": int(profile.get("max_tokens") or 16384),
        "messages": messages,
    }
    if profile.get("temperature") is not None:
        payload["temperature"] = float(profile["temperature"])
    if isinstance(profile.get("extra_body"), dict):
        payload.update(profile["extra_body"])

    data = _http_post_json(url, headers, payload, timeout)
    blocks = data.get("content") or []
    text = "".join(b.get("text", "") for b in blocks if isinstance(b, dict) and b.get("type") == "text")
    reasoning = "".join(b.get("thinking", "") for b in blocks if isinstance(b, dict) and b.get("type") == "thinking")
    raw_usage = data.get("usage") or {}
    inp = raw_usage.get("input_tokens")
    out = raw_usage.get("output_tokens")
    usage = {
        "input_tokens": inp,
        "output_tokens": out,
        "total_tokens": (inp + out) if isinstance(inp, int) and isinstance(out, int) else None,
    }
    stop_reason = data.get("stop_reason")
    finish_reason = "length" if stop_reason == "max_tokens" else stop_reason
    return ProviderResult(text=text, reasoning=reasoning, usage=usage, finish_reason=finish_reason)


def _call_gemini(profile: dict[str, Any], messages: list[dict[str, str]], timeout: int) -> ProviderResult:
    base_url = str(profile.get("base_url") or "https://generativelanguage.googleapis.com/v1beta").rstrip("/")
    model_name = urllib.parse.quote(str(profile["model"]), safe="")
    api_key = _resolve_api_key(profile)
    url = f"{base_url}/models/{model_name}:generateContent"

    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["x-goog-api-key"] = api_key
    headers.update({str(k): str(v) for k, v in (profile.get("extra_headers") or {}).items()})

    gen_config: dict[str, Any] = {}
    if profile.get("max_tokens") is not None:
        gen_config["maxOutputTokens"] = int(profile["max_tokens"])
    if profile.get("temperature") is not None:
        gen_config["temperature"] = float(profile["temperature"])

    contents = [
        {"role": "model" if m.get("role") == "assistant" else "user", "parts": [{"text": str(m.get("content") or "")}]}
        for m in messages
    ]
    payload: dict[str, Any] = {
        "contents": contents,
    }
    if gen_config:
        payload["generationConfig"] = gen_config
    if isinstance(profile.get("extra_body"), dict):
        payload.update(profile["extra_body"])

    data = _http_post_json(url, headers, payload, timeout)
    candidates = data.get("candidates") or []
    if not candidates:
        raise APIError(f"No candidates returned: {json.dumps(data)[:600]}", retryable=False)
    cand = candidates[0] or {}
    parts = (cand.get("content") or {}).get("parts") or []
    text = "".join(
        p.get("text", "")
        for p in parts
        if isinstance(p, dict) and not p.get("thought") and isinstance(p.get("text"), str)
    )
    reasoning = "".join(
        p.get("text", "")
        for p in parts
        if isinstance(p, dict) and p.get("thought") and isinstance(p.get("text"), str)
    )
    raw_usage = data.get("usageMetadata") or {}
    usage: dict[str, Any] = {
        "input_tokens": raw_usage.get("promptTokenCount"),
        "output_tokens": raw_usage.get("candidatesTokenCount"),
        "total_tokens": raw_usage.get("totalTokenCount"),
    }
    if raw_usage.get("thoughtsTokenCount") is not None:
        usage["reasoning_tokens"] = raw_usage.get("thoughtsTokenCount")
    raw_fr = cand.get("finishReason")
    finish_reason = "length" if raw_fr == "MAX_TOKENS" else (str(raw_fr).lower() if raw_fr else None)
    return ProviderResult(text=text, reasoning=reasoning, usage=usage, finish_reason=finish_reason)


def call_provider_messages(
    profile: dict[str, Any],
    messages: list[dict[str, str]],
    timeout: int,
    *,
    force_no_stream: bool = False,
    show_progress: bool = False,
    session_id: str | None = None,
    expected_file: str | None = None,
    code_lang: str | None = None,
) -> ProviderResult:
    runner = get_model_runner(profile)
    if runner == "opencode":
        try:
            oc = call_opencode(
                profile,
                messages,
                timeout,
                session_id=session_id,
                expected_file=expected_file,
                code_lang=code_lang,
                show_progress=show_progress,
            )
            return ProviderResult(
                text=oc.text,
                reasoning=oc.reasoning,
                usage=oc.usage,
                finish_reason=oc.finish_reason,
                session_id=oc.session_id,
                cost=oc.cost,
            )
        except TimeoutError as exc:
            raise APIError(str(exc), retryable=True) from exc
        except Exception as exc:
            msg = str(exc)
            retryable = any(tok in msg.lower() for tok in ("429", "rate limit", "timeout", "temporarily", "502", "503", "504"))
            raise APIError(msg, retryable=retryable) from exc

    provider = str(profile.get("provider") or "openai-compat").lower()
    if provider == "openai-compat":
        return _call_openai_compat(
            profile,
            messages,
            timeout,
            force_no_stream=force_no_stream,
            show_progress=show_progress,
        )
    if provider == "anthropic":
        return _call_anthropic(profile, messages, timeout)
    if provider == "gemini":
        return _call_gemini(profile, messages, timeout)
    raise ValueError(f"Unsupported provider {provider!r}. Expected openai-compat, anthropic, or gemini.")


def call_provider(
    profile: dict[str, Any],
    prompt_text: str,
    timeout: int,
    *,
    force_no_stream: bool = False,
    show_progress: bool = False,
) -> ProviderResult:
    return call_provider_messages(
        profile,
        [{"role": "user", "content": prompt_text}],
        timeout,
        force_no_stream=force_no_stream,
        show_progress=show_progress,
    )


def ping_model(model_slug: str, *, config_path: Path | None = None, timeout: int = 45) -> tuple[bool, str]:
    """Send a tiny sanity request to verify endpoint, model ID, and API key before benchmarking."""
    load_dotenv()
    models = load_models_config(config_path)
    if model_slug not in models:
        return False, f"Model {model_slug!r} not found in config."
    profile = dict(models[model_slug])
    profile["max_tokens"] = min(int(profile.get("max_tokens") or 256), 256)
    t0 = time.monotonic()
    try:
        res = call_provider(profile, "Reply with exactly: OK", timeout, force_no_stream=False, show_progress=False)
        ms = int((time.monotonic() - t0) * 1000)
        snippet = (res.text or res.reasoning or "").strip().replace("\n", " ")[:80]
        return True, f"OK in {ms}ms (finish={res.finish_reason or 'n/a'}, reply={snippet!r})"
    except Exception as exc:
        ms = int((time.monotonic() - t0) * 1000)
        return False, f"FAILED in {ms}ms: {exc}"


def _already_done(model_slug: str, prompt: PromptSpec) -> bool:
    run_dir = RUNS_DIR / model_slug / prompt.id
    meta = read_json(run_dir / "meta.json")
    return bool(
        isinstance(meta, dict)
        and meta.get("extract_ok")
        and not meta.get("error")
        and (run_dir / prompt.expected_file).is_file()
    )


def run_model(
    model_slug: str,
    *,
    config_path: Path | None = None,
    suite: str = "core",
    category: str | None = None,
    skill: str | None = None,
    prompt_ids: list[str] | None = None,
    limit: int | None = None,
    overwrite: bool = False,
    delay: float = 1.5,
    timeout: int = 300,
    retries: int = 2,
    no_stream: bool = False,
    dry_run: bool = False,
    notes: str = "",
) -> int:
    load_dotenv()
    slugify_check(model_slug)
    models = load_models_config(config_path)
    if model_slug not in models:
        available = ", ".join(sorted(models)) or "(none)"
        print(f"Error: model {model_slug!r} not found in config. Available: {available}", file=sys.stderr)
        return 2
    profile = models[model_slug]

    prompts = load_prompts(category=category, prompt_ids=prompt_ids, skill=skill, limit=limit, suite=suite)
    if not prompts:
        print("Error: no matching prompts found in prompts/.", file=sys.stderr)
        return 2

    if not dry_run:
        try:
            check_profile_ready(profile)
        except RuntimeError as exc:
            print(f"Error: {exc}", file=sys.stderr)
            return 2

    runner = get_model_runner(profile)
    provider_name = "opencode" if runner == "opencode" else str(profile.get("provider") or "openai-compat")
    if runner == "opencode":
        mode_label = f"opencode CLI / {profile.get('model')}"
    else:
        stream_label = "stream" if (provider_name == "openai-compat" and not no_stream and profile.get("stream", True)) else "non-stream"
        mode_label = f"api:{provider_name} / {profile.get('model')} / {stream_label}"
    print(
        f"Running model={model_slug} ({mode_label}) "
        f"on {len(prompts)} prompt(s) sequentially..."
    )

    ok_count = 0
    skip_count = 0
    fail_count = 0

    for idx, prompt in enumerate(prompts, start=1):
        prefix = f"[{idx}/{len(prompts)}] {prompt.id}"
        if not overwrite and _already_done(model_slug, prompt):
            print(f"{prefix} -> SKIP (already extracted; pass --overwrite to re-run)")
            skip_count += 1
            continue

        if dry_run:
            print(f"{prefix} -> DRY-RUN ({len(prompt.body)} chars -> {prompt.expected_file})")
            continue

        last_err: str | None = None
        result = ProviderResult(text="", reasoning="", usage={}, finish_reason=None)
        latency_ms = 0

        for attempt in range(1, retries + 2):
            t0 = time.monotonic()
            try:
                result = call_provider_messages(
                    profile,
                    [{"role": "user", "content": prompt.body}],
                    timeout,
                    force_no_stream=no_stream,
                    show_progress=True,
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
                    print(f"{prefix} -> retry {attempt}/{retries} after transient error: {last_err[:140]} (waiting {wait_s:.1f}s)")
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
            "provider": provider_name,
            "base_url": profile.get("base_url"),
            "source": runner,
            "session_id": result.session_id,
            "cost": result.cost,
            "prompt_id": prompt.id,
            "category": prompt.category,
            "timestamp_utc": utc_now_iso(),
            "latency_ms": latency_ms,
            "usage": result.usage,
            "finish_reason": result.finish_reason,
            "error": last_err,
            "notes": notes,
        }

        if last_err is not None:
            run_dir = RUNS_DIR / model_slug / prompt.id
            run_dir.mkdir(parents=True, exist_ok=True)
            for stale in (
                run_dir / prompt.expected_file,
                run_dir / "web-report.json",
                run_dir / "flutter-report.json",
                run_dir / "build.log",
                run_dir / "reasoning.md",
            ):
                if stale.exists():
                    stale.unlink()
            meta["extract_ok"] = False
            meta["extract_note"] = "api error"
            meta["expected_file"] = prompt.expected_file
            meta["reasoning_chars"] = 0
            (run_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n", encoding="utf-8")
            print(f"{prefix} -> FAIL ({latency_ms / 1000:.1f}s) {last_err[:220]}")
            fail_count += 1
        else:
            _, extract_ok, extract_note = save_run_artifact(
                model_slug,
                prompt,
                result.text,
                meta,
                reasoning_text=result.reasoning,
            )
            tok = result.usage.get("output_tokens")
            rtok = result.usage.get("reasoning_tokens")
            tok_bits = []
            if tok is not None:
                tok_bits.append(f"{tok} out tok")
            if rtok is not None:
                tok_bits.append(f"{rtok} think tok")
            elif result.reasoning:
                tok_bits.append(f"{len(result.reasoning)} think chars")
            tok_str = (", " + ", ".join(tok_bits)) if tok_bits else ""
            trunc_str = " [TRUNCATED: finish_reason=length]" if result.finish_reason == "length" else ""
            if extract_ok:
                print(f"{prefix} -> OK ({latency_ms / 1000:.1f}s{tok_str}, {extract_note}){trunc_str}")
                ok_count += 1
            else:
                print(f"{prefix} -> EXTRACT FAIL ({latency_ms / 1000:.1f}s{tok_str}, {extract_note}){trunc_str}")
                fail_count += 1

        if idx < len(prompts) and delay > 0:
            time.sleep(delay)

    if dry_run:
        print(f"Dry run complete. Nothing called. Skipped existing: {skip_count}.")
        return 0

    print(f"Done: {ok_count} ok, {skip_count} skipped, {fail_count} failed.")
    return 0 if fail_count == 0 else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run one benchmark model sequentially via API.")
    parser.add_argument("model", help="Model slug defined in config/models.json")
    parser.add_argument("--config", type=Path, default=None, help="Path to models.json")
    parser.add_argument("--suite", choices=["core", "counterfactual", "all"], default="core", help="Prompt suite to run")
    parser.add_argument("--category", choices=["web", "flutter"], default=None, help="Run only one category")
    parser.add_argument("--skill", default=None, help="Run only prompts matching a skill tag")
    parser.add_argument("--prompts", default=None, help="Comma-separated prompt IDs to run")
    parser.add_argument("--limit", type=int, default=None, help="Run at most N matching prompts")
    parser.add_argument("--overwrite", action="store_true", help="Re-run even if artifact already exists")
    parser.add_argument("--delay", type=float, default=1.5, help="Seconds to pause between calls (default: 1.5)")
    parser.add_argument("--timeout", type=int, default=300, help="Per-request timeout in seconds (default: 300)")
    parser.add_argument("--retries", type=int, default=2, help="Retries on transient 429/5xx failure (default: 2)")
    parser.add_argument("--no-stream", action="store_true", help="Disable SSE streaming for openai-compat providers")
    parser.add_argument("--dry-run", action="store_true", help="Print what would run without calling APIs")
    parser.add_argument("--notes", default="", help="Optional note stored in meta.json")
    args = parser.parse_args(argv)

    prompt_ids = [p.strip() for p in args.prompts.split(",")] if args.prompts else None
    try:
        return run_model(
            args.model,
            config_path=args.config,
            suite=args.suite,
            category=args.category,
            skill=args.skill,
            prompt_ids=prompt_ids,
            limit=args.limit,
            overwrite=args.overwrite,
            delay=args.delay,
            timeout=args.timeout,
            retries=args.retries,
            no_stream=args.no_stream,
            dry_run=args.dry_run,
            notes=args.notes,
        )
    except (FileNotFoundError, ValueError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
