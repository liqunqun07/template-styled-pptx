#!/usr/bin/env python3
# Extract content from a source .docx: paragraphs with BOLD flagged (=user emphasis=key points),
# tables (verbatim), and embedded images. Python 3.6-safe. Needs python-docx.
# Usage: extract_docx.py <source.docx> <work_dir>
import sys, os, zipfile

def main():
    if len(sys.argv) < 3:
        print("usage: extract_docx.py <source.docx> <work_dir>"); return
    src, work = sys.argv[1], sys.argv[2]
    media_dir = os.path.join(work, "assets", "src_media")
    os.makedirs(media_dir, exist_ok=True)

    # images
    z = zipfile.ZipFile(src)
    for n in z.namelist():
        if n.startswith("word/media/") and not n.endswith("/"):
            with open(os.path.join(media_dir, os.path.basename(n)), "wb") as fh:
                fh.write(z.read(n))

    try:
        from docx import Document
    except Exception:
        print("python-docx not installed: pip install python-docx"); return
    doc = Document(src)

    print("=== PARAGRAPHS (>>BOLD<< marks the user's emphasis = your key points) ===")
    for i, p in enumerate(doc.paragraphs):
        txt = p.text.strip()
        if not txt:
            continue
        bold = "".join(r.text for r in p.runs if r.bold and r.text.strip()).strip()
        style = p.style.name if p.style else ""
        tag = ("  >>BOLD: " + bold) if bold else ""
        print("[%d|%s] %s%s" % (i, style, txt, tag))

    for ti, t in enumerate(doc.tables):
        print("\n=== TABLE %d (%d x %d) — reproduce VERBATIM ===" % (ti, len(t.rows), len(t.columns)))
        seen = set()
        for row in t.rows:
            cells = []
            for c in row.cells:
                cells.append(c.text.strip())
            line = " | ".join(cells)
            if line not in seen:           # merged cells repeat; de-dup identical rows
                seen.add(line)
                print("  | " + line)

    print("\n# images -> %s" % media_dir)

if __name__ == "__main__":
    main()
