---
id: web-03-checkout-stepper
title: Kiln & Grain Multi-Step Checkout
category: web
skill: forms-validation
difficulty: medium
expected_file: index.html
code_lang: html
---

Build a 3-step checkout flow for **Kiln & Grain**, a small-batch coffee roaster. The three steps should be **Shipping**, **Payment**, and **Review**, with an order summary that stays handy across all steps.

Pre-populate the cart with these 3 items (subtotal should start at $72.00, 8% tax is $5.76, total $77.76):
- Ethiopia Yirgacheffe (whole bean, 340g) — $18 × 2
- Colombia Huila (pour over grind, 340g) — $22 × 1
- Espresso Blend (espresso grind, 340g) — $14 × 1

Give each item `+` / `-` quantity buttons that recalculate subtotal, tax, and total immediately (don't let total break if qty goes down). Add a promo code input with an **Apply** button: entering `ROAST10` takes 10% off the subtotal before calculating the 8% tax (so on the starting cart: -$7.20 discount, $64.80 discounted subtotal, $5.18 tax, $69.98 total), and bad codes should show a quick inline error.

On Step 1 (Shipping), validate that required fields like Full Name and a valid Email (plus address/city/zip) are filled before letting the user click **Continue** — show clear inline error messages when they're missing. Step 2 collects card details and Step 3 lets them review everything and place a mock order with a confirmation screen. Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
