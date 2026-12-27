---
id: web-24-transit-route
title: MetroLoop Schematic Transit Planner
category: web
skill: spatial-interactive
difficulty: hard
expected_file: index.html
code_lang: html
---

I need **MetroLoop**, a clean interactive metro route planner with an inline SVG schematic map showing two intersecting lines (6 stops each, with 2 shared transfer stations so 10 unique stations total):
- **Blue Line:** `Northgate`, `Cedar`, `Central`, `Riverfront`, `Harbor`, `Bayview`
- **Amber Line:** `Westpark`, `Central`, `Midtown`, `Harbor`, `TechHub`, `Airport`

`Central` and `Harbor` are the transfer hubs. Count `3` minutes per stop-to-stop hop and add a `4` minute transfer penalty whenever switching lines. Default the trip to `Northgate` → `Airport` on load.

Give me Origin and Destination dropdowns plus a `Swap` button to flip them. Compute the shortest route live using real graph/Dijkstra search, show the step-by-step path, stop count, a transfer badge when a transfer is required (e.g. `1 transfer` vs `Direct`), and estimated travel time (for `Northgate` → `Airport` that's 6 hops + 1 transfer = `22 min`). Highlight the active route clearly on the SVG schematic map, and also let users click stations on the map if they want. Design the map geometry and visual aesthetic however you think reads best.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
