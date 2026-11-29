"""Figures for the CMS paper, drawn only from paper/cms/data/ledger.json, the committed CPU replays
in docs/validation/, and two archived terminal checkpoints in paper/cms/data/samples/.

    python -I paper/cms/scripts/ledger.py && python -I paper/cms/scripts/figures.py
"""
import json
import math
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
VAL = os.path.join(ROOT, "docs", "validation")
DATA = os.path.join(ROOT, "paper", "cms", "data")
FIG = os.path.join(ROOT, "paper", "cms", "figures")
os.makedirs(FIG, exist_ok=True)
L = json.load(open(os.path.join(DATA, "ledger.json"), encoding="utf-8"))

# Validated 3-slot categorical palette (dataviz reference slots 1-3, all-pairs CVD pass, light);
# literature references in neutral inks with their own markers.
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#d9d9d9"
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 9, "axes.labelsize": 9, "axes.titlesize": 9,
    "legend.fontsize": 8, "xtick.labelsize": 8, "ytick.labelsize": 8,
    "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
    "xtick.labelcolor": INK, "ytick.labelcolor": INK,
    "text.color": INK, "axes.linewidth": 0.6, "lines.linewidth": 1.2, "lines.markersize": 5,
    "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.4, "axes.axisbelow": True,
    "legend.frameon": False, "savefig.dpi": 600, "pdf.fonttype": 42,
})
ONE, TWO = 3.5, 6.5  # single-column width and the manuscript text width (in); no figure text below 7 pt


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(FIG, f"{name}.{ext}"), bbox_inches="tight",
                    metadata={"CreationDate": None} if ext == "pdf" else None)  # reproducible bytes
    plt.close(fig)


def arm(session, name):
    return next(a for a in L["arms"] if a["session"] == session and a["name"] == name)


def tag(ax, s, x=-0.16):
    ax.text(x, 1.02, s, transform=ax.transAxes, fontweight="bold", fontsize=10, va="bottom")


# ---------------------------------------------------------------- Fig 1: tip shape
def tip_patch(fname):
    j = json.load(open(os.path.join(DATA, "samples", fname), encoding="utf-8"))
    ff = j["farFieldDiagnostics"]
    zt, rho = ff["patchTipW0"], ff["patchRhoW0"]
    pts = j["points"]
    x = np.array([p["x"] for p in pts]); y = np.array([p["y"] for p in pts]); z = np.array([p["z"] for p in pts])
    xs, ys = np.unique(x), np.unique(y)
    Z = np.full((len(ys), len(xs)), np.nan)
    for p in pts:
        Z[np.searchsorted(ys, p["y"]), np.searchsorted(xs, p["x"])] = p["z"]
    return xs / rho, ys / rho, (zt - Z) / rho, rho


fig, (a1, a2) = plt.subplots(1, 2, figsize=(TWO, 2.9), gridspec_kw={"width_ratios": [1, 1.25]})
X, Y, D, rho171 = tip_patch("e171cal-000315690.json")
lev = np.arange(0.25, 2.01, 0.25)
cs = a1.contour(X, Y, D, levels=lev, colors=BLUE, linewidths=1.0)
for t in a1.clabel(cs, levels=lev[1::2], fmt="%.2f", fontsize=7.5, inline_spacing=2):
    t.set_bbox(dict(fc="white", ec="none", pad=1.2)); t.set_zorder(5)
th = np.linspace(0, math.pi / 2, 200)
for d in lev:  # paraboloid of the same tip radius: depth = r^2 / 2
    r = math.sqrt(2 * d)
    a1.plot(r * np.cos(th), r * np.sin(th), color=INK2, lw=0.6, ls=(0, (2, 2)))
a1.plot([0, 1.9], [0, 1.9], color=INK2, lw=0.5, ls=":")
a1.set_xlim(0, X.max()); a1.set_ylim(0, Y.max()); a1.set_aspect("equal")
a1.set_xlabel(r"$x/\rho$  [100]"); a1.set_ylabel(r"$y/\rho$  [010]")
a1.grid(False)
a1.text(0.12, 0.28, "[110]", color=INK2, fontsize=7.5, rotation=45)
a1.set_title(r"depth $(z_\mathrm{tip}-z)/\rho$, $\varepsilon_\mathrm{KR}=0.0171$", loc="left")
tag(a1, "(a)")

