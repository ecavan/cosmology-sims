"""Paper 3 draft: continuum extrapolation of P_B/P_A(k) in the PM mesh spacing h (analysis, not registered on pods).
Method registered in FIGURE_NOTES.md, "Continuum extrapolation: registered method", commit 17b07550, before any
spectrum was loaded. Reads only committed paper3/out/ files. Writes fit_continuum.npz (for fig 5).
    OMP_NUM_THREADS=4 nice -n 15 python fit_continuum.py > fit_continuum.txt"""
import json
import os
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares
from scipy.stats import chi2 as CHI2

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "out"
KMAX, LO, HI = 1.5, 0.5, 1.0
B, SEED = int(os.environ.get("FC_B", 1000)), 20261221   # FC_B: smoke tests only
NODES = np.arange(1, 31) * 2 * np.pi / 128          # M2 nodes, k_j = j 2 pi / 128, j = 1..30


def band(pm, pt, lo, hi):    # verbatim from score_production.py
    k, Pm, modes = pm
    s = (k > lo) & (k <= hi)
    return float(np.sum(modes[s] * Pm[s] / pt[1][s]) / np.sum(modes[s]))


def mse(v):
    v = np.asarray(v, float)
    return v.mean(), v.std(ddof=1) / np.sqrt(v.size), v.size


def seeds(dirs_b, dirs_a, rng_):   # [(dir_B, dir_A, seed range)]
    return [(db, da, s) for db, da, r in zip(dirs_b, dirs_a, rng_) for s in r]


P, X13 = "production", "round3/x13_s8"
CONF = {  # variant: [(N, L, [(dir B, dir A, seed)])]  -- FIGURE_NOTES.md registration table
    "B1": [(256, 512, seeds([P, "round3/x2_s8", X13, "round4/item3"], [P, "round3/x2_s8", X13, "round4/item3"],
                            [range(1, 5), range(5, 9), range(9, 25), range(25, 33)])),
           (512, 512, seeds(["round3/b_512", "round5/item4"], ["round3/b_512", "round5/item4"], [range(1, 7), range(7, 9)])),
           (256, 256, seeds(["round5/item3"], ["round5/item3"], [range(101, 149)])),
           (128, 128, seeds(["round6/item1"], ["round6/item1"], [range(201, 297)])),
           (512, 256, seeds(["round4/box256", "round6/item3"], ["round4/box256", "round6/item3"], [range(1, 5), range(5, 10)])),
           (256, 128, seeds(["round6/item2"], ["round6/item2"], [range(201, 401)]))],
    "B1p": [(256, 512, seeds(["round6/b1p_512box"], [P], [range(1, 5)])),
            (128, 128, seeds(["round6/item1"], ["round6/item1"], [range(201, 297)])),
            (256, 128, seeds(["round6/item2"], ["round6/item2"], [range(201, 401)]))],
    "B2": [(256, 512, seeds([P, "round3/x14_s8", "round3/x14_s8"], [P, "round3/x2_s8", X13],
                            [range(1, 5), range(5, 9), range(9, 25)])),
           (512, 512, seeds(["round5/item1"], ["round3/b_512"], [range(1, 5)])),
           (256, 256, seeds(["round7/ref"], ["round5/item3"], [range(101, 149)])),
           (128, 128, seeds(["round6/item1"], ["round6/item1"], [range(201, 297)])),
           (256, 128, seeds(["round6/item2"], ["round6/item2"], [range(201, 401)]))],
}
NOT_AVAIL = {"B1p": ["512^3/512 (h 1)", "256^3/256 (h 1)", "512^3/256 (h 0.5)"], "B2": ["512^3/256 (h 0.5)"], "B1": []}


def load(v, N, L, jobs):
    rs, bands, kk, mm = [], [], None, None
    for db, da, s in jobs:
        for ph in "pm":
            pb, pa = OUT / db / f"{v}_nu+0.05_s8_s{s}{ph}", OUT / da / f"A_nu+0.05_s8_s{s}{ph}"
            jb, ja = (json.loads((p / "result.json").read_text()) for p in (pb, pa))
            assert (jb["n"], jb["box"], jb["norm"], jb["reading"]) == (N, L, "s8", v), pb
            assert (ja["n"], ja["box"], ja["norm"], ja["reading"]) == (N, L, "s8", "A"), pa
            kb, ka = np.load(pb / "result.npz")["pk_0.0000"], np.load(pa / "result.npz")["pk_0.0000"]
            assert np.array_equal(kb[0], ka[0]) and np.array_equal(kb[2], ka[2]), (pb, "k/modes differ from A")
            sel = ka[0] <= KMAX
            if kk is None:
                kk, mm = ka[0][sel], ka[2][sel]
            assert np.array_equal(kk, ka[0][sel]), pa
            rs.append(kb[1][sel] / ka[1][sel])
            bands.append(band(kb, ka, LO, HI))
    kf = 2 * np.pi / L
    return dict(N=N, L=float(L), h=L / N, k=kk, modes=mm, shell=np.rint(kk / kf).astype(int), r=np.array(rs),
                band=np.array(bands), lab=f"{N}^3/{L:g}")


