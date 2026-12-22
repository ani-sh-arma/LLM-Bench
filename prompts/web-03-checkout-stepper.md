---
id: web-03-checkout-stepper
title: Kiln & Grain Checkout Stepper
category: web
skill: forms-states
difficulty: medium
expected_file: index.html
code_lang: html
---

You are building a 3-step e-commerce checkout experience for **Kiln & Grain**, an independent specialty coffee roaster and ceramic ware workshop.

## Role & Brand Context
- **Kiln & Grain** ships small-batch single-origin roasts and stoneware brewing gear directly from their roastery.
- Craft a warm, tactile editorial commerce aesthetic using warm stone/parchment surfaces, deep espresso ink, terracotta/copper accents, and an inline `<svg>` Kiln & Grain emblem plus clean SVG product thumbnails.

## Visual & Layout Requirements
- **Interactive 3-Step Progress Stepper**:
  - **1. Shipping**, **2. Delivery & Payment**, and **3. Review & Confirm** (users can navigate back to earlier completed steps).
- **Two-Column Desktop / Stacked Mobile Layout**:
  - **Main Form Panel**:
    - *Step 1 (Shipping)*: Full name, email address, street address, city, state/province, postal code, and country selector.
    - *Step 2 (Delivery & Payment)*: Delivery speed radio cards (**Standard Roast Ground — Free** vs. **Express Roastery Air — $12.00**, dynamically recalculating totals), cardholder name, **auto-spaced card number input** (`4242 4242 4242 4242`), expiry (`MM/YY`), and CVC (`3–4` digits).
    - *Step 3 (Review & Confirm)*: Structured read-only summary of shipping destination, chosen delivery tier, masked card details, and **Place Order** button.
  - **Persistent Sticky Order Summary Sidebar**:
    - Pre-populated with 2–3 authentic items (e.g., *Ethiopia Guji Natural — 340g*, *Kiln House Espresso — 1kg*, *Stoneware V60 Dripper*), working `-` / `+` quantity steppers, a promo code field accepting `ROAST10` for **10% off** (with clear inline error text for unrecognized codes), and itemized Subtotal, Discount, Shipping, Tax, and Total.

## Functional & State Requirements
- Default initial load presents the **richest populated state**: Step 1 active, realistic cart items pre-loaded, and live order totals immediately rendered (never an empty cart or blank screen).
- Strict client-side validation prevents advancing from Step 1 or Step 2 with invalid/missing fields, applying `aria-invalid="true"`, `aria-describedby` linked to clear inline error copy, and clearing errors as inputs become valid.
- Submitting Step 3 transitions to a polished **Order Confirmation** state displaying an order ID, estimated roast-and-ship date, and final itemized receipt.

## Output Contract
- Return a single self-contained `index.html` with embedded `<style>` and `<script>` (vanilla HTML/CSS/JS only).
- Do NOT use external CDNs, external fonts, or external image URLs (`http://`/`https://` requests will be blocked during testing). Use thoughtful system font stacks, CSS, and inline `<svg>` / data URIs only.
- Must look great and have zero horizontal page overflow at both `1440×900` (desktop) and `390×844` (mobile).
- Wrap the complete file inside a single fenced `` ```html `` code block with no commentary outside it.
