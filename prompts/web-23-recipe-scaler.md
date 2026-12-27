---
id: web-23-recipe-scaler
title: Mise Recipe Scaler & Unit Converter
category: web
skill: calculator-logic
difficulty: medium
expected_file: index.html
code_lang: html
---

Create **Mise**, an interactive cooking recipe card for **Miso Butter Ramen** that scales quantities and converts units on the fly.

Start at `4` servings in `Metric` mode with these 8 ingredients:
- Ramen Noodles — `400g`
- Chicken Broth — `1200ml`
- White Miso — `60g`
- Unsalted Butter — `40g`
- Soft Eggs — `4`
- Scallions — `60g`
- Shiitake — `160g`
- Soy Sauce — `30ml`

Add a `+/-` servings stepper (from `1` to `16`) that scales every ingredient live, plus a `Metric` / `US` unit toggle that converts grams to ounces (e.g. `400g` -> `14.1 oz`) and milliliters to cups (e.g. `1200ml` -> `5.1 cups` or `5 cups`, keeping clean rounding). Include 4–5 short cooking steps and make both the ingredients and the steps checkable, updating a live prep progress indicator as items get checked off. Feel free to design the recipe card layout, typography, and colors however feels inviting and easy to read in a kitchen.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
