import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({
    "savefig.dpi": 250, "savefig.bbox": "tight",
    "font.family": "serif", "font.serif": ["cmr10", "DejaVu Serif"], "mathtext.fontset": "cm",
    "axes.formatter.use_mathtext": True, "axes.unicode_minus": False,
    "font.size": 14, "axes.labelsize": 15, "legend.fontsize": 11.5, "xtick.labelsize": 13, "ytick.labelsize": 13,
    "legend.frameon": False, "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.5,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True, "ytick.right": True, "lines.linewidth": 2.0,
})
H100 = 1e5 / 3.0856775814913673e22
d = np.load("ligo.npz"); f = d["f"]
hc = lambda f, h2o: np.sqrt(3 / (2 * np.pi**2)) * H100 * np.sqrt(h2o) / f
BLUE, VERM, GREEN, GREY = "#0072B2", "#D55E00", "#009E73", "0.45"

fig, axes = plt.subplots(1, 3, figsize=(19, 6), layout="constrained", gridspec_kw=dict(width_ratios=[1.15, 0.7, 1.15]))
ax = axes[0]
ax.loglog(f, d["hc_n"], color=GREY, label=r"noise $\sqrt{f\,S_n(f)}$ (one detector)")
ax.loglog(f, d["h0_2"], color=BLUE, label=r"coherent: monochromatic $h_0$, H1+L1, 1 yr, SNR $=1$")
ax.loglog(f, hc(f, d["pli"]), color="k", lw=2.4, label=r"stochastic: PLI as $h_c(f)$, H1$\times$L1, 1 yr, SNR $=1$")
ax.set_xlim(10, 3000); ax.set_ylim(1e-28, 1e-20)
ax.set_xlabel(r"$f$ [Hz]"); ax.set_ylabel("dimensionless strain")
ax.legend(loc="upper right", fontsize=11)
ax = axes[1]
ax.semilogx(f, d["gamma"], color=VERM)
ax.axhline(0, color="k", lw=0.6)
ax.set_xlim(10, 3000); ax.set_ylim(-1, 1)
ax.set_xlabel(r"$f$ [Hz]"); ax.set_ylabel(r"overlap reduction $\gamma_{\rm HL}(f)$")
ax.text(0.95, 0.92, "H1 - L1\n3000 km apart", transform=ax.transAxes, ha="right", va="top", fontsize=12)
ax = axes[2]
ax.loglog(f, d["Om1"], color=GREY, label=r"one-detector noise $\Omega_n=10\pi^2f^3S_n/3H_{100}^2$")
ax.loglog(f, d["Oeff"], color=VERM, lw=1.2, label=r"H1$\times$L1 noise $\Omega_n/|\gamma|$")
ax.loglog(f, d["pli"], color="k", lw=2.6, label=r"PLI, H1$\times$L1, 1 yr, SNR $=1$")
ax.loglog(f, d["Om_coh"], color=BLUE, label=r"coherent $h_0$ converted to $h^2\Omega$")
ax.set_xlim(10, 3000); ax.set_ylim(1e-16, 1)
ax.set_xlabel(r"$f$ [Hz]"); ax.set_ylabel(r"$h^2\Omega_{\rm GW}(f)$")
ax.legend(loc="upper left", fontsize=11)
for i, ax in enumerate(axes):
    ax.text(0.03, 0.04, f"({chr(97 + i)})", transform=ax.transAxes, fontsize=15)
fig.suptitle("Advanced LIGO design sensitivity (LIGO-T1800044-v5): coherent source vs stochastic background", fontsize=16)
fig.savefig("/home/nahue/cosmolattice/runs/figures_for_presentation/fig5_ligo_coherent_vs_pli.png")
fig.savefig("/home/nahue/cosmolattice/runs/figures_for_presentation/fig5_ligo_coherent_vs_pli.pdf")
