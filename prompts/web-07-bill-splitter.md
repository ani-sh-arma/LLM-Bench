---
id: web-07-bill-splitter
title: TabSplit Group Dinner Receipt Splitter
category: web
skill: calculator-logic
difficulty: medium
expected_file: index.html
code_lang: html
---

Build **TabSplit**, a quick dinner receipt splitter for four friends: **Maya**, **Dev**, **Lin**, and **Sam**. Start it with these 6 dishes and default assignments (subtotal is $116.00):
- Truffle Fries — $14.00 (shared by all 4: Maya, Dev, Lin, Sam)
- Spicy Ramen — $18.00 (Maya)
- Mushroom Risotto — $24.00 (Dev)
- Salmon Bowl — $22.00 (Lin)
- Wood-Fired Pizza — $26.00 (Dev & Sam)
- Tiramisu — $12.00 (Maya & Lin)

Tax is **8.5%** split proportionally based on each person's share of the food subtotal ($9.86 total tax). Add tip buttons for **15%**, **18%**, and **20%** (default **18%**), calculated on the pre-tax subtotal and also split proportionally — so initially the grand total is **$146.74** (Maya $34.79, Dev $51.23, Lin $39.85, Sam $20.87). At 20% tip it becomes $149.06, and at 15% it becomes $143.26.

For each dish, put interactive diner toggle buttons (`Maya`, `Dev`, `Lin`, `Sam`) so you can click to reassign who split that item and watch everyone's owed total, tax share, tip share, and the grand total update live. Also allow adding a new dish if someone wants to tack on an extra drink or dessert, and handle the edge case where a dish has no one assigned yet without producing NaN.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
