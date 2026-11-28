# Paper Improvement Log (ARIS auto-paper-improvement-loop, 2026-11-28)

Reviewer: Codex `gpt-6.1-sol`, reasoning effort xhigh, read-only sandbox, a fresh thread every round (no
`codex-reply`, no fix summaries in the prompt). The reviewer saw a copy of `manuscript.md` with the author's name,
affiliation, e-mail and ORCID withheld, the Word-rendered PDF of that copy, the figures, highlights, `refs.bib`
and `data/ledger.json`. The author's AI-use declaration was never read by the executor or sent to the reviewer:
it lives only in the author's saved docx (`submission/author-saved/`, gitignored) and is copied into each final
build by `submission/splice_author_text.py`, which reports counts only.

A separate layout check per round (a Claude subagent viewing every rendered page, measuring figure text sizes from
the figure PDFs and their placed widths) covered legibility and typesetting.

## Score progression

| Round | Score | Verdict | Key changes |
|-------|-------|---------|-------------|
| Round 0 (as submitted-ready 2026-11-27) | 6/10 | Almost | baseline |
| Round 1 fixes -> Round 2 review | 6/10 | Almost | equation and figure numbering, figure legibility, acceptance formulas, kinetic-check definition, held-out <111> result, narrative and scope fixes |
| Round 2 fixes -> Round 3 review | 6/10 | Almost | Appendices A (kinetic derivation, residual table) and B (equilibrium protocol, effective d0), systematic offsets in the budget, Table 5 with reference values, Fig. 5 relative to PF, graphical abstract redesign |
| Round 3 fixes (final) | not re-reviewed | | Table 5 aliased row unbolded and estimate adjacent, Appendix A intermediate steps, consistent KR96 definition, scope slips, release tag |

## Round 1 review (raw, verbatim)

<details>
<summary>gpt-6.1-sol xhigh, thread 01a22413-aa35-74c1-9804-91698ae0fed7</summary>

## 1. Overall Score

**6/10 — promising contribution requiring substantial revision.**

All line references below refer to **manuscript.md**, not the PDF’s printed line numbers. I reviewed the source, all 33 rendered pages, the seven figure images, highlights, bibliography, and ledger, using only the supplied directory.

## 2. Summary

The manuscript presents a useful quantitative investigation of arithmetic precision, anisotropy calibration, discretization, and tip metrology in a three-dimensional WebGPU phase-field solver. Its strongest result is supported: at the two tested operating points, terminal selection constants change by at most 0.13% between fp32 and fp64, substantially less than the measured discretization effects. The paper needs clearer verification of its kinetic correction, more reproducible uncertainty definitions, several corrections to scope and terminology, and repairs to the rendered presentation.

## 3. Strengths

Ranked by importance:

- **Direct isolation of arithmetic precision.** The paired fp32/fp64 port, common rounded inputs, and comparison with WGSL provide substantially stronger evidence than agreement with a reference solution alone. The central precision conclusion should remain direct.
- **Separation of several sources of numerical discrepancy.** The width ladder, grid controls, equilibrium anisotropy measurements, and sampling analysis show why a favorable benchmark comparison need not establish convergence.
- **Quantitative transparency.** The unfavorable high-anisotropy results remain visible. Tables 1–5 agree with the ledger at their displayed precision.
- **Identification of sampling aliasing.** The nearly integer cell advance per checkpoint provides a concrete explanation for underestimated temporal variation in one run.
- **Appropriate distinction between lattice and continuum limits.** Lines 419–421 and 584–590 correctly explain why narrowing the interface at fixed \(\Delta x/W_0\) does not establish the continuum sharp-interface limit.
- **Practical relevance.** Cross-vendor agreement and measured memory/runtime requirements make the browser implementation useful to computational materials researchers.

## 4–5. Ranked Weaknesses and Actionable Fixes

**No CRITICAL flaw is demonstrated by the supplied material.** The following MAJOR issues should be resolved before submission.

### MAJOR 1 — The verification claims for the lattice kinetic correction are internally ambiguous

**Lines 132–153 and 599–603.**

Lines 143–146 describe 99 travelling-front cases along \(\langle100\rangle\), \(\langle110\rangle\), and \(\langle111\rangle\), then state that corrected residuals decrease by approximately sixteen per grid halving, leaving an \(O(\Delta x^4)\) remainder. Lines 151–152 and 599–601 state that oblique fronts retain an \(O(\Delta x^2)\) angular residual.

These statements require different residual definitions or an additional orientation-dependent subtraction. As written, the reader cannot tell what Eq. (4) actually passed.

**Fix without new simulations:**

- Define the residual used in each verification test.
- Give a compact existing-data table showing residuals and observed orders separately for each orientation.
- Include the main derivation steps yielding \(1321/9870\), preferably in an appendix.
- Use “interfaces normal to the principal axes” consistently; “principal-plane fronts” at line 599 is less precise.

Retain the actual evidence limitation at production spacing \(0.8\). **Demonstrating vanishing kinetics there would require additional valid runs; the present paper can proceed without that stronger claim.**

### MAJOR 2 — The acceptance calculation is insufficiently specified for reproduction

**Lines 226–242 and 486–497.**

The manuscript describes the ingredients of \(u_X\) and \(d_X\), but does not provide enough detail to reconstruct them unambiguously. Missing details include the window indices, combination of regression and spatial-fit errors, covariance treatment, handling of overlapping windows, and conversion of trends and ranges into propagated drift.

This matters because classifications change around the 10% threshold, and the manuscript documents both synthetic uncertainty undercoverage and aliased sampling.

**Fix without new simulations:**

Provide formulas or short pseudocode for the complete calculation, followed by one worked Table 5 row. Explicitly identify Eq. (7) as the paper’s **operational comparison criterion**; it is not a confidence interval or a certified accuracy bound.

The existing distinction between the recorded and estimated \(0.0171\) rows is valuable. Preserve both rows and their unfavorable budgets.

### MAJOR 3 — The equilibrium calibration’s promised independent check is not reported

**Lines 246–262, 431–452, and 666–671.**

