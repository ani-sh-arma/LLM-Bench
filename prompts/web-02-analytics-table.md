---
id: web-02-analytics-table
title: Harborline Webhook Operations Console
category: web
skill: dense-data
difficulty: hard
expected_file: index.html
code_lang: html
---

You are building a dense webhook delivery and operations console for **Harborline**, an event-driven maritime freight and customs API platform.

## Role & Brand Context
- Operations engineers use **Harborline** to audit webhook dispatches, diagnose failed endpoints, inspect JSON payloads, and verify retry schedules.
- Adopt a high-density operational UI aesthetic with crisp hairline dividers, muted neutral surfaces, semantic status pills (`Delivered`, `Retrying`, `Failed`), monospace identifiers, and `font-variant-numeric: tabular-nums` on every metric, timestamp, and latency value.

## Visual & Layout Requirements
- **Top Header & 4-Card KPI Strip**:
  - Compact workspace header with inline `<svg>` Harborline emblem and environment badge (`Production`).
  - 4 KPI cards: **Total Deliveries**, **Success Rate**, **Median Latency**, and **Active Retries**, each featuring a primary figure, directional delta badge, and a bespoke inline `<svg>` sparkline.
- **Toolbar Controls**:
  - Live search input filtering by Event ID, event topic, or destination URL.
  - Status filter pills: **All**, **Delivered**, **Retrying**, and **Failed** (with live counts).
  - Date-range dropdown (`Last 24 hours`, `Last 7 days`, `Last 30 days`) and an **Export CSV** button.
- **Webhook Delivery Table (12+ Realistic Rows)**:
  - Include 12+ maritime/logistics events (e.g., `shipment.departed`, `customs.cleared`, `vessel.berthed`, `invoice.settled`, `container.hold_placed`).
  - Columns: Expand toggle, Timestamp (sortable), Event Topic, Event ID (truncated monospace with click-to-copy button & copied feedback), Endpoint URL (truncated monospace with click-to-copy), Status badge, and Latency in `ms` (sortable).
  - Clicking a row's expand toggle opens an inline detail panel showing the formatted **JSON payload snippet** and a **retry attempt timeline** (attempt number, timestamp, HTTP status, and response time).

## Functional & State Requirements
- Default initial load shows the **richest populated state**: all 4 KPI cards, all 12+ delivery rows, and full toolbar controls immediately visible (never a blank screen).
- Search, status pills, date-range selector, and sortable Timestamp/Latency headers compose cleanly; if no rows match, show a clear empty state with a `Reset filters` button.
- **Export CSV** generates and downloads a CSV of the currently filtered rows (plus shows a non-blocking confirmation toast).
- Contain horizontal table scrolling cleanly within its table wrapper so outer page horizontal overflow remains zero at both `1440×900` and `390×844`.

## Output Contract
- Return a single self-contained `index.html` with embedded `<style>` and `<script>` (vanilla HTML/CSS/JS only).
- Do NOT use external CDNs, external fonts, or external image URLs (`http://`/`https://` requests will be blocked during testing). Use thoughtful system font stacks, CSS, and inline `<svg>` / data URIs only.
- Must look great and have zero horizontal page overflow at both `1440×900` (desktop) and `390×844` (mobile).
- Wrap the complete file inside a single fenced `` ```html `` code block with no commentary outside it.
