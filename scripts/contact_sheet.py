# -*- coding: utf-8 -*-
"""
contact_sheet.py — tile page JPGs into a grid image so you can Read several QA
pages in one shot (cheaper than reading each page separately).

ImageMagick's `montage` is often not installed on macOS; this uses Pillow, which
usually is (and is easy to add). Pair it with render_qa.sh, which produces the
per-page JPGs.

Usage:
  python contact_sheet.py <out.jpg> <cols> <page1.jpg> <page2.jpg> ...
Example:
  bash render_qa.sh deck.pptx work 80 17 21        # -> work/qa-17.jpg .. qa-21.jpg
  python contact_sheet.py work/sheet.jpg 2 work/qa-1*.jpg
"""
import sys
from PIL import Image


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        return
    out = sys.argv[1]
    cols = int(sys.argv[2])
    paths = sys.argv[3:]
    imgs = [Image.open(p) for p in paths]
    if not imgs:
        print("no images")
        return
    rows = (len(imgs) + cols - 1) // cols
    cw = max(i.width for i in imgs)
    ch = max(i.height for i in imgs)
    pad = 10
    canvas = Image.new("RGB", (cw * cols + pad * (cols + 1),
                               ch * rows + pad * (rows + 1)), "white")
    for idx, im in enumerate(imgs):
        r, c = idx // cols, idx % cols
        canvas.paste(im, (pad + c * (cw + pad), pad + r * (ch + pad)))
    canvas.save(out, quality=75)
    print("wrote %s  (%dx%d, %d pages)" % (out, canvas.size[0], canvas.size[1], len(imgs)))


if __name__ == "__main__":
    main()
