import nbformat as nbf

nb = nbf.v4.new_notebook()
md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
cells = []

cells.append(md(r"""# Preheating in $\alpha$-attractor models: CosmoLattice runs

Secs. 1–5: one lattice run for each new model, $k=2$ (below). Sec. 6: the rest of the benchmark set of `notes/inflation_models.tex`. Sec. 7: comparison of the GW backgrounds with the sensitivity of resonant electromagnetic cavities (arXiv:2203.15668). Sec. 8: scan of the resonance parameter $q$ in the T-model with $k=4$, $\kappa=1$.

| Run | Model | Parameters | Daughter coupling |
|---|---|---|---|
| `E_starobinsky_gw` | `attractorE` (E-model) | $\alpha=1$, $k=2$, $\kappa=1$ (Starobinsky), $N_*=50$, $\lambda=1.89\times10^{-10}$ | $g=4.5\times10^{-3}$, $q_0\simeq10^4$ |
| `T_k2_a1_gw` | `attractorT` (T-model) | $\alpha=1$, $k=2$, $\kappa=1$, $N_*=50$, $\lambda=2.08\times10^{-10}$ | $g=1.7\times10^{-3}$, $q_0\simeq10^4$ |

Both runs start at the end of inflation ($\varepsilon_H=1$), with GWs on. Interaction: $\tfrac12 g^2\varphi^2\chi^2$, with $q_0=g^2\Phi_i^2/(4m^2)$.
Lattice: $N=64$, $k_{\rm IR}=0.5\,\omega_*$, $dt=0.01$, $\tilde t_{\max}=300$.

**Program units** (see `notes/implementation_report.tex`): $\tilde\varphi=\varphi/M_P$, $\omega_*=m_\varphi$ (for $k=2$), time $\tilde t=\omega_* t$ (since $\alpha_t=0$ for $k=2$).
Energy densities are in units of $M_P^2\omega_*^2$. Spectra use `PS_type = 1`, i.e. $\Delta_f(k)=\frac{k^3}{2\pi^2}\,|f_k|^2$ (power per $\ln k$).
The GW spectrum is $\Omega_{\rm GW}(k)\equiv\frac{1}{\rho_{\rm tot}}\frac{d\rho_{\rm GW}}{d\ln k}$, evaluated at the time of the simulation, with no redshifting to today."""))

cells.append(code(r"""import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib import cm, colors

# LaTeX-like typesetting with mathtext (Computer Modern), no TeX installation needed
plt.rcParams.update({
    "figure.dpi": 110, "savefig.dpi": 300, "savefig.bbox": "tight",
    "font.family": "serif", "font.serif": ["cmr10", "DejaVu Serif"], "mathtext.fontset": "cm",
    "axes.formatter.use_mathtext": True, "axes.unicode_minus": False,
    "font.size": 11, "axes.labelsize": 12, "axes.titlesize": 11.5, "legend.fontsize": 9.5,
    "xtick.labelsize": 10, "ytick.labelsize": 10, "legend.frameon": False,
    "axes.grid": True, "grid.alpha": 0.25, "grid.linewidth": 0.5, "axes.linewidth": 0.8,
    "xtick.direction": "in", "ytick.direction": "in", "xtick.top": True,
    "lines.linewidth": 1.4,
})

BASE = os.path.abspath(".")  # notebook lives in cosmolattice/runs
RUNS = {
    "E-model (Starobinsky), g=4.5e-3": os.path.join(BASE, "E_starobinsky_gw"),
    "T-model k=2, g=1.7e-3": os.path.join(BASE, "T_k2_a1_gw"),
}


def load_table(path):
    # CosmoLattice average_*.txt: header line starting with '#', whitespace separated.
    with open(path) as f:
        header = f.readline().lstrip("#").split()
    data = np.loadtxt(path, comments="#", ndmin=2)
    return {h: data[:, i] for i, h in enumerate(header)}


def load_spectra(path, times_path):
    # spectra_*.txt: one header line, then one block per output time separated by blank lines.
    # Columns: k, value(s)..., multiplicity.
    blocks, cur = [], []
    with open(path) as f:
        f.readline()
        for line in f:
            if line.strip():
                cur.append([float(x) for x in line.split()])
            elif cur:
                blocks.append(np.array(cur)); cur = []
    if cur:
        blocks.append(np.array(cur))
    times = np.loadtxt(times_path, comments="#", ndmin=1)
    n = min(len(blocks), len(times))
    return times[:n], blocks[:n]


def load_run(d):
    r = {}
    r["E"] = load_table(os.path.join(d, "average_energies.txt"))
    r["GW"] = load_table(os.path.join(d, "average_energies_gws.txt"))
    r["a"] = load_table(os.path.join(d, "average_scale_factor.txt"))
    r["cons"] = load_table(os.path.join(d, "average_energy_conservation.txt"))
    r["phi"] = load_table(os.path.join(d, "average_scalar_0.txt"))
    r["chi"] = load_table(os.path.join(d, "average_scalar_1.txt"))
    st = os.path.join(d, "average_spectra_times.txt")
    r["t_s"], r["S_phi"] = load_spectra(os.path.join(d, "spectra_scalar_0.txt"), st)
    _, r["S_chi"] = load_spectra(os.path.join(d, "spectra_scalar_1.txt"), st)
    _, r["S_gw"] = load_spectra(os.path.join(d, "spectra_energy_gws.txt"), st)
    return r


data = {name: load_run(d) for name, d in RUNS.items()}

# Legend names in LaTeX, and one fixed style per run used in every figure:
# colour = (model, k) [Okabe-Ito, colour-blind safe], dashed = deformed (kappa != 1)
RUN_TEX = {
    "E-model (Starobinsky), g=4.5e-3": r"E-model, $k=2$ (Starobinsky), $g=4.5\times10^{-3}$",
    "T-model k=2, g=1.7e-3": r"T-model, $k=2$, $g=1.7\times10^{-3}$",
    "E k=2 Starobinsky": r"E, $k=2$, $\kappa=1$ (Starobinsky)",
    "T k=2": r"T, $k=2$, $\kappa=1$",
    "E k=2 kappa=0.9999": r"E, $k=2$, $\kappa=0.9999$",
    "T k=2 kappa=0.9999": r"T, $k=2$, $\kappa=0.9999$",
    "E k=4": r"E, $k=4$, $\kappa=1$",
    "E k=4 kappa=0.99999": r"E, $k=4$, $\kappa=0.99999$",
    "T k=4 kappa=0.99999": r"T, $k=4$, $\kappa=0.99999$",
    "E k=6 g, q0=10 (no resonance)": r"E, $k=6$, $q_0=10$ (no resonance)",
    "E k=6 g=0 (self-resonance only)": r"E, $k=6$, $g=0$ (self-resonance only)",
}
OKABE_ITO = {"E2": "#0072B2", "T2": "#D55E00", "E4": "#009E73", "T4": "#CC79A7"}


def tex(name):
    return RUN_TEX.get(name, name)


def run_style(name):
    if "k=6" in name:
        return dict(color="0.4", ls=":" if "g=0" in name else "-.")
    key = ("T" if name.startswith("T") else "E") + ("4" if "k=4" in name else "2")
    return dict(color=OKABE_ITO[key], ls="--" if "kappa" in name else "-")


def panel_labels(axes, x=0.02, y=0.97, ha="left"):
    for i, ax in enumerate(np.ravel(axes)):
        ax.text(x, y, f"({chr(97 + i)})", transform=ax.transAxes, ha=ha, va="top", fontsize=12)
for name, r in data.items():
    print(f"{name}: t_max = {r['E']['t'][-1]:.1f}, a_final = {r['a']['a'][-1]:.2f}, "
          f"{len(r['t_s'])} spectra, final rho_GW/rho = {r['GW']['rhoGW_over_rho'][-1]:.2e}")"""))

cells.append(md("## 1. Homogeneous inflaton, daughter variance and scale factor"))
cells.append(code(r"""fig, axes = plt.subplots(len(data), 2, figsize=(12, 3.6 * len(data)), squeeze=False)
for row, (name, r) in zip(axes, data.items()):
    ax = row[0]
    ax.plot(r["phi"]["t"], r["phi"]["<phi>"], lw=0.8, label=r"$\langle\tilde\varphi\rangle$")
    ax.plot(r["phi"]["t"], r["phi"]["rms(phi)"], lw=1.2, label=r"rms$(\tilde\varphi)$")
    ax.set_xlabel(r"$\tilde t$"); ax.set_ylabel(r"$\varphi/M_P$"); ax.set_title(tex(name)); ax.legend()
    ax = row[1]
    ax.semilogy(r["chi"]["t"], r["chi"]["rms(phi)"], label=r"rms$(\tilde\chi)$")
    ax.semilogy(r["phi"]["t"], r["phi"]["rms(phi)"], label=r"rms$(\tilde\varphi)$")
    ax2 = ax.twinx(); ax2.grid(False)
    ax2.plot(r["a"]["t"], r["a"]["a"], "k--", lw=1, label="a")
    ax2.set_ylabel(r"scale factor $a$")
    ax.set_xlabel(r"$\tilde t$"); ax.set_ylabel(r"rms of $\tilde\varphi$, $\tilde\chi$"); ax.legend(loc="lower right")
fig.tight_layout()"""))

cells.append(md(r"""## 2. Energy densities

Components from `average_energies.txt`: kinetic, gradient and potential energy of the inflaton $\varphi$ and the daughter $\chi$, the interaction $\tfrac12 g^2\varphi^2\chi^2$, and GWs from `average_energies_gws.txt`.
Left: energy fractions $\rho_i/\rho_{\rm tot}$. Right: absolute densities multiplied by $a^3$, so that a matter-like ($w=0$) component is flat."""))
cells.append(code(r"""COMP = [
    (r"$\varphi$ kinetic", "E^kin_scal0"),
    (r"$\varphi$ gradient", "E^grad_scal0"),
    (r"$\varphi$ potential", "Vpot_term_0"),
    (r"$\chi$ kinetic", "E^kin_scal1"),
    (r"$\chi$ gradient", "E^grad_scal1"),
    (r"interaction $g^2\varphi^2\chi^2/2$", "Vpot_term_1"),
]

fig, axes = plt.subplots(len(data), 2, figsize=(13, 4 * len(data)), squeeze=False)
for row, (name, r) in zip(axes, data.items()):
    E, GW = r["E"], r["GW"]
    t, tot = E["t"], E["E_tot"]
    a3 = np.interp(t, r["a"]["t"], r["a"]["a"]) ** 3
    for lab, key in COMP:
        row[0].semilogy(t, np.abs(E[key]) / tot, label=lab)
        row[1].semilogy(t, np.abs(E[key]) * a3, label=lab)
    m = GW["t"] > 0
    row[0].semilogy(GW["t"][m], GW["rhoGW_over_rho"][m], "k-o", ms=3, label="GW")
    a3gw = np.interp(GW["t"][m], r["a"]["t"], r["a"]["a"]) ** 3
    row[1].semilogy(GW["t"][m], GW["rhoGW"][m] * a3gw, "k-o", ms=3, label="GW")
    row[1].semilogy(t, tot * a3, "k:", lw=1.5, label="total")
    row[0].set_ylim(1e-14, 2); row[0].set_ylabel(r"$\rho_i/\rho_{\rm tot}$")
    row[1].set_ylabel(r"$a^3\rho_i$  [$M_P^2\omega_*^2$]")
    for ax in row:
        ax.set_xlabel(r"$\tilde t$"); ax.set_title(tex(name))
    row[0].legend(fontsize=8, ncol=2, loc="lower right")
fig.tight_layout()"""))

cells.append(md(r"""### Equation of state and energy conservation
$w=p/\rho$ with $p = \rho_{\rm kin}-\rho_{\rm grad}/3-V$ (scalar fields only). The Friedmann-constraint violation from `average_energy_conservation.txt` checks the run's accuracy."""))
cells.append(code(r"""fig, axes = plt.subplots(1, 2, figsize=(13, 3.8))
for name, r in data.items():
    E = r["E"]
    kin = E["E^kin_scal0"] + E["E^kin_scal1"]
    grad = E["E^grad_scal0"] + E["E^grad_scal1"]
    V = E["Vpot_term_0"] + E["Vpot_term_1"]
    w = (kin - grad / 3 - V) / E["E_tot"]
    # running average over ~one oscillation period (2 pi in program time)
    dt = E["t"][1] - E["t"][0]
    nwin = max(1, int(round(2 * np.pi / dt)))
    wavg = np.convolve(w, np.ones(nwin) / nwin, mode="valid")  # drop the edges where the window is incomplete
    tavg = E["t"][nwin // 2: nwin // 2 + len(wavg)]
    axes[0].plot(tavg, wavg, label=tex(name), **run_style(name))
    c = r["cons"]
    axes[1].semilogy(c["t"][1:], np.abs(c["rel_diff_friedmann"][1:]), label=tex(name), **run_style(name))
axes[0].axhline(0, c="gray", ls=":"); axes[0].axhline(1 / 3, c="gray", ls="--")
axes[0].text(2, 0.34, "radiation", fontsize=9, color="gray"); axes[0].text(2, 0.01, "matter", fontsize=9, color="gray")
axes[0].set_xlabel(r"$\tilde t$"); axes[0].set_ylabel(r"$\langle w\rangle$ (period-averaged)"); axes[0].legend(fontsize=9)
axes[1].set_xlabel(r"$\tilde t$"); axes[1].set_ylabel(r"Friedmann constraint violation"); axes[1].legend(fontsize=9)
fig.tight_layout()"""))

cells.append(md(r"""## 3. Field spectra
$\Delta_{\tilde f}(k)$ of the inflaton and the daughter field at each output time (every $\Delta\tilde t=10$); the colour shows time. $k$ is comoving, in units of $\omega_*$."""))
cells.append(code(r"""def plot_spectra(key, ylabel, col=1):
    fig, axes = plt.subplots(1, len(data), figsize=(6.5 * len(data), 4.2), squeeze=False)
    for ax, (name, r) in zip(axes[0], data.items()):
        ts, blocks = r["t_s"], r[key]
        norm = colors.Normalize(ts.min(), ts.max())
        vmax = max(b[:, col].max() for b in blocks)
        for t, b in zip(ts, blocks):
            k, v = b[:, 0], b[:, col]
            m = v > 0
            ax.loglog(k[m], v[m], color=cm.viridis(norm(t)), lw=1)
        ax.set_ylim(vmax * 1e-16, vmax * 5)  # the t=0 spectra drop to ~1e-40 above kCutOff
        ax.axvline(np.sqrt(3) * 64 * 0.5 / 2, c="r", ls=":", lw=1)  # k_max of the lattice
        ax.set_xlabel(r"$k/\omega_*$"); ax.set_ylabel(ylabel); ax.set_title(tex(name))
        fig.colorbar(cm.ScalarMappable(norm=norm, cmap="viridis"), ax=ax, label=r"$\tilde t$")
    fig.tight_layout()

plot_spectra("S_phi", r"$\Delta_{\tilde\varphi}(k)$  (inflaton)")
plot_spectra("S_chi", r"$\Delta_{\tilde\chi}(k)$  (daughter)")"""))

