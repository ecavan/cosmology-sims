"""Stage 0 tables and the numbers behind the three written answers (STAGE0.md). Writes paper3/out/*.csv, *.json.
Deterministic except the posterior subsample (seed 0)."""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from scipy.stats import norm

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import linear as L  # noqa: E402
from cosmology_sims.likelihoods.fsigma8 import gold2017, _hda  # noqa: E402

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
ZT = np.array([0, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0])
S8_REF = 0.811            # sigma8 today of every model (fixed today) or of the LCDM twin (fixed primordial amplitude)
OM_EARLY = 0.31           # constant-nu cases: twin Omega_m = early matter density, the same initial conditions
P1 = dict(h=0.6798066036374708, omega_b=0.022215832739135306, omega_bc_star=0.14152664139680046,
          nu=0.08804406390111266, z1=1.22, z2=2.16)
CHAIN = HERE.parents[1] / "cosmology-sims" / "paper" / "out" / \
    "chain_p1_flipped_fixed_bao+sn+cmb+fsigma8_homogeneous_velocity.npy"   # h, omega_b, omega_bc_star, nu_f, sigma8


def readings(bg, b_defined=True):
    """{name: (background, reading)}. B readings only where defined (not for constant nu < 0 to today, ruling 1).
    C_own is the physical running-G model; C_exch_stress is a labelled stress test, not a model."""
    out = {"A": (bg, "A")}
    if b_defined:
        out.update(B1=(bg, "B1"), B2=(bg, "B2"))
    out.update(C_own=(L.running_g_own(L.twin(bg).om0, bg.nu, bg.cuts), "C"),
               C_exch_stress=(L.running_g_on(bg), "C"), LCDM_twin=(L.twin(bg), "A"),
               LCDM_twin_today=(L.lcdm(bg.om0), "A"))
    return out


def table(case, bg, b_defined=True):
    """Ratios to two twins: `twin` (same early matter density, primary) and `twin_today` (same Omega_m today,
    secondary). Fixed primordial for twin_today means the same delta at a_init; its different early matter density
    (transfer function) is ignored, so treat those columns as indicative."""
    rows, rs = [], readings(bg, b_defined)
    ref = {}
    for t in ("LCDM_twin", "LCDM_twin_today"):
        tb = rs[t][0]
        gt = L.solve(tb, "A", ZT)
        lt = L.lensing_amplitude(tb, lambda z, tb=tb, d0=gt.D0: S8_REF * L.solve(tb, "A", z).D / d0)
        ref[t] = (gt, lt)
    gt0 = ref["LCDM_twin"][0]
    for name, (b, r) in rs.items():
        g = L.solve(b, r, ZT)
        row0 = {}
        for t, tag in (("LCDM_twin", ""), ("LCDM_twin_today", "_twin_today")):
            gt, lt = ref[t]
            s_today, s_prim = S8_REF * g.D / g.D0, S8_REF * g.D / gt.D0
            st_today = S8_REF * gt.D / gt.D0
            for norm_, s, fn in (("today", s_today, lambda z: S8_REF * L.solve(b, r, z).D / g.D0),
                                 ("prim", s_prim, lambda z, gt=gt: S8_REF * L.solve(b, r, z).D / gt.D0)):
                row0[f"fs8_{norm_}_over{tag or '_twin'}"] = g.f_theta * s / (gt.f_theta * st_today)
                row0[f"lens_{norm_}_over{tag or '_twin'}"] = L.lensing_amplitude(b, fn) / lt
        s_today, s_prim = S8_REF * g.D / g.D0, S8_REF * g.D / gt0.D0
        for i, z in enumerate(ZT):
            rows.append(dict(case=case, reading=name, z=z, D_over_D0=g.D[i] / g.D0, D_over_twinD0=g.D[i] / gt0.D0,
                             f_delta=g.f_delta[i], f_theta=g.f_theta[i], psi=g.f_theta[i] - g.f_delta[i],
                             sigma8_fixed_today=s_today[i], fs8_fixed_today=g.f_theta[i] * s_today[i],
                             sigma8_fixed_prim=s_prim[i], fs8_fixed_prim=g.f_theta[i] * s_prim[i],
                             S8_fixed_today=S8_REF * np.sqrt(b.om0 / 0.3), S8_fixed_prim=s_prim[0] * np.sqrt(b.om0 / 0.3),
                             **{k: (v[i] if np.ndim(v) else v) for k, v in row0.items()}))
    return rows


def onset_bg(nu, z_on=3.0):
    return L.onset(OM_EARLY * (1 + z_on) ** (3 * nu), nu, z_on)     # om0 today such that om0 m(a_init) = OM_EARLY


CASES = {"flipped_P1": lambda: L.flipped(**P1)}
for nu in (0.02, 0.05, -0.02, -0.05):
    CASES[f"onset_nu{nu:+.2f}_zon3"] = lambda nu=nu: onset_bg(nu)

rows = []
for case, mk in CASES.items():
    rows += table(case, mk(), b_defined=not case.startswith("onset_nu-"))
