"""Copy the author's own AI-use declaration from the docx the author saved into a freshly built manuscript.

The author wrote that paragraph directly in Word, so it is not in manuscript.md, and a rebuild would otherwise
replace it with the placeholder. This script never prints the paragraph: it reports counts and checks only.

  python splice_author_text.py BUILT.docx AUTHOR.docx          splice in place (BUILT.docx is rewritten)
  python splice_author_text.py --scrub REPORT.md AUTHOR.docx   mask any excerpt of that paragraph in a report
"""
import copy
import sys

from docx import Document
from docx.oxml.ns import qn

HEAD = "Declaration of generative AI"
PLACEHOLDER = "[AUTHOR TO WRITE"


def section(doc):
    """The heading paragraph of the declaration section and the body paragraphs that follow it."""
    ps = doc.paragraphs
    for i, p in enumerate(ps):
        if p.style.name.startswith("Heading") and p.text.startswith(HEAD):
            body = []
            for q in ps[i + 1:]:
                if q.style.name.startswith("Heading"):
                    break
                body.append(q)
            return p, body
    raise SystemExit(f"no heading starting {HEAD!r}")


def author_paragraphs(path):
    _, body = section(Document(path))
    body = [p for p in body if p.text.strip()]
    if not body:
        raise SystemExit("the author's declaration section is empty")
    if any(PLACEHOLDER in p.text for p in body):
        raise SystemExit("the author's docx still holds the placeholder")
    for p in body:
        el = p._p
        marks = sum(1 for _ in el.iter(qn("w:ins"))) + sum(1 for _ in el.iter(qn("w:del")))
        comments = sum(1 for _ in el.iter(qn("w:commentRangeStart")))
        rels = [a for e in el.iter() for a in e.attrib if a.startswith("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}")]
        if marks or comments or rels:
            raise SystemExit(f"author paragraph has tracked changes ({marks}), comments ({comments}) or links ({len(rels)})")
    return body


def splice(built, author):
    src = author_paragraphs(author)
    doc = Document(built)
    _, body = section(doc)
    if not body or not body[0].text.startswith(PLACEHOLDER):
        raise SystemExit("the built docx has no placeholder under the declaration heading")
    anchor = body[0]._p
    for p in src:
        anchor.addprevious(copy.deepcopy(p._p))
    for p in body:
        p._p.getparent().remove(p._p)
    doc.save(built)
    print(f"spliced {len(src)} author paragraph(s), {sum(len(p.text) for p in src)} characters (text not shown)")


def scrub(report, author):
    texts = [p.text for p in author_paragraphs(author)]
    s = open(report, encoding="utf-8").read()
    n = 0
    for t in texts:
        for frag in {t[:60], t[:40], t}:
            if frag and frag in s:
                n += s.count(frag)
                s = s.replace(frag, "(author's AI declaration)")
    open(report, "w", encoding="utf-8").write(s)
    print(f"report scrubbed: {n} excerpt(s) of the author's paragraph masked")


if __name__ == "__main__":
    if sys.argv[1] == "--scrub":
        scrub(sys.argv[2], sys.argv[3])
    else:
        splice(sys.argv[1], sys.argv[2])
