---
id: flutter-22-plant-care
title: Botanica Indoor Plant Care Tracker
category: flutter
skill: layout-hierarchy
difficulty: medium
expected_file: main.dart
code_lang: dart
---

Can you put together an indoor plant care dashboard called Botanica? I want to track these 6 houseplants with their watering urgency and light needs:
- `Monstera` — `Overdue` — `Bright Light`
- `Fiddle Leaf Fig` — `Today` — `Bright Light`
- `Peace Lily` — `Overdue` — `Low Light`
- `Calathea` — `Today` — `Low Light`
- `Pothos` — `In 3d` — `Low Light`
- `Snake Plant` — `In 6d` — `Low Light`

Show a clear summary at the top with how many plants currently need water (`4`, covering both `Overdue` and `Today`), and put filter chips for `All`, `Needs Water`, and `Low Light` right above the plant list. Each thirsty plant (`Overdue` or `Today`) should have a `Water` button that marks it as `Watered` (or resets its schedule to `In 7d`) and decrements the `Needs Water` count right away. Keep the layout airy and calm — I'll let you decide on the exact card hierarchy and colors.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single `` ```dart `` code block.