cells.append(md("Conjugate-momentum spectra $\\Delta_{\\tilde\\pi}(k)$ (third column of the spectra files):"))
cells.append(code(r"""plot_spectra("S_phi", r"$\Delta_{\tilde\pi_\varphi}(k)$  (inflaton momentum)", col=2)
plot_spectra("S_chi", r"$\Delta_{\tilde\pi_\chi}(k)$  (daughter momentum)", col=2)"""))

cells.append(md(r"""## 4. Gravitational-wave spectrum
$\Omega_{\rm GW}(k,\tilde t)=\frac{1}{\rho_{\rm tot}}\frac{d\rho_{\rm GW}}{d\ln k}$ at each output time; its integral over $\ln k$ is the GW energy fraction plotted in Sec. 2."""))
cells.append(code(r"""plot_spectra("S_gw", r"$\Omega_{\rm GW}(k)$")"""))

cells.append(md("### Final spectra: E-model vs T-model"))
cells.append(code(r"""fig, axes = plt.subplots(1, 3, figsize=(16, 4.2))
for name, r in data.items():
    for ax, key, lab in zip(axes, ["S_phi", "S_chi", "S_gw"],
                            [r"$\Delta_{\tilde\varphi}$", r"$\Delta_{\tilde\chi}$", r"$\Omega_{\rm GW}$"]):
        b = r[key][-1]; m = b[:, 1] > 0
        ax.loglog(b[m, 0], b[m, 1], label=tex(name) + rf", $\tilde t={r['t_s'][-1]:.0f}$", **run_style(name))
        ax.set_xlabel(r"$k/\omega_*$"); ax.set_ylabel(lab)
axes[0].set_title("inflaton"); axes[1].set_title("daughter"); axes[2].set_title("GWs")
axes[2].legend(fontsize=8)
fig.tight_layout()"""))

cells.append(md(r"""## 5. Cosmological redshifting: frequency and spectrum today

Following Figueroa & Torrenti, *Gravitational wave production from preheating: parameter dependence*, JCAP 10 (2017) 057, [arXiv:1707.04533](https://arxiv.org/abs/1707.04533), Sec. 2.1, Eqs. (2.16)–(2.18).
GWs decouple once produced, so after the end of production $t_{\rm f}$ the mode $k$ simply redshifts. With $t_{\rm i}$ the start of the simulation (end of inflation, $a_{\rm i}=1$), $t_{\rm RD}$ the onset of radiation domination (RD), and $t_o$ today:

**Frequency today** (Eq. 2.17, first line):
$$
f=\frac{a_{\rm i}}{a_o}\frac{k}{2\pi}
=\epsilon_{\rm i}^{1/4}\left(\frac{g_{s,o}}{g_{s,\rm RD}}\right)^{1/3}\left(\frac{g_o}{g_{\rm RD}}\right)^{-1/4}\left(\frac{\rho_o}{\rho_{\rm i}}\right)^{1/4}\frac{k}{2\pi},
\qquad
\epsilon_{\rm i}\equiv\left(\frac{a_{\rm i}}{a_{\rm RD}}\right)^{1-3w}.
$$

**Amplitude today** (Eq. 2.18, first line):
$$
h^2\Omega_{\rm GW}(f)=h^2\Omega_{\rm rad}\left(\frac{a_{\rm f}}{a_{\rm RD}}\right)^{1-3w}\left(\frac{g_{s,o}}{g_{s,\rm RD}}\right)^{4/3}\left(\frac{g_{\rm RD}}{g_o}\right)\Omega_{\rm GW}^{(\rm f)}(k).
$$

**Implementation choices**
- $k$ is comoving with $a_{\rm i}=1$: $k\,[{\rm GeV}]=\tilde k\,\omega_*$. Also $\rho_{\rm i}=\tilde E_{\rm tot}(0)\,M_P^2\omega_*^2$ and $\omega_*=\sqrt{\lambda_k}\,M_P\,x_i^{(k-2)/2}$, as in the model headers (for $k=2$: $\omega_*=m_\varphi$).
- For a non-constant $w$ the factors $(a/a_{\rm RD})^{1-3w}$ become $\exp[-\int(1-3w)\,d\ln a]$. The integral from $a_{\rm i}$ to $a_{\rm f}$ is computed **from the lattice $w(t)$**.
- After the run, the universe is assumed to take $N_{\rm post}=\ln(a_{\rm RD}/a_{\rm f})$ more $e$-folds with constant $w_{\rm post}$ before becoming RD. The default is $N_{\rm post}=0$ (instant RD after the run). This is an **upper bound** on frequency and amplitude, because $w\approx0.24<1/3$ at the end of the runs; set $N_{\rm post}>0$ to see the suppression.
- Constants: $\rho_o=\frac{\pi^2}{30}g_oT_0^4=3.36\times10^{-15}\,{\rm eV}^4$ ($T_0=2.7255$ K, $g_o=3.36$, $g_{s,o}=3.91$), $h^2\Omega_{\rm rad}=4.15\times10^{-5}$ (consistent with this $\rho_o$), $g_{\rm RD}=g_{s,\rm RD}=106.75$ (SM).
- Note: the paper's numerical shortcut "$f\simeq\epsilon_{\rm i}^{1/4}(k/\rho_{\rm i}^{1/4})\times8\cdot10^9$ Hz" is a factor $2\pi$ below what its own first line gives: with $\rho_o=2\cdot10^{-15}$ eV$^4$ one gets $\rho_o^{1/4}/(2\pi)=5.1\times10^{10}$ Hz. We use the exact first line, which reproduces the standard $f\simeq4\times10^{10}\,(k/\rho_{\rm i}^{1/4})$ Hz of Dufaux et al. (2007) for $\epsilon_{\rm i}=1$."""))

cells.append(code(r"""# --- Constants -------------------------------------------------------------
MP = 2.435e18                        # reduced Planck mass [GeV]
GEV_TO_HZ = 1.519267e24 / (2 * np.pi)  # k[GeV] -> k/(2 pi) [Hz]  (1 GeV/hbar = 1.519e24 s^-1)
T0_GEV = 2.7255 * 8.617333e-14         # CMB temperature today [GeV]
G_O, GS_O = 3.36, 3.91                 # relativistic / entropic d.o.f. today
G_RD = GS_RD = 106.75                  # d.o.f. at the onset of RD (SM)
RHO_O = np.pi**2 / 30 * G_O * T0_GEV**4  # radiation energy density today [GeV^4]
H2_OMEGA_RAD = 4.15e-5

# --- Expansion after the simulation until RD (assumption) ---------------------
N_POST = 0.0     # e-folds between the end of the run and the onset of RD (0 = instant RD: upper bound)
W_POST = 1 / 3   # equation of state in that phase (irrelevant if N_POST = 0)


def read_params(d):
    p = {}
    with open(os.path.join(d, "run.in")) as f:
        for line in f:
            line = line.split("#")[0].strip()
            if "=" in line:
                key, val = [s.strip() for s in line.split("=", 1)]
                p[key] = val.split()
    return p


def omega_star(d):
    # Same rescaling as models/attractorE.h and models/attractorT.h
    p = read_params(d)
    lam, alpha_att, k = float(p["lambda"][0]), float(p.get("alphaAtt", ["1"])[0]), float(p.get("k", ["2"])[0])
    b = np.sqrt(2 / (3 * alpha_att)); c = b / 2
    coef = b if os.path.basename(d).startswith("E_") else c   # run folders are named E_* / T_*
    lam_k = k * 0.75 * lam * coef**k
    xi = abs(float(p["initial_amplitudes"][0])) / MP
    return np.sqrt(lam_k) * MP * xi ** ((k - 2) / 2)


def expansion_integral(r):
    # I(t) = int_{a_i}^{a(t)} (1 - 3w) dln a from the lattice energies (scalar fields; GWs are negligible)
    E = r["E"]
    kin = E["E^kin_scal0"] + E["E^kin_scal1"]
    grad = E["E^grad_scal0"] + E["E^grad_scal1"]
    V = E["Vpot_term_0"] + E["Vpot_term_1"]
    w = (kin - grad / 3 - V) / E["E_tot"]
    lna = np.log(np.interp(E["t"], r["a"]["t"], r["a"]["a"]))
    I = np.concatenate([[0], np.cumsum(0.5 * (2 - 3 * (w[1:] + w[:-1])) * np.diff(lna))])
    return E["t"], I


def gw_today(name, idx=-1):
    # Return f [Hz], h^2 Omega_GW today for spectrum number idx (production assumed to end at that time).
    r, d = data[name], RUNS[name]
    ws = omega_star(d)
    rho_i = r["E"]["E_tot"][0] * MP**2 * ws**2                    # GeV^4
    t, I = expansion_integral(r)
    t_f = r["t_s"][idx]
    I_f = np.interp(t_f, t, I)                                       # int_i^f (1-3w) dln a
    I_post = (1 - 3 * W_POST) * N_POST                               # int_f^RD (1-3w) dln a
    eps_i = np.exp(-(I_f + I_post))                                  # (a_i/a_RD)^(1-3w)
    eps_f = np.exp(-I_post)                                          # (a_f/a_RD)^(1-3w)
    b = r["S_gw"][idx]
    k_gev = b[:, 0] * ws
    f = eps_i**0.25 * (GS_O / GS_RD)**(1/3) * (G_O / G_RD)**(-1/4) * (RHO_O / rho_i)**0.25 * k_gev * GEV_TO_HZ
    h2omega = H2_OMEGA_RAD * eps_f * (GS_O / GS_RD)**(4/3) * (G_RD / G_O) * b[:, 1]
    info = dict(omega_star=ws, rho_i=rho_i, eps_i=eps_i, eps_f=eps_f, t_f=t_f,
                f_per_k=f[0] / b[0, 0], a_f=np.interp(t_f, r["a"]["t"], r["a"]["a"]))
    return f, h2omega, info


for name in data:
    f, h2o, info = gw_today(name)
    m = h2o > 0
    ip = np.argmax(h2o)
    print(f"{name}:\n  omega_* = {info['omega_star']:.3e} GeV, rho_i^(1/4) = {info['rho_i']**0.25:.3e} GeV, "
          f"t_f = {info['t_f']:.0f}, a_f = {info['a_f']:.2f}\n"
          f"  eps_i = (a_i/a_RD)^(1-3w) = {info['eps_i']:.3f},  (a_f/a_RD)^(1-3w) = {info['eps_f']:.3f}\n"
          f"  f/k_tilde = {info['f_per_k']:.3e} Hz,  peak: f_p = {f[ip]:.2e} Hz, h^2 Omega_GW(f_p) = {h2o[ip]:.2e}")"""))

cells.append(md(r"""### GW spectrum today: time evolution
Each curve is the spectrum at one output time, redshifted to today as if production stopped at that time. The $k\to f$ map changes slightly with $t_{\rm f}$ through $\epsilon_{\rm i}$."""))
cells.append(code(r"""fig, axes = plt.subplots(1, len(data), figsize=(6.5 * len(data), 4.2), squeeze=False)
for ax, name in zip(axes[0], data):
    ts = data[name]["t_s"]
    norm = colors.Normalize(ts.min(), ts.max())
    vmax = 0
    for i, t in enumerate(ts):
        f, h2o, _ = gw_today(name, i)
        m = h2o > 0
        ax.loglog(f[m], h2o[m], color=cm.viridis(norm(t)), lw=1)
        vmax = max(vmax, h2o.max())
    ax.set_ylim(vmax * 1e-16, vmax * 5)
    ax.set_xlabel(r"$f$ today [Hz]"); ax.set_ylabel(r"$h^2\Omega_{\rm GW}(f)$ today"); ax.set_title(tex(name))
    fig.colorbar(cm.ScalarMappable(norm=norm, cmap="viridis"), ax=ax, label=r"$\tilde t_{\rm f}$")
fig.tight_layout()"""))

cells.append(md(r"""### Final spectra today: E-model vs T-model
Final ($\tilde t_{\rm f}=290$) field spectra versus the frequency today of the corresponding comoving mode, and the GW spectrum today, $h^2\Omega_{\rm GW}(f)$. The dashed curves show the effect of an extra matter-dominated phase of $N_{\rm post}=2$ $e$-folds before RD.
The vertical dotted lines mark $k_{\max}$ of the lattice: the region near it is not converged (see the notes below)."""))
cells.append(code(r"""fig, axes = plt.subplots(1, 3, figsize=(17, 4.4))
kmax_tilde = np.sqrt(3) * 64 * 0.5 / 2
for j, name in enumerate(data):
    r = data[name]
    col = run_style(name)["color"]
    f, h2o, info = gw_today(name)
    fk = info["f_per_k"]                                  # Hz per unit k_tilde (same map for all fields)
    for ax, key, lab in zip(axes[:2], ["S_phi", "S_chi"], [r"$\Delta_{\tilde\varphi}$", r"$\Delta_{\tilde\chi}$"]):
        b = r[key][-1]; m = b[:, 1] > 0
        ax.loglog(b[m, 0] * fk, b[m, 1], col, label=tex(name))
        ax.set_ylabel(lab + "  (final)")
    m = h2o > 0
    axes[2].loglog(f[m], h2o[m], col, label=tex(name) + r", $N_{\rm post}=0$")
    # sensitivity to a matter-dominated phase after the run (w=0, 2 e-folds)
    N_save, W_save = N_POST, W_POST
    N_POST, W_POST = 2.0, 0.0
    f2, h2o2, _ = gw_today(name)
    N_POST, W_POST = N_save, W_save
    axes[2].loglog(f2[m], h2o2[m], col, ls="--", lw=1, label=tex(name) + r", $N_{\rm post}=2$, $w=0$")
    for ax in axes:
        ax.axvline(kmax_tilde * fk, c=col, ls=":", lw=1)
for ax in axes:
    ax.set_xlabel(r"$f$ today [Hz]")
axes[0].set_title("inflaton"); axes[1].set_title("daughter"); axes[2].set_title(r"GWs today: $h^2\Omega_{\rm GW}(f)$")
axes[0].legend(fontsize=8); axes[2].legend(fontsize=7)
fig.tight_layout()"""))

