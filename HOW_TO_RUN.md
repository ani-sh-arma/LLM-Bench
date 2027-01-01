# How to Run the Open-Weight UI Benchmark

A practical, step-by-step runbook for benchmarking open-weight models (**DeepSeek**, **Kimi**, **Qwen**, **OpenRouter**, and local **Ollama**) **one model at a time** across **50 unique natural-language UI + logic scenarios** (25 Web HTML/CSS/JS + 25 Flutter Material 3), with automated **0–100 Build/UI/Logic scoring** and blind human review.

---

## Step 1: Prerequisites & One-Time Setup

Make sure you have the three required runtimes installed:

```bash
python3 --version   # Python 3.10+ (stdlib only, no pip installs needed)
node --version      # Node.js 18+ (for Playwright web rendering)
flutter --version   # Flutter SDK (for flutter analyze + golden screenshots)
```

Then install the web renderer and bootstrap the Flutter golden test runner once:

```bash
# 1. Install Playwright + headless Chromium
npm run setup:web

# 2. Bootstrap flutter_runner/ with Roboto + MaterialIcons fonts
./scripts/setup_flutter.sh

# 3. Verify your local environment
python3 bench.py doctor
```

---

## Step 2: Configure API Keys & Models

Copy both example templates into gitignored local files:

```bash
cp .env.example .env
cp config/models.example.json config/models.json
```

### Choose your API key setup

Edit `.env` and fill in only the key(s) you plan to use (never commit `.env`):

- **Local OpenCode CLI runner (`"runner": "opencode"`)**:
  - Set `"runner": "opencode"` on any model profile in `config/models.json` (with `"model": "opencode/..."` matching `opencode models`, and `"api_key_env": null`). Each prompt runs via `opencode run --format json --archived` inside an isolated empty temp sandbox so OpenCode never reads or edits repo files.
- **Direct HTTP API runner (`"runner": "api"`)**:
  - **Direct provider keys** (cheapest / lowest latency per provider):
    - `DEEPSEEK_API_KEY=` — DeepSeek API (`deepseek-chat`, `deepseek-reasoner`)
    - `MOONSHOT_API_KEY=` — Moonshot AI / Kimi (`kimi-k2.5`, `kimi-k2-thinking`)
    - `DASHSCOPE_API_KEY=` — Alibaba Model Studio Intl / Qwen (`qwen3-coder-plus`, `qwen3-max`)
  - **Single aggregator key** (easiest way to test many models with one account):
    - `OPENROUTER_API_KEY=` — powers `openrouter-deepseek`, `openrouter-kimi`, `openrouter-qwen`, and any other OpenRouter model ID
  - **Local keyless option**:
    - `local-ollama` uses `http://localhost:11434/v1` with `api_key_env: null` — no API key needed

`bench.py` loads `.env` automatically without overriding variables already exported in your shell.

> **Tip:** Exact model snapshot IDs change frequently. Update the `"model"` field in `config/models.json` anytime a provider releases a newer snapshot (e.g., a newer Qwen, Kimi, or DeepSeek checkpoint).

To list the profiles available in your config and all 50 benchmark prompts (with probe counts):

```bash
python3 bench.py list-models
python3 bench.py list-prompts
python3 bench.py list-prompts --category web
python3 bench.py list-prompts --skill calculator-logic
```

---

## Step 3: Preflight Check Before Spending Tokens

Verify your environment, confirm your API key works with a tiny ping, and preview the exact run plan without generating full UI code:

```bash
# Check Python, Node, Playwright, Flutter, config, and .env keys
python3 bench.py doctor

# Send a minimal connectivity/auth check to one profile
python3 bench.py doctor --ping deepseek-chat

# Preview what will run (zero API tokens spent)
python3 bench.py run deepseek-chat --dry-run
```

If `doctor --ping` succeeds and `--dry-run` lists all 50 prompts, you are ready to benchmark.

---

## Step 4: Run All Models Concurrently (or One at a Time)

