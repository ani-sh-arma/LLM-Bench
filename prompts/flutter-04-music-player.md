---
id: flutter-04-music-player
title: Echo Expressive Now-Playing Audio Player
category: flutter
skill: expressive-design
difficulty: hard
expected_file: main.dart
code_lang: dart
---

Build an expressive, atmospheric Now-Playing music player screen in Flutter for **Echo**. Emphasize rich dark visual craft, bespoke vector artwork, tactile controls, and responsive tablet layout using realistic tracks and lyrics (no lorem ipsum).

### Visual & Layout Requirements
- **Dark Atmospheric Theme**: Deep obsidian/indigo background with subtle radial ambient glow tinted to match the active track's palette, crisp high-contrast typography, and refined surface layering.
- **Bespoke `CustomPaint` Album Cover**:
  - Render a rich, layered geometric/vinyl/architectural album artwork using `CustomPaint` (concentric grooves, luminous arcs, tonal blocks, and crisp focal geometry—never a plain colored box or single centered icon).
  - Frame the artwork in a rounded container with soft multi-layered shadow and subtle ambient backdrop glow; vary palette/motif subtly per track.
- **Track Metadata & Actions**: Track title, artist name, album label, audio quality badge (e.g., `Lossless · 24-bit`), and a toggleable favorite heart `IconButton`.
- **Interactive Scrubber & Transport Controls**:
  - Interactive `Slider` scrubber showing elapsed and remaining timestamps (e.g., `1:42` / `-2:36`) that update live as the user drags the slider.
  - Full transport row: Shuffle toggle, Previous track, prominent circular/pill Play/Pause button (toggling play/pause state cleanly), Next track, and Repeat mode cycle (`Off` → `All` → `One`).
- **Integrated Queue & Lyrics Pane**:
  - Segmented toggle switching between `Up Next` and `Lyrics`.
  - `Up Next` lists 4+ realistic queued tracks with duration and miniature `CustomPaint` artwork thumbnails; tapping any track makes it the active track and updates the player.
  - `Lyrics` shows formatted multi-line lyrics with the current verse subtly highlighted.
- **Adaptive Tablet Layout (`>= 720dp`)**: Arrange the album artwork, metadata, and transport controls in a left column side-by-side with the `Up Next` / `Lyrics` pane on the right; on phone (`< 720dp`), use a clean scrollable vertical layout.

### Rendering & Stability Requirements
- The default initial frame must render the full Now-Playing view immediately with an active track loaded, artwork painted, and zero `RenderFlex overflowed` warnings or runtime exceptions.
- Do **not** use `Timer.periodic` or infinite unbounded animations (no endlessly spinning disc or continuous ticker); keep play/pause state static or finitely animated so golden screenshot tests using `pump` never hang.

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
