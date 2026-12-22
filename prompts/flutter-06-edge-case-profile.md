---
id: flutter-06-edge-case-profile
title: Parcela Account & Edge-Case Order History
category: flutter
skill: edge-cases
difficulty: medium
expected_file: main.dart
code_lang: dart
---

Build a resilient account and order history screen in Flutter for **Parcela**, engineered specifically to handle extreme text lengths, theme switching, loading skeletons, and empty states without layout breakage (no lorem ipsum).

### Visual & Layout Requirements
- **AppBar & Theme Toggle**: Include a working Light / Dark `ThemeMode` toggle `IconButton` directly in the `AppBar` that switches between balanced `ThemeData.light(useMaterial3: true)` and `ThemeData.dark(useMaterial3: true)` color schemes.
- **Navigation Tabs & Loading Toggle**:
  - 3 interactive tabs (`Active`, `Delivered`, `Returns`) using `TabBar` / segmented switcher, with `Active` selected by default.
  - Include a `"Loading Skeleton"` `FilterChip` toggle in the header/controls area. When enabled, replace the order list with clean static placeholder skeleton cards (no infinite shimmer animation required).
- **Mandatory Hostile Edge-Case Strings (Visible on Initial `Active` View)**:
  You MUST render these exact strings immediately on the initial `Active` view with zero `RenderFlex overflowed`, zero text overlap, and readable wrapping or controlled truncation at both `390px` and `1024px`:
  - Display name: `Alexandria Maximilian-Constantinople III`
  - Email: `alexandria.constantinople.operations.department@international-logistics-corp.example.com`
  - Order tracking code: `PRCL-2026-INTL-99887766554433221100-EXPRESS-PRIORITY-NORTH`
  - Large currency amount: `$12,489,320.00`
  - At least 5 wrapping status/item chips on the top order card laid out with `Wrap` (e.g., `Customs Cleared`, `Temperature Controlled`, `Fragile · Crated`, `Signature Required`, `Insured Priority`).
- **Additional Orders & Empty State**:
  - `Active` and `Delivered` tabs each show realistic shipment cards with status badges, item counts, destination summaries, and totals.
  - `Returns` tab must display a crafted empty state featuring a styled icon/illustration container, clear explanatory title and subtitle, and a working CTA button (e.g., `Start a Return` showing a confirmation `SnackBar`).

### Rendering & Stability Requirements
- The default initial frame must render the populated profile header + `Active` tab containing all mandatory edge-case strings immediately with zero `RenderFlex overflowed` warnings or runtime exceptions.
- Do **not** use `Timer.periodic` or infinite unbounded animations (use static skeleton boxes when `"Loading Skeleton"` is active) so golden screenshot tests using `pump` settle immediately.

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
