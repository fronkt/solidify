#!/usr/bin/env bash
# Build the CMS submission manuscript from paper/cms/manuscript.md, apply the approved spec, audit it and
# render it with Word. Run from the repository root: bash paper/cms/submission/build_submission.sh
# Optional environment: SRC (markdown source, default manuscript.md), OUT (docx), REPORT (audit report),
# SPLICE=0 to keep the AI-declaration placeholder. By default the author's own declaration paragraph is copied
# by script from submission/author-saved/ (gitignored); it is never printed.
set -euo pipefail
cd "$(dirname "$0")/.."
SKILL="C:/Users/frank/.claude/skills/journal-submission/scripts"
SRC=${SRC:-manuscript.md}
OUT=${OUT:-submission/Cai_TipSelection_CMS_manuscript.docx}
REPORT=${REPORT:-submission/compliance_report.md}
AUTHOR_DOCX=submission/author-saved/manuscript_author_2026-11-28.docx
SPLICE=${SPLICE:-1}
pandoc "$SRC" --citeproc --csl elsevier-with-titles.csl --resource-path=. -o "$OUT"
if [ "$SPLICE" != 0 ]; then
  [ -f "$AUTHOR_DOCX" ] || { echo "missing $AUTHOR_DOCX (set SPLICE=0 to keep the placeholder)" >&2; exit 1; }
  python submission/splice_author_text.py "$OUT" "$AUTHOR_DOCX"
fi
python submission/number_equations.py "$OUT" "$SRC"
python "$SKILL/apply_format.py" "$OUT" --spec submission/requirements.md --out "$OUT"
python submission/postprocess_docx.py "$OUT"
python "$SKILL/audit.py" "$OUT" --spec submission/requirements.md --out "$REPORT" | tail -2
if [ "$SPLICE" != 0 ]; then python submission/splice_author_text.py --scrub "$REPORT" "$AUTHOR_DOCX"; fi
# the render and spot-check notes (stages 5b/5c) live in their own file so a rebuild cannot erase them
{ echo; cat submission/compliance_notes.md; } >> "$REPORT"
powershell -NoProfile -ExecutionPolicy Bypass -File "$SKILL/export_pdf.ps1" -DocxPath "$(cygpath -w "$PWD/$OUT")"
