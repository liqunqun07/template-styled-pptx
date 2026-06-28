#!/usr/bin/env bash
# probe_env.sh — find the tools this skill needs and print how to call them.
#
# The single most useful thing this does: locate a python interpreter that has
# python-pptx. The default `python3` on a Mac is often an old pyenv/system 3.6
# WITHOUT python-pptx, while a Homebrew python (3.10+/3.14) DOES have it. Don't
# assume python-pptx is unavailable — probe for it. The path it prints is the
# one to use for deck_kit.py and any python-pptx work.
#
# Usage: bash probe_env.sh
set -u

echo "=== python interpreters with python-pptx (use one of these) ==="
FOUND=""
SEEN=""
for p in /opt/homebrew/bin/python3 /usr/local/bin/python3 \
         "$(command -v python3 2>/dev/null)" \
         "$HOME/.pyenv/shims/python3" python3.12 python3.11 python3.10; do
  [ -z "$p" ] && continue
  command -v "$p" >/dev/null 2>&1 || [ -x "$p" ] || continue
  REAL="$("$p" -c 'import sys;print(sys.executable)' 2>/dev/null)"
  [ -z "$REAL" ] && REAL="$p"
  case " $SEEN " in *" $REAL "*) continue ;; esac
  SEEN="$SEEN $REAL"
  INFO="$("$p" -c 'import sys,pptx;print(sys.version.split()[0],"pptx",pptx.__version__)' 2>/dev/null)"
  if [ -n "$INFO" ]; then
    echo "  OK  $REAL   ($INFO)"
    # prefer a modern (>=3.8) interpreter for deck_kit.py
    MODERN="$("$p" -c 'import sys;print(int(sys.version_info[:2]>=(3,8)))' 2>/dev/null)"
    if [ "$MODERN" = "1" ] && { [ -z "$FOUND" ] || [ "$FOUND_MODERN" != "1" ]; }; then
      FOUND="$REAL"; FOUND_MODERN="1"
    elif [ -z "$FOUND" ]; then
      FOUND="$REAL"; FOUND_MODERN="0"
    fi
  fi
done
if [ -z "$FOUND" ]; then
  echo "  (none found) -> install with:  /opt/homebrew/bin/python3 -m pip install python-pptx"
  echo "  Until then, the python-pptx path is unavailable; use the pptxgenjs build path."
else
  echo
  echo ">>> Use this python for deck_kit.py:  $FOUND"
  # does it also have python-docx (needed by extract_docx.py for docx sources)?
  if "$FOUND" -c 'import docx' 2>/dev/null; then
    echo ">>> python-docx: present (docx extraction will work)"
  else
    echo ">>> python-docx: MISSING ->  $FOUND -m pip install python-docx   (only needed for .docx sources)"
  fi
  if "$FOUND" -c 'import PIL' 2>/dev/null; then
    echo ">>> Pillow (PIL): present (contact_sheet.py will work)"
  else
    echo ">>> Pillow: MISSING ->  $FOUND -m pip install pillow   (only needed for contact sheets)"
  fi
fi

echo
echo "=== renderers (for QA) ==="
SOFFICE="/Applications/LibreOffice.app/Contents/MacOS/soffice"
[ -x "$SOFFICE" ] || SOFFICE="$(command -v soffice || command -v libreoffice || true)"
[ -n "$SOFFICE" ] && echo "  soffice : $SOFFICE" || echo "  soffice : MISSING (needed to render pptx->pdf for QA)"
command -v pdftoppm >/dev/null 2>&1 && echo "  pdftoppm: $(command -v pdftoppm)" || echo "  pdftoppm: MISSING (poppler; needed pdf->jpg). brew install poppler"
command -v node >/dev/null 2>&1 && echo "  node    : $(command -v node)  (only needed for the pptxgenjs build path)" || echo "  node    : MISSING (only needed for pptxgenjs path)"

echo
echo "Note: write your build script + outputs under \$HOME (e.g. ~/.cache/<task>/)."
echo "Sandboxes often block writes to /tmp and outside the repo/home."
