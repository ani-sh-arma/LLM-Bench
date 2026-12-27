---
id: web-20-hospital-triage
title: PulseWard ER Triage & Bed Board
category: web
skill: dense-data
difficulty: hard
expected_file: index.html
code_lang: html
---

Build a dense, scannable ER triage and bed board dashboard called PulseWard. Set up 8 total beds: 5 occupied (`Bed 1`–`Bed 5`) and 3 available (`Bed 6`–`Bed 8`), giving a live occupancy KPI of `5/8` occupied and `3` free.

Preload these 9 patients across ESI acuity levels 1–5 (`Critical`, `Emergent`, `Urgent`, `Less Urgent`, `Non-Urgent`) with vitals and wait times:
- Elena Vance | 68F | ESI 1 `Critical` | Chest pain, diaphoretic | HR 128, BP 88/54, SpO2 91% | Wait 2m | `Bed 1`
- Marcus Thorne | 52M | ESI 1 `Critical` | Respiratory distress | HR 116, BP 102/68, SpO2 87% | Wait 4m | `Bed 2`
- Sonia Kapoor | 41F | ESI 2 `Emergent` | Severe abdominal pain | HR 104, BP 118/74, SpO2 98% | Wait 12m | `Bed 3`
- Julian Ortiz | 29M | ESI 2 `Emergent` | Open forearm fracture | HR 98, BP 124/80, SpO2 99% | Wait 18m | `Bed 4`
- Claire Bennett | 74F | ESI 3 `Urgent` | Persistent high fever | HR 102, BP 112/70, SpO2 95% | Wait 26m | `Bed 5`
- David Kim | 35M | ESI 3 `Urgent` | Kidney stone flank pain | HR 92, BP 138/86, SpO2 99% | Wait 34m | Waiting
- Amara Okafor | 24F | ESI 4 `Less Urgent` | Ankle sprain | HR 78, BP 116/72, SpO2 99% | Wait 49m | Waiting
- Leo Fernandez | 47M | ESI 4 `Less Urgent` | Laceration, minor bleed | HR 82, BP 126/78, SpO2 99% | Wait 56m | Waiting
- Grace Liu | 19F | ESI 5 `Non-Urgent` | Sore throat & mild cough | HR 74, BP 110/68, SpO2 100% | Wait 72m | Waiting

Include acuity filter pills (`All`, `Critical`, `Emergent`, `Urgent`, `Less Urgent`, `Non-Urgent`), a visual bed grid showing which patients occupy each bed, and an `Assign Bed` button on each waiting patient that immediately puts them into the next free bed and updates both the bed grid and the `Occupied / Free` KPIs (plus maybe a `Discharge` button on occupied beds so beds can be freed back up).

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
