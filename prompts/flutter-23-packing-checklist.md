---
id: flutter-23-packing-checklist
title: PackLite Carry-On Weight Checklist
category: flutter
skill: workflow-state
difficulty: medium
expected_file: main.dart
code_lang: dart
---

I'm packing for a 5-day Tokyo trip with a strict `7.0 kg` (`7000g`) carry-on limit, so build me a checklist app called PackLite. Seed it with these 10 items (5 already checked as packed, totaling `2.39 kg` / `2390g`):
- Packed: `MacBook Air` (`Tech`, `1240g`), `Rain Jacket` (`Clothing`, `420g`), `USB-C Charger` (`Tech`, `180g`), `Passport` (`Docs`, `40g`), `Merino Tees (3)` (`Clothing`, `510g`)
- Unpacked: `Running Shoes` (`Clothing`, `680g`), `Noise-Cancel Headphones` (`Tech`, `250g`), `Toiletry Pouch` (`Toiletries`, `390g`), `Compact Umbrella` (`Clothing`, `210g`), `Power Bank` (`Tech`, `220g`)

Display a live packed-count readout (`5 / 10`), a weight readout (`2.39 kg / 7.0 kg`), and a progress bar that updates every time I check or uncheck an item (e.g., packing `Running Shoes` bumps it to `3.07 kg` and `6 / 10`), turning into a warning state if I go over `7.0 kg`. Add category filter chips for `All`, `Clothing`, `Tech`, `Toiletries`, and `Docs`, plus an `Add Item` button that opens a form to add a custom item with name, gram weight, and category. Style it however you think looks cleanest.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single `` ```dart `` code block.
