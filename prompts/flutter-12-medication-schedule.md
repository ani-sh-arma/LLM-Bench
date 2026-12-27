---
id: flutter-12-medication-schedule
title: DoseLog Daily Medication Tracker
category: flutter
skill: forms-validation
difficulty: medium
expected_file: main.dart
code_lang: dart
---

Build **DoseLog**, a calm daily medication tracker grouped into `Morning`, `Afternoon`, and `Evening`.

Start it with these 6 medications (2 already marked taken, 4 remaining — so adherence begins at `2/6` / `33%`):
- Morning: `Vitamin D3 2000 IU` (8:00 AM, taken), `Metformin 500mg` (8:00 AM, taken), `Omega-3 1000mg` (8:30 AM, remaining)
- Afternoon: `Iron 65mg` (1:00 PM, remaining)
- Evening: `Magnesium 400mg` (8:00 PM, remaining), `Melatonin 3mg` (10:00 PM, remaining)

Tapping a medication row or check button toggles it between taken and remaining, updating the daily adherence progress bar and count live. Add filter chips for `All`, `Remaining`, and `Taken` so users can focus on what's left.

Also add an `Add Medication` button that opens a form (name, dose, time of day: Morning/Afternoon/Evening, and optional clock time) with basic validation so submitting an empty name shows an inline error message. Saving a valid entry adds it to the right section and updates the total count.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
