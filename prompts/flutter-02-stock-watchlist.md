---
id: flutter-02-stock-watchlist
title: Meridian Markets Portfolio & Watchlist
category: flutter
skill: dense-data
difficulty: hard
expected_file: main.dart
code_lang: dart
---

Build a stock watchlist and portfolio tracker in Flutter called **Meridian Markets**. Show a portfolio total of `$48,920.40` with a `CustomPaint` area/line chart that switches across `1D`, `1W`, `1M`, and `1Y` timeframe buttons, updating both the chart curve and the displayed gain/loss text for each period.

Include filter pills (`All`, `Gainers`, `Losers`) for this 8-ticker watchlist (each with price, % change, and a compact mini sparkline if it fits nicely):
- `NVDA` — NVIDIA Corp, `$138.40`, `+3.42%`
- `AAPL` — Apple Inc., `$229.15`, `+1.18%`
- `MSFT` — Microsoft Corp, `$432.80`, `+0.65%`
- `AMZN` — Amazon.com Inc., `$214.50`, `-0.82%`
- `META` — Meta Platforms, `$592.30`, `+2.14%`
- `TSLA` — Tesla Inc., `$268.90`, `-2.45%`
- `AMD` — Advanced Micro Devices, `$149.20`, `-1.36%`
- `NFLX` — Netflix Inc., `$884.10`, `+1.89%`

Tapping any stock should open a detail sheet on phone (or update a side detail pane on tablet) showing key metrics (`Open`, `High`, `Low`, `Vol`, `P/E`) and a working `Watchlist` toggle button (`Watch` / `Watching`). Make the numbers line up cleanly and pick whatever refined financial aesthetic works best.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
