---
id: flutter-11-habit-heatmap
title: StreakGrid Habit Tracker & Heatmap
category: flutter
skill: dense-data
difficulty: hard
expected_file: main.dart
code_lang: dart
---

I want to build **StreakGrid**, a habit tracker with a 28-day intensity heatmap.

Seed it with these 4 habits and realistic 28-day completion histories (no random values that change across rebuilds):
- `Read 20m` — checked off today (`22/28` days, `6`-day streak)
- `Run 5k` — not done today yet (`16/28` days, `3`-day streak)
- `Stretch` — checked off today (`24/28` days, `9`-day streak)
- `No Sugar` — not done today yet (`18/28` days, `4`-day streak)

Show an overall today completion summary (starting at `2/4` or `50%`), a 28-day heatmap grid (built with `CustomPaint` or crisp colored tiles), and each habit's current streak and completion rate. Tapping a habit's check button for today should toggle it immediately and recalculate that habit's streak, its `28`-day count, and today's summary.

Add an `Add Habit` button that lets the user enter a new habit name and add it to the list (starting with an empty history and unchecked today). Visual design and layout are up to you.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
