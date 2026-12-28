---
id: cf-web-03-checkout-stepper
base_id: web-03-checkout-stepper
title: Hearth & Bean Multi-Step Checkout (Counterfactual)
category: web
skill: counterfactual
difficulty: medium
expected_file: index.html
code_lang: html
---

Build a 3-step checkout flow in euros (€) for **Hearth & Bean**, a specialty coffee roaster. The three steps should be **Shipping**, **Payment**, and **Review**, with an order summary that stays visible across all steps.

Pre-populate the cart with these 3 items (subtotal starts at **€80.00**, **10% VAT** is **€8.00**, total **€88.00**):
- Kenya AA (whole bean, 250g) — €20 × 2
- Guatemala Antigua (pour over grind, 250g) — €25 × 1
- House Decaf (espresso grind, 250g) — €15 × 1

Give each item `+` / `-` quantity buttons that recalculate subtotal, VAT, and total immediately (and never break if qty drops to 0). Add a promo code input with an **Apply** button: entering `BREW15` subtracts a flat **€15.00 voucher after VAT is applied** — so **10% VAT is calculated on the pre-voucher subtotal first**, then €15.00 is deducted from the taxed total (on the starting cart: €80.00 subtotal + €8.00 VAT = €88.00, minus €15.00 voucher = **€73.00 final total**). Invalid promo codes should show a quick inline error.

On Step 1 (Shipping), validate that required fields like Full Name and a valid Email (plus address/city/postal code) are filled before letting the user click **Continue**, showing clear inline error messages when missing. Step 2 collects card details and Step 3 lets them review everything and place a mock order with a confirmation screen. Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