with open(OUT / "stage0_table.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

# ---- Q2: A, B1, B2 in f sigma8 at z < 1 over the paper-one posterior, vs Gold-2017 errors ----------------------
zd, fs8d, icov, omf = gold2017()
err = np.sqrt(np.diag(np.linalg.inv(icov)))
low = zd < 1
zq = np.linspace(0.02, 1.0, 50)
rng = np.random.default_rng(0)
chain = np.load(CHAIN)
idx = rng.choice(len(chain), 100, replace=False)


def fs8(bg, r, z, s8):
    g = L.solve(bg, r, z)
    return s8 * g.D / g.D0 * g.f_theta


def chi2_min_s8(bg, r):
    """chi2 of Gold-2017 with sigma8 profiled (the model is linear in sigma8), and that sigma8."""
    t = fs8(bg, r, zd, 1.0)
    fid = [lambda zz, o=o: np.sqrt(o * (1 + zz) ** 3 + 1 - o) for o in omf]
    ratio = _hda(lambda z: bg.e(1 / (1 + np.asarray(z))), zd) / np.array([_hda(f, np.array([zi]))[0] for f, zi in zip(fid, zd)])
    u = ratio * t
    s8 = float(u @ icov @ fs8d / (u @ icov @ u))
    v = fs8d - s8 * u
    return float(v @ icov @ v), s8


post = {k: [] for k in ("A_vs_B1", "B2_vs_B1", "A_vs_B2")}
for i in idx:
    h, wb, wbc, nu, s8 = chain[i]
    bg = L.flipped(h, wb, wbc, nu, 1.22, 2.16)
    f = {r: fs8(bg, r, zq, s8) for r in ("A", "B1", "B2")}
    post["A_vs_B1"].append(np.max(np.abs(f["A"] / f["B1"] - 1)))
    post["B2_vs_B1"].append(np.max(np.abs(f["B2"] / f["B1"] - 1)))
    post["A_vs_B2"].append(np.max(np.abs(f["A"] / f["B2"] - 1)))
q = lambda v: dict(median=float(np.median(v)), q25=float(np.percentile(v, 25)), q75=float(np.percentile(v, 75)), n=len(v))
bgp = L.flipped(**P1)
best = {r: chi2_min_s8(bgp, r) for r in ("A", "B1", "B2")}
fb = {r: fs8(bgp, r, zq, S8_REF) for r in ("A", "B1", "B2")}
q2 = dict(posterior_max_rel_diff_z_lt_1=({k: q(v) for k, v in post.items()}),
          bestfit_max_rel_diff_z_lt_1=dict(A_vs_B1=float(np.max(np.abs(fb["A"] / fb["B1"] - 1))),
                                           B2_vs_B1=float(np.max(np.abs(fb["B2"] / fb["B1"] - 1)))),
          gold2017_frac_err_z_lt_1=q(err[low] / fs8d[low]),
          bestfit_chi2_sigma8_profiled={r: dict(chi2=c, sigma8=s) for r, (c, s) in best.items()})

# ---- Q3: uniform removal in the negative-nu phase: cells that would go negative (lognormal estimate) ----------------
import cosmology_sims as cs   # noqa: E402
c = cs.Cosmology(omega_m=OM_EARLY, sigma8=S8_REF)
k = np.geomspace(1e-4, 50, 4000)
pk0 = np.asarray(c.linear_pk(k, 0.0))


def sigma_R(R, Dz):
    x = k * R
    w = 3 * (np.sin(x) - x * np.cos(x)) / x**3
    return Dz * np.sqrt(np.trapezoid(k**3 * pk0 * w**2 / (2 * np.pi**2), np.log(k)))


def lognormal(delta_cut, sig):
    """volume fraction with 1+delta < delta_cut, and E[max(0, delta_cut - (1+delta))] (mass the cap misplaces)."""
    s2 = np.log(1 + sig**2)
    s = np.sqrt(s2)
    mu = -s2 / 2
    u = (np.log(delta_cut) - mu) / s
    vol = norm.cdf(u)
    mass_below = norm.cdf(u - s)                  # E[(1+delta) 1{.}] for a mean-one lognormal
    return float(vol), float(delta_cut * vol - mass_below)


tw = L.twin(bgp)
q3 = {}
for label, nu, a_start, a_end in (("flipped_P1", P1["nu"], 1 / (1 + P1["z2"]), 1 / (1 + P1["z1"])),
                                  ("onset_nu-0.05_zon3", -0.05, 0.25, 1.0),
                                  ("onset_nu-0.02_zon3", -0.02, 0.25, 1.0)):
    dm = 1 - (a_end / a_start) ** (-3 * abs(nu))          # fraction of the mean matter removed over the phase
    out = dict(removed_fraction_of_mean=dm)
    for zlab, a in (("start", a_start), ("end", a_end)):
        Dz = float(L.solve(tw, "A", [1 / a - 1]).D[0] / L.solve(tw, "A", [0.0]).D[0])
        for R in (1.24, 2.48, 5.0):    # top hat with the volume of a 2 and 4 Mpc/h mesh cell, and 5 Mpc/h
            sig = sigma_R(R, Dz)
            vol, mis = lognormal(dm, sig)
            out[f"{zlab}_R{R}"] = dict(sigma_lin=sig, vol_frac_negative=vol, misplaced_over_removed=mis / dm)
    q3[label] = out

# linear-theory effect of the negative phase in B: delta growth across it relative to A
g = {r: L.solve(bgp, r, [P1["z2"] + 1e-9, P1["z1"] + 1e-9]) for r in ("A", "B1", "B2")}
q3["flipped_P1_linear_growth_across_negative_phase"] = {r: float(v.D[1] / v.D[0]) for r, v in g.items()}

json.dump(dict(Q2=q2, Q3=q3), open(OUT / "stage0_answers.json", "w"), indent=1)
print(json.dumps(dict(Q2=q2, Q3=q3), indent=1))
