---
id: web-25-keyboard-shortcuts
title: KeyDeck Command Palette & Shortcut Trainer
category: web
skill: accessibility-ui
difficulty: medium
expected_file: index.html
code_lang: html
---

Build **KeyDeck**, a keyboard shortcut reference and practice trainer for an IDE with a command-palette feel. Preload these 14 actions across 4 categories:
- `Navigation`: Quick Open (`Ctrl+P`), Go to Symbol (`Ctrl+Shift+O`), Go to Line (`Ctrl+G`), Go to Definition (`F12`)
- `Editing`: Command Palette (`Ctrl+Shift+P`), Toggle Comment (`Ctrl+/`), Multi-Cursor Select (`Ctrl+D`), Format Document (`Shift+Alt+F`)
- `Git`: Source Control (`Ctrl+Shift+G`), Stage Changes (`Ctrl+Enter`), Open Diff (`Alt+D`)
- `View`: Toggle Sidebar (`Ctrl+B`), Toggle Terminal (``Ctrl+` ``), Zen Mode (`Ctrl+K Z`)

Include a live search input that filters actions by name or shortcut, category tabs (`All`, `Navigation`, `Editing`, `Git`, `View`), and a `High Contrast` theme toggle that visibly switches the color scheme for accessibility. Also add a `Quiz` mode tab where the app prompts one action at a time and shows 4 shortcut choices so I can pick the right one, tracking a live score and streak counter with instant right/wrong feedback and a Next/Retry flow. Choose a clean, sharp visual design with crisp keycap styling and strong focus states.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
