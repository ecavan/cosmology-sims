"""Round 4 item 1: amplitude scaling of B's large-scale offset (PREDICTIONS.md "Round 4" item 1).
    python round4_score_amp.py DIR05 DIR1 DIR15 PRODUCTION_DIR
dev = (P/P_twin over k <= 0.05 at z = 0, mode-weighted, paired) / ODE [D/D_twin]^2 - 1 (score_production.py's ODE,
from each run's own start), nu = +0.05 onset, fa, seeds 1-4 x 2 phases. r = dev(1.5x)/dev(0.5x), SE by the delta method.
Reading (J: the whole 2-SE interval inside the range): "second order" [6, 12], "amplitude-independent" [0.7, 1.4],
else "unclear". s8 runs: dev_s8 against the fa curve interpolated (power law through 1x and 1.5x) at amplitude
extra_scale; "fits" if within 2 SE (quadrature)."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import cosmology_sims as cs  # noqa: E402
import linear as L  # noqa: E402
import production as pr  # noqa: E402
import sim  # noqa: E402

D = {0.5: Path(sys.argv[1]), 1.0: Path(sys.argv[2]), 1.5: Path(sys.argv[3])}
PROD = Path(sys.argv[4])
REAL = [f"s{s}{p}" for s in (1, 2, 3, 4) for p in "pm"]
bg = pr._onset_bg(L, 0.05)
tw = L.twin(bg)
base = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.811)
fcore = lambda cosmo: cs.Gravity(cosmo, n=16, box=512.0, a_init=sim.A_INIT, steps=pr.STEPS).pm.growth(sim.A_INIT)[1]
zs = [0.0, 1 / sim.A_INIT - 1]
gt = L.solve(tw, "A", zs, start=(sim.A_INIT, fcore(sim.cosmo_for(tw, "A", base, lcdm=True))))


def lsr(m, t):
    s = (m[0] > 0) & (m[0] <= 0.05)
    return float(np.sum(m[2][s] * m[1][s] / t[1][s]) / np.sum(m[2][s]))


ms = lambda v: (float(np.mean(v)), float(np.std(v, ddof=1) / np.sqrt(len(v))), len(v))
for r in ("B1", "B2"):
    gm = L.solve(bg, r, zs, start=(sim.A_INIT, fcore(sim.cosmo_for(bg, r, base))))
    exp = float(((gm.D[0] / gm.D[1]) / (gt.D[0] / gt.D[1])) ** 2)
    dev = {}
    for a, d in D.items():
        v = [lsr(np.load(d / f"{r}_nu+0.05_fa_{x}" / "result.npz")["pk_0.0000"],
                 np.load(d / f"twin_onset_fa_{x}" / "result.npz")["pk_0.0000"]) / exp - 1 for x in REAL]
        dev[a] = ms(v)
    (m05, s05, _), (m15, s15, _) = dev[0.5], dev[1.5]
    ratio = m15 / m05
    se = abs(ratio) * np.hypot(s05 / m05, s15 / m15)
    lo, hi = ratio - 2 * se, ratio + 2 * se
    reading = ("second order" if 6 <= lo and hi <= 12 else "amplitude-independent" if 0.7 <= lo and hi <= 1.4 else "unclear")
    print(f"## {r}  (ODE [D/D_twin]^2 at z = 0: {exp:.5f})")
    for a in (0.5, 1.0, 1.5):
        m, s, n = dev[a]
        print(f"  dev({a}x) = {100 * m:+.4f} ± {100 * s:.4f} % (n {n})")
    print(f"  r = dev(1.5x)/dev(0.5x) = {ratio:.3f} ± {se:.3f}; 2-SE interval [{lo:.3f}, {hi:.3f}] -> {reading}")
    # s8 runs on the curve
    _, _, kw, _ = pr.setup(f"{r}_nu+0.05_s8_s1p")
    A = kw["extra_scale"]
    exp8 = A ** 2 * exp
    v8 = [lsr(np.load(PROD / f"{r}_nu+0.05_s8_{x}" / "result.npz")["pk_0.0000"],
              np.load(PROD / f"twin_onset_fa_{x}" / "result.npz")["pk_0.0000"]) / exp8 - 1 for x in REAL]
    m8, s8, n8 = ms(v8)
    m1, s1, _ = dev[1.0]
    if m1 * m15 > 0:
        w = np.log(A) / np.log(1.5)
        pred = abs(m1) ** (1 - w) * abs(m15) ** w * np.sign(m1)
        spred = abs(pred) * np.hypot((1 - w) * s1 / m1, w * s15 / m15)
        fits = abs(m8 - pred) <= 2 * np.hypot(s8, spred)
        print(f"  s8 runs (amplitude {A:.4f} x fa): dev = {100 * m8:+.4f} ± {100 * s8:.4f} % (n {n8}); fa curve at that "
              f"amplitude {100 * pred:+.4f} ± {100 * spred:.4f} % -> {'fits' if fits else 'does not fit'}")
    else:
        print(f"  s8 runs (amplitude {A:.4f}): dev = {100 * m8:+.4f} ± {100 * s8:.4f} % (n {n8}); dev(1x), dev(1.5x) differ in "
              "sign: no power law, does not fit (J)")