cells.append(md(r"""## 6. Benchmark set of `notes/inflation_models.tex`

Preheating runs of the remaining benchmark points (`runs/run_preheating_batch.sh`, outputs in `runs/benchmarks/<name>/`), with the same lattice as above ($N=64$, $k_{\rm IR}=0.5\,\omega_*$, `kCutOff = 20`, GWs on) and $g=2\sqrt{q_0}\,\omega_*/\varphi_i$:

| Points | $q_0$ | $dt$ | $\tilde t_{\max}$ | Status |
|---|---|---|---|---|
| E, T $k=2$ ($\kappa=1$: Secs. 1–5; $\kappa=0.9999$: here) | $10^4$ | 0.01 | 300 | run |
| E $k=4$, deformed E/T $k=4$ ($\kappa=0.99999$) | $10^4$ | 0.005 | 300 | run |
| E/T $k=6$, $k=10$ (5 points) | — | — | — | **not run**, see below |

**Why $dt=0.005$ for $k=4$.** $q$ is constant for $k=4$, so $\chi$ oscillates at $\simeq2\sqrt{q}=200$ in program time for the whole run; $dt=0.01$ sits at the leapfrog limit $\omega\,dt=2$, and the Friedmann violation grew to $4\times10^{-2}$ (`benchmarks/E_k4_a1_dt0p01`). With $dt=0.005$ it is $\lesssim9\times10^{-3}$, decreasing as $dt^2$.

**Why no $k\ge6$.** For the paper's $\alpha=1$–5 neither channel fragments the condensate in lattice-accessible time:
- self-resonance ($g=0$, `benchmarks/selfres_E_k6_a1`, $k_{\rm IR}=0.05$): no growth of fluctuations to $a\simeq34$;
- $g$ with $q_0=10$ (`benchmarks/E_k6_a1_q10_kIR0p5`): $\chi$ never grows. The real oscillation period near the end of inflation is $\simeq20$ program-time units instead of $2\pi$, so $q_{\rm eff}$ is far below the estimate, and only $\tilde k\lesssim0.5$ is unstable. A single-mode Floquet scan on that background gives a growth of $n_k$ of only $10^3$–$10^5$ by $\tilde t=150$ for $g$ up to $100\times$ larger, which would need $dt\sim10^{-4}$.

Both runs are included below as $k=6$ references: $w$ stays at the condensate value $(k-2)/(k+2)=1/2$."""))
cells.append(code(r"""BENCH = {
    "E k=2 kappa=0.9999": "benchmarks/E_k2_a1_kappa0p9999",
    "T k=2 kappa=0.9999": "benchmarks/T_k2_a1_kappa0p9999",
    "E k=4": "benchmarks/E_k4_a1",
    "E k=4 kappa=0.99999": "benchmarks/E_k4_a1_kappa0p99999",
    "T k=4 kappa=0.99999": "benchmarks/T_k4_a1_kappa0p99999",
    "E k=6 g, q0=10 (no resonance)": "benchmarks/E_k6_a1_q10_kIR0p5",
    "E k=6 g=0 (self-resonance only)": "benchmarks/selfres_E_k6_a1",
}
REFERENCE = {"E k=2 Starobinsky": "E_starobinsky_gw", "T k=2": "T_k2_a1_gw"}
ALL = {**REFERENCE, **BENCH}
for name, d in BENCH.items():
    RUNS[name] = os.path.join(BASE, d)
    data[name] = load_run(RUNS[name])
for name, d in REFERENCE.items():                 # same runs as Secs. 1-5, under short names
    RUNS[name] = os.path.join(BASE, d)
    data[name] = load_run(RUNS[name])
PRODUCTION = [n for n in ALL if "k=6" not in n]   # runs with preheating


def w_of_t(r):
    E = r["E"]
    kin = E["E^kin_scal0"] + E["E^kin_scal1"]
    grad = E["E^grad_scal0"] + E["E^grad_scal1"]
    V = E["Vpot_term_0"] + E["Vpot_term_1"]
    return E["t"], (kin - grad / 3 - V) / E["E_tot"]


def running_mean(t, y, width):
    n = max(1, int(round(width / (t[1] - t[0]))))
    return t[n // 2: n // 2 + len(y) - n + 1], np.convolve(y, np.ones(n) / n, mode="valid")


rows = []
for name in ALL:
    r = data[name]; p = read_params(RUNS[name]); E = r["E"]
    t, w = w_of_t(r); m = t > t[-1] - 20
    chi = (E["E^kin_scal1"] + E["E^grad_scal1"]) / E["E_tot"]
    rows.append((name, p["k"][0], p["kappa"][0], p["alphaAtt"][0], p["g"][0], p["dt"][0],
                 f"{t[-1]:.0f}", f"{r['a']['a'][-1]:.1f}", f"{w[m].mean():.3f}", f"{chi[m].mean():.2f}",
                 f"{r['GW']['rhoGW_over_rho'][-1]:.1e}", f"{np.abs(r['cons']['rel_diff_friedmann']).max():.1e}"))
hdr = ("run", "k", "kappa", "alphaAtt", "g", "dt", "t_end", "a_end", "<w> last 20", "chi frac", "rhoGW/rho", "max Friedmann viol.")
widths = [max(len(str(x[i])) for x in rows + [hdr]) for i in range(len(hdr))]
for row in [hdr] + rows:
    print("  ".join(str(v).ljust(wd) for v, wd in zip(row, widths)))"""))

cells.append(md(r"""### Equation of state, energy transfer and accuracy
$w$ averaged over a window of 20 program-time units (longer than the oscillation period of all runs), against $\ln a$; fraction of the energy in $\chi$ (kinetic + gradient); Friedmann-constraint violation."""))
cells.append(code(r"""fig, axes = plt.subplots(1, 3, figsize=(16, 5.2), layout="constrained")
for name in ALL:
    r = data[name]; st = run_style(name)
    t, w = w_of_t(r)
    tw, wm = running_mean(t, w, 20)
    lna = lambda tt: np.log(np.interp(tt, r["a"]["t"], r["a"]["a"]))
    axes[0].plot(lna(tw), wm, label=tex(name), **st)
    E = r["E"]
    tc, cm_ = running_mean(t, (E["E^kin_scal1"] + E["E^grad_scal1"]) / E["E_tot"], 20)
    axes[1].plot(lna(tc), cm_, **st)
    c = r["cons"]
    axes[2].semilogy(lna(c["t"][1:]), np.abs(c["rel_diff_friedmann"][1:]), lw=1, **st)
for y, lab in [(0, "matter"), (1 / 3, "radiation"), (0.5, r"$\varphi^6$ condensate")]:
    axes[0].axhline(y, c="gray", ls=":", lw=1)
    axes[0].text(0.98, y + 0.01, lab, color="gray", fontsize=9, ha="right", va="bottom",
                 transform=axes[0].get_yaxis_transform())
axes[0].set_ylabel(r"$\langle w\rangle$"); axes[1].set_ylabel(r"$\rho_\chi/\rho_{\rm tot}$")
axes[2].set_ylabel(r"Friedmann constraint violation")
for ax in axes:
    ax.set_xlabel(r"$\ln a$")
panel_labels(axes)
fig.legend(loc="outside lower center", ncol=3)"""))

cells.append(md(r"""### Final field and GW spectra (at the end of each run)
$k$ in units of each run's $\omega_*$; the dotted line is $k_{\max}$ of the lattice."""))
cells.append(code(r"""fig, axes = plt.subplots(1, 3, figsize=(16, 5), layout="constrained")
for name in PRODUCTION:
    r = data[name]
    for ax, key in zip(axes, ["S_phi", "S_chi", "S_gw"]):
        b = r[key][-1]; m = b[:, 1] > 0
        ax.loglog(b[m, 0], b[m, 1], label=tex(name) + rf", $\tilde t={r['t_s'][-1]:.0f}$", **run_style(name))
for ax, lab in zip(axes, [r"$\Delta_{\tilde\varphi}$", r"$\Delta_{\tilde\chi}$", r"$\Omega_{\rm GW}$"]):
    ax.axvline(kmax_tilde, c="r", ls=":", lw=1); ax.set_xlabel(r"$k/\omega_*$"); ax.set_ylabel(lab)
axes[0].set_title(r"inflaton $\varphi$"); axes[1].set_title(r"daughter $\chi$"); axes[2].set_title("GWs")
panel_labels(axes)
handles, labels = axes[0].get_legend_handles_labels()
fig.legend(handles, labels, loc="outside lower center", ncol=4)"""))

cells.append(md(r"""### GW spectra today
Redshifted as in Sec. 5 (instant RD after each run, $N_{\rm post}=0$). For $k=4$ this is close to exact, since $w\simeq1/3$ during and after the run; for $k=2$ it is an upper bound.
The E $k=4$ spectra are **not resolved**: they are spiky in the IR (few low-multiplicity modes, so the printed "peak" is an IR spike) and have a second bump near $k_{\max}$. Only the order of magnitude, $h^2\Omega_{\rm GW}\sim10^{-12}$–$10^{-11}$, is meaningful. The two E $k=4$ curves overlap in all plots."""))
cells.append(code(r"""fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
for name in PRODUCTION:
    f, h2o, info = gw_today(name)
    m = h2o > 0
    ip = np.argmax(h2o)
    ax.loglog(f[m], h2o[m], label=tex(name), **run_style(name))
    print(f"{name:22s} omega_* = {info['omega_star']:.2e} GeV, eps_i = {info['eps_i']:.3f}, "
          f"peak f = {f[ip]:.2e} Hz, h^2 Omega_GW = {h2o[ip]:.1e}")
ax.set_xlabel(r"$f$ today [Hz]"); ax.set_ylabel(r"$h^2\Omega_{\rm GW}(f)$ today")
ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5))"""))

cells.append(md(r"""### Summary
- **Deformation:** the $\kappa\neq1$ runs reproduce the undeformed ones: $w$ and the $\chi$ fraction to $\sim1\%$, $\rho_{\rm GW}/\rho$ within $\sim25\%$. The deformation changes the plateau ($n_s$, $r$, initial conditions), not the minimum where preheating happens.
- **$k=2$:** $w\simeq0.23$–0.24 after backreaction and slowly decreasing (massive inflaton quanta), $\rho_{\rm GW}/\rho\sim10^{-4}$.
- **$k=4$:** $w\simeq1/3$ independently of fragmentation. In the E-models the condensate is still mostly intact at $\tilde t=300$ ($\chi$ holds $\sim20\%$); the T-model transfers $\sim50\%$ and has $\sim6\times$ more GWs. $\rho_{\rm GW}/\rho\sim10^{-6}$–$10^{-5}$.
- **$k\ge6$ at $\alpha=1$–5:** no fragmentation, $w$ stays at $(k-2)/(k+2)$. The "fragmentation drives $w\to1/3$" result needs strong self-resonance (small $\alpha$) and is not reached for these benchmarks."""))

cells.append(md(r"""## 7. Comparison with resonant electromagnetic cavities

Following Herman, Lehoucq & Fűzfa, *Electromagnetic antennas for the resonant detection of the stochastic gravitational wave background*, [arXiv:2203.15668](https://arxiv.org/abs/2203.15668) (source in `papers/arXiv-2203.15668v4`).

**Detector.** A cylindrical cavity (radius $R$, length $L$, quality factor $Q$) is threaded by a static transverse field $\vec B^{(0)}=B_0\vec e_x$. A GW induces a field $\vec B^{(1)}$ through the inverse Gertsenshtein effect. The observable is the energy change at **first order** in $h$, $\Delta\mathcal E\simeq\mu_0^{-1}\int_V\vec B^{(0)}\cdot\vec B^{(1)}dV$, and its rms time derivative, the induced power. Only the radial modes $(k,1,0)$ survive the volume integral. Each obeys a damped, driven oscillator equation with resonant wavenumber $\alpha_k$.

**RMS impulse response** (rms power for a monochromatic $h_+=\sin\omega t$, GW along the cavity axis), Eqs. (RIR) and (S) of the paper:
$$
P_{\rm RIR}(\omega)=\frac{7\sqrt2\,c}{3\mu_0}\pi^2B_0^2\,\omega^2\left|\sin\frac{\omega L}{2c}\right|\mathcal S,
\qquad
\mathcal S=\sum_k\frac{I_k^2}{\sqrt{(\alpha_k^2c^2-\omega^2)^2+\left(\frac{\alpha_k\omega c}{2Q}\right)^2}},
\qquad I_k=\int_0^R\mathcal R_{k1}(r)\,dr .
$$
The factor $7/6$ relative to the TT-gauge source of Herman et al. (2021) comes from the transformation to the proper detector frame.

**Implementation choices**
- Solid (TM) cavity: $\mathcal R_{k1}(r)=J_1(\alpha_kr)$ with $\alpha_k=j_{1,k}/R$, so that $I_k=[1-J_0(j_{1,k})]/\alpha_k$ and the resonances sit at $f_k=c\,j_{1,k}/(2\pi R)$. The paper does not give the normalization of $\mathcal R_{k1}$. With this choice the next cell **reproduces Fig. 2 of the paper** (resonances at 36.6, 67, 97, 127, 157 MHz; $h_{\rm det}\approx2\times10^{-24}$ at $10^5$ Hz; $\approx10^{-32}$ above 50 MHz).
- The paper's benchmark: $B_0=5$ T, $L=1$ m, $R=5$ m, and a detection threshold on the rms induced power of $P_{\rm det}=10^{-14}$ W. The paper sums only the first 5 modes (Fig. 2); here all modes up to well above the signal band are kept. $Q$ is not stated in the final text; we take $Q=10^5$ (the value in the source's commented-out text, typical of axion haloscopes).
- **Detectable strain** (the paper's dashed curve): $h_{\rm det}(f)=P_{\rm det}/P_{\rm RIR}(f)$, the amplitude of a monochromatic wave that gives $P_{\rm det}$.

**Signal.** The stochastic background of Secs. 5–6 is turned into the characteristic strain (Maggiore's conventions, $S_h=\frac{3H_0^2}{4\pi^2}\frac{\Omega_{\rm GW}}{f^3}$ as in Eq. (toy) of the paper, $h_c^2=2fS_h$):
$$
h_c(f)=\sqrt{\frac{3}{2\pi^2}}\,\frac{H_{100}\sqrt{h^2\Omega_{\rm GW}(f)}}{f}\simeq1.26\times10^{-18}\left(\frac{1\,{\rm Hz}}{f}\right)\sqrt{h^2\Omega_{\rm GW}(f)} ,
$$
with $H_{100}=100$ km/s/Mpc. A unit band in $\ln f$ has $\langle h_+^2\rangle=h_c^2/2$, i.e. it acts as a monochromatic $h_+$ of amplitude $h_c$. So $h_c(f)$ can be compared directly with $h_{\rm det}(f)$ (this is what the paper does in Fig. 2). The integrated version of the paper's Eq. (RMSestim) is
$$
\mathcal P_{\rm RMS}^2\simeq\int_0^\infty P_{\rm RIR}^2(f)\,h_c^2(f)\,d\ln f=\int_0^\infty P_{\rm RIR}^2(f)\,2S_h(f)\,df ,
$$
and the signal is "detectable" in the paper's sense if $\mathcal P_{\rm RMS}>P_{\rm det}$. $2P_{\rm RIR}^2S_h$ is the PSD of the induced power (paper's Fig. 3).

The lattice spectra today (Sec. 5, instant RD after the run, $N_{\rm post}=0$, i.e. an upper bound) are interpolated log-log between the lattice bins and set to zero outside the lattice range $[k_{\rm IR},k_{\max}]$. The resonances have relative half-width $1/(4Q)=2.5\times10^{-6}$, so the frequency grid is refined around each of them before integrating."""))

