"""E3 (instructor 2026-12-11): quintessence background (cosmology_sims.quintessence).
(a) A constant V reproduces flat LCDM: E(a) within 1e-8 for 1e-3 <= a <= 1 (Omega_m = 0.3).
(b) Thawing quintessence vs Scherrer & Sen 2008 (PRD 77, 083515; arXiv:0712.3450), eq. (wpred): w(a) for thawing
    models with w near -1, a function of w_0 and Omega_phi0 only. Their Fig. 4 compares it with V = exp(-lambda phi) at
    Omega_phi0 = 0.7, w_0 = -0.9 and states "typical errors here are delta w <~ 0.005".
    Here: V = exp(-lambda phi), phi_i = 0, frozen initially (phi' = 0 at a = 1e-4), Omega_m = 0.3, lambda tuned so w_0 = -0.9.
Marks (fixed 2026-12-11 before the run): (a) 1e-8; (b) |w_ours - w_SS08| <= 0.005 for 0.3 <= a <= 1."""
import sys
import numpy as np
from scipy.optimize import brentq
from cosmology_sims.quintessence import Quintessence

ok = True
om = 0.3
q = Quintessence(lambda p: 1.0 + 0 * p, lambda p: 0 * p, 0.0, om)
a = np.geomspace(1e-3, 1, 400)
err = np.abs(q.E(a) / np.sqrt(om / a**3 + 1 - om) - 1).max()
ok &= err < 1e-8
print(f"(a) constant V vs LCDM: max |E/E_LCDM - 1| = {err:.2e} (mark 1e-8); w = {q.w(np.array([0.5, 1.0]))}")


def model(lam):
    return Quintessence(lambda p: np.exp(-lam * p), lambda p: -lam * np.exp(-lam * p), 0.0, om)


lam = brentq(lambda l: float(model(l).w(1.0)) + 0.9, 0.1, 1.5, xtol=1e-10)
q = model(lam)
w0, ophi0 = float(q.w(1.0)), float(q.omega_phi(1.0))
aa = np.linspace(0.3, 1, 141)
x = (1 / ophi0 - 1) * aa**-3
ss = (1 + w0) * (np.sqrt(1 + x) - x * np.arctanh(1 / np.sqrt(1 + x))) ** 2 / \
     (1 / np.sqrt(ophi0) - (1 / ophi0 - 1) * np.arctanh(np.sqrt(ophi0))) ** 2 - 1
d = np.abs(q.w(aa) - ss)
ok &= d.max() <= 0.005
print(f"(b) lambda = {lam:.4f}: w_0 = {w0:.5f}, Omega_phi0 = {ophi0:.5f}; max |w - w_SS08| = {d.max():.4f} at a = "
      f"{aa[d.argmax()]:.2f} (mark 0.005); w(a = 0.5) ours {float(q.w(0.5)):.4f}, SS08 {np.interp(0.5, aa, ss):.4f}")
print("E3", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
