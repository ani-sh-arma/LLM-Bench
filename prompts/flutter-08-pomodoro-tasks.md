---
id: flutter-08-pomodoro-tasks
title: FocusDeck Pomodoro & Task Queue
category: flutter
skill: workflow-state
difficulty: medium
expected_file: main.dart
code_lang: dart
---

Help me build **FocusDeck**, a deep-work Pomodoro timer paired with a simple focus task queue.

Give it three mode buttons — `Focus` (`25:00`), `Short Break` (`05:00`), and `Long Break` (`15:00`) — that update a `CustomPaint` circular timer ring and countdown readout. The timer must start paused and idle on load (no `Timer.periodic` running automatically at startup), with working `Start` / `Pause` and `Reset` buttons. Only start a timer after the user explicitly presses `Start`.

Below or beside the timer, include a task queue pre-loaded with these 5 tasks (2 already checked off, so it starts at `2/5` complete):
- `Draft API schema notes` (done)
- `Review PR #142 comments` (done)
- `Refactor checkout reducer` (open)
- `Write widget golden tests` (open)
- `Prep sprint demo slides` (open)

Checking or unchecking a task should update the completed count live, and include a straightforward way to add a new task (an input + `Add` button or a quick sheet/dialog). Leave the styling and responsive layout up to you.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single ```dart code block.
