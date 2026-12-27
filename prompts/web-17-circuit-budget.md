---
id: web-17-circuit-budget
title: VoltRack Home Solar & Battery Planner
category: web
skill: interactive-planner
difficulty: hard
expected_file: index.html
code_lang: html
---

Build an interactive home backup power and solar sizing tool called VoltRack. Preload it with these 7 appliances, all checked on by default (which totals 16.4 kWh/day):
- Refrigerator: 150 W × 24 hrs/day (3.60 kWh)
- Split AC: 1200 W × 6 hrs/day (7.20 kWh)
- Workstation: 180 W × 8 hrs/day (1.44 kWh)
- Wi-Fi & Router: 20 W × 24 hrs/day (0.48 kWh)
- Induction Cooktop: 1800 W × 1.5 hrs/day (2.70 kWh)
- LED Lights: 80 W × 6 hrs/day (0.48 kWh)
- Washing Machine: 500 W × 1 hr/day (0.50 kWh)

Let me check/uncheck each appliance to include or exclude it, and adjust its daily hours (with a slider or number input). Every change should recalculate each row's kWh/day, total daily energy (kWh/day), peak simultaneous watts, recommended battery capacity in kWh (factoring in 80% usable depth of discharge, so ~20.5 kWh at default load), and how many 400W solar panels are needed (assuming 5 peak sun hours and 80% system efficiency, i.e., ~1.6 kWh per panel per day -> 11 panels at default load).

Include an inline SVG breakdown chart showing each enabled appliance's share of daily energy use, plus maybe a quick button to toggle heavy loads or reset back to defaults.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
