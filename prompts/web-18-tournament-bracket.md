---
id: web-18-tournament-bracket
title: GridCup 8-Team Tournament Bracket
category: web
skill: game-state
difficulty: hard
expected_file: index.html
code_lang: html
---

I want an interactive 8-team single-elimination tournament bracket called GridCup. Preload these 4 Quarterfinal matchups:
- Match 1: `Nova FC` vs `Ironclad`
- Match 2: `Solstice` vs `Cobalt`
- Match 3: `Apex` vs `Drift`
- Match 4: `Vanguard` vs `Echo`

Clicking either team in a match should select them as the winner and advance them into the corresponding Semifinal slot, and from there into the Final, and finally into a Champion banner once the Final is decided. Show clear progress or remaining matches, and draw clean connector lines between rounds.

Make sure changing an earlier pick handles cascading properly: if I switch a Quarterfinal winner after I already advanced the old team into the Final or Champion slot, clear out the invalidated downstream picks so the bracket never ends up in a broken state. Also include a `Reset` button to clear all picks and an `Auto-Fill` button that simulates or picks winners all the way to a Champion.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
