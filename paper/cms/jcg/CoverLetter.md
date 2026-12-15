Frank Cai\
Purdue University, West Lafayette, IN 47907, USA\
frankyc11223@gmail.com

December 15, 2026

The Editors\
*Journal of Crystal Growth*

Dear Editors,

I am submitting the manuscript "Single precision is not the limiting error: convergence and error budget of
three-dimensional dendrite tip selection with a WebGPU phase-field solver" for consideration as a research
article in the *Journal of Crystal Growth*.

The paper asks how accurately a phase-field simulation of free dendritic growth from an undercooled pure melt
recovers the tip selection constant $\sigma^*$, and what limits that accuracy. It tests a single-precision WebGPU
phase-field solver against the three-dimensional phase-field and numerical-solvability values of Karma and Rappel
(1996) at three cubic anisotropies. A float64 transliteration of the same update changes $\sigma^*$ by at most
0.13%, so arithmetic precision is not the limit. The larger effects are the definition of the anisotropy strength
(matching Karma and Rappel's grid-corrected value moves $\sigma^*$ by 5–6%), the lattice spacing, and a slow,
linear convergence in interface width. Together they are as large as the 9–13% gap between the phase-field and
solvability references, so this benchmark cannot by itself say which of the two a converged simulation approaches.
The paper also documents a sampling artifact that can bias tip-radius measurements on a lattice, and how to avoid it.

The work belongs to the journal's coverage of the theory of growth and transport phenomena: dendrite tip selection
is a central problem in crystal growth from the melt, and phase-field simulations are a standard way to test it.
The manuscript gives readers who run such simulations a measured size for each numerical error on a
three-dimensional reference problem, and a protocol for the tip metrology. The source code, run protocols and the
scripts that produce every table, figure and result number are public (https://github.com/fronkt/solidify), and
the raw checkpoint data are on Zenodo (doi:10.5281/zenodo.24617045).

A separate manuscript on the same software as a teaching tool (two-dimensional, qualitative) is under review at
the *Journal of Materials Education*; it contains none of the three-dimensional results reported here.

Thank you for considering this submission.

Sincerely,

Frank Cai
