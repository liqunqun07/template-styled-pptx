# -*- coding: utf-8 -*-
"""
deck_kit.py — a small python-pptx design-system kit for re-laying-out slides
inside a reference template's visual style.

Why this exists: when you re-style or re-layout a deck with python-pptx you end
up writing the same helpers every time — runs with proper CJK fonts, rounded
panels, a card with a colored header bar, the running header/footer "chrome",
and shape lookup by *geometry* (not by text, which bites you — see find_by_geom).
This module bundles them so each task configures a Theme and calls helpers
instead of reinventing them.

Dependencies: python-pptx only (use a python that has it — see probe_env.sh).
Works on Python 3.8+.

Typical use:
    from deck_kit import Theme, RGB, add_chrome, add_card, clear_slide, grid
    from pptx import Presentation
    prs = Presentation("deck.pptx")
    T = Theme(accent=RGB("9F2B24"), dark=RGB("232323"),
              logo_path="assets/logo.png",
              footer_left="作者 ｜ 单位", footer_center="副标题")
    s = prs.slides[17]
    clear_slide(s)
    add_chrome(s, T, "三、理论框架", "MAIN 模型：四类可供性")
    add_card(s, T, 0.62, 1.7, 5.95, 4.6, "模态可供性 Modality",
             [("模态指信息以何种感官形式呈现。", True),
              "相较纯文本，图像与视听更接近真实感知。"])
    prs.save("deck.pptx")
"""
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import qn


def RGB(hexstr):
    """RGB('9F2B24') -> RGBColor. Accepts optional leading '#'."""
    hexstr = hexstr.lstrip("#")
    return RGBColor(int(hexstr[0:2], 16), int(hexstr[2:4], 16), int(hexstr[4:6], 16))


class Theme(object):
    """Design tokens for one deck. Defaults are sensible for a Chinese academic
    deck (黑体 titles + 宋体 body); override per task from inspect_pptx_style.py."""
    def __init__(self, accent=None, dark=None, panel_light=None, panel_alt=None,
                 border=None, banner_bg=None, text=None, grey=None,
                 title_font="黑体", body_font="宋体",
                 logo_path=None, logo_wh=(1.55, 0.44), logo_xy=(11.18, 0.42),
                 footer_left="", footer_center="",
                 slide_w=13.333, slide_h=7.5):
        self.accent = accent or RGB("9F2B24")
        self.dark = dark or RGB("232323")
        self.panel_light = panel_light or RGB("FFFFFF")
        self.panel_alt = panel_alt or RGB("F4F2F0")
        self.border = border or RGB("DADADA")
        self.banner_bg = banner_bg or RGB("F7ECEB")
        self.text = text or RGB("222222")
        self.grey = grey or RGB("666666")
        self.title_font = title_font
        self.body_font = body_font
        self.logo_path = logo_path
        self.logo_wh = logo_wh
        self.logo_xy = logo_xy
        self.footer_left = footer_left
        self.footer_center = footer_center
        self.slide_w = slide_w
        self.slide_h = slide_h


def _set_typeface(run, font):
    """Set latin + East-Asian + complex-script typefaces. Setting only the latin
    name (run.font.name) leaves CJK glyphs to the theme's default, which often
    renders as boxes in LibreOffice and as the wrong font in PowerPoint. Always
    set a:ea too for Chinese/Japanese/Korean text."""
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        e = rPr.find(qn(tag))
        if e is None:
            e = rPr.makeelement(qn(tag), {})
            rPr.append(e)
        e.set("typeface", font)


def set_run(run, text, size, font="宋体", bold=False, color=None):
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.name = font
    if color is not None:
        run.font.color.rgb = color
    _set_typeface(run, font)
    return run


def add_textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP, align=PP_ALIGN.LEFT,
                wrap=True, margins=0.05):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(margins)
    tf.margin_right = Inches(margins)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.paragraphs[0].alignment = align
    return tb, tf


def add_rect(slide, x, y, w, h, fill, line=None, line_w=0.75,
             shape=MSO_SHAPE.RECTANGLE):
    sp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    sp.fill.solid()
    sp.fill.fore_color.rgb = fill
    if line is None:
        sp.line.fill.background()
    else:
        sp.line.color.rgb = line
        sp.line.width = Pt(line_w)
    sp.shadow.inherit = False
    return sp


def clear_slide(slide, keep_names=()):
    """Remove every shape except those whose .name is in keep_names. Use this to
    wipe a raw text-dump slide before rebuilding, while keeping a real table /
    diagram picture (pass its .name)."""
    for sh in list(slide.shapes):
        if sh.name in keep_names:
            continue
        sh._element.getparent().remove(sh._element)


def _normalize_block(block):
    """A body block may be: a str; a (text, bold) tuple; or a list of
    (text, bold) tuples (a paragraph with mixed bold runs). Return a list of
    (text, bold) runs."""
    if isinstance(block, str):
        return [(block, False)]
    if isinstance(block, tuple):
        return [block]
    return list(block)


def add_paragraphs(tf, blocks, size, font="宋体", color=None,
                   space_after=6, lead=1.1, clear=True):
    """Fill a text frame with paragraphs. `blocks` is a list; each element is a
    block (see _normalize_block) and becomes one paragraph. Bold runs inside a
    block stay bold — this is how you bold the 中心句 / 目的·方法 labels while
    keeping support text normal."""
    if clear:
        tf.clear()
    for i, block in enumerate(blocks):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = lead
        for txt, bold in _normalize_block(block):
            set_run(p.add_run(), txt, size, font, bold, color)