# ---------------------------------------------------------------- model machinery
def design(cfgs, kind):
    """points of all cfgs -> (G, info). M1: group index per point (R0 per (box, shell)); M2: dense interp matrix."""
    if kind == "M1":
        keys = sorted({(c["L"], b) for c in cfgs for b in c["shell"]})
        ix = {kb: i for i, kb in enumerate(keys)}
        return [np.array([ix[(c["L"], b)] for b in c["shell"]]) for c in cfgs], keys, [np.ones(len(c["k"]), bool) for c in cfgs]
    masks = [(c["k"] >= NODES[0]) & (c["k"] <= NODES[-1]) for c in cfgs]
    return [interp(c["k"][m]) for c, m in zip(cfgs, masks)], None, masks


def interp(k):
    G = np.zeros((len(k), len(NODES)))
    j = np.clip(np.searchsorted(NODES, k) - 1, 0, len(NODES) - 2)
    t = (k - NODES[j]) / (NODES[j + 1] - NODES[j])
    G[np.arange(len(k)), j], G[np.arange(len(k)), j + 1] = 1 - t, t
    return G


def mfac(theta, k, h, L):
    a, p = theta[0], theta[1]
    b = theta[2] if len(theta) > 2 else 0.0
    return (1 + a * (k * h) ** p) * (1 + b / L)


class Fit:
    def __init__(self, cfgs, kind, box_term=False):
        self.cfgs, self.kind, self.box_term = cfgs, kind, box_term
        Gs, self.keys, self.masks = design(cfgs, kind)
        self.k = np.concatenate([c["k"][m] for c, m in zip(cfgs, self.masks)])
        self.h = np.concatenate([np.full(m.sum(), c["h"]) for c, m in zip(cfgs, self.masks)])
        self.L = np.concatenate([np.full(m.sum(), c["L"]) for c, m in zip(cfgs, self.masks)])
        self.cid = np.concatenate([np.full(m.sum(), i) for i, m in enumerate(self.masks)])
        self.G = np.concatenate(Gs) if kind == "M1" else np.vstack(Gs)
        self.nR0 = len(self.keys) if kind == "M1" else len(NODES)
        self.se = np.concatenate([(c["r"].std(0, ddof=1) / np.sqrt(len(c["r"])))[m] for c, m in zip(cfgs, self.masks)])
        self.w = 1 / self.se ** 2
        self.y0 = self.ybar([None] * len(cfgs))

    def ybar(self, idx):
        return np.concatenate([(c["r"] if ix is None else c["r"][ix]).mean(0)[m]
                               for c, m, ix in zip(self.cfgs, self.masks, idx)])

    def R0(self, theta, y):
        m = mfac(theta, self.k, self.h, self.L)
        if self.kind == "M1":
            return np.bincount(self.G, self.w * m * y, self.nR0) / np.bincount(self.G, self.w * m * m, self.nR0)
        sw = np.sqrt(self.w)
        return np.linalg.lstsq((sw * m)[:, None] * self.G, sw * y, rcond=None)[0]

    def model(self, theta, R0):
        base = R0[self.G] if self.kind == "M1" else self.G @ R0
        return base * mfac(theta, self.k, self.h, self.L)

    def resid(self, theta, y):
        return np.sqrt(self.w) * (y - self.model(theta, self.R0(theta, y)))

    def solve(self, y, starts):
        lo, hi = [-10, 0.1] + ([-100] if self.box_term else []), [10, 8] + ([100] if self.box_term else [])
        best = None
        for x0 in starts:
            s = least_squares(self.resid, x0, args=(y,), bounds=(lo, hi), method="trf", ftol=1e-12, xtol=1e-12,
                              gtol=1e-12, max_nfev=2000)
            c2 = float(np.sum(s.fun ** 2))
            if s.status > 0 and np.isfinite(c2) and (best is None or c2 < best[1]):
                best = (s.x.copy(), c2)
        return best                                             # None = failed

    @property
    def dof(self):
        return len(self.y0) - self.nR0 - (3 if self.box_term else 2)

    def starts(self):
        return [[a0, p0] + ([0.0] if self.box_term else []) for p0 in (0.5, 1, 2, 3, 4, 6) for a0 in (-0.01, 0.01)]


