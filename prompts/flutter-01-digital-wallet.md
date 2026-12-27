---
id: flutter-01-digital-wallet
title: Ledgerly Digital Wallet Home
category: flutter
skill: layout-hierarchy
difficulty: medium
expected_file: main.dart
code_lang: dart
---

Build a personal wallet home screen in Flutter called **Ledgerly** with realistic financial data. Show a greeting header (like `Good morning, Maya` with a notification icon) and a prominent total balance of `$8,420.50`, paired with a styled virtual debit card drawn with a subtle `CustomPaint` geometric pattern. Mask the card number by default (`•••• •••• •••• 4829`) and add a working eye toggle to reveal/hide the full digits (`4532 8910 3341 4829`).

Add a quick actions row (`Send`, `Request`, `Top Up`, `More`) and a monthly budget progress card showing `$1,640` spent of `$2,500`. Below that, list these 7 transactions grouped under `Today` and `Yesterday`:
- Today: `Blue Bottle Coffee` (Food, `-$6.80`), `Metro Transit` (Travel, `-$45.00`), `CloudHost Billing` (Bills, `-$29.00`)
- Yesterday: `Fresh Market Groceries` (Food, `-$84.20`), `City Electric` (Bills, `-$112.50`), `Uber Airport` (Travel, `-$58.40`), `Ramen House` (Food, `-$24.00`)

Give me category filter chips (`All`, `Food`, `Travel`, `Bills`) that filter the transaction list and recalculate the visible spend total (e.g. `Food` = `$115.00`, `Travel` = `$103.40`, `Bills` = `$141.50`, `All` = `$359.90`). Wrap the app in a 4-tab bottom `NavigationBar` (`Home`, `Cards`, `Analytics`, `Settings`) with populated placeholder views on the other tabs, and adapt the layout nicely on tablet widths.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
