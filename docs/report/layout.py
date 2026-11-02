"""ReportLab layout for the thesis report: fonts, styles, numbering, TOC and small builder helpers."""
from __future__ import annotations

import re
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Frame, Image, KeepTogether, ListFlowable, ListItem,
                                PageBreak, PageTemplate, Paragraph, Preformatted, Spacer, Table, TableStyle)
from reportlab.platypus.tableofcontents import TableOfContents

FONT_DIR = Path("C:/Windows/Fonts")
pdfmetrics.registerFont(TTFont("Serif", str(FONT_DIR / "times.ttf")))
pdfmetrics.registerFont(TTFont("Serif-Bold", str(FONT_DIR / "timesbd.ttf")))
pdfmetrics.registerFont(TTFont("Serif-Italic", str(FONT_DIR / "timesi.ttf")))
pdfmetrics.registerFont(TTFont("Serif-BoldItalic", str(FONT_DIR / "timesbi.ttf")))
pdfmetrics.registerFont(TTFont("Mono", str(FONT_DIR / "consola.ttf")))
pdfmetrics.registerFont(TTFont("Mono-Bold", str(FONT_DIR / "consolab.ttf")))
from reportlab.pdfbase.pdfmetrics import registerFontFamily  # noqa: E402

registerFontFamily("Serif", normal="Serif", bold="Serif-Bold", italic="Serif-Italic", boldItalic="Serif-BoldItalic")
registerFontFamily("Mono", normal="Mono", bold="Mono-Bold", italic="Mono", boldItalic="Mono-Bold")

INK = colors.HexColor("#111111")
MUTED = colors.HexColor("#52514e")
RULE = colors.HexColor("#c9c8c2")
SHADE = colors.HexColor("#f2f1ee")
NOTE_BG = colors.HexColor("#eef4fc")
NOTE_EDGE = colors.HexColor("#2a78d6")

PAGE_W, PAGE_H = A4
MARGIN_L, MARGIN_R, MARGIN_T, MARGIN_B = 2.6 * cm, 2.3 * cm, 2.4 * cm, 2.2 * cm
TEXT_W = PAGE_W - MARGIN_L - MARGIN_R

S = {
    "body": ParagraphStyle("body", fontName="Serif", fontSize=11, leading=16, alignment=TA_JUSTIFY,
                           spaceAfter=7, textColor=INK),
    "h1": ParagraphStyle("h1", fontName="Serif-Bold", fontSize=18, leading=22, spaceBefore=4, spaceAfter=14,
                         textColor=INK),
    "h2": ParagraphStyle("h2", fontName="Serif-Bold", fontSize=13.5, leading=17, spaceBefore=12, spaceAfter=6,
                         textColor=INK),
    "h3": ParagraphStyle("h3", fontName="Serif-BoldItalic", fontSize=11.5, leading=15, spaceBefore=8, spaceAfter=4,
                         textColor=INK),
    "caption": ParagraphStyle("caption", fontName="Serif-Italic", fontSize=9.5, leading=12, alignment=TA_CENTER,
                              spaceBefore=3, spaceAfter=10, textColor=MUTED),
    "cell": ParagraphStyle("cell", fontName="Serif", fontSize=9, leading=11, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="Serif-Bold", fontSize=9, leading=11, textColor=INK),
    "code": ParagraphStyle("code", fontName="Mono", fontSize=7.6, leading=9.6, textColor=INK, leftIndent=6,
                           rightIndent=6, backColor=SHADE, borderPadding=(5, 6, 5, 6), spaceBefore=4, spaceAfter=4),
    "note": ParagraphStyle("note", fontName="Serif", fontSize=10, leading=14, textColor=INK, backColor=NOTE_BG,
                           borderColor=NOTE_EDGE, borderWidth=0, borderPadding=(7, 8, 7, 8), leftIndent=4,
                           rightIndent=4, spaceBefore=6, spaceAfter=10, alignment=TA_LEFT),
    "toc0": ParagraphStyle("toc0", fontName="Serif-Bold", fontSize=11, leading=17, leftIndent=0),
    "toc1": ParagraphStyle("toc1", fontName="Serif", fontSize=10.5, leading=14, leftIndent=18),
    "title": ParagraphStyle("title", fontName="Serif-Bold", fontSize=20, leading=26, alignment=TA_CENTER),
    "center": ParagraphStyle("center", fontName="Serif", fontSize=12, leading=17, alignment=TA_CENTER),
    "small": ParagraphStyle("small", fontName="Serif", fontSize=9.5, leading=13, textColor=MUTED),
    "ref": ParagraphStyle("ref", fontName="Serif", fontSize=10, leading=13.5, leftIndent=18, firstLineIndent=-18,
                          spaceAfter=5, alignment=TA_LEFT),
}


