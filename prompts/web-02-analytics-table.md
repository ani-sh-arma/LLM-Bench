---
id: web-02-analytics-table
title: Harborline Webhook Delivery Console
category: web
skill: dense-data
difficulty: hard
expected_file: index.html
code_lang: html
---

Can you build a webhook delivery monitoring console called **Harborline**? Seed it with these 10 recent deliveries:
- `wh_901` | `/hooks/billing` | `invoice.paid` | `Delivered` | `84ms` | HTTP 200 | 1 attempt
- `wh_902` | `/hooks/orders` | `order.created` | `Delivered` | `126ms` | HTTP 200 | 1 attempt
- `wh_903` | `/hooks/shipping` | `shipment.dispatched` | `Retrying` | `940ms` | HTTP 503 | 2 attempts
- `wh_904` | `/hooks/billing` | `charge.failed` | `Failed` | `1840ms` | HTTP 500 | 5 attempts
- `wh_905` | `/hooks/users` | `user.updated` | `Delivered` | `42ms` | HTTP 200 | 1 attempt
- `wh_906` | `/hooks/orders` | `order.refunded` | `Delivered` | `118ms` | HTTP 200 | 1 attempt
- `wh_907` | `/hooks/analytics` | `usage.synced` | `Failed` | `1520ms` | HTTP 504 | 5 attempts
- `wh_908` | `/hooks/billing` | `subscription.renewed` | `Delivered` | `96ms` | HTTP 200 | 1 attempt
- `wh_909` | `/hooks/shipping` | `label.created` | `Retrying` | `780ms` | HTTP 429 | 3 attempts
- `wh_910` | `/hooks/users` | `user.invited` | `Delivered` | `64ms` | HTTP 200 | 1 attempt

At the top, compute live KPI cards straight from the dataset: success rate (60% initially), average latency (561ms across all 10), and failed count (2). I'll need a search box (filtering by ID, endpoint, or event name), status filter pills (`All`, `Delivered`, `Retrying`, `Failed`), and a way to sort by Latency ascending/descending. Clicking any row should expand or reveal its realistic JSON payload and retry attempt history with timestamps.

Design it like a clean, scannable ops dashboard — your call on the aesthetic. Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
