# UI Model Benchmark (Web HTML/CSS + Flutter)

A lightweight, blind-evaluated UI generation benchmark for comparing open-weight and frontier LLMs **one model at a time** across **12 practical UI scenarios** (6 responsive Web HTML/CSS/JS pages and 6 Flutter Material 3 screens).

> **Ready to benchmark DeepSeek, Kimi, Qwen, or OpenRouter models?** Follow the step-by-step guide in **[HOW_TO_RUN.md](HOW_TO_RUN.md)**.

## 12 Benchmark Scenarios

| ID | Title | Category | Skill | Difficulty |
|---|---|---|---|---|
| `web-01-saas-pricing` | Tracebeam SaaS Pricing Page | `web` | `layout-hierarchy` | `medium` |
| `web-02-analytics-table` | Harborline Webhook Operations Console | `web` | `dense-data` | `hard` |
| `web-03-checkout-stepper` | Kiln & Grain Checkout Stepper | `web` | `forms-states` | `medium` |
| `web-04-editorial-landing` | Monolith Architecture Journal Issue Page | `web` | `expressive-design` | `hard` |
| `web-05-responsive-kanban` | Relay Responsive Issue Tracker Board | `web` | `responsive-adaptive` | `hard` |
| `web-06-edge-case-inbox` | Cairn Notification Center & Edge Cases | `web` | `edge-cases` | `medium` |
| `flutter-01-digital-wallet` | Ledgerly Digital Wallet Home Screen | `flutter` | `layout-hierarchy` | `medium` |
| `flutter-02-stock-watchlist` | Meridian Markets Stock Watchlist & Portfolio | `flutter` | `dense-data` | `hard` |
| `flutter-03-onboarding-wizard` | Pulsefit 3-Step Onboarding Wizard | `flutter` | `forms-states` | `medium` |
| `flutter-04-music-player` | Echo Expressive Now-Playing Audio Player | `flutter` | `expressive-design` | `hard` |
| `flutter-05-adaptive-notes` | Folio Adaptive Master-Detail Notes Workspace | `flutter` | `responsive-adaptive` | `hard` |
| `flutter-06-edge-case-profile` | Parcela Account & Edge-Case Order History | `flutter` | `edge-cases` | `medium` |

## Prerequisites

- **Python 3.10+** (standard library only — zero third-party `pip` dependencies)
- **Node.js + Playwright** (for headless Chromium web rendering & layout/console checks)
- **Flutter SDK** (for `flutter analyze` and golden screenshot rendering on phone & tablet)

## Quick Setup

1. **Configure model profiles & API keys:**
   ```bash
   cp .env.example .env
   cp config/models.example.json config/models.json
   ```
   Add your API keys in `.env` (e.g., `DEEPSEEK_API_KEY`, `MOONSHOT_API_KEY`, `DASHSCOPE_API_KEY`, or `OPENROUTER_API_KEY`) or export them in your shell, and customize `config/models.json`. `bench.py` / `run_api.py` automatically loads `.env` without overriding existing shell variables.

2. **Install Web renderer (Playwright + Chromium):**
   ```bash
   npm run setup:web
   ```

3. **Bootstrap Flutter golden runner (`flutter_runner/`):**
   ```bash
   ./scripts/setup_flutter.sh
   ```
   This creates `flutter_runner/`, installs the golden test harness from `templates/bench_golden_test.dart`, and bundles real `Roboto`, `MaterialIcons`, and `CupertinoIcons` font files so Flutter goldens render readable text and icons rather than tofu boxes.

4. **Verify your setup and ping a model:**
   ```bash
   python3 bench.py doctor
   python3 bench.py doctor --ping deepseek-chat
   ```

## Running One Model at a Time

Inspect available prompts and configured models:

```bash
python3 bench.py list-prompts
python3 bench.py list-models
```

Run a single model end-to-end (API generation → Web render → Flutter render → report):

```bash
python3 bench.py run <model-slug>
```

Useful flags for `bench.py run`:

- `--only-generate` — call the model API and extract artifacts without rendering or reporting
- `--skip-web` / `--skip-flutter` — skip one category during rendering
- `--category web|flutter` — run only web or only flutter prompts
- `--prompts web-01-saas-pricing,flutter-02-stock-watchlist` — run a specific comma-separated subset
- `--overwrite` — regenerate and overwrite existing prompt outputs for that model
- `--delay 2.0` — seconds to pause between API calls (default: `1.5`)
- `--timeout 360` — per-request timeout in seconds (default: `300`, useful for slow reasoning models)
- `--no-stream` — disable SSE streaming for `openai-compat` providers if a gateway rejects SSE
- `--dry-run` — verify prompt selection and request configuration without calling the API

Re-render existing artifacts without re-running API calls:

```bash
python3 bench.py render [model-slug]
```

Rebuild summaries and anonymous blind review assets (`results/summary.md`, `results/summary.json`, `results/blind-map.json`, `results/review-data.json`, and `results/blind-assets/`):

```bash
python3 bench.py report
```

Check completion, render status, and clean-pass counts across all recorded runs:

```bash
python3 bench.py status
```

## Manual Web-UI Ingestion (Models Without API Access)

For models you test interactively in a browser chat UI:

1. Print the clean prompt body (without YAML frontmatter) to copy-paste:
   ```bash
   python3 bench.py prompt <prompt-id>
   ```
2. Save or copy the model's full response, then ingest it into `runs/<model-slug>/<prompt-id>/`:
   ```bash
   python3 scripts/ingest_web.py <model-slug> <prompt-id> --clipboard
   # or from a saved markdown/text file:
   python3 scripts/ingest_web.py <model-slug> <prompt-id> --file response.md
   ```
3. Render and rebuild the report:
   ```bash
   python3 bench.py render <model-slug>
   python3 bench.py report
   ```

## Blind Review & Final Rankings

1. Start the local HTTP server and open the blind review studio:
   ```bash
   python3 bench.py serve
   ```
   Open `http://127.0.0.1:8765/review/` (or `http://localhost:8765/review/`) in your browser.
2. Evaluate candidates blind in **Grid** mode (4-axis 1–5 rubric: `Adherence`, `Visual`, `Responsive`, `Overall`, winner pick, notes, full-screen lightbox) or **Pairwise** mode (2-up comparisons with keyboard shortcuts `1`, `2`, `T`, `N`).
3. Click **Export `scores.json`** in the header to save your evaluation.
4. Compute the unblinded leaderboard:
   ```bash
   python3 scripts/score_summary.py scores.json
   # or equivalently:
   python3 bench.py score scores.json
   ```
   This prints the ranked leaderboard and writes `results/final-rankings.md` and `results/final-rankings.json`. (You can also inspect identities inside the browser via **Unblind (Load `blind-map.json`)**, which never auto-fetches so you cannot accidentally peek while scoring.)

## Folder Layout

```text
.
├── bench.py                     # Unified CLI entrypoint
├── config/
│   ├── models.example.json      # Example provider/model profiles
│   └── models.json              # Local model config (gitignored)
├── prompts/                     # 12 benchmark prompt specs (6 web, 6 flutter)
├── review/
│   └── index.html               # Self-contained offline blind review studio
├── scripts/
│   ├── build_report.py          # Generates summaries, blind-map, review-data, blind-assets
│   ├── common.py                # Shared prompt/config/path helpers
│   ├── ingest_web.py            # Manual copy-paste response ingestion
│   ├── render_flutter.py        # Flutter analyzer + golden test runner
│   ├── render_web.mjs           # Playwright offline renderer & layout checks
│   ├── run_api.py               # Sequential API runner & code extractor
│   ├── score_summary.py         # Unblinds scores.json into final rankings
│   └── setup_flutter.sh         # Bootstraps flutter_runner/ with real fonts
├── templates/
│   └── bench_golden_test.dart   # Golden harness rendering BenchApp at phone & tablet
├── runs/                        # Per-model generated code, logs, screenshots (gitignored)
├── results/                     # Reports, blind-map, review-data, blind-assets (gitignored)
└── flutter_runner/              # Bootstrapped Flutter test project (gitignored)
```

## Notes on Benchmark Fairness

- **Open-weight & reasoning model support**: `run_api.py` uses SSE streaming by default on `openai-compat` APIs (preventing proxy idle timeouts), separates `reasoning_content` / `<think>...</think>` chains into `reasoning.md`, tracks `finish_reason=length` truncation warnings, and retries only transient `408`/`429`/`5xx` errors (honoring `Retry-After`).
- **Sequential 1-model runs & true per-prompt shuffling**: Run one model at a time (`bench.py run <model-slug>`) with configurable inter-prompt delay (`--delay`). Once all models are run, `build_report.py` independently shuffles all models per prompt from `--seed` (and embeds a `blind_map_id` fingerprint so stale `scores.json` / `localStorage` entries can never misattribute). Pass `--preserve-existing` only if you need to append a model mid-scoring without reassigning prior labels.
- **Offline rendering**: `render_web.mjs` blocks external `http(s)://` and `ws(s)://` network requests by default (`--allow-network` is off) in a fresh browser context per run so scores reflect self-contained UI craft rather than broken third-party CDNs or leaked `localStorage`.
- **Real fonts & shadows in Flutter goldens**: `setup_flutter.sh` and `bench_golden_test.dart` load `Roboto`, `MaterialIcons`, and `CupertinoIcons` directly via `FontLoader` with Material 3 shadows enabled (`debugDisableShadows = false`), avoiding Flutter's default Ahem square-block test font.
- **`BenchApp` contract**: Flutter prompts require a top-level `class BenchApp extends StatelessWidget` (or `StatefulWidget`) in `main.dart` so `templates/bench_golden_test.dart` renders `app.BenchApp()` consistently at both phone (`390×844` @ `2.0x`) and tablet (`1024×768` @ `2.0x`) sizes.
- **Anonymous symlinked assets & restricted review server**: `build_report.py` maps each model per prompt to an independent blind label (`A`, `B`, ...) and exposes screenshots/artifacts under `results/blind-assets/<prompt-id>/<blind-id>/` via symlinks, while `bench.py serve` only exposes `/review/`, `/results/review-data.json`, and `/results/blind-assets/` (blocking `.env`, `config/`, and `blind-map.json`), and latency badges stay hidden until you explicitly unblind.
