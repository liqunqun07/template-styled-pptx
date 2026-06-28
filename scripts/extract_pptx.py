#!/usr/bin/env python3
# Extract content from a source .pptx: per-shape text (= paragraphs), verbatim tables, image manifest.
# Python 3.6-safe. Usage: extract_pptx.py <source.pptx> <work_dir>
import sys, os, zipfile, re
try:
    from defusedxml.minidom import parseString
except Exception:
    from xml.dom.minidom import parseString

def text_of(node):
    return "".join(c.data for c in node.childNodes if c.nodeType == c.TEXT_NODE)

def main():
    if len(sys.argv) < 3:
        print("usage: extract_pptx.py <source.pptx> <work_dir>"); return
    src, work = sys.argv[1], sys.argv[2]
    media_dir = os.path.join(work, "assets", "src_media")
    os.makedirs(media_dir, exist_ok=True)
    z = zipfile.ZipFile(src)

    # dump media
    for n in z.namelist():
        if "/media/" in n and not n.endswith("/"):
            with open(os.path.join(media_dir, os.path.basename(n)), "wb") as fh:
                fh.write(z.read(n))

    slides = sorted([n for n in z.namelist()
                     if re.match(r"ppt/slides/slide\d+\.xml$", n)],
                    key=lambda s: int(re.search(r"(\d+)", s).group(1)))
    for n in slides:
        idx = int(re.search(r"slide(\d+)\.xml", n).group(1))
        dom = parseString(z.read(n))
        print("\n===== SLIDE %d (%s) =====" % (idx, n))
        # text boxes (each <p:sp> with text = one editable block)
        for sp in dom.getElementsByTagName("p:sp"):
            s = "".join(text_of(t) for t in sp.getElementsByTagName("a:t")).strip()
            if s:
                print("  [TB] " + s)
        # real tables -> reproduce VERBATIM
        for tbl in dom.getElementsByTagName("a:tbl"):
            print("  [TABLE]  <- reproduce every cell word-for-word")
            for tr in tbl.getElementsByTagName("a:tr"):
                cells = []
                for tc in tr.getElementsByTagName("a:tc"):
                    cells.append("".join(text_of(t) for t in tc.getElementsByTagName("a:t")).strip())
                print("    | " + " | ".join(cells))
        # image references on this slide (content diagram vs decoration?)
        rels = "ppt/slides/_rels/slide%d.xml.rels" % idx
        if rels in z.namelist():
            imgs = re.findall(r'Target="[^"]*?/media/([^"]+)"', z.read(rels).decode("utf-8","ignore"))
            if imgs:
                print("  [IMAGES] " + ", ".join(imgs) + "   (-> assets/src_media/)")

    print("\n# media dumped to:", media_dir)
    print("# tip: Read the diagram images to confirm which are content figures to keep vs template decoration.")

if __name__ == "__main__":
    main()
