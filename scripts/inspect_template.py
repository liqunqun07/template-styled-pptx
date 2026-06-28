#!/usr/bin/env python3
# Inspect a reference template .pptx: brand accent color, fonts used, media assets, thumbnails.
# Python 3.6-safe (no modern type hints). Usage: inspect_template.py <template.pptx> <work_dir>
import sys, os, zipfile, re, collections, subprocess

def main():
    if len(sys.argv) < 3:
        print("usage: inspect_template.py <template.pptx> <work_dir>"); return
    tpl, work = sys.argv[1], sys.argv[2]
    media_dir = os.path.join(work, "assets", "tpl_media")
    os.makedirs(media_dir, exist_ok=True)
    z = zipfile.ZipFile(tpl)

    # --- accent color: dominant non-grey srgbClr in theme ---
    theme = ""
    for n in z.namelist():
        if n.startswith("ppt/theme/") and n.endswith(".xml"):
            theme += z.read(n).decode("utf-8", "ignore")
    cols = re.findall(r'srgbClr val="([0-9A-Fa-f]{6})"', theme)
    def is_grey(h):
        r,g,b = int(h[0:2],16),int(h[2:4],16),int(h[4:6],16)
        return max(r,g,b)-min(r,g,b) < 18
    nong = [c.upper() for c in cols if not is_grey(c) and c.upper() not in ("000000","FFFFFF")]
    accent = collections.Counter(nong).most_common(1)
    print("=== ACCENT (brand) color candidates ===")
    print("  top:", accent[0][0] if accent else "(none) — pick from thumbnail")
    print("  others:", ", ".join([c for c,_ in collections.Counter(nong).most_common(6)]))

    # --- fonts actually used in slides ---
    faces = collections.Counter()
    for n in z.namelist():
        if n.startswith("ppt/slides/slide") and n.endswith(".xml"):
            for f in re.findall(r'typeface="([^"]+)"', z.read(n).decode("utf-8","ignore")):
                if f and not f.startswith("+"): faces[f]+=1
    print("\n=== FONTS used in template slides (usually mixed -> unify) ===")
    for f,c in faces.most_common(12): print("  %4d  %s" % (c,f))

    # --- media assets (find logo/seal/wordmark) ---
    print("\n=== MEDIA assets (look for small square=seal, wide=wordmark) ===")
    try:
        from PIL import Image
        have_pil = True
    except Exception:
        have_pil = False
    for n in z.namelist():
        if "/media/" in n and not n.endswith("/"):
            data = z.read(n); base = os.path.basename(n)
            out = os.path.join(media_dir, base)
            with open(out, "wb") as fh: fh.write(data)
            size = ""
            if have_pil:
                try:
                    im = Image.open(out); size = "%dx%d" % im.size
                except Exception: pass
            print("  %-18s %8d bytes  %s" % (base, len(data), size))
    print("  -> saved to", media_dir)

    # --- thumbnails via the pptx skill if reachable, else LibreOffice ---
    print("\n=== THUMBNAILS ===")
    soffice = "/Applications/LibreOffice.app/Contents/MacOS/soffice"
    if not os.path.exists(soffice):
        soffice = "soffice"
    try:
        subprocess.call([soffice,"--headless","--convert-to","pdf","--outdir",work,tpl],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        pdf = os.path.join(work, os.path.splitext(os.path.basename(tpl))[0] + ".pdf")
        if os.path.exists(pdf):
            subprocess.call(["pdftoppm","-jpeg","-r","60",pdf,os.path.join(work,"tplpg")],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            print("  per-page jpgs: %s/tplpg-*.jpg  (Read these to catalog layouts)" % work)
        else:
            print("  (pdf conversion failed; open the template manually)")
    except Exception as e:
        print("  thumbnail step skipped:", e)

if __name__ == "__main__":
    main()
