---
id: flutter-09-expense-splitter
title: TripPot Group Trip Expense Splitter
category: flutter
skill: calculator-logic
difficulty: medium
expected_file: main.dart
code_lang: dart
---

I want to build **TripPot**, a lightweight group trip expense splitter for four friends: `Aarav`, `Bea`, `Carlos`, and `Dana`.

Pre-load these 4 shared expenses (all split equally among the 4 people):
- `Hotel` — `$240` (paid by `Aarav`)
- `Dinner` — `$96` (paid by `Bea`)
- `Train Tickets` — `$120` (paid by `Carlos`)
- `Museum Passes` — `$64` (paid by `Aarav`)

That totals `$520` (`$130` each), so show each friend's exact net balance (`Aarav +$174`, `Bea -$34`, `Carlos -$10`, `Dana -$130`) along with a simplified settlement list showing who pays whom (for example: `Dana pays Aarav $130`, `Bea pays Aarav $34`, `Carlos pays Aarav $10`).

Include an `Add Expense` button that opens a simple form or bottom sheet with a description/title field, an amount field, and a "Paid by" picker for the four friends. When a new expense is saved, immediately recalculate the total, per-person share, net balances, and settlements. Pick whatever clean visual style fits best.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
