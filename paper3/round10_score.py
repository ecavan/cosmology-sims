"""Round 10: growth history at the production configuration (PREDICTIONS.md "Round 10"), for B1 and B2.
    python round10_score.py OUT     (OUT = paper3/out: round10/hist, round5/item3, round7/ref, round7/twins)
Validity, q and reading as round4_score_hist.py, per variant; no-mark: q at z = 2, 1, 0.5 and q(k) at z = 0, 2.
Test: test_round10_score.py reproduces round 4 item 3 (out/round4/item3.txt) from its committed outputs."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import linear as L  # noqa: E402
import production as pr  # noqa: E402

ZS = [2.0, 1.0, 0.5, 0.0]
SRC = {"A": ("round5/item3", "A_nu+0.05_s8"), "B1": ("round5/item3", "B1_nu+0.05_s8"),
       "B2": ("round7/ref", "B2_nu+0.05_s8"), "T": ("round7/twins", "twin_onset_fa"),
       "H_B1": ("round10/hist", "histv2"), "H_B2": ("round10/hist", "histB2v2")}
REAL = [f"s{s}{p}" for s in range(101, 149) for p in "pm"]
ms = lambda v: (float(np.mean(v)), float(np.std(v, ddof=1) / np.sqrt(len(v))), len(v))
f = lambda m, s, n, d=3: f"{m:.{d}f} ± {s:.{d}f} (n {n})"


def band(m, t, lo, hi):
    s = (m[0] > lo) & (m[0] <= hi)
    return float(np.sum(m[2][s] * m[1][s] / t[1][s]) / np.sum(m[2][s]))


def reading(valid, q):
    m, s, n = q
    return ("INVALID (validity failed); q above is post hoc only" if not valid else
            "history does not explain it (q + 2 SE < 0.5): prediction holds" if m + 2 * s < 0.5
            else "prediction fails (q + 2 SE >= 0.5)")


def score(O, v, src=SRC, real=REAL):
    """Validity, E, q (per z) and q(k) (z = 0, 2) for variant v ("B1" or "B2")."""
    ld = lambda w, x: np.load(Path(O) / src[w][0] / f"{src[w][1]}_{x}" / "result.npz")
    bg = pr._onset_bg(L, 0.05)
    gt, gb = L.solve(L.twin(bg), "A", ZS), L.solve(bg, v, ZS)
    exp = {z: float(((gb.D[i] / gb.D0) / (gt.D[i] / gt.D0)) ** 2) for i, z in enumerate(ZS)}
    data = [(ld(f"H_{v}", x), ld(v, x), ld("A", x), ld("T", x)) for x in real]
    r = {"exp": exp, "val": {}, "E_B": {}, "E_H": {}, "q": {}, "qk": {}}
    for z in ZS:
        k = f"pk_{z:.4f}"
        r["val"][z] = ms([band(h[k], t[k], 0.0, 0.05) / exp[z] - 1 for h, b, a, t in data])
        eb = [band(b[k], a[k], 0.5, 1.0) - 1 for h, b, a, t in data]
        eh = [band(h[k], a[k], 0.5, 1.0) - 1 for h, b, a, t in data]
        r["E_B"][z], r["E_H"][z], r["q"][z] = ms(eb), ms(eh), ms([y / x for x, y in zip(eb, eh)])
    for z in (0.0, 2.0):
        k = f"pk_{z:.4f}"
        kc = data[0][0][k][0]
        qk = np.array([(h[k][1] / a[k][1] - 1) / (b[k][1] / a[k][1] - 1) for h, b, a, t in data])
        r["qk"][z] = [(float(kc[i]), ms(qk[:, i])) for i in np.nonzero(kc <= 1.0)[0]]
    r["valid"] = all(abs(r["val"][z][0]) < 0.005 for z in ZS)
    r["reading"] = reading(r["valid"], r["q"][0.0])
    return r


def report(v, r):
    print(f"\n### {v}\n\n| z | linear expectation | P_hist/P_twin / expectation - 1 | within 0.5 % |\n|---|---|---|---|")
    for z in ZS:
        m, s, n = r["val"][z]
        print(f"| {z} | {r['exp'][z]:.5f} | {100 * m:+.3f} ± {100 * s:.3f} % (n {n}) | {abs(m) < 0.005} |")
    m, s, n = r["q"][0.0]
    print(f"\nz = 0: E_{v} = {f(*r['E_B'][0.0], 4)}; E_H = {f(*r['E_H'][0.0], 4)}; q = {f(m, s, n)}; "
          f"mean + 2 SE = {m + 2 * s:.3f}\nreading: {r['reading']}")
    print("\nno mark, q in the band at other z:\n\n| z | E_B | E_H | q |\n|---|---|---|---|")
    for z in ZS[:3]:
        print(f"| {z} | {f(*r['E_B'][z], 4)} | {f(*r['E_H'][z], 4)} | {f(*r['q'][z])} |")
    for z in (0.0, 2.0):
        print(f"\nno mark, q(k) at z = {z}:\n\n| k | q(k) |\n|---|---|")
        for kc, q in r["qk"][z]:
            print(f"| {kc:.3f} | {f(*q)} |")


if __name__ == "__main__":
    for v in ("B1", "B2"):
        report(v, score(sys.argv[1], v))