handles = []
for fname, col, mk, lab in (("e171cal-000315690.json", BLUE, "o", r"$\varepsilon_\mathrm{KR}=0.0171$, $\Delta x/W_0=0.8$"),
                            ("e265cal06-000292429.json", AQUA, "s", r"$\varepsilon_\mathrm{KR}=0.0265$, $\Delta x/W_0=0.6$")):
    X, Y, D, _ = tip_patch(fname)
    a2.plot(X, D[0, :], color=col, lw=1.4, marker=mk, ms=3.5, markevery=6)
    n = min(len(X), len(Y))
    a2.plot(np.sqrt(2) * X[:n], np.diag(D)[:n], color=col, lw=1.4, ls=(0, (4, 2)), marker=mk, ms=3.5, mfc="white",
            markevery=6)
    handles.append(plt.Line2D([], [], color=col, marker=mk, ms=3.5, lw=1.4, label=lab))
rr = np.linspace(0, 3.0, 100)
a2.plot(rr, rr ** 2 / 2, color=INK, lw=0.8, ls=":")
handles += [plt.Line2D([], [], color=INK2, lw=1.4, label="along [100]"),
            plt.Line2D([], [], color=INK2, lw=1.4, ls=(0, (4, 2)), label="along [110]"),
            plt.Line2D([], [], color=INK, lw=0.8, ls=":", label=r"paraboloid $r^2/2\rho^2$")]
a2.set_xlim(0, 2.8); a2.set_ylim(0, 3.0)
a2.set_xlabel(r"distance from axis $r/\rho$"); a2.set_ylabel(r"depth below tip $(z_\mathrm{tip}-z)/\rho$")
# case legend top left, line-style legend bottom right: neither covers a curve
a2.add_artist(a2.legend(handles=handles[:2], loc="upper left", handlelength=2.6, frameon=False))
a2.legend(handles=handles[2:], loc="lower right", handlelength=2.6, frameon=False)
a2.set_title("profiles along [100] and [110]", loc="left")
tag(a2, "(b)")
fig.tight_layout()
save(fig, "fig1_tip_shape")

# ---------------------------------------------------------------- Fig 2: approach to steady state
def series(fname, name):
    x = json.load(open(os.path.join(VAL, fname), encoding="utf-8"))["campaigns"]["q3d"]["arms"][name]
    s = x["series"]; t = x["terminal"]; D = x["config"]["D"]
    tdiff = D / t["velocity"] ** 2
    return (np.array([p["time"] for p in s]) / tdiff, np.array([p["sigma"] for p in s]),
            np.array([p["P"] for p in s]), t)


fig, (b1, b2) = plt.subplots(1, 2, figsize=(TWO, 2.5))
for fname, name, col, lab, ref in (
        ("quant3d-q3d-rows-replay-s2-2026-11-26.json", "e123cal", ORANGE, r"$\varepsilon_\mathrm{KR}=0.0123$", ("o", "-")),
        ("quant3d-q3d-rows-replay-2026-11-26.json", "e171cal", BLUE, r"$\varepsilon_\mathrm{KR}=0.0171$", ("s", "--")),
        ("quant3d-q3d-rows-replay-s3-2026-11-27.json", "e265cal06", AQUA,
         r"$\varepsilon_\mathrm{KR}=0.0265$ ($\Delta x/W_0=0.6$)", ("^", "-."))):
    t, sg, P, term = series(fname, name)
    mk, ls = ref
    b1.plot(t, sg / term["sigma"], color=col, marker=mk, ms=3.5, markevery=2, lw=1.0, ls=ls, label=lab)
    b2.plot(t, P / term["P"], color=col, marker=mk, ms=3.5, markevery=2, lw=1.0, ls=ls, label=lab)
for ax, q in ((b1, r"$\sigma^*(t)/\sigma^*_{\rm terminal}$"), (b2, r"$P(t)/P_{\rm terminal}$")):
    ax.axhspan(0.99, 1.01, color="#c4c4c4", alpha=0.9, lw=0)
    ax.set_xlabel(r"time $t\,V^2/D$"); ax.set_ylabel(q)
