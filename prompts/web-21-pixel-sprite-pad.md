---
id: web-21-pixel-sprite-pad
title: BitGrid 16x16 Pixel Sprite Editor
category: web
skill: spatial-interactive
difficulty: hard
expected_file: index.html
code_lang: html
---

I want to build **BitGrid**, a lightweight 16×16 pixel sprite editor in the browser for sketching little game icons and avatars.

Open it with a cute starter sprite already drawn on the 16×16 canvas — something recognizable like a small red heart or retro robot — so the user immediately sees it working and has something to tweak. Give me an 8-color palette to pick from (with a clear active swatch), plus three drawing tools: `Pencil`, `Eraser`, and `Bucket Fill` (flood-filling contiguous matching pixels). Let clicking and dragging paint smoothly across cells without accidentally selecting text.

Include a `Mirror-X` toggle that mirrors strokes horizontally across the centerline, an `Undo` button that steps back through previous strokes, a `Clear Grid` button to wipe the canvas, a live 1:1 miniature preview canvas updating as you draw, and a filled-pixel counter (something like `42 / 256 pixels`). Make the workspace feel crisp and focused like a real pixel tool, leaving the palette, layout, and styling up to you.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