def esc(text: str) -> str:
    """Escape '&' that is not already an entity (we write our own <b>/<i> tags)."""
    return re.sub(r"&(?!(amp|lt|gt|quot|nbsp|#\d+);)", "&amp;", text)


class Heading(Paragraph):
    def __init__(self, text, style, level, key):
        super().__init__(text, style)
        self.toc_level, self.bookmark = level, key
        self.toc_text = re.sub(r"<[^>]+>", "", text).replace("&nbsp;", " ").replace("&amp;", "&")


class ThesisDoc(BaseDocTemplate):
    def __init__(self, path, short_title, **kw):
        super().__init__(str(path), pagesize=A4, leftMargin=MARGIN_L, rightMargin=MARGIN_R, topMargin=MARGIN_T,
                         bottomMargin=MARGIN_B, title=short_title, **kw)
        self.short_title = short_title
        frame = Frame(MARGIN_L, MARGIN_B, TEXT_W, PAGE_H - MARGIN_T - MARGIN_B, id="f", leftPadding=0,
                      rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate("cover", [frame], onPage=lambda c, d: None),
                               PageTemplate("main", [frame], onPage=self._decorate)])

    def _decorate(self, canv, doc):
        canv.saveState()
        canv.setFont("Serif-Italic", 8.5)
        canv.setFillColor(MUTED)
        canv.drawRightString(PAGE_W - MARGIN_R, PAGE_H - 1.5 * cm, self.short_title)
        canv.setStrokeColor(RULE)
        canv.setLineWidth(0.5)
        canv.line(MARGIN_L, PAGE_H - 1.62 * cm, PAGE_W - MARGIN_R, PAGE_H - 1.62 * cm)
        canv.setFont("Serif", 9.5)
        canv.drawCentredString(PAGE_W / 2, 1.2 * cm, str(doc.page))
        canv.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Heading):
            self.canv.bookmarkPage(flowable.bookmark)
            self.canv.addOutlineEntry(flowable.toc_text, flowable.bookmark, level=flowable.toc_level, closed=False)
            self.notify("TOCEntry", (flowable.toc_level, flowable.toc_text, self.page, flowable.bookmark))


