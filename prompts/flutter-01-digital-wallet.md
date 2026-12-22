---
id: flutter-01-digital-wallet
title: Ledgerly Digital Wallet Home Screen
category: flutter
skill: layout-hierarchy
difficulty: medium
expected_file: main.dart
code_lang: dart
---

Build a personal finance and digital wallet home screen in Flutter for **Ledgerly**, designed with strong visual hierarchy, crisp spacing, and polished Material 3 styling. Use realistic financial data throughout (no placeholder or lorem ipsum text).

### Visual & Layout Requirements
- **Header**: Personalized greeting (`Good morning, Maya`), subtle subtitle or date, and a notification bell `IconButton` with an active unread count badge.
- **Total Balance & Virtual Debit Card**:
  - Prominent total balance summary (e.g., `$18,452.90`) paired with a styled virtual debit card.
  - The debit card must use a rich multi-stop gradient, a `CustomPaint` subtle geometric pattern overlay, cardholder name, expiry date, network mark, masked card number (`•••• •••• •••• 4829`), and a working eye-icon toggle that switches between masked and revealed digits (`4532 8910 3341 4829`).
- **Quick Actions**: Row of 4 rounded action buttons (`Send`, `Request`, `Top Up`, `More`) with Material icons, clear labels, and feedback on tap (e.g., a `SnackBar` or subtle confirmation sheet).
- **Monthly Spending Budget Card**: Shows spent vs. budget (e.g., `$2,340 of $3,500`), remaining percentage/amount, and a clean segmented or rounded linear progress bar with category breakdown legend.
- **Recent Transactions**: Grouped under `Today` and `Yesterday` section headers with at least 7 realistic transactions (e.g., coffee shop, grocery, payroll deposit, transit, cloud subscription, transfer, pharmacy), each with a colored category icon container, merchant name, timestamp/category subtitle, and signed color-coded amount (`-$14.80`, `+$3,250.00`).
- **Bottom Navigation**: `NavigationBar` with 4 interactive destinations (`Home`, `Cards`, `Analytics`, `Settings`). `Home` is selected and fully populated on initial load; switching tabs displays clean, populated summary/placeholder views for the other tabs.
- **Responsive Tablet Layout**: On tablet widths (`>= 720dp`), avoid overly stretched full-width rows—lay out the wallet summary, virtual card, and budget in a balanced two-column arrangement alongside the recent transactions feed (or cleanly centered within a max-width container).

### Rendering & Stability Requirements
- The default initial frame must render the richest populated `Home` state immediately (no splash screen or empty gate) with zero `RenderFlex overflowed` warnings or runtime exceptions.
- Do **not** use `Timer.periodic` or infinite unbounded animations that never settle; keep transitions subtle and finite so golden widget tests using `pump` render deterministically.

### Output Contract
- Return a single self-contained `main.dart` targeting Flutter 3.x (Material 3, `useMaterial3: true`, null-safe Dart).
- Use **zero third-party packages** (only `dart:*`, `package:flutter/material.dart`, `package:flutter/cupertino.dart`, `package:flutter/services.dart`).
- Do **not** use `Image.network` or local asset images; use Material `Icons`, `CustomPaint`, gradients, and styled shapes only.
- Entry point MUST be exact:
  ```dart
  void main() => runApp(const BenchApp());
  ```
  with a top-level `class BenchApp extends StatelessWidget` (or `StatefulWidget`) providing `const BenchApp({super.key});`, and `debugShowCheckedModeBanner: false` on `MaterialApp`.
- Must render cleanly with zero overflow errors at both phone (`390×844` logical px) and tablet (`1024×768` logical px) sizes.
- Wrap the complete file inside a single fenced `` ```dart `` code block with no commentary outside it.
