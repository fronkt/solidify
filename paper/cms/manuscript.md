---
title: "Single precision is not the limiting error: convergence and error budget of three-dimensional dendrite tip selection with a WebGPU phase-field solver"
author:
  - Frank Cai
bibliography: refs.bib
link-citations: false
---

<!-- Canonical source. Result numbers come from paper/cms/data/ledger.json (paper/cms/scripts/ledger.py), which
     reads docs/validation/*.json. Method facts not in the ledger and their sources:
     4.7% / 2.5% (Eq. 4 effect at lambda 4): docs/validation/quant3d-continuation-2026-10-30.json vs lattice five-arm;
     0.01357 (7-point eps_eff): docs/QUANT-3D.md:205; 0.4% / 0.8% estimator bias: scripts/research/quant3d-width-ladder.md;
     7.9% / 15.3% stress test: scripts/research/quant3d-metrology-controls.md; 3.6% / 0.2% angular estimate:
     scripts/research/quant3d-width-ladder.md:283-292; 99 cases, factor 16, 1-3% cell-phase oscillation:
     scripts/research/quant3d-lattice-kinetic.md:119-156; 6e-7: scripts/research/quant3d-fp64-port.md:146-165;
     0.14% far face: farFieldDiagnostics in paper/cms/data/samples/e171cal-*.json and the first retained e171cal
     checkpoint; Wulff control 1e-5: scripts/fixtures/quant3d-wulff-analysis.mjs controls.
     Held-out <111> residuals, effective-d0 deficits and the 0.8% estimator bias: ledger heldOut111, d0Deficit,
     metrologyBias. Appendix A residuals and controls: scripts/research/quant3d-lattice-kinetic.md:119-156.
     Appendix B protocol: scripts/verify-quant3d-wulff.mjs (contract), scripts/research/quant3d-equilibrium-matrix-q3d.json.
     Flux branch at |grad phi|^2 < 1e-12 (W = W0, A = 0): scripts/research/quant3d-oblique-kinetic-angular.md.
     Tables 1 and 5 are copies of data/table1.md and data/table5.md (scripts/tables.py).
     Do not edit a number by hand: change the ledger or the text that cites it. -->

Purdue University, West Lafayette, IN 47907, USA

Corresponding author: Frank Cai, frankyc11223@gmail.com, ORCID 0009-0003-0041-1459

# Abstract

A phase-field solver's error against a quantitative benchmark combines arithmetic, anisotropy and
discretization effects that are rarely separated. Arithmetic matters for GPU codes, often run in single
precision, and for WebGPU, whose shading language lacks 64-bit floats. We separate these effects
for free dendritic growth of a pure substance at undercooling $\Delta=0.45$, against the phase-field and
numerical-solvability values of Karma and Rappel (1996) at three cubic anisotropies. At two operating points, a
float64 transliteration of the same discrete update changes the tip selection constant $\sigma^*$ by at most
0.13%, and the same source agrees to 0.03% across laptop and data-center GPUs. Karma and Rappel's anisotropy
strength is grid-corrected; on our grid the same raw input is 3% weaker at equilibrium, which lowers $\sigma^*$ by 5–6% at
$\varepsilon_4=0.0171$. With the anisotropy calibrated from equilibrium shapes and $\Delta x/W_0=0.8$, $\sigma^*$
lies 0.6% ($\varepsilon_4=0.0123$) and about 4–5% (0.0171) below the phase-field values and 4–9% above
solvability. At $\varepsilon_4=0.0265$, refined to $\Delta x/W_0=0.6$, it is 5.8% below solvability and 16%
below the phase-field value. Grid refinement at matched anisotropy lowers $\sigma^*$ by about 5%, and at fixed
$\Delta x/W_0$ width convergence is slow: the dimensionless tip velocity is linear in the coupling constant, and extrapolations of
$\sigma^*$ to vanishing width lie 7–18% above the finite-width value. These effects match the 9–13% gap between
the two references, so the data cannot say which the solver approaches. The anisotropy definition and
the discretization, not arithmetic precision, set this benchmark's accuracy.

**Keywords:** phase-field method; dendritic solidification; tip selection; GPU computing; WebGPU; single precision

# 1. Introduction

The free growth of a dendrite into an undercooled pure melt is the standard quantitative test of
solidification models. For an isothermal paraboloid of revolution, the Ivantsov solution fixes the product of
tip radius $\rho$ and velocity $V$ through the Péclet number $P=\rho V/2D$ at a given undercooling, and the remaining relation is set by capillarity and
its anisotropy: in solvability theory the selection constant $\sigma^*=2Dd_0/(\rho^2V)$ is a function of the
anisotropy strength [@Kessler1988AdvPhys; @BarbieriLanger1989PRA; @BenAmarBrener1993PRL].
Because $\sigma^*$ depends on a small anisotropy through a singular perturbation, it is sensitive to
everything that perturbs the interface at the scale of the tip, and a numerical method that reproduces it
in three dimensions has to resolve interface energy, interface kinetics and a long-range diffusion field at
the same time. A solver's deviation from such a benchmark therefore mixes arithmetic, anisotropy and
discretization errors, and this paper separates them for a single-precision GPU solver.

Early phase-field simulations reproduced dendritic shapes but not quantitative selection
[@Kobayashi1993PhysicaD; @Wheeler1993PhysicaD]. Phase-field models reached that standard in three dimensions
with the thin-interface formulation of Karma and Rappel [@KarmaRappel1996PRE; @KarmaRappel1998PRE] (the second
is KR98 below), which made the interface width a numerical parameter
rather than a physical one and allowed the kinetic coefficient to be set to zero. Their 1996 letter
[@KarmaRappel1996PRL] (KR96 below) reported 3D tip selection at undercooling $\Delta=0.45$ for six cubic
anisotropies and compared it with numerical solvability theory in the axisymmetric approximation. Later work
reached lower undercoolings with adaptive meshes in two dimensions [@Provatas1998PRL] and multiscale
methods in three [@PlappKarma2000JCP], resolved the non-axisymmetric tip morphology [@KarmaLeePlapp2000PRE],
used anisotropies from atomistic simulation [@Bragard2002IntSci] and added convection [@Jeong2001PRE]; see
[@Boettinger2002ARMR] for a review. KR96 Table I remains the 3D reference with phase-field and solvability
values at the same conditions.

Parallel computers [@GeorgeWarren2002JCP] and then graphics processors made large 3D phase-field dendrite
simulations routine [@Yamanaka2011JCG;
@Shimokawabe2011SC; @Takaki2014ISIJ; @Sakane2017JCG; @Boccardo2023CMS], and open frameworks, cross-code comparisons and
community benchmarks now support verification of phase-field codes [@DeWitt2020npj; @Permann2020SoftwareX;
@Hu2027CPC; @Tian2026CMS; @Jokisaari2017CMS; @Jokisaari2018CMS; @Wheeler2019JORS]. Several GPU dendrite codes
run in single precision [@Aoki2011PNST; @Shimokawabe2011SC; @Takaki2014ISIJ]. For lattice Boltzmann solvers,
32-bit arithmetic has been shown to be as accurate as 64-bit in almost all cases [@Lehmann2022PRE], but we
have not found a comparable test for a quantitative phase-field selection result, where the quantity of
interest is set by small capillary and kinetic terms.

WebGPU, a W3C application programming interface for GPU compute and graphics in web browsers
[@W3CWebGPU2026], adds a different setting. Its shading language, the WebGPU Shading Language (WGSL), defines 32-bit and optional 16-bit
floating-point types but no 64-bit type [@W3CWGSL2026], and the same source runs on integrated laptop GPUs and
data-center accelerators from different vendors. Browser solvers of partial differential equations include WebGL tools that run in single
precision on one- and two-dimensional problems [@Walker2023BMB], and WebGPU solvers have been published for
nearshore waves and cardiac electrophysiology [@Lynett2026JWPCOE; @Rosales2025CinC]. A browser solver that
meets a quantitative 3D solidification benchmark would let anyone rerun that benchmark from a web page, but
it has to do so in single precision.

Here we test a WebGPU implementation of the thin-interface model for a pure substance, part of the open
Solidify code [@SolidifyNanoHUB], against KR96 Table I at $\varepsilon_4=0.0123$, 0.0171 and 0.0265. We ask
whether single precision limits the result and, if not, what does. Most campaigns were fixed in a protocol
committed to version control before they ran, with written predictions where a run tested a hypothesis
(Section 2.7 lists the exceptions), and the tip fits of every checkpoint were recomputed by an independent
replay from the archived interface crossings. We find
that (i) at the two operating points tested, 32-bit arithmetic changes $\sigma^*$ by at most 0.13%; (ii) KR96's $\varepsilon_4$ is grid-corrected,
and a raw input of the same value is 3% weaker on our grid, which lowers $\sigma^*$ by 5–6% at $\varepsilon_4=0.0171$; (iii) with the
anisotropy matched, $\sigma^*$ lies within 5% of KR96's phase-field values at $\varepsilon_4=0.0123$ and 0.0171,
while at 0.0265 it falls below both references; and (iv) grid refinement at matched anisotropy (about −5%)
and slow, linear convergence in interface width leave the converged value uncertain by about as much as
KR96's two reference columns differ. We also found that a sampling cadence commensurate with the lattice can
hide the sub-cell oscillation of the tip radius, which affects one of our runs (Section 3.4).
Section 2 describes the model, discretization, metrology and protocol, Section 3 the results and Section 4
the error budget and its interpretation.

# 2. Model and numerical method

## 2.1. Thin-interface model

We solve the symmetric thin-interface model of KR98 [@KarmaRappel1998PRE] for a pure substance with equal
thermal diffusivities in solid and liquid. With the phase field $\phi\in[-1,1]$ (solid at $+1$) and the
dimensionless temperature $u=(T-T_m)/(L/c_p)$, with melting temperature $T_m$, latent heat $L$ and specific
heat $c_p$,

$$\tau(\hat{\mathbf n})\,\partial_t\phi=\nabla\cdot\left[W^2(\hat{\mathbf n})\nabla\phi\right]+\nabla\cdot\mathbf A
+\phi-\phi^3-\lambda\,(1-\phi^2)^2\,u, \tag{1}$$

$$\partial_t u=D\,\nabla^2u+\tfrac12\,\partial_t\phi, \tag{2}$$

where $\hat{\mathbf n}=\nabla\phi/|\nabla\phi|$ and
$\mathbf A=W(\hat{\mathbf n})\,|\nabla\phi|\,(\mathbf I-\hat{\mathbf n}\hat{\mathbf n}^{\mathsf T})\,\nabla_{\hat{\mathbf n}}W(\hat{\mathbf n})$
is the anisotropic flux, whose divergence is the anisotropic part of the variational derivative of the gradient
energy. Eq. (2) is Eq. (7) of KR96 as corrected in
[@KarmaRappel1997PRLErratum]. The interface width is $W(\hat{\mathbf n})=W_0\,a(\hat{\mathbf
n})$ with the cubic anisotropy

$$a(\hat{\mathbf n})=1+\varepsilon_4\left(4\textstyle\sum_i n_i^4-3\right), \tag{3}$$

so that $a=1+\varepsilon_4$ along $\langle100\rangle$ and $1-\varepsilon_4$ along $\langle110\rangle$. Lengths
are in units of $W_0$ and times in units of $\tau_0$. The capillary length and the diffusivity follow from
the thin-interface relations $d_0=a_1W_0/\lambda$ and $D=a_2\lambda W_0^2/\tau_0$, with $a_1=5\sqrt2/8\approx0.8839$
and $a_2=47/75\approx0.6267$, which make the interface kinetic coefficient vanish in the continuum limit when
$\tau(\hat{\mathbf n})=\tau_0a^2(\hat{\mathbf n})$ [@KarmaRappel1998PRE]. The code uses $D=0.6267\,\lambda$. The
melt starts at uniform $u=-\Delta$ with $\Delta=0.45$, and $\lambda$ (equivalently $W_0/d_0=\lambda/a_1$) is the
interface-width parameter varied in Section 3.2.

**Lattice-corrected relaxation time.** On a lattice the kinetic coefficient acquires a contribution of order
$(\Delta x/W_0)^2$. All runs reported here use a relaxation time that cancels the leading term for interfaces
normal to $\langle100\rangle$, $\langle110\rangle$ and $\langle111\rangle$,

$$\tau(\hat{\mathbf n})=\tau_0\,\frac{a_2\lambda}{D}\left[a^2(\hat{\mathbf n})-\frac{1321}{9870}
\left(\frac{\Delta x}{W_0}\right)^2\right], \tag{4}$$

where the prefactor $a_2\lambda/D=0.99995$ only absorbs the rounding of $a_2$. The coefficient $1321/9870$
follows from a modified-equation expansion of the stencil of Section 2.2 for a steadily moving planar front
to first order in velocity; it combines the change of the static profile ($1/20$) with the first-order
thermal and phase-profile corrections ($331/3948$); Appendix A gives the derivation. The expansion was checked against independently computed
one-dimensional travelling fronts: 99 cases with normals along $\langle100\rangle$, $\langle110\rangle$ and the
held-out $\langle111\rangle$, $\Delta x/W_0=0.1$–0.4 and four front speeds. The residual is the apparent kinetic
coefficient $\beta_s=-u_s/V$, with $u_s$ the far-field temperature on the solid side of a front moving at speed
$V$, extrapolated to $V=0$ by a quadratic fit over the three lowest speeds. For every normal it falls by a factor
of about 4 per halving of $\Delta x$ with $\tau=\tau_0a^2$ and by 15.8–16.7 with Eq. (4): the $O(\Delta x^2)$
kinetic error is cancelled and an $O(\Delta x^4)$ remainder is left (Table A.1). Eq. (4) is isotropic, whereas the full
$O(\Delta x^2)$ kinetic error also has an angular part proportional to
$\varepsilon_4[\sum_in_i^6-(\sum_in_i^4)^2]$. That part vanishes for all three tested normals and reaches about
3.6% of the principal coefficient at oblique normals, roughly 0.2% in tip velocity when scaled by the measured
effect of Eq. (4). Two further limits are known. At the production spacing $\Delta x/W_0=0.8$ the planar-front
analysis does not support a zero kinetic coefficient, because the front speed oscillates with the sub-cell
position of the interface (by 1–3% at front speeds 0.02–0.0025 $W_0/\tau_0$, below those of our tips). A frozen
GPU test of planar $\langle100\rangle$ fronts at $\Delta x/W_0=0.8$ (three speeds and two perturbed starts) did
not pass its validity criteria, because its temperature-perturbation arm failed a temperature check, so it
provides no validation at the production spacing. At $\lambda=4$, Eq. (4) raised the tip velocity by 4.7% and
$\sigma^*$ by 2.5% relative to $\tau=\tau_0a^2$.

## 2.2. Discretization and WebGPU implementation

Both the scalar Laplacian in Eq. (2) and the isotropic part of Eq. (1) use the 19-point stencil

$$L_{19}f_i=\frac{1}{6\Delta x^2}\left[2\sum_\text{6 faces}f+\sum_\text{12 edges}f-24f_i\right]
=\nabla^2f+\frac{\Delta x^2}{12}\nabla^4f+O(\Delta x^4), \tag{5}$$

whose leading truncation error is isotropic [@PatraKarttunen2006NMPDE; @Bragard2002IntSci]. The
gradient-energy term is evaluated as
$wL_{19}\phi+D_cw\cdot D_c\phi+D_c\cdot\mathbf A$, with $w=W^2$, $\mathbf A$ the anisotropic flux of Eq. (1) and
$D_c$ central differences; this is a consistent second-order approximation of Eq. (1), not a discretely
variational one. Where $|\nabla\phi|^2<10^{-12}$ the normal is undefined, and the flux pass uses $W=W_0$ and
$\mathbf A=0$. After each update the stored phase variable $(1+\phi)/2$ is clipped to $[0,1]$. Both fields
advance by forward Euler with

$$\Delta t=\min\left[\frac{\Delta x^2}{12D},\;0.02\,(1-3\varepsilon_4)^2\,\min\left(1,(\Delta x/0.8)^2\right)\right], \tag{6}$$

which gives $\Delta t=0.0180$ for $\varepsilon_4=0.0171$, $\Delta x/W_0=0.8$, $\lambda=2.8$. The first term is
4.5 times below the forward-Euler limit $3\Delta x^2/8D$ of the 19-point Laplacian; the second is an empirical
stability limit on the phase update and sets $\Delta t$ in every run except $\lambda=5.0$. Halving $\Delta t$ is
one of the controls of Section 3.2. In the calibrated runs $\Delta t$ is evaluated
at the target anisotropy $\varepsilon_\mathrm{KR}$ of Section 2.5, not at the calibrated input.

Each step is three WGSL compute passes (workgroup $4\times4\times4$): the first stores $W^2$ and $\mathbf A$ in
a four-component flux texture, the second advances $\phi$ and stores $\phi^{n+1}$ and $\phi^{n+1}-\phi^n$,
and the third advances $u$ with that increment as the latent source and swaps the state buffers. Every
field and every operation is 32-bit floating point; the time and the tip metrology on the host are 64-bit.
Including grain bookkeeping used by the application, the solver stores 61 bytes per voxel. To keep each
texture below the 4 GiB single-allocation limit of the NVIDIA Vulkan driver, the cloud runs from the
$\lambda=2.8$ controls onward used a driver that splits the flux texture into two two-component textures (only
the two largest grids need it); before each of those campaigns the harness compared the field bytes of this
driver with the application's own solver at steps 1, 17 and 64 of a $32^3$ test and required all nine
comparisons to be identical. All runs used Chrome's WebGPU implementation: on NVIDIA L40S cloud machines
(Linux, Vulkan backend, virtual display), on an NVIDIA RTX 5090, and on the Intel Arc 140V integrated GPU of
a Windows laptop.

## 2.3. Geometry and boundary conditions

The crystal grows from a spherical seed, $\phi=-\tanh[(r-R_0)/\sqrt2W_0]$, centred on a corner of the box with
its cubic axes along the box edges. All six faces are zero-flux mirror planes (even reflection of $\phi$, $u$
and $w$; odd reflection of the normal component of $\mathbf A$), so the box holds one octant of a crystal
with three mirror planes and the $\langle001\rangle$ tip grows along the $x=y=0$ edge. The box is thermally
insulated. The base box is $270\times270\times612$ cells at $\lambda=4$, $\Delta x/W_0=0.8$, and $R_0=8W_0$.
Other runs scale the seed radius with $(4/\lambda)\,s$, the number of cells with $(4/\lambda)\,s\,(0.8/\Delta x)$,
and the physical run time with
$(4/\lambda)^3s^2$, where $s=(Vd_0/D)_{0.0171}/(Vd_0/D)_{\varepsilon_4}$ from KR96's solvability values, so
that every run has the same size in diffusion lengths based on KR96's solvability velocities; $s=1$, 0.700 and 1.369 for $\varepsilon_4=0.0171$,
0.0265 and 0.0123. The $\lambda=2.8$ base arm is $386\times386\times875$ cells.

The other two $\langle100\rangle$ arms of the octant grow along the $x$ and $y$ edges and reach the side faces
before the measurement window (the side faces are 309 $W_0$ from the axis in the $\lambda=2.8$ base arm,
where the tip ends at 406 $W_0$). Their effect on the measured tip is bounded by the domain control, which
enlarges the box by 11% in every direction and changes the tip quantities by less than 0.0001% (Section 3.2).
Temperature read-backs on the three far faces within two tip radii of the tip height, recorded at the first
retained and the terminal checkpoint of the calibrated $\varepsilon_4=0.0171$ run, deviate from the initial
value by at most 0.14% of $\Delta$.

## 2.4. Tip metrology and acceptance

Each run writes 61 checkpoints at fixed physical times, anchored at the end of the run. The run length and
cadence were derived once from KR96's phase-field velocity at $\varepsilon_4=0.0171$, frozen as constants
before any of the runs reported here, and do not depend on their outcome. At each checkpoint the harness
reads back a $40\times40$-column patch next to the dendrite axis and locates the $\phi=0$ crossing in every
column with a quintic interpolant in $\tanh^{-1}\phi$, which is exact for the equilibrium profile. A surface
$z=c_0+b_xx^2+b_yy^2+c_{40}x^4+c_{22}x^2y^2+c_{04}y^4$ (even terms only, by symmetry) is fitted in windows of
0.25–0.5 tip radii, and $b_x$, $b_y$ are extrapolated to zero window size in (window)$^4$. The tip radius is the
reciprocal mean curvature at the apex, $\rho=-1/(b_x+b_y)$. Synthetic surfaces with known radii, sampled like
the simulation, put the bias of this estimator near the measured apex profile at 0.4% in $\rho$ and 0.8% in
$\sigma^*$; this bias is systematic and is not part of the uncertainty $u_\sigma$ defined below. KR96 do not state how $\rho$ was measured. In a later study the same group computed it from a
$\{100\}$ cross-section of the tip with the interpolation scheme of KR98 [@KarmaLeePlapp2000PRE], which differs from
the surface fit used here, so the two estimators need not agree exactly.

The last ten checkpoints $k=1,\dots,10$ form three windows of four, $k=1$–4, 4–7 and 7–10. In window $w$ the
velocity $V_w$ is the least-squares slope of the tip height against time and $\rho_w$ is the mean radius; $V$ and
$\rho$ are the means over the three windows, and $P=\rho V/2D$, $\sigma^*=2Dd_0/(\rho^2V)$. Each checkpoint
carries a radius error, the largest of the spread of the window radii about the extrapolated value, twice the
propagated standard error of the extrapolation, and the change of $\rho$ when the crossings are located with a
cubic instead of the quintic interpolant, and a tip-height error defined in the same way. Let $e_\rho$ be the
largest radius error of the ten checkpoints and $e_V$ the largest velocity error of the three windows (twice the
regression standard error, or twice the largest tip-height error divided by the window duration if that is
larger), both relative to $\rho$ and $V$. The measurement uncertainties are then $u_P=(1+e_\rho)(1+e_V)-1$ and
$u_\sigma=[(1-e_\rho)^2(1-e_V)]^{-1}-1$. The drifts $d_P$ and $d_\sigma$ follow from the same expressions with
relative variations $v_\rho$ and $v_V$ in place of $e_\rho$ and $e_V$; each variation is the larger of the
least-squares trend over the ten-checkpoint span and the range, taken over the ten radii for $\rho$ and over the
three window velocities for $V$.

A run is valid when it is stationary (the windows agree within their errors,
show no significant radius trend, and $v_\rho,v_V\le2.5\%$), resolved ($u_P,u_\sigma<10\%$), its tip is at least
8 diffusion lengths $D/V$ from the far and side faces, and the tip has travelled at least 6 diffusion lengths.
The acceptance criterion against a reference value $X_\mathrm{ref}$ is

$$B_X=\left(1+|X/X_\mathrm{ref}-1|\right)(1+u_X)(1+d_X)-1\le10\%,\qquad X\in\{P,\sigma^*\}. \tag{7}$$

$B_X$ is an operational comparison rule, not a confidence interval, and $u_X$ is an estimate, not a certified
bound: in a synthetic stress test with a smooth non-polynomial apex the estimator reported 7.9% uncertainty for a
15.3% error. As an example, the calibrated $\varepsilon_\mathrm{KR}=0.0123$ run (Section 3.4) has $u_\sigma=3.50\%$
and $d_\sigma=2.94\%$, and its $\sigma^*$ is 0.59% below KR96's phase-field value, so
$B_\sigma=1.0059\times1.0350\times1.0294-1=7.2\%$. An independent NumPy reimplementation of the surface
fit and window kinematics recomputes $\rho$, $V$, $P$ and $\sigma^*$ from the crossing heights stored in every
checkpoint and agrees with the GPU harness to $2\times10^{-14}$ or better. It re-fits the stored crossings; it
does not re-measure them from the fields, which are not stored.

## 2.5. Effective anisotropy

KR96 define the grid-corrected anisotropy as the value of $\varepsilon_4$ in $\gamma(\hat{\mathbf n})$ whose
equilibrium (Wulff) shape matches the equilibrium shape of their phase-field model on their grid, and we read the
$\varepsilon_4$ of their Table I as this value (Section 4.3). We measure the same quantity for our
discretization. A spherical crystal of radius $R$ relaxes at uniform imposed temperature, which a feedback
loop adjusts only to hold its volume fixed, until the shape is stationary (Appendix B gives the protocol). The support distances $h_{100}$
and $h_{110}$ along $\langle100\rangle$ and $\langle110\rangle$ are obtained from local surface fits to the
$\phi=0$ crossings, and

$$\varepsilon_\mathrm{eff}=\frac{h_{100}-h_{110}}{h_{100}+h_{110}}, \tag{8}$$

which is exact for a Wulff shape of the anisotropy (3); an analytic Wulff control is recovered to
$10^{-5}$. The $\langle111\rangle$ support, which Eq. (8) does not use, tests whether one cubic harmonic describes
the discrete shape. In all 21 measurements it lies below the single-harmonic value
$\bar h(1-5\varepsilon_\mathrm{eff}/3)$, with $\bar h=(h_{100}+h_{110})/2$, by at most $8\times10^{-4}\bar h$:
1.7–2.4% of its anisotropic part $5\varepsilon_\mathrm{eff}/3$ at $\Delta x/W_0=0.8$ and 0.8–0.9% at 0.6. The
measurements use $\lambda=4$ and three
geometries ($\Delta x/W_0=0.8$ with $R=20W_0$ and $30W_0$, and $\Delta x/W_0=0.6$ with $R=20W_0$). Because
$\varepsilon_\mathrm{eff}/\varepsilon_4$ is nearly constant at fixed grid (Section 3.3), we set the input for a
target $\varepsilon_\mathrm{KR}$ in one step, $\varepsilon_4=\varepsilon_\mathrm{KR}^2/\varepsilon_\mathrm{eff}
(\varepsilon_\mathrm{KR})$, on the grid of the run, and re-measure the result. In units of $W_0$ the equilibrium
shape does not depend on $\lambda$, which only rescales the temperature that holds it, so the calibration at
$\lambda=4$ applies at $\lambda=2.8$. Calibrated runs are labelled below by their target $\varepsilon_\mathrm{KR}$.

## 2.6. Double-precision cross-check

WGSL has no 64-bit type, so the precision test uses an independent transliteration of the three passes, the
initial condition and the read-back into Python, run either as NumPy array code or as fused CUDA kernels
compiled with fused multiply-add disabled and IEEE division and square root, in float32 or float64. Every
input (uniforms, literal constants and the initial state) is first rounded to float32, so a float64 run
solves exactly the discrete problem of the GPU run and differs only in arithmetic. In float32 the port
reproduces fields captured from the WGSL solver on small test volumes to $6\times10^{-7}$ in $(1+\phi)/2$ over
16,384 steps, and its checkpoints are measured by the same replay as the WebGPU runs.

## 2.7. Protocol

The A0, W (Arc 140V), R and C campaigns of Table 1 were each described in a protocol committed to version
control before they ran, fixing the arms, grids, schedules, gates, reference values and acceptance rule;
where a run tested a hypothesis, the protocol also recorded a numerical prediction. The cloud runs that
extended the width ladder to $\lambda=3.2$ and 2.8 and the four $\lambda=2.8$ controls (the B campaign) ran
from a draft plan without a committed protocol; the plan placed the controls at $\lambda=2.4$, and
$\lambda=2.8$ was chosen after the narrow ladder had run. Those runs used the frozen solver, schedule,
metrology and acceptance rule of the registered campaigns, and their results and replays are archived like
the others. Raw checkpoint archives are kept with SHA-256 hashes.

Each registered run was fixed in advance, but the sequence of campaigns was chosen adaptively. The 19-point
stencil had been chosen from
equilibrium-shape measurements, not from a needle, and the lattice correction (4) was derived analytically and
committed before any needle run used it; the solver source has not changed since. The calibrated-anisotropy runs
of Section 3.4 were the first at KR96's definition of $\varepsilon_4$. One registered raw-anisotropy run at
$\varepsilon_4=0.0123$ ended before its first checkpoint and was replaced by its calibrated version.

**Table 1.** Runs reported in this paper. A0: controls at $\lambda=4$ (Section 2.7); W: width ladder; B: base and controls at $\lambda=2.8$; R: raw-anisotropy rows at $\varepsilon_4=0.0265$; C: calibrated-anisotropy rows. $\varepsilon_\mathrm{eff}$ is the equilibrium-measured anisotropy of the input on the run's grid ($R=20W_0$). All runs use $\Delta=0.45$ and the relaxation time (4); wall times include checkpoint read-back and were not recorded (–) for the RTX 5090 runs.

| run | GPU | input $\varepsilon_4$ | $\varepsilon_\mathrm{eff}$ | $\lambda$ | $\Delta x/W_0$ | grid | $\Delta t/\tau_0$ | steps | wall (min) |
|------------|---------|----------:|---------:|-----:|------:|---------------|---------:|---------:|------:|
| A0 base | RTX 5090 | 0.0171 | 0.01660 | 4.00 | 0.8 | 270×270×612 | 0.01800 | 108,282 | – |
| A0 domain | RTX 5090 | 0.0171 | 0.01660 | 4.00 | 0.8 | 300×300×680 | 0.01800 | 108,282 | – |
| A0 grid | RTX 5090 | 0.0171 | 0.01681 | 4.00 | 0.6 | 360×360×816 | 0.01013 | 192,501 | – |
| A0 $\Delta t/2$ | RTX 5090 | 0.0171 | 0.01660 | 4.00 | 0.8 | 270×270×612 | 0.00900 | 216,564 | – |
| A0 width | RTX 5090 | 0.0171 | 0.01660 | 3.60 | 0.8 | 300×300×680 | 0.01800 | 148,535 | – |
| W 5.0 | Arc 140V | 0.0171 | 0.01660 | 5.00 | 0.8 | 216×216×490 | 0.01702 | 58,634 | 24 |
| W 4.4 | Arc 140V | 0.0171 | 0.01660 | 4.40 | 0.8 | 246×246×557 | 0.01800 | 81,354 | 50 |
| W 4.0 | Arc 140V | 0.0171 | 0.01660 | 4.00 | 0.8 | 270×270×612 | 0.01800 | 108,282 | 99 |
| W 4.0 | L40S | 0.0171 | 0.01660 | 4.00 | 0.8 | 270×270×612 | 0.01800 | 108,282 | 10 |
| W 3.2 | L40S | 0.0171 | 0.01660 | 3.20 | 0.8 | 338×338×765 | 0.01800 | 211,488 | 44 |
| B base | L40S | 0.0171 | 0.01660 | 2.80 | 0.8 | 386×386×875 | 0.01800 | 315,690 | 95 |
| B domain | L40S | 0.0171 | 0.01660 | 2.80 | 0.8 | 429×429×972 | 0.01800 | 315,690 | 142 |
| B width | L40S | 0.0171 | 0.01660 | 2.52 | 0.8 | 429×429×972 | 0.01800 | 433,045 | 195 |
| B $\Delta t/2$ | L40S | 0.0171 | 0.01660 | 2.80 | 0.8 | 386×386×875 | 0.00900 | 631,380 | 154 |
| B grid | L40S | 0.0171 | 0.01681 | 2.80 | 0.6 | 515×515×1166 | 0.01013 | 561,226 | 471 |
| R 0.0265 base | L40S | 0.0265 | 0.02561 | 2.80 | 0.8 | 271×271×613 | 0.01695 | 164,491 | 15 |
| R 0.0265 width | L40S | 0.0265 | 0.02561 | 2.52 | 0.8 | 301×301×681 | 0.01695 | 225,639 | 28 |
| R 0.0265 grid | L40S | 0.0265 | 0.02605 | 2.80 | 0.6 | 361×361×817 | 0.00953 | 292,429 | 59 |
| C 0.0123 | L40S | 0.012755 | 0.01231 | 2.80 | 0.8 | 529×529×1198 | 0.01855 | 574,322 | 530 |
| C 0.0171 | L40S | 0.017613 | 0.01710 | 2.80 | 0.8 | 386×386×875 | 0.01800 | 315,690 | 79 |
| C 0.0265 | L40S | 0.027416 | 0.02649 | 2.80 | 0.8 | 271×271×613 | 0.01695 | 164,491 | 15 |
| C 0.0265 grid | L40S | 0.026956 | 0.02650 | 2.80 | 0.6 | 361×361×817 | 0.00953 | 292,429 | 59 |


# 3. Results

All quantities below are terminal values from the fixed physical schedule of each run, measured by the GPU
harness and recomputed from the stored interface crossings by the independent replay of Section 2.4. Table 1
lists the runs. The tip Péclet number is $P=\rho V/2D$ and the selection constant is
$\sigma^*=2Dd_0/(\rho^2V)$, so that $Vd_0/D=2P^2\sigma^*$ and $\rho/d_0=1/(P\sigma^*)$. All use the nominal
$d_0=a_1W_0/\lambda$; the equilibrium shapes give an effective capillary length 1.2–1.3% smaller at
$\Delta x/W_0=0.8$ (0.7–0.8% at 0.6), which would lower $\sigma^*$ by the same fraction (Appendix B). "Error" means the
relative difference from a KR96 Table I entry, and "budget" means $B_X$ of Eq. (7); a run is accepted against a
reference when the budget is at most 10% in both $P$ and $\sigma^*$.

Every run grows a steady needle crystal. The tip is blunter than a paraboloid of revolution with the measured
apex radius: along $\langle100\rangle$ at $\varepsilon_\mathrm{KR}=0.0171$ the depth below the tip is 3%, 8% and
17% smaller than the paraboloid's at 0.3, 0.5 and 1 tip radius from the axis, and the cross-section is fourfold,
extending further along $\langle100\rangle$ than along $\langle110\rangle$ (Fig. 1), as KR96 describe for their
tips. After an overshoot, $\sigma^*$ stays within 3% of its terminal value from about five diffusion times
$D/V^2$ onward and $P$ from about four (Fig. 2); the late-time fluctuations are largest at
$\varepsilon_\mathrm{KR}=0.0123$, where $\sigma^*$ wanders by up to 2% until the end. Each calibrated run lasts
about 15 diffusion times, and its stationarity windows cover the last 2.2–2.4.

![**Fig. 1.** Tip shape at the end of two calibrated runs ($\lambda=2.8$). (a) Depth below the tip,
$(z_\mathrm{tip}-z)/\rho$, over the quarter cross-section next to the dendrite axis for
$\varepsilon_\mathrm{KR}=0.0171$ ($\Delta x/W_0=0.8$; solid blue), compared with a paraboloid of revolution of the
same tip radius (dashed gray). (b) Profiles along [100] (solid lines, filled markers) and [110] (dashed lines, open
markers) for $\varepsilon_\mathrm{KR}=0.0171$ ($\Delta x/W_0=0.8$, circles) and 0.0265 ($\Delta x/W_0=0.6$,
squares), with the paraboloid (dotted). Heights are the interpolated interface crossings stored in
the archived terminal checkpoints, and $\rho$ is the local tip radius measured from the same
state.](figures/fig1_tip_shape.png){#fig:tip}

![**Fig. 2.** Approach to the steady state in three of the calibrated runs: (a) $\sigma^*$ and (b) $P$, each divided by its
terminal value, against time in units of the terminal diffusion time $D/V^2$. The gray band is
$\pm1\%$.](figures/fig2_transient.png){#fig:transient}

## 3.1. Arithmetic precision and portability

Table 2 compares three implementations of the same discrete update at two operating points: the WGSL
solver run through WebGPU, and an independent array transliteration of it run in float32 and in float64
(Section 2.6). All three integrate the same number of steps on the same grid from the same float32-rounded
inputs, so the float64–float32 difference isolates arithmetic precision.

**Table 2.** Terminal state of the $\lambda=4$ anchor (270×270×612, 108,282 steps) and the $\lambda=2.8$ base
arm (386×386×875, 315,690 steps) at raw $\varepsilon_4=0.0171$, $\Delta x/W_0=0.8$.

| arm | quantity | WebGPU (fp32) | port fp32 | port fp64 | fp64 vs fp32 |
|---|---|---:|---:|---:|---:|
| $\lambda=4$ | $\sigma^*$ | 0.052696 | 0.052713 | 0.052687 | −0.050% |
| | $P$ | 0.33029 | 0.33020 | 0.33031 | +0.034% |
| | $Vd_0/D$ | 0.011498 | 0.011495 | 0.011497 | +0.018% |
| $\lambda=2.8$ | $\sigma^*$ | 0.056977 | 0.056949 | 0.057023 | +0.130% |
| | $P$ | 0.32317 | 0.32318 | 0.32304 | −0.044% |
| | $Vd_0/D$ | 0.011901 | 0.011896 | 0.011901 | +0.042% |

Double precision moves $\sigma^*$ by 0.13% at $\lambda=2.8$ and every quantity by at most 0.05% at
$\lambda=4$. The float32 port and the WebGPU run differ by up to 0.05%, as much as the precision effect at
$\lambda=4$, so differences at that level cannot be attributed to arithmetic alone. The precision effect is
36 times smaller than the $\sigma^*$ measurement uncertainty of the same run (4.7%) and 77 times smaller than
the 10% acceptance budget. It does not simply accumulate: over the $\lambda=2.8$ run the float64–float32
difference in tip velocity peaks at 0.09% and ends at 0.03%. Individual checkpoints differ by more (up to
1.9% in $\sigma^*$), because a small shift of the tip relative to the lattice changes the sub-cell phase at
which the radius is sampled (Section 3.4); the window averages remove most of it.

The same WGSL source also gives the same answer on different hardware. The $\lambda=4$ anchor run on an
Intel Arc 140V integrated laptop GPU and on an NVIDIA L40S agrees to 0.024% in $V$ and 0.033% in
$\sigma^*$; on an NVIDIA RTX 5090 and the L40S it agrees to $8\times10^{-7}$ relative in every quantity.

## 3.2. Numerical controls and the interface-width ladder

At raw $\varepsilon_4=0.0171$ and $\lambda=2.8$ each control changes one parameter from the base arm
(Table 3). Enlarging the box by 11% in every direction changes nothing measurable (less than 0.0001%), halving
the time step changes $\sigma^*$ by 0.025%, a 10% narrower interface ($\lambda=2.52$) raises it by 1.7%, and
refining the grid to $\Delta x/W_0=0.6$ lowers it by 3.2%. All four pairwise changes are below
10%. The grid control keeps the input anisotropy fixed, and the finer grid raises the
effective anisotropy by 1.2% (Section 3.3); correcting for that with KR96's solvability slope gives a grid
effect of about −5.4% at matched effective anisotropy, the same as the −5.3% measured directly between the two
calibrated runs at $\varepsilon_\mathrm{KR}=0.0265$. The same four controls at $\lambda=4$ also changed $\sigma^*$ by less
than 10% (largest change 3.5%), yet
the $\lambda=4$ base arm sits 16% below KR96's phase-field $\sigma^*$ and 9% below the solvability value.
Small pairwise changes therefore do not show that a run has reached its converged limit, which is why the
interface width was varied over a wider range.

**Table 3.** Relative change from the base arm, raw $\varepsilon_4=0.0171$.

| control | $\lambda=4$: $P$ | $\lambda=4$: $\sigma^*$ | $\lambda=2.8$: $P$ | $\lambda=2.8$: $\sigma^*$ | $\lambda=2.8$: $Vd_0/D$ |
|--------------------------|----------:|----------:|----------:|----------:|----------:|
| domain enlarged | <0.001% | <0.001% | <0.0001% | <0.0001% | <0.0001% |
| time step halved | −0.04% | +0.08% | +0.03% | −0.02% | +0.04% |
| narrower interface ($\lambda\times0.9$) | −1.1% | +3.5% | −0.4% | +1.7% | +0.9% |
| finer grid ($\Delta x/W_0=0.6$) | +1.2% | −3.0% | +1.4% | −3.2% | −0.4% |

Figure 3 shows the seven-point width ladder, $\lambda=5.0$ to 2.52 at $\Delta x/W_0=0.8$, which halves
$W_0/d_0$ and raises the tip resolution from 13 to 24 cells per tip radius. Over this range $\sigma^*$
rises by 19%, from 0.0487 to 0.0579, $P$ falls from 0.338 to 0.322 and $Vd_0/D$ rises from 0.01113 to
0.01200. Every quantity changes monotonically and smoothly; the scatter about a low-order fit is 0.06–0.4%,
an order of magnitude below the per-run measurement uncertainty, so that uncertainty is not random scatter
between runs. $Vd_0/D$ is linear in $\lambda$ (relative rms 0.06%) and is fitted three times worse by a function
of $\lambda^2$ (0.20%); for $\sigma^*$ and $P$ the two forms fit about equally well. The extrapolated $W_0\to0$
value of $\sigma^*$ depends on which form is assumed: 0.0609 for a $\lambda^2$ dependence, 0.0641 for a full
quadratic and 0.0675 for a linear one, that is 6.9%, 12.3% and 18.3% above the fitted value at $\lambda=2.8$,
the coupling of all calibrated runs. The extrapolation covers as wide a range of $\lambda$ as the data do,
and it is taken at fixed $\Delta x/W_0=0.8$, so it estimates the limit of the lattice model at that spacing,
not the continuum sharp-interface limit. Section 4.2 discusses why the dependence is linear.

![**Fig. 3.** Interface-width ladder at raw $\varepsilon_4=0.0171$, $\Delta x/W_0=0.8$: (a) $\sigma^*$, (b) $P$ and (c) $Vd_0/D$
against $\lambda$, with least-squares fits linear in $\lambda$ (solid) and in $\lambda^2$ (dashed), drawn lighter
where they extrapolate to $\lambda=0$. The diamond is the calibrated run at $\lambda=2.8$
($\varepsilon_\mathrm{KR}=0.0171$) as recorded, with aliased sampling (Section 3.4). Horizontal lines: KR96 phase-field (dash-dot)
and solvability (dotted) values at $\varepsilon_4=0.0171$. The $\lambda=5.0$ and 4.4 runs used an Intel Arc
140V, $\lambda=3.6$ an RTX 5090 and the others an L40S.](figures/fig3_width_ladder.png){#fig:ladder}

## 3.3. Effective anisotropy

KR96's grid-corrected anisotropy is the value that, in the surface energy $\gamma(\mathbf{n})$, reproduces
the equilibrium shape of their phase-field model on their grid (Section 2.5). An
input (raw) $\varepsilon_4$ is not that quantity, because the lattice adds anisotropy of its own
[@Mullis2006CMS]. Figure 4 and
Table 4 give the effective anisotropy $\varepsilon_\mathrm{eff}$ that our discretization produces, measured
from equilibrium shapes as described in Section 2.5. For $R=20W_0$ the effective strength is 2.9–3.6% below
the input value at $\Delta x/W_0=0.8$ and 1.7–1.8% below at 0.6; a larger shape ($R=30W_0$ instead of $20W_0$)
changes $\varepsilon_\mathrm{eff}$ by at most 0.4%. With the 7-point Laplacian the same input of 0.0171 had given
$\varepsilon_\mathrm{eff}=0.01357$, 21% low, which is why the quantitative solver uses the 19-point stencil.
Bragard et al. [@Bragard2002IntSci] used an isotropic 18-neighbour Laplacian to make the lattice corrections
to the anisotropy vanish at order $\Delta x^2$; here the remaining deficit falls by a factor of 1.7–2.0 from
$\Delta x/W_0=0.8$ to 0.6, close to the factor 1.78 expected for an $O(\Delta x^2)$ error, so a second-order
lattice correction remains, most likely from the central-difference anisotropic terms of Section 2.2.
Finite-difference approximations of the leading phase-field terms that are isotropic at $O(\Delta x^2)$ have been
derived for alloy solidification, where lattice anisotropy was shown to change the dendrite operating state
[@Ji2022JCP]; applying them to the anisotropic terms here is a natural next step. Grid
shifts of this kind are common: Plapp and Karma report an input anisotropy of 0.0284 acting as 0.025 at
$\Delta x/W_0=0.8$ [@PlappKarma2000JCP]. The ratio $\varepsilon_\mathrm{eff}/\varepsilon_4$ is nearly
independent of $\varepsilon_4$ at fixed grid, so one proportional step, raw $=\varepsilon_\mathrm{KR}^2/
\varepsilon_\mathrm{eff}(\varepsilon_\mathrm{KR})$, sets the input that reproduces a target strength. The calibrated
inputs measured $\varepsilon_\mathrm{eff}=0.0123136$, 0.0171027 and 0.0264916 at $\Delta x/W_0=0.8$, and
0.0264996 at 0.6 (targets 0.0123, 0.0171 and 0.0265; largest miss 0.11%).

![**Fig. 4.** Effective anisotropy measured from equilibrium shapes, as a fraction of the input value, for two
grid spacings and two shape radii ($\lambda=4$). Error bars: uncertainty of $\varepsilon_\mathrm{eff}$ from the
support fits (Section 2.5), smaller than the markers at $\Delta x/W_0=0.6$.](figures/fig4_effective_anisotropy.png){#fig:eff}

**Table 4.** Effective anisotropy $\varepsilon_\mathrm{eff}$ from equilibrium shapes ($\lambda=4$); $\Delta x$ and
$R$ in units of $W_0$. Parentheses: $\varepsilon_\mathrm{eff}/\varepsilon_4$. The last four rows are the
calibrated inputs.

| input $\varepsilon_4$ | $\Delta x=0.8$, $R=20$ | $\Delta x=0.6$, $R=20$ | $\Delta x=0.8$, $R=30$ |
|:---------|---:|---:|---:|
| 0.0123 | 0.011861 (0.964) | 0.012078 (0.982) | 0.011826 (0.961) |
| 0.0171 | 0.016602 (0.971) | 0.016805 (0.983) | 0.016578 (0.969) |
| 0.0265 | 0.025615 (0.967) | 0.026052 (0.983) | 0.025697 (0.970) |
| 0.012755 (cal.) | 0.012314 | 0.012527 | 0.012266 |
| 0.017613 (cal.) | 0.017103 | 0.017311 | 0.017093 |
| 0.027416 (cal.) | 0.026492 | 0.026951 | 0.026579 |
| 0.026956 (cal., $\Delta x=0.6$) | 0.026051 | 0.026500 | 0.026135 |

The definition matters as much as the largest numerical control. At $\varepsilon_\mathrm{KR}=0.0171$, $\lambda=2.8$,
replacing the raw input (effective 0.016602) by the calibrated one (effective 0.017103, +3.0%) raises the
measured $\sigma^*$ by 6.4%, lowers $P$ by 1.8% and raises $Vd_0/D$ by 2.6%; after the sampling correction of
Section 3.4 the rise in $\sigma^*$ is about 5.4%. Before that run the protocol recorded a prediction from KR96's
solvability slopes around 0.0171, $\mathrm{d}\,\ln\sigma^*/\mathrm{d}\,\ln\varepsilon_4=1.881$ and $\mathrm{d}\,\ln P/\mathrm{d}\,\ln\varepsilon_4=-0.499$,
and the measured $\sigma^*$ exceeds the predicted value by 0.67% (and lies 0.3% below it after the sampling
correction). The definition effect
is therefore the expected response to a 3% change in anisotropy strength. The predictions recorded before the
two calibrated $\varepsilon_\mathrm{KR}=0.0265$ runs used the solvability secant between 0.0171 and 0.0265
(slopes 2.052 and −0.619); the measured $\sigma^*$ exceeds them by 1.2% ($\Delta x/W_0=0.8$) and 0.23% (0.6).