Equation (8) determines an effective anisotropy from two support distances. That is sufficient for the assumed single-harmonic Wulff shape, but a discrete scheme need not preserve precisely that angular form. Line 256 mentions a held-out \(\langle111\rangle\) check without reporting its outcome, uncertainty, or criterion; the ledger does not supply that residual either.

There is also an incorrect control-inventory statement: **line 669 says calibrated grid and width controls exist at \(0.0265\), whereas the width control uses raw anisotropy.**

**Fix without new simulations:**

- Report the existing held-out support residuals and their interpretation.
- If those results are unavailable, describe the procedure consistently as a **two-support effective-anisotropy calibration**, rather than implying demonstrated matching of the entire equilibrium shape.
- Correct line 669 to distinguish the calibrated grid comparison from the raw-anisotropy width controls.

A calibrated width-convergence claim would require new runs. The current finite-width comparison does not require such a claim.

### MAJOR 4 — Project history and an overstrong inference weaken the scientific argument

**Lines 26–32, 47–77, 90–92, 285–294, and 544–553.**

The abstract opens with implementation constraints; the Introduction reaches the unresolved precision question only after substantial background. Section 2.7 explicitly adopts a progress-report structure, including an aborted campaign, successive reference misses, ladder extensions, and a cost-cap interruption.

More substantively, “show why that reading is wrong” at lines 548–552 rejects the inferred converged limit more strongly than the evidence permits. The experiments show that agreement at unmatched anisotropy and finite width **does not establish** convergence to solvability. They do not establish that the eventual limit differs from solvability.

**Text-only fix:**

- Open with the problem of attributing tip-selection error, then the missing precision-versus-discretization comparison, the method, and the strongest result.
- Compress Section 2.7 into scientific provenance: fixed comparisons within campaigns, adaptive hypothesis selection between campaigns, and the documented B-campaign exception.
- Move abandoned-run and cost-cap history to supplementary provenance if needed.
- Replace the rejected-conclusion framing with the supported statement that raw agreement cannot determine the converged limit.
- Present the high-anisotropy result first through its measured deficits and grid sensitivity, then its acceptance status.

Retain all unfavorable table entries. The high-anisotropy discrepancy is an unresolved accuracy weakness, not an accuracy–speed tradeoff.

### MAJOR 5 — The PDF loses essential numbering and reduces figure legibility

**Equation source lines 111–169, 236, 253, 596; figure-caption lines 343–353, 423–427, 454–456, 529–532, 568–572.**

The rendered PDF contains **no displayed equation numbers**, despite references to Eqs. (1)–(9). All six figure captions also lack their figure numbers. Plot legends and tick labels become very small after insertion into the document.

**Fix without new simulations:**

Repair numbering in the Word/PDF conversion, regenerate the document, and inspect the final PDF. Resize or rearrange plots so essential text is readable at the actual printed dimensions. Detailed figure-specific changes appear in Section 9 below.

### MAJOR 6 — The availability statement is ahead of the documented release status

**Lines 698–709 and author-note lines 715–716.**

The printed text says the raw archives are deposited and open. The supplied source’s publication checklist records that the Zenodo DOI is reserved and does not resolve until publication. This establishes a release-status issue within the supplied package; I did not check external services.

**Fix without new simulations:**

Complete and verify the archive publication and immutable code release, then make the availability statement match their actual status.

Also reconcile the assertion that every number is reproducible with the supplied ledger’s coverage: several important method/control numbers are absent from it, as detailed below.

### MINOR weaknesses

- **Ambiguous velocity normalization:** the summary calls “tip velocity” linear, while the demonstrated fit is for \(Vd_0/D\) (**38, 415–421, 690–691**).
- **False independence claim:** the morphology comparison uses \(\rho\) in its normalization despite saying it does not go through \(\rho\) (**534–542**).
- **Physical interpretation of Eq. (9):** \(2d_0/\rho\) is an isotropic capillary scale, not the actual anisotropic apex capillary undercooling (**592–598**).
- **Inconsistent anisotropy notation:** \(\varepsilon_4\) alternates between actual input and reference target (**122, 258–260, 298, 491–497**).
- **Caption–figure disagreement:** Fig. 4 shows appreciable error bars although its caption says fit errors are smaller than markers (**454–456**).
- **Unclear units in Table 3’s domain row and unexplained parentheses in Table 4** (**401–408, 458–468**).

## 6. Internal Consistency

The substantive disagreements and ambiguities found are:

| Location | Issue | Required correction |
|---|---|---|
| **143–152; 599–601** | Fourth-order corrected residuals are described across orientations, but oblique second-order residuals are also asserted. | Separate residual definitions and results by orientation. |
| **669–671 versus 316–321 and ledger** | Calibrated width controls are claimed at \(0.0265\), but the width arm is raw input \(0.0265\), effective \(0.0256146\). | State that only the grid comparison is calibrated there. |
| **38; 690–691 versus 415–421** | “Tip velocity is linear” leaves the normalization unclear. | Identify the supported fitted quantity explicitly as \(Vd_0/D\), linear in \(\lambda\) over the tested ladder. |
| **32–33; highlights, third bullet** | The 5–6% anisotropy effect is presented without its operating point. | Identify the \(0.0171,\ \Delta x/W_0=0.8\) comparison. Calibration raises recorded \(\sigma^*\) by 6.42% there, approximately 5.39% after the estimated sampling correction; other reported calibration shifts are 8.45% and 3.80%. Preserve comparison direction and denominator. |
| **546–548** | “All five \(\lambda=2.8\) arms” includes the width arm at \(\lambda=2.52\). | Say “all five arms of the \(\lambda=2.8\) control campaign.” |
| **505–507 versus ledger aliasing entries** | The 0.6–0.8% amplitude generalization includes a run whose aliased phase fit is poorly identifiable. | Restrict the amplitude statement to runs that adequately sample sub-cell phase. Do not interpret the aliased fit’s 1.375% amplitude as reliable evidence. |
| **534–540** | Shape comparison is said to avoid \(\rho\), then both coordinates and fit depths use \(\rho\). | Call it complementary normalized morphology. The exponent is scale invariant; \(A^{-1}\) generally is not. |
| **592–598** | Actual capillary undercooling is identified as \(2d_0/\rho\). | For continuum anisotropy (3), the \(\langle100\rangle\) stiffness is \(1-15\varepsilon_4\). Either include that factor or explicitly call the denominator an isotropic capillary scale. |
| **491–497 versus 298–321** | Table 5’s \(\varepsilon_4=0.0171\) labels a run whose Eq. (3) coefficient is approximately 0.017613. | Use \(\varepsilon_{\mathrm{KR}}\) for the target column. |
| **454–456 versus Fig. 4** | “Fit errors are smaller than the markers” conflicts with visible bars. | Define the bars correctly. For example, the baseline raw-0.0171 ledger uncertainty gives an uncertainty in \(\varepsilon_{\mathrm{eff}}/\varepsilon_4\) of approximately 0.00283. |
| **568–572 versus Fig. 6 axis** | Caption says changes “by factor”; axis shows absolute relative change in percent. | Describe percentage changes on a logarithmic axis. |
| **698–709 versus 715–716** | Open/deposited status conflicts with the recorded pending publication step. | Complete and verify the release, then synchronize the statement. |

