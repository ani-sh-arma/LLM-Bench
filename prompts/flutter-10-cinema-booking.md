---
id: flutter-10-cinema-booking
title: ReelHouse Cinema Seat Picker
category: flutter
skill: spatial-interactive
difficulty: hard
expected_file: main.dart
code_lang: dart
---

Build **ReelHouse**, a cinema seat-picking and booking screen for **Dune: Messiah**.

Show showtime chips for `4:15 PM`, `7:30 PM`, and `10:00 PM` (switching showtimes should feel responsive, e.g. updating the selected time and clearing/separating picks), a `CustomPaint` curved screen indicator at the top of the theater, and a `6×8` seat map (Rows `A`–`F`, seats `1`–`8`, clearly labeled like `B3`, `E5`).

Rows `A`–`D` are **Standard** (`$14`) and Rows `E`–`F` are **VIP** (`$20`). Pre-mark these 10 seats as already booked so they can't be selected: `A3`, `B6`, `C4`, `C5`, `D4`, `D5`, `E3`, `E4`, `F2`, and `F7`. Add a simple legend for Available, Selected, Booked, and VIP.

Tapping an available seat toggles it on/off, showing the chosen seat labels (like `B3, E5`) and the live total price right in a summary/footer bar. Pressing `Book Tickets` should open a confirmation dialog or bottom sheet summarizing the movie, showtime, seats, and total. Style it however you think looks great.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
