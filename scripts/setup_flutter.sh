#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$ROOT_DIR"

if ! command -v flutter >/dev/null 2>&1; then
  echo "Error: 'flutter' was not found on PATH. Install Flutter and ensure its bin/ directory is on PATH." >&2
  exit 1
fi

FLUTTER_BIN="$(readlink -f "$(command -v flutter)")"
FLUTTER_ROOT="$(dirname "$(dirname "$FLUTTER_BIN")")"
FONTS_SRC="$FLUTTER_ROOT/bin/cache/artifacts/material_fonts"
RUNNER_DIR="$ROOT_DIR/flutter_runner"

if [ ! -f "$RUNNER_DIR/pubspec.yaml" ]; then
  echo "Creating flutter_runner/..."
  flutter create --no-pub --platforms=linux --project-name flutter_runner "$RUNNER_DIR"
else
  echo "flutter_runner/pubspec.yaml already exists; updating assets and test harness..."
fi

mkdir -p "$RUNNER_DIR/assets/fonts" "$RUNNER_DIR/test/goldens"

FONT_FILES=(
  "Roboto-Regular.ttf"
  "Roboto-Medium.ttf"
  "Roboto-Bold.ttf"
  "Roboto-Light.ttf"
  "Roboto-Italic.ttf"
  "Roboto-BoldItalic.ttf"
  "MaterialIcons-Regular.otf"
)

copied_fonts=0
for font in "${FONT_FILES[@]}"; do
  if [ -f "$FONTS_SRC/$font" ]; then
    cp -f "$FONTS_SRC/$font" "$RUNNER_DIR/assets/fonts/$font"
    copied_fonts=$((copied_fonts + 1))
  else
    echo "Warning: font not found at $FONTS_SRC/$font" >&2
  fi
done
echo "Copied $copied_fonts font file(s) to flutter_runner/assets/fonts/."

cp -f "$ROOT_DIR/templates/bench_golden_test.dart" "$RUNNER_DIR/test/bench_golden_test.dart"
rm -f "$RUNNER_DIR/test/widget_test.dart"

echo "Running flutter pub get in flutter_runner/..."
(cd "$RUNNER_DIR" && flutter pub get)

# Copy CupertinoIcons.ttf from the resolved pub-cache package if available.
python3 - "$RUNNER_DIR" <<'PY' || true
import json, shutil, sys, urllib.parse
from pathlib import Path

runner = Path(sys.argv[1])
pkg_cfg = runner / ".dart_tool" / "package_config.json"
if not pkg_cfg.is_file():
    sys.exit(0)
data = json.loads(pkg_cfg.read_text(encoding="utf-8"))
for pkg in data.get("packages", []):
    if pkg.get("name") == "cupertino_icons":
        root_uri = pkg.get("rootUri", "")
        if root_uri.startswith("file://"):
            pkg_root = Path(urllib.parse.unquote(urllib.parse.urlparse(root_uri).path))
        else:
            pkg_root = (pkg_cfg.parent / root_uri).resolve()
        ttf = pkg_root / "assets" / "CupertinoIcons.ttf"
        if ttf.is_file():
            dst = runner / "assets" / "fonts" / "CupertinoIcons.ttf"
            shutil.copy2(ttf, dst)
            print(f"Copied CupertinoIcons.ttf to {dst}")
        break
PY

echo "Flutter runner setup complete."
