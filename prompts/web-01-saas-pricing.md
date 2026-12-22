---
id: web-01-saas-pricing
title: Tracebeam SaaS Pricing Page
category: web
skill: layout-hierarchy
difficulty: medium
expected_file: index.html
code_lang: html
---

You are building a responsive SaaS pricing page for **Tracebeam**, a developer observability and distributed tracing platform for engineering teams.

## Role & Brand Context
- **Tracebeam** provides real-time OpenTelemetry span ingestion, tail-based sampling, latency flamegraphs, and incident alerting.
- Use a crisp, high-contrast engineering aesthetic with clear typographic hierarchy, disciplined spacing, subtle hairline borders, and a top navigation bar featuring an inline `<svg>` Tracebeam mark, 3 concise links (`Product`, `Pricing`, `Docs`), and a `Start Free` button.

## Visual & Layout Requirements
- **Hero & Billing Toggle**:
  - Value-driven headline, concise supporting copy, and an accessible **Monthly / Annual** segmented toggle with a prominent `Save 20%` pill badge.
- **3-Tier Pricing Grid**:
  1. **Starter** — `$0/mo` (50k spans/mo, 7-day retention, 2 team seats, basic trace search, community support).
  2. **Team** — `$49/mo` monthly (`$39/mo` billed annually, 20% off), visually elevated with a stronger border/surface and a **Recommended** badge (5M spans/mo, 30-day retention, unlimited seats, Slack & PagerDuty routing, anomaly alerts).
  3. **Enterprise** — `Custom` (unlimited spans, 365-day retention, SAML/OIDC SSO, dedicated VPC collector, 99.99% uptime SLA).
- **Feature Comparison Matrix**:
  - Structured table below the cards with at least **10 realistic feature rows** grouped under **Ingestion & Retention**, **Querying & Alerting**, and **Security & Support**.
  - Render clear accessible check and dash SVG/text markers (`Included` / `Not included` screen-reader clarity).
  - Ensure mobile usability at `390px` (e.g., contained horizontal scroll container or sticky first column) with zero page-level horizontal overflow.
- **FAQ Accordion**:
  - 4-item accessible accordion (`button` triggers with `aria-expanded` and `aria-controls`) covering span overage protection, switching billing intervals, SOC 2 Type II compliance, and self-hosted collector deployment.

## Functional & State Requirements
- Default initial load renders the **richest populated state** immediately: Monthly active, all 3 pricing cards, full 10+ row comparison matrix, and interactive FAQ ready (never a blank or skeleton screen).
- Toggling **Monthly / Annual** smoothly updates the Team tier price (`$49` ↔ `$39`), updates billing cadence notes (`per month` vs `per month, billed annually`), and reflects the 20% savings state.
- All copy must be authentic observability content with zero placeholder or lorem ipsum text.

## Output Contract
- Return a single self-contained `index.html` with embedded `<style>` and `<script>` (vanilla HTML/CSS/JS only).
- Do NOT use external CDNs, external fonts, or external image URLs (`http://`/`https://` requests will be blocked during testing). Use thoughtful system font stacks, CSS, and inline `<svg>` / data URIs only.
- Must look great and have zero horizontal page overflow at both `1440×900` (desktop) and `390×844` (mobile).
- Wrap the complete file inside a single fenced `` ```html `` code block with no commentary outside it.