## 3.4. Comparison with KR96 at three anisotropies

Table 5 and Fig. 5 compare the calibrated runs with KR96 Table I. All runs pass the validity gates of
Section 2.4: they are stationary and resolved, the box faces are at least 10.9 diffusion lengths ($D/V$)
ahead of and beside the tip, and the tip has travelled at least 15 diffusion lengths.

**Table 5.** Calibrated runs ($\lambda=2.8$) against KR96 Table I ($\Delta=0.45$). $\Delta x$ in units of $W_0$;
$\rho$ in grid cells. For each run the first row compares with KR96's phase-field values (PF) and the second with
its solvability values (solv.); $e$ is the relative difference from the reference and $B$ the budget of Eq. (7).
Bold budgets: accepted against that reference (both $\le10\%$). The $\varepsilon_\mathrm{KR}=0.0171$ run as
recorded (aliased) passes the phase-field budget only because aliased sampling under-measures its drift
(Section 3.4); the estimate below it (est.) corrects the radius for the sampled sub-cell phase and uses the drift of
the raw-anisotropy twin run, and supersedes that classification. It is an estimate, not a measurement.

| $\varepsilon_\mathrm{KR}$ | $\Delta x$ | $\rho$ (cells) | $P$ | $\sigma^*$ | KR96 | $P_\mathrm{ref}$ | $\sigma^*_\mathrm{ref}$ | $e_P$ | $e_\sigma$ | $B_P$ | $B_\sigma$ |
|:--------|-----:|-----:|------:|-------:|:-----|------:|------:|------:|------:|------:|------:|
| 0.0123 | 0.8 | 30.8 | 0.3581 | 0.03579 | PF | 0.36 | 0.036 | −0.5% | −0.6% | **3.7%** | **7.2%** |
| | | | | | solv. | 0.367 | 0.0329 | −2.4% | +8.8% | 5.7% | 15.9% |
| 0.0171 (aliased) | 0.8 | 20.5 | 0.3173 | 0.06063 | PF | 0.312 | 0.063 | +1.7% | −3.8% | 4.2% | 9.0% |
| | | | | | solv. | 0.324 | 0.0578 | −2.1% | +4.9% | 4.6% | 10.2% |
| 0.0171 (est.) | 0.8 | 20.6 | 0.3188 | 0.06005 | PF | 0.312 | 0.063 | +2.2% | −4.7% | 6.0% | 12.7% |
| | | | | | solv. | 0.324 | 0.0578 | −1.6% | +3.9% | 5.4% | 11.8% |
| 0.0265 | 0.8 | 11.2 | 0.2496 | 0.14127 | PF | 0.236 | 0.16 | +5.8% | −11.7% | 12.6% | 27.1% |
| | | | | | solv. | 0.247 | 0.142 | +1.0% | −0.5% | 7.6% | 14.4% |
| 0.0265 | 0.6 | 15.4 | 0.2555 | 0.13374 | PF | 0.236 | 0.16 | +8.3% | −16.4% | 11.6% | 23.7% |
| | | | | | solv. | 0.247 | 0.142 | +3.4% | −5.8% | 6.6% | 12.5% |