b1.set_ylim(0.35, 1.2); b2.set_ylim(0.88, 2.1)
b1.legend(loc="lower right"); tag(b1, "(a)"); tag(b2, "(b)")
fig.tight_layout()
save(fig, "fig2_transient")

# ---------------------------------------------------------------- Fig 3: width ladder
lad = L["widthLadder"]; fits = L["widthFits"]
lam = np.array([p["lambda"] for p in lad])
fig, axs = plt.subplots(1, 3, figsize=(TWO, 3.0))
kr = L["kr96"]["0.0171"]
specs = (("sigmaStar", r"$\sigma^*$", kr["pfSigma"], kr["solvSigma"]),
         ("P", r"$P$", kr["pfP"], kr["solvP"]),
         ("Vd0OverD", r"$V d_0/D$", 2 * kr["pfP"] ** 2 * kr["pfSigma"], 2 * kr["solvP"] ** 2 * kr["solvSigma"]))
ll = np.linspace(0, 5.2, 200)
for ax, (q, lab, pf, sv) in zip(axs, specs):
    y = np.array([p[q] for p in lad])
    ax.plot(lam, y, "o", color=BLUE, ms=4.5, label=r"raw $\varepsilon_4=0.0171$", zorder=3)
    for fit, ls, flab in (("linear", "-", r"linear in $\lambda$"), ("quadratic", (0, (4, 2)), r"linear in $\lambda^2$")):
        c = fits[q][fit]["coefficients"]; pw = fits[q][fit]["powers"]
        f = lambda x: sum(ci * x ** pi for ci, pi in zip(c, pw))  # noqa: E731
        inside = ll >= lam.min()
        ax.plot(ll[inside], f(ll[inside]), color=BLUE, lw=1.0, ls=ls, label=flab)
        ax.plot(ll[~inside], f(ll[~inside]), color=BLUE, lw=0.9, ls=ls, alpha=0.6)
    cal = arm("q3d-s1", "e171cal")
    ax.plot([2.8], [cal[q]], "D", color=ORANGE, ms=4.5, label=r"calibrated ($\varepsilon_\mathrm{KR}=0.0171$)", zorder=4)
    ax.axhline(pf, color=INK, lw=0.8, ls="-."); ax.axhline(sv, color=INK2, lw=0.8, ls=":")
    ax.set_xlim(0, 5.3); ax.set_xlabel(r"coupling $\lambda \propto W_0/d_0$"); ax.set_title(lab, loc="left")
h, lb = axs[0].get_legend_handles_labels()
h += [plt.Line2D([], [], color=INK, lw=0.8, ls="-."), plt.Line2D([], [], color=INK2, lw=0.8, ls=":")]
lb += ["KR96 phase field", "KR96 solvability"]
fig.legend(h, lb, loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.0), handlelength=2.6, columnspacing=1.6)
for ax, s in zip(axs, "abc"):
    tag(ax, f"({s})", x=-0.3)
fig.tight_layout(rect=(0, 0.15, 1, 1))
save(fig, "fig3_width_ladder")

# ---------------------------------------------------------------- Fig 4: effective anisotropy
fig, ax = plt.subplots(figsize=(5.0, 2.7))
groups = ((0.8, 20, BLUE, "o", r"$\Delta x/W_0=0.8$, $R=20W_0$"), (0.6, 20, AQUA, "s", r"$\Delta x/W_0=0.6$, $R=20W_0$"),
          (0.8, 30, ORANGE, "^", r"$\Delta x/W_0=0.8$, $R=30W_0$"))
for dx, R, col, mk, lab in groups:
    pts = sorted((e for e in L["equilibrium"] if e["dx"] == dx and e["R"] == R), key=lambda e: e["epsRaw"])
    ax.errorbar([e["epsRaw"] for e in pts], [e["ratio"] for e in pts], yerr=[e["epsEffError"] / e["epsRaw"] for e in pts],
                color=col, marker=mk, ls="-", lw=0.8, ms=4.5, capsize=0, label=lab)
