---
id: web-14-meeting-timezone
title: MeridianSync Global Team Timezone Planner
category: web
skill: scheduling-logic
difficulty: hard
expected_file: index.html
code_lang: html
---

Create a global team meeting planner called MeridianSync so I can find a decent call slot across four offices without doing mental UTC math. Use these 4 cities with standard fixed offsets and 9am–6pm local working hours:
- San Francisco (UTC-8)
- London (UTC+0)
- Bengaluru (UTC+5:30)
- Tokyo (UTC+9)

Default the selected meeting hour to `14:00` UTC (which is 06:00 in San Francisco, 14:00 in London, 19:30 in Bengaluru, and 23:00 in Tokyo). Give me an interactive 24-hour scrubber slider and clickable hour grid/timeline covering 00:00–23:00 UTC so sliding or clicking any hour updates all four cities' local times right away.

For each city, show the current local time, offset label, and a status badge based on local time: `Working` (09:00–17:59), `Stretch` (07:00–08:59 or 18:00–20:59), or `Off-Hours` (everything else). Also compute an overall overlap score or summary (like how many cities are in Working/Stretch hours) and highlight the best UTC hours on the timeline. Add a `12h` / `24h` clock toggle that updates every displayed time cleanly.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
