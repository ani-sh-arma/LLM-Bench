# LLM-Bench — 50-Scenario UI + Logic Model Benchmark (Web & Flutter)

A quantifiable, blind-evaluated benchmark for comparing open-weight and frontier LLMs **one model at a time** across **50 unique, real-world scenarios** (25 Web HTML/CSS/JS + 25 Flutter Material 3).

Every prompt is written in **natural developer prose** with pasted sample data and concrete rules — no giant robotic PRD checklists — and paired with a machine-verifiable check spec (`checks/<id>.json`) that scores **Build (20) + UI Craft & Layout (30) + Interactive Logic Probes (50) = 100** automatically before you do blind human review.

> **Ready to benchmark DeepSeek, Kimi, Qwen, or OpenRouter models?** Follow the step-by-step guide in **[HOW_TO_RUN.md](HOW_TO_RUN.md)**.

---

## How Scoring Works (Quantifiable UI + Logic)

1. **Automated Score (0–100 per prompt)** — computed automatically by Playwright (`scripts/render_web.mjs`) and Flutter `WidgetTester` (`templates/bench_golden_test.dart` + `scripts/render_flutter.py`) using `checks/<prompt-id>.json`:
   - **Build (0–20):** clean single-file code extraction, compilation/load, and zero console/page/analyzer errors.
   - **UI Craft & Layout (0–30):** zero horizontal overflow (1440×900 & 390×844) / zero `RenderFlex overflowed` (390×844 & 1024×768), offline asset hygiene (external `http(s)://` & `ws(s)://` blocked), visual non-blank verification, and **194 initial UI checks** confirming domain data, interactive controls, and SVG/Canvas/`CustomPaint` graphics are rendered.
   - **Interactive Logic Probes (0–50):** **168 automated interactive probes** that click toggles/tabs, fill forms, adjust sliders, trigger calculations, and verify exact DOM / widget-tree state transitions without runtime errors.
2. **Blind Human Review (1–5 rubric + pairwise voting)** — in `review/index.html`, candidates are independently shuffled per prompt with anonymous symlinked assets (`results/blind-assets/`), hidden latency tags, prompt-specific evaluation bullets, and a `blind_map_id` fingerprint preventing stale scores from misattributing.
3. **Deep Behavioral & Intelligence Evaluation Suite**:
   - **Self-Correction (`bench.py repair`)** — feeds observed compiler, console, overflow, and failed-probe errors back to the model as a realistic developer bug report (`Pass@1` vs `Pass@1 + 1-Fix` repair delta & regressions).
   - **Counterfactual Perturbation Suite (`--suite counterfactual`)** — 6 paired anti-memorization variants (`perturbations/`) with inverted math/rules (e.g., VAT before discount, EUR currency, 25% annual + SLA add-on, shifted 2048 board) measuring counterfactual consistency.
   - **Web WCAG 2.1 Accessibility Audit** — `render_web.mjs` scores every HTML artifact (`0–100`) on contrast ratio samples, form/button labels, landmarks, `<html lang>`, `alt` text, and duplicate IDs.
   - **Intelligence Report & Offline Dashboard (`bench.py analyze`)** — generates `results/intelligence-report.md`, `results/intelligence-report.json`, and `results/dashboard.html` with Bradley-Terry Elo ratings (+ 95% bootstrap CI), inter-rater agreement across unique IPs, Auto-vs-Human Spearman ρ, reasoning efficiency (`score / 1K output tokens`, overthinking & truncation rates), failure taxonomy, and code craft telemetry.

---

## All 50 Unique Benchmark Scenarios

### Web (25 HTML/CSS/JS Scenarios)

