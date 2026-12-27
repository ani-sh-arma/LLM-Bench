---
id: flutter-21-color-mixer
title: TintStudio RGB Color & Contrast Mixer
category: flutter
skill: creative-tool
difficulty: medium
expected_file: main.dart
code_lang: dart
---

Build a handy color mixer and contrast checker called TintStudio for designers tweaking UI tokens. Start with `#2563EB` (`R: 37`, `G: 99`, `B: 235`) shown in a prominent preview card with the hex code and sample text on top.

Give me three sliders in order for Red (`0`–`255`), Green (`0`–`255`), and Blue (`0`–`255`). As I drag any slider, update the preview swatch, hex string, RGB values, and real WCAG 2.1 contrast ratios against both White and Black (for `#2563EB` that's `5.17:1` on White with AA normal pass, and `4.06:1` on Black with AA large-text pass).

Include a `Save Swatch` button that appends the current color to a saved palette row (with a count or tappable hex chips), plus harmony tabs — `Complementary`, `Analogous`, and `Triadic` — that compute and display matching hex swatches from the current color's HSL hue. Keep the controls crisp and uncluttered; feel free to pick the layout that fits phone and tablet best.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single `` ```dart `` code block.
