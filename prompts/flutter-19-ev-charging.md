---
id: flutter-19-ev-charging
title: VoltCharge EV Battery & Cost Estimator
category: flutter
skill: expressive-ui
difficulty: hard
expected_file: main.dart
code_lang: dart
---

Can you create an EV charging planner screen called VoltCharge? Make the centerpiece a `CustomPaint` battery ring or arc gauge that visually shows the current charge level and the target charge range we're planning to add.

Use these defaults on launch:
- Battery size: `75 kWh`, electricity rate: `$0.28/kWh`
- Current charge: `34%`
- Target charge: `80%` (which needs `34.5 kWh` and costs `$9.66`)
- Charger speed toggle: `Home 11 kW` (selected by default, `~3h 08m`) vs `Fast 150 kW` (`~14m`)

Give me a single slider for Target Charge (from `34%` up to `100%`, where `100%` needs `49.5 kWh`, costs `$13.86`, and takes `4h 30m` on `Home 11 kW`), plus a clean toggle between `Home 11 kW` and `Fast 150 kW`. Every time I drag the slider or switch chargers, update the gauge, kWh needed, estimated cost, and estimated duration live. You can style the gauge and metric cards however you think looks sharp.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single `` ```dart `` code block.
