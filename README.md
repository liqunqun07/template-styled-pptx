# template-styled-pptx

A [Claude](https://claude.com/claude-code) **skill** that turns long-document content into a clean,
on-brand, **editable** PowerPoint — or fixes an existing deck that's overcrowded — while keeping your
content, tables, and key sentences intact.

It does two jobs:

- **Build** a new styled deck from a source document (`.docx` / `.pdf` / `.pptx`) **+** a reference
  template (`.pptx`), so the *content* is yours but the *look* (colors, fonts, logo, layout language)
  comes from the template.
- **Fix / re-layout** an existing deck in place: trim "walls of text", fit oversized tables, unify
  fonts, and apply a consistent card-based layout — typically on the slides you mark (e.g. with a
  `需排版` / "needs layout" tag), leaving the rest byte-for-byte untouched.

The output is real text boxes and tables (not flat images), so you can keep editing it in PowerPoint.

## Why it's careful

Users get burned when an AI silently rewrites their slides. This skill enforces fidelity rules:
keep the content and its order; reproduce real tables verbatim; re-embed figures; when trimming dense
prose keep the **first sentence (中心句) verbatim and bold it**; unify to one font pair; never overwrite
the original.

## Install

This is a folder skill. Put it where your Claude tooling discovers skills, e.g.:

```bash
git clone https://github.com/liqunqun07/template-styled-pptx.git \
  ~/.claude/skills/template-styled-pptx
```

(or add it to a plugin's `skills/` directory). Claude triggers it automatically on requests like
"套用这个模版排版", "restyle my slides to match this template", "这几页字太多帮我删减排版", or when you
hand it a template + a document.

## Requirements

Run `bash scripts/probe_env.sh` and it tells you exactly what's present and what to install. In short:

| Tool | Why | Install |
|---|---|---|
| **python-pptx** (Python 3.8+) | core: read/edit/build decks | `python3 -m pip install python-pptx` |
| **LibreOffice** (`soffice`) | render deck → PDF for visual QA | https://www.libreoffice.org |
| **poppler** (`pdftoppm`) | PDF → JPG for QA | `brew install poppler` |
| Pillow | tile QA pages into a contact sheet | `python3 -m pip install pillow` |
| python-docx | only for `.docx` sources | `python3 -m pip install python-docx` |
| Node + pptxgenjs | only for the optional JS build path | `npm install pptxgenjs` |

> Tip: the default `python3` on macOS is often an old version *without* python-pptx, while your
> Homebrew python has it. `probe_env.sh` finds the right interpreter for you.

## How it works

See [`SKILL.md`](SKILL.md) for the full workflow. The short version:

1. `scripts/probe_env.sh` — find the right python + renderers.
2. `scripts/inspect_pptx_style.py` — read a template/deck's brand color, fonts, logo, and per-slide
   shape geometry.
3. `scripts/extract_docx.py` / `extract_pptx.py` — pull source content (bold = emphasis, tables
   verbatim, images).
4. `scripts/deck_kit.py` — a small python-pptx design system (`Theme`, `add_chrome`, `add_card`,
   `banner`, `grid`, CJK-safe fonts, geometry-based shape lookup). Configure one `Theme`, call helpers.
5. `scripts/render_qa.sh` + `scripts/contact_sheet.py` — render and eyeball the result; fix and repeat.

## Layout & font notes

- Designed and tested on Chinese academic decks; default font pair is **黑体 (titles) + 宋体 (body)**,
  which render consistently across macOS/Windows/LibreOffice. Override per deck via `Theme`.
- `deck_kit.set_run` sets the East-Asian typeface (`a:ea`), not just the Latin one — without this, CJK
  text can render as boxes. This matters for any non-Latin script.

## License

MIT — see [`LICENSE`](LICENSE).
