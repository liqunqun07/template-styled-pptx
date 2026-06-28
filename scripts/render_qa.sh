#!/usr/bin/env bash
# Render a .pptx to PDF + per-page JPGs for visual QA.
# Works around old system python3 by calling LibreOffice directly.
# Usage: render_qa.sh <deck.pptx> <out_dir> [dpi] [first] [last]
set -e
DECK="$1"; OUT="${2:-.}"; DPI="${3:-120}"; FIRST="$4"; LAST="$5"
[ -z "$DECK" ] && { echo "usage: render_qa.sh <deck.pptx> <out_dir> [dpi] [first] [last]"; exit 1; }

SOFFICE="/Applications/LibreOffice.app/Contents/MacOS/soffice"
[ -x "$SOFFICE" ] || SOFFICE="$(command -v soffice || command -v libreoffice)"
[ -z "$SOFFICE" ] && { echo "LibreOffice (soffice) not found"; exit 1; }

mkdir -p "$OUT"
"$SOFFICE" --headless --convert-to pdf --outdir "$OUT" "$DECK" >/dev/null 2>&1
PDF="$OUT/$(basename "${DECK%.*}").pdf"
[ -f "$PDF" ] || { echo "PDF conversion failed"; exit 1; }

ARGS=(-jpeg -r "$DPI")
[ -n "$FIRST" ] && ARGS+=(-f "$FIRST")
[ -n "$LAST" ]  && ARGS+=(-l "$LAST")
pdftoppm "${ARGS[@]}" "$PDF" "$OUT/qa" >/dev/null 2>&1

echo "PDF : $PDF"
echo "JPGs: $OUT/qa-*.jpg   <- Read these and hunt for overflow / overlap / clipped tables / missing 中心句"
ls "$OUT"/qa-*.jpg | head
