---
id: web-11-loan-amortizer
title: HomeCalc Mortgage & Extra Payment Simulator
category: web
skill: calculator-logic
difficulty: medium
expected_file: index.html
code_lang: html
---

Build me a mortgage calculator called HomeCalc where I can see how much extra monthly payments actually save over the life of a loan. Default it to a $420,000 home price, $84,000 down payment (so a $336,000 loan), 6.5% annual interest rate, and a 30-year term — that should start at about $2,124/month principal and interest and ~$428,549 in total interest.

Let me edit the home price, down payment, interest rate, and loan term, and give me an extra monthly payment slider from $0 to $1,000 (starting at $0). Whenever anything changes, recalculate the monthly payment, total interest paid, payoff date/duration, and highlight the exact total interest saved and months/years shaved off compared to making no extra payments.

Include a clean inline SVG chart comparing remaining principal vs. cumulative interest over time (showing the baseline vs. accelerated curve when extra payments are above $0), plus a yearly amortization schedule table that I can expand/collapse to see year-by-year principal, interest, extra paid, and ending balance.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
