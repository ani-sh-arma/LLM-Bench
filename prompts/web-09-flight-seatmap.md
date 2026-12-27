---
id: web-09-flight-seatmap
title: AeroDeck Aircraft Cabin Seat Picker
category: web
skill: spatial-interactive
difficulty: hard
expected_file: index.html
code_lang: html
---

Build **AeroDeck**, an interactive flight seat selector for 2 passengers: **Priya** and **Jonah**. The cabin has **12 rows** in a 3-3 layout (`A`, `B`, `C` | aisle | `D`, `E`, `F`), with each seat showing its code (like `1C`, `6B`, `12F`) so it's easy to pick.

Use these fee tiers:
- **Rows 1–3**: Extra Legroom (`+$45`)
- **Row 6**: Exit Row (`+$35`)
- **All other rows (4–5, 7–12)**: Standard (`$0`)

Mark these 14 seats as already occupied and unclickable: `1A`, `1B`, `2D`, `3F`, `4C`, `5B`, `6A`, `6F`, `7E`, `8A`, `9D`, `10C`, `11E`, `12B`.

Let the user switch between Priya and Jonah (or auto-advance to the next unassigned passenger) and click available seats to assign them. Clicking a seat that's already assigned to one of them should unassign or reassign cleanly, and the summary panel should show each passenger's assigned seat, tier label, individual fee, and live total seat fees (starting at $0). Include a legend showing Available, Occupied, Selected, Extra Legroom, and Exit Row.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
