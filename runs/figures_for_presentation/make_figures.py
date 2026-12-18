"""Four summary figures for a presentation (run from cosmolattice/runs).

Inputs: state.pkl, written by running the code of attractor_runs.ipynb with the q=128 point of the
q-scan replaced by its N=128 run (qscan_T_k4/q128_N128); the q=128 N=64 run is read directly.
Usage (from cosmolattice/runs, conda env cosmolattice):
  jupyter nbconvert --to script attractor_runs.ipynb --output-dir /tmp --output nb
  sed -e 's|^QSCAN = {q: f"qscan_T_k4/q{q}" for q in (8, 128, 2048)}|QSCAN = {8: "qscan_T_k4/q8", 128: "qscan_T_k4/q128_N128", 2048: "qscan_T_k4/q2048"}|' \
      -e 's/^get_ipython.*$//' /tmp/nb.py > /tmp/nb_n128.py
  python figures_for_presentation/state.py /tmp/nb_n128.py /tmp/state.pkl     # ~1 min
  python figures_for_presentation/make_figures.py /tmp/state.pkl
"""
import os, sys, pickle
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S = pickle.load(open(sys.argv[1], "rb"))
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)

plt.rcParams.update({
    "savefig.dpi": 250, "savefig.bbox": "tight",
    "font.family": "serif", "font.serif": ["cmr10", "DejaVu Serif"], "mathtext.fontset": "cm",
    "axes.formatter.use_mathtext": True, "axes.unicode_minus": False,
    "font.size": 14, "axes.labelsize": 15, "axes.titlesize": 14, "legend.fontsize": 11.5,
    "xtick.labelsize": 13, "ytick.labelsize": 13, "legend.frameon": False,
    "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.5, "axes.linewidth": 0.9,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True,
    "lines.linewidth": 2.0,
})
OKABE_ITO = {"E2": "#0072B2", "T2": "#D55E00", "E4": "#009E73", "T4": "#CC79A7"}
NEFF = 1.7e-6
H100 = S["H100"]


def run_style(name):
    key = ("T" if name.startswith("T") else "E") + ("4" if "k=4" in name else "2")
    return dict(color=OKABE_ITO[key], ls="--" if "kappa" in name else "-")


def panel_labels(axes, x=0.03, y=0.96):
    for i, ax in enumerate(np.ravel(axes)):
        ax.text(x, y, f"({chr(97 + i)})", transform=ax.transAxes, ha="left", va="top", fontsize=15)


def h_c(f, h2o):
    return np.sqrt(3 / (2 * np.pi**2)) * H100 * np.sqrt(h2o) / f


def save(fig, name):
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(HERE, f"{name}.{ext}"))
    plt.close(fig)


def neff(ax, x):
    ax.axhline(NEFF, color="k", lw=1.2, ls="-.")
    ax.text(x, NEFF * 1.8, r"$\Delta N_{\rm eff}$ bound", fontsize=12)


tex = lambda n: S["RUN_TEX"].get(n, n)
PROD = S["PRODUCTION"]
QS = list(S["QSCAN"])
QN, QC = S["QNAME"], S["QCOL"]
REF = S["REF"]
REF_LAB = r"$q=4\times10^4$ (UV-unresolved)"

# ---------------------------------------------------------------------------------------------
# Fig. 1: GW production during preheating and the background today, benchmark runs
fig, axes = plt.subplots(1, 2, figsize=(15, 6), layout="constrained", gridspec_kw=dict(width_ratios=[1, 1.25]))
ax = axes[0]
for n in PROD:
    t, r = S["gw_t"][n]; m = t > 0
    ax.semilogy(t[m], r[m], **run_style(n), label=tex(n))
ax.set_xlabel(r"program time $\tilde t$"); ax.set_ylabel(r"$\rho_{\rm GW}/\rho_{\rm tot}$")
ax.set_ylim(1e-9, 1e-3)
ax.legend(loc="lower right", fontsize=11)
ax = axes[1]
for n in PROD:
    f, h2o = S["sig"][n]
    ax.loglog(f, h2o, **run_style(n), label=tex(n))
