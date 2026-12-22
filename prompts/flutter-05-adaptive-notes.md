---
id: flutter-05-adaptive-notes
title: Folio Adaptive Master-Detail Notes Workspace
category: flutter
skill: responsive-adaptive
difficulty: hard
expected_file: main.dart
code_lang: dart
---

Build an adaptive master-detail notes workspace in Flutter for **Folio** that genuinely restructures its navigation and panes between compact phone and wide tablet viewports. Populate with realistic notes and writing content (no lorem ipsum).

### Visual & Layout Requirements
- **Adaptive Breakpoint (`< 720dp` vs `>= 720dp`)**: Use `LayoutBuilder` or `MediaQuery.sizeOf(context)` to switch layouts cleanly:
  - **Phone (`< 720dp`)**: Display the notes list screen with a live search bar, horizontal folder filter chips (`All`, `Work`, `Personal`, `Ideas`), `Pinned` and `All Notes` sections, and a `FloatingActionButton` to create a new note. Tapping a note navigates (`Navigator.push`) to a dedicated full-screen note editor with a back button.
  - **Tablet (`>= 720dp`)**: Display a persistent 3-pane (or 2-pane + rail) workspace: a compact `NavigationRail` or folder sidebar (`All`, `Work`, `Personal`, `Ideas`), a scrollable middle notes list pane with search and `New Note` button, and a right-hand live editor pane showing the selected note side-by-side.
- **Pre-Populated Content (6+ Notes)**: Include at least 6 realistic notes across `Work`, `Personal`, and `Ideas` (e.g., Q3 architecture notes, Tokyo itinerary, weekend sourdough ratios, product launch checklist, book highlights, podcast outline).
- **Note List Cards**: Each item displays title, 2-line preview snippet, updated timestamp, colored folder tag dot, and a pin status icon/toggle.
- **Interactive Capabilities**:
  - Live search filtering matching title and body text, combined with active folder filtering.
  - Pin/unpin toggle that immediately moves notes between the `Pinned` and `Other` sections.
  - Create a new note (assigns to active folder or `Personal`, opens/focuses it for editing).
  - Live editing of the active note's title and body via `TextEditingController`s synced cleanly to the note list, plus folder tag switcher in the editor.

### Rendering & Stability Requirements
- The default initial frame must render the populated notes workspace immediately (with the first note active in the editor pane on tablet) with zero `RenderFlex overflowed` warnings or runtime exceptions.
- Do **not** use `Timer.periodic` or infinite unbounded animations; keep transitions finite so golden screenshot tests using `pump` render cleanly.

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
