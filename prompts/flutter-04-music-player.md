---
id: flutter-04-music-player
title: Echo Expressive Now-Playing Player
category: flutter
skill: expressive-ui
difficulty: hard
expected_file: main.dart
code_lang: dart
---

Create a dark atmospheric now-playing music player screen in Flutter called **Echo**. Give it rich layered `CustomPaint` album artwork (geometric/vinyl-inspired shapes that shift palette slightly per track), crisp track info, and a toggleable favorite heart icon.

Preload these 5 tracks by **Kora Lane** (album `Night Signal`):
- `Midnight Glass` (`4:18`)
- `Driftwood` (`3:42`)
- `Static Bloom` (`4:05`)
- `Low Orbit` (`3:28`)
- `Quiet Signal` (`4:51`)

Include an interactive scrubber slider with elapsed and remaining timestamps that update as you drag, a Play/Pause toggle button, and working Previous / Next buttons that switch the active track title, artwork palette, and duration. Below the controls (or beside them on tablet), add a segmented `Up Next` / `Lyrics` toggle section: `Up Next` shows the queue and lets you tap any track to jump to it, while `Lyrics` shows short original lyrics for the active track. Avoid infinite spinning animations so rendering stays deterministic.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
