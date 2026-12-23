"""Paper 3: score P1-P6 (PREDICTIONS.md, frozen) on the production results. python score_production.py [OUT] > table
Reads OUT/<job>/result.{json,npz} (default paper3/out/production). Error bars: realisation-to-realisation scatter
(SE = sd / sqrt(n) over the 8 realisations, n given). Where the frozen text leaves a choice, the choice is printed
with the result (STAGE2.md lists them)."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import linear as L  # noqa: E402
import production as pr  # noqa: E402
import sim  # noqa: E402

OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "out" / "production"
REAL = [f"s{s}{p}" for s in pr.SEEDS for p in pr.PHASES]
ZT = {2.0: "2.0000", 1.0: "1.0000", 0.5: "0.5000", 0.0: "0.0000"}
lines = []
P = lines.append


def load(job):
    j = OUT / job
    if not (j / "result.json").exists():
        return None
    return json.loads((j / "result.json").read_text()), np.load(j / "result.npz")


def runs(r, c, norm="fa"):
    out = [load(f"{r}_{c}_{norm}_{x}") for x in REAL]
    return [o for o in out if o is not None]


def twin_of(c):
    return "onset" if c in pr.ONSET else c


def mse(v):
    v = np.asarray(v, float)
    return (v.mean(), v.std(ddof=1) / np.sqrt(v.size) if v.size > 1 else np.nan, v.size)


def fmt(m):
    return f"{m[0]:.4f} ± {m[1]:.4f} (n {m[2]})"


def lsr(pk_m, pk_t, kmax):
    k, Pm, modes = pk_m
    s = (k > 0) & (k <= kmax)
    return float(np.sum(modes[s] * Pm[s] / pk_t[1][s]) / np.sum(modes[s]))


def paired_ratios(r, c, norm, key, kmax):
    out = []
    for x in REAL:
        m, t = load(f"{r}_{c}_{norm}_{x}"), load(f"twin_{twin_of(c)}_fa_{x}")
        if m and t:
            out.append(lsr(m[1][key], t[1][key], kmax))
    return out


def bg_of(c):
    return L.flipped(**pr.P1) if c == "flipped" else pr._onset_bg(L, float(c[2:]))


# ---------------------------------------------------------------- P1
P("## P1. Linear scales: P_model/P_twin over k <= 0.05 against [D_model/D_twin]^2, within 1 %\n")
P("Expected from linear.solve from each run's own start (A/B: the core's IC growth rate; C: ic_f, its growing mode).")
P("| variant | coupling | z | sim (mean ± SE, n) | ODE | dev | pass |\n|---|---|---|---|---|---|---|")
p1 = []
import cosmology_sims as cs  # noqa: E402
zi = 1 / sim.A_INIT - 1
for c in ("flipped",) + pr.ONSET:
    bg, base = bg_of(c), None
    tw = L.twin(bg)
    base = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.811)
    fcore = lambda cosmo: cs.Gravity(cosmo, n=16, box=pr.BOX, a_init=sim.A_INIT, steps=pr.STEPS).pm.growth(sim.A_INIT)[1]
    zs = [2.0, 1.0, 0.5, 0.0, zi]
    gt = L.solve(tw, "A", zs, start=(sim.A_INIT, fcore(sim.cosmo_for(tw, "A", base, lcdm=True))))
    for r in ("A", "B1", "B2", "C"):
        if r.startswith("B") and c not in pr.BCOUP:
            continue
        if r == "C":
            b = L.running_g_own(tw.om0, bg.nu, bg.cuts)
            gm = L.solve(b, "C", zs)
        else:
            gm = L.solve(bg, r, zs, start=(sim.A_INIT, fcore(sim.cosmo_for(bg, r, base))))
        for i, z in enumerate(zs[:4]):
            exp = float(((gm.D[i] / gm.D[-1]) / (gt.D[i] / gt.D[-1])) ** 2)
            v = paired_ratios(r, c, "fa", f"pk_{ZT[z]}", 0.05)
            if not v:
                P(f"| {r} | {c} | {z} | not run | {exp:.4f} | | |"); p1.append(None); continue
            m = mse(v); dev = m[0] / exp - 1; ok = bool(abs(dev) < 0.01)
            p1.append(ok)
            P(f"| {r} | {c} | {z} | {fmt(m)} | {exp:.4f} | {dev:+.4f} | {'PASS' if ok else 'FAIL'} |")
P(f"\nP1: {sum(x is True for x in p1)} pass, {sum(x is False for x in p1)} fail, {sum(x is None for x in p1)} not run.\n")

# ---------------------------------------------------------------- P2
P("## P2. B against A at fixed sigma8 today (norm s8): P_B/P_A at z = 0, mode-weighted over 0.5 < k <= 1 h/Mpc\n")
P("Paired per realisation (same phases). Marks: B1/A in the frozen ranges; B2 below B1. 'About half again of the "
  "B1-A gap' has no frozen tolerance: the measured (B2-A)/(B1-A) is reported, no mark.")
P("| coupling | B1/A | mark | pass | B2/A | B2 < B1 | (B2-A)/(B1-A) |\n|---|---|---|---|---|---|---|")
RANGE = {"nu+0.05": (0.95, 0.99), "nu+0.02": (0.98, 1.00), "flipped": (0.93, 0.99)}


def band(pm, pt, lo, hi):
    k, Pm, modes = pm
    s = (k > lo) & (k <= hi)
    return float(np.sum(modes[s] * Pm[s] / pt[1][s]) / np.sum(modes[s]))


for c in pr.BCOUP:
    rr = {}
    for r in ("B1", "B2"):
        v = []
        for x in REAL:
            m, a = load(f"{r}_{c}_s8_{x}"), load(f"A_{c}_s8_{x}")
            if m and a:
                v.append(band(m[1]["pk_0.0000"], a[1]["pk_0.0000"], 0.5, 1.0))
        rr[r] = v
    if not rr["B1"]:
        P(f"| {c} | not run | | | | | |"); continue
    b1, b2 = mse(rr["B1"]), mse(rr["B2"]) if rr["B2"] else (np.nan, np.nan, 0)
    lo, hi = RANGE[c]
    P(f"| {c} | {fmt(b1)} | [{lo}, {hi}] | {'PASS' if lo <= b1[0] <= hi else 'FAIL'} | {fmt(b2)} | "
      f"{'PASS' if b2[0] < b1[0] else 'FAIL'} | {(b2[0] - 1) / (b1[0] - 1):.2f} |")
P("")

# ---------------------------------------------------------------- P3
P("## P3. f_theta_pi - f_delta against psi (k <= k_Nyq/3), and the RSD quadrupole\n")
P("f_delta(k) = (1/2) dlnP/dlna from the closely spaced outputs (central at z = 0.5, one-sided 3-point at z = 0); "
  "f_theta_pi = -P_dt/P_dd (stats.py), per realisation, then the mean per k bin. 'At all z' is scored at z = 0.5 and "
  "0, where f_delta is measured. Mark: every k bin within 2 % of |psi| of psi (B1, B2) or of 0 (A, C). The scale "
  "for A and C is the coupling's exchange psi (for H1: 3 nu); for the onset couplings psi = 3 nu after z_on.")
P("| reading | coupling | z | psi | max_k |diff - target| | 2 % of |psi| | pass |\n|---|---|---|---|---|---|---|")
A05 = pr.A05
dln = 0.02
ztag = lambda a: f"{1 / a - 1:.4f}"
p3 = []
for r, cs_ in (("B1", pr.BCOUP), ("B2", pr.BCOUP), ("A", ("flipped",) + pr.ONSET), ("C", ("flipped",) + pr.ONSET + ("H1",)),
               ("CBC", ("H1",))):
    for c in cs_:
        psi_of = (lambda a: 3 * pr.H1["nu"]) if c == "H1" else (lambda a, b=bg_of(c): float(b.psi(a)))
        for z, a0 in ((0.5, A05), (0.0, 1.0)):
            diffs = []
            for x in REAL:
                o = load(f"{r}_{c}_fa_{x}")
                if not o:
                    continue
                d = o[1]
                if z == 0.5:
                    pm_, pp_ = d[f"pk_{ztag(A05 * np.exp(-dln))}"][1], d[f"pk_{ztag(A05 * np.exp(dln))}"][1]
                    fd = 0.5 * (np.log(pp_) - np.log(pm_)) / (2 * dln)
                else:
                    p0, p1_, p2 = (d[f"pk_{ztag(np.exp(-s * dln))}"][1] for s in (0, 1, 2))
                    fd = 0.5 * (3 * np.log(p0) - 4 * np.log(p1_) + np.log(p2)) / (2 * dln)
                k = d[f"pk_{ZT[z]}"][0]
                tk, pdd, pdt = d[f"tpi_{ZT[z]}"][0], d[f"tpi_{ZT[z]}"][1], d[f"tpi_{ZT[z]}"][2]
                knyq = np.pi * o[0]["n"] / o[0]["box"]
                s = (k > 0) & (k <= knyq / 3)
                ft = np.interp(k[s], tk, -pdt / pdd)
                diffs.append(ft - fd[s])
            if not diffs:
                P(f"| {r} | {c} | {z} | | not run | | |"); p3.append(None); continue
            psi = psi_of(a0)
            target = psi if r.startswith("B") else 0.0
            dm = np.mean(diffs, axis=0)
            worst = float(np.max(np.abs(dm - target)))
            tol = 0.02 * abs(psi)
            ok = worst < tol
            p3.append(ok)
            P(f"| {r} | {c} | {z} | {psi:+.4f} | {worst:.4f} (n {len(diffs)}) | {tol:.4f} | {'PASS' if ok else 'FAIL'} |")
P(f"\nP3 (f_theta - f_delta): {sum(x is True for x in p3)} pass, {sum(x is False for x in p3)} fail.\n")
P("RSD: (P2/P0)_B1 / (P2/P0)_A - 1 at z = 0.5, mode-weighted P2 and P0 over k <= 0.1, fixed sigma8 (s8 runs). "
  "Mark (nu = +0.05): +4 % to +6 %; the other couplings reported without a mark.\n")
P("| coupling | k <= 0.1 | mark | pass | k in (0.3, 0.5] (no mark) |\n|---|---|---|---|---|")
for c in pr.BCOUP:
    v, hk = [], []
    for x in REAL:
        b, a = load(f"B1_{c}_s8_{x}"), load(f"A_{c}_s8_{x}")
        if not (b and a):
            continue
        def q(d, lo, hi):
            k, p0, p2, _, m = d[1]["rsd_0.5000"]
            s = (k > lo) & (k <= hi)
            return np.sum(m[s] * p2[s]) / np.sum(m[s] * p0[s])
        v.append(q(b, 0, 0.1) / q(a, 0, 0.1) - 1)
        hk.append(q(b, 0.3, 0.5) / q(a, 0.3, 0.5) - 1)
    if not v:
        P(f"| {c} | not run | | | |"); continue
    m = mse(v)
    mark = "[0.04, 0.06]" if c == "nu+0.05" else "none"
    ok = ("PASS" if 0.04 <= m[0] <= 0.06 else "FAIL") if c == "nu+0.05" else "-"
    P(f"| {c} | {fmt(m)} | {mark} | {ok} | {fmt(mse(hk))} |")
P("")

# ---------------------------------------------------------------- P4
P("## P4. Haloes at z = 0: n(M)/n_twin(M), fixed primordial amplitude\n")
P("FoF b = 0.2, >= 100 particles; masses from the run's Omega_m today (production.halo_masses). n(M) in a 0.2-dex bin "
  "centred on M, counts pooled over the realisations, SE from the realisation scatter of the per-realisation ratio. "
  "Only masses above 100 particles are scored (1e13 is below: one particle is ~7e11 Msun/h).")
PRED = {("flipped", "A"): (0.93, 0.72, 0.55), ("flipped", "B1"): (0.86, 0.53, 0.31), ("flipped", "B2"): (0.83, 0.47, 0.25),
        ("flipped", "C"): (1.00, 0.99, 0.98), ("nu+0.05", "A"): (0.99, 0.96, 0.93), ("nu+0.05", "B1"): (0.93, 0.70, 0.51),
        ("nu+0.05", "B2"): (0.89, 0.61, 0.39), ("nu+0.05", "C"): (0.99, 0.92, 0.86), ("nu+0.02", "A"): (1.00, 0.99, 0.97),
        ("nu+0.02", "B1"): (0.98, 0.88, 0.79), ("nu+0.02", "B2"): (0.97, 0.85, 0.73), ("nu+0.02", "C"): (0.99, 0.97, 0.94),
        ("nu-0.05", "A"): (1.00, 1.03, 1.06), ("nu-0.05", "C"): (1.01, 1.09, 1.18)}
MS = (1e13, 1e14, 3e14)


def nm(d, M, scale=1.0):
    m = d[1]["halo_mass"] * scale
    lo, hi = M * 10 ** -0.1, M * 10 ** 0.1
    return int(np.sum((m >= lo) & (m < hi)))


def pooled(r, c, norm, M, ref, conv):
    """pooled n(M) ratio of r to ref ('twin' or 'A'), per-realisation ratios, and the run's particle mass.
    conv 'phys': masses with the run's Omega_m today; 'count': with the reference's (Omega_m differences ignored,
    as the frozen halo-model guesses)."""
    num = den = 0; per = []; mp = None
    for x in REAL:
        m = load(f"{r}_{c}_{norm}_{x}")
        t = load(f"twin_{twin_of(c)}_fa_{x}") if ref == "twin" else load(f"{ref}_{c}_{norm}_{x}")
        if not (m and t):
            continue
        s = t[0]["om0_today"] / m[0]["om0_today"] if conv == "count" else 1.0
        a, b = nm(m, M, s), nm(t, M)
        num += a; den += b
        if b:
            per.append(a / b)
        mp = m[0]["om0_today"] * s * 2.775e11 * m[0]["box"] ** 3 / m[0]["n"] ** 3     # Msun/h per initial particle
    return num, den, per, mp


SCORE4 = {}
for conv in ("phys", "count"):
    P(f"### Mass convention '{conv}'\n")
    P("| coupling | reading | M | ratio (pooled counts) | SE (n) | predicted | sign | size (deficit within x1.5) |")
    P("|---|---|---|---|---|---|---|---|")
    signs, sizes = [], []
    for (c, r), pred in PRED.items():
        for M, pv in zip(MS, pred):
            num, den, per, mp = pooled(r, c, "fa", M, "twin", conv)
            if not den:
                P(f"| {c} | {r} | {M:.0e} | no twin halo >= 100 particles in the bin: not scored | | {pv} | | |"); continue
            if M * 10 ** -0.1 < 100 * mp:
                P(f"| {c} | {r} | {M:.0e} | {num / den:.3f} | below 100 particles: not scored | {pv} | | |"); continue
            ratio = num / den
            se = mse(per)
            sign_ok = (ratio < 1) if c != "nu-0.05" else None
            if sign_ok is not None:
                signs.append(sign_ok)
            dp, dm = 1 - pv, 1 - ratio
            size_ok = bool(dp != 0 and dm / dp > 0 and 1 / 1.5 <= dm / dp <= 1.5)
            sizes.append(size_ok)
            P(f"| {c} | {r} | {M:.0e} | {ratio:.3f} ({num}/{den}) | {se[1]:.3f} ({se[2]}) | {pv} | "
              f"{'-' if sign_ok is None else 'PASS' if sign_ok else 'FAIL'} | {'PASS' if size_ok else 'FAIL'} |")
    P("\nB deeper than A (pooled ratios B1 and B2 below A at each scored M, nu > 0):")
    deep = []
    for c in pr.BCOUP:
        for M in MS[1:]:
            rs = {}
            for r in ("A", "B1", "B2"):
                num, den, _, _ = pooled(r, c, "fa", M, "twin", conv)
                rs[r] = num / den if den else np.nan
            ok = bool(rs["B1"] < rs["A"] and rs["B2"] < rs["A"])
            deep.append(ok)
            P(f"- {c}, M {M:.0e}: A {rs['A']:.3f}, B1 {rs['B1']:.3f}, B2 {rs['B2']:.3f}: {'PASS' if ok else 'FAIL'}")
    P("\nFixed sigma8 today (s8 runs): B1/A and B2/A mass functions within 10 % at each scored M:")
    s8 = []
    for c in pr.BCOUP:
        for M in MS[1:]:
            for r in ("B1", "B2"):
                num, den, _, _ = pooled(r, c, "s8", M, "A", conv)
                if den:
                    ok = abs(num / den - 1) <= 0.10
                    s8.append(ok)
                    P(f"- {c} {r}/A at {M:.0e}: {num / den:.3f} (counts {num}/{den}): {'PASS' if ok else 'FAIL'}")
    SCORE4[conv] = (signs, sizes, deep, s8)
    P(f"\n'{conv}': sign {sum(signs)}/{len(signs)} pass; size {sum(sizes)}/{len(sizes)}; B deeper {sum(deep)}/{len(deep)}; "
      f"fixed-sigma8 within 10 % {sum(s8)}/{len(s8)}.\n")
P("Stricter reading (the frozen text does not fix the mass convention): an item passes only if it passes in both.\n")

# ---------------------------------------------------------------- P5
P("## P5. Misplaced mass, flipped model, B: under 1 % of the removed mass (z = 0)\n")
P("| reading | misplaced / removed (mean ± SE, n) | pass |\n|---|---|---|")
bgf = bg_of("flipped")
removed = float(bgf.m(1 / (1 + pr.P1["z2"])) - bgf.m(1 / (1 + pr.P1["z1"])))
for r in ("B1", "B2"):
    v = [o[0]["stats"]["0.0000"]["misplaced"] / removed for o in runs(r, "flipped")]
    if v:
        m = mse(v)
        P(f"| {r} | {m[0]:.3e} ± {m[1]:.1e} (n {m[2]}); max {max(v):.3e} | {'PASS' if m[0] < 0.01 else 'FAIL'} |")
P(f"\nRemoved mass = m(a_z2) - m(a_z1) = {removed:.5f} (rho_m0 V units, as S3a).\n")

# ---------------------------------------------------------------- P6
P("## P6. H1 head-to-head (nu = -0.004, 1024 Mpc/h): P_model/P_LCDM at z = 0\n")
P("| variant | k <= 0.03 | linear | within 0.5 % | k <= 0.2 | range | pass | Bibiano & Croton 1.142 (recorded) |")
P("|---|---|---|---|---|---|---|---|")
tw = L.lcdm(pr.H1["om"])
bgc = L.running_g_own(pr.H1["om"], lambda a: pr.H1["nu"] + 0 * np.asarray(a, float))
gt = L.solve(tw, "A", [zi, 0.0])
import dataclasses  # noqa: E402
g_eff, t = L.bc_delta_g(bgc)
x3 = np.log(L.A_INIT)
f3 = np.interp(x3, t["x"], np.gradient(t["delta"], t["x"])) / np.interp(x3, t["x"], t["delta"])
for r, b, start, rng in (("C", bgc, None, (1.06, 1.08)), ("CBC", dataclasses.replace(bgc, g=g_eff), (L.A_INIT, f3), (1.17, 1.20))):
    gb = L.solve(b, "C", [zi, 0.0], start=start)
    lin = float((gb.D[1] / gt.D[1]) ** 2)
    v03 = paired_ratios(r, "H1", "fa", "pk_0.0000", 0.03)
    v2 = paired_ratios(r, "H1", "fa", "pk_0.0000", 0.2)
    if not v03:
        P(f"| {r} | not run | {lin:.4f} | | | | | |"); continue
    a, b2 = mse(v03), mse(v2)
    P(f"| {r} | {fmt(a)} | {lin:.4f} | {'PASS' if abs(a[0] / lin - 1) < 0.005 else 'FAIL'} | {fmt(b2)} | {rng} | "
      f"{'PASS' if rng[0] <= b2[0] <= rng[1] else 'FAIL'} | {b2[0] / 1.142 - 1:+.3f} |")
hc = {}
for r in ("twin", "C", "CBC"):
    hc[r] = sum(len(o[1]["halo_mass"]) for o in runs(r, "H1"))
P(f"\nHaloes (>= 100 particles, all above ~5e14 Msun/h in this box; 'high mass' read as every scored halo), pooled "
  f"counts: LCDM {hc['twin']}, uniform-G C {hc['C']}, C_BC {hc['CBC']}: "
  f"{'PASS' if hc['C'] > hc['twin'] and hc['CBC'] > hc['C'] else 'FAIL'} (C > LCDM and C_BC > C).\n")
print("\n".join(lines))
