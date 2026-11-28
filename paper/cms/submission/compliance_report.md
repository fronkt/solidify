# Compliance report — Cai_TipSelection_CMS_manuscript.docx vs Computational Materials Science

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
| PASS | abstract word count | limit 250, got 247 |
| PASS | keyword count | want 1–6, got 6 |

**26 checks: 26 PASS, 0 WARN, 0 FAIL**

## 5b. Word render (Microsoft Word via export_pdf.ps1), final build 2026-11-28

- 41 pages, Letter, Times New Roman 12 pt, double spacing, continuous line numbers, page numbers: confirmed on
  the rendered PDF (title page, Fig. 1, Table 5, Fig. 6 and Appendix A pages read after the final build; every
  page of the review copy read in three layout passes, see paper/cms/PAPER_IMPROVEMENT_LOG.md).
- Display equations carry Word-native numbers (1)-(9) and (A.1)-(A.4) (submission/number_equations.py); one
  unnumbered display (the tip-shape decomposition in Section 3.4).
- Tables 1-5 and A.1: 9 pt single-spaced cells, header and outer rules, space before the following text; captions
  above, bold "Table N.", kept with their tables.
- Six figures inline at their drawn size (6.5 in text width; Fig. 4 at 5.0 in), no figure text below 8 pt except
  sub- and superscripts (about 5.6 pt); captions below, bold "Fig. N."; separate files Fig1-6.pdf (vector) and
  600 dpi PNG. Word's PDF export embeds about 200 ppi copies; Editorial Manager builds its own PDF.
- Graphical abstract: one panel, 13 x 5 cm, 8-9 pt text, 1535 x 590 px TIFF (minimum 1328 x 531) plus PDF.

## 5c. Semantic spot-check

- References: elsevier-with-titles CSL, numbered in order of first citation; article titles in sentence case;
  entries verified against Crossref or DataCite (paper/cms/refs-ledger.md).
- Section order and required statements: present (Appendices A and B after the Conclusions; Data and code
  availability, CRediT, competing interest, funding, generative-AI declaration before the References).
- Generative-AI declaration: written by the author in Word and copied into each build by
  submission/splice_author_text.py from submission/author-saved/ (gitignored); its text is never printed or read
  by the build tools, and this report masks any excerpt of it.
- Open author items (not audit failures):
  1. Zenodo draft 10.5281/zenodo.24617045: the author publishes it before submitting.
  2. Declaration of competing interest file: generated in Editorial Manager with Elsevier's tool.
  3. Cover letter: the author dates it.
