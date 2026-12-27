---
id: flutter-25-invoice-builder
title: BillCraft Freelance Invoice Builder
category: flutter
skill: forms-validation
difficulty: hard
expected_file: main.dart
code_lang: dart
---

I need a freelance invoice builder app called BillCraft with an `Edit` / `Preview` toggle at the top. Start in `Edit` mode with client `Northstar Studio`, invoice number `#INV-2026-041`, and these 3 prefilled line items:
- `UI Architecture` — `12` hrs × `$95` = `$1,140`
- `Flutter Prototype` — `8` hrs × `$110` = `$880`
- `Design QA` — `4` hrs × `$80` = `$320`

That gives a `$2,340` subtotal, a `10%` tax rate (`$234`), and a `$2,574` total. Let me edit the tax % field directly (changing `10` to `20` should immediately recalculate tax to `$468` and total to `$2,808`), edit line items or remove them, and tap `Add Line Item` to append a new row with live totals everywhere.

When I switch to `Preview`, render a crisp, client-ready invoice document showing `Northstar Studio`, `#INV-2026-041`, the itemized table, subtotal, tax line, and grand total without edit chrome. Lay it out nicely for both narrow phone screens and wide tablet previews.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single `` ```dart `` code block.
