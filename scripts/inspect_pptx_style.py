# -*- coding: utf-8 -*-
"""
inspect_pptx_style.py — recon a .pptx so you can match or edit its style.

Use it two ways:
  * on a reference TEMPLATE, to read its brand color / fonts / logo, or
  * on an EXISTING deck you're fixing in-place, to learn the exact geometry,
    colors and fonts of the slides you'll keep, so rebuilt slides match.

It prints: slide size; brand-color candidates (frequency of non-grey srgbClr in
theme + slides); fonts actually used; media assets dumped to <work>/assets/media/
with pixel sizes (spot the logo: small/wide); and — for the slides you ask about
— a per-shape inventory (kind, name, x/y/w/h in inches, solid-fill color,
first-run font/size/bold/color, table dims, text preview).

Needs python-pptx. Run with a python that has it (see probe_env.sh).

Usage:
  python inspect_pptx_style.py <deck.pptx> <work_dir> [slide_spec]
    slide_spec: e.g. "29,30" or "17-21" or "all" (default: none -> summary only)
"""
import sys
import os
import re
import zipfile
import collections


def is_grey(h):
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return max(r, g, b) - min(r, g, b) < 18


def parse_spec(spec, n):
    if not spec:
        return []
    if spec == "all":
        return list(range(1, n + 1))
    out = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return out


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return
    deck, work = sys.argv[1], sys.argv[2]
    spec = sys.argv[3] if len(sys.argv) > 3 else ""
    media_dir = os.path.join(work, "assets", "media")
    os.makedirs(media_dir, exist_ok=True)

    z = zipfile.ZipFile(deck)

    # brand color: non-grey srgbClr across theme + slides, by frequency
    blob = ""
    for n in z.namelist():
        if (n.startswith("ppt/theme/") or n.startswith("ppt/slides/slide")) and n.endswith(".xml"):
            blob += z.read(n).decode("utf-8", "ignore")
    cols = [c.upper() for c in re.findall(r'srgbClr val="([0-9A-Fa-f]{6})"', blob)]
    nong = [c for c in cols if not is_grey(c) and c not in ("000000", "FFFFFF")]
    print("=== BRAND COLOR candidates (most frequent non-grey) ===")
    for c, k in collections.Counter(nong).most_common(8):
        print("  #%s  x%d" % (c, k))

    faces = collections.Counter()
    for n in z.namelist():
        if n.startswith("ppt/slides/slide") and n.endswith(".xml"):
            for f in re.findall(r'typeface="([^"]+)"', z.read(n).decode("utf-8", "ignore")):
                if f and not f.startswith("+"):
                    faces[f] += 1
    print("\n=== FONTS used (frequency) — usually mixed; unify to one pair ===")
    for f, c in faces.most_common(12):
        print("  %4d  %s" % (c, f))

    print("\n=== MEDIA dumped to %s (logo = small/wide image) ===" % media_dir)
    try:
        from PIL import Image
        have_pil = True
    except Exception:
        have_pil = False
    for n in z.namelist():
        if n.startswith("ppt/media/") and not n.endswith("/"):
            out = os.path.join(media_dir, os.path.basename(n))
            with open(out, "wb") as fh:
                fh.write(z.read(n))
            sz = ""
            if have_pil:
                try:
                    im = Image.open(out)
                    sz = " %dx%d" % im.size
                except Exception:
                    pass
            print("  %s%s" % (os.path.basename(n), sz))

    # per-slide shape inventory
    try:
        from pptx import Presentation
        from pptx.util import Emu
        from pptx.oxml.ns import qn
    except Exception:
        print("\n(python-pptx not available -> skipping per-slide geometry. "
              "Use a python that has it; see probe_env.sh)")
        return

    prs = Presentation(deck)
    slides = list(prs.slides)
    print("\n=== SLIDE SIZE: %.3f x %.3f in,  %d slides ==="
          % (Emu(prs.slide_width).inches, Emu(prs.slide_height).inches, len(slides)))

    want = parse_spec(spec, len(slides))
    for i in want:
        if i < 1 or i > len(slides):
            continue
        s = slides[i - 1]
        print("\n----- SLIDE %d -----" % i)
        for sh in s.shapes:
            x = Emu(sh.left).inches if sh.left is not None else None
            y = Emu(sh.top).inches if sh.top is not None else None
            w = Emu(sh.width).inches if sh.width is not None else None
            h = Emu(sh.height).inches if sh.height is not None else None
            geom = "x=%s y=%s w=%s h=%s" % (
                ("%.2f" % x) if x is not None else "?",
                ("%.2f" % y) if y is not None else "?",
                ("%.2f" % w) if w is not None else "?",
                ("%.2f" % h) if h is not None else "?")
            if sh.has_table:
                t = sh.table
                print("  [TABLE %dx%d] %s '%s'" % (len(t.rows), len(t.columns), geom, sh.name))
                continue
            if sh.shape_type == 13:
                print("  [PIC] %s '%s'" % (geom, sh.name))
                continue
            fill = ""
            try:
                el = sh._element
                fc = el.findall('.//' + qn('a:solidFill') + '/' + qn('a:srgbClr'))
                if fc:
                    fill = " fill=#" + fc[0].get("val")
            except Exception:
                pass
            font = ""
            if sh.has_text_frame:
                for par in sh.text_frame.paragraphs:
                    for r in par.runs:
                        sz = r.font.size.pt if r.font.size else "?"
                        font = " font=%s/%s/b=%s" % (r.font.name, sz, r.font.bold)
                        break
                    if font:
                        break
            txt = sh.text_frame.text.strip().replace("\n", "/")[:46] if sh.has_text_frame else ""
            print("  [TXT]%s%s %s '%s'" % (fill, font, geom, sh.name))
            if txt:
                print("        \"%s\"" % txt)


if __name__ == "__main__":
    main()
