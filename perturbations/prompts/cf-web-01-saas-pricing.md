---
id: cf-web-01-saas-pricing
base_id: web-01-saas-pricing
title: PulseTrace Pricing & Seat Estimator (Counterfactual)
category: web
skill: counterfactual
difficulty: medium
expected_file: index.html
code_lang: html
---

I need a pricing page for **PulseTrace**, a distributed tracing and latency tool. We have three plans:
- **Free**: $0/mo (personal tier for hobby apps, up to 2 seats, 25k spans/day, 3-day retention)
- **Growth**: $64/seat/mo — mark this one as our recommended plan (up to 10M spans/day, 30-day retention, Slack & Opsgenie alerts, SSO)
- **Scale**: Custom pricing (dedicated cluster, 1-year retention, SAML/SCIM, 99.99% SLA, named solutions engineer)

Add a Monthly / Annual billing toggle where annual gives **25% off** ($48/seat/mo on Growth). Include an interactive seat slider or stepper that defaults to **8 seats** so Growth starts at **$512/mo** on monthly billing and switches to **$384/mo** on annual billing, updating live as seats change. Also include a **+10% Priority SLA** add-on checkbox that multiplies the Growth plan total by `1.10` — so on 8 seats it bumps monthly billing from `$512` to **`$563.20/mo`** (`+$51.20`), and annual billing from `$384` to **`$422.40/mo`** (`+$38.40`).

Below the cards, put a compact feature comparison table across the three plans and a clickable FAQ accordion with these 4 questions (write concise, realistic answers):
1. Can I adjust seat count mid-cycle?
2. What happens if we exceed our span quota?
3. Does the Priority SLA cover weekend incidents?
4. Do you offer annual invoicing for Scale?

Feel free to design the layout, colors, and typography however looks best for a sharp developer SaaS. Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