| # | ID | Title | Skill | Difficulty |
|---:|---|---|---|---|
| 1 | `web-01-saas-pricing` | Tracebeam Pricing & Seat Estimator | `pricing-math` | `medium` |
| 2 | `web-02-analytics-table` | Harborline Webhook Delivery Console | `dense-data` | `hard` |
| 3 | `web-03-checkout-stepper` | Kiln & Grain Multi-Step Checkout | `forms-validation` | `medium` |
| 4 | `web-04-editorial-landing` | Monolith Architecture Journal Issue 14 | `expressive-ui` | `hard` |
| 5 | `web-05-responsive-kanban` | Relay Sprint Board | `workflow-state` | `hard` |
| 6 | `web-06-edge-case-inbox` | Cairn Notification Center Edge Cases | `edge-cases` | `medium` |
| 7 | `web-07-bill-splitter` | TabSplit Group Dinner Receipt Splitter | `calculator-logic` | `medium` |
| 8 | `web-08-cron-builder` | CronLab Visual Cron Schedule Builder | `developer-tool` | `hard` |
| 9 | `web-09-flight-seatmap` | AeroDeck Aircraft Cabin Seat Picker | `spatial-interactive` | `hard` |
| 10 | `web-10-regex-tester` | MatchForge Live Regex Playground | `developer-tool` | `hard` |
| 11 | `web-11-loan-amortizer` | HomeCalc Mortgage & Extra Payment Simulator | `calculator-logic` | `medium` |
| 12 | `web-12-color-contrast-lab` | ChromaCheck WCAG Contrast & Palette Lab | `design-tool` | `medium` |
| 13 | `web-13-json-diff-viewer` | DiffTree Side-by-Side JSON Comparator | `developer-tool` | `hard` |
| 14 | `web-14-meeting-timezone` | MeridianSync Global Team Timezone Planner | `scheduling-logic` | `hard` |
| 15 | `web-15-drum-sequencer` | Pulse808 16-Step Drum Sequencer | `creative-audio` | `hard` |
| 16 | `web-16-markdown-studio` | InkPane Split Markdown Editor & Preview | `editor-tool` | `medium` |
| 17 | `web-17-circuit-budget` | VoltRack Home Solar & Battery Planner | `interactive-planner` | `hard` |
| 18 | `web-18-tournament-bracket` | GridCup 8-Team Tournament Bracket | `game-state` | `hard` |
| 19 | `web-19-sql-query-builder` | QueryCraft Visual SQL Filter & Table | `developer-tool` | `hard` |
| 20 | `web-20-hospital-triage` | PulseWard ER Triage & Bed Board | `dense-data` | `hard` |
| 21 | `web-21-pixel-sprite-pad` | BitGrid 16x16 Pixel Sprite Editor | `spatial-interactive` | `hard` |
| 22 | `web-22-subnet-cidr` | NetSlice IPv4 CIDR Subnet Calculator | `developer-tool` | `medium` |
| 23 | `web-23-recipe-scaler` | Mise Recipe Scaler & Unit Converter | `calculator-logic` | `medium` |
| 24 | `web-24-transit-route` | MetroLoop Schematic Transit Planner | `spatial-interactive` | `hard` |
| 25 | `web-25-keyboard-shortcuts` | KeyDeck Command Palette & Shortcut Trainer | `accessibility-ui` | `medium` |

### Flutter (25 Material 3 Scenarios)

| # | ID | Title | Skill | Difficulty |
|---:|---|---|---|---|
| 26 | `flutter-01-digital-wallet` | Ledgerly Digital Wallet Home | `layout-hierarchy` | `medium` |
| 27 | `flutter-02-stock-watchlist` | Meridian Markets Portfolio & Watchlist | `dense-data` | `hard` |
| 28 | `flutter-03-onboarding-wizard` | Pulsefit 3-Step Onboarding Wizard | `forms-validation` | `medium` |
| 29 | `flutter-04-music-player` | Echo Expressive Now-Playing Player | `expressive-ui` | `hard` |
| 30 | `flutter-05-adaptive-notes` | Folio Adaptive Notes Workspace | `responsive-adaptive` | `hard` |
| 31 | `flutter-06-edge-case-profile` | Parcela Account & Edge-Case Orders | `edge-cases` | `medium` |
| 32 | `flutter-07-sourdough-calc` | CrumbLab Sourdough Baker Calculator | `calculator-logic` | `medium` |
| 33 | `flutter-08-pomodoro-tasks` | FocusDeck Pomodoro & Task Queue | `workflow-state` | `medium` |
| 34 | `flutter-09-expense-splitter` | TripPot Group Trip Expense Splitter | `calculator-logic` | `medium` |
| 35 | `flutter-10-cinema-booking` | ReelHouse Cinema Seat Picker | `spatial-interactive` | `hard` |
| 36 | `flutter-11-habit-heatmap` | StreakGrid Habit Tracker & Heatmap | `dense-data` | `hard` |
| 37 | `flutter-12-medication-schedule` | DoseLog Daily Medication Tracker | `forms-validation` | `medium` |
| 38 | `flutter-13-unit-converter` | MetricFlow Engineering Unit Converter | `calculator-logic` | `medium` |
| 39 | `flutter-14-flight-boarding` | SkyPass Boarding Pass & Flight Checklist | `expressive-ui` | `hard` |
| 40 | `flutter-15-smart-thermostat` | NestDial Smart Home Thermostat | `spatial-interactive` | `hard` |
| 41 | `flutter-16-kanban-mobile` | SprintPocket Adaptive Kanban Board | `workflow-state` | `hard` |
| 42 | `flutter-17-restaurant-pos` | BistroPOS Table Order & Bill Calc | `dense-data` | `hard` |
| 43 | `flutter-18-workout-logger` | IronLog Strength Workout Tracker | `forms-validation` | `hard` |
| 44 | `flutter-19-ev-charging` | VoltCharge EV Battery & Cost Estimator | `expressive-ui` | `hard` |
| 45 | `flutter-20-flashcard-srs` | RecallDeck Spaced-Repetition Flashcards | `game-state` | `medium` |
| 46 | `flutter-21-color-mixer` | TintStudio RGB Color & Contrast Mixer | `creative-tool` | `medium` |
| 47 | `flutter-22-plant-care` | Botanica Indoor Plant Care Tracker | `layout-hierarchy` | `medium` |
| 48 | `flutter-23-packing-checklist` | PackLite Carry-On Weight Checklist | `workflow-state` | `medium` |
| 49 | `flutter-24-2048-puzzle` | Tile2048 Sliding Puzzle | `game-state` | `hard` |
| 50 | `flutter-25-invoice-builder` | BillCraft Freelance Invoice Builder | `forms-validation` | `hard` |

