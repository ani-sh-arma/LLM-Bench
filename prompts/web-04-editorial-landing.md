---
id: web-04-editorial-landing
title: Monolith Architecture Journal Issue 14
category: web
skill: expressive-ui
difficulty: hard
expected_file: index.html
code_lang: html
---

I'm putting together a landing page for **Monolith — Issue 14: Adaptive Timber**, an independent architecture and craft journal. Open with an editorial hero featuring custom inline SVG architectural art (like an elevation drawing, timber truss geometry, or layered building facade — make it feel intentional and crafted, not a random box).

Below the hero, list these 5 essays with their author, reading time, short excerpt, and tag:
- "Cross-Laminated Cantilevers" — Elena Vance · 8 min read · `Structure`
- "Joinery Without Steel" — Kenji Takahashi · 6 min read · `Craft`
- "Mid-Rise Timber in Nordic Cities" — Freja Lindholm · 11 min read · `Urban`
- "Acoustic Mass in Glulam Halls" — Mateo Alvarez · 7 min read · `Structure`
- "Reclaimed Cedar and Salt Air" — Hannah Okafor · 5 min read · `Craft`

Wire up a tag filter (`All`, `Structure`, `Craft`, `Urban`) that filters the essay list cleanly without touching the hero, plus a **Save** / bookmark button on each essay that updates a visible saved reading-list counter (clicking again un-saves it). Finish with a newsletter signup form that validates the email address and shows an inline error for invalid input or a friendly confirmation when valid.

Pick a strong editorial look and typography pairing that fits a print-inspired architecture magazine. Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