**Quantitative checks that passed:**

- Tables 1–5 agree with the ledger at displayed precision, including signs, budgets, and bolding.
- Maximum terminal fp64/fp32 \(\sigma^*\) difference: **0.130337%**.
- Cross-vendor \(\sigma^*\) difference: **0.032580%**; “0.03%” is ordinary rounding.
- Width-fit intercepts: **0.0608704, 0.0640595, 0.0675419**, consistent with the text.
- Matched-anisotropy grid effects: estimated **−5.3571%** at \(0.0171\), measured **−5.3270%** at \(0.0265\).
- The estimated \(0.0171\) row correctly gives PF budgets **6.0% / 12.7%** and solvability budgets **5.4% / 11.8%**.
- Reference separations of **9–13%**, morphology values, memory estimates, and runtime summaries are consistent.

**Ledger coverage is incomplete.** The planar-front tests, synthetic estimator bias and stress test, 4.7%/2.5% effect of Eq. (4), and 0.14% far-face deviation are among the numbers absent from the supplied ledger. Author comments identify upstream sources, but those are outside the review package. These numbers are **unverified here, not demonstrated incorrect**.

## 7. Readability and Claim Calibration

### Definitions and run identification

- Define **KR98** explicitly on first use (**107**).
- Expand **WGSL** and **PDE** at first use (**80–83**).
- Define \(L,c_p,T_m\) alongside the temperature normalization (**109**).
- Distinguish input anisotropy, measured effective anisotropy, and reference target throughout.
- In Table 4, define parentheses as \(\varepsilon_{\mathrm{eff}}/\varepsilon_4\), and state the units of \(R\) and \(\Delta x\) (**458–468**).
- Replace generic uncertainty \(u\), which also denotes temperature, with quantity-specific \(u_X\) or words (**330–332, 532**).
- Identify the \(0.13\%\) result as a **terminal-window comparison at two operating points**, and the hardware comparison as the \(\lambda=4\) anchor. Keep the numerical conclusions unchanged (**30–31, 357–385, 677–679**).

### Sentences and paragraphs to repair

| Lines | Problem | Suggested treatment |
|---|---|---|
| **142** | “It contains no needle quantity” reads as self-defence. | Cut; the planar derivation should establish provenance. |
| **149–150** | A test “was refused” is internal workflow language. | State neutrally that it failed its temperature-perturbation validity criterion and supplies no production-spacing kinetic validation. |
| **173** | “Without a recorded derivation” is a provenance confession interrupting the numerical description. | Describe the limit as empirical and identify the step-halving evidence. |
| **223–224** | Personal negative about not implementing the later estimator. | State estimator comparability neutrally, preserving that it was not implemented here. |
| **285–294** | Development chronology replaces an argument. | Compress into protocol provenance; move project history out of the main narrative. |
| **503–518** | Begins with an acceptance verdict and then retracts it. | Lead with the aliasing mechanism, its quantitative effect, and the resulting comparison. |
| **534–542** | Dense mixture of decomposition, normalization, fit range, results, and protocol status. | Separate method from numerical comparison; remove the false independence claim. |
| **610–611** | “Narrower than we could afford” emphasizes resource history. | Use “below the smallest tested width.” |
| **630–643** | Combines an illustrative correction, several limitations, reference interpretation, and future work. | Separate the numerical illustration from the unresolved convergence conclusion; consolidate the missing-control inventory in Limitations. |

**Calibration in both directions:**

- Keep the supported **“within 5%”** point comparisons. Failure of an operational acceptance budget is a separate result and does not invalidate those numerical comparisons.
- Keep the strong conclusion that arithmetic precision is smaller than the measured numerical effects at the tested states.
- Keep the high-anisotropy **16.4% phase-field deficit** explicit.
- Preserve the specific contrary evidence concerning proposed kinetic and curvature mechanisms. Removing it would overstate the explanation.
- I found **no pervasive stacked-hedge problem** and **no conclusion ending in a new self-negation**. Most experiments have a clear argumentative duty; the conspicuous exceptions are the abandoned-run and cost-cap history.

## 8. Missing References

**No indispensable missing external reference emerged.** The manuscript already covers the principal thin-interface, dendrite-selection, lattice-anisotropy, GPU, and benchmark literature relevant to its argument, and every citation key resolves within `refs.bib`.

An original Ivantsov citation would be appropriate near lines 48–51, although the existing reviews provide context. The more important omission is the manuscript’s own derivation and verification of Eq. (4); an additional citation cannot replace that evidence.

The printed software and W3C references would benefit from retaining version or dated-specification information already present in the bibliography.

## 9. Visual Review

### General presentation

The 12-point body text, continuous line numbering, and double spacing are readable. Figures remain reasonably close to their first discussion, and I found no conspicuously orphaned heading.

The principal defects are:

- **All equation numbers disappear in the PDF.**
- **All six figure captions lack figure numbers.**
- Fig. 2 is cited before Fig. 1 in the source (**335 versus 340**).
- Conclusions switch to **9-point text** on PDF pages 26–27, inconsistent with the body.
- Essential plot text is too small at the inserted dimensions. Ordinary legend text reaches approximately **4.7 points in Fig. 3** and **4.9 points in Fig. 5**; mathematical superscripts are smaller still. High image resolution does not solve this.

