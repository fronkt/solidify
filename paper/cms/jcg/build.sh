#!/usr/bin/env bash
# Build the Journal of Crystal Growth submission manuscript, apply the JCG spec, audit it and render it with Word.
# Run from the repository root: bash paper/cms/jcg/build.sh
# The science text is paper/cms/manuscript.md verbatim; the abstract (cut to JCG's 200-word limit) and the keyword line are swapped for jcg/abstract.md and jcg/keywords.txt.
# Reuses the helpers in paper/cms/submission/ (equation numbering, docx post-processing, AI-declaration splice).
# The author's own AI declaration is copied by script from submission/author-saved/ (gitignored), never printed.
set -euo pipefail
cd "$(dirname "$0")/.."
SKILL="C:/Users/frank/.claude/skills/journal-submission/scripts"
SRC=build/manuscript_jcg.md
OUT=jcg/Cai_TipSelection_JCG_manuscript.docx
REPORT=jcg/compliance_report.md
AUTHOR_DOCX=submission/author-saved/manuscript_author_2026-11-28.docx
CSL=${CSL:-elsevier-with-titles.csl}
mkdir -p build
python -I - manuscript.md jcg/abstract.md jcg/keywords.txt "$SRC" <<'PY'
import io, sys
src, ab, kw, out = sys.argv[1:]
text = io.open(src, encoding="utf-8").read()
keywords = io.open(kw, encoding="utf-8").read().strip()
abstract = io.open(ab, encoding="utf-8").read().strip()
lines = text.split("\n")
hits = [i for i, ln in enumerate(lines) if ln.startswith("**Keywords:**")]
assert len(hits) == 1, f"expected one keyword line, found {len(hits)}"
lines[hits[0]] = "**Keywords:** " + keywords
head = [i for i, ln in enumerate(lines) if ln.strip() == "# Abstract"]
assert len(head) == 1, "expected one Abstract heading"
lines[head[0] + 1:hits[0]] = ["", abstract, ""]
io.open(out, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
print("source:", out, "| abstract words:", len(abstract.split()), "| keywords:", keywords)
PY
pandoc "$SRC" --citeproc --csl "$CSL" --resource-path=. -o "$OUT"
[ -f "$AUTHOR_DOCX" ] || { echo "missing $AUTHOR_DOCX" >&2; exit 1; }
python submission/splice_author_text.py "$OUT" "$AUTHOR_DOCX"
python submission/number_equations.py "$OUT" "$SRC"
python "$SKILL/apply_format.py" "$OUT" --spec jcg/requirements.md --out "$OUT"
python submission/postprocess_docx.py "$OUT"
python "$SKILL/audit.py" "$OUT" --spec jcg/requirements.md --out "$REPORT" | tail -2
python submission/splice_author_text.py --scrub "$REPORT" "$AUTHOR_DOCX"
{ echo; cat jcg/compliance_notes.md; } >> "$REPORT"
powershell -NoProfile -ExecutionPolicy Bypass -File "$SKILL/export_pdf.ps1" -DocxPath "$(cygpath -w "$PWD/$OUT")"
