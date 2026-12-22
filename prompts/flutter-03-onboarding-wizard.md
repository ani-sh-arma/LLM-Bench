---
id: flutter-03-onboarding-wizard
title: Pulsefit 3-Step Onboarding Wizard
category: flutter
skill: forms-states
difficulty: medium
expected_file: main.dart
code_lang: dart
---

Build a 3-step onboarding and training preference wizard in Flutter for **Pulsefit**, a personalized fitness and daily habit app. Focus on clean form validation, clear step progression, and responsive layout across phone and tablet screens (no lorem ipsum).

### Visual & Layout Requirements
- **Header & Progress Bar**: Branded top bar with `Step X of 3` label, step title, and a smooth finite linear progress indicator (`LinearProgressIndicator` or animated bar) reflecting steps 1–3.
- **Persistent Footer Controls**: Fixed bottom bar with `Back` (disabled or hidden on Step 1) and primary `Continue` button (`Create Plan` on Step 3).
- **Step 1 — Your Profile (Default Visible)**:
  - `Form` with 3 `TextFormField`s: **Full Name**, **Email Address**, and **Age**.
  - Include realistic hint text (e.g., `Jordan Alvarez`, `jordan@pulsefit.io`, `29`) and clear helper/icon styling, starting with empty inputs ready for validation (plus an optional "Fill Demo Profile" action chip if helpful).
  - Real validation on `Continue` that blocks advancing when invalid and displays inline error messages cleanly without any overflow.
- **Step 2 — Goals & Cadence**:
  - Multi-select goal cards or chips (e.g., `Strength & Conditioning`, `5K Running`, `Daily Mobility`, `Better Sleep`, `Core & Posture`) requiring at least one selection.
  - Interactive days-per-week `Slider` (`1` to `7` days) with live numeric badge (`4 days / week`).
  - Preferred reminder time `ChoiceChip` group (`Morning · 7:00 AM`, `Midday · 12:30 PM`, `Evening · 6:30 PM`).
- **Step 3 — Review & Completion**:
  - Clean summary review card displaying the user's entered name, email, age, selected goals, weekly cadence, and reminder time.
  - Tapping `Create Plan` transitions smoothly to a polished completion state showing a confirmation badge/icon, generated weekly plan summary, and a `Start Over` / `Reset` button.
- **Scrolling & Tablet Constraint**: Wrap each step's form body inside `SingleChildScrollView` and constrain content to a centered max width (e.g., `560–640dp`) on tablet so inputs remain well-proportioned.

### Rendering & Stability Requirements
- The default initial frame must render Step 1 completely (header, progress bar, all 3 labeled input fields with hints, and footer controls) with zero `RenderFlex overflowed` warnings or runtime exceptions—even when validation errors appear.
- Do **not** use `Timer.periodic` or infinite unbounded animations; keep transitions finite so golden screenshot tests using `pump` settle cleanly.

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