At $\varepsilon_\mathrm{KR}=0.0123$ the run reproduces KR96's phase-field values inside the budget: $\sigma^*$ is 0.6%
and $P$ 0.5% below them, with a budget of 7.2% that includes a 2.9% drift. Against solvability $\sigma^*$ is
8.8% high, as KR96's own phase-field value is (+9.4%).

At $\varepsilon_\mathrm{KR}=0.0171$ the sampling decides the comparison. In every run at $\Delta x/W_0=0.8$ the
measured tip radius oscillates with the position of the tip inside a grid cell. In the runs whose checkpoints
spread over that sub-cell phase, the relative amplitude is 0.6–0.8% (1.1% at $\varepsilon_4=0.0265$), and a fit
of $\rho$ against the phase, with a linear trend, leaves residuals of only 0.02–0.06%. The oscillation is the
tip-scale counterpart of the sub-cell modulation of planar fronts noted in Section 2.1. In the
$\varepsilon_\mathrm{KR}=0.0171$ run the checkpoint interval advanced the tip by 8.004 cells, so all ten retained
checkpoints caught the tip at the same sub-cell phase. The range of $\rho$ over those checkpoints is 0.13%,
against 1.2–2.3% in every other run at $\Delta x/W_0=0.8$, and the drift term (0.32% in $\sigma^*$) misses the
oscillation that contributes 2.4–4.8% to the other runs' drift. As recorded, the run is accepted against the
phase-field row ($\sigma^*$ −3.8%, budget 9.0%), but only because its drift is under-measured. Applying the phase response of the otherwise identical raw-anisotropy run, the radius
at the sampled phase reads 0.48% below its cycle average (0.41–0.58% with the other runs at
$\lambda=2.52$–3.2). The cycle-averaged values are then $\sigma^*\approx0.0601$ and $P\approx0.319$, 4.7%
below KR96's phase-field and 3.9% above its solvability $\sigma^*$, and with the twin run's drift (2.8%) the
$\sigma^*$ budgets are 12.7% and 11.8%: neither reference is accepted at $\varepsilon_\mathrm{KR}=0.0171$. At
$\Delta x/W_0=0.6$ the oscillation amplitude is below 0.1%. Checkpoint intervals should be chosen so that the
retained samples spread over the sub-cell phase, which our schedule, fixed in physical time, did not ensure.

