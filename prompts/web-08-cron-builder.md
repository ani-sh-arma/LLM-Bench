---
id: web-08-cron-builder
title: CronLab Visual Cron Schedule Builder
category: web
skill: developer-tool
difficulty: hard
expected_file: index.html
code_lang: html
---

I want a visual cron expression builder called **CronLab** that defaults to `*/15 9-17 * * 1-5` (every 15 minutes, between 9:00 AM and 5:59 PM, Monday through Friday).

Give me editable inputs for all 5 standard cron fields (Minute, Hour, Day of Month, Month, Day of Week) plus a raw cron expression input box — editing either the individual fields or the raw string should keep both in sync. Add 4 clickable presets:
- **Every 5 min** (`*/5 * * * *`)
- **Daily 9am** (`0 9 * * *`)
- **Weekdays 9-5** (`*/15 9-17 * * 1-5`)
- **Monthly 1st** (`0 0 1 * *`)

Show a live plain-English human description of the schedule, clear validation errors when someone types invalid syntax or out-of-range numbers (like `99 99 * * *`), and a computed list of the **next 5 scheduled run times** from the user's current local clock (implemented cleanly in JS with support for `*`, steps like `*/15`, ranges like `9-17` or `1-5`, comma lists, and exact numbers). A copy button for the cron string would also be super handy.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
