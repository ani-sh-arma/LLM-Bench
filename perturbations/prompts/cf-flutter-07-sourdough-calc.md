---
id: cf-flutter-07-sourdough-calc
base_id: flutter-07-sourdough-calc
title: LevainLab Sourdough Baker Calculator (Counterfactual)
category: flutter
skill: counterfactual
difficulty: medium
expected_file: main.dart
code_lang: dart
---

I need a sourdough baker's percentage and hydration calculator called **LevainLab**.

It should open on a **2-loaf batch** formula: `1000g` flour total, **80% hydration** (`800g` water), **15% starter** (`150g`), and **2.5% salt** (`25g`), totaling **`1975g`** of dough. Add a hydration slider from **`55%` to `95%`** and a loaf count selector with **`1 Loaf`**, **`2 Loaves`**, and **`4 Loaves`** (500g flour per loaf, so `1 Loaf` at 80% is `500g` flour / `400g` water / `75g` starter / `12.5g` salt = `987.5g`, and `4 Loaves` at 80% is `2000g` flour / `1600g` water / `300g` starter / `50g` salt = **`3950g`**). Sliding hydration or switching loaf count should recalculate every ingredient weight and the total dough weight live.

Include a custom-drawn hydration gauge or arc (`CustomPaint`) that reacts to the hydration percentage and labels the dough style:
- Below `65%`: `Stiff`
- `65%` to `74%`: `Classic`
- `75%` to `84%`: `Open Crumb`
- `85%` to `95%`: `Ciabatta`

Keep the ingredient breakdown easy to scan (showing both grams and baker's percentages), and feel free to pick the layout, typography, and color palette yourself.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