cells.append(code(r"""from scipy.special import jn_zeros, j0

C_LIGHT = 2.99792458e8                    # m/s
MU0 = 4e-7 * np.pi                        # T m / A
H100 = 1e5 / 3.0856775814913673e22        # 100 km/s/Mpc in s^-1
P_DET = 1e-14                             # detectable rms induced power [W] (paper's assumption)
trapz = getattr(np, "trapezoid", None) or np.trapz


def make_cavity(R=5.0, L=1.0, B0=5.0, Q=1e5, f_max=2e10, n_modes=None):
    # Radial modes (k,1,0) of a solid cylindrical cavity: alpha_k = j_{1,k}/R, R_k1(r) = J_1(alpha_k r).
    # By default keep all modes below f_max (j_{1,k} ~ pi (k + 1/4)).
    if n_modes is None:
        n_modes = int(2 * f_max * R / C_LIGHT) + 2
    alpha = jn_zeros(1, n_modes) / R
    I = (1 - j0(alpha * R)) / alpha                       # I_k = int_0^R J_1(alpha_k r) dr  [m]
    return dict(R=R, L=L, B0=B0, Q=Q, alpha=alpha, I=I, f_res=alpha * C_LIGHT / (2 * np.pi))


def p_rir(f, cav, chunk=500):
    # RMS induced power [W] for a monochromatic GW of unit amplitude along the cavity axis, Eqs. (RIR), (S)
    f = np.atleast_1d(np.asarray(f, float))
    a, I, Q = cav["alpha"], cav["I"], cav["Q"]
    S = np.empty_like(f)
    for i in range(0, len(f), chunk):
        w = 2 * np.pi * f[i:i + chunk, None]
        S[i:i + chunk] = (I**2 / np.sqrt((a**2 * C_LIGHT**2 - w**2)**2 + (a * w * C_LIGHT / (2 * Q))**2)).sum(1)
    w = 2 * np.pi * f
    return (7 * np.sqrt(2) * C_LIGHT / (3 * MU0) * np.pi**2 * cav["B0"]**2 * w**2
            * np.abs(np.sin(w * cav["L"] / (2 * C_LIGHT))) * S)


def freq_grid(cav, f_lo, f_hi, n_bg=3000, n_res=40):
    # log grid + points clustered around each resonance (relative half-width 1/(4Q)) inside [f_lo, f_hi]
    x = np.geomspace(1e-3, 1e4, n_res)
    dx = np.concatenate([-x[::-1], [0], x]) / (4 * cav["Q"])
    fr = cav["f_res"][(cav["f_res"] > f_lo) & (cav["f_res"] < f_hi)]
    g = np.concatenate([np.geomspace(f_lo, f_hi, n_bg), (fr[:, None] * (1 + dx)).ravel()])
    g = np.unique(g)
    return g[(g >= f_lo) & (g <= f_hi)]


def h_c(f, h2omega):
    # characteristic strain of a stochastic background with h^2 Omega_GW(f)
    return np.sqrt(3 / (2 * np.pi**2)) * H100 * np.sqrt(h2omega) / f


def interp_loglog(x, xp, yp):
    out = np.zeros_like(x)
    m = (x >= xp[0]) & (x <= xp[-1])
    out[m] = np.exp(np.interp(np.log(x[m]), np.log(xp), np.log(yp)))
    return out


# Check against Fig. 2 of the paper (B0 = 5 T, L = 1 m, R = 5 m, first 5 modes, P_det = 1e-14 W)
cav_fig2 = make_cavity(n_modes=5)
print("resonances [MHz]:", np.round(cav_fig2["f_res"] / 1e6, 1))
for f0, h_paper in [(1e5, "~1e-24"), (1e7, "~2e-30"), (5e7, "~1e-32"), (4.5e8, "~1e-32")]:
    print(f"f = {f0:.1e} Hz: h_det = {P_DET / p_rir(f0, cav_fig2)[0]:.1e}   (Fig. 2: {h_paper})")"""))

cells.append(md(r"""### Characteristic strain of the preheating background vs the detectable strain
(a) Check of the implementation: $h_{\rm det}(f)$ of the paper's cavity with its first 5 modes, against values read off the paper's Fig. 2.
(b) $h_c(f)$ today for each preheating run of Secs. 5–6 (final spectra, $N_{\rm post}=0$; colour = model and $k$, dashed = deformed $\kappa$). Dark grey: $h_{\rm det}(f)$ of the paper's cavity ($R=5$ m) with all modes. Light grey: a smaller cavity, $R=7$ cm, whose fundamental mode sits at the peak of the $k=2$ spectra ($\simeq2.6$ GHz).
The narrow downward spikes are the cavity resonances ($Q=10^5$); the upward spikes at $f=nc/L$ are the zeros of $\sin(\omega L/2c)$."""))

cells.append(code(r"""sig = {}
for name in PRODUCTION:
    f, h2o, _ = gw_today(name)
    m = h2o > 0
    sig[name] = (f[m], h2o[m])
F_SIG_MAX = max(s[0][-1] for s in sig.values())
F_SIG_MIN = min(s[0][0] for s in sig.values())

cav_paper = make_cavity(R=5.0, f_max=3 * F_SIG_MAX)
R_TUNED = 0.07
cav_tuned = make_cavity(R=R_TUNED, f_max=3 * F_SIG_MAX)

fig, axes = plt.subplots(1, 2, figsize=(15, 6.8), layout="constrained", gridspec_kw=dict(width_ratios=[1, 1.35]))

# (a) validation: the paper's Fig. 2 cavity (5 modes) and values read off that figure
ax = axes[0]
fv = np.unique(np.concatenate([np.geomspace(1e5, 1e9, 4000), cav_fig2["f_res"]]))
ax.loglog(fv, P_DET / p_rir(fv, cav_fig2), color="k", lw=0.9, label=r"this notebook, Eqs. (RIR), (S)")
ax.loglog([1e5, 1e7, 5e7, 4.5e8], [1e-24, 2e-30, 1e-32, 1e-32], "o", mfc="none", mec="#D55E00", ms=9, mew=1.5,
          label="read off Fig. 2 of 2203.15668")
ax.set_xlim(1e5, 1e9); ax.set_ylim(1e-38, 1e-23)
ax.set_xlabel(r"$f$ [Hz]"); ax.set_ylabel(r"detectable strain $h_{\rm det}=P_{\rm det}/P_{\rm RIR}$")
ax.set_title(r"Paper's cavity, first 5 modes: $R=5$ m, $L=1$ m, $B_0=5$ T")
ax.legend(loc="upper right")

# (b) preheating backgrounds vs the detectable strain
ax = axes[1]
fplot = np.unique(np.concatenate([np.geomspace(1e7, 3e10, 8000),
                                  cav_paper["f_res"][cav_paper["f_res"] < 3e10],
                                  cav_tuned["f_res"][cav_tuned["f_res"] < 3e10]]))
ax.loglog(fplot, P_DET / p_rir(fplot, cav_paper), color="0.45", lw=0.45, zorder=1)
ax.loglog(fplot, P_DET / p_rir(fplot, cav_tuned), color="0.7", lw=0.45, zorder=1)
ax.text(1.3e7, 4e-31, r"$h_{\rm det}$, $R=5$ m", color="0.3", fontsize=10)
ax.text(1.3e7, 4e-25, rf"$h_{{\rm det}}$, $R={R_TUNED*100:.0f}$ cm", color="0.5", fontsize=10)
for name in PRODUCTION:
    f, h2o = sig[name]
    ax.loglog(f, h_c(f, h2o), lw=2.2, label=tex(name), zorder=3, **run_style(name))
ax.set_xlim(1e7, 3e10); ax.set_ylim(1e-36, 1e-23)
ax.set_xlabel(r"$f$ today [Hz]"); ax.set_ylabel(r"$h_c(f)$, $\;h_{\rm det}(f)$")
ax.set_title(r"$B_0=5$ T, $L=1$ m, $Q=10^5$, $P_{\rm det}=10^{-14}$ W")
fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", ncol=4)
panel_labels(axes, x=0.03, y=0.06)

# h_det near the peak: median over f_peak +- 20% (it oscillates with |sin(omega L / 2c)| and has resonance spikes)
print(f"{'run':22s} {'f_min [Hz]':>10s} {'f_peak [Hz]':>11s} {'h2Omega':>8s} {'h_c':>8s} {'h_det(5 m)':>10s} {'h_c/h_det':>9s}")
for name in PRODUCTION:
    f, h2o = sig[name]
    ip = np.argmax(h2o)
    hd = np.median(P_DET / p_rir(np.linspace(0.8, 1.2, 401) * f[ip], cav_paper))
    print(f"{name:22s} {f[0]:10.2e} {f[ip]:11.2e} {h2o[ip]:8.1e} {h_c(f[ip], h2o[ip]):8.1e} {hd:10.1e} {h_c(f[ip], h2o[ip]) / hd:9.2f}")"""))

cells.append(md(r"""### Induced power: PSD and integrated rms power
First figure: PSD of the induced power, $2P_{\rm RIR}^2(f)S_h(f)=P_{\rm RIR}^2h_c^2/f$, in the paper's cavity (as in the paper's Fig. 3), one panel per model and $k$. Second figure: the integrated $\mathcal P_{\rm RMS}$ against the cavity radius, with $B_0$, $L$, $Q$ fixed (as in the paper's Fig. 5); the top axis gives the fundamental resonance of each radius. The horizontal line is the paper's threshold $P_{\rm det}=10^{-14}$ W, and the shaded region is below it. Below the radius where the fundamental mode $f_1=c\,j_{1,1}/(2\pi R)$ reaches the signal band, only the off-resonance response contributes; above it, the resonances inside the band dominate."""))

cells.append(code(r"""def p_rms_all(cav):
    # integrated rms power [W] for every run, on one grid covering all signal bands
    f = freq_grid(cav, F_SIG_MIN, F_SIG_MAX)
    P2 = p_rir(f, cav)**2
    out = {}
    for name, (fs, h2o) in sig.items():
        hc = h_c(f, interp_loglog(f, fs, h2o))
        out[name] = np.sqrt(trapz(P2 * hc**2, np.log(f)))
    return out


# PSD of the induced power: one panel per (model, k); dashed = deformed
fpsd = freq_grid(cav_paper, F_SIG_MIN, F_SIG_MAX, n_bg=6000)
P2 = p_rir(fpsd, cav_paper)**2
groups = {r"E-model, $k=2$": ["E k=2 Starobinsky", "E k=2 kappa=0.9999"],
          r"T-model, $k=2$": ["T k=2", "T k=2 kappa=0.9999"],
          r"E-model, $k=4$": ["E k=4", "E k=4 kappa=0.99999"],
          r"T-model, $k=4$": ["T k=4 kappa=0.99999"]}
fig, axes = plt.subplots(2, 2, figsize=(13, 8), sharex=True, sharey=True, layout="constrained")
for ax, (title, names) in zip(axes.ravel(), groups.items()):
    for name in names:
        fs, h2o = sig[name]
        psd = P2 * h_c(fpsd, interp_loglog(fpsd, fs, h2o))**2 / fpsd
        m = psd > 0
        st = run_style(name)
        ax.loglog(fpsd[m], psd[m], color=st["color"], lw=0.6, alpha=1 if st["ls"] == "-" else 0.6, label=tex(name))
    ax.set_title(title); ax.legend(loc="upper right", fontsize=9)
ax.set_ylim(1e-50, 1e-24)
for ax in axes[1]:
    ax.set_xlabel(r"$f$ [Hz]")
for ax in axes[:, 0]:
    ax.set_ylabel(r"$2P_{\rm RIR}^2S_h$  [W$^2$/Hz]")
panel_labels(axes, x=0.03, y=0.06)
fig.suptitle(r"PSD of the induced power in the paper's cavity: $R=5$ m, $L=1$ m, $B_0=5$ T, $Q=10^5$")

# integrated rms power against the cavity radius
radii = np.geomspace(0.01, 10, 31)
prms = {name: [] for name in PRODUCTION}
for R in radii:
    res = p_rms_all(make_cavity(R=R, f_max=3 * F_SIG_MAX))
    for name in PRODUCTION:
        prms[name].append(res[name])
fig, ax = plt.subplots(figsize=(10, 5.5), layout="constrained")
for name in PRODUCTION:
    ax.loglog(radii, prms[name], marker="o", ms=4, label=tex(name), **run_style(name))
ax.axhline(P_DET, c="k", lw=1)
ax.axhspan(1e-30, P_DET, color="0.5", alpha=0.08, lw=0)
ax.text(1.1e-2, P_DET * 2, r"$P_{\rm det}=10^{-14}$ W", fontsize=10)
ax.set_ylim(1e-23, 1e-10)
ax.set_xlabel(r"cavity radius $R$ [m]"); ax.set_ylabel(r"$\mathcal{P}_{\rm RMS}$ [W]")
J11 = jn_zeros(1, 1)[0]
sec = ax.secondary_xaxis("top", functions=(lambda R: C_LIGHT * J11 / (2 * np.pi * np.maximum(R, 1e-12)),
                                           lambda f: C_LIGHT * J11 / (2 * np.pi * np.maximum(f, 1e-12))))
sec.set_xlabel(r"fundamental resonance $f_1=c\,j_{1,1}/(2\pi R)$ [Hz]")
ax.text(0.98, 0.04, r"$L=1$ m, $B_0=5$ T, $Q=10^5$", transform=ax.transAxes, ha="right", fontsize=11)
ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5))

res_paper = p_rms_all(cav_paper)
print(f"{'run':22s} {'P_rms(R=5 m) [W]':>17s} {'/P_det':>8s} {'best R [m]':>10s} {'P_rms(best) [W]':>16s}")
for name in PRODUCTION:
    ib = np.argmax(prms[name])
    print(f"{name:22s} {res_paper[name]:17.2e} {res_paper[name] / P_DET:8.2f} {radii[ib]:10.3f} {prms[name][ib]:16.2e}")"""))

