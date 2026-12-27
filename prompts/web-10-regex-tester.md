---
id: web-10-regex-tester
title: MatchForge Live Regex Playground
category: web
skill: developer-tool
difficulty: hard
expected_file: index.html
code_lang: html
---

I need a live regex tester called **MatchForge**. Default the pattern input to `(\d{1,3}(?:\.\d{1,3}){3})` with flag toggles for `g`, `i`, and `m` (`g` turned on by default).

Seed the test text with this exact 6-line server access log (so the default pattern finds 4 matches):
```
2026-11-18T09:14:22Z GET /api/v2/orders 200 142ms client=192.168.14.8
2026-11-18T09:14:29Z POST /api/v2/checkout 502 1840ms upstream=10.0.4.21
2026-11-18T09:14:35Z GET /assets/app.js 200 18ms cache=hit
2026-11-18T09:14:41Z GET /api/v2/users/882 404 34ms client=172.16.20.45
2026-11-18T09:15:02Z WARN healthcheck retry pool=primary
2026-11-18T09:15:10Z DELETE /api/v2/sessions 502 920ms upstream=203.0.113.17
```

Highlight every match inline right inside a preview of the log text, show the exact match count (e.g. `4 matches`), and display a table of matches with their capture groups and index positions. If someone types an invalid regex (like `[unclosed`), catch the error and show a clear message instead of breaking the page or freezing on zero-length matches.

Add 3 clickable preset buttons that load the pattern and re-run highlighting immediately:
- **IPv4**: `(\d{1,3}(?:\.\d{1,3}){3})` (4 matches)
- **ISO Dates**: `(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2}:\d{2})Z` (6 matches)
- **HTTP Errors**: `\b([45]\d{2})\b` (3 matches)

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
