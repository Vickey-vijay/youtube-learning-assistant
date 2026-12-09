"""Small helper layer over python-docx used by build_report.py."""
import os
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
DIAG = os.path.join(HERE, "diagrams")


class Report:
    def __init__(self):
        self.doc = Document()
        self.figs = []     # (number, caption)
        self.tables = []   # (number, caption)
        self._setup()

    # ---------- setup
    def _setup(self):
        d = self.doc
        sec = d.sections[0]
        sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
        sec.left_margin = sec.right_margin = Cm(2.5)
        sec.top_margin = sec.bottom_margin = Cm(2.5)
        st = d.styles["Normal"]
        st.font.name = "Times New Roman"
        st.font.size = Pt(12)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        st.paragraph_format.line_spacing = 1.5
        st.paragraph_format.space_after = Pt(6)
        for name, size in (("Heading 1", 18), ("Heading 2", 14), ("Heading 3", 12)):
            h = d.styles[name]
            h.font.name = "Times New Roman"
            h.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
            h.font.size = Pt(size)
            h.font.bold = True
            h.font.color.rgb = RGBColor(0, 0, 0)
            h.paragraph_format.space_before = Pt(14 if name != "Heading 1" else 0)
            h.paragraph_format.space_after = Pt(8)
            h.paragraph_format.keep_with_next = True
        self._footer(sec)

    def _field(self, run, instr):
        for t, txt in (("begin", None), (None, instr), ("separate", None), ("text", "1"), ("end", None)):
            if t in ("begin", "separate", "end"):
                el = OxmlElement("w:fldChar")
                el.set(qn("w:fldCharType"), t)
            elif t is None:
                el = OxmlElement("w:instrText")
                el.set(qn("xml:space"), "preserve")
                el.text = txt
            else:
                el = OxmlElement("w:t")
                el.text = txt
            run._r.append(el)

    def _footer(self, sec):
        p = sec.footer.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run()
        self._field(r, "PAGE")
        r.font.size = Pt(10)
        h = sec.header.paragraphs[0]
        h.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        hr = h.add_run("AI-Powered YouTube Learning Assistant")
        hr.font.size = Pt(9)
        hr.italic = True

    # ---------- text
    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    def h1(self, text, new_page=True):
        if new_page:
            self.page_break()
        return self.doc.add_heading(text, level=1)

    def h2(self, text):
        return self.doc.add_heading(text, level=2)

    def h3(self, text):
        return self.doc.add_heading(text, level=3)

    def p(self, text, bold=False, italic=False, align=None, size=None):
        para = self.doc.add_paragraph()
        para.alignment = align if align is not None else WD_ALIGN_PARAGRAPH.JUSTIFY
        self._runs(para, text, bold, italic, size)
        return para

    def _runs(self, para, text, bold=False, italic=False, size=None):
        # **bold** and `code` inline markup
        import re
        for tok in re.split(r"(\*\*.+?\*\*|`.+?`)", text):
            if not tok:
                continue
            if tok.startswith("**"):
                r = para.add_run(tok[2:-2]); r.bold = True
            elif tok.startswith("`"):
                r = para.add_run(tok[1:-1]); r.font.name = "Consolas"; r.font.size = Pt(10.5)
            else:
                r = para.add_run(tok); r.bold = bold
            r.italic = italic or r.italic
            if size and not tok.startswith("`"):
                r.font.size = Pt(size)

    def center(self, text, size=12, bold=False, italic=False, space=6):
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.space_after = Pt(space)
        r = para.add_run(text); r.font.size = Pt(size); r.bold = bold; r.italic = italic
        return para

    def bullets(self, items, style="List Bullet"):
        for it in items:
            para = self.doc.add_paragraph(style=style)
            para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            self._runs(para, it)

    def numbered(self, items):
        self.bullets(items, "List Number")

    def note(self, text):
        t = self.doc.add_table(rows=1, cols=1)
        t.style = "Table Grid"
        c = t.rows[0].cells[0]
        self._shade(c, "EAF2FF")
        c.paragraphs[0].paragraph_format.line_spacing = 1.15
        self._runs(c.paragraphs[0], text)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # ---------- code
    def code(self, text, size=8.5):
        t = self.doc.add_table(rows=1, cols=1)
        t.style = "Table Grid"
        c = t.rows[0].cells[0]
        self._shade(c, "F4F4F4")
        para = c.paragraphs[0]
        para.paragraph_format.line_spacing = 1.0
        para.paragraph_format.space_after = Pt(0)
        lines = text.replace("\r", "").strip("\n").split("\n")
        for i, line in enumerate(lines):
            r = para.add_run(line)
            r.font.name = "Consolas"
            r._r.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), "Consolas")
            r.font.size = Pt(size)
            if i < len(lines) - 1:
                r.add_break()
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    # ---------- figures and tables
    def fig(self, filename, caption, width=15.0):
        path = os.path.join(DIAG, filename)
        if not os.path.exists(path):
            return
        n = len(self.figs) + 1
        self.figs.append((n, caption))
        para = self.doc.add_paragraph()
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.keep_with_next = True
        para.paragraph_format.line_spacing = 1.0
        para.add_run().add_picture(path, width=Cm(width))
        cap = self.doc.add_paragraph()
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = cap.add_run(f"Figure {n}: {caption}")
        r.italic = True
        r.font.size = Pt(10.5)

    def table(self, header, rows, caption=None, widths=None, size=10):
        if caption:
            n = len(self.tables) + 1
            self.tables.append((n, caption))
            cp = self.doc.add_paragraph()
            cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
            cp.paragraph_format.keep_with_next = True
            r = cp.add_run(f"Table {n}: {caption}")
            r.italic = True
            r.font.size = Pt(10.5)
        t = self.doc.add_table(rows=1, cols=len(header))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i, h in enumerate(header):
            c = t.rows[0].cells[i]
            self._shade(c, "D9E2F3")
            c.paragraphs[0].paragraph_format.line_spacing = 1.0
            rr = c.paragraphs[0].add_run(h); rr.bold = True; rr.font.size = Pt(size)
        for row in rows:
            cells = t.add_row().cells
            for i, v in enumerate(row):
                cells[i].paragraphs[0].paragraph_format.line_spacing = 1.0
                cells[i].paragraphs[0].paragraph_format.space_after = Pt(2)
                self._runs(cells[i].paragraphs[0], str(v), size=size)
        if widths:
            for row in t.rows:
                for i, w in enumerate(widths):
                    row.cells[i].width = Cm(w)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(2)

    def _shade(self, cell, hex_fill):
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear"); shd.set(qn("w:color"), "auto"); shd.set(qn("w:fill"), hex_fill)
        tcPr.append(shd)

    def toc(self):
        para = self.doc.add_paragraph()
        r = para.add_run()
        for t, txt in (("begin", None), (None, 'TOC \\o "1-2" \\h \\z \\u'), ("separate", None), ("text", "Right-click and choose Update Field to build the table of contents."), ("end", None)):
            if t in ("begin", "separate", "end"):
                el = OxmlElement("w:fldChar"); el.set(qn("w:fldCharType"), t)
            elif t is None:
                el = OxmlElement("w:instrText"); el.set(qn("xml:space"), "preserve"); el.text = txt
            else:
                el = OxmlElement("w:t"); el.text = txt
            r._r.append(el)

    def save(self, path):
        self.doc.save(path)