cells.append(md(r"""### Where does $\mathcal P_{\rm RMS}$ come from?
Two checks for the paper's cavity ($R=5$ m):
- **Resonances vs broadband.** Near resonance $k$, $P_{\rm RIR}^2$ is a Lorentzian of area $\int d\ln f\,P_{\rm RIR}^2\simeq\pi Q\,A_k^2I_k^4/\omega_k^4$, with $A_k=\frac{7\sqrt2c}{3\mu_0}\pi^2B_0^2\omega_k^2|\sin(\omega_kL/2c)|$. The sum of the resonance contributions alone, $\sum_k\pi Q\,A_k^2I_k^4h_c^2(f_k)/\omega_k^4$, is compared with the full integral. It also checks the integration on the refined grid.
- **Frequency range.** The frequencies below which 50% and 90% of $\mathcal P_{\rm RMS}^2$ is accumulated, compared with the signal band."""))
cells.append(code(r"""fgrid = freq_grid(cav_paper, F_SIG_MIN, F_SIG_MAX)
P2 = p_rir(fgrid, cav_paper)**2
wk = 2 * np.pi * cav_paper["f_res"]
Ak = 7 * np.sqrt(2) * C_LIGHT / (3 * MU0) * np.pi**2 * cav_paper["B0"]**2 * wk**2 * np.abs(np.sin(wk * cav_paper["L"] / (2 * C_LIGHT)))
print(f"{'run':22s} {'P_rms [W]':>10s} {'resonances only':>15s} {'f_50% [Hz]':>11s} {'f_90% [Hz]':>11s} {'signal band [Hz]':>20s}")
for name in PRODUCTION:
    fs, h2o = sig[name]
    y = P2 * h_c(fgrid, interp_loglog(fgrid, fs, h2o))**2
    cum = np.concatenate([[0], np.cumsum(0.5 * (y[1:] + y[:-1]) * np.diff(np.log(fgrid)))])
    cum /= cum[-1]
    hck = h_c(cav_paper["f_res"], interp_loglog(cav_paper["f_res"], fs, h2o))
    p_res = np.sqrt(np.sum(np.pi * cav_paper["Q"] * Ak**2 * cav_paper["I"]**4 * hck**2 / wk**4))
    print(f"{name:22s} {res_paper[name]:10.2e} {p_res:15.2e} {fgrid[np.searchsorted(cum, 0.5)]:11.2e} "
          f"{fgrid[np.searchsorted(cum, 0.9)]:11.2e} {fs[0]:9.2e} - {fs[-1]:.2e}")"""))

cells.append(md(r"""### Discussion
**Strain at the spectral peak.** The preheating backgrounds peak at $f\simeq1$–3 GHz ($k=2$) and $\simeq0.2$–0.9 GHz ($k=4$). That is above the 37–160 MHz fundamental resonances of the paper's $R=5$ m cavity, which therefore works off resonance there. Its detectable strain is then flat, $h_{\rm det}\simeq1$–$2\times10^{-32}$ ($P_{\rm RIR}\propto\omega^2\mathcal S$ with $\mathcal S\propto\omega^{-2}$, modulated by $|\sin(\omega L/2c)|$). The backgrounds have $h_c\simeq2$–$4\times10^{-32}$ ($k=2$) and $\simeq1\times10^{-32}$ (E $k=4$) at the peak, so **$h_c/h_{\rm det}\approx1$–3 for $k=2$ and $\approx0.6$–0.8 for the E-model $k=4$ runs**. The signal sits right at the paper's off-resonance threshold. (The T $k=4$ "peak" at 0.2 GHz, with $h_c/h_{\rm det}\approx7$, is in the poorly resolved IR of that spectrum; see Sec. 6.)

**Integrated rms power.** With $Q=10^5$ the cavity resonances dominate: the resonance sum alone gives $\simeq98\%$ of $\mathcal P_{\rm RMS}$. In the $R=5$ m cavity this gives $\mathcal P_{\rm RMS}\simeq1$–$3\times10^{-12}$ W for $k=2$ and T $k=4$, i.e. **100–300 times the paper's $10^{-14}$ W threshold**, and $\simeq5\times10^{-14}$ W (5 times the threshold) for the E-model $k=4$ runs. However, 90% of $\mathcal P_{\rm RMS}^2$ comes from **$f<160$ MHz** (400 MHz for E $k=4$). These are the 3–4 lowest cavity resonances, which fall on the lowest few lattice bins, $\tilde k\simeq0.5$–1, and not on the GHz peak. That part of the spectrum is the least reliable one (few modes, IR edge of the box), and the result depends on how $\Omega_{\rm GW}$ continues below $k_{\rm IR}$. A larger box (smaller $k_{\rm IR}$) is needed to make this number robust. Since the response is resonance-dominated, $\mathcal P_{\rm RMS}\propto\sqrt Q$.

**Cavity size.** $\mathcal P_{\rm RMS}$ grows with $R$, roughly as the paper's Fig. 5. It drops by orders of magnitude once the fundamental resonance $f_1=c\,j_{1,1}/(2\pi R)$ moves above the signal band ($R\lesssim0.1$ m for $f_1\gtrsim2$ GHz). A small cavity tuned to the GHz peak ($R=7$ cm, dotted curve) loses far more in volume than it gains from the resonance, so for these broadband spectra a large cavity is better. The best radii in the scan are 2–10 m (its upper end), with $\mathcal P_{\rm RMS}\simeq1$–$10\times10^{-12}$ W for $k=2$.

**Caveats**
- *Detector side.* Everything follows the paper's optimistic assumptions. The GW propagates along the cavity axis with $+$ polarization (an upper limit; an isotropic, unpolarized background gives an $\mathcal O(1)$ smaller response). $P_{\rm det}=10^{-14}$ W is assumed detectable without a noise model, and $Q=10^5$ is our choice. The PLI subsection below adds a thermal noise model: with it, the signals are about 17–20 orders of magnitude below the sensitivity. The response is **first order in $h$**: the rms of a zero-mean power fluctuation. Berlin et al. (2021), [arXiv:2112.11465](https://arxiv.org/abs/2112.11465), discard that first-order term because it averages to zero; with only the second-order signal the sensitivity is many orders of magnitude worse. The comparison above therefore shows what the sensitivity claimed in 2203.15668 would imply, not a consensus forecast.
- *Signal side.* The spectra are the UV-limited $N=64$ lattice spectra (see the notes below), redshifted with instant RD after the run (an upper bound on $f$ and $h^2\Omega_{\rm GW}$). Nothing is extrapolated outside the lattice range $[k_{\rm IR},k_{\max}]$: the causal IR tail below $\sim50$–80 MHz, where the 37 MHz fundamental mode of the $R=5$ m cavity sits, is missing."""))

cells.append(md(r"""### Power-law integrated (PLI) sensitivity curves

The comparisons above use the paper's monochromatic detectable strain and the integrated induced power. For a stochastic background, the standard figure of merit is the **power-law integrated sensitivity curve** (Thrane & Romano, [arXiv:1310.5300](https://arxiv.org/abs/1310.5300)). For every power law $h^2\Omega_{\rm GW}=A_\beta(f/f_{\rm ref})^\beta$, one finds the amplitude $A_\beta$ that just reaches the detection criterion. The PLI curve is the envelope $\max_\beta A_\beta(f/f_{\rm ref})^\beta$. Any power-law spectrum that touches it is detectable. Here $\beta\in[-10,10]$, $f_{\rm ref}=1$ GHz, and the band is $10^7$–$2\times10^{10}$ Hz, which covers all lattice spectra. The cavity is the paper's: $R=5$ m, $L=1$ m, $B_0=5$ T, $Q=10^5$. Two curves, with different assumptions:

**(a) The paper's criterion, $\mathcal P_{\rm RMS}\ge P_{\rm det}=10^{-14}$ W (no noise model).** With $h_c^2=\frac{3H_{100}^2}{2\pi^2}\frac{h^2\Omega_{\rm GW}}{f^2}$,
$$
\mathcal P_{\rm RMS}^2=\frac{3H_{100}^2}{2\pi^2}\int P_{\rm RIR}^2(f)\,\frac{h^2\Omega_{\rm GW}(f)}{f^2}\,d\ln f
\;\Rightarrow\;
A_\beta=\frac{P_{\rm det}^2}{\frac{3H_{100}^2}{2\pi^2}\int P_{\rm RIR}^2\,(f/f_{\rm ref})^\beta f^{-2}\,d\ln f}.
$$
This uses exactly the response of Sec. 7, which reproduces the paper's Fig. 2. It involves no observation time and no noise; it is what the paper's assumptions imply.

**(b) Thermal-noise-limited cross-correlation (our noise model; not in the paper).**
- **Noise source.** Each cavity mode is in thermal equilibrium at $T_{\rm cav}$. By the fluctuation–dissipation theorem, its amplitude is driven by a white Langevin force. The force is fixed by equipartition of the magnetic energy, $\frac{1}{2\mu_0}N_k\langle b_k^2\rangle=\frac12E_k$, with the quantum mean energy $E_k=hf_k\,[\bar n(f_k)+\frac12]$ and the same damping as the paper's $\mathcal S$, $\gamma_k=\omega_k/2Q$. Here $N_k=\int|\vec\psi_k|^2dV=\pi L\int_0^{j_{1,k}}\big[J_1^2(x)/x+x\,J_1'^2(x)\big]dx$ is the norm of the paper's eigenfunctions, Eqs. (psir)–(psitheta), with $C=1$. This gives $S_{F,k}=4\gamma_k\omega_k^2\mu_0E_k/N_k$.
- **Same channel as the signal.** The thermal field passes through the same readout as the signal (the paper's induced power, which weights mode $k$ by its overlap $A_k=\int\psi_{k,x}\,dA=\pi I_k$). The strain-equivalent noise PSD is therefore the noise PSD of that channel divided by its response to $h_+$:
$$
S_n(f)=\frac{\sum_kA_k^2\,S_{F,k}/|D_k|^2}{\Big|\sum_kA_k\,c^2\hat\sigma_k/(N_kD_k)\Big|^2},\qquad
D_k=\omega_k^2-\omega^2+i\gamma_k\omega,\qquad
\hat\sigma_k=\frac{7\pi B_0I_k\,\omega}{3c}\sin\frac{\omega L}{2c}.
$$
  Here $\hat\sigma_k$ is the paper's source term per unit strain, Eq. (sk10f).
- **Why the extra $1/N_k$.** The paper projects the source onto $\vec\psi_k$ without dividing by $N_k$. Its absolute response therefore depends on the arbitrary normalization $C$ of the eigenfunctions; this is why it can only be checked against its own Fig. 2. In the ratio above, $C$ cancels (signal and noise both scale as $C^0$), so $S_n$ does not depend on that choice. It also does not depend on $B_0$ through the readout, only through the coupling: $S_n\propto T_{\rm cav}/(B_0^2Q)$ near resonances.
- **Detection statistic.** Two identical, co-located, co-aligned cavities (overlap reduction function $\Gamma=1$, the same optimistic orientation as the paper), cross-correlated for $T_{\rm obs}$:
$$
{\rm SNR}^2=2T_{\rm obs}\int df\left[\frac{h^2\Omega_{\rm GW}(f)}{h^2\Omega_n(f)}\right]^2,\qquad h^2\Omega_n=\frac{4\pi^2f^3}{3H_{100}^2}S_n(f).
$$
- **Numbers assumed:** $T_{\rm cav}=1$ K (cryogenic, as in axion haloscopes), $T_{\rm obs}=1$ yr, ${\rm SNR}_{\rm th}=1$. Approximate scalings: ${\rm SNR}\propto B_0^2Q\sqrt{T_{\rm obs}}/T_{\rm cav}$, and the PLI curve scales inversely."""))

cells.append(code(r"""from scipy.special import j1
from scipy.integrate import cumulative_trapezoid

H_PLANCK, K_B = 6.62607015e-34, 1.380649e-23
T_CAV = 1.0                      # cavity temperature [K]
T_OBS = 3.15576e7                # observation time [s] (1 yr)
SNR_TH = 1.0
F_PLI = (1e7, 2e10)              # band of the PLI integrals [Hz]
F_REF = 1e9
BETAS = np.linspace(-10, 10, 201)


def mode_norms(cav):
    # N_k = int |psi_k|^2 dV for psi^r = J1(alpha r)/r cos(theta), psi^theta = -d J1(alpha r)/dr sin(theta)  (C = 1)
    jk = cav["alpha"] * cav["R"]
    x = np.linspace(1e-8, jk[-1] * 1.0001, int(jk[-1] * 400) + 2000)
    dJ = j0(x) - j1(x) / x
    cum = cumulative_trapezoid(j1(x)**2 / x + x * dJ**2, x, initial=0)
    return np.pi * cav["L"] * np.interp(jk, x, cum)


def mode_energy(f):
    # mean energy of a mode at T_CAV, including zero-point [J]
    x = H_PLANCK * f / (K_B * T_CAV)
    return H_PLANCK * f * (1 / np.expm1(x) + 0.5)


def thermal_model(cav):
    wk = cav["alpha"] * C_LIGHT
    gam = wk / (2 * cav["Q"])
    Nk = mode_norms(cav)
    return dict(wk=wk, gam=gam, Nk=Nk, Ak=np.pi * cav["I"], SF=4 * gam * wk**2 * MU0 * mode_energy(cav["f_res"]) / Nk)


def strain_noise(f, cav, tm, chunk=200):
    # strain-equivalent thermal noise S_n(f) [1/Hz] of the induced-power channel (consistent mode expansion)
    f = np.atleast_1d(np.asarray(f, float))
    out = np.empty_like(f)
    for i in range(0, len(f), chunk):
        w = 2 * np.pi * f[i:i + chunk, None]
        D = tm["wk"]**2 - w**2 + 1j * tm["gam"] * w
        noise = (tm["Ak"]**2 * tm["SF"] / np.abs(D)**2).sum(1)
        sk = 7 * np.pi * cav["B0"] * cav["I"] * w / (3 * C_LIGHT) * np.sin(w * cav["L"] / (2 * C_LIGHT))
        out[i:i + chunk] = noise / np.abs((tm["Ak"] * C_LIGHT**2 * sk / (tm["Nk"] * D)).sum(1))**2
    return out


def pli_envelope(fg, amp):
    # amp[i] = amplitude A_beta for BETAS[i]; returns max_beta A_beta (f/f_ref)^beta
    return np.max(amp[:, None] * (fg[None, :] / F_REF) ** BETAS[:, None], axis=0)


cav_pli = make_cavity(R=5.0, f_max=3 * F_PLI[1])
tm_pli = thermal_model(cav_pli)
f_pli = freq_grid(cav_pli, *F_PLI, n_bg=4000, n_res=30)
PRIR_pli = p_rir(f_pli, cav_pli)
Sn_pli = strain_noise(f_pli, cav_pli, tm_pli)
h2On_pli = 4 * np.pi**2 * f_pli**3 * Sn_pli / (3 * H100**2)

# (a) paper's criterion P_RMS = P_det
amp_a = np.array([P_DET**2 / (3 * H100**2 / (2 * np.pi**2) * trapz(PRIR_pli**2 * (f_pli / F_REF)**b / f_pli**2, np.log(f_pli)))
                  for b in BETAS])
pli_a = pli_envelope(f_pli, amp_a)
# (b) thermal noise, 2 co-located cavities, T_OBS, SNR_TH
amp_b = np.array([SNR_TH / np.sqrt(2 * T_OBS * trapz(((f_pli / F_REF)**b / h2On_pli)**2, f_pli)) for b in BETAS])
pli_b = pli_envelope(f_pli, amp_b)


def snr_thermal(f, h2o):
    s = interp_loglog(f_pli, f, h2o)
    return np.sqrt(2 * T_OBS * trapz((s / h2On_pli)**2, f_pli))


def prms_paper(f, h2o):
    return np.sqrt(trapz(PRIR_pli**2 * h_c(f_pli, interp_loglog(f_pli, f, h2o))**2, np.log(f_pli)))


# thermal fluctuation of the paper's own observable, Delta E = (B0/mu0) int B1_x dV, in the fundamental mode
k1 = 0
dE1 = cav_pli["B0"] / MU0 * tm_pli["Ak"][k1] * cav_pli["L"] * np.sqrt(MU0 * mode_energy(cav_pli["f_res"][k1]) / tm_pli["Nk"][k1])
dE1_zp = cav_pli["B0"] / MU0 * tm_pli["Ak"][k1] * cav_pli["L"] * np.sqrt(MU0 * 0.5 * H_PLANCK * cav_pli["f_res"][k1] / tm_pli["Nk"][k1])
print(f"Thermal rms of the induced power in the fundamental mode (f1 = {cav_pli['f_res'][0]/1e6:.1f} MHz): "
      f"{tm_pli['wk'][0] * dE1:.1f} W at T = {T_CAV} K, {tm_pli['wk'][0] * dE1_zp:.2f} W from zero-point alone  (P_det = 1e-14 W)")
print(f"Thermal-noise strain sensitivity: sqrt(S_n) = {np.sqrt(Sn_pli.min()):.1e} - {np.sqrt(np.median(Sn_pli)):.1e} /sqrt(Hz) (min - median); "
      f"over one resonance bandwidth f1/Q: h ~ {np.sqrt(Sn_pli[np.argmin(abs(f_pli - cav_pli['f_res'][0]))] * cav_pli['f_res'][0] / cav_pli['Q']):.1e}")
print(f"{'f [Hz]':>9s} {'h2Omega_n':>10s} {'PLI (a)':>10s} {'PLI (b)':>10s}")
for f0 in [3e7, 1e8, 3e8 * 1.1, 1e9, 1e10]:
    i = np.argmin(abs(f_pli - f0))
    print(f"{f_pli[i]:9.2e} {h2On_pli[i]:10.1e} {pli_a[i]:10.1e} {pli_b[i]:10.1e}")"""))