At $\varepsilon_\mathrm{KR}=0.0265$ the comparison is not accepted against either reference. At $\Delta x/W_0=0.8$ the
tip radius is 11 cells and the $\sigma^*$ uncertainty (9.3%) and drift (4.1%) alone use more than the budget,
although $\sigma^*$ lies 0.5% from solvability. Refining to $\Delta x/W_0=0.6$ (15 cells, input re-calibrated
for that grid) cuts the uncertainty to 6.0% and the drift to 0.25%, and lowers $\sigma^*$ by 5.3% to 0.1337,
5.8% below solvability and 16.4% below KR96's phase-field value. This change is below 10%, but
it shows that the close agreement at the coarser grid was partly a grid effect. With increasing anisotropy
our $\sigma^*$ moves from KR96's phase-field values toward, and at 0.0265 below, the solvability values
(Fig. 5).

![**Fig. 5.** (a) $\sigma^*$ and (b) $P$ of the $\lambda=2.8$ runs, divided by KR96's phase-field value for the
anisotropy row each run is compared with, against the effective anisotropy (KR96's definition). Dash-dot line:
KR96 phase field; open circles: KR96 numerical solvability. Raw input: open triangles (up: $\Delta x/W_0=0.8$,
down: 0.6), plotted at the effective anisotropy it measures on its own grid. Calibrated input: filled diamonds
($\Delta x/W_0=0.8$) and filled pentagon (0.6); open diamond: the sampling-corrected estimate at 0.0171
(Table 5). Error bars are the measurement uncertainty $u_X$.](figures/fig5_kr96_rows.png){#fig:kr96}

The tip shape gives a complementary comparison. KR96 decomposed the tip as

$$r^2(\varphi,z)=\sum_nA_n(z)\,\cos(4n\varphi),$$

with $r$ and $z$ in units of $\rho$, $\varphi$ the azimuthal angle about the growth axis and the tip at $z=0$,
fitted the four-fold amplitude as $A_1(z)=A|z|^\alpha$ over approximately $0.1\le|z|\le5$, and listed
$\alpha$ and $A^{-1}$ in Table I. The exponent $\alpha$ does not depend on the length scale; $A^{-1}$ does, through
the normalization by $\rho$. Our read-back patch covers a much shorter range, and we fit at the three depths
$|z|=0.75$, 1.0 and 1.25 that all the patches at $\varepsilon_\mathrm{KR}=0.0171$ and 0.0265 cover; at 0.0123
the patch, 1.3 tip radii wide, reaches only $|z|=0.5$. Fitting the same decomposition of our archived
crossing heights at those depths gives
$\alpha=1.655$ and $A^{-1}=10.35$ at $\varepsilon_\mathrm{KR}=0.0171$ (KR96: 1.68 and 10.1), and $\alpha=1.593$
and 1.615 with $A^{-1}=8.08$ and 8.53 at 0.0265 for $\Delta x/W_0=0.8$ and 0.6 (KR96: 1.62 and 7.8). Three depths
inside KR96's range make these local fits rough, but the exponents agree within 2% and $A^{-1}$ within 2.5–9.4%.

## 3.5. Raw-anisotropy runs and an accidental agreement

An unmatched anisotropy can move a run onto the wrong reference. Run at raw $\varepsilon_4=0.0171$, the
$\lambda=2.8$ base arm lies 1.4% below the solvability $\sigma^*$ and the $\lambda=2.52$ arm 0.23% above it, and
all five arms of the $\lambda=2.8$ control campaign pass the solvability budget (largest 9.2%). The agreement comes
from two errors of the same sign (Sections 3.2 and 3.3): the raw input is 2.9% weaker than KR96's anisotropy,
which lowers $\sigma^*$ by 5–6%, and the finite width lowers it by a further, poorly determined amount. Agreement
with either reference at an unmatched anisotropy therefore says nothing about which one a converged solver
approaches.

# 4. Discussion

## 4.1. What limits the accuracy

Figure 6 ranks the effects on $\sigma^*$ that we measured or estimated, at $\varepsilon_4=0.0171$ and
$\lambda=2.8$ unless noted. Floating-point precision (0.13%) and hardware (0.03%) are the smallest entries
after the box size and time step. Two systematic offsets that $u_\sigma$ does not contain are of order 1%: the
radius-estimator bias found with synthetic surfaces (0.8% in $\sigma^*$, Section 2.4) and the normalization by the
nominal $d_0$ (1.3% at this operating point, Appendix B); together they are comparable to the 0.6% agreement at
$\varepsilon_\mathrm{KR}=0.0123$, which should therefore not be read more finely than about 2%. The sub-cell
sampling bias of Section 3.4 is about 1%, the interface-width
control 1.7%, and the grid refinement 3.2% at fixed input or about 5.4% at matched effective anisotropy
(5.3% measured at $\varepsilon_\mathrm{KR}=0.0265$). The anisotropy definition is 5.4–6.4%. The largest and least
certain term is the extrapolation of the width ladder from $\lambda=2.8$ to $W_0\to0$, 7–18% depending on the
assumed form. A single-precision solver is therefore adequate for this benchmark by more than an order of
magnitude.

![**Fig. 6.** Relative changes of $\sigma^*$ in percent (logarithmic axis), at $\varepsilon_4=0.0171$ and
$\lambda=2.8$ unless the label says otherwise. The entries are separate sensitivities, corrections and
extrapolation ranges, not components of an error sum. Hatched bars are ranges: the anisotropy definition as measured and after the sampling correction of
Section 3.4, and the $W_0\to0$ extrapolations of the width ladder from $\lambda=2.8$ (Fig. 3a). The estimator and sampling biases are estimates; the capillary-length entry is the
difference between the effective and the nominal $d_0$ at the calibrated input (Appendix B). Vertical lines: the separation between KR96's phase-field and solvability values (dotted, 9.0%)
and the 10% acceptance budget (dash-dot).](figures/fig6_error_budget.png){#fig:budget}

The quantities that decide whether a 3D tip-selection result agrees with a reference at the 5% level are the
definition of the anisotropy strength, the lattice spacing and the slow width convergence, and all three
apply equally to a double-precision code.

## 4.2. Origin of the linear width dependence

At a fixed physical state, the interface Péclet number $p=W_0V/D=(W_0/d_0)(Vd_0/D)$ and the dimensionless
tip curvature $W_0/\rho=(W_0/d_0)P\sigma^*$ are both proportional to $\lambda$. The thin-interface analysis
removes the interface kinetic coefficient at first order in $p$ [@KarmaRappel1998PRE; @Echebarria2004PRE]:
$\beta=a_1[\tau_0/(\lambda W_0)-a_2W_0/D]$ vanishes for $\tau_0=a_2\lambda W_0^2/D$ [@KarmaRappel1998PRE;
@Karma2001PRL]. At fixed $\Delta x/W_0$ the discretization errors are of two kinds. Errors on the scale of the tip
and its diffusion field, of order $(\Delta x/\rho)^2$ and $(\Delta xV/D)^2$, scale as $\lambda^2$ and vanish as the
interface narrows. Errors on the scale of the interface, of order $(\Delta x/W_0)^n$, do not change along the
ladder; where they multiply a term of first order in $p$ they give a contribution linear in $\lambda$. The
$W_0\to0$ extrapolation therefore estimates the limit of the lattice model at $\Delta x/W_0=0.8$, not the
continuum sharp-interface limit. We see two candidates for the linear term and cannot separate them with the
present data.

The first is a residual kinetic coefficient. If the discrete scheme realizes the relaxation time with a small
relative error $\delta$, then $\beta=a_1a_2\delta W_0/D$, and the ratio of kinetic undercooling to the isotropic
capillary scale $2d_0/\rho$ of a tip with mean curvature $1/\rho$ is

$$\frac{\beta V}{2d_0/\rho}=\frac{a_1a_2\,\delta}{2}\,\frac{W_0V\rho}{Dd_0}=a_2\,\delta\,\lambda P, \tag{9}$$

which is linear in $\lambda$ at fixed $P$; a positive $\delta$ slows the tip more at larger $\lambda$, as in
Fig. 3c. Eq. (4) cancels the $O(\Delta x^2)$ kinetic error only along the $\langle100\rangle$, $\langle110\rangle$ and
$\langle111\rangle$ normals, and neither its
angular remainder, nor the higher-order terms at $\Delta x/W_0=0.8$ (where the planar analysis already does not
support $\beta=0$, Section 2.1), nor the kinetics of curved fronts have been measured on the tip. The size of the effect is a difficulty for this explanation, however. Eq. (4) as a whole
changed $V$ by 4.7% at $\lambda=4$, whereas the fits of Fig. 3c put $V$ at that coupling 6–11% below its
$\lambda\to0$ value, so the uncancelled part would have to be larger than the correction that was applied.

The second candidate is a curvature correction of order $W_0/\rho$. Equilibrium shapes speak against a large
static contribution: from $R=20W_0$ to $30W_0$ the effective anisotropy changes by at most 0.4% and the
effective capillary length by less than 0.1%. Those shapes are less curved than any tip in the ladder
($W_0/\rho=0.053$–0.093), so the test is indirect, and a dynamic curvature effect is not tested at all.

It is also possible that the dependence turns over toward $\lambda^2$ below the smallest tested width,
in which case the quadratic extrapolation in Fig. 3 is the better estimate. In any case, narrowing the
interface at fixed $\Delta x/W_0$ converges slowly here, and measuring the discrete kinetics on curved and oblique
moving fronts is the most direct next test.

## 4.3. Phase-field versus solvability values

The two KR96 columns are not equivalent references. KR96's "numerical solvability" values come from the
steady-state growth equations in the standard axisymmetric approximation, which neglects the four-fold
variation of the tip shape and surface energy around the growth axis. KR96 found the solvability $\sigma^*$
systematically below their phase-field values, still reasonably close at small anisotropy but significantly
inaccurate above about 3%, and attributed the difference most likely to the axisymmetric approximation rather
than to solvability theory itself [@KarmaRappel1996PRL]. We therefore read the phase-field column as KR96's best
estimate of three-dimensional tip selection and the solvability column as an approximation to the same
quantity. The two differ by 9–13% in $\sigma^*$ at the three anisotropies used here. KR96 state that their
phase-field values are independent of $d_0/W_0$ to within 10%, and they give them to two significant figures,
which alone means a rounding interval of about $\pm1.4\%$ at $\varepsilon_4=0.0123$ and $\pm3\%$ at 0.0265. The
letter defines the grid-corrected anisotropy and describes it as what lets it resolve small anisotropies, but it
does not label the column of Table I explicitly; our comparison assumes that the column holds the grid-corrected
values, as the text implies.

Our residual uncertainty is of the same size as the gap between the columns. As an illustration at
$\varepsilon_\mathrm{KR}=0.0171$, start from the sampling-corrected $\sigma^*\approx0.0601$. If the grid effect
at matched anisotropy (about −5.4%) and the width extrapolation from $\lambda=2.8$ (+6.9% to +18.3%) both apply,
$\sigma^*$ moves to between about 0.061 and 0.067, which contains KR96's phase-field value (0.063) and lies
5–16% above the solvability value (0.0578). This estimate rests on a model-dependent extrapolation, on a grid
effect measured at matched anisotropy only at $\varepsilon_\mathrm{KR}=0.0265$, and on runs whose own $\sigma^*$
uncertainty is about 5%, so it does not locate the solver's converged value.

At $\Delta x/W_0=0.8$ the solver's $\sigma^*$ lies within 5% of KR96's phase-field values at
$\varepsilon_\mathrm{KR}=0.0123$ and 0.0171, as a comparison of two finite-width phase-field calculations at
similar grid spacings ($\Delta x/W_0=0.6$–0.8 in KR96) might be expected to. The 10% budget separates the two
references at $\varepsilon_\mathrm{KR}=0.0123$, but the unresolved grid and width dependence prevents
identification of the converged value relative to them. KR96 also corrected their
relaxation time for the grid by a procedure that the letter does not specify, so part of the remaining
difference cannot be attributed. At $\varepsilon_\mathrm{KR}=0.0265$ the refined run, with a tip radius of 15
cells, lies below both references.

## 4.4. Cost and practicality

The solver stores 61 bytes per voxel. The $\lambda=2.8$ base arm (130 million voxels, 7.4 GiB of textures)
took 95 min for 315,690 steps on an NVIDIA L40S, and the largest run, the calibrated $\varepsilon_4=0.0123$
arm (335 million voxels, 19.0 GiB), took 8.8 h for 574,322 steps. Including checkpoint read-back, the L40S
sustained 6.0–8.9 $\times10^9$ voxel updates per second across all runs. The Intel Arc 140V integrated GPU of
a 2024 laptop ran the $\lambda=5.0$–4.0 arms at 0.8–0.9 $\times10^9$ voxel updates per second, so the
$\lambda=4$ anchor takes 99 min there; projected from the same rates, the $\lambda=2.8$ base arm (7.4 GiB)
would take about 12–14 h.

Two WebGPU constraints shaped the implementation. WGSL has no 64-bit floating-point type, which this study
shows is not a limitation for steady tip selection at these run lengths. Drivers also cap the size of a
single allocation (4 GiB on the Vulkan backend used here), so the largest grids split the four-component
flux texture into two two-component textures; this changes no arithmetic, and the split solver reproduces
the unsplit one bit for bit on a test volume (Section 2.2).

## 4.5. Limitations

The study covers one undercooling ($\Delta=0.45$), a pure substance with equal diffusivities, smooth cubic
anisotropy with the crystal axes aligned to the grid, and no thermal noise, so side branches are not
resolved and only the steady tip is tested. The octant symmetry imposes mirror planes that suppress
non-symmetric modes. The anisotropy calibration is static: it matches the equilibrium-shape anisotropy at two
radii, does not touch the kinetic anisotropy, and leaves the effective capillary length, which the same
equilibrium shapes put 1.2–1.3% below its nominal value at $\Delta x/W_0=0.8$ and 0.7–0.8% below at 0.6,
uncorrected.
A calibrated grid control exists only at $\varepsilon_\mathrm{KR}=0.0265$, and no calibrated width control was
run: the width ladder and the width controls use raw inputs. The sampling correction at
$\varepsilon_\mathrm{KR}=0.0171$ is an estimate; a rerun of that case with a checkpoint interval detuned from the
lattice, and a calibrated run at $\Delta x/W_0=0.6$, would replace both estimates by measurements. At
$\varepsilon_\mathrm{KR}=0.0265$ the tip spans only 15 cells on the finer grid, and a further refinement is the
next test there. Lower undercoolings
need larger domains relative to the tip and longer runs, which is where the memory limit of a single WebGPU
allocation and accumulated single-precision rounding would next be tested.

# 5. Conclusions

1. Single precision is adequate for three-dimensional tip selection at $\Delta=0.45$. At the two operating
   points tested, over up to $3\times10^5$ steps, double precision changes the terminal $\sigma^*$ by at most
   0.13%, 77 times below a 10% budget, and the same WGSL source gives results that agree to 0.03% across GPU
   vendors.
2. Comparisons with KR96 require the anisotropy strength to be matched first. A raw input is 3–4% weaker than
   KR96's grid-corrected value at $\Delta x/W_0=0.8$, which moved $\sigma^*$ by 5–8% in the paired raw and
   calibrated runs at that spacing. A one-step calibration
   from equilibrium shapes removes the mismatch, and the shifts it causes were predicted from KR96's own
   solvability slopes to within about 1%.
3. At matched anisotropy and $\Delta x/W_0=0.8$, $\sigma^*$ lies within 5% of KR96's phase-field values at
   $\varepsilon_\mathrm{KR}=0.0123$ and 0.0171, and 4–9% above the solvability values. Under the 10% budget the
   $\varepsilon_\mathrm{KR}=0.0123$ case is accepted against the phase-field value; the
   $\varepsilon_\mathrm{KR}=0.0171$ case, once corrected for aliased sampling of the sub-cell radius oscillation,
   is accepted against neither column. At $\varepsilon_\mathrm{KR}=0.0265$, with 11–15 cells per tip radius, $\sigma^*$ falls below both references.
4. Pairwise controls inside 10% did not establish convergence. Refining the grid at matched anisotropy lowers
   $\sigma^*$ by about 5%, and $Vd_0/D$ is linear in $\lambda$ over the tested range, which points to a
   first-order correction (kinetic or curvature) that the thin-interface cancellation leaves on this lattice.
   Extrapolations to vanishing width at fixed $\Delta x/W_0$ lie 7–18% above the finite-width value. These effects are as large as
   the 9–13% gap between KR96's phase-field and solvability values, so this benchmark cannot yet tell which
   of the two a converged solver approaches. Measuring the discrete kinetics on curved, moving fronts is the
   most direct next test.
5. Checkpoint schedules for tip metrology on a lattice should sample the sub-cell phase evenly; a schedule
   commensurate with the lattice hid the sub-cell oscillation of the tip radius (0.7% in the run's
   raw-anisotropy twin) and its bias in one of our runs.
6. The code, protocols and checkpoint archives are open, so the benchmark can be rerun in a web browser and
   the reported results re-derived from the archived data.

# Appendix A. Lattice correction of the relaxation time

<!-- Source: scripts/research/quant3d-lattice-kinetic.md (derivation, lines 47-110; 99-case table and controls,
     lines 119-156). Algebra check: a1*a2 = 47*sqrt(2)/120, so 5040*sqrt(2)*a1*a2 = 3948 and
     1/20 + 331/3948 = 1321/9870. -->

Along a principal direction the 19-point Laplacian reduces to $L_h=\partial_{xx}+(h^2/12)\,\partial_{xxxx}+O(h^4)$,
with $h=\Delta x/W_0$. For a planar front with interface factor $a$, write $q$ for the phase field,
$z=x/(\sqrt2\,a)$ and $\eta=h^2/a^2$. The static profile becomes

$$q=-\tanh(z)+\eta\left(\frac{z}{12}-\frac{\tanh(z)}{6}\right)\mathrm{sech}^2(z)+O(\eta^2), \tag{A.1}$$

where the prime denotes $d/dx$ along the normal. Because the leading truncation error of $L_{19}$ is isotropic
(Eq. 5), the same one-dimensional reduction holds for the $\langle110\rangle$ and $\langle111\rangle$ normals,
with $x$ the distance along the normal. At first order in the front speed $V$ the temperature $u=u_s+V\theta$,
with $u_s$ its value far behind the front, obeys $DL_h\theta=q'/2$ with $\theta\to0$ far behind the front
($q\to1$); in terms of $q$,

$$\theta(q)=\frac{a}{\sqrt2\,D}\left\{\ln\frac{1+q}{2}+\eta\left[\frac{1}{12}\ln\frac{1+q}{2}+\frac18-\frac q6+\frac{q^2}{24}\right]\right\}+O(\eta^2). \tag{A.2}$$

Multiplying the phase equation by $q'$ and integrating over the front (the projection on the translation mode)
leaves the weight $(1-q^2)^2$ on the thermal term. With that weight normalized on $[-1,1]$, the moments
$\langle\ln[(1+q)/2]\rangle=-47/60$, $\langle q\rangle=0$ and $\langle q^2\rangle=1/7$ give the first-order thermal
coefficient $-47/720+1/8+1/168=331/5040$, of which the inverse of $L_h$ contributes $180/5040$ and the change of the
profile $151/5040$. The kinetic coefficient is then

$$\beta_0(h,a)=\frac{a_1a}{\lambda}\left(\tilde\tau-\frac{a_2\lambda}{D}\right)+\frac{h^2}{a}\left[\frac{a_1\tilde\tau}{20\lambda}+\frac{331}{5040\sqrt2\,D}\right]+O(h^4), \tag{A.3}$$

where $\tilde\tau=\tau/a^2$ in units of $\tau_0$; the first term in the bracket comes from the change of the static
profile and the second from the thermal and phase-profile corrections at first order in $V$. Setting $\beta_0=0$
through $O(h^2)$ and using $a_1a_2=47\sqrt2/120$ gives

$$\tilde\tau=\frac{a_2\lambda}{D}\left[1-\left(\frac{1}{20}+\frac{331}{3948}\right)\frac{h^2}{a^2}\right]=\frac{a_2\lambda}{D}\left[1-\frac{1321}{9870}\,\frac{h^2}{a^2}\right], \tag{A.4}$$

which is Eq. (4) with $\tau=a^2\tilde\tau$.

The test cases solve the same discrete equations for one-dimensional fronts with normals along $\langle100\rangle$,
$\langle110\rangle$ and $\langle111\rangle$, on whose planes the anisotropic flux vanishes, at $\lambda=4$ and
$\varepsilon_4=0.0171$: two relaxation times ($\tau=\tau_0a^2$ and Eq. 4), three spacings and four speeds
($V=0.0025$–0.02 $W_0/\tau_0$), or 72 profiles, plus 27 controls that vary the domain length, the number of
outgoing modes and the coordinate interval at the lowest speed. Table A.1 lists the zero-speed residuals.
Changing the speed range of the quadratic fit moves the corrected residuals by $2$–$3\times10^{-8}$, but a linear
instead of a quadratic fit moves them by $4$–$5\times10^{-7}$, more than the finest corrected residual, whose sign
is therefore not determined.

**Table A.1.** Zero-speed kinetic residual $\beta_s$ (units of $\tau_0/W_0$) of one-dimensional travelling fronts
at $\lambda=4$, $\varepsilon_4=0.0171$, with the uncorrected relaxation time $\tau=\tau_0a^2$ and with Eq. (4).

| normal | $\Delta x/W_0$ | $\tau=\tau_0a^2$ | Eq. (4) |
|:-------|-----:|-----------:|-----------:|
| $\langle100\rangle$ | 0.4 | $4.765\times10^{-3}$ | $6.37\times10^{-5}$ |
| | 0.2 | $1.181\times10^{-3}$ | $3.82\times10^{-6}$ |
| | 0.1 | $3.031\times10^{-4}$ | $2.40\times10^{-7}$ |
| $\langle110\rangle$ | 0.4 | $4.911\times10^{-3}$ | $4.46\times10^{-5}$ |
| | 0.2 | $1.220\times10^{-3}$ | $2.71\times10^{-6}$ |
| | 0.1 | $3.128\times10^{-4}$ | $1.71\times10^{-7}$ |
| $\langle111\rangle$ | 0.4 | $4.986\times10^{-3}$ | $6.13\times10^{-5}$ |
| | 0.2 | $1.235\times10^{-3}$ | $3.69\times10^{-6}$ |
| | 0.1 | $3.162\times10^{-4}$ | $2.31\times10^{-7}$ |

# Appendix B. Equilibrium-shape measurement

<!-- Sources: scripts/verify-quant3d-wulff.mjs (contract: controller, metrology, equilibrium judge),
     scripts/research/quant3d-equilibrium-matrix-q3d.json (geometries, horizons, cadence),
     scripts/fixtures/quant3d-wulff-analysis.mjs (support fits, errors, d0Effective = (1 - T) * scale / 2 with
     u = T - 1). d0 deficits: data/ledger.json d0Deficit. -->

Each measurement uses a full cubic box of $96^3$ cells at $\Delta x/W_0=0.8$ ($128^3$ at 0.6, $144^3$ for
$R=30W_0$) with mirror faces, a centred spherical seed of radius $R$ whose surface lies about $18W_0$ from the
faces ($28W_0$ for $R=30W_0$), and the production phase and flux passes without the heat equation. A uniform
temperature $u$ is imposed and corrected every $4\tau_0$ toward the value that holds the solid volume at its
initial value (gain 0.75, at most 0.002 per correction). A run lasts $1000\tau_0$ ($2250\tau_0$ for $R=30W_0$),
with a measurement every $20\tau_0$ ($45\tau_0$). The $\phi=0$ crossings are located along grid lines with the
quintic interpolant of Section 2.4. Each support distance comes from a least-squares fit of the crossings around
one normal, a polynomial with a constant and all terms of degree 2–4 in the two tangential coordinates, in
circular windows of radius 0.12, 0.16 and $0.20R$; the support is the fitted apex height, and its error is the
largest spread over the windows plus twice the fit residual and the interpolation error. $h_{100}$ and $h_{110}$
average the three $\langle100\rangle$ and three $\langle110\rangle$ normals, and the uncertainty of
$\varepsilon_\mathrm{eff}$ (Fig. 4) propagates their errors and spreads through Eq. (8). A measurement is
accepted when its last five samples, spanning at least $75\tau_0$ after $t=100\tau_0$, hold the solid volume to
$10^{-4}$, $\varepsilon_\mathrm{eff}$ to $5\times10^{-5}$, $u$ to $5\times10^{-6}$ and each support to
$2\times10^{-4}$ (relative), with an $\varepsilon_\mathrm{eff}$ uncertainty below $5\times10^{-4}$ and a
$\langle111\rangle$ residual below $10^{-3}$.

The effective capillary length follows from the Gibbs–Thomson relation of the Wulff shape at the held
temperature, $d_0^\mathrm{eff}=-u\bar h/2$ with $\bar h=(h_{100}+h_{110})/2$. It lies 1.2–1.3% below the nominal
$a_1W_0/\lambda$ at $\Delta x/W_0=0.8$ (1.25% for the calibrated $\varepsilon_\mathrm{KR}=0.0171$ input) and
0.7–0.8% below at 0.6. Because $\sigma^*$ is proportional to $d_0$, normalizing by $d_0^\mathrm{eff}$ instead of the
nominal value would lower every $\sigma^*$ in this paper by the same fractions; we report the nominal
normalization throughout.

# Data and code availability

The source code is available under the MIT license at <https://github.com/fronkt/solidify>, and the released
application is archived on nanoHUB [@SolidifyNanoHUB]. The tag cms-submission-2026-11-28 of that repository holds the
solver revision used for every run, the run harnesses, the protocols, all result files and CPU replays
(docs/validation/), the double-precision port, the scripts that produce the tables, figures and result numbers
of this paper from those files (paper/cms/), and the research notes that record the method tests
(scripts/research/). The configuration of each run, including the cloud runs of the B
campaign, is recorded in its result file. The raw checkpoint archives (about 1.6 GB) are deposited on Zenodo
[@CaiZenodoRaw2026], and the SHA-256 hash of every checkpoint is recorded in the result files.

<!-- CHECKED 2026-11-27 (author's Purdue copies): published PRL 77, 4050 Table I is identical to arXiv v1 in all six
     rows; the erratum PRL 78, 753 (1997) corrects only Eq. (7) to du/dt = D lap u + (1/2) dpsi/dt, the form used
     here (Eq. 2). The published text gives the A1(z) fit range as about rho/10 to 5 rho (cited in Section 3.4). -->

<!-- PRE-SUBMISSION CHECK (author): publish the Zenodo draft (DOI 10.5281/zenodo.24617045 is reserved but does
     not resolve until published). -->

# CRediT authorship contribution statement

**Frank Cai:** Conceptualization, Methodology, Software, Validation, Formal analysis, Investigation, Data
curation, Writing – original draft, Writing – review & editing, Visualization.

# Declaration of competing interest

The author declares no known competing financial interests or personal relationships that could have
appeared to influence the work reported in this paper.

# Funding

This research did not receive any specific grant from funding agencies in the public, commercial, or
not-for-profit sectors.

# Declaration of generative AI and AI-assisted technologies in the manuscript preparation process

[AUTHOR TO WRITE. Elsevier's required form: "During the preparation of this work the author used [NAME TOOL /
SERVICE] in order to [REASON]. After using this tool/service, the author reviewed and edited the content as
needed and takes full responsibility for the content of the publication."]

# References
