---
id: web-01-saas-pricing
title: Tracebeam Pricing & Seat Estimator
category: web
skill: pricing-math
difficulty: medium
expected_file: index.html
code_lang: html
---

I need a pricing page for **Tracebeam**, a developer observability tool. We have three plans:
- **Starter**: $0/mo (free tier for side projects, up to 2 seats, 50k spans/day, 3-day retention)
- **Team**: $49/seat/mo — mark this one as our recommended plan (unlimited traces up to 5M spans/day, 30-day retention, Slack & PagerDuty alerts, SSO)
- **Enterprise**: Custom pricing (dedicated cluster, 1-year retention, SAML/SCIM, 99.99% SLA, named support engineer)

Add a Monthly / Annual billing toggle where annual gives 20% off ($39.20/seat/mo on Team, or $39 if you prefer whole dollars — just be consistent). Include an interactive seat slider or stepper that defaults to 5 seats so Team initially shows $245/mo on monthly billing (and updates live as you switch billing or move the seats — e.g. 5 seats on annual is $196/mo at $39.20/seat).

Below the cards, put a quick feature comparison table across the three plans and a clickable FAQ accordion with these 4 questions (write concise, realistic answers):
1. Can I change seats mid-month?
2. What happens if we go over our trace limit?
3. Is there a free trial for the Team plan?
4. Do you offer annual invoicing for Enterprise?

Feel free to design the layout, colors, and typography however looks best for a sharp developer SaaS. Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