neff(ax, 1.3e7)
ax.set_xlim(1e7, 2e10); ax.set_ylim(1e-15, 1e-4)
ax.set_xlabel(r"$f$ today [Hz]"); ax.set_ylabel(r"$h^2\Omega_{\rm GW}(f)$ today")
ax.text(0.97, 0.04, "solid: $\\kappa=1$, dashed: deformed\ninstant radiation domination after the run",
        transform=ax.transAxes, ha="right", va="bottom", fontsize=11.5)
panel_labels(axes)
save(fig, "fig1_gw_background_benchmarks")

# ---------------------------------------------------------------------------------------------
# Fig. 2: q-scan, T-model k=4, kappa=1
fig, axes = plt.subplots(2, 2, figsize=(15, 11), layout="constrained")
ax = axes[0, 0]
for j, q in enumerate(QS):
    ax.plot(S["kgrid"][q], S["mu"][q], color=QC[q], label=rf"$q={q}$")
    kir, kny = S["lattice"][q]
    y = -0.02 - 0.018 * j
    ax.plot([kir, kny], [y, y], color=QC[q], lw=5, solid_capstyle="butt")
ax.axhline(0, c="k", lw=0.6)
ax.set_xscale("log"); ax.set_xlim(0.1, 40); ax.set_ylim(-0.08, 0.27)
ax.set_xlabel(r"$\kappa=k/\omega_*$"); ax.set_ylabel(r"Floquet exponent $\mu_\kappa$")
ax.text(0.12, -0.072, r"lattice range $[k_{\rm IR},k_{\rm Nyq}]$", fontsize=11.5)
ax.legend(loc="upper right")

ax = axes[0, 1]
for q in QS:
    b = S["S_gw"][QN[q]]; m = b[:, 1] > 0
    ax.loglog(b[m, 0], b[m, 1], color=QC[q], label=rf"$q={q}$")
for kk, s in [(2.4, r"$\kappa_1$"), (4.6, r"$\kappa_2$")]:
    ax.axvline(kk, color="0.5", lw=0.8, ls=":")
    ax.text(kk * 1.04, 2e-4, s, fontsize=13, color="0.3")
for q in QS[1:]:
    khb = 8.5 * (q / 100) ** 0.54
    ax.axvline(khb, color=QC[q], lw=0.8, ls=":")
    ax.text(khb * 1.04, 2e-4, r"$\kappa_{\rm hb}$", fontsize=13, color=QC[q])
ax.set_xlim(0.2, 60); ax.set_ylim(1e-10, 1e-3)
ax.set_xlabel(r"$\kappa=k/\omega_*$"); ax.set_ylabel(r"$\Omega_{\rm GW}(\kappa)$, end of run")
ax.legend(loc="lower left")

ax = axes[1, 0]
qq = np.geomspace(1, 1e5, 200)
ax.fill_between(qq, 8.4e-7 * (qq / 100) ** -0.42, 5.9e-6 * (qq / 100) ** -0.56, color="0.5", alpha=0.2, lw=0,
                label=r"Figueroa & Torrenti fit, $\Omega_{\rm GW}(\kappa_{1,2})$")
qh = qq[qq > 60]
ax.fill_between(qh, 8.4e-7 * (qh / 100) ** -0.68, 4.2e-6 * (qh / 100) ** -0.94, facecolor="none", edgecolor="0.4",
                hatch="///", lw=0, label=r"Figueroa & Torrenti fit, $\Omega_{\rm GW}(\kappa_{\rm hb})$")
ax.axvspan(5000, 1e5, color="0.88", lw=0); ax.text(6e3, 4e-5, "beyond\nFT's range", fontsize=11.5)
meas = S["meas"]
for q in QS:
    ax.loglog(q, meas[q]["ir"][1], "o", ms=11, color=QC[q])
    if q > 60:
        ax.loglog(q, meas[q]["hb"][1], "s", ms=11, mfc="none", mec=QC[q], mew=2.2, alpha=0.35 if S["uv_limited"][q] else 1)
        if S["uv_limited"][q]:
            ax.annotate("UV-limited", (q, meas[q]["hb"][1]), xytext=(10, -16), textcoords="offset points", fontsize=11.5)
