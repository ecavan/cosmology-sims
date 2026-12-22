"""Round 9 item 3 (shot noise), seed 101 phase +, nu = +0.05 onset, s8, 256^3 / 256 Mpc/h, A, B1, B2 (n 1 each).
Gate: the z = 0 band power (pk_0.0000 rows over 0.5 < k <= 1) bitwise equal to the committed runs (round 5 item 3 for
A and B1, round 7 reference for B2). P_shot = V sum w^2 / (sum w)^2 (V = box^3); P_band = mode-weighted mean P over
0.5 < k <= 1; E_nl = band(P_B/P_A) - 1 and, shot-subtracted, band((P_B - Ps_B)/(P_A - Ps_A)) - 1, at z = 2, 1, 0.5, 0.
    python round9_shot.py NEW_DIR R5_ITEM3 R7_REF"""
import sys
from pathlib import Path

import numpy as np

N, R5, R7 = (Path(a) for a in sys.argv[1:4])
V = 256.0 ** 3
ref = {"A": R5, "B1": R5, "B2": R7}
ld = lambda d, v: np.load(d / f"{v}_nu+0.05_s8_s101p" / "result.npz")
new = {v: ld(N, v) for v in ("A", "B1", "B2")}
ok = True
for v in new:
    a, b = new[v]["pk_0.0000"], ld(ref[v], v)["pk_0.0000"]
    s = (a[0] > 0.5) & (a[0] <= 1.0)
    same = np.array_equal(a[:, s], b[:, s])
    ok &= same
    print(f"GATE {v}: z = 0 band power bitwise equal to the committed run: {same}")
print("GATE " + ("PASS" if ok else "FAIL"))


def band(x, w):
    return float(np.sum(w * x) / np.sum(w))


print("\n| variant | z | sum w | sum w^2 | N | P_shot (Mpc/h)^3 | P_band | P_shot/P_band |\n|---|---|---|---|---|---|---|---|")
ps = {}
for v in ("A", "B1", "B2"):
    for z in ("2.0000", "1.0000", "0.5000", "0.0000"):
        sw, sw2, n = new[v][f"sumw_{z}"]
        k, P, m = new[v][f"pk_{z}"]
        s = (k > 0.5) & (k <= 1.0)
        p_shot = V * sw2 / sw ** 2
        ps[(v, z)] = p_shot
        pb = band(P[s], m[s])
        print(f"| {v} | {float(z)} | {sw:.1f} | {sw2:.1f} | {int(n)} | {p_shot:.4f} | {pb:.3f} | {p_shot / pb:.5f} |")
print("\n| variant | z | E_nl | E_nl, shot-subtracted |\n|---|---|---|---|")
for v in ("B1", "B2"):
    for z in ("2.0000", "1.0000", "0.5000", "0.0000"):
        kb, Pb, m = new[v][f"pk_{z}"]
        Pa = new["A"][f"pk_{z}"][1]
        s = (kb > 0.5) & (kb <= 1.0)
        e = band(Pb[s] / Pa[s], m[s]) - 1
        es = band((Pb[s] - ps[(v, z)]) / (Pa[s] - ps[("A", z)]), m[s]) - 1
        print(f"| {v} | {float(z)} | {100 * e:+.3f} % | {100 * es:+.3f} % |")