### Figures

| Figure | Assessment and correction |
|---|---|
| **Fig. 1 — PDF p. 13** | Useful shape comparison. Some contour labels become approximately 5-point text. State the grid spacing for each case explicitly in panel (b). Add a distinction between the blue and green cases that survives grayscale reproduction. |
| **Fig. 2 — PDF p. 13** | The transient comparison has a clear purpose, but all series use the same solid-line/circle encoding and rely on color. Add distinct markers or line styles. The low-anisotropy overshoot is clipped by the upper boundary; expand the range to show it fully. |
| **Fig. 3 — PDF p. 16** | Scientifically central but compressed into three small panels. Enlarge the panels and legend. Distinguish the observed interval from extrapolation, for example through shading or lighter extrapolated segments. State that the percentages refer to the fitted value at \(\lambda=2.8\). |
| **Fig. 4 — PDF p. 17** | The legend overlaps the plotted region and lines. Move it outside or into clear space. Define the visible error bars and correct the caption’s smaller-than-markers statement. Its roughly 7-point ordinary text is more readable than that of several other figures. |
| **Fig. 5 — PDF p. 20** | Tiny legend, crowded logarithmic ticks, and overlapping points impede assessment. Simplify tick formatting, enlarge the panels, and distinguish measured results from any sampling-corrected estimate if both are shown. Retain all unfavorable values. |
| **Fig. 6 — PDF p. 22** | Effective visual summary, but the entries are heterogeneous sensitivities, corrections, and extrapolation ranges—not additive independent uncertainty components. Say so explicitly. Correct “by factor” to relative percentage change. The already quantified capillary-length offset could be included, or the figure described as selected effects. |
| **Graphical abstract** | The two-panel structure communicates the main comparison. The left legend crowds the plotting area. Identify the mixed grid spacings: the \(0.0265\) result is refined to 0.6, while the other displayed cases use 0.8. Identify the anisotropy associated with the matched-grid bar. |

### Tables

- Tables use **9-point ordinary text**. They are readable with effort but dense, especially Tables 1 and 5.
- **Table 5 splits negative percentage values across lines** in the PF-error column. Reallocate column widths or separate the PF and solvability comparison blocks.
- Table 3 mixes percentage entries with unitless small bounds. Label these explicitly or convert to a consistent convention.
- Table 4 needs definitions for parenthesized ratios and dimensional normalization.
- Decimal precision is generally consistent and appropriately chosen. The unfavorable numbers should remain.

## 10. Verdict

**Almost.**

The central precision result is credible and suitable for the journal. Submission should follow clarification of the kinetic verification and acceptance calculations, correction of the calibration/control descriptions, narrative revision, repaired PDF numbering and legibility, and confirmation of the data release.

**New simulations are not necessary for the present error-analysis contribution.** They would be necessary for stronger claims of continuum convergence, calibrated width convergence, or validated zero kinetics at production spacing.

</details>

### Round 1 layout check (summary)

All 33 pages viewed; figure text measured. Top items: no equation numbers; no "Fig. N." in captions; figure
text 4.7-6.5 pt after Word shrank the 7.1-7.4 in figures to 5.83 in; Table 5 minus signs alone at line ends;
Fig. 4 legend over data and caption contradiction; Fig. 2(a) clipped; Conclusions list in 9 pt; Tables 2 and 3
running into the next line; Eq. (4) mismatched delimiters; Figs 2 and 5 colour-only in grayscale. Also: tables
cited out of order (3 before 1), reference titles in mixed case, "Npj", hyphens for minus signs and ranges.

### Fixes implemented (Round 1)

Build and layout
1. Equation numbers restored: `submission/number_equations.py` reads `\tag{n}` from the Markdown and writes Word's
   native numbered equation array (`#(n)`); verified in the Word PDF.
2. Captions start with "Fig. N."; table captions with a bold "Table N." that keeps with its table.
3. `submission/postprocess_docx.py`: table cells get their own 9 pt style (pandoc's Compact style is shared with
   tight lists, which had put the Conclusions in 9 pt); top and bottom table rules and space after tables;
   figures centred and placed at their drawn size (pandoc had shrunk them to 5.83 in); figure captions upright;
   hanging indent in the references; Word told not to recompress pictures.
4. Display-math `\big`/`\Big` delimiters replaced by `\left`/`\right` (Eq. 4 brackets now match).
5. Typography: minus signs and en-dash ranges outside math; Table 5 cells kept on one line.

Figures (`scripts/figures.py`)
6. Every figure redrawn at the 6.5 in text width (Fig. 4 single column) with no text below 7 pt in the paper
   figures; tick labels black.
7. Fig. 1: shorter panel titles (no overlap), case identity by colour and marker, grid spacing in the legend.
   Fig. 2: marker and line style per run; limits show every point. Fig. 3: shared legend below; fits drawn
   lighter where extrapolated. Fig. 4: legend below the axes; ticks at the three anisotropies. Fig. 5: distinct
   marker per series; no mixed log tick formats. Fig. 6: values in a column right of the plot, reference-line
   labels above it. Graphical abstract: legend clear of data, Delta x/W0 = 0.6 marked, matched-grid bar names
   its anisotropy.

Text (`manuscript.md`)
8. MAJOR 1: the kinetic check now defines its residual (beta_s = -u_s/V extrapolated to V = 0), gives the
   per-halving factors (4 without, 15.8-16.7 with Eq. 4) for all three normals, and states that the angular
   O(dx^2) term vanishes for <100>, <110>, <111> and peaks near 3.6% of the principal coefficient at oblique
   normals. Section 2.1 and 4.2 now say the correction cancels the error along those three normals.
9. MAJOR 2: Section 2.4 gives the full u_X and d_X formulas (windows 1-4, 4-7, 7-10; error definitions; drift
   variations), calls B_X an operational comparison rule, and works the eps_KR = 0.0123 row (7.2%).
10. MAJOR 3: the held-out <111> support is reported (ledger `heldOut111`: below the single-harmonic value by at
    most 8e-4 of the mean support, 1.7-2.4% of its anisotropic part at dx 0.8, 0.8-0.9% at 0.6). Limitations now
    say only the grid control is calibrated at 0.0265 and no calibrated width control was run.
