---
id: web-05-responsive-kanban
title: Relay Responsive Issue Tracker Board
category: web
skill: responsive-adaptive
difficulty: hard
expected_file: index.html
code_lang: html
---

You are building a responsive Kanban issue tracker workspace for **Relay**, a fast issue-tracking and sprint execution tool for product engineering teams.

## Role & Brand Context
- Engineering leads and developers use **Relay** to triage bugs, balance sprint WIP, and move tickets from backlog through review to release.
- Design a crisp, focused product workspace with subtle slate surfaces, clear card elevation, semantic priority indicators, and compact information density.

## Visual & Layout Requirements
- **Collapsible Left Navigation Rail**:
  - On `1440×900` desktop: persistent left rail with `Relay` workspace mark, navigation items (`Board`, `Triage`, `Roadmap`, `Releases`), and a toggle button collapsing it between full labels and compact icon-only mode.
  - On `390×844` mobile: collapse the rail behind a top-bar hamburger menu button that opens an accessible slide-over drawer with a dismissible backdrop.
- **Top Workspace Bar**:
  - Board title (`Core Platform — Sprint 24`), live search input, priority filter (`All`, `Urgent`, `High`, `Medium`, `Low`), and a primary **New Issue** button.
- **4-Column Kanban Board**:
  - Columns: **Backlog**, **In Progress**, **In Review**, and **Done**, populated with **11+ realistic engineering cards** distributed across all four columns (with live column counters).
  - Each card displays: priority icon/label, monospace ID (`REL-142`, etc.), concise title, 1–2 tag chips (`API`, `Auth`, `UI`, `Perf`, `Infra`), assignee initials or inline `<svg>` avatar, and subtask/comment counts.

## Functional & State Requirements
- Default initial load shows the **richest populated state** with all 4 columns and all 11+ issue cards visible immediately.
- **New Issue Modal**: Accessible modal dialog (`role="dialog"`, Escape and close button support) creating a new issue with title, priority, target column, and tag, assigning the next `REL-###` ID and rendering it immediately.
- **Accessible Move-Card Controls**: Include explicit keyboard- and touch-friendly move controls on every card (such as previous/next column arrow buttons or a compact column selector, alongside optional desktop drag-and-drop) so reordering across columns works cleanly on both mobile and desktop.
- **Strict Overflow Containment**: Columns scroll cleanly inside the board container with **zero outer page horizontal overflow** at both `1440×900` and `390×844`.

## Output Contract
- Return a single self-contained `index.html` with embedded `<style>` and `<script>` (vanilla HTML/CSS/JS only).
- Do NOT use external CDNs, external fonts, or external image URLs (`http://`/`https://` requests will be blocked during testing). Use thoughtful system font stacks, CSS, and inline `<svg>` / data URIs only.
- Must look great and have zero horizontal page overflow at both `1440×900` (desktop) and `390×844` (mobile).
- Wrap the complete file inside a single fenced `` ```html `` code block with no commentary outside it.
