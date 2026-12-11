"""D1c (instructor 2026-12-10, second list): with growth data off, fit() still gives paper one's w0wa result, through
the built-in "cpl" model (this script) and the user E(z) path (c1d_fit_user_w0wa.py). Reference: v1.0.1
results/flipped_fit_pantheon+.json. Mark (as C1d, fixed before the run): chi2 within 0.02, each parameter within
(h 0.002, omega_b 5e-5, omega_bc 5e-4, w0 0.02, wa 0.08); delta chi2 vs LCDM within 0.05."""
import json, subprocess, sys
from pathlib import Path
from cosmology_sims import likelihoods as L

here = Path(__file__).resolve().parent
ref = json.loads(subprocess.check_output(["git", "-C", str(here.parents[1]), "show", "v1.0.1:results/flipped_fit_pantheon+.json"]))
res = L.fit("cpl", data=["bao", "pantheon+", "cmb"])
tol = dict(zip(res.names, (0.002, 5e-5, 5e-4, 0.02, 0.08)))
ok = abs(res.chi2 - ref["cpl"]["chi2"]) < 0.02 and abs(res.dchi2 - ref["cpl"]["dchi2_vs_lcdm"]) < 0.05
for n, want in zip(res.names, ref["cpl"]["x"]):
    ok &= abs(res.best[n] - want) < tol[n]
    print(f"{n:9s} {res.best[n]: .6f}  paper one {want: .6f}  diff {res.best[n] - want: .1e}")
print(res.summary())
print(f"paper one: chi2 {ref['cpl']['chi2']:.4f}, delta chi2 {ref['cpl']['dchi2_vs_lcdm']:.4f}")
print("D1c", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