ax.set_xlabel(r"input (raw) $\varepsilon_4$"); ax.set_ylabel(r"$\varepsilon_{\rm eff}/\varepsilon_4$ (equilibrium shape)")
ax.set_ylim(0.955, 0.99)
ax.set_xticks([0.0123, 0.0171, 0.0265]); ax.set_xticklabels(["0.0123", "0.0171", "0.0265"])
fig.legend(*ax.get_legend_handles_labels(), loc="center left", bbox_to_anchor=(0.62, 0.55))
fig.tight_layout(rect=(0, 0, 0.63, 1))
save(fig, "fig4_effective_anisotropy")

# ---------------------------------------------------------------- Fig 5: KR96 comparison, relative to the PF value
def eff_of(raw, dx):
    m = [e for e in L["equilibrium"] if e["R"] == 20 and e["dx"] == dx and abs(e["epsRaw"] / raw - 1) < 1e-6]
    assert len(m) >= 1, (raw, dx)
    return m[0]["epsEff"]


ours = {
    "raw": [("q3c-A", "w28", 0.8), ("q3d-s1", "e265base", 0.8)],
    "raw06": [("q3c-B", "dx", 0.6), ("q3d-s1", "e265dx", 0.6)],
    "cal08": [("q3d-s2", "e123cal", 0.8), ("q3d-s1", "e171cal", 0.8), ("q3d-s2", "e265cal", 0.8)],
    "cal06": [("q3d-s3", "e265cal06", 0.6)],
}
row_of = {("q3c-A", "w28"): "0.0171", ("q3c-B", "dx"): "0.0171", ("q3d-s1", "e265base"): "0.0265",
          ("q3d-s1", "e265dx"): "0.0265", ("q3d-s2", "e123cal"): "0.0123", ("q3d-s1", "e171cal"): "0.0171",
          ("q3d-s2", "e265cal"): "0.0265", ("q3d-s3", "e265cal06"): "0.0265"}
style = {"raw": (BLUE, "^", "white", r"raw $\varepsilon_4$, $\Delta x/W_0=0.8$"),
         "raw06": (BLUE, "v", "white", r"raw $\varepsilon_4$, $\Delta x/W_0=0.6$"),
         "cal08": (ORANGE, "D", ORANGE, r"calibrated, $\Delta x/W_0=0.8$"),
         "cal06": (AQUA, "p", AQUA, r"calibrated, $\Delta x/W_0=0.6$")}
fig, (c1, c2) = plt.subplots(1, 2, figsize=(TWO, 3.4))
rows = sorted(float(k) for k in L["kr96"])
for ax, q, pfk, svk, lab in ((c1, "sigmaStar", "pfSigma", "solvSigma", r"$\sigma^*/\sigma^*_\mathrm{PF}$"),
                             (c2, "P", "pfP", "solvP", r"$P/P_\mathrm{PF}$")):
    ax.axhline(1.0, color=INK, lw=0.9, ls="-.", label="KR96 phase field (PF)")
    ax.plot(rows, [L["kr96"][str(r)][svk] / L["kr96"][str(r)][pfk] for r in rows], color=INK2, marker="o",
            mfc="white", ms=5, lw=0.9, ls=":", label="KR96 solvability")
    for key in ("raw", "raw06", "cal08", "cal06"):
        col, mk, fc, slab = style[key]
        xs, ys, es = [], [], []
        for sess, name, dx in ours[key]:
            a = arm(sess, name)
            ref = L["kr96"][row_of[(sess, name)]][pfk]
            xs.append(eff_of(a["epsRaw"], dx)); ys.append(a[q] / ref)
            es.append(a["uS" if q == "sigmaStar" else "uP"] * a[q] / ref)
        ax.errorbar(xs, ys, yerr=es, color=col, marker=mk, mfc=fc, ls="none", ms=5.5 if mk == "p" else 5, capsize=0,
                    lw=0.8, label=slab)
    ax.plot([eff_of(arm("q3d-s1", "e171cal")["epsRaw"], 0.8)],
            [L["e171calSamplingCorrected"][q] / L["kr96"]["0.0171"][pfk]], "D", color=ORANGE, mfc="white", ms=5,
            mew=1.0, label="calibrated, sampling-corrected (est.)")
    ax.set_xscale("log"); ax.set_xlabel(r"effective anisotropy $\varepsilon_\mathrm{eff}$")
    ax.set_xticks([0.0123, 0.0171, 0.0265]); ax.set_xticklabels(["0.0123", "0.0171", "0.0265"]); ax.minorticks_off()
    ax.set_ylabel(lab)
