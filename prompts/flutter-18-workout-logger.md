---
id: flutter-18-workout-logger
title: IronLog Strength Workout Tracker
category: flutter
skill: forms-validation
difficulty: hard
expected_file: main.dart
code_lang: dart
---

Build an active gym workout tracker screen called IronLog for my `Upper Body Push` session. Seed it with these 3 exercises, each with 3 prefilled weight × reps sets (only the first two sets of Bench Press start checked as completed):
- `Bench Press`: Set 1 `80kg × 8` (done), Set 2 `80kg × 8` (done), Set 3 `85kg × 6`
- `Overhead Press`: Set 1 `50kg × 8`, Set 2 `50kg × 8`, Set 3 `55kg × 6`
- `Incline DB Press`: Set 1 `30kg × 10`, Set 2 `30kg × 10`, Set 3 `32kg × 8`

Checking or unchecking a set should immediately recalculate the completed-sets badge (starting at `2 / 9`) and the Total Volume across completed sets (starting at `1,280 kg`, i.e., `80×8 + 80×8`). Let me tap `+ Add Set` on each exercise to append a new set row, and let the weight/reps values be editable if I want to tweak them mid-workout.

Also include rest-timer preset chips (`60s`, `90s`, `120s`, defaulting to `90s`) with a clear readout like `Rest: 90s` that updates when I switch chips — just keep it manual with no auto-running countdown timer when the screen loads. Make it feel crisp and easy to tap with sweaty hands at the gym; visual styling is up to you.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single `` ```dart `` code block.