Run **all models in `config/models.json` that have API keys configured at once** with simultaneous color-coded `[model-slug]` live logs (and per-model log files saved under `logs/run-<timestamp>/`):

```bash
# Run every ready model (API + OpenCode) in parallel (alias: `python3 bench.py run --all`)
python3 bench.py run-all

# Run ONLY models configured with "runner": "opencode" in config/models.json
python3 bench.py run-all --runner opencode

# Run ONLY models configured with "runner": "api"
python3 bench.py run-all --runner api

# Or run a specific subset concurrently
python3 bench.py run-all --models deepseek-chat,kimi-k2.5,qwen3-coder-plus

# Cap concurrent model workers or fail if any profile isn't ready
python3 bench.py run-all --max-workers 3 --strict-keys

# Or run a single model sequentially (works for both runner="api" and runner="opencode")
python3 bench.py run opencode-deepseek-flash
python3 bench.py run deepseek-chat
```

### What happens automatically

1. **Concurrent API generation (50 natural prompts per model)** — runs one `run_api.py` worker per model in parallel, streaming color-coded `[model-slug]` lines live to your terminal (plus clean per-model logs in `logs/run-<timestamp>/<model>.log`), using SSE streaming (`stream: true`) and separating `<think>...</think>` or `reasoning_content` into `reasoning.md`.
2. **Parallel Web + Flutter rendering & logic probes** — runs Playwright Web rendering (`1440×900` & `390×844`) and Flutter golden/WidgetTester rendering (`390×844` & `1024×768` with `Roboto`/`MaterialIcons`/`CupertinoIcons`) concurrently with each other (keeping `flutter_runner/` single-writer safe), executing `checks/<id>.json` and computing a **0–100 automated score** (`Build 20 + UI 30 + Logic 50`).
3. **Summary & blind bundle** — updates `results/summary.md` (with 0–100 leaderboard + skill breakdown), `results/summary.json`, `results/blind-map.json`, `results/review-data.json`, and anonymous `results/blind-assets/`.

### Useful flags

```bash
# Run only Web (25) or only Flutter (25) prompts
python3 bench.py run deepseek-chat --category web
python3 bench.py run deepseek-chat --category flutter

# Run a single skill category or quick N-prompt smoke batch
python3 bench.py run deepseek-chat --skill calculator-logic
python3 bench.py run deepseek-chat --limit 10

# Run a specific comma-separated subset
python3 bench.py run deepseek-chat --prompts web-01-saas-pricing,flutter-07-sourdough-calc

# Add extra breathing room between calls for strict rate limits (default: 1.5s)
python3 bench.py run deepseek-chat --delay 4.0

# Raise per-request timeout for slow reasoning models (default: 300s)
python3 bench.py run deepseek-reasoner --timeout 360

# Disable SSE streaming if a proxy or gateway rejects streamed responses
python3 bench.py run deepseek-chat --no-stream

# Generate code only (render later with `python3 bench.py render <slug>`)
python3 bench.py run deepseek-chat --only-generate

# Force re-running prompts that already succeeded
python3 bench.py run deepseek-chat --overwrite
```

**Automatic resume:** If a run is interrupted by Ctrl-C, a network blip, or a rate limit, just re-run the exact same command without `--overwrite`. Already-extracted prompts are skipped automatically and only missing or failed prompts are called.

---

## Step 5: Run Additional Models (Kimi, Qwen, etc.)

Benchmark each additional model sequentially, one at a time, so local rendering and rate limits never contend:

```bash
python3 bench.py run kimi-k2.5
python3 bench.py run qwen3-coder-plus

# Or via OpenRouter using a single key
python3 bench.py run openrouter-deepseek
python3 bench.py run openrouter-kimi
python3 bench.py run openrouter-qwen

# Or a reasoning model with a higher timeout
python3 bench.py run deepseek-reasoner --timeout 360
python3 bench.py run kimi-k2-thinking --timeout 360

# Or local Ollama
python3 bench.py run local-ollama --timeout 360
```

Check progress across every recorded model at any time:

```bash
python3 bench.py status
```

> **True per-prompt blinding:** Every time `bench.py report` runs (including at the end of `bench.py run`), it shuffles **all** present models independently per prompt from `--seed` so model order never leaks across prompts (e.g., `A` is a different model on each prompt) and tags the bundle with a `blind_map_id` fingerprint. Finish running all the models you want to compare before starting Step 7 so your blind review covers everyone at once. (If you ever append a model mid-scoring and want to keep earlier labels, pass `python3 bench.py report --preserve-existing`.)

---

## Step 6: Inspect Automated Metrics

After each run completes, inspect the aggregate and per-run artifacts:

- **Aggregate leaderboard & pass rates:** `results/summary.md` and `results/summary.json`
- **Per-prompt Web diagnostics:** `runs/<model>/<prompt-id>/web-report.json` (console errors, page errors, blocked requests, broken images, desktop/mobile horizontal overflow)
- **Per-prompt Flutter diagnostics:** `runs/<model>/<prompt-id>/flutter-report.json` and `runs/<model>/<prompt-id>/build.log` (analyzer errors, layout overflows, runtime exceptions)
- **Extracted chain-of-thought (reasoning models):** `runs/<model>/<prompt-id>/reasoning.md` (kept separate from generated code and screenshots)

If you tweak rendering or only ran `--only-generate`, re-render and rebuild reports without spending tokens:

```bash
python3 bench.py render <model-slug>
python3 bench.py report
```

---

## Step 7: Blind Visual Review & Per-IP Persistent Storage

Start the threaded local review server:

```bash
# Localhost only (stores your choices under 127.0.0.1 in ./user_rankings.json)
python3 bench.py serve

# Allow multiple reviewers on your LAN/Tailscale (each unique IP is stored separately)
python3 bench.py serve --host 0.0.0.0 --port 8765
# Behind a reverse proxy (reads X-Forwarded-For / X-Real-IP):
python3 bench.py serve --host 0.0.0.0 --trust-proxy
```

Open **`http://127.0.0.1:8765/review/`** in your browser.

1. **Automatic per-IP saving (`./user_rankings.json`)** — every winner pick, 1–5 rubric score, note, and pairwise vote auto-syncs to `POST /api/rankings` and is stored in `./user_rankings.json` in the project root, keyed by each unique visitor IP (`users_by_ip[ip]`). The server keeps the browser 100% blind (`GET /api/rankings` returns only blind IDs and `GET /user_rankings.json` returns `403`), while resolving real model names server-side into `choices_by_model`, `per_prompt_choices`, and `aggregate_by_model` inside `./user_rankings.json` so you can inspect every user's choices per model directly.
2. **Grid mode** — view all blind candidates side-by-side per prompt with full-screen lightbox and score each on the **4-axis rubric** (1–5):
   - **Adherence** — satisfies prompt requirements, states, and edge cases
   - **Visual** — typography, spacing, hierarchy, color contrast, craft
   - **Responsive** — clean layout across desktop/mobile or phone/tablet
   - **Overall** — holistic UI quality and polish
3. **Pairwise mode** — rapid 2-up blind comparisons using keyboard shortcuts:
   - `1` — left candidate wins
   - `2` — right candidate wins
   - `T` — tie
   - `N` — next pair
4. **Optional manual export** — you can still click **Export `scores.json`** anytime as a snapshot.

> **Why `blind-map.json` and `user_rankings.json` are never exposed over HTTP:** The review server strictly blocks `GET` access to `results/blind-map.json`, `user_rankings.json`, `.env`, and `config/models.json` (`403 Forbidden`), so reviewers can never accidentally peek at model names while scoring.

---

## Step 8: Unblind & Generate Final Rankings

Generate the final unblinded leaderboard directly from `./user_rankings.json` (aggregates across all unique IPs!) or from an exported `scores.json`:

```bash
python3 bench.py score user_rankings.json
# or from a single manual export:
python3 bench.py score scores.json
```

