"""Number the display equations of a pandoc-built docx the way Word does natively.

pandoc drops \\tag{n} when it converts LaTeX math to Word (OMML). This script reads the tags from the Markdown
source in document order and wraps each display equation (m:oMathPara) in a one-row equation array ending in
'#(n)', which Word renders as a right-aligned equation number.

usage: python number_equations.py BUILT.docx SOURCE.md
"""
import re
import shutil
import sys
import zipfile

from lxml import etree

M = "http://schemas.openxmlformats.org/officeDocument/2006/math"


def q(tag):
    return "{%s}%s" % (M, tag)


def mrun(text, plain=False):
    r = etree.Element(q("r"))
    if plain:  # normal text: upright, no math spacing around "."
        etree.SubElement(etree.SubElement(r, q("rPr")), q("nor"))
    etree.SubElement(r, q("t")).text = text
    return r


def tags_from(md):
    """One tag per $$...$$ display block, in order; a block without \\tag gets None (left unnumbered)."""
    s = open(md, encoding="utf-8").read()
    s = re.sub(r"<!--.*?-->", "", s, flags=re.S)
    out = []
    for block in re.findall(r"\$\$(.+?)\$\$", s, flags=re.S):
        m = re.search(r"\\tag\{([^}]*)\}", block)
        out.append(m.group(1) if m else None)
    return out


def number(docx, md):
    tags = tags_from(md)
    tmp = docx + ".tmp"
    with zipfile.ZipFile(docx) as zin:
        root = etree.fromstring(zin.read("word/document.xml"))
        paras = root.findall(".//" + q("oMathPara"))
        if len(paras) != len(tags):
            raise SystemExit(f"{len(paras)} display equations in the docx but {len(tags)} $$ blocks in {md}")
        for mp, tag in zip(paras, tags):
            if tag is None:
                continue
            om = mp.find(q("oMath"))
            kids = list(om)
            arr = etree.SubElement(om, q("eqArr"))
            etree.SubElement(etree.SubElement(arr, q("eqArrPr")), q("maxDist")).set(q("val"), "1")
            e = etree.SubElement(arr, q("e"))
            for k in kids:
                om.remove(k)
                e.append(k)
            e.append(mrun("#"))
            etree.SubElement(etree.SubElement(e, q("d")), q("e")).append(mrun(tag, plain=True))
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
            for item in zin.infolist():
                data = (etree.tostring(root, xml_declaration=True, encoding="UTF-8", standalone=True)
                        if item.filename == "word/document.xml" else zin.read(item.filename))
                zout.writestr(item, data)
    shutil.move(tmp, docx)
    print(f"numbered {sum(t is not None for t in tags)} of {len(tags)} display equations")


if __name__ == "__main__":
    number(sys.argv[1], sys.argv[2])
