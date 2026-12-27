---
id: web-16-markdown-studio
title: InkPane Split Markdown Editor & Preview
category: web
skill: editor-tool
difficulty: medium
expected_file: index.html
code_lang: html
---

Build a clean split-pane Markdown editor and live preview app called InkPane. Preload the editor with a short architecture note about a "Cache Invalidation RFC" that includes an H1 and H2 heading, some **bold** text, an inline code snippet plus a fenced code block, a bullet list, and a task checklist with at least one checked item and one unchecked item.

Write a lightweight vanilla JS Markdown-to-HTML parser (properly escaping raw HTML so preview is safe) that updates the rendered preview live as I type, including headings, bold, italic, links, blockquotes, lists, checklists, inline code, and fenced code blocks. Show live counters for words, characters, and estimated reading time.

Add compact toolbar buttons for `Bold`, `Heading`, `Code`, and `Task` that insert Markdown syntax at the cursor (or wrap selected text) and immediately re-render the preview and counters. Include a `Split` / `Write` / `Preview` view mode switch so I can focus on writing or reading whenever I want.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
