---
id: flutter-07-sourdough-calc
title: CrumbLab Sourdough Baker Calculator
category: flutter
skill: calculator-logic
difficulty: medium
expected_file: main.dart
code_lang: dart
---

I need a small sourdough baker's percentage and hydration calculator called **CrumbLab**.

It should open with a classic single-loaf formula: `500g` flour, `75%` hydration (`375g` water), `20%` starter (`100g`), and `2%` salt (`10g`), totaling `985g` of dough. Add a hydration slider from `60%` to `90%` and a loaf count selector (`1 Loaf`, `2 Loaves`, `3 Loaves`) so sliding hydration or changing loaves recalculates every ingredient weight and the total dough weight live.

Include a custom-drawn hydration gauge or arc (`CustomPaint`) that reacts to the hydration percentage and labels the dough style:
- Below `68%`: `Stiff`
- `68%` to `74%`: `Classic`
- `75%` to `82%`: `Open Crumb`
- `83%` to `90%`: `Ciabatta`

Keep the ingredient breakdown easy to scan (showing both grams and baker's percentages), and feel free to pick the layout, typography, and color palette yourself.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