def add_chrome(slide, theme, tag, title, page_right=None, title_size=23):
    """Add the running header + footer that makes a slide belong to the deck:
    logo (top-right), an accent vertical bar + small section tag, the title, a
    thin footer divider, and three footer texts. Mirror this on every rebuilt
    page so it matches the slides you keep."""
    t = theme
    if t.logo_path:
        slide.shapes.add_picture(t.logo_path, Inches(t.logo_xy[0]), Inches(t.logo_xy[1]),
                                 Inches(t.logo_wh[0]), Inches(t.logo_wh[1]))
    add_rect(slide, 0.62, 0.52, 0.12, 0.62, t.accent)
    _, tf = add_textbox(slide, 0.86, 0.42, 8.0, 0.3)
    set_run(tf.paragraphs[0].add_run(), tag, 12, t.title_font, True, t.dark)
    _, tf = add_textbox(slide, 0.84, 0.72, 11.0, 0.7)
    set_run(tf.paragraphs[0].add_run(), title, title_size, t.title_font, True, t.dark)
    # footer
    add_rect(slide, 0.6, 7.04, t.slide_w - 1.2, 0.012, t.border)
    right = page_right if page_right is not None else "2026 年 6 月"
    foot = [(0.6, t.footer_left, PP_ALIGN.LEFT),
            (4.4, t.footer_center, PP_ALIGN.CENTER),
            (t.slide_w - 5.13, right, PP_ALIGN.RIGHT)]
    for fx, ft, fa in foot:
        if not ft:
            continue
        _, tf = add_textbox(slide, fx, 7.08, 4.5, 0.3, align=fa)
        set_run(tf.paragraphs[0].add_run(), ft, 9, t.body_font, False, t.grey)


def add_card(slide, theme, x, y, w, h, header, blocks,
             header_fill=None, body_fill=None, head_h=0.52,
             hsize=15, bsize=12.5, lead=1.05, space_after=5):
    """A panel with a colored header bar + body. `blocks` as in add_paragraphs.
    Alternate header_fill (accent vs dark) and body_fill (white vs alt) across
    cards so a multi-card slide reads as a set, not a stack."""
    t = theme
    hf = header_fill if header_fill is not None else t.accent
    bf = body_fill if body_fill is not None else t.panel_light
    add_rect(slide, x, y, w, h, bf, line=t.border, line_w=0.75)
    add_rect(slide, x, y, w, head_h, hf)
    _, tf = add_textbox(slide, x + 0.12, y, w - 0.24, head_h, anchor=MSO_ANCHOR.MIDDLE)
    set_run(tf.paragraphs[0].add_run(), header, hsize, t.title_font, True, RGB("FFFFFF"))
    _, tf = add_textbox(slide, x + 0.18, y + head_h + 0.12, w - 0.36,
                        h - head_h - 0.24, anchor=MSO_ANCHOR.TOP)
    add_paragraphs(tf, blocks, bsize, t.body_font, t.text, space_after, lead)


def banner(slide, theme, x, y, w, h, blocks, bsize=13, lead=1.05):
    """A full-width emphasis strip (accent-tinted bg + accent edge), good for a
    one-line takeaway / closing synthesis."""
    t = theme
    add_rect(slide, x, y, w, h, t.banner_bg)
    add_rect(slide, x, y, 0.09, h, t.accent)
    _, tf = add_textbox(slide, x + 0.28, y, w - 0.4, h, anchor=MSO_ANCHOR.MIDDLE)
    add_paragraphs(tf, blocks, bsize, t.body_font, t.text, 2, lead)


def grid(x0, y0, w, h, cols, rows, gapx=0.2, gapy=0.18):
    """Yield (x, y, cw, ch) rectangles tiling a region into cols×rows cells —
    for 2-up, 3-up, or 2×2 card layouts. Vary layouts across the deck."""
    cw = (w - gapx * (cols - 1)) / cols
    ch = (h - gapy * (rows - 1)) / rows
    for r in range(rows):
        for c in range(cols):
            yield (x0 + c * (cw + gapx), y0 + r * (ch + gapy), cw, ch)


def _in(v):
    return Emu(v).inches if v is not None else None


def find_by_geom(slide, left=None, top=None, width=None, tol=0.2, predicate=None):
    """Find a shape by approximate position/size (inches). Prefer this over
    matching shape text: a title '研究一 · 研究二' and a body '研究一主要…' both
    start with '研究一', so text-prefix matching silently edits the wrong shape.
    Geometry is unambiguous."""
    for sh in slide.shapes:
        if sh.left is None or sh.top is None:
            continue
        if left is not None and abs(_in(sh.left) - left) > tol:
            continue
        if top is not None and abs(_in(sh.top) - top) > tol:
            continue
        if width is not None and abs(_in(sh.width) - width) > tol:
            continue
        if predicate is not None and not predicate(sh):
            continue
        return sh
    return None


def find_text(slide, startswith):
    """Find the FIRST shape whose text starts with `startswith`. OK for unique
    strings; for title-vs-body ambiguity use find_by_geom instead."""
    for sh in slide.shapes:
        if sh.has_text_frame and sh.text_frame.text.strip().startswith(startswith):
            return sh
    return None


def retypeface_table(table, font="宋体"):
    """Force every cell run to a font that actually renders. Table cells often
    carry a template font LibreOffice lacks, so they QA as boxes (▦) even though
    the text is intact. Reset to 宋体/黑体 to make them render everywhere — this
    changes appearance, not content, so it's safe for 'keep verbatim' tables."""
    for row in table.rows:
        for cell in row.cells:
            for para in cell.text_frame.paragraphs:
                for r in para.runs:
                    r.font.name = font
                    _set_typeface(r, font)