def r0_band(fit, theta, R0, c):
    """band() of R0 over 0.5 < k <= 1 on configuration c's bins and modes (M1: c's box)."""
    s = (c["k"] > LO) & (c["k"] <= HI)
    if fit.kind == "M1":
        ix = {kb: i for i, kb in enumerate(fit.keys)}
        r0 = np.array([R0[ix[(c["L"], b)]] for b in c["shell"][s]])
    else:
        r0 = interp(c["k"][s]) @ R0
    return r0, s


def predict(fit, theta, R0, c):
    if fit.kind == "M1" and not all((c["L"], b) in set(fit.keys) for b in c["shell"][(c["k"] > LO) & (c["k"] <= HI)]):
        return np.nan
    r0, s = r0_band(fit, theta, R0, c)
    m = mfac(theta, c["k"][s], c["h"], c["L"])
    return float(np.sum(c["modes"][s] * r0 * m) / np.sum(c["modes"][s]))


def R0band(fit, R0, c):
    r0, s = r0_band(fit, None, R0, c)
    return float(np.sum(c["modes"][s] * r0) / np.sum(c["modes"][s]))


def run_boot(fit, sol, idx, extra):
    """refit on each resample from the full-sample solution; extra(theta, R0) -> dict of derived values"""
    vals, fail, atb = [], 0, 0
    for i in range(B):
        y = fit.ybar([None if ix is None else ix[i] for ix in idx])
        s = fit.solve(y, [sol[0]])
        if s is None:
            fail += 1; continue
        atb += min(abs(s[0][1] - 0.1), abs(s[0][1] - 8)) < 1e-3
        vals.append(dict(a=s[0][0], p=s[0][1], **({"b": s[0][2]} if fit.box_term else {}), **extra(s[0], fit.R0(s[0], y))))
    return vals, fail, atb


def atbound(th):
    return bool(min(abs(th[1] - 0.1), abs(th[1] - 8)) < 1e-3)


def pm(full, vals, key, f="{:+.4f}"):
    v = np.array([d[key] for d in vals])
    return f"{f.format(full)} ± {f.format(np.std(v, ddof=1)).lstrip('+')}"


# ---------------------------------------------------------------- run
rng = np.random.default_rng(SEED)
DATA = {v: [load(v, N, L, j) for N, L, j in CONF[v]] for v in CONF}
IDX = {v: [rng.integers(0, len(c["r"]), size=(B, len(c["r"]))) for c in DATA[v]] for v in CONF}
SAVE = {}

print("# Continuum extrapolation of P_B/P_A(k), z = 0, nu = +0.05, s8 (analysis, not registered on pods)")
print(f"# Method: FIGURE_NOTES.md (registration commit 17b07550). B = {B} bootstrap resamples, rng seed {SEED}.\n")
print("## Configurations used (bins with centre k <= 1.5)\n\n| variant | N^3/L | h | n | bins | band B/A, 0.5 < k <= 1 (mean ± SE) |\n|---|---|---|---|---|---|")
for v, cs in DATA.items():
    for c in cs:
        m, s, n = mse(c["band"])
        print(f"| {v} | {c['lab']} | {c['h']:g} | {n} | {len(c['k'])} | {m:.4f} ± {s:.4f} (n {n}) |")
    for x in NOT_AVAIL[v]:
        print(f"| {v} | {x} | | not available, excluded | | |")

# mode-count check within a box (registered: a mismatch is a deviation)
for v, cs in DATA.items():
    for c1 in cs:
        for c2 in cs:
            if c1["L"] == c2["L"] and c1 is not c2:
                common = np.intersect1d(c1["shell"], c2["shell"])
                m1 = c1["modes"][np.isin(c1["shell"], common)]
                m2 = c2["modes"][np.isin(c2["shell"], common)]
                assert np.array_equal(m1, m2), ("DEVIATION: mode counts differ in box", v, c1["lab"], c2["lab"])
print("\nMode counts per shell agree between configurations of the same box (checked, all variants).")

