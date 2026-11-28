"""Layout pass on the formatted manuscript docx (after apply_format.py).

- Title 16 pt bold; headings keep with the next paragraph and get space above.
- Tables: own 9 pt single-spaced cell style (pandoc's Compact style is also used by tight lists, so it is left
  alone), autofit columns, top and bottom rules, and space between a table and the following text.
- Table captions ("Table N. ...") keep with their table; figure captions are upright, not italic.
- Figures are centred.
- References get a hanging indent.
- Word is told not to recompress pictures, so the 600 dpi figures reach the PDF at full resolution.

usage: python postprocess_docx.py DOCX
"""
import re
import sys

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

path = sys.argv[1]
d = Document(path)
TNR = "Times New Roman"

st = d.styles["Title"]
st.font.size = Pt(16); st.font.bold = True; st.font.name = TNR
st.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
st.paragraph_format.space_after = Pt(12)

for name in ("Heading 1", "Heading 2", "Heading 3"):
    if name in [s.name for s in d.styles]:
        hs = d.styles[name]
        hs.paragraph_format.keep_with_next = True
        hs.paragraph_format.space_before = Pt(12)

# table cells: a dedicated style
names = [s.name for s in d.styles]
cell = d.styles["Table Cell"] if "Table Cell" in names else d.styles.add_style("Table Cell", WD_STYLE_TYPE.PARAGRAPH)
cell.base_style = d.styles["Normal"]
cell.font.size = Pt(9); cell.font.name = TNR
pf = cell.paragraph_format
pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
pf.space_before = Pt(1); pf.space_after = Pt(1); pf.first_line_indent = None


def border(parent, tag, sz=6):
    el = parent.find(qn(tag))
    if el is None:
        el = OxmlElement(tag); parent.append(el)
    el.set(qn("w:val"), "single"); el.set(qn("w:sz"), str(sz)); el.set(qn("w:space"), "0"); el.set(qn("w:color"), "000000")


body = d.element.body
for t in d.tables:
    t.autofit = True
    tblPr = t._tbl.tblPr
    lay = tblPr.find(qn("w:tblLayout"))
    if lay is None:
        lay = OxmlElement("w:tblLayout"); tblPr.append(lay)
    lay.set(qn("w:type"), "autofit")
    for row in t.rows:
        for c in row.cells:
            for par in c.paragraphs:
                par.style = cell
                par.paragraph_format.line_spacing = None
                par.paragraph_format.first_line_indent = None
    # rules above the header and below the last row, as in a booktabs table
    for c in t.rows[0].cells:  # header rule
        tcPr = c._tc.get_or_add_tcPr()
        b = tcPr.find(qn("w:tcBorders"))
        if b is None:
            b = OxmlElement("w:tcBorders"); tcPr.append(b)
        border(b, "w:bottom", 4)
    for tag, r in (("w:top", t.rows[0]), ("w:bottom", t.rows[-1])):
        for c in r.cells:
            tcPr = c._tc.get_or_add_tcPr()
            b = tcPr.find(qn("w:tcBorders"))
            if b is None:
                b = OxmlElement("w:tcBorders"); tcPr.append(b)
            border(b, tag, 8)
    nxt = t._tbl.getnext()
    while nxt is not None and nxt.tag in (qn("w:bookmarkStart"), qn("w:bookmarkEnd")):  # a heading's bookmark
        nxt = nxt.getnext()
    if nxt is not None and nxt.tag == qn("w:p"):
        ppr = nxt.find(qn("w:pPr"))
        if ppr is None:
            ppr = OxmlElement("w:pPr"); nxt.insert(0, ppr)
        sp = ppr.find(qn("w:spacing"))
        if sp is None:
            sp = OxmlElement("w:spacing"); ppr.append(sp)
        sp.set(qn("w:before"), "240")

# figures at their drawn size: pandoc shrinks every image to the text width of its own reference document
# (5.83 in), so a figure drawn at the 6.5 in text width with 7 pt text would print at about 6 pt
from io import BytesIO
from PIL import Image
EMU = 914400
text_w = d.sections[0].page_width - d.sections[0].left_margin - d.sections[0].right_margin
for inline in body.iter(qn("wp:inline")):
    blip = inline.find(".//" + qn("a:blip"))
    part = d.part.related_parts[blip.get(qn("r:embed"))]
    im = Image.open(BytesIO(part.blob))
    dpi = (im.info.get("dpi") or (300, 300))[0]
    cx = int(im.size[0] / dpi * EMU); cy = int(im.size[1] / dpi * EMU)
    if cx > text_w:
        cy = int(cy * text_w / cx); cx = int(text_w)
    for ext in (inline.find(qn("wp:extent")), inline.find(".//" + qn("a:ext"))):
        ext.set("cx", str(cx)); ext.set("cy", str(cy))

fig_caption = re.compile(r"^Fig\. \d+\.")
for p in d.paragraphs:
    text = p.text
    if p._p.findall(".//" + qn("w:drawing")):
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.first_line_indent = None
    if re.match(r"^Table [A-Z]?\.?\d+\.", text):
        p.paragraph_format.keep_with_next = True
        p.paragraph_format.keep_together = True
        p.paragraph_format.space_before = Pt(12)
    if p.style.name == "Image Caption" or fig_caption.match(text):
        p.paragraph_format.space_after = Pt(12)
        p.paragraph_format.keep_together = True

for name in ("Image Caption", "Caption"):
    if name in [s.name for s in d.styles]:
        d.styles[name].font.italic = False  # noqa

if "Bibliography" in [s.name for s in d.styles]:
    bp = d.styles["Bibliography"].paragraph_format
    bp.left_indent = Inches(0.4); bp.first_line_indent = Inches(-0.4)

# keep pictures uncompressed (CT_Settings order: after doNotIncludeSubdocsInStats, before forceUpgrade ...)
settings = d.settings.element
if settings.find(qn("w:doNotAutoCompressPictures")) is None:
    el = OxmlElement("w:doNotAutoCompressPictures")
    succ = ["w:forceUpgrade", "w:captions", "w:readModeInkLockDown", "w:smartTagType", "w:schemaLibrary",
            "w:shapeDefaults", "w:doNotEmbedSmartTags", "w:decimalSymbol", "w:listSeparator"]
    ref = next((settings.find(qn(s)) for s in succ if settings.find(qn(s)) is not None), None)
    if ref is not None:
        ref.addprevious(el)
    else:
        settings.append(el)

d.save(path)
print("layout pass done:", len(d.tables), "tables")