fig.legend(*c1.get_legend_handles_labels(), loc="lower center", ncol=3, bbox_to_anchor=(0.5, 0.0), columnspacing=1.4)
tag(c1, "(a)"); tag(c2, "(b)")
fig.tight_layout(rect=(0, 0.2, 1, 1))
save(fig, "fig5_kr96_rows")

# ---------------------------------------------------------------- Fig 6: error budget at eps4 0.0171
c28 = L["controls28"]; fw = L["widthFits"]["sigmaStar"]; corr = L["e171calSamplingCorrected"]
gm = L["gridAtMatchedAnisotropy"]
items = [
    ("fp64 vs fp32 arithmetic", abs(L["precision"]["w28"]["fp64_vs_fp32"]["sigmaStar"]), None),
    ("GPU vendor (Arc 140V vs L40S, $\\lambda = 4$)", abs(L["portability"]["arc140v_vs_l40s_w40anchor"]["sigmaStar"]), None),
    ("domain +11%", abs(c28["domain"]["sigmaStar"]), None),
    ("time step halved", abs(c28["dt"]["sigmaStar"]), None),
    ("radius estimator bias (synthetic test)", L["metrologyBias"]["sigmaStar"], None),
    ("sub-cell sampling bias (estimate)", abs((1 + corr["rhoBias"]) ** 2 - 1), None),
    ("capillary length, effective vs nominal $d_0$", L["d0Deficit"]["cal0171_dx08_R20"], None),
    ("width $\\lambda$ 2.8$\\to$2.52", abs(c28["width"]["sigmaStar"]), None),
    ("grid $\\Delta x$ 0.8$\\to$0.6, fixed input", abs(c28["dx"]["sigmaStar"]), None),
    ("grid $\\Delta x$ 0.8$\\to$0.6, matched $\\varepsilon_\\mathrm{eff}$ ($\\varepsilon_\\mathrm{KR} = 0.0265$)",
     abs(gm["measured_0265_cal06_vs_cal"]), None),
    ("anisotropy definition (raw vs $\\varepsilon_\\mathrm{eff}$)", abs(corr["definitionEffectCorrected"]),
     abs(L["definitionEffect"]["0.0171_e171cal_vs_w28"]["sigmaStar"])),
    ("width extrapolation $W_0\\to0$ from $\\lambda = 2.8$",
     abs(fw["quadratic"]["interceptVsFitAt28"]), abs(fw["linear"]["interceptVsFitAt28"])),
]
fig, ax = plt.subplots(figsize=(TWO, 4.2))
yy = np.arange(len(items))[::-1]
floor = 1e-4
VAL = dict(transform=ax.get_yaxis_transform(), clip_on=False, va="center", ha="left", fontsize=8, color=INK)
for y, (lab, v, v2) in zip(yy, items):
    v = max(v * 100, floor)
    if v2 is None:
        ax.barh(y, v - floor, left=floor, height=0.55, color=BLUE)
        ax.text(1.02, y, ("<0.0001%" if v <= floor else f"{v:.2g}%"), **VAL)  # value column right of the frame
    else:
        ax.barh(y, v2 * 100 - v, left=v, height=0.55, color="white", edgecolor=BLUE, hatch="////", lw=0.8)
        ax.barh(y, v - floor, left=floor, height=0.55, color=BLUE, alpha=0.35)
        ax.text(1.02, y, f"{v:.2g}–{v2 * 100:.2g}%", **VAL)
sep = (L["kr96"]["0.0171"]["pfSigma"] / L["kr96"]["0.0171"]["solvSigma"] - 1) * 100
ax.axvline(sep, color=INK2, lw=1.0, ls=":")
ax.text(sep * 0.92, 1.01, "KR96 PF vs solvability (%.1f%%)" % sep, transform=ax.get_xaxis_transform(), ha="right",
        va="bottom", fontsize=7.5, color=INK2)
