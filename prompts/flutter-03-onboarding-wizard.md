---
id: flutter-03-onboarding-wizard
title: Pulsefit 3-Step Onboarding Wizard
category: flutter
skill: forms-validation
difficulty: medium
expected_file: main.dart
code_lang: dart
---

Build a 3-step onboarding wizard in Flutter for a fitness app called **Pulsefit**, with a step progress indicator (`Step 1 of 3`, etc.) and `Back` / `Continue` controls pinned cleanly at the bottom.

- **Step 1 (Profile):** Start with empty inputs for `Full Name`, `Email`, and `Age` with helpful hint text (like `Jordan Alvarez`, `jordan@pulsefit.io`, `29`). Run real form validation when tapping `Continue` — block advancing and show clear inline error messages if a field is empty, the email looks invalid, or age isn't a sensible number.
- **Step 2 (Goals & Schedule):** Multi-select goal chips (`Strength`, `5K Running`, `Mobility`, `Better Sleep`) requiring at least one choice, a weekly days `Slider` from `1` to `7` showing the live count (e.g. `4 days / week`), and reminder time chips (`Morning`, `Midday`, `Evening`).
- **Step 3 (Review):** Summarize everything the user entered and picked, with a `Create Plan` button that transitions into a friendly completion screen and a `Start Over` button.

Keep each step scrollable and comfortably centered on tablets so the form never stretches edge-to-edge. Style it however feels energetic, clean, and modern.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
