"""Table 1 (run list) for the CMS paper, generated from paper/cms/data/ledger.json."""
import json, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
L = json.load(open(os.path.join(ROOT, "paper", "cms", "data", "ledger.json"), encoding="utf-8"))
EQ = L["equilibrium"]


def eff(raw, dx):
    m = [e for e in EQ if e["R"] == 20 and e["dx"] == dx and abs(e["epsRaw"] / raw - 1) < 1e-6]
    return m[0]["epsEff"] if m else None


GPU = {"NVIDIA L40S": "L40S", "NVIDIA RTX 5090": "RTX 5090", "Intel Arc 140V": "Arc 140V"}
LABEL = {("lattice-5arm", "base"): "A0 base", ("lattice-5arm", "domain"): "A0 domain", ("lattice-5arm", "dt"): r"A0 $\Delta t/2$",
         ("lattice-5arm", "width"): "A0 width", ("lattice-5arm", "dx"): "A0 grid",
         ("q3c-W1", "w50"): "W 5.0", ("q3c-W1", "w44"): "W 4.4", ("q3c-W1", "w40-anchor"): "W 4.0",
         ("q3c-A", "w40-anchor"): "W 4.0", ("q3c-A", "w32"): "W 3.2", ("q3c-A", "w28"): "B base",
         ("q3c-B", "domain"): "B domain", ("q3c-B", "dt"): r"B $\Delta t/2$", ("q3c-B", "width"): "B width",
         ("q3c-B", "dx"): "B grid", ("q3d-s1", "e171cal"): "C 0.0171", ("q3d-s1", "e265base"): "R 0.0265 base",
         ("q3d-s1", "e265width"): "R 0.0265 width", ("q3d-s1", "e265dx"): "R 0.0265 grid",
         ("q3d-s2", "e265cal"): "C 0.0265", ("q3d-s2", "e123cal"): "C 0.0123", ("q3d-s3", "e265cal06"): "C 0.0265 grid"}
# campaign order of Table 1: A0, W, B, R, then C by target anisotropy
ORDER = ["A0 ", "W ", "B ", "R ", "C 0.0123", "C 0.0171", "C 0.0265"]
arms = sorted((a for a in L["arms"] if a.get("ready", True)),
              key=lambda a: next(i for i, o in enumerate(ORDER) if LABEL[(a["session"], a["name"])].startswith(o)))
def eps_str(x):
    """KR96's three values to four decimals; calibrated inputs to six, as in Table 4."""
    return "%.4f" % x if any(abs(x - k) < 1e-9 for k in (0.0123, 0.0171, 0.0265)) else "%.6f" % x


rows = []
for a in arms:
    if not a.get("ready", True):
        continue
    e = eff(a["epsRaw"], a["dx"])
    d = a["dims"]
    rows.append("| %s | %s | %s | %s | %.2f | %.1f | %d×%d×%d | %.5f | %s | %s |" % (
        LABEL[(a["session"], a["name"])], GPU[a["gpu"]], eps_str(a["epsRaw"]), ("%.5f" % e) if e else "–", a["lambda"], a["dx"],
        d[0], d[1], d[2], a["dt"], f"{a['steps']:,}" if a.get("steps") else "–",
        ("%.0f" % a["wallMinutes"]) if a.get("wallMinutes") else "–"))
head = (r"| run | GPU | input $\varepsilon_4$ | $\varepsilon_\mathrm{eff}$ | $\lambda$ | $\Delta x/W_0$ | grid | "
        r"$\Delta t/\tau_0$ | steps | wall (min) |" + "\n" +
        # dash counts set the relative column widths in pandoc's docx output
        "|" + "|".join(["-" * 12, "-" * 9, "-" * 10 + ":", "-" * 9 + ":", "-" * 5 + ":", "-" * 6 + ":",
                        "-" * 15, "-" * 9 + ":", "-" * 9 + ":", "-" * 6 + ":"]) + "|")
