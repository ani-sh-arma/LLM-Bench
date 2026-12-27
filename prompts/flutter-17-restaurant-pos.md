---
id: flutter-17-restaurant-pos
title: BistroPOS Table Order & Bill Calc
category: flutter
skill: dense-data
difficulty: hard
expected_file: main.dart
code_lang: dart
---

I need a Flutter restaurant POS screen called BistroPOS for taking orders at `Table 7`. Put four category tabs at the top — `Starters`, `Mains`, `Drinks`, and `Desserts` — backed by this 10-item menu:
- Starters: `Bruschetta` ($9), `Burrata Salad` ($12), `Calamari` ($11)
- Mains: `Truffle Pasta` ($21), `Grilled Salmon` ($24), `Herb Chicken` ($19)
- Drinks: `Matcha Latte` ($6), `Sparkling Water` ($4)
- Desserts: `Tiramisu` ($8), `Panna Cotta` ($7)

Start `Table 7` with two items already in the order: 1× `Bruschetta` and 1× `Truffle Pasta` (`$30.00` subtotal). Tapping a menu item adds it to the ticket (or increments its quantity if it's already there), and every order line should have `+/-` quantity steppers that remove the line when quantity drops to 0.

Calculate the bill live using `10%` service charge and `5%` tax (both calculated on the subtotal), so the starter bill shows `$3.00` service, `$1.50` tax, and a `$34.50` Grand Total. Add a split-bill stepper from `1` to `6` guests (defaulting to `2` guests, `$17.25` per person) so staff can quote per-person totals on the fly. Design the menu and ticket split however works best on phone vs tablet.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single `` ```dart `` code block.