cells.append(md(r"""Left: PLI curves (a) and (b) against the redshifted spectra of the preheating runs of Secs. 5–6; the thin grey line is the per-frequency noise $h^2\Omega_n(f)$ of model (b). Right: the strain sensitivity $\sqrt{S_n}$ of model (b), compared with the paper's monochromatic $h_{\rm det}$ turned into an amplitude spectral density over a 1 s measurement ($h_{\rm det}\cdot\sqrt{1\,{\rm s}}$, for orientation only). The table gives, for each run, the paper's criterion $\mathcal P_{\rm RMS}/P_{\rm det}$ and the thermal-noise SNR."""))

cells.append(code(r"""fig, axes = plt.subplots(1, 2, figsize=(15, 6.6), layout="constrained", gridspec_kw=dict(width_ratios=[1.35, 1]))
ax = axes[0]
ax.loglog(f_pli, h2On_pli, color="0.75", lw=0.4, zorder=1)
ax.loglog(f_pli, pli_b, color="k", lw=2, label=rf"(b) thermal PLI: $T_{{\rm cav}}={T_CAV:g}$ K, 1 yr, 2 cavities, SNR$=1$")
ax.loglog(f_pli, pli_a, color="k", lw=2, ls="--", label=r"(a) PLI of the paper's criterion $\mathcal{P}_{\rm RMS}=10^{-14}$ W")
ax.text(1.2e7, h2On_pli[0] * 3, r"$h^2\Omega_n(f)$", color="0.5", fontsize=10)
for name in PRODUCTION:
    f, h2o = sig[name]
    ax.loglog(f, h2o, lw=2, label=tex(name), **run_style(name))
ax.set_xlim(*F_PLI); ax.set_ylim(1e-20, 1e24)
ax.set_xlabel(r"$f$ today [Hz]"); ax.set_ylabel(r"$h^2\Omega_{\rm GW}(f)$")
ax.set_title(r"$R=5$ m, $L=1$ m, $B_0=5$ T, $Q=10^5$")
fig.legend(*ax.get_legend_handles_labels(), loc="outside lower center", ncol=3, fontsize=9)
ax = axes[1]
ax.loglog(f_pli, np.sqrt(Sn_pli), color="k", lw=0.6, label=r"(b) $\sqrt{S_n}$, thermal, $T_{\rm cav}=1$ K")
ax.loglog(f_pli, P_DET / PRIR_pli, color="0.6", lw=0.6, label=r"paper: $h_{\rm det}\times\sqrt{1\,{\rm s}}$")
ax.set_xlim(*F_PLI); ax.set_ylim(1e-36, 1e-18)
ax.set_xlabel(r"$f$ [Hz]"); ax.set_ylabel(r"strain sensitivity [Hz$^{-1/2}$]")
ax.legend(loc="center right")
panel_labels(axes, x=0.03, y=0.05)

print(f"{'run':22s} {'P_rms/P_det (a)':>15s} {'SNR thermal (b)':>16s}")
for name in PRODUCTION:
    f, h2o = sig[name]
    print(f"{name:22s} {prms_paper(f, h2o) / P_DET:15.1f} {snr_thermal(f, h2o):16.1e}")"""))

cells.append(md(r"""**What the two curves say**
- **(a)** Under the paper's criterion, the PLI curve sits at $h^2\Omega_{\rm GW}\sim10^{-17}$–$10^{-16}$ around 30–100 MHz and rises towards higher $f$. All preheating spectra are above it, consistent with $\mathcal P_{\rm RMS}/P_{\rm det}\gg1$ found above. This curve contains **no noise**: it only translates "$10^{-14}$ W is detectable" into $h^2\Omega_{\rm GW}$.
- **(b)** With thermal noise in the same channel, the picture is completely different. The thermal fluctuation of the paper's observable (energy exchanged between $B_0$ and the thermal field of the fundamental mode) is of order 10 W at 1 K, and still about 0.3 W from zero-point fluctuations alone: 14–15 orders of magnitude above the assumed $P_{\rm det}=10^{-14}$ W. In strain units the cavity reaches $\sqrt{S_n}\simeq3\times10^{-23}\,{\rm Hz}^{-1/2}$ at best (median over the band $\sim5\times10^{-21}$), i.e. $h\sim10^{-21}$ in a resonance bandwidth $f/Q$. This is in line with the thermal-noise-limited sensitivities quoted for microwave cavities in the high-frequency GW literature, and some 10 orders of magnitude worse than the paper's $h_{\rm det}\sim10^{-32}$. Because $\Omega_n\propto f^3S_n$ is enormous at these frequencies, the PLI curve (b) is at $h^2\Omega_{\rm GW}\simeq2\times10^{7}$ at 100 MHz and $\simeq5\times10^{9}$ at 1 GHz. That is about 17–20 orders of magnitude above the preheating signals, which reach thermal SNRs of $5\times10^{-21}$–$2\times10^{-18}$ in a year (and up to $5\times10^{-17}$ for the $q$-scan of Sec. 8).
- **Bottom line.** The detectability found with the paper's criterion rests entirely on the assumption that $10^{-14}$ W of first-order induced power can be measured. With a thermal noise model consistent with the same mode equations, a stochastic background of $h^2\Omega_{\rm GW}\sim10^{-10}$–$10^{-9}$ at 0.1–10 GHz is far out of reach of this type of cavity. Any $h^2\Omega_{\rm GW}\gtrsim10^{-6}$ is in any case excluded by $\Delta N_{\rm eff}$.
- **Limitations of (b).**
  - Only thermal noise of the cavity modes is included: no readout or amplifier noise, no magnet or vibration noise. Real noise is larger.
  - The overlap $A_k=\pi I_k$ follows the paper's source projection; the paper's readout formula uses $2\pi I_k$, a factor-2 ambiguity that cancels in $S_n$.
  - The cavity orientation is the paper's optimistic one.
  - The PLI curves assume power-law spectra across the whole band; the per-run SNRs in the table are computed directly from the actual spectra."""))

cells.append(md(r"""## 8. Resonance-parameter scan: T-model, $k=4$, $\kappa=1$

**Model.** T-model with $\alpha=1$, $k=4$, $\kappa=1$, $N_*=55.8$ (`models/parameter-files/attractorT_k4_a1.in`): $n_s=0.9633$, $r=0.0039$, $\lambda=1.68\times10^{-10}$. For $k=4$ the universe is radiation-like right after inflation, so $N_*$ does not depend on $T_{\rm rh}$. Near the minimum $V\simeq\frac{\lambda_\varphi}{4}\varphi^4$ with $\lambda_\varphi=3\lambda c^4$, $c=1/\sqrt{6\alpha}$, so preheating is the conformal $\lambda\varphi^4+\frac12g^2\varphi^2\chi^2$ system of Figueroa & Torrenti, [arXiv:1707.04533](https://arxiv.org/abs/1707.04533), Sec. 3.1 (FT below). Our program variables coincide with theirs: $\tilde k=k/\omega_*=\kappa_{\rm FT}$ with $\omega_*=\sqrt{\lambda_\varphi}\,\varphi_{\rm i}$, and program time $=\omega_*\eta=z_{\rm FT}$ (conformal, $\alpha_t=1$).

**Resonance parameter.** $q\equiv g^2/\lambda_\varphi$, the Lamé convention of FT; it is $4q_0$ in the notation of `run_preheating_batch.sh`. The three runs (`runs/run_qscan_T_k4.sh`, outputs in `runs/qscan_T_k4/q<q>/`) sit at the centres of the main Lamé band, $q=2n^2$, where the $k=0$ mode is maximally unstable:

| $q$ | $g$ | $N$ | $k_{\rm IR}$ | $k_{\rm Nyq}=Nk_{\rm IR}/2$ | `kCutOff` | $dt$ | $\tilde t_{\max}$ |
|---|---|---|---|---|---|---|---|
| 8 | $1.06\times10^{-5}$ | 64 | 0.25 | 8 | 4 | 0.02 | 300 |
| 128 | $4.23\times10^{-5}$ | 64 | 0.5 | 16 | 10 | 0.01 | 300 |
| 2048 | $1.69\times10^{-4}$ | 64 | 1.0 | 32 | 16 | 0.005 | 300 |

$k_{\rm IR}$ grows with $q$ so that FT's "hunchback" GW peak, $\kappa_{\rm hb}\simeq8.5\,(q/100)^{0.54}$, lies below $k_{\rm Nyq}$; $dt$ keeps $\max(\sqrt q,\,k_{\rm diag})\,dt\simeq0.3$. With $N=64$ this is a trade-off against the IR: the main Lamé band is $0<\kappa<\kappa_+$ with $\kappa_+\simeq0.7$, 1.3, 2.4 for $q=8$, 128, 2048 (printed below), so it is sampled by only a few lattice momenta for $q=128$ and fewer for $q=2048$, whose IR GW peaks ($\kappa\simeq2.4$, 4.6) are also only 2–5 bins. **$q=2048$ at $N=64$ is a compromise**; $N=128$ would fix it at $8\times$ the cost. The earlier deformed run (Sec. 6, $q=4\times10^4$, $k_{\rm IR}=0.5$) is shown as a high-$q$ reference; its $\kappa_{\rm hb}\sim200$ is far above its $k_{\rm Nyq}=16$, so its GW peak is not resolved.

**What FT found** (lattice, $N=256$, $1<q<5000$), used as reference below:
- GW peaks at fixed $\kappa_1\simeq2.4$, $\kappa_2\simeq4.6$ (and $\kappa_3\simeq7.1$ for $q\gtrsim10^3$), from the inflaton self-resonance structure, plus the hunchback peak $\kappa_{\rm hb}$ for $q\gtrsim60$.
- Final amplitudes: $8.4\times10^{-7}(q/100)^{-0.42}\lesssim\Omega_{\rm GW}^{(\rm f)}(\kappa_{1,2})\lesssim5.9\times10^{-6}(q/100)^{-0.56}$ and $8.4\times10^{-7}(q/100)^{-0.68}\lesssim\Omega_{\rm GW}^{(\rm f)}(\kappa_{\rm hb})\lesssim4.2\times10^{-6}(q/100)^{-0.94}$; the band centres (our choice) sit at the upper envelope."""))

cells.append(code(r"""from scipy.integrate import solve_ivp
from scipy.special import ellipj, ellipk

QSCAN = {q: f"qscan_T_k4/q{q}" for q in (8, 128, 2048)}
QSCAN = {q: d for q, d in QSCAN.items() if os.path.exists(os.path.join(BASE, d, "done"))}   # finished runs only
print("q-scan runs loaded:", list(QSCAN))
Q_REF = 4e4                                                  # Sec. 6 deformed run, q0 = 1e4
QNAME = {q: f"T k=4 q={q}" for q in QSCAN}
for q, d in QSCAN.items():
    RUNS[QNAME[q]] = os.path.join(BASE, d)
    data[QNAME[q]] = load_run(RUNS[QNAME[q]])
REF = "T k=4 kappa=0.99999"
# sequential single hue (vermillion, light -> dark) for increasing q; grey for the reference run
QCOL = {8: "#F0A06E", 128: "#D55E00", 2048: "#7F3300"}
for q in QSCAN:
    RUN_TEX[QNAME[q]] = rf"$q={q}$"
RUN_TEX_REF = r"$q=4\times10^4$ (Sec. 6, $\kappa=0.99999$, UV-unresolved)"


def kappa_hb(q):
    return 8.5 * (q / 100) ** 0.54


def ft_env_12(q):   # FT Eq. (lphi4-fitAmp1): lower, upper envelope of Omega_GW at kappa_1,2
    return 8.4e-7 * (q / 100) ** -0.42, 5.9e-6 * (q / 100) ** -0.56


def ft_env_hb(q):   # FT Eq. (lphi4-fitAmp2), q > 60
    return 8.4e-7 * (q / 100) ** -0.68, 4.2e-6 * (q / 100) ** -0.94


def lattice_range(name):
    p = read_params(RUNS[name])
    n, kir = float(p["N"][0]), float(p["kIR"][0])
    return kir, n * kir / 2


# Lame Floquet exponent: chi'' + (kappa^2 + q cn^2(z, 1/2)) chi = 0, conformal phi^4 background of unit amplitude
M_CN = 0.5
P_CN2 = 2 * ellipk(M_CN)                                     # period of cn^2


def floquet_mu(q, kap):
    def rhs(z, y):
        w2 = kap**2 + q * ellipj(z, M_CN)[1] ** 2
        return [y[1], -w2 * y[0], y[3], -w2 * y[2]]
    y = solve_ivp(rhs, [0, P_CN2], [1, 0, 0, 1], rtol=1e-9, atol=1e-12).y[:, -1]
    tr = abs(y[0] + y[3])
    return np.arccosh(tr / 2) / P_CN2 if tr > 2 else 0.0


kgrid = {q: np.linspace(0.0, 1.3 * q ** 0.25 + 1, 160) for q in QSCAN}
mu = {q: np.array([floquet_mu(q, k) for k in kgrid[q]]) for q in QSCAN}
for q in QSCAN:
    edge = kgrid[q][np.argmax(mu[q] < 1e-4)]                # first stable kappa: upper edge of the main band
    kir, kny = lattice_range(QNAME[q])
    print(f"q={q:5d}: mu_max = {mu[q].max():.3f}, main band 0 < kappa < {edge:.2f}; "
          f"lattice kIR = {kir}, k_Nyq = {kny:.0f}, kappa_hb(FT) = {kappa_hb(q):.1f}")"""))