11. MAJOR 4: abstract opens problem -> gap -> test -> result; Section 2.7 compressed to provenance (aborted
    campaign and cost-cap history removed; the replaced registered run kept as one neutral sentence); Section 3.5
    now says the raw agreement "does not establish" convergence to solvability; the eps_KR = 0.0171 paragraph
    leads with the aliasing mechanism.
12. MAJOR 6: availability text no longer says "every number"; it names the tables, figures and result numbers
    and the research notes. The Zenodo DOI resolves once the author publishes the deposit (pending, author's step).
13. Minor: Vd0/D named as the linear quantity (abstract, conclusions); morphology paragraph no longer claims
    independence from rho; Eq. (9) denominator called the isotropic capillary scale; eps_KR used for calibrated
    runs (Table 5 column, Sections 3.4, 4.3, 4.5, figures); Fig. 4 and Fig. 6 captions corrected; Table 3 and 4
    units and parentheses defined; KR98, WGSL, PDE, T_m, L, c_p defined; scope of the 0.13% result stated in
    abstract, introduction and conclusions; "refused", "no needle quantity", "without a recorded derivation",
    "narrower than we could afford" removed; tables now first cited in numerical order; Table 1 grouped A0, W, B,
    R, C; reference titles in sentence case; "npj" protected.
14. Highlights and cover letter aligned (operating point of the 5-6% shift; "two operating points"; no
    "every number"; no "meets the same standard as conventional codes").

Not changed (and why): no appendix with the full 1321/9870 derivation (the derivation is in the archived research
notes cited by the availability statement); no Ivantsov original citation (the cited reviews cover it).


## Round 2 review (raw, verbatim)

<details>
<summary>gpt-6.1-sol xhigh, fresh thread 01a2242d-f157-7712-b5df-54dc05f2335e — 6/10, Almost</summary>

## 1. Overall score: **6/10**

A useful contribution that needs substantive revision of the methods documentation and interpretation before submission. I found no fatal physical error or substantive transcription error in the principal result tables.

## 2. Summary

The manuscript presents a controlled audit of arithmetic precision, anisotropy calibration, discretization, and tip metrology in a three-dimensional WebGPU phase-field solver. Its strongest result—the maximum 0.13% change in terminal selection constant between matched float32 and float64 calculations—is supported for the two tested operating points. The principal weaknesses concern reproducibility of the new kinetic correction and equilibrium calibration, incomplete accounting of known systematic effects, and several statements that confuse operational benchmark acceptance with convergence.

## 3. Strengths, ranked

- **Well-controlled precision comparison.** Holding the discrete update, rounded inputs, grid, schedule, and metrology fixed makes the float32/float64 comparison persuasive (L285–293, L375–399). This result should remain prominent and direct.
- **Anisotropy is treated as a measured numerical quantity.** Distinguishing input, effective, and target anisotropy materially improves the reference comparison; the held-out support direction provides a useful additional check (L261–283).
- **The width ladder exposes misleading pairwise convergence checks.** Small changes under individual controls coexist with appreciable extrapolation dependence (L407–439).
- **Adverse results remain visible.** The high-anisotropy discrepancy and the sampling problem are reported quantitatively rather than concealed behind an acceptance label (L507–548).
- **The main mathematical definitions are coherent.** The tip-radius definition, \(P\), \(\sigma^*\), their derived identities, the 19-point stencil, and the stated diffusion stability factor are mutually consistent.
- **The work has practical computational value.** Hardware portability, memory requirements, timings, and archived replay procedures make the study relevant to computational materials modelling.

## 4. Weaknesses, ranked

### CRITICAL

None identified from the supplied material.

### MAJOR

**M1. The new lattice-kinetic correction is insufficiently documented for independent assessment — L134–160.**

Equation (4) introduces the specific coefficient \(1321/9870\), supported by an asserted modified-equation derivation and 99 travelling-front cases. The manuscript provides neither enough derivation to assess the coefficient nor a validation table showing absolute residuals. Convergence ratios alone do not establish the practical magnitude of the remaining kinetics.

The absence of successful validation at the production spacing is a genuine limitation. It does **not** invalidate the arithmetic comparison, and the manuscript appropriately avoids claiming zero production-grid kinetics.

**M2. The equilibrium calibration is central but not reproducible from the methods as written — L263–283, L473–475, L693–695.**

The feedback-controlled relaxation lacks the volume definition, feedback law, stopping criterion, relaxation duration, and support-fitting details. Figure 4 introduces support-fit uncertainties without explaining their calculation. Effective capillary lengths appear in Limitations without explaining how they were extracted.

The calibration results themselves support the reported anisotropy matching; additional generic hedging would not improve them.

**M3. Some interpretation statements exceed what their particular evidence establishes — L37–40, L437–439, L664–667, L721–725.**

There are two distinct problems:

- The abstract’s “vanishing width” extrapolation omits the essential fixed-\(\Delta x/W_0\) qualification. The body correctly identifies this as a limit of the lattice model, rather than demonstrated continuum convergence.
- The assertion that the 10% budget “cannot discriminate” references separated by 9–13% is contradicted by Table 5: at the lowest anisotropy, the phase-field comparison passes and the solvability comparison fails. The unresolved issue is the **converged value**, not the mathematical discriminating ability of the acceptance rule.

The graphical abstract also labels the width extrapolation “≤18%.” The tested fit forms provide a range of estimates, not an established upper bound.

**M4. The sensitivity inventory omits known effects relevant to percent-level comparison — L228–229, L583–597, L693–695.**

The reported \(\sigma^*\) uses nominal \(d_0\), while the equilibrium calculations indicate a smaller effective capillary length. Because \(\sigma^*\propto d_0\), this approximately 1.2–1.3% normalization effect deserves visibility alongside the other sensitivities.

Similarly, the reported 0.8% synthetic estimator bias is absent from Figure 6, and the manuscript does not establish whether it is already represented by \(u_\sigma\). These omissions matter particularly when discussing the 0.6% agreement at the lowest anisotropy. They do not overturn the larger separation between arithmetic and discretization effects.

### MINOR

- **The opening delays the scientific problem — L26–28, L47–100.** The abstract starts with GPU arithmetic and the WebGPU restriction; the introduction spends five paragraphs on background before presenting the actual question.
- **Project history interrupts the scientific argument — L306–312, L568–577.** Campaigns “following a miss,” implementation chronology, and the earlier public validation note create a progress-report structure.
- **Several phrases are defensive or confessional — L229–231, L565–566, L664–669.** Examples include the unimplemented estimator explanation, the morphology comparison’s protocol disclaimer, and “What the data do establish is narrower.”
- **Target and input anisotropy notation is occasionally mixed — L34–36, L491–499, L715–719.** After calibration, \(\varepsilon_4\) and \(\varepsilon_{\mathrm{KR}}\) are different quantities.
- **Some implementation details needed for reproduction are missing — L119, L171–173.** Explain the treatment of vanishing gradients when computing normals and whether clipping activates materially in the reported runs.
- **The reference comparison is unnecessarily difficult to reconstruct — L507–518.** Table 5 gives percentage differences without displaying the actual KR96 reference values.
- **Small typography and split captions weaken presentation — L314–339 and the figure/table locations discussed below.**

## 5. Actionable fixes for the major weaknesses

| Issue | Fix possible without new simulations |
|---|---|
| **M1: kinetic correction** | Add an appendix deriving the coefficient and documenting the existing planar-front setup. Include representative absolute corrected and uncorrected \(\beta_s\), grid spacings, normals, sampled speeds, extrapolation procedure, and observed convergence orders. State the unsuccessful production-spacing validation neutrally in Limitations. |
| **M2: equilibrium calibration** | Add the existing equilibration protocol, feedback and volume equations, stopping tolerances, support-fit procedure, uncertainty propagation, and effective-\(d_0\) extraction. An appendix or supplementary methods section is sufficient. |
| **M3: interpretation** | Qualify linear velocity dependence by the tested range. Identify the extrapolation as being at fixed \(\Delta x/W_0=0.8\). Replace the acceptance-rule statement with: “The unresolved grid and width dependence prevents identification of the converged value relative to the two references.” Replace graphical-abstract “≤18%” with the reported fit-dependent range. |
| **M4: sensitivity inventory** | State the nominal-\(d_0\) normalization near the first results. Add the effective-\(d_0\) sensitivity to Figure 6 or its accompanying discussion, and explain how the synthetic estimator bias relates to \(u_\sigma\). Retain the current table values and avoid counting overlapping effects as independent errors. |

**New runs are required** to establish negligible kinetics at the production spacing, demonstrate continuum convergence, or replace the borrowed sampling correction with a direct measurement. Those stronger results are not necessary for a clearly framed audit of the present discrete solver.

## 6. Internal consistency

The numerical audit against the ledger found the principal numerical claims and Tables 2–5 consistent within their stated rounding.

The following discrepancies or definition mismatches need correction:

| Location | Finding |
|---|---|
| **L91–93 versus L257–259** | “Every checkpoint was re-measured” overstates the replay’s independence. It re-fits stored crossing heights; it does not independently recover those crossings from fields. Say that tip fits and window kinematics were independently recomputed from archived crossings. |
| **L664–667 versus Table 5** | The statement about the 10% rule is logically incorrect. At \(\varepsilon_{\mathrm{KR}}=0.0123\), the \(\sigma^*\) budgets are **7.2% against phase-field** and **15.9% against solvability**. |
| **L693–695 versus equilibrium ledger** | “1.25%” and “0.7%” are not universal deficits. Across the supplied equilibrium measurements, the deficits are approximately **1.20–1.32%** at spacing 0.8 and **0.72–0.77%** at 0.6. Identify a representative case or give ranges. |
| **L560–565 versus morphology ledger** | The three common depths are the selected comparison range, not the full available coverage of both high-anisotropy patches. Explicitly say the comparison fits use \(0.75\rho,\rho,1.25\rho\). |
| **L34–36, L491–499, L715–719** | Use \(\varepsilon_{\mathrm{KR}}\) for calibrated target strengths, retaining \(\varepsilon_4\) for actual inputs. |
| **Graphical abstract versus L435–438** | “≤18%” converts a fit-dependent extrapolation range into an unsupported bound. |

Important apparent differences are **not contradictions**: the measured and sampling-corrected central-anisotropy errors (−3.8% and −4.7%); the anisotropy shifts (6.4% measured, about 5.4% corrected); the raw-input grid change (−3.2%) versus the estimated matched-anisotropy change (about −5.4%); the morphology common-range fits; and the precision effects, portability result, extrapolations, memory figures, and timings, which match the ledger. The highlights agree with the manuscript and ledger. The supplied ledger does not contain the planar-front cases, synthetic metrology controls, or raw transient series, so those tests could not be independently reconstructed from this review package.

## 7. Readability and narrative

- **L233–246:** The uncertainty and drift definitions are too dense for a single paragraph. Separate checkpoint errors, window estimates, propagated quantities, drift, and validity gates. Preserve the maxima and overlapping-window definitions.
- **L494–499:** “Which the measured \(\sigma^*\) exceeds” has an unclear antecedent. State explicitly that measured \(\sigma^*\) exceeds the predicted value by 0.67%. Identify which grids correspond to the +1.2% and +0.23% residuals.
- **L199–208:** The scaling targets equal domain sizes in **reference-based** diffusion lengths. Calling them simply “the same size in diffusion lengths” sounds exact despite changes in measured velocity.
- **L556–566:** Define the azimuthal angle \(\varphi\) explicitly. A compact morphology table would make the multiple exponents, amplitudes, spacings, and reference values easier to follow.
- **L711–714:** “In the paired raw/calibrated runs” would clarify the scope of the reported 5–8% shift.

For the opening, lead with the problem of separating arithmetic error from anisotropy and discretization error, then the missing controlled comparison, the paired precision test, and its strongest result. Move the WGSL type restriction after that scientific motivation. For the narrative, retain the raw-input experiments; cut the earlier-public-note sentence at L576–577 and compress implementation chronology at L306–312. Replace confessional wording with factual method descriptions. There is **no pervasive stacked hedging**, and the conclusion does **not** end on a new self-negation.

## 8. Missing references

No clearly essential missing citation is established from the permitted local material. The more pressing need is a derivation and supporting documentation for the manuscript’s own kinetic correction.

## 9. Visual review

The PDF is orderly, double spaced, and continuously line numbered. Equations and symbols render cleanly. Figure style is consistent, but ordinary legend text is approximately **7.5 pt**, with some mathematical subscripts approximately **5.25–5.95 pt**. Fig. 1: increase legend and contour-label sizes; caption splits across pp. 13–14. Fig. 2: late-time markers overlap; ±1% band faint. Fig. 3: enlarge legends and strengthen the pale extrapolation lines. Fig. 4: embedded at only about 3.4 in wide; enlarge it. Fig. 5: consider adding the sampling-corrected estimate with a distinct symbol; caption splits across pp. 21–22. Fig. 6: stagger the 9%/10% threshold labels and incorporate the normalization issue; caption splits across pp. 23–24. Graphical abstract: text small at native size; replace “≤18%” with the fit-dependent range; use a distinct refined-grid marker. Tables 1 and 5 are dense; Table 5 needs clearer separation of \(P\) and \(\sigma^*\) errors and budgets and should include the KR96 reference values; its caption splits across pp. 19–20.

## 10. Verdict: **Almost**

The central arithmetic result is supported and publishable. Before submission, complete the correction and calibration methods, repair the convergence/acceptance distinction, expose the known systematic effects, and improve figure typography and caption placement. These revisions can preserve the paper’s supported claims and all unfavorable results without requiring new simulations.

</details>

(Sections 6, 7 and 9 of this raw review are reproduced in full in substance; the reviewer's long per-figure table
and internal file-citation markers are condensed to plain text. Nothing was reworded in its findings.)

### Round 2 layout check (summary)

36 pages viewed; figure text measured (7.5 pt ticks/legends, 5.25 pt sub/superscripts; all figures placed 1:1).
MAJOR: Eq. (1) ran 14 pt into the right margin with "(1)" touching it; graphical abstract text 4.1-7.0 pt, too
small at 13 x 5 cm, and its legend ("Delta x/W0 = 0.8") contradicted its annotation (0.6) for the same marker;
Table 1 bottom rule touched the "3. Results" heading; Table 5 headers broke mid-ratio; Fig. 5(a) cluster at 0.0265
unreadable on a log axis. MINOR: captions split across pages (Figs 1, 5, 6; Table 5); Table 5 cited before Table 1;
inline math broken across lines; Fig. 6 range labels with hyphens; Table 1 vs Table 4 decimals; "float64-float32"
hyphen; bold "Table N." vs plain "Fig. N."; Elsevier subsection numbers "2.1."; reference colon capitalization,
[34] repeated venue.

### Fixes implemented (Round 2)

Methods and evidence
1. M1: new Appendix A derives Eq. (4) (static profile A.1, projected kinetic coefficient A.2, coefficient A.3;
   algebra re-checked: a1*a2 = 47*sqrt(2)/120, 1/20 + 331/3948 = 1321/9870), describes the 99 cases (72 profiles
   + 27 controls) and gives Table A.1 of absolute zero-speed residuals for all three normals and spacings, with the
   fit-model sensitivity that leaves the sign of the finest residual undetermined (source:
   scripts/research/quant3d-lattice-kinetic.md).
2. M2: new Appendix B gives the equilibrium protocol (box sizes, seed, mirror faces, no heat equation, volume
   feedback every 4 tau0 with gain 0.75 and 0.002 clamp, horizons and cadence, support-fit windows and error,
   epsilon_eff uncertainty, acceptance tolerances) and the effective-d0 extraction (Gibbs-Thomson at the held
   temperature), from scripts/verify-quant3d-wulff.mjs, the q3d equilibrium matrix and the Wulff analysis code.
3. M3: abstract and conclusions qualify the width extrapolation "at fixed Delta x/W0"; Section 4.3 now says the
   10% budget separates the references at 0.0123 but the unresolved grid and width dependence prevents
   identifying the converged value; graphical abstract shows the 6.9-18% range, not "<=18%".
4. M4: Section 3 states the nominal-d0 normalization and the 1.2-1.3% (0.7-0.8%) effective-d0 deficit;
   Section 2.4 says the 0.8% estimator bias is systematic and not in u_sigma; Section 4.1 discusses both offsets
   and their bearing on the 0.6% agreement at 0.0123; Fig. 6 gains both entries (ledger d0Deficit and
   metrologyBias).

Text
5. Abstract opens on the separation problem; introduction states it at the end of paragraph 1; "re-measured" ->
   "tip fits recomputed from the archived crossings"; Section 2.7 chronology compressed; earlier-public-note
   sentence removed; "we did not reimplement" and the morphology protocol disclaimer replaced by factual wording;
   prediction sentences in 3.3 clarified with the grids named; "diffusion lengths based on KR96's solvability
   velocities"; phi defined and the morphology formula displayed; "in the paired raw and calibrated runs";
   eps_KR used for calibrated targets in 3.3 and the conclusions; vanishing-gradient branch of the flux pass
   stated; Eq. (1) rewritten with the anisotropic flux A named so it fits the line.

Tables and figures
6. Table 5 regenerated from the ledger (scripts/tables.py -> data/table5.md): two rows per run (PF, solv.) with
   the KR96 reference values, separate e_P, e_sigma, B_P, B_sigma columns, short headers that do not wrap.
   Table 1 input decimals match Table 4. Table cited in numerical order again (worked example cites Section 3.4).
7. Fig. 5 redrawn as sigma*/sigma*_PF and P/P_PF (the 0.0265 gaps are now readable), distinct filled/open marker
   per series, sampling-corrected estimate added. Fig. 4 enlarged (5.0 in) with the legend beside it. Fig. 2
   markers thinned and the +-1% band darkened. Fig. 3 extrapolations stronger, panel letters spaced. Fig. 1
   contour labels on white boxes, upright "tip" subscripts. Fig. 6: en-dash ranges, staggered threshold labels.
   All figure text raised to 8-9 pt (sub/superscripts about 5.6 pt). Graphical abstract redesigned as one panel
   with 8-9 pt text. (Arial was tried for figure text and rejected: its math placement misaligned superscripts;
   DejaVu Sans kept.)
8. Build: captions kept together and with their floats; space after a table now also when a heading's bookmark
   follows it; bold "Fig. N."; Elsevier subsection numbers "2.1."; reference colon capitalization made consistent;
   [34] cited as Computing in Cardiology 52.


## Round 3 review (fresh thread 01a22440-2683-74a0-9bd4-1694792932e4) — 6/10, Almost

<details>
<summary>gpt-6.1-sol xhigh, findings (verbatim headings and findings; long per-figure prose condensed)</summary>

**1. Overall score: 6/10 — weak accept, subject to revision.** The central result is supported: arithmetic
precision is a much smaller effect than anisotropy calibration and spatial discretization at the tested operating
points. The manuscript is close to submission, but several presentation and reproducibility issues should be
resolved first.

**2. Summary.** This paper separates arithmetic, anisotropy-definition, metrology, and discretization effects in
three-dimensional dendrite-tip selection using a single-precision WebGPU solver. Its strongest contribution is the
controlled precision comparison, supported by equilibrium anisotropy calibration and a width ladder that
demonstrates why small pairwise changes do not establish convergence. The paper supports its bounded
error-separation claim; it does not establish continuum-converged tip selection across the three anisotropies.
That distinction is generally handled well.

**3. Strengths:** convincing arithmetic comparison (~0.13%); physically meaningful anisotropy calibration with the
<111> support test; a useful convergence argument (width ladder; fixed-grid vs continuum limit distinguished);
a valuable metrology finding (aliasing); unfavorable results retained and interpreted; strong reproducibility
provisions.

**4. Weaknesses.** CRITICAL: none identified.
- MAJOR 1 — Table 5 gives visual authority to an acceptance classification that the analysis supersedes (bold
  "accepted" on the aliased 0.0171 row). Fix: label it as aliased/superseded, place the estimate beside it,
  revise the bolding convention; keep every value.
- MAJOR 2 — The relaxation-time correction needs a more reproducible derivation: Appendix A jumps over the
  temperature correction and projection that produce 331/(5040 sqrt2 D); define q'; explain the stencil
  reduction for diagonal normals. "I found no demonstrated algebraic error in the displayed correction."
- MAJOR 3 — The evidential status of KR96's anisotropy definition is inconsistent (categorical in 2.5/3.3,
  "implied reading" in 4.3). Fix: state the mapping once, consistently.
