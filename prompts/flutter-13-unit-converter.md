---
id: flutter-13-unit-converter
title: MetricFlow Engineering Unit Converter
category: flutter
skill: calculator-logic
difficulty: medium
expected_file: main.dart
code_lang: dart
---

I'm putting together **MetricFlow**, a fast engineering unit converter with 4 category tabs: `Length`, `Weight`, `Temp`, and `Data`.

Open on `Length` with a default input of `100` `km` converting to `mi` (`62.14`). Give it a clean numeric input field, From and To unit selectors, and a `Swap` button that flips the two units and immediately recalculates (so swapping `100` `mi` → `km` gives `160.93`).

Each category should have practical units — for example:
- `Length`: `km`, `mi`, `m`, `ft`, `yd`, `in`
- `Weight`: `kg`, `lb`, `g`, `oz`
- `Temp`: `°C`, `°F`, `K` (switching to `Temp` with `100` should show `100 °C` → `212 °F`)
- `Data`: `B`, `KB`, `MB`, `GB`, `TB`

Below the main conversion card, show a quick multi-unit reference list converting the current value into every other unit in that category at once. Make the numbers super readable and leave the design choices to you.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