ax.loglog(S["Q_REF"], S["meas_ref"]["ir"][1], "o", ms=11, color="0.5", alpha=0.6)
ax.annotate("unresolved", (S["Q_REF"], S["meas_ref"]["ir"][1]), xytext=(-40, -22), textcoords="offset points", fontsize=11.5)
ax.plot([], [], "o", color="0.3", ms=9, label=r"lattice, IR peak ($1<\kappa<6$)")
ax.plot([], [], "s", mfc="none", mec="0.3", mew=2, ms=9, label="lattice, hunchback peak")
ax.set_xlim(2, 1e5); ax.set_ylim(1e-8, 1e-4)
ax.set_xlabel(r"resonance parameter $q=g^2/\lambda_\phi$"); ax.set_ylabel(r"peak $\Omega_{\rm GW}$, end of run")
ax.legend(loc="lower left", fontsize=11)

ax = axes[1, 1]
for n in S["names"]:
    f, h2o = S["sig8"][n]
    ax.loglog(f, h2o, color=S["col"][n], ls=S["sty"][n], label=REF_LAB if n == REF else S["lab"][n])
neff(ax, 1.3e7)
ax.set_xlim(1e7, 2e10); ax.set_ylim(1e-15, 1e-4)
ax.set_xlabel(r"$f$ today [Hz]"); ax.set_ylabel(r"$h^2\Omega_{\rm GW}(f)$ today")
ax.legend(loc="lower left")
panel_labels(axes)
fig.suptitle(r"T-model, $k=4$, $\kappa=1$: scan of the resonance parameter ($q=128$ at $N=128$, others $N=64$)", fontsize=16)
save(fig, "fig2_qscan_T_k4")

# ---------------------------------------------------------------------------------------------
# Fig. 3: detectability with the resonant cavity of arXiv:2203.15668 (R = 5 m, L = 1 m, B0 = 5 T, Q = 1e5)
allsig = {**{n: S["sig"][n] for n in PROD}, **{QN[q]: S["sig8"][QN[q]] for q in QS}}
style = {**{n: run_style(n) for n in PROD}, **{QN[q]: dict(color=QC[q], ls="-") for q in QS}}
labels = {**{n: tex(n) for n in PROD}, **{QN[q]: rf"T, $k=4$, $\kappa=1$, $q={q}$" for q in QS}}
for n in PROD:   # the q = 4e4 deformed run is part of PROD; mark it unresolved
    if n == REF:
        labels[n] = tex(n) + " (UV-unres.)"
fd, hdet = S["hdet"]
fig, axes = plt.subplots(1, 2, figsize=(16, 6.6), layout="constrained")
ax = axes[0]
ax.loglog(fd, hdet, color="0.45", lw=0.4, zorder=1)
ax.text(1.5e6, 2e-25, r"$h_{\rm det}$: $P_{\rm sig}=10^{-14}$ W," + "\nmonochromatic GW (paper)", fontsize=12, color="0.3")
for n, (f, h2o) in allsig.items():
    ax.loglog(f, h_c(f, h2o), **style[n], label=labels[n], zorder=3)
ax.set_xlim(1e5, 2e10); ax.set_ylim(1e-38, 1e-22)
ax.set_xlabel(r"$f$ [Hz]"); ax.set_ylabel(r"strain: $h_c(f)$ of the background, $h_{\rm det}$")
ax.legend(loc="lower left", fontsize=10.5, ncol=2)
ax = axes[1]
h2o_det = (2 * np.pi**2 / 3) * (fd * hdet / H100) ** 2
ax.loglog(fd, h2o_det, color="#56B4E9", lw=0.4, zorder=1)
ax.plot([], [], color="#56B4E9", lw=2, label=r"$h_{\rm det}$ as $h^2\Omega$ (no noise, no stochastic penalty)")
ax.loglog(S["f_pli"], S["pli_a"], color="k", lw=2.2, ls="--", label=r"PLI, paper's $10^{-14}$ W criterion")
ax.loglog(S["f_pli"], S["pli_b"], color="k", lw=2.6, label=r"PLI, thermal noise ($T=1$ K, 2 cavities, 1 yr)")
for n, (f, h2o) in allsig.items():
    ax.loglog(f, h2o, **style[n], lw=1.6, zorder=3)
