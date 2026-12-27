---
id: flutter-14-flight-boarding
title: SkyPass Boarding Pass & Flight Checklist
category: flutter
skill: expressive-ui
difficulty: hard
expected_file: main.dart
code_lang: dart
---

Build **SkyPass**, a mobile airline boarding pass screen with a pre-flight checklist.

Draw a crisp perforated ticket card using `CustomPaint` (side notches, dashed tear line, and a deterministic barcode at the bottom — no random bars on rebuild). Add an `Outbound` / `Return` leg switcher that swaps all pass details between these two flights:
- `Outbound`: Flight `AI-204`, `BLR` → `SIN`, Bengaluru to Singapore, Seat `14A`, Gate `B12`, Boarding `08:40`, Group `2`, Date `18 Jan 2026`
- `Return`: Flight `AI-205`, `SIN` → `BLR`, Singapore to Bengaluru, Seat `18F`, Gate `T3-A4`, Boarding `19:20`, Group `1`, Date `24 Jan 2026`

Show passenger name `Rohan Kulkarni` and a clean route graphic connecting the airport codes. Underneath (or beside it on tablet), add a tappable pre-flight checklist with `Passport` (already checked, so progress starts at `1/4`), `Lounge Pass`, `Check-in Bag`, and `Power Bank`, updating a ready-progress counter and bar as you check items off.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
