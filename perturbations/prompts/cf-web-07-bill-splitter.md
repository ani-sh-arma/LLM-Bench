---
id: cf-web-07-bill-splitter
base_id: web-07-bill-splitter
title: SplitPlate Group Dinner Receipt Splitter (Counterfactual)
category: web
skill: counterfactual
difficulty: medium
expected_file: index.html
code_lang: html
---

Build **SplitPlate**, a dinner receipt splitter for four friends: **Nadia**, **Omar**, **Tess**, and **Ken** dining in a **tax-free state (0% tax)**. Start it with these 5 dishes and default assignments (subtotal is **$100.00**):
- Mezze Platter — $20.00 (shared by all 4: Nadia, Omar, Tess, Ken)
- Lamb Kofta — $25.00 (Nadia)
- Grilled Halloumi — $15.00 (Omar)
- Saffron Chicken — $30.00 (Tess & Ken)
- Pistachio Baklava — $10.00 (Tess & Ken)

There is **0% tax ($0.00)**. Add tip buttons for **12%**, **22%**, and **25%** (default **22%**), calculated on the **$100.00** food subtotal and split proportionally by each diner's food share. Apply a **$20.00 birthday credit strictly to Nadia's share** (do not split the credit across the other friends). At the default **22%** tip ($22.00 total tip), the grand total is **$102.00** (**Nadia $16.60**, **Omar $24.40**, **Tess $30.50**, **Ken $30.50**). At **12%** tip it becomes **$92.00** (Nadia $13.60, Omar $22.40, Tess $28.00, Ken $28.00), and at **25%** tip it becomes **$105.00** (Nadia $17.50, Omar $25.00, Tess $31.25, Ken $31.25).

For each dish, put interactive diner toggle buttons (`Nadia`, `Omar`, `Tess`, `Ken`) so clicking reassigns who split that item and updates every person's owed total, tip share, Nadia's credit line, and the grand total live. Also allow adding a new dish and handle the edge case where a dish has no one assigned yet without producing NaN.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