ax.axvline(10, color=INK, lw=1.0, ls="-.")
ax.text(10 * 1.08, 1.06, "10% budget", transform=ax.get_xaxis_transform(), ha="left", va="bottom", fontsize=7.5,
        color=INK, clip_on=False)
ax.set_yticks(yy); ax.set_yticklabels([i[0] for i in items], fontsize=8)
ax.set_ylim(-0.6, len(items) - 0.4)
ax.set_xscale("log"); ax.set_xlim(floor, 40); ax.set_xlabel(r"$|\Delta\sigma^*|/\sigma^*$ (%)")
ax.set_xticks([1e-4, 1e-3, 1e-2, 1e-1, 1, 10]); ax.set_xticklabels(["0.0001", "0.001", "0.01", "0.1", "1", "10"])
ax.grid(axis="y", visible=False)
fig.tight_layout()
save(fig, "fig6_error_budget")

# ---------------------------------------------------------------- Graphical abstract (13 x 5 cm, text >= 8 pt)
# Left: the dendrite tip of the lambda = 4 anchor run, rendered by scripts/render_dendrite.py from a rerun that
# reproduces the archived run's terminal tip exactly (illustration only). Right: what changes sigma*.
fig = plt.figure(figsize=(13 / 2.54, 5 / 2.54))
gi = fig.add_axes([0.0, 0.02, 0.27, 0.84])
render = plt.imread(os.path.join(FIG, "dendrite_tip_render.png"))
gi.imshow(render); gi.set_axis_off()
gi.set_title("3D tip, fp32 WebGPU", fontsize=8, pad=2)
g = fig.add_axes([0.52, 0.2, 0.34, 0.66])
ga = [("fp64 vs fp32", abs(L["precision"]["w28"]["fp64_vs_fp32"]["sigmaStar"]), None),
      ("time step /2", abs(c28["dt"]["sigmaStar"]), None),
      ("interface −10%", abs(c28["width"]["sigmaStar"]), None),
      ("grid refinement", abs(gm["measured_0265_cal06_vs_cal"]), None),
      ("anisotropy definition", abs(corr["definitionEffectCorrected"]),
       abs(L["definitionEffect"]["0.0171_e171cal_vs_w28"]["sigmaStar"])),
      ("width extrapolation", abs(fw["quadratic"]["interceptVsFitAt28"]), abs(fw["linear"]["interceptVsFitAt28"]))]
yy = np.arange(len(ga))[::-1]
lo = 0.01
for y, (lab, v, v2) in zip(yy, ga):
    if v2 is None:
        g.barh(y, v * 100 - lo, left=lo, height=0.62, color=BLUE)
        txt = f"{v * 100:.2g}%"
    else:
        g.barh(y, v * 100 - lo, left=lo, height=0.62, color=BLUE, alpha=0.35)
        g.barh(y, (v2 - v) * 100, left=v * 100, height=0.62, color="white", edgecolor=BLUE, hatch="////", lw=0.8)
        txt = f"{v * 100:.2g}–{v2 * 100:.2g}%"
    g.text(1.03, y, txt, transform=g.get_yaxis_transform(), va="center", ha="left", fontsize=8, clip_on=False)
g.axvline(sep, color=INK2, lw=1.0, ls=":")
g.text(sep * 0.85, yy[1], "KR96 PF–solv. gap", ha="right", va="center", fontsize=8, color=INK2)
g.set_yticks(yy); g.set_yticklabels([i[0] for i in ga], fontsize=8)
g.set_xscale("log"); g.set_xlim(lo, 40); g.minorticks_off(); g.grid(axis="y", visible=False)
g.set_xticks([0.01, 0.1, 1, 10]); g.set_xticklabels(["0.01", "0.1", "1", "10"], fontsize=8)
g.set_xlabel(r"change in $\sigma^*$ (%)", fontsize=8, labelpad=1)
g.set_title("Single precision is not the limiting error", loc="right", fontsize=9, fontweight="bold", pad=4)
for ext in ("pdf", "png", "tiff"):
    fig.savefig(os.path.join(FIG, f"graphical_abstract.{ext}"), dpi=300, bbox_inches=None,
                metadata={"CreationDate": None} if ext == "pdf" else None)
plt.close(fig)
print("figures written to", os.path.relpath(FIG, ROOT))
