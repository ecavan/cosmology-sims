"""Round 3 (d), POST HOC (written after the +2.62 % measurement): linear Kaiser prediction for the RSD quadrupole ratio
(P2/P0)_B1 / (P2/P0)_A - 1 at z = 0.5, nu = +0.05 onset, s8 normalisation (STAGE3 step 2 measured +2.62 ± 0.12 %, n 8).

Kaiser (matter, b = 1): P2/P0 = (4f/3 + 4f^2/7) / (1 + 2f/3 + f^2/5), f the velocity growth rate f_theta
(B: f_theta = f_delta + psi; A: f_theta = f_delta). f from linear.solve, and from the runs' measured
f_theta_pi = -P_dt/P_dd (mode-weighted over k <= 0.1, z = 0.5; B1: round 2 step 2, A: round 1). sigma8(z = 0.5) from
the runs (sqrt of P_B1/P_A over k <= 0.05) is reported; it cancels from P2/P0 in linear theory.
    python round3_kaiser.py STEP2_DIR PRODUCTION_DIR"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import linear as L  # noqa: E402

kaiser = lambda f: (4 * f / 3 + 4 * f * f / 7) / (1 + 2 * f / 3 + f * f / 5)
bg = L.onset(0.31 * (1 + 3.0) ** (3 * 0.05), 0.05, 3.0)
fA = float(L.solve(bg, "A", [0.5]).f_theta[0])
fB = float(L.solve(bg, "B1", [0.5]).f_theta[0])
print(f"linear: f_theta(z = 0.5) A {fA:.4f}, B1 {fB:.4f}; Kaiser P2/P0 A {kaiser(fA):.4f}, B1 {kaiser(fB):.4f}; "
      f"ratio - 1 = {kaiser(fB) / kaiser(fA) - 1:+.4f}")
S2, PR = Path(sys.argv[1]), Path(sys.argv[2])
rows = []
for s in (1, 2, 3, 4):
    for p in "pm":
        b = np.load(S2 / f"B1_nu+0.05_s8_s{s}{p}" / "result.npz")
        a = np.load(PR / f"A_nu+0.05_s8_s{s}{p}" / "result.npz")
        ft = []
        for d in (b, a):
            k, pdd, pdt, ptt, m = d["tpi_0.5000"]
            sel = (k > 0) & (k <= 0.1)
            ft.append(-np.sum(m[sel] * pdt[sel]) / np.sum(m[sel] * pdd[sel]))
        kb, Pb, mb = b["pk_0.5000"]
        Pa = a["pk_0.5000"][1]
        sel = (kb > 0) & (kb <= 0.05)
        s8r = np.sqrt(np.sum(mb[sel] * Pb[sel] / Pa[sel]) / np.sum(mb[sel]))
        rows.append((ft[0], ft[1], kaiser(ft[0]) / kaiser(ft[1]) - 1, s8r))
r = np.array(rows)
ms = lambda v: f"{v.mean():+.4f} ± {v.std(ddof=1) / np.sqrt(len(v)):.4f} (n {len(v)})"
print(f"measured f_theta_pi (k <= 0.1, z = 0.5): B1 {ms(r[:, 0])}, A {ms(r[:, 1])}")
print(f"Kaiser with measured f: ratio - 1 = {ms(r[:, 2])}")
print(f"sigma8(z = 0.5) B1/A from P(k <= 0.05): {ms(r[:, 3])}")
print("measured (STAGE3 step 2): +0.0262 ± 0.0012 (n 8)")