cells.append(md(r"""### Resonance structure and GW production in time
(a) Lamé Floquet exponent $\mu_\kappa$ (growth $|\chi_\kappa|\propto e^{\mu_\kappa z}$) for the three $q$; the bars at the bottom show the momentum range $[k_{\rm IR},k_{\rm Nyq}]$ of each lattice. (b) $\rho_{\rm GW}/\rho_{\rm tot}$ against program time: production stops (saturates) after backreaction."""))
cells.append(code(r"""fig, axes = plt.subplots(1, 2, figsize=(14, 5), layout="constrained")
ax = axes[0]
for j, q in enumerate(QSCAN):
    ax.plot(kgrid[q], mu[q], color=QCOL[q], label=rf"$q={q}$")
    kir, kny = lattice_range(QNAME[q])
    y = -0.02 - 0.018 * j
    ax.plot([kir, kny], [y, y], color=QCOL[q], lw=4, solid_capstyle="butt")
ax.axhline(0, c="k", lw=0.6)
ax.set_xscale("log"); ax.set_xlim(0.1, 40); ax.set_ylim(-0.08, 0.27)
ax.set_xlabel(r"$\kappa=k/\omega_*$"); ax.set_ylabel(r"Floquet exponent $\mu_\kappa$")
ax.text(0.12, -0.065, r"lattice $[k_{\rm IR},k_{\rm Nyq}]$", fontsize=9)
ax.legend(loc="upper right")
ax = axes[1]
for q in QSCAN:
    GW = data[QNAME[q]]["GW"]; m = GW["t"] > 0
    ax.semilogy(GW["t"][m], GW["rhoGW_over_rho"][m], color=QCOL[q], label=rf"$q={q}$")
GW = data[REF]["GW"]; m = GW["t"] > 0
ax.semilogy(GW["t"][m], GW["rhoGW_over_rho"][m], color="0.5", ls="--", label=RUN_TEX_REF)
ax.set_xlabel(r"$z=\omega_*\eta$"); ax.set_ylabel(r"$\rho_{\rm GW}/\rho_{\rm tot}$")
ax.legend(loc="lower right")
panel_labels(axes, x=0.03, y=0.97)

rows = []
for q in QSCAN:
    name = QNAME[q]; r = data[name]; p = read_params(RUNS[name]); E = r["E"]
    t, w = w_of_t(r); m = t > t[-1] - 20
    chi = (E["E^kin_scal1"] + E["E^grad_scal1"]) / E["E_tot"]
    rows.append((q, p["g"][0], p["kIR"][0], p["dt"][0], f"{t[-1]:.0f}", f"{r['a']['a'][-1]:.1f}", f"{w[m].mean():.3f}",
                 f"{chi[m].mean():.2f}", f"{r['GW']['rhoGW_over_rho'][-1]:.2e}", f"{np.abs(r['cons']['rel_diff_friedmann']).max():.1e}"))
hdr = ("q", "g", "kIR", "dt", "t_end", "a_end", "<w> last 20", "chi frac", "rhoGW/rho", "max Friedmann viol.")
widths = [max(len(str(x[i])) for x in rows + [hdr]) for i in range(len(hdr))]
for row in [hdr] + rows:
    print("  ".join(str(v).ljust(wd) for v, wd in zip(row, widths)))"""))

cells.append(md(r"""### Final GW spectra against FT's peak positions and amplitudes
One panel per $q$: $\Omega_{\rm GW}(\kappa)$ every $\Delta z=50$ (light) and at the end (dark). Vertical lines: FT's fixed IR peaks $\kappa_1$, $\kappa_2$ ($\kappa_3$ for $q\gtrsim10^3$) and the hunchback $\kappa_{\rm hb}(q)$; the shaded horizontal band is FT's amplitude range at $\kappa_{1,2}$, the hatched one at $\kappa_{\rm hb}$. The grey region is above $k_{\rm Nyq}$ of the lattice."""))
cells.append(code(r"""fig, axes = plt.subplots(1, 3, figsize=(16, 5), sharey=True, layout="constrained")
for ax, q in zip(axes, QSCAN):
    r = data[QNAME[q]]; ts = r["t_s"]
    for i in range(len(ts)):
        if round(ts[i]) % 50 == 0 and i != len(ts) - 1:
            b = r["S_gw"][i]; m = b[:, 1] > 0
            ax.loglog(b[m, 0], b[m, 1], color=QCOL[q], lw=0.8, alpha=0.25 + 0.5 * ts[i] / ts[-1])
    b = r["S_gw"][-1]; m = b[:, 1] > 0
    ax.loglog(b[m, 0], b[m, 1], color=QCOL[q], lw=2, label=rf"$z={ts[-1]:.0f}$")
    lo, hi = ft_env_12(q)
    ax.axhspan(lo, hi, color="0.5", alpha=0.15, lw=0, label=r"FT, $\Omega_{\rm GW}(\kappa_{1,2})$")
    if q > 60:
        lo, hi = ft_env_hb(q)
        ax.axhspan(lo, hi, facecolor="none", edgecolor="0.4", hatch="///", lw=0, label=r"FT, $\Omega_{\rm GW}(\kappa_{\rm hb})$")
        ax.axvline(kappa_hb(q), color="k", ls="-.", lw=1)
        ax.text(kappa_hb(q) * 1.05, 3e-12, r"$\kappa_{\rm hb}$", fontsize=10)
    for kk, lab in [(2.4, r"$\kappa_1$"), (4.6, r"$\kappa_2$")] + ([(7.1, r"$\kappa_3$")] if q > 1000 else []):
        ax.axvline(kk, color="k", ls=":", lw=1)
        ax.text(kk * 1.04, 3e-12, lab, fontsize=10)
    kir, kny = lattice_range(QNAME[q])
    ax.axvspan(kny, 1e3, color="0.85", lw=0)
    ax.set_xlim(0.1, 2 * np.sqrt(3) * kny); ax.set_ylim(1e-12, 1e-4)
    ax.set_title(rf"$q={q}$"); ax.set_xlabel(r"$\kappa=k/\omega_*$")
    ax.legend(loc="lower left", fontsize=8.5)
axes[0].set_ylabel(r"$\Omega_{\rm GW}(\kappa)$")
panel_labels(axes, x=0.96, y=0.97, ha="right")"""))

cells.append(md(r"""### Peak amplitude and position against $q$
Measured from the final spectra: the maximum of $\Omega_{\rm GW}$ in the IR window $1<\kappa<6$ (FT's $\kappa_{1,2}$ peaks) and, for $q>60$, in $0.6<\kappa/\kappa_{\rm hb}<1.6$ (hunchback). Bands: FT's envelopes. Faded markers are UV-limited: for $q=2048$, FT's $\kappa_{\rm hb}\simeq43$ is above $k_{\rm Nyq}=32$, so the "hunchback" maximum is the spectrum piling up at the lattice cutoff, and the $q=4\times10^4$ reference is not resolved at all. The printed fit gives the scaling of the total $\rho_{\rm GW}/\rho$ with $q$."""))
cells.append(code(r"""def window_peak(b, lo, hi):
    m = (b[:, 0] >= lo) & (b[:, 0] <= hi) & (b[:, 1] > 0)
    if not m.any():
        return np.nan, np.nan
    i = np.argmax(np.where(m, b[:, 1], 0))
    return b[i, 0], b[i, 1]


qs = np.array(list(QSCAN))
meas = {}
for q in QSCAN:
    b = data[QNAME[q]]["S_gw"][-1]
    meas[q] = dict(ir=window_peak(b, 1, 6), hb=window_peak(b, 0.6 * kappa_hb(q), 1.6 * kappa_hb(q)) if q > 60 else (np.nan, np.nan),
                   glob=(b[np.argmax(b[:, 1]), 0], b[:, 1].max()))
b = data[REF]["S_gw"][-1]
meas_ref = dict(ir=window_peak(b, 1, 6), glob=(b[np.argmax(b[:, 1]), 0], b[:, 1].max()))
uv_limited = {q: kappa_hb(q) > 0.8 * lattice_range(QNAME[q])[1] for q in QSCAN}

fig, axes = plt.subplots(1, 2, figsize=(14, 5), layout="constrained")
qq = np.geomspace(1, 1e5, 200)
ax = axes[0]
ax.fill_between(qq, *ft_env_12(qq), color="0.5", alpha=0.18, lw=0, label=r"FT, $\Omega_{\rm GW}(\kappa_{1,2})$")
qh = qq[qq > 60]
ax.fill_between(qh, *ft_env_hb(qh), facecolor="none", edgecolor="0.4", hatch="///", lw=0, label=r"FT, $\Omega_{\rm GW}(\kappa_{\rm hb})$")
ax.axvspan(5000, 1e5, color="0.85", lw=0); ax.text(6e3, 2e-5, "beyond FT's\nrange", fontsize=9)
for q in QSCAN:
    ax.loglog(q, meas[q]["ir"][1], "o", ms=9, color=QCOL[q])
    if q > 60:
        ax.loglog(q, meas[q]["hb"][1], "s", ms=9, mfc="none", mec=QCOL[q], mew=2, alpha=0.35 if uv_limited[q] else 1)
        if uv_limited[q]:
            ax.annotate("UV-limited", (q, meas[q]["hb"][1]), xytext=(8, -14), textcoords="offset points", fontsize=9)
ax.loglog(Q_REF, meas_ref["ir"][1], "o", ms=9, color="0.5", alpha=0.6)
ax.annotate("unresolved", (Q_REF, meas_ref["ir"][1]), xytext=(-30, -18), textcoords="offset points", fontsize=9)
ax.plot([], [], "o", color="0.3", label=r"this work, IR peak ($1<\kappa<6$)")
ax.plot([], [], "s", mfc="none", mec="0.3", mew=2, label=r"this work, hunchback")
ax.set_xlabel(r"$q=g^2/\lambda_\varphi$"); ax.set_ylabel(r"$\Omega_{\rm GW}^{(\rm f)}$ at the peak")
ax.set_xlim(1, 1e5); ax.legend(loc="lower left", fontsize=9)
ax = axes[1]
ax.loglog(qh, kappa_hb(qh), "k-.", lw=1, label=r"FT, $\kappa_{\rm hb}=8.5(q/100)^{0.54}$")
for kk, lab in [(2.4, r"FT, $\kappa_1$"), (4.6, r"FT, $\kappa_2$")]:
    ax.axhline(kk, color="k", ls=":", lw=1); ax.text(1.2, kk * 1.06, lab, fontsize=9)
for q in QSCAN:
    ax.loglog(q, meas[q]["ir"][0], "o", ms=9, color=QCOL[q])
    if q > 60:
        ax.loglog(q, meas[q]["hb"][0], "s", ms=9, mfc="none", mec=QCOL[q], mew=2, alpha=0.35 if uv_limited[q] else 1)
    kir, kny = lattice_range(QNAME[q])
    ax.plot([q, q], [kir, kny], color=QCOL[q], lw=3, alpha=0.35, solid_capstyle="butt")
ax.set_xlabel(r"$q=g^2/\lambda_\varphi$"); ax.set_ylabel(r"peak position $\kappa_p$")
ax.set_xlim(1, 1e5); ax.set_ylim(0.1, 300); ax.legend(loc="upper left", fontsize=9)
ax.text(1.2, 0.13, r"vertical bars: lattice $[k_{\rm IR},k_{\rm Nyq}]$", fontsize=9)
panel_labels(axes, x=0.97, y=0.97, ha="right")

qa = np.array(list(QSCAN), float)
rg = np.array([data[QNAME[q]]["GW"]["rhoGW_over_rho"][-1] for q in QSCAN])
slope, icpt = np.polyfit(np.log(qa), np.log(rg), 1)
print(f"rho_GW/rho (final) ~ {np.exp(icpt) * 100**slope:.2e} (q/100)^{slope:.2f}   [FT linear estimate: exponent -1/2]")
print(f"{'q':>6s} {'IR peak: kappa':>14s} {'Omega':>9s} {'FT range':>20s} {'hb peak: kappa':>15s} {'Omega':>9s} {'FT range':>20s}")
for q in QSCAN:
    lo, hi = ft_env_12(q); s = f"{q:6d} {meas[q]['ir'][0]:14.2f} {meas[q]['ir'][1]:9.2e} {lo:9.1e}-{hi:9.1e}"
    if q > 60:
        lo, hi = ft_env_hb(q); s += f" {meas[q]['hb'][0]:15.1f} {meas[q]['hb'][1]:9.2e} {lo:9.1e}-{hi:9.1e}"
    print(s)"""))

