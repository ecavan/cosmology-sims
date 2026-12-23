"""R(k) = P_B/P_A at z = 0, nu = +0.05, fixed sigma8, in three configurations, and the k up to which mesh spacings 1 and
0.5 Mpc/h agree in the 128 Mpc/h box (FIGURE_NOTES.md, "R(k) and resolution"). Committed spectra only; not registered.
    python r_of_k.py > r_of_k.txt"""
from pathlib import Path

import numpy as np

O = Path(__file__).resolve().parent.parent / "out"
CFG = {"H": ("256^3/256", 1.0, range(101, 149), {"A": "round5/item3", "B1": "round5/item3", "B2": "round7/ref"}, (1.04012, 1.13011)),
       "L1": ("128^3/128", 1.0, range(201, 297), dict.fromkeys(("A", "B1", "B2"), "round6/item1"), (1.0396, 1.1268)),
       "L05": ("256^3/128", 0.5, range(201, 401), dict.fromkeys(("A", "B1", "B2"), "round6/item2"), (1.0339, 1.1247))}


def load(c):
    """k, N_modes, {B1: r (n, bins), B2: ...} of a configuration"""
    _, _, seeds, src, want = CFG[c]
    P = {v: np.array([np.load(O / d / f"{v}_nu+0.05_s8_s{s}{p}/result.npz")["pk_0.0000"] for s in seeds for p in "pm"])
         for v, d in src.items()}
    k, N = P["A"][0, 0], P["A"][0, 2]
    for q in P.values():
        assert np.allclose(q[:, 0], k, rtol=1e-12) and np.array_equal(q[:, 2], np.broadcast_to(N, q[:, 2].shape))
    r = {v: P[v][:, 1] / P["A"][:, 1] for v in ("B1", "B2")}
    b = (k > 0.5) & (k <= 1)
    for v, w in zip(r, want):
        m = ((r[v][:, b] * N[b]).sum(1) / N[b].sum()).mean()
        assert abs(m - w) < 6e-5, (c, v, m, w)
    return k, N, r


def ms(x):
    return x.mean(0), x.std(0, ddof=1) / len(x) ** 0.5


if __name__ == "__main__":
    D = {c: load(c) for c in CFG}
    print("gates: band means reproduce the committed values in all three configurations\n")
    k1, k5 = D["L1"][0], D["L05"][0]
    m = min(len(k1), len(k5)); nb = int(np.isclose(k1[:m], k5[:m], rtol=1e-9).sum())
    same = np.isclose(k1[:m], k5[:m], rtol=1e-9)
    n0 = m if same.all() else int(np.argmin(same))
    print(f"128 box: {n0} common bins from the lowest k, up to k = {k1[n0 - 1]:.3f}\n")
    for v in ("B1", "B2"):
        d = D["L05"][2][v][:192, :n0] / D["L1"][2][v][:, :n0] - 1
        a, s = ms(d)
        kk = k1[:n0]
        for name, bad in (("(a) |d| <= 2 SE", abs(a) > 2 * s), ("(b) |d| <= 1 %", abs(a) > 0.01), ("(c) |d| + 2 SE <= 1 %", abs(a) + 2 * s > 0.01)):
            i = int(np.argmax(bad)) if bad.any() else n0
            print(f"{v} {name}: holds up to k = " + (f"{kk[i - 1]:.3f}" if i else "none (fails in the first bin)")
                  + (f"; first failure k = {kk[i]:.3f}: d = {100 * a[i]:+.2f} ± {100 * s[i]:.2f} %" if i < n0 else ""))
            print(f"    all failing bins ({bad.sum()} of {n0}): " + (", ".join(f"{x:.3f}" for x in kk[bad]) or "none"))
    print("\nR at fixed k (* above half the Nyquist wavenumber of that mesh)")
    print("| configuration | n | rule | " + " | ".join(f"k = {q}" for q in (1.0, 1.25, 1.5, 2.0)) + " |")
    for c, (lab, h, *_ ) in CFG.items():
        k, _, r = D[c]
        for v in r:
            out = []
            for q in (1.0, 1.25, 1.5, 2.0):
                j = int(np.searchsorted(k, q)); w = (q - k[j - 1]) / (k[j] - k[j - 1])
                a, s = ms((1 - w) * r[v][:, j - 1] + w * r[v][:, j])
                out.append(f"{a:.4f} ± {s:.4f}" + ("*" if q > np.pi / h / 2 else ""))
            print(f"| {lab} | {len(r[v])} | {v} | " + " | ".join(out) + " |")
    for v in ("B1", "B2"):
        d = D["L05"][2][v][:192, :n0] / D["L1"][2][v][:, :n0] - 1
        a, s = ms(d)
        print(f"\n128 box, {v}: k, R(L1, n 192), R(L05, n 400), paired d in % (n 192)")
        x, y = ms(D["L1"][2][v]), ms(D["L05"][2][v])
        for i in range(n0):
            print(f"{k1[i]:.4f}  {x[0][i]:.4f} ± {x[1][i]:.4f}  {y[0][i]:.4f} ± {y[1][i]:.4f}  {100 * a[i]:+.3f} ± {100 * s[i]:.3f}")
    k, _, r = D["H"]
    print("\nheadline 256^3/256 (n 96): k, R(B1), R(B2)")
    x, y = ms(r["B1"]), ms(r["B2"])
    for i in range(len(k)):
        print(f"{k[i]:.4f}  {x[0][i]:.4f} ± {x[1][i]:.4f}  {y[0][i]:.4f} ± {y[1][i]:.4f}")