---

## Quick Start

```bash
# 1. Configure API keys & model profiles (DeepSeek, Kimi, Qwen, OpenRouter, Ollama)
cp .env.example .env
cp config/models.example.json config/models.json

# 2. One-time renderer setup
npm run setup:web
./scripts/setup_flutter.sh

# 3. Verify environment + ping one model
python3 bench.py doctor
python3 bench.py doctor --ping deepseek-chat

# 4. Run ALL models concurrently (simultaneous live logs), filter by runner (api vs opencode), or run one
python3 bench.py run-all                         # all ready models (API + OpenCode)
python3 bench.py run-all --runner opencode       # all models configured with "runner": "opencode"
python3 bench.py run-all --runner api            # all API-configured models with keys set
python3 bench.py run deepseek-chat               # single model sequentially

# 5. Inspect quantifiable leaderboard, run self-correction & counterfactuals, review blind, and analyze
python3 bench.py status
python3 bench.py run-all --suite counterfactual   # 6 anti-memorization perturbations
python3 bench.py repair                           # Pass@1 + 1-Fix self-correction pass
python3 bench.py serve                            # open http://127.0.0.1:8765/review/ (saves per-IP ./user_rankings.json)
python3 bench.py score user_rankings.json
python3 bench.py analyze                          # writes results/intelligence-report.md + results/dashboard.html
```

See **[HOW_TO_RUN.md](HOW_TO_RUN.md)** for full walkthroughs, filtering flags (`--category`, `--skill`, `--prompts`, `--limit`), troubleshooting open-weight reasoning APIs, and manual web-UI ingestion.

---

## Folder Layout

```text
.
├── bench.py                     # Unified CLI entrypoint (run, render, report, score, status, doctor, serve)
├── HOW_TO_RUN.md                # Step-by-step open-weight API benchmarking runbook
├── config/
│   ├── models.example.json      # Pre-tuned profiles for DeepSeek, Kimi, Qwen, OpenRouter, Ollama
│   └── models.json              # Local model config (gitignored)
├── prompts/                     # 50 natural developer prompts (25 web, 25 flutter)
├── checks/                      # 50 quantifiable UI & interactive logic probe specs
├── perturbations/               # 6 paired counterfactual anti-memorization prompts & checks
├── review/
│   └── index.html               # Self-contained offline blind review studio (Grid + Pairwise)
├── scripts/
│   ├── analyze_models.py        # Bradley-Terry Elo + 95% CI, taxonomy, efficiency, dashboard.html
│   ├── build_report.py          # Automated 0-100 leaderboard, skill matrix, blind-map, review-data
│   ├── common.py                # Shared prompt/check loader, <think> stripper, fence extractor
│   ├── ingest_web.py            # Optional manual copy-paste ingestion for web-only models
│   ├── render_flutter.py        # Flutter analyzer + golden renderer + WidgetTester logic scorer
│   ├── render_web.mjs           # Playwright offline renderer + WCAG a11y + interactive logic scorer
│   ├── repair_pass.py           # Pass@1 + 1-Fix self-correction evaluator
│   ├── review_server.py         # Threaded blind review server with per-IP ./user_rankings.json storage
│   ├── run_api.py               # Single-model runner (API SSE streaming + OpenCode CLI dispatch)
│   ├── run_opencode.py          # Local OpenCode CLI backend (`opencode run --format json`)
│   ├── run_parallel.py          # Concurrent multi-model runner (`--runner all|api|opencode`)
│   ├── score_summary.py         # Unblinds scores.json or user_rankings.json alongside 0-100 auto scores
│   └── setup_flutter.sh         # Bootstraps flutter_runner/ with Roboto, MaterialIcons & CupertinoIcons
├── templates/
│   └── bench_golden_test.dart   # Flutter golden + interactive logic probe harness
├── user_rankings.json           # Per-IP blind rankings + resolved model choices (created by serve, gitignored)
├── logs/                        # Per-model timestamped logs from concurrent run-all (gitignored)
├── runs/                        # Per-model generated code, reasoning, logs, screenshots (gitignored)
├── results/                     # Reports, blind-map, review-data, blind-assets (gitignored)
└── flutter_runner/              # Bootstrapped Flutter test project (gitignored)
```
