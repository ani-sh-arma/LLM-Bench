---
id: cf-flutter-24-2048-puzzle
base_id: flutter-24-2048-puzzle
title: TileShift 2048 Sliding Puzzle (Counterfactual)
category: flutter
skill: counterfactual
difficulty: hard
expected_file: main.dart
code_lang: dart
---

Build a playable 4×4 `2048` sliding puzzle called **TileShift**. So the initial state is deterministic for testing, initialize the board to this exact starter layout with `Score: 0` and `Best: 0`:
- Row 0: `[4, 4, 8, 8]`
- Row 1: `[0, 2, 0, 2]`
- Row 2: `[16, 16, 0, 4]`
- Row 3: `[2, 0, 4, 0]`

Implement true 2048 slide-and-merge rules: tiles slide as far as possible in the chosen direction, adjacent equal tiles merge at most once per move into their sum (adding each merged tile's value to `Score` and updating `Best`), and if the board changed, spawn a new `2` or `4` in a random empty cell. For example, tapping **`Right`** from the starter board merges `4+4 -> 8`, `8+8 -> 16`, `2+2 -> 4`, and `16+16 -> 32`, giving an exact score gain of **`+60`** (`Score: 60`) in a single move.

Show `Score` and `Best` cards, color-coded tiles, swipe gesture support on the board, on-screen directional buttons labeled `Left`, `Right`, `Up`, and `Down`, and a `New Game` button that resets the board back to the starter layout with `Score: 0` (keeping `Best`). Also detect when no valid moves remain and show a game-over banner. Go ahead and pick a warm, readable tile palette.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
