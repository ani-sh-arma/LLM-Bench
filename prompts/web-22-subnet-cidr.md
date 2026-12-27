---
id: web-22-subnet-cidr
title: NetSlice IPv4 CIDR Subnet Calculator
category: web
skill: developer-tool
difficulty: medium
expected_file: index.html
code_lang: html
---

Build **NetSlice**, a fast browser-based IPv4 CIDR subnet calculator I can use while planning home-lab and VPC networks.

Default the calculator to `192.168.10.42/24` on load. Let me edit the IPv4 address in a text input (with a helpful inline message if I type an invalid address) and change the CIDR prefix length using a range slider from `/8` to `/32`. Whenever either changes, recalculate and display the core subnet details right away:
- Network Address (defaults to `192.168.10.0`)
- Broadcast Address (defaults to `192.168.10.255`)
- Subnet Mask (defaults to `255.255.255.0`)
- Usable Hosts (defaults to `254`, handling `/31` and `/32` sensibly) and usable host range

Also include a visual 32-bit binary bar showing which bits belong to the network portion vs. the host portion, updating live as the prefix moves. Add a `Split Subnet` button that divides the current block in half and displays the two child subnets (for the default `/24`, that should show `192.168.10.0/25` and `192.168.10.128/25` with their ranges and usable host counts). Handle the visual design and layout however you think looks cleanest for a developer tool.

Keep everything in one self-contained index.html (vanilla HTML/CSS/JS, no external CDNs or image URLs, inline SVG/Canvas is fine) that works nicely on desktop and mobile, and return it inside a single ```html code block.
