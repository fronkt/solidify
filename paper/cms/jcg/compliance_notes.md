## 5b. Word render (Microsoft Word via export_pdf.ps1), JCG build 2026-12-01

- 41 pages, Letter, Times New Roman 12 pt, double spacing, continuous line numbers, page numbers. Title page and
  page 2 read on the rendered PDF.
- Paragraph diff against the CMS build: 164 paragraphs each, only the abstract differs (cut from 241 to under
  200 words; the cross-GPU 0.03% clause dropped, every other number unchanged).
- Figures inline in the manuscript and as separate vector files Figure_1-Figure_6.pdf (guide: "supplied as
  separate files", "Figure_1, Figure_2 etc.").
- Cover letter: one page in Word (346 words); no referees, funding or declarations (guide).

## 5c. Semantic spot-check

- References unchanged from the CMS build (elsevier-with-titles CSL, numbered in order of first citation, article
  titles included); the guide accepts any consistent style at submission.
- Section order and required statements as in the CMS build; the generative-AI heading already matches the
  guide's wording; the author's own text is spliced in by script and never read.
- Open author items (not audit failures):
  1. Length guideline (20 pages, 10 figures and tables suggested for theory papers): the build is 41 pages with
     12 figures and tables.
  2. Portal choices: SSRN preprint option; suggested referees if the portal asks (Tourret, Takaki, Plapp;
     alternate Mullis, as in the CMS letter).
