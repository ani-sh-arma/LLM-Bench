---
id: flutter-15-smart-thermostat
title: NestDial Smart Home Thermostat
category: flutter
skill: spatial-interactive
difficulty: hard
expected_file: main.dart
code_lang: dart
---

I want to build **NestDial**, a smart home thermostat screen centered around a `CustomPaint` circular dial.

The dial should support a temperature range of `16°C` to `30°C` (defaulting to `21°C` in `Living Room`), with working `+` and `-` buttons to step the target temperature up or down live (and bonus points if dragging around the dial also works smoothly).

Add a room switcher for `Living Room` (default `21°C`), `Bedroom` (`19°C`), and `Office` (`22°C`) where each room remembers its own target temperature and mode independently. Add mode chips for `Heat`, `Cool`, `Eco`, and `Off` that shift the dial's accent color and status text (e.g., `Heating`, `Cooling`, `Energy Saving`, `System Off`).

Include a `°C` / `°F` toggle that converts all displayed temperatures cleanly (`21°C` ↔ `70°F`, `19°C` ↔ `66°F`, `22°C` ↔ `72°F`). Make the dial look tactile and well-balanced on both phone and tablet.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