class Builder:
    """Accumulates flowables; numbers chapters, sections, figures and tables automatically."""

    def __init__(self):
        self.story: list = []
        self.ch = 0
        self.sec = 0
        self.fig_n = 0
        self.tab_n = 0
        self.appendix = False
        self.figures: list[str] = []
        self.tables: list[str] = []
        self._key = 0

    # ---------- numbering
    def _chap_label(self):
        return chr(64 + self.ch) if self.appendix else str(self.ch)

    def next_fig(self, k: int = 1) -> str:
        return f"Figure {self._chap_label()}.{self.fig_n + k}"

    def next_tab(self, k: int = 1) -> str:
        return f"Table {self._chap_label()}.{self.tab_n + k}"

    def _bk(self):
        self._key += 1
        return f"h{self._key}"

    # ---------- headings
    def h1(self, title: str, numbered: bool = True):
        self.story.append(PageBreak())
        if numbered:
            self.ch += 1
            self.sec, self.fig_n, self.tab_n = 0, 0, 0
            label = f"Appendix {self._chap_label()}" if self.appendix else f"{self.ch}"
            text = f"{label}&nbsp;&nbsp;{title}" if not self.appendix else f"{label}: {title}"
        else:
            text = title
        self.story.append(Heading(esc(text), S["h1"], 0, self._bk()))

    def h2(self, title: str):
        self.sec += 1
        self.story.append(CondPageBreak(3 * cm))
        self.story.append(Heading(esc(f"{self._chap_label()}.{self.sec}&nbsp;&nbsp;{title}"), S["h2"], 1, self._bk()))

    def h3(self, title: str):
        self.story.append(CondPageBreak(2.2 * cm))
        self.story.append(Paragraph(esc(title), S["h3"]))

    # ---------- text
    def p(self, text: str):
        self.story.append(Paragraph(esc(text), S["body"]))

    def bullets(self, items: list[str], numbered: bool = False):
        flow = ListFlowable([ListItem(Paragraph(esc(t), S["body"]), leftIndent=14) for t in items],
                            bulletType="1" if numbered else "bullet", start="1" if numbered else None,
                            bulletFontName="Serif", bulletFontSize=10 if numbered else 8, leftIndent=16,
                            bulletOffsetY=0 if numbered else -1)
        self.story.append(flow)
        self.story.append(Spacer(1, 3))

    def steps(self, items: list[tuple[str, str]]):
        """Numbered implementation steps: (short title, plain-English explanation)."""
        self.bullets([f"<b>{t}.</b> {d}" for t, d in items], numbered=True)

    def note(self, text: str, title: str = "Note"):
        self.story.append(Paragraph(esc(f"<b>{title}.</b> {text}"), S["note"]))

    def code(self, text: str, caption: str | None = None):
        block = Preformatted(text.strip("\n"), S["code"])
        if caption:
            self.story.append(KeepTogether([block, Paragraph(esc(caption), S["caption"])]))
        else:
            self.story.append(block)

    # ---------- figures and tables
    def fig(self, path: Path, caption: str, width_frac: float = 1.0):
        self.fig_n += 1
        label = f"Figure {self._chap_label()}.{self.fig_n}"
        img = Image(str(path))
        w = TEXT_W * width_frac
        img.drawHeight = img.drawHeight * w / img.drawWidth
        img.drawWidth = w
        self.figures.append(f"{label}: {caption}")
        self.story.append(KeepTogether([Spacer(1, 4), img, Paragraph(esc(f"<b>{label}.</b> {caption}"), S["caption"])]))
        return label

    def table(self, header: list[str], rows: list[list], caption: str, widths: list[float] | None = None,
              align_right_from: int | None = None, bold_first_col: bool = False):
        self.tab_n += 1
        label = f"Table {self._chap_label()}.{self.tab_n}"
        data = [[Paragraph(esc(str(h)), S["cellb"]) for h in header]]
        for r in rows:
            data.append([Paragraph(esc(str(c)), S["cellb"] if (bold_first_col and j == 0) else S["cell"])
                         for j, c in enumerate(r)])
        col_w = [TEXT_W * w for w in widths] if widths else None
        t = Table(data, colWidths=col_w, repeatRows=1, hAlign="CENTER")
        style = [("LINEABOVE", (0, 0), (-1, 0), 0.9, INK), ("LINEBELOW", (0, 0), (-1, 0), 0.6, INK),
                 ("LINEBELOW", (0, -1), (-1, -1), 0.9, INK), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                 ("TOPPADDING", (0, 0), (-1, -1), 2.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
                 ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
        for i in range(2, len(data), 2):
            style.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f7f7f5")))
        t.setStyle(TableStyle(style))
        self.tables.append(f"{label}: {caption}")
        self.story.append(KeepTogether([Paragraph(esc(f"<b>{label}.</b> {caption}"), S["caption"]), t,
                                        Spacer(1, 8)]) if len(rows) <= 18 else t)
        if len(rows) > 18:   # long tables: caption above, allowed to split
            self.story.insert(len(self.story) - 1, Paragraph(esc(f"<b>{label}.</b> {caption}"), S["caption"]))
            self.story.append(Spacer(1, 8))
        return label

    def space(self, h=6):
        self.story.append(Spacer(1, h))

    def raw(self, flowable):
        self.story.append(flowable)


def toc() -> TableOfContents:
    t = TableOfContents()
    t.levelStyles = [S["toc0"], S["toc1"]]
    t.dotsMinLevel = 0
    return t


# ---------------------------------------------------------------- equations
_EQ_DIR = Path(__file__).resolve().parent / "assets" / "eq"


def render_equation(tex: str, key: str, fontsize: int = 13) -> Path:
    """Render a mathtext formula to a tight PNG (no LaTeX install needed)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    _EQ_DIR.mkdir(parents=True, exist_ok=True)
    path = _EQ_DIR / f"{key}.png"
    fig = plt.figure(figsize=(0.01, 0.01))
    fig.text(0, 0, f"${tex}$", fontsize=fontsize, math_fontfamily="stix")
    fig.savefig(path, dpi=300, bbox_inches="tight", pad_inches=0.04, transparent=False, facecolor="white")
    plt.close(fig)
    return path


def _equation(self, tex: str, where: str | None = None):
    """Numbered display equation, followed by an optional 'where ...' explanation."""
    self.eq_n = getattr(self, "eq_n", 0) + 1
    path = render_equation(tex, f"eq{self.eq_n}")
    img = Image(str(path))
    # Rendered at 300 dpi; 72/300 points per pixel reproduces the 13 pt font size on the page.
    img.drawWidth = img.imageWidth * 72 / 300
    img.drawHeight = img.imageHeight * 72 / 300
    if img.drawWidth > TEXT_W * 0.86:
        r = TEXT_W * 0.86 / img.drawWidth
        img.drawWidth, img.drawHeight = img.drawWidth * r, img.drawHeight * r
    num = Paragraph(f"({self.eq_n})", S["body"])
    t = Table([[img, num]], colWidths=[TEXT_W * 0.9, TEXT_W * 0.1], hAlign="CENTER")
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("ALIGN", (0, 0), (0, 0), "CENTER"),
                           ("ALIGN", (1, 0), (1, 0), "RIGHT"), ("LEFTPADDING", (0, 0), (-1, -1), 0),
                           ("RIGHTPADDING", (0, 0), (-1, -1), 0), ("TOPPADDING", (0, 0), (-1, -1), 2),
                           ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    items = [t]
    if where:
        items.append(Paragraph(esc(where), S["where"]))
    self.story.append(KeepTogether(items))
    return f"Equation ({self.eq_n})"


def _pseudo(self, title: str, steps: list[str]):
    """Pseudo-code block: numbered steps in a shaded monospace box."""
    lines = [title, ""] + [f"Step {i:>2}: {s}" for i, s in enumerate(steps, 1)]
    wrapped = []
    for ln in lines:
        while len(ln) > 96:
            cut = ln.rfind(" ", 0, 96)
            cut = cut if cut > 20 else 96
            wrapped.append(ln[:cut])
            ln = "          " + ln[cut:].lstrip()
        wrapped.append(ln)
    self.story.append(KeepTogether([Preformatted("\n".join(wrapped), S["code"]), Spacer(1, 6)]))


S["where"] = ParagraphStyle("where", fontName="Serif", fontSize=10, leading=13.5, textColor=INK, leftIndent=14,
                            spaceAfter=8, alignment=TA_LEFT)
Builder.equation = _equation
Builder.pseudo = _pseudo
