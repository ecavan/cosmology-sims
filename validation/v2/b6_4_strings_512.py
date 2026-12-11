"""B6.4 (instructor item 3, 2026-12-09): the radiation-era global-string network of example 11 at 512^3, the largest
size that runs comfortably here (evolution ~50 bytes per cell, ~7 GB), against the scaling value of Hiramatsu et al.
2011 (arXiv:1012.5502, abstract: xi = 0.87 +- 0.14 from 512^3 runs; xi = (length / volume) t^2, their eq. 2).

Same physics and parameters as example 11, scaled to n (dx = 1, lam = 2, eta = 1, amp = 0.1, seed 3; conformal time
tau from 4 to tau_end = n / 2, a = tau / tau_end, so cores shrink to one cell at the end; t = tau^2 / (2 tau_end)).
No parameter was changed after seeing a result. Reports xi over time and whether the last five outputs (the scaling
regime) fall in 0.87 +- 0.14. Writes b6_4_strings_512.csv (tau, t, xi) and b6_4_strings_512_end.npz (string points at
tau_end) beside this file.

    PYTHONPATH=... python validation/v2/b6_4_strings_512.py [n]
"""
import sys
import time
from pathlib import Path

import numpy as np
import cosmology_sims as cs

n = int(sys.argv[1]) if len(sys.argv) > 1 else 512
here = Path(__file__).resolve().parent
tau0, tau_end = 4.0, n / 2.0
t0 = time.time()
s = cs.Strings(n, dx=1.0, lam=2.0, eta=1.0, amp=0.1, seed=3)
rows, tau = [], tau0
for t1 in np.linspace(8, tau_end, 40):
    s.evolve_radiation(tau, t1, tau_ref=tau_end)
    tau = t1
    xi = s.xi(tau)
    rows.append((tau, tau**2 / (2 * tau_end), xi))
    print(f"tau = {tau:6.1f}  t = {tau**2 / (2 * tau_end):7.1f}  xi = {xi:.3f}  ({time.time() - t0:.0f} s)", flush=True)
rows = np.array(rows)
tag = "" if n == 512 else f"_{n}"
np.savetxt(here / f"b6_4_strings_512{tag}.csv", rows, delimiter=",", header=f"tau, t, xi; n = {n}", fmt="%.6e")
p = s.strings()
np.savez_compressed(here / f"b6_4_strings_512{tag}_end.npz", points=np.asarray(p, dtype=np.float32), n=n)
late = rows[-5:, 2]
med = float(np.median(late))
inband = bool(np.all(np.abs(late - 0.87) <= 0.14))
print(f"n = {n}: xi over the last five outputs (tau {rows[-5, 0]:.0f}-{tau_end:.0f}): {np.round(late, 3).tolist()}, median {med:.3f}")
print(f"Hiramatsu et al. 2011 band 0.73-1.01: {'reached (all five inside)' if inband else 'not reached'}; "
      f"{len(p)} string points at the end; {time.time() - t0:.0f} s")
