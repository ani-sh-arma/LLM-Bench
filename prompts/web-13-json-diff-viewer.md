---
id: web-13-json-diff-viewer
title: DiffTree Side-by-Side JSON Comparator
category: web
skill: developer-tool
difficulty: hard
expected_file: index.html
code_lang: html
---

Build a side-by-side JSON diff tool called DiffTree for comparing API config snapshots. Preload the left editor ("Staging") and right editor ("Production") with these two configs:

Staging:
`{"service":"checkout-api","version":"2.4.0","debug":true,"timeoutMs":5000,"database":{"host":"db-staging.internal","poolSize":10,"ssl":false},"features":{"applePay":true,"retryQueue":true}}`

Production:
`{"service":"checkout-api","version":"2.4.1","timeoutMs":5000,"region":"us-east-1","database":{"host":"db-prod.internal","poolSize":10,"ssl":false},"features":{"applePay":true,"retryQueue":true,"fraudGuard":true}}`

That gives us 2 added keys (`region`, `features.fraudGuard`), 1 removed key (`debug`), 2 modified values (`version`, `database.host`), and several unchanged nested keys. Show live summary counters for Added, Removed, and Changed, plus a clean visual diff view that clearly distinguishes added, removed, modified, and unchanged fields with nested key paths.

Add a toggle between "All Keys" and "Changes Only" so I can hide unchanged fields, and maybe a "Swap" or "Format JSON" button for convenience. Both JSON textareas should re-diff live as I edit them, and if either side has invalid JSON, show a clear inline parse-error badge instead of crashing or wiping the UI.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