out = head + "\n" + "\n".join(rows) + "\n"
open(os.path.join(ROOT, "paper", "cms", "data", "table1.md"), "w", encoding="utf-8").write(out)
print(out)


# ---------------------------------------------------------------- Table 5: calibrated runs against KR96 Table I
M = "\u2212"


def pct(x, sign=True):
    t = ("%+.1f%%" if sign else "%.1f%%") % (100 * x)
    return t.replace("-", M)


def bold_if(t, ok):
    return f"**{t}**" if ok else t


kr = L["kr96"]
A = {a["name"]: a for a in L["arms"] if a["session"].startswith("q3d")}
corr = L["e171calSamplingCorrected"]
t5 = [r"| $\varepsilon_\mathrm{KR}$ | $\Delta x$ | $\rho$ (cells) | $P$ | $\sigma^*$ | KR96 | $P_\mathrm{ref}$ | "
      r"$\sigma^*_\mathrm{ref}$ | $e_P$ | $e_\sigma$ | $B_P$ | $B_\sigma$ |",
      "|:--------|-----:|-----:|------:|-------:|:-----|------:|------:|------:|------:|------:|------:|"]
def rows_for(label, dx, cells, P, sig, row, comps):
    """Two rows (PF, solv.) for one run; comps = [(errs, budgets, bold)] in that order."""
    out = []
    for (ref, pk, sk), (e, bud, bold) in zip((("PF", "pfP", "pfSigma"), ("solv.", "solvP", "solvSigma")), comps):
        lead = (f"| {label} | {dx:.1f} | {cells:.1f} | {P:.4f} | {sig:.5f} |" if ref == "PF" else "| | | | | |")
        out.append(lead + f" {ref} | {kr[row][pk]:g} | {kr[row][sk]:g} | {pct(e['P'])} | {pct(e['sigmaStar'])} | "
                   f"{bold_if(pct(bud['P'], False), bold)} | {bold_if(pct(bud['sigmaStar'], False), bold)} |")
    return out


def ok(b):
    return b["P"] <= 0.1 and b["sigmaStar"] <= 0.1


e123, e171, e265, e265f = A["e123cal"], A["e171cal"], A["e265cal"], A["e265cal06"]
# bold = accepted and not superseded; the recorded 0.0171 row passes the PF budget only because its drift is
# under-measured by aliased sampling (Section 3.4), so it is not bold and the estimate follows it directly
t5 += rows_for("0.0123", 0.8, e123["rhoCells"], e123["P"], e123["sigmaStar"], "0.0123",
               [(e123["errPF"], e123["budgetPF"], e123["acceptedPF"]), (e123["errSolv"], e123["budgetSolv"], e123["acceptedSolv"])])
t5 += rows_for("0.0171\u00a0(aliased)", 0.8, e171["rhoCells"], e171["P"], e171["sigmaStar"], "0.0171",
               [(e171["errPF"], e171["budgetPF"], False), (e171["errSolv"], e171["budgetSolv"], False)])
cells_c = e171["rhoCells"] / (1 + corr["rhoBias"])  # radius at the cycle average
t5 += rows_for("0.0171\u00a0(est.)", 0.8, cells_c, corr["P"], corr["sigmaStar"], "0.0171",
               [(corr["errPF"], corr["budgetPF_corrected_w28Drift"], ok(corr["budgetPF_corrected_w28Drift"])),
                (corr["errSolv"], corr["budgetSolv_corrected_w28Drift"], ok(corr["budgetSolv_corrected_w28Drift"]))])
for a in (e265, e265f):
    t5 += rows_for("0.0265", a["dx"], a["rhoCells"], a["P"], a["sigmaStar"], "0.0265",
                   [(a["errPF"], a["budgetPF"], a["acceptedPF"]), (a["errSolv"], a["budgetSolv"], a["acceptedSolv"])])
out5 = "\n".join(t5) + "\n"
open(os.path.join(ROOT, "paper", "cms", "data", "table5.md"), "w", encoding="utf-8").write(out5)
