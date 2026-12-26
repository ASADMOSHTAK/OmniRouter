#!/usr/bin/env bash
# Build SmartSales-OS.zip — the sellable bundle — from this folder.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="$HERE/dist"
mkdir -p "$OUT"
ZIP="$OUT/SmartSales-OS.zip"
rm -f "$ZIP"
(
  cd "$HERE"
  zip -r "$ZIP" . \
    -x "./dist/*" "./.git/*" "*/__pycache__/*" "*.pyc" >/dev/null
)
echo "built: $ZIP"
ls -lh "$ZIP"
echo "contents:"
unzip -l "$ZIP" | tail -n +2 | head -40
