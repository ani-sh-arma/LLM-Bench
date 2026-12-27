---
id: flutter-05-adaptive-notes
title: Folio Adaptive Notes Workspace
category: flutter
skill: responsive-adaptive
difficulty: hard
expected_file: main.dart
code_lang: dart
---

Build **Folio**, an adaptive notes workspace in Flutter that genuinely switches layout between phone (list screen pushing to an editor screen) and tablet (persistent split pane with the note list on the left and live editor on the right).

Preload these 6 notes across `Work`, `Personal`, and `Ideas`:
- `Q3 Architecture Review` (`Work`, pinned) — API gateway timeouts, caching layer benchmarks, and rollout checklist for September.
- `Product Launch Checklist` (`Work`) — Final QA pass, press kit screenshots, release notes draft, and billing webhook test.
- `Tokyo Autumn Itinerary` (`Personal`, pinned) — Shinjuku ramen spots, Yanaka morning walk, teamLab tickets, and Hakone day trip train times.
- `Weekend Sourdough Ratios` (`Personal`) — 500g bread flour, 375g water (75% hydration), 100g active starter, and 10g sea salt.
- `Local-First Sync Ideas` (`Ideas`) — Conflict-free notes merging, offline queue retries, and compact delta snapshots.
- `Podcast Episode Outline` (`Ideas`) — Intro hook on indie software, 3 guest questions, listener mailbag, and closing picks.

Include a live search bar filtering titles and body text, folder filter chips (`All`, `Work`, `Personal`, `Ideas`), a pin/unpin toggle that updates pinned grouping immediately, editable title and body fields synced with the list, and a `New Note` button that creates a fresh note and opens it for editing.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
