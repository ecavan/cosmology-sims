"""Paper 3 draft: results added from committed outputs (rules in FIGURE_NOTES.md, "Rules for added results").
(i) E(z) = B/A - 1 at z = 2, 1, 0.5, 0; (ii) halo mass function ratio B/A in five mass bins (z = 0); (iii) B1/A by
configuration at z = 0. nu = +0.05 onset. Reads only paper3/out/. No new runs.
    python results_extra.py            (from any directory)"""
import json
from pathlib import Path

import numpy as np

OUT = Path(__file__).resolve().parent.parent / "out"


def band(pm, pt, lo, hi):    # verbatim from score_production.py
    k, Pm, modes = pm
    s = (k > lo) & (k <= hi)
    return float(np.sum(modes[s] * Pm[s] / pt[1][s]) / np.sum(modes[s]))


def mse(v):
    v = np.asarray(v, float)
    return v.mean(), v.std(ddof=1) / np.sqrt(v.size), v.size


def find(dirs, job):
    for d in dirs:
        if (OUT / d / job / "result.npz").exists():
            return OUT / d / job
    raise FileNotFoundError(job)


def real(seeds):
    return [f"s{s}{p}" for s in seeds for p in "pm"]


npz = lambda p: np.load(p / "result.npz")
js = lambda p: json.loads((p / "result.json").read_text())

# ------------------------------------------------------------------ (i) E(z)
R7 = {"A": ["round5/item3"], "B1": ["round5/item3"], "B2": ["round7/ref"]}
X = real(range(101, 149))
job = lambda r, x: find(R7[r], f"{r}_nu+0.05_s8_{x}")
print("## (i) E(z) = B/A - 1, 0.5 < k <= 1, 256^3/256 Mpc/h, s8, seeds 101-148 x 2\n")
print("| z | E(B1) | E(B2) |\n|---|---|---|")
E0 = {}
for z in ("2.0000", "1.0000", "0.5000", "0.0000"):
    row = []
    for r in ("B1", "B2"):
        m, s, n = mse([band(npz(job(r, x))[f"pk_{z}"], npz(job("A", x))[f"pk_{z}"], 0.5, 1.0) - 1 for x in X])
        row.append(f"{100 * m:+.3f} ± {100 * s:.3f} % (n {n})")
        E0[r] = f"{100 * m:+.3f} ± {100 * s:.3f}"
    print(f"| {float(z):g} | " + " | ".join(row) + " |")
gate = {"B1": "+4.012 ± 0.201", "B2": "+13.011 ± 0.272"}    # out/round7/scores.txt, +0.05 row (the gate)
txt = (OUT / "round7" / "scores.txt").read_text()
assert all(f"{gate[r]} %" in txt for r in gate), "gate strings not in scores.txt"
print("\nGate (z = 0 vs out/round7/scores.txt):", "PASS" if E0 == gate else f"MISMATCH {E0} vs {gate}")

# ------------------------------------------------------------------ (ii) HMF ratio
ja = js(job("A", X[0]))
mp = ja["om0_today"] * 2.775e11 * ja["box"] ** 3 / ja["n"] ** 3
edges = [100 * mp * 10 ** (0.4 * i) for i in range(5)] + [np.inf]
for r in ("B1", "B2"):
    for x in X:
        st = js(job(r, x))["stats"]["0.0000"]
        assert st["n0"] / st["total_weight"] < 1, (r, x)       # B originals lighter than A's particles
        assert js(job(r, x))["om0_today"] == ja["om0_today"]
print(f"\n## (ii) n(M) ratio B/A at z = 0, same 96 realisations; m_p = {mp:.4e} Msun/h; bins [lo, hi)\n")
print("| bin (Msun/h) | bin (m_p) | B1/A per-real. mean ± SE (n) | pooled B1/A (counts) | B2/A per-real. (n) | pooled B2/A (counts) |")
print("|---|---|---|---|---|---|")
H = {r: [np.histogram(npz(job(r, x))["halo_mass"], bins=edges)[0] for x in X] for r in ("A", "B1", "B2")}
for i in range(5):
    a = np.array([h[i] for h in H["A"]])
    cells = []
    for r in ("B1", "B2"):
        b = np.array([h[i] for h in H[r]])
        ok = a > 0
        m, s, n = mse(b[ok] / a[ok]) if ok.sum() > 1 else (np.nan, np.nan, int(ok.sum()))
        cells += [f"{m:.4f} ± {s:.4f} (n {n}; {int((~ok).sum())} excl.)", f"{b.sum() / a.sum():.4f} ({b.sum()}/{a.sum()})"]
    hi = "inf" if np.isinf(edges[i + 1]) else f"{edges[i + 1]:.3e}"
    hp = "inf" if np.isinf(edges[i + 1]) else f"{edges[i + 1] / mp:.0f}"
    print(f"| [{edges[i]:.3e}, {hi}) | [{edges[i] / mp:.0f}, {hp}) | " + " | ".join(cells) + " |")
print(f"\nHaloes below 100 m_p (excluded; count is 0 by the >= 100-member cut in A): A {sum(int((npz(job('A', x))['halo_mass'] < edges[0]).sum()) for x in X)}")

# ------------------------------------------------------------------ (iii) B1/A by configuration
CONF = [  # label, norm, dirs, seeds
    ("256^3/512, seeds 1-4", "s8", ["production"], range(1, 5)),
    ("256^3/512, seeds 1-24 (X13)", "s8", ["production", "round3/x2_s8", "round3/x13_s8"], range(1, 25)),
    ("256^3/512, seeds 25-32 (R4 item 3)", "s8", ["round4/item3"], range(25, 33)),
    ("512^3/512, seeds 1-4 (X1)", "s8", ["round3/b_512"], range(1, 5)),
    ("512^3/512, seeds 1-6", "s8", ["round3/b_512"], range(1, 7)),
    ("512^3/512, seeds 1-8", "s8", ["round3/b_512", "round5/item4"], range(1, 9)),
    ("512^3/256, seeds 1-4", "s8", ["round4/box256"], range(1, 5)),
    ("512^3/256, seeds 1-9", "s8", ["round4/box256", "round6/item3"], range(1, 10)),
    ("256^3/256, seeds 101-148", "s8", ["round5/item3"], range(101, 149)),
    ("128^3/128, seeds 201-296", "s8", ["round6/item1"], range(201, 297)),
    ("256^3/128, seeds 201-400", "s8", ["round6/item2"], range(201, 401)),
    ("256^3/512, seeds 1-4", "fa", ["production"], range(1, 5)),
    ("512^3/512, seeds 1-2", "fa", ["round2_n512"], range(1, 3)),
]
print("\n## (iii) B1/A, 0.5 < k <= 1, z = 0, nu = +0.05\n\n| configuration | norm | B1/A |\n|---|---|---|")
for lab, norm, dirs, seeds in CONF:
    v = []
    for x in real(seeds):
        b, a = find(dirs, f"B1_nu+0.05_{norm}_{x}"), find(dirs, f"A_nu+0.05_{norm}_{x}")
        jb, ja_ = js(b), js(a)
        assert (jb["n"], jb["box"], jb["norm"]) == (ja_["n"], ja_["box"], norm)
        v.append(band(npz(b)["pk_0.0000"], npz(a)["pk_0.0000"], 0.5, 1.0))
    m, s, n = mse(v)
    print(f"| {lab} (N {jb['n']}, box {jb['box']:g}) | {norm} | {m:.4f} ± {s:.4f} (n {n}) |")