This prints the unblinded leaderboard to your terminal and writes:

- `results/final-rankings.md`
- `results/final-rankings.json`

---

## Step 9: Deep Intelligence & Behavioral Analysis (Repair, Counterfactuals, Elo & Dashboard)

Go beyond Pass@1 scores to understand **how** each model thinks, fails, and recovers:

```bash
# 1. Run the 6 paired anti-memorization counterfactual benchmarks (inverted math/rules)
python3 bench.py run-all --suite counterfactual

# 2. Run Pass@1 + 1-Fix self-correction on any prompts scoring below 95
python3 bench.py repair                     # all models under runs/
# Or target one model with a custom threshold:
python3 bench.py repair deepseek-chat --threshold 85

# 3. Generate the deep intelligence report & offline visual dashboard
python3 bench.py analyze                    # automatically reads ./user_rankings.json if present
```

`bench.py analyze` writes:
- **`results/intelligence-report.md`** & **`results/intelligence-report.json`** — Bradley-Terry Elo ratings with 95% bootstrap confidence intervals, multi-IP inter-rater agreement, Auto-vs-Human Spearman ρ, reasoning token efficiency (`score / 1K output tokens`, overthinking & truncation rates), failure taxonomy (`contract`, `API hallucination`, `layout overflow`, `runtime crash`, `logic gap`), Web WCAG 2.1 accessibility scores, `Pass@1` vs `1-Fix` repair delta, counterfactual consistency, and code craft telemetry.
- **`results/dashboard.html`** — self-contained offline visual dashboard with inline SVG charts (open directly in your browser).

---

## Optional: Manual Web-UI Fallback

If a model is only available in a browser chat UI (no API key or endpoint yet), you can still include it in the exact same blind benchmark:

```bash
# 1. Print the clean prompt (without YAML frontmatter) to copy-paste
python3 bench.py prompt web-01-saas-pricing

# 2. Copy the model's full response to your clipboard, then ingest it
python3 scripts/ingest_web.py <model-slug> web-01-saas-pricing --clipboard
# (Or read from a saved file instead: --file response.md)

# 3. Render and rebuild the summary & blind bundle
python3 bench.py render <model-slug>
python3 bench.py report
```

---

## Troubleshooting & Open-Weight Model Tips

- **Rate limits (`HTTP 429`)** — increase spacing between prompts with `--delay 5.0` (or higher for free/low-tier quotas) and run one model at a time.
- **Truncated output (`finish_reason=length` or incomplete HTML/Dart)** — raise `max_tokens` for that profile in `config/models.json`. Note that `deepseek-chat` caps output at `8192` tokens (already set in `config/models.example.json`), whereas `deepseek-reasoner` and `kimi-k2-thinking` benefit from `32768` so thinking tokens do not eat into the final code output.
- **Reasoning models taking 2–4 minutes per prompt** — keep `"stream": true` in `config/models.json` and pass `--timeout 360` (or higher for slow local Ollama models) so long thinking chains do not hit HTTP idle timeouts.
- **Proxy or gateway rejects SSE streaming** — pass `--no-stream` on the command line (or set `"stream": false` in `config/models.json`) to fall back to a standard JSON response.
- **`HTTP 400` complaining about `temperature`** — keep `"temperature": null` in `config/models.json` for reasoning models (`deepseek-reasoner`, `kimi-k2-thinking`, etc.); `null` omits the field from the API request payload.
- **Playwright / Chromium fails to render** — re-run `npm run setup:web` to ensure the matching Chromium binary is installed, and verify with `python3 bench.py doctor`. Keep `--allow-network` off for fair offline rendering unless you specifically want to debug external assets.
- **Flutter golden runner issues** — verify `flutter --version` works on your `PATH`, re-run `./scripts/setup_flutter.sh` if `flutter_runner/` or bundled fonts are missing, and inspect `runs/<model>/<prompt-id>/build.log` for Dart compilation errors vs. analyzer warnings. You can temporarily skip analyzer checks with `--skip-analyze` while debugging.