neff(ax, 1.3e7)
ax.set_xlim(1e7, 2e10); ax.set_ylim(1e-20, 1e14)
ax.set_xlabel(r"$f$ today [Hz]"); ax.set_ylabel(r"$h^2\Omega_{\rm GW}(f)$")
ax.legend(loc="center left", fontsize=11, bbox_to_anchor=(0.0, 0.62))
panel_labels(axes)
fig.suptitle(r"Resonant EM cavity (arXiv:2203.15668: $R=5$ m, $L=1$ m, $B_0=5$ T, $Q=10^5$) vs preheating backgrounds", fontsize=16)
save(fig, "fig3_cavity_detectability")

# ---------------------------------------------------------------------------------------------
# Fig. 4: resolution check, q = 128, N = 64 vs N = 128 (same kIR = 0.5, dt = 0.01)
def load_gw(d):
    blocks, cur = [], []
    with open(os.path.join(d, "spectra_energy_gws.txt")) as fh:
        for line in fh:
            if line.startswith("#") or ":" in line:
                continue
            if line.strip():
                cur.append([float(x) for x in line.split()])
            elif cur:
                blocks.append(np.array(cur)); cur = []
    if cur:
        blocks.append(np.array(cur))
    gw = np.loadtxt(os.path.join(d, "average_energies_gws.txt"))
    cons = np.loadtxt(os.path.join(d, "average_energy_conservation.txt"))
    return blocks[-1], gw, cons

RES = {r"$N=64$": ("qscan_T_k4/q128", "#F0A06E", 16), r"$N=128$": ("qscan_T_k4/q128_N128", "#7F3300", 32)}
fig, axes = plt.subplots(1, 2, figsize=(15, 6), layout="constrained")
khb = 8.5 * 1.28 ** 0.54
for n, (d, c, kny) in RES.items():
    b, gw, cons = load_gw(os.path.join(BASE, d))
    m = b[:, 1] > 0
    axes[0].loglog(b[m, 0], b[m, 1], color=c, lw=2.4, label=n)
    axes[0].axvline(kny, color=c, ls=":", lw=1.4)
    axes[0].text(kny * 1.05, 3e-11, rf"$k_{{\rm Nyq}}$, {n}", rotation=90, fontsize=11.5, va="bottom")
    late = gw[:, 0] > 150
    m = gw[:, 0] > 0
    axes[1].semilogy(gw[m, 0], gw[m, 1], color=c, lw=2.2,
                     label=rf"$\rho_{{\rm GW}}/\rho$, {n} (mean $z>150$: ${gw[late, 1].mean() * 1e5:.1f}\times10^{{-5}}$)")
    axes[1].semilogy(cons[1:, 0], np.abs(cons[1:, 1]), color=c, lw=1, ls="--", label=rf"Friedmann violation, {n}")
ax = axes[0]
ax.fill_between([2.0, 5.2], 8.4e-7 * 1.28 ** -0.42, 5.9e-6 * 1.28 ** -0.56, color="0.5", alpha=0.2, lw=0, label=r"FT fit, $\kappa_{1,2}$")
ax.fill_between([0.8 * khb, 1.25 * khb], 8.4e-7 * 1.28 ** -0.68, 4.2e-6 * 1.28 ** -0.94, facecolor="none", edgecolor="0.4",
                hatch="///", lw=0, label=r"FT fit, $\kappa_{\rm hb}$")
ax.set_xlim(0.4, 60); ax.set_ylim(1e-11, 5e-5)
ax.set_xlabel(r"$\kappa=k/\omega_*$"); ax.set_ylabel(r"$\Omega_{\rm GW}(\kappa)$ at $z=300$")
ax.legend(loc="lower left")
ax = axes[1]
ax.set_xlabel(r"$z=\omega_*\eta$"); ax.set_ylim(1e-8, 1e-2)
ax.legend(loc="lower right", fontsize=11)
panel_labels(axes)
fig.suptitle(r"Resolution check, $q=128$: $N=64$ vs $N=128$ ($k_{\rm IR}=0.5\,\omega_*$, $dt=0.01$)", fontsize=16)
save(fig, "fig4_resolution_q128")
print("saved to", HERE)