for v, cs in DATA.items():
    print(f"\n# {v}\n")
    best_cfg = {L: max((c for c in cs if c["L"] == L), key=lambda c: len(c["r"])) for L in sorted({c["L"] for c in cs})}
    # ---- M1 full fit
    f1 = Fit(cs, "M1")
    sol = f1.solve(f1.y0, f1.starts())
    R0 = f1.R0(sol[0], f1.y0)
    ext = lambda th, r0, f=f1: {f"R0_{L:g}": R0band(f, r0, c) for L, c in best_cfg.items()}
    vals, fail, atb = run_boot(f1, sol, IDX[v], ext)
    full = ext(sol[0], R0)
    print(f"## M1 full fit (all spacings): points {len(f1.y0)}, R0 parameters {f1.nR0}, dof {f1.dof}")
    print(f"a = {pm(sol[0][0], vals, 'a')}, p = {pm(sol[0][1], vals, 'p', '{:.3f}')} (bootstrap SE; {len(vals)} of {B} "
          f"refits converged, failed fraction {fail / B:.3f}, at p bound {atb / B:.3f}; full-sample p at bound: "
          f"{min(abs(sol[0][1] - 0.1), abs(sol[0][1] - 8)) < 1e-3})")
    print(f"chi^2 = {sol[1]:.1f}, chi^2/dof = {sol[1] / f1.dof:.3f} (dof {f1.dof}), p-value {CHI2.sf(sol[1], f1.dof):.3g}")
    for L, c in best_cfg.items():
        print(f"R0 band, box {L:g} (bins/modes of {c['lab']}): {pm(full[f'R0_{L:g}'], vals, f'R0_{L:g}', '{:.4f}')}")
    res = (f1.y0 - f1.model(sol[0], R0)) / f1.se
    kh = f1.k * f1.h
    single = {L for L in set(f1.L) if len(set(f1.h[f1.L == L])) == 1}
    print("\nResiduals (Rbar - model)/SE by spacing. Points in a box fitted at one spacing only have residual 0 by"
          " construction (R0 per (box, bin) fits them exactly); they are counted in the last column.\n")
    print("| h | points | chi^2/points | p-value | configurations (n) | points fitted exactly |\n|---|---|---|---|---|---|")
    for h in sorted(set(f1.h), reverse=True):
        s = f1.h == h
        c2 = float(np.sum(res[s] ** 2))
        labs = ", ".join(f"{c['lab']} (n {len(c['r'])})" for c in cs if c["h"] == h)
        print(f"| {h:g} | {s.sum()} | {c2 / s.sum():.3f} | {CHI2.sf(c2, s.sum()):.3g} | {labs} | {int(np.sum(s & np.isin(f1.L, list(single))))} |")
    edges = np.arange(0, 3.25, 0.25)
    print("\nMean residual per spacing in k h bins of width 0.25 (mean ± sd/sqrt(m) over the m points; m):\n")
    print("| k h | " + " | ".join(f"h {h:g}" for h in sorted(set(f1.h), reverse=True)) + " |\n" + "|---" * (1 + len(set(f1.h))) + "|")
    for lo, hi in zip(edges[:-1], edges[1:]):
        cells = []
        for h in sorted(set(f1.h), reverse=True):
            s = (f1.h == h) & (kh > lo) & (kh <= hi)
            cells.append("" if s.sum() < 2 else f"{res[s].mean():+.2f} ± {res[s].std(ddof=1) / np.sqrt(s.sum()):.2f} ({s.sum()})")
        print(f"| ({lo:.2f}, {hi:.2f}] | " + " | ".join(cells) + " |")
    SAVE[f"{v}_kh"], SAVE[f"{v}_res"], SAVE[f"{v}_h"] = kh, res, f1.h
    SAVE[f"{v}_n"] = np.array([[c["h"], len(c["r"]), c["L"], c["N"]] for c in cs])

    # ---- test: train on h = 2 and 1, predict h = 0.5 per box
    print("\n## Test: fit on h = 2 and h = 1 only, predict the h = 0.5 band ratio per box\n")
    tr = [i for i, c in enumerate(cs) if c["h"] in (2.0, 1.0)]
    targets = {128.0: "256^3/128", 256.0: "512^3/256"}
    for kind in ("M1", "M2"):
        tag = "primary (M1)" if kind == "M1" else "secondary (M2a, R0 shared across boxes)"
        ft = Fit([cs[i] for i in tr], kind)
        boxes_h = {}
        for c in ft.cfgs:
            boxes_h.setdefault(c["L"], set()).add(c["h"])
        ident = kind == "M2" or any(len(hs) > 1 for hs in boxes_h.values())
        print(f"### {tag}: training {', '.join(c['lab'] + ' (h ' + format(c['h'], 'g') + ', n ' + str(len(c['r'])) + ')' for c in ft.cfgs)}")
        if not ident:
            print("a, p not identified by the training set (no box with both h = 2 and h = 1): prediction NOT POSSIBLE under M1.\n")
            continue
        st = ft.solve(ft.y0, ft.starts())
        R0t = ft.R0(st[0], ft.y0)
        tgt = {L: next((c for c in cs if c["lab"] == lab), None) for L, lab in targets.items()}
        ext = lambda th, r0, f=ft: {f"pred_{L:g}": (predict(f, th, r0, c) if c is not None else np.nan) for L, c in tgt.items()}
        vt, ftl, atb = run_boot(ft, st, [IDX[v][i] for i in tr], ext)
        full = ext(st[0], R0t)
        print(f"points {len(ft.y0)}, R0 parameters {ft.nR0}, dof {ft.dof}; a = {pm(st[0][0], vt, 'a')}, "
              f"p = {pm(st[0][1], vt, 'p', '{:.3f}')}; chi^2/dof = {st[1] / ft.dof:.3f}; refits converged {len(vt)} of {B} "
              f"(failed fraction {ftl / B:.3f}, at p bound {atb / B:.3f}); full-sample p at bound: {atbound(st[0])}\n")
        print("| box | h = 0.5 configuration | predicted | measured (n) | |pred - meas| | 2 sqrt(SE_p^2 + SE_m^2) | verdict |\n|---|---|---|---|---|---|---|")
        for L, lab in targets.items():
            c = tgt[L]
            if c is None:
                print(f"| {L:g} | {lab} | -- | not available | | | NOT POSSIBLE (no h = 0.5 measurement for {v} in this box) |")
                continue
            if not np.isfinite(full[f"pred_{L:g}"]):
                print(f"| {L:g} | {lab} | -- | | | | NOT POSSIBLE (no training data in this box) |")
                continue
            pv = np.array([d[f"pred_{L:g}"] for d in vt])
            sp = np.std(pv, ddof=1)
            m, s, n = mse(c["band"])
            d, lim = abs(full[f"pred_{L:g}"] - m), 2 * np.hypot(sp, s)
            verdict = "model predicts the fine mesh" if d <= lim else "does not predict (FAIL)"
            print(f"| {L:g} | {lab} | {full[f'pred_{L:g}']:.4f} ± {sp:.4f} | {m:.4f} ± {s:.4f} (n {n}) | {d:.4f} | {lim:.4f} | {verdict} |")
        print()

    # ---- box term: M2a (b = 0) and M2b (b free), all spacings
    print("## Box term: M2 (R0(k) shared across boxes, piecewise linear on 30 nodes), all spacings\n")
    out = {}
    for bt in (False, True):
        f2 = Fit(cs, "M2", box_term=bt)
        s2 = f2.solve(f2.y0, f2.starts())
        v2, fl2, at2 = run_boot(f2, s2, IDX[v], lambda th, r0: {})
        out[bt] = (f2, s2, v2, fl2, at2)
        name = "M2b (b free)" if bt else "M2a (b = 0)"
        bs = f", b = {pm(s2[0][2], v2, 'b', '{:+.3f}')} Mpc/h" if bt else ""
        print(f"{name}: points {len(f2.y0)} (of {sum(len(c['k']) for c in cs)}), dof {f2.dof}; a = {pm(s2[0][0], v2, 'a')}, "
              f"p = {pm(s2[0][1], v2, 'p', '{:.3f}')}{bs}; chi^2 = {s2[1]:.1f}, chi^2/dof = {s2[1] / f2.dof:.3f}; "
              f"refits converged {len(v2)} of {B} (failed fraction {fl2 / B:.3f}, at p bound {at2 / B:.3f}); full-sample p at bound: {atbound(s2[0])}")
    dc = out[False][1][1] - out[True][1][1]
    print(f"Delta chi^2 = chi^2(M2a) - chi^2(M2b) = {dc:.2f} (1 parameter), chi^2_1 p-value {CHI2.sf(max(dc, 0), 1):.3g}")

np.savez(HERE / "fit_continuum.npz", **SAVE)
