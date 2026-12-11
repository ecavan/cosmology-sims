"""D4 (instructor 2026-12-10, second list; rulings of 2026-12-11): COLA stepping, Gravity(method="cola", steps=20)
(Tassev, Zaldarriaga & Eisenstein 2013, JCAP 06, 036; steps uniform in a). COLA and its reference share the start.
(1) As specified: Gravity(method="cola", steps=20) and the 200-step PM run, both from the default (Zel'dovich) start:
    P(k, z = 0) within 1 % for k <= 0.5 h/Mpc; 128^3, 256 Mpc/h, seed 1, deconv 2, a_init = 0.02. Notes (not marks):
    COLA 2LPT vs the same PM reference; 20-step PM.
(2) Linear regime, measured as for deconv = 3 (B4.2): sigma8 / 10, 128^3, 1024 Mpc/h, deconv 3, P(k, a) / P(k, a_init) per
    shell (k < 0.05 h/Mpc) against [D(a) / D(a_init)]^2 at a = 0.1, 0.25, 0.5 (and 1, reported). Mark (ruling): the COLA
    error and the PM error in this same measurement differ by less than 0.1 % (|worst COLA - worst PM| for a <= 0.5).
    The original marks (2LPT COLA; growth error < 0.1 %) FAILED: d4_cola.original.out.txt.
(3) method="pm" bitwise unchanged: covered by A3 (kz3d harness) and the C4 resume tests; here the default run is compared
    with method="pm" given explicitly.
Marks fixed before the run."""
import sys, time
import numpy as np
import cosmology_sims as cs

ok = True
c = cs.Cosmology()
kw = dict(n=128, box=256.0, seed=1)
t = time.time()
ref = cs.Gravity(c, steps=200, **kw).run_to(z=0).power_spectrum()
ref2 = cs.Gravity(c, steps=200, lpt=2, **kw).run_to(z=0).power_spectrum()
tp = time.time() - t
t = time.time()
co = cs.Gravity(c, steps=20, method="cola", **kw).run_to(z=0).power_spectrum()
tc = time.time() - t
co2 = cs.Gravity(c, steps=20, method="cola", lpt=2, **kw).run_to(z=0).power_spectrum()
pm20 = cs.Gravity(c, steps=20, **kw).run_to(z=0).power_spectrum()
sel = ref.k <= 0.5
w1 = np.abs(co.P[sel] / ref.P[sel] - 1).max()
ok &= w1 < 0.01
print(f"(1) COLA 20 steps vs PM 200 steps, same (Zel'dovich) start, k <= 0.5: worst {w1:.4f} (mark 0.01). Notes: "
      f"COLA 2LPT vs ZA PM-200 {np.abs(co2.P[sel] / ref.P[sel] - 1).max():.4f}, vs 2LPT PM-200 "
      f"{np.abs(co2.P[sel] / ref2.P[sel] - 1).max():.4f}; PM 20 steps vs PM 200: {np.abs(pm20.P[sel] / ref.P[sel] - 1).max():.4f}"
      f"; wall COLA {tc:.0f} s, two PM-200 runs {tp:.0f} s", flush=True)

n, box, a0 = 128, 1024.0, 0.02
lo = cs.Cosmology(sigma8=0.0811)
kf = 2 * np.pi / box
f = np.fft.fftfreq(n, 1 / n)
shell = np.round(np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2)).astype(int).ravel()
use = [s for s in range(1, n // 2) if s * kf < 0.05]
modes = lambda pm: np.abs(np.fft.fftn(pm.deposit(n, 3) - 1).ravel()) ** 2
errs = {}
for name, m, st in (("COLA 20 steps", "cola", 20), ("PM 120 steps per ln(25) (B4.2 control)", "pm", round(120 * np.log(1 / a0) / np.log(25)))):
    g = cs.Gravity(lo, n=n, box=box, seed=1, a_init=a0, steps=st, deconv=3, method=m)
    p0 = modes(g.pm)
    worst = 0.0
    for a in (0.1, 0.25, 0.5, 1.0):
        g.run_to(a=a)
        pa = modes(g.pm)
        want = (g.growth(a) / g.growth(a0)) ** 2
        for s in use:
            sl = shell == s
            worst = max(worst, abs(pa[sl].sum() / p0[sl].sum() / want - 1))
        if a == 0.5:
            w05 = worst
    errs[m] = w05
    print(f"(2) {name}: worst linear growth error {w05:.5f} for a <= 0.5, {worst:.5f} including a = 1", flush=True)
ok &= abs(errs["cola"] - errs["pm"]) < 0.001
print(f"(2) |COLA - PM| = {abs(errs['cola'] - errs['pm']):.5f} (mark 0.001)")

a = cs.Gravity(c, n=32, box=64, seed=2, steps=30).run_to(z=0)
b = cs.Gravity(c, n=32, box=64, seed=2, steps=30, method="pm").run_to(z=0)
same = np.array_equal(a.positions(), b.positions()) and np.array_equal(a.pm.momenta(), b.pm.momenta())
ok &= same
print(f"(3) method='pm' equals the default bitwise: {same}")
print("D4", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
