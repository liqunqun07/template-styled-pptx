---
name: template-styled-pptx
description: >-
  Re-style or re-layout long-document content into an editable PPTX that matches a reference
  template's visual design — real text boxes and tables, not flat images. Two jobs it handles:
  (A) BUILD a new styled deck from a source document (.docx, .pdf, or .pptx) + a reference template
  (.pptx); and (B) FIX/RE-LAYOUT an existing deck in place — clean up overcrowded "walls of text"
  slides, trim dense prose, fit oversized tables, and apply a consistent style, often where the user
  has marked which slides need work (e.g. a "需排版" tag). Trigger whenever the user says things like
  "按这个模版排版""套用模版做PPT""把这份PDF/Word/PPT改成这个模版的风格""restyle my slides to match this
  template""make a PPT in the style of this template""换个模板重新排版""统一字体/排版""这几页字太多帮我删减排版"
  "帮我把开题/答辩/汇报PPT套成XX风格""需排版", or gives a template + a document and says "改成这个样子".
  Use it even when the user only provides the files. Do NOT use it to build a deck from scratch with no
  template or source (use pptx/ppt-master), or for pure text extraction.
---

# Template-Styled PPTX

Put a long document's content into a clean, on-brand deck — or fix an existing deck that's
overcrowded — and deliver an **editable** `.pptx` (real text boxes and tables).

This skill was hardened on real Chinese academic defense decks. It reuses the template's branding
(logo, accent color) while imposing **one consistent font pair** and **varied, clean layouts**, and it
guards the three things users actually check afterward: **don't change my content, keep my tables, keep
my key sentences.**

## Pick your path first

The same fidelity rules apply to both, but the mechanics differ. Decide up front:

- **Path A — Fix / re-layout an existing deck (in place).** The deck already exists and looks mostly
  right, but some slides are walls of text, have tables that overflow, or the user tagged specific
  slides (often literally "需排版"). You keep the good slides untouched and rebuild only the marked
  ones. **Tool: python-pptx + `scripts/deck_kit.py`.** This is the highest-fidelity path because you
  preserve every slide you don't touch, byte-for-byte. **Prefer it whenever a styled deck already
  exists.**
- **Path B — Build a new styled deck** from a source document + a reference template. There is no deck
  yet; you generate one. **Tool: python-pptx + `deck_kit.py`** (recommended — same kit, full control,
  easy to keep editing later) **or pptxgenjs + `assets/deck_helpers.js`** (the older JS path; see
  `references/build-guide.md`).

When in doubt, ask yourself: *am I given a finished-ish deck to clean up, or raw content to lay out?*
The first is A, the second is B.

## Fidelity rules (the part users actually check)
1. **Content is the source's, not yours.** Keep the slides/sections, their order, and their meaning.
   You re-lay-out and trim redundancy — you do not rewrite or re-research.
2. **Keep real tables verbatim.** Reproduce every row/cell word-for-word. Don't summarize or drop rows;
   fit them with a smaller font. (Scattered text boxes pretending to be a table are fair game to
   rebuild as a clean styled table.) If the user writes "不要缩减我的文字" on a slide, that slide is
   verbatim — layout only.
3. **Keep figures/diagrams.** Re-embed embedded diagrams/flowcharts/framework images; don't redraw.
4. **When trimming long prose, keep the first sentence (中心句) verbatim and bold it.** Users write a
   deliberate topic sentence at the start of each point. Trim the trailing redundancy, never the lead.
   Trimming hard is expected when a slide has 1500–2500 chars — that cannot fit. Keep the substance
   (claims, method names, citations, numbers); cut connective prose. Tell the user what you cut.
5. **One unified font pair, everywhere.** Templates mix 4–5 display fonts; unify them. Default for
   Chinese decks: **标题 黑体 + 正文 宋体** (both render on macOS/Windows and in LibreOffice without
   substitution). Avoid 思源/特殊字体 unless confirmed installed.
6. **Each paragraph/block is its own text box / run** so the result is genuinely editable.
7. **Never overwrite the source.** Back it up first, then write the result (e.g. copy the original to
   `<name>_原稿备份.pptx`, or write a new `<name>_模版风格.pptx`).

## Environment — probe, don't assume

Run `bash scripts/probe_env.sh` first. The one assumption that wastes the most time: that no
python-pptx is available. The default `python3` on a Mac is often an old pyenv/system 3.6 *without*
python-pptx, but a **Homebrew python (3.10+/3.14) usually has python-pptx 1.0+** — use that one for
everything. The probe prints the exact interpreter to use, plus whether `python-docx`, `Pillow`,
`soffice`, `pdftoppm`, and `node` are present.

- Use the python the probe recommends for `deck_kit.py` and all python-pptx work.
- **Write build scripts + outputs under `$HOME`** (e.g. `~/.cache/<task>/`). Sandboxes block writes to
  `/tmp` and outside the repo/home.
- Rendering for QA uses LibreOffice (`scripts/render_qa.sh`); it does not need python.