- MINOR — "10% convergence rule" / "10% grid rule" conflated with the Eq. (7) acceptance budget.
- MINOR — numerical and scope slips: est. row rho should be 20.6 cells (20.51321/(1-0.0048428)); "5-8% in the
  paired raw and calibrated runs" omits the refined pair (6.42%, 8.45%, 3.80%); "each run lasts about 15
  diffusion times" holds for the calibrated runs only (lambda = 5 ladder run: 12.39, final span 1.85); the hidden
  0.7% oscillation is the twin's measured amplitude (0.6785%); Fig. 6 matched-grid label should read eps_KR;
  morphology coordinates normalized by rho twice.
- MINOR — introduction background and protocol chronology; Section 3.5 "read alone ... suggest" framing.
- MINOR — "we have not run it on that machine" phrasing; describe the 12-14 h as a projection.

**6. Consistency audit:** all main numbers agree with the ledger (precision -0.05049% / +0.130337%; width
extrapolations 6.857/12.338/18.340%; matched grid -5.32696%; KR96 separations 9.42/9.00/12.68%; Table 5 budgets;
hardware, memory, throughput, wall times, equilibrium calibration, capillary-length deficits; identities
Vd0/D = 2P^2 sigma* and rho/d0 = 1/(P sigma*)).

**7-9.** Readability: compact metrology definitions; Ivantsov result applies to an isothermal paraboloid; lead 4.2
with the 6-11% vs 4.7% comparison. No pervasive stacked hedges; abstract opens on the error-separation problem;
conclusion ends positively. Visual: consistent typography, readable equations, no clipping; Fig. 3 should flag the
calibrated diamond as the aliased measurement; Fig. 6 label; graphical abstract should say the 5.3% grid effect is
from the 0.0265 pair and mark the extrapolation as a range.

