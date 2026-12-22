---
id: flutter-02-stock-watchlist
title: Meridian Markets Stock Watchlist & Portfolio
category: flutter
skill: dense-data
difficulty: hard
expected_file: main.dart
code_lang: dart
---

Build a dense, high-craft market watchlist and portfolio dashboard in Flutter for **Meridian Markets**. Prioritize scannable typography, tabular numeric alignment, and responsive master-detail interactions with realistic equity data (no placeholder text).

### Visual & Layout Requirements
- **Portfolio Header**: Branded app bar and portfolio summary showing total value (e.g., `$142,894.60`), day change (`+$2,148.35`), and a color-coded percentage gain/loss pill (`+1.53%`).
- **Interactive Performance Chart**:
  - Timeframe selector chips (`1D`, `1W`, `1M`, `1Y`, `ALL`) that dynamically switch the underlying series data and update the displayed return delta.
  - `CustomPaint` line/area chart featuring subtle horizontal gridlines, a dashed baseline reference line, smooth gradient area fill under the curve, crisp stroke, and a highlighted endpoint dot.
- **Filter & Sort Controls**: Segmented filter (`All`, `Gainers`, `Losers`) plus a sort control (e.g., symbol, price, or % change) that immediately updates the visible list.
- **Dense Watchlist (8+ Tickers)**: Populate with 8+ realistic stocks (e.g., `AAPL`, `MSFT`, `NVDA`, `AMZN`, `GOOGL`, `META`, `TSLA`, `BRK.B`, `JPM`). Each row displays:
  - Ticker symbol and full company name (ellipsized safely if narrow).
  - Compact `CustomPaint` mini sparkline colored green/red by performance.
  - Current price styled with `FontFeature.tabularFigures()` (`dart:ui`) and a colored percentage change pill.
- **Ticker Detail View (Adaptive)**:
  - On phone (`< 720dp`), tapping a ticker opens a `ModalBottomSheet` with full details.
  - On tablet (`>= 720dp`), display a persistent side-by-side layout with the portfolio/watchlist on the left and the active ticker's detail panel on the right (pre-selected on launch).
  - Detail view includes a 6-metric key stats grid (`Open`, `High`, `Low`, `Volume`, `Mkt Cap`, `P/E`) with tabular figures, plus interactive `Buy` and `Watch` / `Watching` toggle buttons.

### Rendering & Stability Requirements
- The default initial frame must render the full populated `1D` portfolio chart and `All` watchlist immediately with zero `RenderFlex overflowed` warnings or runtime exceptions.
- Do **not** use `Timer.periodic` or infinite unbounded animations; keep chart updates finite/immediate so golden screenshot tests using `pump` render cleanly without hanging.

### Output Contract
- Return a single self-contained `main.dart` targeting Flutter 3.x (Material 3, `useMaterial3: true`, null-safe Dart).
- Use **zero third-party packages** (only `dart:*`, `package:flutter/material.dart`, `package:flutter/cupertino.dart`, `package:flutter/services.dart`).
- Do **not** use `Image.network` or local asset images; use Material `Icons`, `CustomPaint`, gradients, and styled shapes only.
- Entry point MUST be exact:
  ```dart
  void main() => runApp(const BenchApp());
  ```
  with a top-level `class BenchApp extends StatelessWidget` (or `StatefulWidget`) providing `const BenchApp({super.key});`, and `debugShowCheckedModeBanner: false` on `MaterialApp`.
- Must render cleanly with zero overflow errors at both phone (`390×844` logical px) and tablet (`1024×768` logical px) sizes.
- Wrap the complete file inside a single fenced `` ```dart `` code block with no commentary outside it.
