import numpy as np
C = 2.99792458e8; H100 = 1e5 / 3.0856775814913673e22; T = 3.15576e7; RE = 6.371e6
trapz = getattr(np, "trapezoid", None) or np.trapz
f, asd = np.loadtxt("aLIGODesign.txt").T
Sn = asd**2

def det(lat, lon, azx, azy):
    # vertex position and detector tensor d = (x x - y y)/2; arm azimuths in degrees clockwise from North
    la, lo = np.radians(lat), np.radians(lon)
    up = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    east = np.array([-np.sin(lo), np.cos(lo), 0.0])
    north = np.cross(up, east)
    arm = lambda az: np.cos(np.radians(az)) * north + np.sin(np.radians(az)) * east
    x, y = arm(azx), arm(azy)
    return RE * up, 0.5 * (np.outer(x, x) - np.outer(y, y))

# LHO / LLO (Althouse et al. 2001; vertex coordinates from LAL)
rH, dH = det(46.45528, -119.40767, 324.0, 234.0)
rL, dL = det(30.56289, -90.77424, 252.3, 162.3)

# normalized overlap reduction function: gamma = (5/8pi) sum_A int dOmega e^{i 2pi f n.dx/c} F1^A F2^A
nth, nph = 400, 800
th = (np.arange(nth) + 0.5) * np.pi / nth; ph = (np.arange(nph) + 0.5) * 2 * np.pi / nph
TH, PH = np.meshgrid(th, ph, indexing="ij")
n = np.stack([np.sin(TH) * np.cos(PH), np.sin(TH) * np.sin(PH), np.cos(TH)], -1)
u = np.stack([np.cos(TH) * np.cos(PH), np.cos(TH) * np.sin(PH), -np.sin(TH)], -1)
v = np.stack([-np.sin(PH), np.cos(PH), 0 * PH], -1)
ep = u[..., :, None] * u[..., None, :] - v[..., :, None] * v[..., None, :]
ex = u[..., :, None] * v[..., None, :] + v[..., :, None] * u[..., None, :]
F = lambda d, e: np.einsum("ab,...ab->...", d, e)
corr = F(dH, ep) * F(dL, ep) + F(dH, ex) * F(dL, ex)
dOm = np.sin(TH) * (np.pi / nth) * (2 * np.pi / nph)
proj = n @ (rH - rL) / C
gamma = np.array([5 / (8 * np.pi) * np.sum(corr * np.cos(2 * np.pi * fi * proj) * dOm) for fi in f])
print(f"H1-L1 separation {np.linalg.norm(rH - rL) / 1e3:.0f} km (light time {np.linalg.norm(rH - rL) / C * 1e3:.1f} ms)")
print(f"gamma(f -> 0) = {gamma[0]:.3f}   (literature: -0.89)")
z = f[np.argmax(np.diff(np.sign(gamma)) != 0)]
print(f"first zero of gamma at {z:.0f} Hz (literature: ~64 Hz)")

# --- coherent (continuous, monochromatic) source -------------------------------------------
# h(t) = F+ h+ + Fx hx, sky/polarization-averaged <F+^2> = <Fx^2> = 1/5; matched filter over T:
# SNR^2 = (2/S_n) int h(t)^2 dt = h0^2 (2/5) T / S_n   ->   h0_min = SNR sqrt(5/2) sqrt(S_n/T)   (one detector)
SNR = 1.0
h0_1 = SNR * np.sqrt(2.5 * Sn / T)
h0_2 = h0_1 / np.sqrt(2)                 # H1 + L1 combined coherently (equal noise)
# --- stochastic background ------------------------------------------------------------------
# single-detector noise in h^2 Omega units: Omega_n = 10 pi^2 f^3 S_n / (3 H100^2)
# H1-L1 cross-correlation: Omega_eff = 10 pi^2 f^3 S_n / (3 H100^2 |gamma|),  SNR^2 = 2T int (Omega/Omega_eff)^2 df
Om1 = 10 * np.pi**2 * f**3 * Sn / (3 * H100**2)
Oeff = Om1 / np.maximum(np.abs(gamma), 1e-3)
fref = 25.0
betas = np.linspace(-8, 8, 161)
amp = np.array([SNR / np.sqrt(2 * T * trapz(((f / fref)**b / Oeff)**2, f)) for b in betas])
pli = np.max(amp[:, None] * (f[None, :] / fref)**betas[:, None], axis=0)
A0 = amp[np.argmin(abs(betas))]; A23 = amp[np.argmin(abs(betas - 2 / 3))]
print(f"flat spectrum (beta=0): h2Omega = {A0:.1e} at SNR=1, 1 yr;  beta=2/3 at 25 Hz: {A23:.1e}")
print(f"min PLI = {pli.min():.1e} at {f[np.argmin(pli)]:.0f} Hz")
# coherent h0 written as h^2 Omega (the same conversion we applied to the cavity paper: h_c -> h0)
Om_coh = 2 * np.pi**2 / 3 * (f * h0_2 / H100)**2
hc_n = np.sqrt(f * Sn)
for fx in [10, 25, 50, 100, 300, 1000]:
    i = np.argmin(abs(f - fx))
    print(f"f={f[i]:6.0f}: ASD={asd[i]:.1e}  sqrt(fS)={hc_n[i]:.1e}  h0(1yr,H+L)={h0_2[i]:.1e}  gamma={gamma[i]:+.2f}  "
          f"Om_n(1 det)={Om1[i]:.1e}  Om_eff={Oeff[i]:.1e}  PLI={pli[i]:.1e}  h0->Om={Om_coh[i]:.1e}")
np.savez("ligo.npz", f=f, asd=asd, gamma=gamma, h0_1=h0_1, h0_2=h0_2, Om1=Om1, Oeff=Oeff, pli=pli, Om_coh=Om_coh, hc_n=hc_n)