**10. Verdict: Almost.** "A new simulation campaign is not required for the paper's present scope."
</details>

### Fixes implemented (Round 3)

1. Table 5 regenerated: the 0.0171 row is labelled "(aliased)" and no longer bold; the sampling-corrected estimate
   follows it directly with rho = 20.6 cells; the caption explains that the estimate supersedes the recorded
   classification; bold now means accepted and not superseded.
2. Appendix A: defines the prime, explains why the one-dimensional reduction holds for <110> and <111> (the
   leading truncation error of L19 is isotropic), gives theta(q) (A.2) with its boundary condition, the projection
   with the (1-q^2)^2 weight, the three moments and the 331/5040 split (180/5040 + 151/5040); equations renumbered
   A.1-A.4. All steps checked against scripts/research/quant3d-lattice-kinetic.md.
3. KR96 definition stated once: KR96 define the grid-corrected anisotropy by equilibrium-shape matching (quoted
   in refs-ledger.md); the paper reads their Table I column as that value and says so in 2.5 and 4.3 consistently.
4. "Convergence rule"/"grid rule" replaced by "pairwise changes below 10%"; "each calibrated run"; conclusions say
   "at that spacing" for the 5-8% shift and attribute the 0.7% amplitude to the raw-anisotropy twin; Ivantsov
   scoped to an isothermal paraboloid; morphology depths written in units of rho once; Section 3.5 reframed around
   how an unmatched anisotropy moves a run onto the wrong reference; 4.4 runtime stated as a projection; eps_KR for
   the 0.0265 matched pair in text and Fig. 6; Fig. 3 caption flags the aliased diamond; graphical abstract labels
   "grid refinement (0.0265 pair)" and "width extrapolation (range)".
5. Release tag: the paper and cover letter now cite tag cms-submission-2026-11-28 (created at the final commit);
   the earlier cms-submission-1 tag predates this loop's script changes and is left unchanged.

Not changed: no Ivantsov original citation (optional per all three rounds); the failed temperature-perturbation
arm stays in Section 2.1 as one neutral sentence; Fig. 2 has no late-time inset (the stationarity numbers are in
the text).