cells.append(md(r"""### Resolution check: $q=128$ at $N=64$ and $N=128$
Same $k_{\rm IR}=0.5$, $dt=0.01$ and $g$; $N=128$ doubles $k_{\rm Nyq}$ from 16 to 32, above FT's $\kappa_{\rm hb}\simeq9.7$ (`runs/qscan_T_k4/q128_N128/`, 5.1 h on this laptop). (a) Final $\Omega_{\rm GW}(\kappa)$, dotted lines at each $k_{\rm Nyq}$, FT bands as above. (b) $\rho_{\rm GW}/\rho_{\rm tot}$ (solid) and the Friedmann-constraint violation (dashed). The other panels of this section use the $N=64$ run for all three $q$."""))
cells.append(code(r"""N128 = "T k=4 q=128 N=128"
RES_DIR = os.path.join(BASE, "qscan_T_k4/q128_N128")
if 128 in QSCAN and os.path.exists(os.path.join(RES_DIR, "done")):
    RUNS[N128] = RES_DIR
    data[N128] = load_run(RES_DIR)
    RES = {QNAME[128]: (r"$N=64$", "#F0A06E"), N128: (r"$N=128$", "#7F3300")}
    fig, axes = plt.subplots(1, 2, figsize=(14, 5), layout="constrained")
    for name, (lab_n, c) in RES.items():
        r = data[name]; b = r["S_gw"][-1]; m = b[:, 1] > 0
        kny = lattice_range(name)[1]
        axes[0].loglog(b[m, 0], b[m, 1], color=c, lw=2, label=lab_n)
        axes[0].axvline(kny, color=c, ls=":", lw=1.2)
        GW = r["GW"]; m = GW["t"] > 0
        axes[1].semilogy(GW["t"][m], GW["rhoGW_over_rho"][m], color=c, lw=2, label=rf"$\rho_{{\rm GW}}/\rho$, {lab_n}")
        cons = r["cons"]
        axes[1].semilogy(cons["t"][1:], np.abs(cons["rel_diff_friedmann"][1:]), color=c, lw=1, ls="--",
                         label=rf"Friedmann violation, {lab_n}")
    ax = axes[0]
    ax.axhspan(*ft_env_12(128), color="0.5", alpha=0.15, lw=0, label=r"FT, $\Omega_{\rm GW}(\kappa_{1,2})$")
    ax.axhspan(*ft_env_hb(128), facecolor="none", edgecolor="0.4", hatch="///", lw=0, label=r"FT, $\Omega_{\rm GW}(\kappa_{\rm hb})$")
    ax.axvline(kappa_hb(128), color="k", ls="-.", lw=1)
    ax.set_xlim(0.4, 60); ax.set_ylim(1e-11, 1e-4)
    ax.set_xlabel(r"$\kappa=k/\omega_*$"); ax.set_ylabel(r"$\Omega_{\rm GW}(\kappa)$, final")
    ax.legend(loc="lower left", fontsize=9)
    axes[1].set_xlabel(r"$z=\omega_*\eta$"); axes[1].set_ylim(1e-8, 1e-2); axes[1].legend(loc="lower right", fontsize=9)
    panel_labels(axes, x=0.03, y=0.97)

    print(f"{'N':>4s} {'k_Nyq':>6s} {'rhoGW/rho':>10s} {'<.> z>150':>10s} {'IR peak: kappa':>14s} {'Omega':>9s} "
          f"{'hb window: kappa':>16s} {'Omega':>9s} {'max Friedmann':>13s}")
    for name, (lab_n, c) in RES.items():
        r = data[name]; b = r["S_gw"][-1]; GW = r["GW"]
        ir = window_peak(b, 1, 6); hb = window_peak(b, 0.6 * kappa_hb(128), 1.6 * kappa_hb(128))
        late = GW["t"] > 150
        print(f"{read_params(RUNS[name])['N'][0]:>4s} {lattice_range(name)[1]:6.0f} {GW['rhoGW_over_rho'][-1]:10.2e} "
              f"{GW['rhoGW_over_rho'][late].mean():10.2e} {ir[0]:14.2f} {ir[1]:9.2e} {hb[0]:16.1f} {hb[1]:9.2e} "
              f"{np.abs(r['cons']['rel_diff_friedmann']).max():13.1e}")
else:
    print("q=128 N=128 run not found; skipped")"""))

cells.append(md(r"""### GW background today and the cavity comparison of Sec. 7
Left: $h^2\Omega_{\rm GW}(f)$ today (Sec. 5 redshift; for $k=4$, $w\simeq1/3$ throughout, so instant RD after the run is accurate). Right: $h_c(f)$ against $h_{\rm det}(f)$ of the paper's $R=5$ m cavity (Sec. 7). The printed table gives the peak today and the integrated $\mathcal P_{\rm RMS}$ in that cavity."""))
cells.append(code(r"""names = [QNAME[q] for q in QSCAN] + [REF]
lab = {**{QNAME[q]: rf"$q={q}$" for q in QSCAN}, REF: RUN_TEX_REF}
col = {**{QNAME[q]: QCOL[q] for q in QSCAN}, REF: "0.5"}
sty = {**{QNAME[q]: "-" for q in QSCAN}, REF: "--"}
sig8 = {}
for name in names:
    f, h2o, _ = gw_today(name)
    m = h2o > 0
    sig8[name] = (f[m], h2o[m])
fmax8 = max(s[0][-1] for s in sig8.values())
cav8 = make_cavity(R=5.0, f_max=3 * fmax8)

fig, axes = plt.subplots(1, 2, figsize=(14, 5.2), layout="constrained")
fplot = np.unique(np.concatenate([np.geomspace(1e7, 2 * fmax8, 6000), cav8["f_res"][cav8["f_res"] < 2 * fmax8]]))
axes[1].loglog(fplot, P_DET / p_rir(fplot, cav8), color="0.45", lw=0.45, zorder=1)
axes[1].text(1.3e7, 3e-31, r"$h_{\rm det}$, $R=5$ m", color="0.3", fontsize=10)
for name in names:
    f, h2o = sig8[name]
    axes[0].loglog(f, h2o, color=col[name], ls=sty[name], label=lab[name])
    axes[1].loglog(f, h_c(f, h2o), color=col[name], ls=sty[name], lw=2, zorder=3, label=lab[name])
axes[0].set_xlabel(r"$f$ today [Hz]"); axes[0].set_ylabel(r"$h^2\Omega_{\rm GW}(f)$ today")
axes[1].set_xlabel(r"$f$ today [Hz]"); axes[1].set_ylabel(r"$h_c(f)$, $\;h_{\rm det}(f)$")
axes[1].set_xlim(1e7, 2 * fmax8); axes[1].set_ylim(1e-36, 1e-28)
axes[0].legend(loc="lower center", fontsize=9)
panel_labels(axes, x=0.03, y=0.97)

print(f"{'run':>8s} {'f_peak [Hz]':>11s} {'h2Omega_peak':>12s} {'h_c':>8s} {'P_rms(R=5 m) [W]':>17s} {'/P_det':>8s}")
fg = freq_grid(cav8, min(s[0][0] for s in sig8.values()), fmax8)
P2 = p_rir(fg, cav8) ** 2
for name in names:
    f, h2o = sig8[name]; ip = np.argmax(h2o)
    prms = np.sqrt(trapz(P2 * h_c(fg, interp_loglog(fg, f, h2o)) ** 2, np.log(fg)))
    tag = name.split()[-1] if name != REF else "q=4e4"
    print(f"{tag:>8s} {f[ip]:11.2e} {h2o[ip]:12.2e} {h_c(f[ip], h2o[ip]):8.1e} {prms:17.2e} {prms / P_DET:8.2f}")"""))

cells.append(md(r"""### PLI curves for the $q$-scan
The same two PLI curves as in Sec. 7 (paper's cavity; (a) the paper's $10^{-14}$ W criterion, (b) thermal noise at 1 K, two cavities, 1 yr, SNR $=1$) against the $q$-scan spectra."""))
cells.append(code(r"""fig, ax = plt.subplots(figsize=(10, 5.4), layout="constrained")
ax.loglog(f_pli, h2On_pli, color="0.75", lw=0.4, zorder=1)
ax.loglog(f_pli, pli_b, color="k", lw=2, label=r"(b) thermal PLI ($T_{\rm cav}=1$ K, 1 yr)")
ax.loglog(f_pli, pli_a, color="k", lw=2, ls="--", label=r"(a) PLI, paper's criterion")
for name in names:
    f, h2o = sig8[name]
    ax.loglog(f, h2o, color=col[name], ls=sty[name], lw=2, label=lab[name])
ax.set_xlim(*F_PLI); ax.set_ylim(1e-20, 1e24)
ax.set_xlabel(r"$f$ today [Hz]"); ax.set_ylabel(r"$h^2\Omega_{\rm GW}(f)$")
ax.legend(loc="center left", bbox_to_anchor=(1.01, 0.5))

print(f"{'run':>8s} {'P_rms/P_det (a)':>15s} {'SNR thermal (b)':>16s}")
for name in names:
    f, h2o = sig8[name]
    tag = name.split()[-1] if name != REF else "q=4e4"
    print(f"{tag:>8s} {prms_paper(f, h2o) / P_DET:15.1f} {snr_thermal(f, h2o):16.1e}")"""))

cells.append(md(r"""### Discussion
**Dynamics.** All three runs reach backreaction at $z\simeq60$–80, as expected from the common Floquet exponent $\mu_{\max}\simeq0.24$. GW production saturates right after: $z\simeq80$ for $q=8$, 128; slower growth up to $z\sim200$ for $q=2048$. By $z=300$, $\chi$ holds 35–50% of the energy and $w\simeq1/3$ ($w=0.31$ for $q=2048$). The Friedmann violation stays $\le1.3\times10^{-3}$.

**Amplitude against $q$.**
- The final GW energy fraction decreases with $q$: $\rho_{\rm GW}/\rho=8.9\times10^{-5}$, $3.7\times10^{-5}$, $5.9\times10^{-6}$. A power-law fit gives **$\rho_{\rm GW}/\rho\simeq3.0\times10^{-5}\,(q/100)^{-0.49}$**, in agreement with the $q^{-1/2}$ of FT's linear (Bose-sphere) estimate. Using the $N=128$ value for $q=128$ ($2.3\times10^{-5}$) leaves the exponent at $-0.49$ and lowers the prefactor to $2.6\times10^{-5}$.
- The peak $\Omega_{\rm GW}^{(\rm f)}$ follows the same trend. It sits 1.5–4 times above FT's upper envelope (e.g. $1.5\times10^{-5}$ against $\le5.1\times10^{-6}$ for $q=128$).
- Likely causes: our coarser lattice ($N=64$ against FT's $N=256$), with GW power piling up near $k_{\rm Nyq}$ (confirmed for $q=128$ by the resolution check above); and our peak definition (the window maximum of a rather flat spectrum, not FT's identified $\kappa_{1,2}$ peaks).

**Spectral shape.**
- For $q=8$ the spectrum is fully resolved: a broad maximum at $\kappa\simeq1$–1.5, falling well before $k_{\rm Nyq}$.
- For $q=128$ at $N=64$ it is flat ($\Omega_{\rm GW}\sim10^{-5}$) from $\kappa\simeq0.5$ to the cutoff, with a shoulder near $\kappa\simeq7$ and a drop at $k_{\rm Nyq}=16$. At $N=128$ ($k_{\rm Nyq}=32$) the spectrum agrees with $N=64$ for $1\lesssim\kappa\lesssim4$ (IR peak at $\kappa=1$: $1.4\times10^{-5}$ against $1.5\times10^{-5}$), but the shoulder is gone: $\Omega_{\rm GW}$ falls smoothly from $\kappa\simeq4$ and drops below $10^{-6}$ at $\kappa\simeq17$, with no distinct hunchback at FT's $\kappa_{\rm hb}\simeq9.7$. The $N=64$ excess at $4\lesssim\kappa\lesssim16$ is therefore UV pile-up, and $\rho_{\rm GW}/\rho$ (mean over $z>150$) drops by 40%, from $5.1\times10^{-5}$ to $3.0\times10^{-5}$. The lowest bin ($\kappa=0.5$, a handful of modes) also differs by a factor 4.
- For $q=2048$ the IR peak is a single-bin spike at $\kappa=3$ ($k_{\rm IR}=1$), and the UV part piles up against $k_{\rm Nyq}=32<\kappa_{\rm hb}\simeq43$. Neither feature is reliable.

So $q=8$ is converged in shape, $q=128$ is converged in its IR peak but its total $\rho_{\rm GW}$ moved by 40% between $N=64$ and 128 (an $N=256$ run would show whether it has settled), and $q=2048$ still needs $N=128$–256: larger $k_{\rm Nyq}$ at the same or smaller $k_{\rm IR}$.

**Today.**
- For $k=4$ the redshift is clean ($w=1/3$ from the start, $\epsilon_{\rm i}=1$): $h^2\Omega_{\rm GW}\simeq1.6\times10^{-5}\,\Omega_{\rm GW}^{(\rm f)}$.
- The peaks today are $h^2\Omega_{\rm GW}\simeq6\times10^{-10}$, $2.5\times10^{-10}$, $7\times10^{-11}$ for $q=8$, 128, 2048, at $f\sim0.1$–0.4 GHz. The spectra extend over $3\times10^7$–$7\times10^9$ Hz, moving to higher $f$ as $q$ grows.
- Weaker coupling therefore gives a **larger** and lower-frequency signal, as in FT. With the Sec. 7 assumptions, the integrated cavity power in the $R=5$ m cavity is $\mathcal P_{\rm RMS}\simeq8\times10^{-11}$, $9\times10^{-12}$, $8\times10^{-13}$ W (80–8000 times $P_{\rm det}$). It is dominated by the lowest cavity resonances, which fall on the IR end of these spectra; the caveats of Sec. 7 apply.

**Next steps.**
- $N=128$ rerun of $q=2048$ (about 10 h on this laptop; $q=128$ at $N=128$ took 5.1 h).
- Off-centre $q$ values (e.g. $q\simeq4.5$, 40, 600) to see the band oscillation of $\Omega_{\rm GW}$ reported by FT."""))

cells.append(md(r"""## Notes and caveats
- **These runs are UV-limited.** $N=64$ with $k_{\rm IR}=0.5$ gives $k_{\max}\simeq\sqrt3\,N k_{\rm IR}/2\simeq28$ (red dotted line). The resonance band ($k\lesssim q_0^{1/4}m\sim10$) is resolved. But after backreaction ($\tilde t\gtrsim100$) the daughter, inflaton and GW spectra keep growing towards $k_{\max}$, and $\Omega_{\rm GW}$ peaks at $k\simeq17$, close to the cutoff. Peak position, amplitude and the final $\rho_{\rm GW}/\rho\sim10^{-4}$ are therefore **not converged**. Repeat at $N=128$–256 with the same $k_{\rm IR}$ (larger $k_{\max}$) before quoting numbers.
- The slow drift of the Friedmann-constraint violation to $10^{-3}$ is a sign of the same UV saturation.
- The early GW signal (before the resonance) is dominated by the initial vacuum fluctuations, which have a UV cutoff at `kCutOff = 20`.
- In Secs. 1–4, $\Omega_{\rm GW}$ is evaluated at the time of the simulation; Sec. 5 redshifts it to today. Today's values depend on the unknown expansion history between the end of the run and the onset of RD ($N_{\rm post}$, $w_{\rm post}$). The default (instant RD) is an upper bound."""))

nb["cells"] = cells
nb["metadata"]["kernelspec"] = {"name": "python3", "display_name": "Python 3", "language": "python"}
import os
nbf.write(nb, os.path.join(os.path.dirname(os.path.abspath(__file__)), "attractor_runs.ipynb"))
print("written")
