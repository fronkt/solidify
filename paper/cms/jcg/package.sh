#!/usr/bin/env bash
# Assemble the JCG upload files after jcg/build.sh: highlights and cover letter (Word), numbered figure
# files, the graphical abstract, and the zip. Run from the repository root:
#   bash paper/cms/jcg/package.sh
set -euo pipefail
cd "$(dirname "$0")"
pandoc Highlights.md -o Cai_TipSelection_JCG_Highlights.docx
pandoc CoverLetter.md -o Cai_TipSelection_JCG_CoverLetter.docx
python - Cai_TipSelection_JCG_Highlights.docx Cai_TipSelection_JCG_CoverLetter.docx <<'PY'
import sys
from docx import Document
from docx.shared import Pt
for path in sys.argv[1:]:
    d = Document(path)
    for st in d.styles:
        if st.type == 1 and st.font is not None:  # paragraph styles
            st.font.name = "Times New Roman"
            if not st.name.startswith("Heading") and st.name != "Title":
                st.font.size = Pt(12)
    for p in d.paragraphs:
        for r in p.runs:
            r.font.name = "Times New Roman"
    d.save(path)
print("highlights and cover letter in Times New Roman 12 pt")
PY
mkdir -p figures
i=1
for f in fig1_tip_shape fig2_transient fig3_width_ladder fig4_effective_anisotropy fig5_kr96_rows fig6_error_budget; do
  cp ../figures/$f.pdf figures/Figure_$i.pdf
  cp ../figures/$f.png figures/Figure_$i.png
  i=$((i + 1))
done
cp ../figures/graphical_abstract.tiff Cai_TipSelection_JCG_GraphicalAbstract.tiff
cp ../figures/graphical_abstract.pdf Cai_TipSelection_JCG_GraphicalAbstract.pdf
python - <<'PY'
import os
import zipfile
files = ["Cai_TipSelection_JCG_manuscript.docx", "Cai_TipSelection_JCG_CoverLetter.docx",
         "Cai_TipSelection_JCG_Highlights.docx"] + \
        [f"figures/Figure_{i}.pdf" for i in range(1, 7)]  # JCG asks for no graphical abstract
# Declaration of Interest from Elsevier's declaration tool (declarations.elsevier.com), uploaded as is (Word file)
import shutil
shutil.copy("../submission/Cai_TipSelection_CMS_DeclarationOfInterest.docx", "Cai_TipSelection_JCG_DeclarationOfInterest.docx")  # names no journal
files.append("Cai_TipSelection_JCG_DeclarationOfInterest.docx")
with zipfile.ZipFile("Cai_TipSelection_JCG_Submission.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(f, f.split("/")[-1])
print("zip:", len(files), "files")
PY
