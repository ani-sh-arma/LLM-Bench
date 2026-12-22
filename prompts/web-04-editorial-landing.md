---
id: web-04-editorial-landing
title: Monolith Architecture Journal Issue Page
category: web
skill: expressive-design
difficulty: hard
expected_file: index.html
code_lang: html
---

You are designing a feature issue landing page for **Monolith — Issue 14: Adaptive Timber**, an independent print and digital journal of architecture, structural craft, and material ecology.

## Role & Brand Context
- **Monolith** examines how contemporary timber joinery, cross-laminated structures, and regional forestry reshape civic architecture.
- Intentionally avoid generic SaaS layouts and purple-gradient aesthetics; embrace a museum-grade editorial print sensibility with warm rag-paper tones, deep charcoal ink, muted cedar/ochre accents, and crisp typographic rules.

## Visual & Layout Requirements
- **System Serif + Sans Pairing**: Pair an expressive system serif (`Georgia, "Iowan Old Style", "Times New Roman", serif`) for display headlines and pull quotes with a clean system sans (`system-ui`) for uppercase tracked metadata, captions, and navigation.
- **Asymmetric Editorial Hero**:
  - Issue header bar (`MONOLITH`, `ISSUE 14 • AUTUMN`, edition specs), oversized asymmetric headline (`Adaptive Timber`), editorial deck paragraph, issue metadata block (Editor-in-chief, 148 pages, ISBN/edition info), and a large bespoke geometric/architectural inline `<svg>` artwork (e.g., axonometric timber joinery or laminated truss elevation).
- **Varied-Proportion Article Grid (5–6 Stories)**:
  - Present 5–6 realistic architectural essays and studio monographs arranged with intentional editorial rhythm (e.g., a wide 2-column lead essay paired with compact column briefs and a structural detail study), complete with author names, read times, and discipline tags.
  - Include at least **2 crafted inline `<svg>` illustrations/diagrams** across the page (hero artwork + secondary structural diagram or joinery study).
- **Full-Width Pull-Quote Band**: High-contrast editorial band featuring an attributed statement on living materials and long-span timber.
- **Minimalist Newsletter Footer**: Colophon, back-issue index links, and a single-input **Journal Dispatch** email subscription form with inline validation.

## Functional & State Requirements
- Default initial load renders the **richest populated state** with the complete hero, bespoke SVG artwork, all 5–6 stories, pull-quote band, and interactive footer immediately visible.
- Optional light editorial interactions (such as filtering essays by discipline or saving stories to a reading list) should feel quiet and refined.
- Newsletter signup validates email addresses inline (`aria-invalid`, crisp error/success feedback) without page reload.

## Output Contract
- Return a single self-contained `index.html` with embedded `<style>` and `<script>` (vanilla HTML/CSS/JS only).
- Do NOT use external CDNs, external fonts, or external image URLs (`http://`/`https://` requests will be blocked during testing). Use thoughtful system font stacks, CSS, and inline `<svg>` / data URIs only.
- Must look great and have zero horizontal page overflow at both `1440×900` (desktop) and `390×844` (mobile).
- Wrap the complete file inside a single fenced `` ```html `` code block with no commentary outside it.
