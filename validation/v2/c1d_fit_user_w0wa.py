"""C1d (v2.1, instructor 2026-12-10): likelihoods.fit with a user-written w0wa E(z) reproduces paper one's w0wa best
fit (tag v1.0.1, results/flipped_fit_pantheon+.json, "cpl"): DESI DR2 BAO + Pantheon+ + compressed CMB.
The user E(z): E^2 = E_LCDM^2 + Omega_DE (f_DE(z) - 1), f_DE = (1+z)^(3(1+w0+wa)) exp(-3 wa z/(1+z)).
Pass mark (fixed 2026-12-10 before the run): chi2_min within 0.02 of paper one's; delta chi2 vs LCDM within 0.05 of
paper one's; |dh| < 0.002, |d omega_b| < 5e-5, |d omega_bc| < 5e-4, |d w0| < 0.02, |d wa| < 0.08 (about 0.3 sigma each).
Also writes the corner plot of a short chain (c1d_corner.png; not part of the mark)."""
import json, subprocess, sys, time
from pathlib import Path
import numpy as np
from cosmology_sims import likelihoods as L

here = Path(__file__).resolve().parent
ref = json.loads(subprocess.check_output(["git", "-C", str(here.parents[1]), "show", "v1.0.1:results/flipped_fit_pantheon+.json"]))
rc = ref["cpl"]


def w0wa(h, omega_b, omega_bc, w0, wa):
    e, ode = L.lcdm_E(h, omega_b, omega_bc), L.omega_de(h, omega_b, omega_bc)
    return lambda z: np.sqrt(e(z) ** 2 + ode * ((1 + z) ** (3 * (1 + w0 + wa)) * np.exp(-3 * wa * z / (1 + z)) - 1))


params = {"h": (0.5, 0.9, 0.675), "omega_b": (0.0206, 0.0239, 0.02223), "omega_bc": (0.121, 0.164, 0.1414),
          "w0": (-3.0, 1.0, -0.85), "wa": (-3.0, 2.0, -0.6)}
L.fetch_all()
t = time.time()
res = L.fit(w0wa, params, data=("desi", "pantheon+", "cmb"), chain="--chain" in sys.argv, nsteps=600, burn=200)
tol = {"h": 0.002, "omega_b": 5e-5, "omega_bc": 5e-4, "w0": 0.02, "wa": 0.08}
ok = abs(res.chi2 - rc["chi2"]) < 0.02 and abs(res.dchi2 - rc["dchi2_vs_lcdm"]) < 0.05
for (name, tl), want in zip(tol.items(), rc["x"]):
    got = res.best[name]
    ok &= abs(got - want) < tl
    print(f"{name:9s} {got: .6f}  paper one {want: .6f}  diff {got - want: .2e}  (tol {tl})")
print(f"chi2 {res.chi2:.4f} (paper one {rc['chi2']:.4f}); delta chi2 vs LCDM {res.dchi2:.4f} "
      f"(paper one {rc['dchi2_vs_lcdm']:.4f}); delta AIC {res.daic:.3f}; {time.time() - t:.0f} s")
if res.chain is not None:
    res.corner(here / "c1d_corner.png")
print("C1d", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
