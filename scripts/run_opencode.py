#!/usr/bin/env python3
"""OpenCode CLI backend for LLM-Bench (runs `opencode run --format json --archived`).

Executes each prompt inside an isolated empty temporary directory so OpenCode
cannot inspect repo files (`checks/`, other runs) or modify the workspace.
Captures streamed text, reasoning blocks, token usage, cost, finish reason,
and session ID. Also handles the agentic fallback where a model writes the
requested artifact directly into the temporary sandbox instead of printing a
code fence.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass
class OpenCodeResult:
    text: str
    reasoning: str
    usage: dict[str, Any]
    finish_reason: str | None
    session_id: str | None = None
    cost: float | None = None


def resolve_opencode_binary(profile: dict[str, Any] | None = None) -> str | None:
    """Find the `opencode` executable on PATH or default ~/.opencode/bin location."""
    configured = str((profile or {}).get("binary") or "opencode").strip()
    found = shutil.which(configured)
    if found:
        return found
    if configured == "opencode":
        fallback = Path.home() / ".opencode" / "bin" / "opencode"
        if fallback.is_file() and os.access(fallback, os.X_OK):
            return str(fallback)
    return None


def get_opencode_version(binary: str | None = None) -> str | None:
    exe = binary or resolve_opencode_binary()
    if not exe:
        return None
    try:
        proc = subprocess.run([exe, "--version"], capture_output=True, text=True, timeout=10, check=False)
        out = (proc.stdout or proc.stderr or "").strip()
        return out.splitlines()[0].strip() if out else None
    except Exception:
        return None


def _build_opencode_cmd(
    binary: str,
    profile: dict[str, Any],
    prompt_text: str,
    *,
    session_id: str | None = None,
) -> list[str]:
    cmd: list[str] = [binary, "run", "--format", "json", "--archived"]
    model = str(profile.get("model") or "").strip()
    if model:
        cmd.extend(["--model", model])
    if profile.get("thinking", True):
        cmd.append("--thinking")
    agent = profile.get("agent")
    if agent:
        cmd.extend(["--agent", str(agent)])
    if profile.get("standalone"):
        cmd.append("--standalone")
    server = profile.get("server")
    if server:
        cmd.extend(["--server", str(server)])
    if session_id:
        cmd.extend(["--session", session_id])
    extra = profile.get("extra_args")
    if isinstance(extra, list):
        cmd.extend(str(a) for a in extra if str(a).strip())
    cmd.append(prompt_text)
    return cmd


def _format_multi_turn_prompt(messages: list[dict[str, str]]) -> str:
    """Flatten a multi-turn conversation cleanly when starting a fresh OpenCode session."""
    if len(messages) == 1:
        return str(messages[0].get("content") or "")
    parts: list[str] = []
    for msg in messages:
        role = str(msg.get("role") or "user").upper()
        content = str(msg.get("content") or "").strip()
        if content:
            parts.append(f"[{role}]\n{content}")
    return "\n\n---\n\n".join(parts)


def call_opencode(
    profile: dict[str, Any],
    messages: list[dict[str, str]],
    timeout: int = 300,
    *,
    session_id: str | None = None,
    expected_file: str | None = None,
    code_lang: str | None = None,
    show_progress: bool = False,
) -> OpenCodeResult:
    """Execute one prompt (or multi-turn repair) via `opencode run --format json`."""
    binary = resolve_opencode_binary(profile)
    if not binary:
        raise RuntimeError(
            "OpenCode CLI ('opencode') not found on PATH or ~/.opencode/bin/opencode. "
            "Install OpenCode CLI or set 'binary' in the model profile."
        )

    # If continuing an existing OpenCode session, only send the latest user turn.
    if session_id and messages:
        prompt_text = str(messages[-1].get("content") or "")
    else:
        prompt_text = _format_multi_turn_prompt(messages)

    # OpenCode is an agentic CLI; by default steer models to answer directly rather than calling tools.
    if profile.get("no_tools_hint", True):
        prompt_text = (
            prompt_text.rstrip()
            + "\n\n(Reply directly with the single complete code block — do not invoke any file, search, or shell tools.)"
        )

    cmd = _build_opencode_cmd(binary, profile, prompt_text, session_id=session_id)

    text_parts: list[str] = []
    reasoning_parts: list[str] = []
    stderr_lines: list[str] = []
    error_msgs: list[str] = []
    captured_session_id: str | None = session_id
    finish_reason: str | None = None
    in_tok = out_tok = reason_tok = 0
    saw_tokens = False
    total_cost = 0.0
    saw_cost = False

    with tempfile.TemporaryDirectory(prefix="llm_bench_oc_") as sandbox_dir:
        proc = subprocess.Popen(
            cmd,
            cwd=sandbox_dir,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
        )

        def _drain_stderr() -> None:
            assert proc.stderr is not None
            for line in proc.stderr:
                s = line.strip()
                if s and len(stderr_lines) < 40:
                    stderr_lines.append(s)

        err_thread = threading.Thread(target=_drain_stderr, daemon=True)
        err_thread.start()

        timed_out = False

        def _kill_on_timeout() -> None:
            nonlocal timed_out
            timed_out = True
            try:
                proc.terminate()
                time.sleep(2.0)
                if proc.poll() is None:
                    proc.kill()
            except OSError:
                pass

        timer = threading.Timer(timeout, _kill_on_timeout)
        timer.daemon = True
        timer.start()

        t0 = time.monotonic()
        last_tick = t0
        non_json_lines: list[str] = []

        try:
            assert proc.stdout is not None
            for raw_line in proc.stdout:
                line = raw_line.strip()
                if not line:
                    continue
                try:
                    ev = json.loads(line)
                except json.JSONDecodeError:
                    non_json_lines.append(line)
                    continue

                if not isinstance(ev, dict):
                    continue
                if ev.get("sessionID") and not captured_session_id:
                    captured_session_id = str(ev["sessionID"])

                ev_type = str(ev.get("type") or "").lower()
                part = ev.get("part") if isinstance(ev.get("part"), dict) else {}
                part_type = str(part.get("type") or "").lower()

                if ev_type == "text" or part_type == "text":
                    t = part.get("text") if isinstance(part.get("text"), str) else ev.get("text")
                    if isinstance(t, str) and t:
                        text_parts.append(t)
                elif ev_type in ("reasoning", "thought", "thinking") or part_type in ("reasoning", "thought", "thinking"):
                    r = part.get("text") if isinstance(part.get("text"), str) else (
                        part.get("reasoning") if isinstance(part.get("reasoning"), str) else ev.get("text")
                    )
                    if isinstance(r, str) and r:
                        reasoning_parts.append(r)
                elif ev_type == "step_finish" or part_type == "step-finish":
                    if part.get("reason"):
                        finish_reason = str(part["reason"])
                    if isinstance(part.get("cost"), (int, float)):
                        total_cost += float(part["cost"])
                        saw_cost = True
                    tokens = part.get("tokens")
                    if isinstance(tokens, dict):
                        saw_tokens = True
                        if isinstance(tokens.get("input"), (int, float)):
                            in_tok += int(tokens["input"])
                        if isinstance(tokens.get("output"), (int, float)):
                            out_tok += int(tokens["output"])
                        if isinstance(tokens.get("reasoning"), (int, float)):
                            reason_tok += int(tokens["reasoning"])
                elif ev_type == "error":
                    err_obj = ev.get("error") or part.get("error") or ev.get("message") or line
                    if isinstance(err_obj, dict):
                        err_obj = err_obj.get("message") or json.dumps(err_obj)
                    error_msgs.append(str(err_obj))

                if show_progress:
                    now = time.monotonic()
                    if now - last_tick >= 12.0:
                        r_len = sum(len(s) for s in reasoning_parts)
                        c_len = sum(len(s) for s in text_parts)
                        print(
                            f"    ... {now - t0:.0f}s elapsed via opencode (reasoning: {r_len} chars, answer: {c_len} chars)",
                            flush=True,
                        )
                        last_tick = now

            rc = proc.wait()
        finally:
            timer.cancel()
            err_thread.join(timeout=2.0)

        if timed_out:
            raise TimeoutError(f"opencode run timed out after {timeout}s")

        if error_msgs:
            raise RuntimeError("opencode error: " + "; ".join(error_msgs[:3]))

        combined_text = "\n".join(text_parts).strip()
        if not combined_text and non_json_lines:
            combined_text = "\n".join(non_json_lines).strip()

        # Fallback: if the agent wrote the target artifact file inside the sandbox instead of printing a fence.
        if expected_file and ("```" not in combined_text):
            written = Path(sandbox_dir) / expected_file
            if not written.is_file():
                # Check one level deep (e.g. lib/main.dart)
                matches = list(Path(sandbox_dir).rglob(expected_file))
                if matches:
                    written = matches[0]
            if written.is_file():
                file_content = written.read_text(encoding="utf-8", errors="replace").strip()
                if file_content:
                    lang = code_lang or ("html" if expected_file.endswith(".html") else "dart")
                    fence_block = f"```{lang}\n{file_content}\n```"
                    combined_text = f"{combined_text}\n\n{fence_block}".strip() if combined_text else fence_block

        if rc != 0 and not combined_text:
            err_tail = " | ".join(stderr_lines[-5:]) if stderr_lines else f"exit code {rc}"
            raise RuntimeError(f"opencode exited with code {rc}: {err_tail}")

    usage: dict[str, Any] = {}
    if saw_tokens:
        usage = {
            "input_tokens": in_tok,
            "output_tokens": out_tok,
            "total_tokens": in_tok + out_tok,
        }
        if reason_tok > 0:
            usage["reasoning_tokens"] = reason_tok

    return OpenCodeResult(
        text=combined_text,
        reasoning="\n".join(reasoning_parts).strip(),
        usage=usage,
        finish_reason=finish_reason,
        session_id=captured_session_id,
        cost=round(total_cost, 6) if saw_cost else None,
    )
