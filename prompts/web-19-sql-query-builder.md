---
id: web-19-sql-query-builder
title: QueryCraft Visual SQL Filter & Table
category: web
skill: developer-tool
difficulty: hard
expected_file: index.html
code_lang: html
---

Build a visual SQL filter builder called QueryCraft backed by an in-memory 12-row `orders` table so I can explore order records by stacking filter rules instead of typing SQL by hand. Preload these exact 12 rows:
- `ORD-1041` | Maya Lin | NA | Paid | $420
- `ORD-1042` | Lucas Meyer | EU | Paid | $1,280
- `ORD-1043` | Priya Nair | APAC | Pending | $315
- `ORD-1044` | Devon Brooks | NA | Refunded | $89
- `ORD-1045` | Sofia Rossi | EU | Paid | $640
- `ORD-1046` | Kenji Sato | APAC | Paid | $960
- `ORD-1047` | Hannah Abbott | NA | Pending | $150
- `ORD-1048` | Tomas Novak | EU | Refunded | $45
- `ORD-1049` | Aisha Patel | APAC | Paid | $520
- `ORD-1050` | Noah Carter | NA | Paid | $785
- `ORD-1051` | Chloe Dubois | EU | Pending | $230
- `ORD-1052` | Mateo Silva | NA | Paid | $346

That starts with 12 rows, $5,780 total revenue, and $481.67 average order value. Let me add and remove filter rules where each rule picks a column (`region`, `status`, `amount`, `customer`, `id`), an operator (`=`, `!=`, `>`, `<`, `>=`, `<=`, `contains`), and a value, plus an `AND` / `OR` toggle that combines the active rules. Include a couple of quick one-click filter chips or a clear button too.

As rules change, update a live read-only SQL preview showing `SELECT * FROM orders` (plus the generated `WHERE ...` clause), re-filter the table immediately, and recalculate the `Rows`, `Total Revenue`, and `Avg Order` summary cards. Handle zero matching rows nicely with an empty state and `$0` stats.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
