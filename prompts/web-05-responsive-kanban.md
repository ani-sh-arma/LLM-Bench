---
id: web-05-responsive-kanban
title: Relay Sprint Board
category: web
skill: workflow-state
difficulty: hard
expected_file: index.html
code_lang: html
---

Create a sprint issue board called **Relay** with four columns: **Backlog**, **In Progress**, **In Review**, and **Done**. Seed it with these 10 tickets (each has a priority and story points):
- Backlog: `REL-101` Refactor webhook retry backoff (High, 3 pts), `REL-102` Export CSV from billing ledger (Med, 5 pts), `REL-103` Update empty-state illustrations (Low, 2 pts)
- In Progress: `REL-104` Add SSO SAML callback validation (High, 8 pts), `REL-105` Mobile drawer gesture polish (Med, 5 pts), `REL-106` Cache org permissions lookup (High, 3 pts)
- In Review: `REL-107` Rate-limit public token endpoint (High, 5 pts), `REL-108` Fix timezone offset in digests (Low, 2 pts)
- Done: `REL-109` Dark mode contrast audit (Med, 3 pts), `REL-110` Remove deprecated v1 search flag (Low, 2 pts)

Each column header should display its live ticket count and total story points (initially 10, 16, 7, and 5 pts). Include a search box and priority filter pills (`All`, `High`, `Med`, `Low`) that filter the visible tickets. Add a **New Issue** button that opens a form or modal to create a ticket (title, column, priority, points) and appends it right away. Also put simple move controls on each card (like left/right buttons or a column dropdown — drag-and-drop as a bonus is great too) so moving a ticket immediately recalculates both columns' counts and story-point totals.

Make the board pleasant to use on both wide desktop screens and smaller mobile viewports. Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