---

## Workflow

Create a TodoWrite list from these steps.

### Step 1 — Set up & probe
```
WORK=~/.cache/tpl_pptx_<short-task>;  mkdir -p "$WORK/assets";  cd "$WORK"
bash <skill>/scripts/probe_env.sh           # note the python it recommends -> $PY
cp <skill>/scripts/deck_kit.py "$WORK"/     # so your build script can: import deck_kit
```
For Path B with pptxgenjs instead: also `npm install pptxgenjs` and copy `assets/deck_helpers.js`.

### Step 2 — Recon the style (template AND/OR the deck you're fixing)
```
$PY <skill>/scripts/inspect_pptx_style.py <deck-or-template.pptx> "$WORK" <slides>
```
`<slides>` is optional, e.g. `29,30` or `17-21` or `all`. It prints: slide size, **brand-color
candidates** (`#RRGGBB` by frequency — the top non-grey is usually the accent), **fonts used**, **media
dumped** to `$WORK/assets/media/` with pixel sizes (the logo is the small/wide one — keep it, e.g. as
`logo.png`), and a **per-shape inventory** (geometry, fill color, font, text preview, table dims) for
the slides you name.

For **Path A**, inspect 2–3 *good* slides you'll keep — they give you the exact `Theme` values and the
header/footer/panel coordinates to mirror on the slides you rebuild. For **Path B**, inspect the
template to get the accent color, logo, and layout vocabulary; **render its thumbnails** and read
`references/layout-archetypes.md` to catalog its layouts (title / section divider / TOC / content /
two-column / cards / tables / figure / thank-you) so your output mirrors that *language*.

