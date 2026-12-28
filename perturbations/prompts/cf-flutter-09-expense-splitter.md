---
id: cf-flutter-09-expense-splitter
base_id: flutter-09-expense-splitter
title: SplitNest Group Trip Expense Splitter (Counterfactual)
category: flutter
skill: counterfactual
difficulty: medium
expected_file: main.dart
code_lang: dart
---

I want to build **SplitNest**, a lightweight group trip expense splitter for three travelers: `Mina`, `Ravi`, and `Zoe`.

Pre-load these 4 shared expenses (all split equally among the 3 travelers):
- `Airbnb` — `$360` (paid by `Mina`)
- `Car Rental` — `$150` (paid by `Ravi`)
- `Groceries` — `$60` (paid by `Mina`)
- `Fuel` — `$30` (paid by `Zoe`)

That totals **`$600`** (**`$200`** each), so display each traveler's exact net balance (`Mina +$220`, `Ravi -$50`, `Zoe -$170`) along with a simplified settlement list showing who pays whom (`Zoe pays Mina $170`, `Ravi pays Mina $50`).

Include an `Add Expense` button that opens a simple form or bottom sheet with a description/title field, an amount field, and a "Paid by" picker for the three travelers. When a new expense is saved, immediately recalculate the total, per-person share, net balances, and settlements. Pick whatever clean visual style fits best.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
