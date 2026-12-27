---
id: web-12-color-contrast-lab
title: ChromaCheck WCAG Contrast & Palette Lab
category: web
skill: design-tool
difficulty: medium
expected_file: index.html
code_lang: html
---

I need a lightweight WCAG 2.1 color contrast checker called ChromaCheck to quickly test foreground and background pairs before I put them in a UI. Start it with foreground `#1E293B` on background `#F8FAFC` (roughly 14.0:1 contrast).

Give me editable hex inputs synced with native color pickers for both colors, a "Swap Colors" button, and live WCAG 2.1 calculations showing the exact contrast ratio plus clear Pass/Fail badges for AA Normal (4.5:1), AA Large (3:1), AAA Normal (7:1), and AAA Large (4.5:1). Show a live text preview box using those two colors across a heading, body paragraph, and button label so I can eyeball readability.

Also include 3 quick preset buttons I can click to test common pairs:
- Slate on Snow (`#1E293B` / `#F8FAFC`)
- Teal on Mint (`#0F766E` / `#F0FDFA`)
- Muted Gray (`#94A3B8` / `#FFFFFF` — a failing low-contrast pair around 2.56:1)

Finally, generate a 5-step lightness ramp from the current foreground color with each swatch's hex code and contrast ratio against the current background, letting me click a swatch to copy its hex or apply it as the foreground.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
