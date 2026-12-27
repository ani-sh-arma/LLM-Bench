---
id: flutter-06-edge-case-profile
title: Parcela Account & Edge-Case Orders
category: flutter
skill: edge-cases
difficulty: medium
expected_file: main.dart
code_lang: dart
---

I'm building the account and order history screen for **Parcela**, a logistics app, and I really want to stress-test it with ugly real-world strings so nothing overflows or clips on a narrow phone or a wider tablet.

Put a Light/Dark theme toggle in the AppBar, three tabs for `Active`, `Delivered`, and `Returns` (defaulting to `Active`), and a `Skeleton` preview toggle that swaps the order list for clean static placeholder cards when turned on. The `Returns` tab should show a friendly empty state with a button like `Start a Return` that gives some quick feedback when tapped.

On the initial `Active` tab, make sure these exact strings appear right away without any overflow errors:
- Name: `Alexandria Maximilian-Constantinople III`
- Email: `alexandria.constantinople.operations.department@international-logistics-corp.example.com`
- Tracking ID: `PRCL-2026-INTL-99887766554433221100-EXPRESS-PRIORITY-NORTH`
- Order total: `$12,489,320.00`
- 5 order tags that wrap nicely: `Customs Cleared`, `Temperature Controlled`, `Fragile · Crated`, `Signature Required`, and `Insured Priority`

Add a couple more realistic shipments under `Active` (like `PRCL-2026-EU-44102` for `$4,280.50` to Berlin) and `Delivered` (like `PRCL-2026-APAC-88219` for `$18,940.00` to Singapore, and `PRCL-2026-US-30112` for `$1,125.00` to Austin) so the tabs feel real. Design and layout are completely up to you — just keep everything crisp and readable.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
