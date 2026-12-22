---
id: web-06-edge-case-inbox
title: Cairn Notification Center & Edge Cases
category: web
skill: edge-cases
difficulty: medium
expected_file: index.html
code_lang: html
---

You are building a notification center and preferences console for **Cairn**, an enterprise operations and compliance workspace, engineered to withstand hostile text inputs, theme switching, skeleton loading, and empty states.

## Role & Brand Context
- **Cairn** routes audit exports, approval mentions, and pipeline alerts to busy operations leads who rely on crisp scannability across desktop and mobile viewports.

## Visual & Layout Requirements
- **Working Light / Dark Theme Toggle**:
  - Implement semantic CSS custom properties (`--bg`, `--surface`, `--surface-elevated`, `--text`, `--text-muted`, `--border`, `--accent`) maintaining strong contrast in both Light and Dark modes.
- **Header, Filter Tabs & Action Controls**:
  - Tabs for **All**, **Unread** (displaying exact badge text `999+`), **Mentions**, and **Archived**.
  - Action buttons for **Mark all read** and **Preview Skeleton** (toggle).
- **Mandatory Hostile Edge-Case Strings (Visible on Initial `All` View)**:
  - Ensure all flex/grid containers use proper shrinking/wrapping rules (`min-width: 0`, `overflow-wrap: anywhere` / controlled ellipsis) so these exact strings appear cleanly on initial load with **zero horizontal overflow or text clipping** at `1440×900` and `390×844`:
    1. Long unbroken filename: `quarterly_financial_reconciliation_2026_final_v12_approved_by_ops_team.csv`
    2. Long display name & email: `Alexandria Maximilian-Constantinople III` / `alexandria.constantinople.operations@international-logistics-corp.example.com`
    3. Unread badge text: `999+`
- **Preferences Panel / Drawer**:
  - Include a compact notification preferences panel or toggleable drawer with accessible switch controls (`role="switch"`, `aria-checked`) for Delivery Alerts, @Mentions, Weekly Digest, and Security Escalations.

## Functional & State Requirements
- Default initial load renders the **richest populated state**: the `All` tab active, realistic compliance notifications including the exact hostile edge-case strings above, `999+` unread badge, and preferences controls immediately visible.
- **Read State Interactions**: Users can toggle individual notifications between read and unread or click **Mark all read** to clear unread indicators cleanly.
- **Empty State (`Archived` Tab)**: Selecting **Archived** displays a crafted empty state with an inline `<svg>` illustration, explanatory text, and a **Back to All** / reset CTA button.
- **Skeleton Preview**: Toggling **Preview Skeleton** replaces the notification feed with animated CSS shimmer skeleton rows of matching proportions, then restores the live list when toggled off.

## Output Contract
- Return a single self-contained `index.html` with embedded `<style>` and `<script>` (vanilla HTML/CSS/JS only).
- Do NOT use external CDNs, external fonts, or external image URLs (`http://`/`https://` requests will be blocked during testing). Use thoughtful system font stacks, CSS, and inline `<svg>` / data URIs only.
- Must look great and have zero horizontal page overflow at both `1440×900` (desktop) and `390×844` (mobile).
- Wrap the complete file inside a single fenced `` ```html `` code block with no commentary outside it.
