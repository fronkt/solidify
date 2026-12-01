# Compliance report — Cai_TipSelection_JCG_manuscript.docx vs Journal of Crystal Growth

| Status | Check | Detail |
|---|---|---|
| PASS | page size (section 1) | want (21.59, 27.94) cm, got (21.59, 27.94) cm |
| PASS | top margin (section 1) | want 2.54 cm, got 2.54 cm |
| PASS | bottom margin (section 1) | want 2.54 cm, got 2.54 cm |
| PASS | left margin (section 1) | want 2.54 cm, got 2.54 cm |
| PASS | right margin (section 1) | want 2.54 cm, got 2.54 cm |
| PASS | line numbers (section 1) | want continuous, got continuous |
| PASS | page numbers (section 1) | PAGE field in footer |
| PASS | Normal style font | want Times New Roman, got Times New Roman |
| PASS | Normal style size | want 12.0 pt, got 12.0 |
| PASS | Normal style line spacing | want 2.0, got 2.0 |
| PASS | theme-font overrides | no theme fonts in styles part |
| PASS | run-level font overrides | none found |
| PASS | run-level size overrides | none found |
| PASS | paragraph line-spacing deviations | none found |
| PASS | text highlighting | 0 highlighted runs |
| PASS | colored text (direct) | 0 colored runs (check deliberate vs leftover) |
| PASS | required section: Abstract | found |
| PASS | required section: Conclusions | found |
| PASS | required section: Data and code availability | found |
| PASS | required section: CRediT | found |
| PASS | required section: Declaration of competing interest | found |
| PASS | required section: Declaration of generative AI | found |
| PASS | required section: References | found |
| PASS | section order | Abstract → Introduction → Model and numerical method → Results → Discussion → Conclusions → Data and code availability → CRediT authorship contribution statement → Declaration of competing interest → Funding → Declaration of generative AI → References |
| PASS | abstract word count | limit 200, got 199 |
| PASS | keyword count | want 1–7, got 6 |

**26 checks: 26 PASS, 0 WARN, 0 FAIL**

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
