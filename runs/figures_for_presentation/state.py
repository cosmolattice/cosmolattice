# Run the notebook (q=128 -> N=128 run) and pickle what the presentation figures need
import pickle, time, sys, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.show = lambda *a, **k: plt.close("all")
t0 = time.time()
ns = {"__name__": "nb"}
exec(open(sys.argv[1]).read(), ns)
plt.close("all")
print("exec", time.time() - t0, "s")
keep = ["sig", "sig8", "f_pli", "pli_a", "pli_b", "h2On_pli", "PRODUCTION", "QSCAN", "QNAME", "QCOL", "kgrid", "mu",
        "meas", "meas_ref", "uv_limited", "names", "lab", "col", "sty", "REF", "RUN_TEX_REF", "Q_REF", "RUN_TEX", "F_PLI"]
out = {k: ns[k] for k in keep}
out["lattice"] = {q: ns["lattice_range"](ns["QNAME"][q]) for q in ns["QSCAN"]}
out["gw_t"] = {n: (ns["data"][n]["GW"]["t"], ns["data"][n]["GW"]["rhoGW_over_rho"]) for n in list(ns["PRODUCTION"]) + list(ns["names"])}
out["S_gw"] = {n: ns["data"][n]["S_gw"][-1] for n in ns["names"]}
cav = ns["make_cavity"](R=5.0, f_max=3e10)
fg = ns["freq_grid"](cav, 1e5, 2e10, n_bg=4000, n_res=30)
out["hdet"] = (fg, ns["P_DET"] / ns["p_rir"](fg, cav))
out["H100"] = ns["H100"]
pickle.dump(out, open(sys.argv[2], "wb"))
