---
id: flutter-24-2048-puzzle
title: Tile2048 Sliding Puzzle
category: flutter
skill: game-state
difficulty: hard
expected_file: main.dart
code_lang: dart
---

Build a playable 4×4 `2048` sliding puzzle called Tile2048. So the initial state is predictable for testing, initialize the board to this exact starter layout with `Score: 0` and `Best: 0`:
- Row 0: `[2, 2, 4, 0]`
- Row 1: `[4, 0, 8, 2]`
- Row 2: `[16, 4, 2, 0]`
- Row 3: `[0, 0, 2, 4]`

Implement true 2048 slide-and-merge rules: tiles slide as far as possible in the chosen direction, adjacent equal tiles merge once per move into their sum (adding that merged value to `Score` and updating `Best`), and if the board changed, spawn a new `2` or `4` in a random empty cell. For example, tapping `Left` from the starter board merges `2+2 -> 4` on row 0 and bumps `Score` to `4`.

Show `Score` and `Best` cards, color-coded tiles, swipe gesture support on the board, on-screen directional buttons labeled `Left`, `Right`, `Up`, and `Down`, and a `New Game` button that resets the board back to the starter layout with `Score: 0` (keeping `Best`). Also detect when no valid moves remain and show a game-over banner. Go ahead and pick a warm, readable tile palette.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single `` ```dart `` code block.
