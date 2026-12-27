---
id: web-15-drum-sequencer
title: Pulse808 16-Step Drum Sequencer
category: web
skill: creative-audio
difficulty: hard
expected_file: index.html
code_lang: html
---

Build a browser-based 16-step drum machine called Pulse808 with 4 tracks: `Kick`, `Snare`, `Hi-Hat`, and `Clap`. Preload it with a fun working groove right out of the box (for example, kick on 1/5/9/13, snare on 5/13, hi-hat on every odd step, clap on 13) so the grid looks alive immediately and shows the active step count.

Every pad should toggle on/off when clicked and immediately update the total active steps readout. Give me a `Play` / `Stop` transport button that steps through columns 1–16 with a moving playhead highlight and synthesizes punchy drum sounds using the Web Audio API (no audio files). Please guard the AudioContext setup safely with try/catch so environments without audio hardware or headless browsers never throw errors and the visual playhead still advances cleanly.

Add a BPM slider from 60 to 180 (default 120) that updates the tempo readout and playback speed live, a `Clear` button to wipe all pads, and preset pattern buttons for `House` and `Hip-Hop` that load distinct grooves and update the active step count.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
