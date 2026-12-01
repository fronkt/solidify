A phase-field solver's error against a quantitative benchmark combines arithmetic, anisotropy and discretization
effects that are rarely separated. We separate them for a WebGPU solver, whose shading language lacks 64-bit
floats, in free dendritic growth of a pure substance at undercooling $\Delta=0.45$, against the phase-field and
numerical-solvability values of Karma and Rappel (1996) at three cubic anisotropies. At two operating points, a
float64 transliteration of the same update changes the tip selection constant $\sigma^*$ by at most 0.13%. Karma
and Rappel's anisotropy strength is grid-corrected; on our grid the same raw input is 3% weaker at equilibrium,
which lowers $\sigma^*$ by 5–6% at $\varepsilon_4=0.0171$. With anisotropy calibrated from equilibrium shapes and
$\Delta x/W_0=0.8$, $\sigma^*$ lies 0.6% ($\varepsilon_4=0.0123$) and about 4–5% (0.0171) below the phase-field
values and 4–9% above solvability; at $\varepsilon_4=0.0265$ ($\Delta x/W_0=0.6$) it is 5.8% below solvability and
16% below the phase-field value. Grid refinement at matched anisotropy lowers $\sigma^*$ by about 5%, and width
convergence is slow: zero-width extrapolations lie 7–18% higher. These effects match the 9–13% gap between the
references, so the data cannot say which the solver approaches: the anisotropy definition and discretization, not
arithmetic precision, set this benchmark's accuracy.