### Step 3 — Extract source content (Path B, or when pulling text from a .docx/.pdf)
- **.docx:** `$PY <skill>/scripts/extract_docx.py <src.docx> "$WORK"` → paragraphs with **bold flagged**
  (bold = the user's emphasis = your key points), tables verbatim, images. (Needs python-docx; the
  probe tells you if it's missing.)
- **.pptx:** `$PY <skill>/scripts/extract_pptx.py <src.pptx> "$WORK"` → per-shape text, verbatim
  tables marked `[TABLE]`, image manifest, images dumped.
- **.pdf:** `pdftotext -layout` for text, `pdfimages -all` for figures, and **Read the PDF pages**
  (the Read tool renders them) to understand structure and which images are diagrams.

Build a content map: for each slide/section → title, body blocks (mark each point's 中心句), verbatim
tables, figures.

### Step 4 — Decide the two deck-wide things
1. **Font pair** — default 标题黑体 + 正文宋体 for Chinese; a strong sans + clean body for English.
   Only ask the user if it's genuinely ambiguous; otherwise state your choice and proceed.
2. **Output path** — a NEW file next to the source (suffix `_模版风格.pptx`), and back up the original
   first if you're editing it in place. Don't pepper the user with questions; pick sane defaults.

### Step 5 — Build / edit with `deck_kit.py`

`deck_kit.py` is the reusable python-pptx design system so you don't re-hand-roll helpers each time.
Configure one `Theme`, then call helpers. Read the top-of-file docstring for the full API; the
essentials:

```python
from pptx import Presentation
import deck_kit as dk
prs = Presentation("deck.pptx")                  # Path A: open the real deck
T = dk.Theme(accent=dk.RGB("9F2B24"), dark=dk.RGB("232323"),
             logo_path="assets/logo.png",
             footer_left="作者 ｜ 单位", footer_center="副标题")

s = prs.slides[17]                               # 0-based
table = dk.find_by_geom(s, predicate=lambda sh: sh.has_table)  # keep this
dk.clear_slide(s, keep_names=(table.name,))      # wipe the wall-of-text, keep the table
dk.add_chrome(s, T, "三、理论框架", "MAIN 模型：四类可供性")
dk.add_card(s, T, 0.62, 1.7, 5.95, 4.6, "模态可供性 Modality｜核心前因变量",
            [("模态指信息以何种感官形式呈现，触发现实性/在场启发式。", True),   # 中心句, bold
             "静态图→Live图→短视频构成模态可供性的递进。",                      # support, normal
             [("注意：", True), ("混合 bold + 正常 在同一段。", False)]])        # mixed-run paragraph
prs.save("deck.pptx")
```

Helper cheat-sheet (all coordinates in inches; slide is 13.333×7.5):
- `add_chrome(s, T, tag, title, page_right=None, title_size=23)` — logo + accent bar + section tag +
  title + footer divider + 3 footer texts. Put this on every rebuilt slide so it matches kept slides.
- `add_card(s, T, x, y, w, h, header, blocks, header_fill=, body_fill=, ...)` — panel with a colored
  header bar. **Alternate** `header_fill` (accent vs `T.dark`) and `body_fill` (`T.panel_light` vs
  `T.panel_alt`) across cards so a multi-card slide reads as a set.
- `banner(s, T, x, y, w, h, blocks)` — full-width accent strip for a one-line takeaway.
- `grid(x0, y0, w, h, cols, rows)` — yields `(x,y,w,h)` cells for 2-up / 3-up / 2×2 card layouts.
- `add_paragraphs(tf, blocks, size, ...)` — a `blocks` item is a str, a `(text, bold)` tuple, or a
  list of `(text, bold)` tuples (mixed-bold paragraph). This is how you bold the 中心句 / 目的·方法
  labels while keeping support text normal.
- `retypeface_table(table, "宋体")` — see the gotchas below; call it on every kept table.

**Layout, not lists.** Map each dense slide to a shape that fits its content: intro banner + 2 cards
(compare), 3 cards (a progression like 经典理论 / 拓展 / 本文应用), a 2×2 `grid` (four parallel
items), or a banner takeaway. Varying layout across the deck is the difference between polished and
amateur — don't put the same bullet list on every slide.

### Step 6 — Gotchas that have actually bitten (read before editing)

- **Set the East-Asian font, not just the Latin one.** `run.font.name = "宋体"` only sets `a:latin`;
  CJK glyphs then fall back to the theme font and **render as boxes (▦) in LibreOffice / the wrong
  font in PowerPoint.** `deck_kit.set_run` sets `a:ea`/`a:cs` too — use it (don't set `.font.name`
  raw).
- **A kept table can QA as boxes** for the same reason (its cells carry a template font the renderer
  lacks) even though the text is intact. `dk.retypeface_table(shape.table, "宋体")` fixes rendering
  without touching content — safe even for "keep verbatim" tables.
- **Find shapes by geometry, not by text prefix.** A title `"研究一 · 研究二"` and a body
  `"研究一主要关注…"` both start with `"研究一"`, so `find_text("研究一")` silently edits the **title**
  instead of the body — a real bug that overwrote a title. Use `dk.find_by_geom(s, top=2.5, left=0.92)`
  (the body box) and `find_by_geom(s, top=0.72)` (the title) instead. Re-render and verify.
- **Back up before overwriting.** Copy the original aside first; saving over the source loses the
  user's marked-up original.
- **Footers/page numbers are often inconsistent in the source** (some interstitial slides unnumbered).
  Don't invent colliding numbers; match the neighbors or leave the count off rather than be wrong.

### Step 7 — Visual QA (required — assume there are problems)
```
bash <skill>/scripts/render_qa.sh "$WORK/<out>.pptx" "$WORK" 80 <first> <last>
$PY <skill>/scripts/contact_sheet.py "$WORK/sheet.jpg" 2 "$WORK"/qa-1*.jpg   # tile pages to Read at once
```
**Read the page images** and hunt for: text overflowing its box/edge, overlap, tables clipped or rows
cut, **missing 中心句**, leftover marker text (e.g. "需排版"), boxes (▦ = font gotcha above), wrong/
duplicate page numbers. The densest tables and trimmed-prose pages are the usual offenders. Fix, rebuild,
re-render the changed pages. Do **at least one** fix-and-verify cycle before claiming done.

Confirm no marker/junk text survived:
```
$PY -c "import zipfile;z=zipfile.ZipFile('$WORK/out.pptx');print([n for n in z.namelist() if n.startswith('ppt/slides/slide') and n.endswith('.xml') and any(j in z.read(n).decode('utf8','ignore') for j in ['需排版','lorem','占位','DESIGNED BY','模板'])])"
```

### Step 8 — Deliver
Write the verified file to the chosen path (a NEW file; original backed up). Report a per-requirement
checklist (font unified / tables kept / figures kept / 中心句 kept / order unchanged / new file) and
**list what you trimmed** so the user can spot-check.

## Bundled resources
- `scripts/probe_env.sh` — find the python with python-pptx + check renderers/deps. **Run first.**
- `scripts/deck_kit.py` — the python-pptx design-system kit (Theme, RGB, add_chrome, add_card, banner,
  grid, add_paragraphs, set_run with CJK fonts, clear_slide, find_by_geom, retypeface_table). The core
  of Path A and the recommended Path B. **Copy into the work dir and `import deck_kit`.**
- `scripts/inspect_pptx_style.py` — recon any .pptx: brand color, fonts, media/logo, per-slide shape
  geometry & colors. Use on the template and/or the deck you're fixing.
- `scripts/extract_docx.py` / `scripts/extract_pptx.py` — source-content extractors (bold flags,
  verbatim tables, images).
- `scripts/render_qa.sh` — pptx → pdf → per-page jpg via LibreOffice (no python needed).
- `scripts/contact_sheet.py` — tile page jpgs into one grid image to Read several at once (Pillow).
- `assets/deck_helpers.js` + `references/build-guide.md` — the older pptxgenjs build path (Path B alt).
- `references/layout-archetypes.md` — layout vocabulary to mirror, with coordinates.
- `references/design-principles.md` — palette/typography/spacing defaults and the fidelity rationale.
- `README.md` — install/usage for sharing this skill.
