---
id: flutter-16-kanban-mobile
title: SprintPocket Adaptive Kanban Board
category: flutter
skill: workflow-state
difficulty: hard
expected_file: main.dart
code_lang: dart
---

Can you build a lightweight Kanban board called SprintPocket for our mobile sprint tracking? We need three columns — `To Do`, `Doing`, and `Done` — with column item counts that stay up to date whenever cards move or get added. On a phone width it should show compact column tabs so you only browse one column at a time without crowding, and on tablet widths it should lay out all three columns side by side.

Here are the 8 starter cards to seed it with (title + priority badge):
- To Do: `OAuth refresh bug` (High), `Export CSV` (Medium), `Offline queue retry` (Low)
- Doing: `Dark mode tokens` (High), `Invoice PDF layout` (Medium), `Search keyboard shortcuts` (Low)
- Done: `Push notification opt-in` (Medium), `Empty state copy` (Low)

Give every card a clear `Move` button that advances it to the next column (`To Do` -> `Doing` -> `Done`, and for cards in `Done` either cycle back to `To Do` or show a disabled/reopen action), updating the counts immediately. Also include an `Add Task` button that opens a dialog or bottom sheet where you can enter a task title, pick a priority (defaulting to Medium), and save it into `To Do`. Keep the layout and styling clean and easy to scan — I'll leave the visual polish up to you.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single `` ```dart `` code block.
