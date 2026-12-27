---
id: web-06-edge-case-inbox
title: Cairn Notification Center Edge Cases
category: web
skill: edge-cases
difficulty: medium
expected_file: index.html
code_lang: html
---

I want to build **Cairn**, an ops notification inbox specifically stress-tested against nasty real-world text and states. Include a **Light / Dark** theme toggle, a **Skeleton** loading preview toggle, and filter tabs for **All**, **Unread**, **Mentions**, and **Archived** (make sure Archived has a thoughtful empty state explaining nothing is archived yet).

Seed the inbox with realistic ops notifications, and make sure these exact edge-case strings are visible right on initial load without breaking layout or causing horizontal overflow on desktop or mobile:
- Filename: `quarterly_financial_reconciliation_2026_final_v12_approved_by_ops_team.csv`
- User: `Alexandria Maximilian-Constantinople III`
- Email: `alexandria.constantinople.operations@international-logistics-corp.example.com`
- Badge count: `999+`

Include at least 5–6 notifications (a mix of unread, mentions, and read) with realistic timestamps and short action buttons. Users should be able to mark individual items as read or click **Mark all read**, and the unread indicator/count should update right away (plus clicking Mentions or Unread filters the list cleanly). Handle long unbroken strings gracefully with wrapping or sensible truncation so nothing clips outside its card.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
