"""Regenerate the tables of P1_GROWTH_REPORT.md (Parts 1-3) that are not printed directly by another script.
    python p1_growth_tables.py            -> p1_growth_tables.md
From p1_results/*.json (written by p1_growth_fit.py via run_p1.sh, run_p1b.sh, run_p1c.sh):
  T1  Part 1 section 4 and Part 2 P2.4 and Part 3 P3.2: posteriors (mean +- sd), (N - burn)/tau, best-fit chi2 by data
      set, delta chi2 / AIC / BIC against LCDM and against w0wa (cpl) on the same data.
  T2  Part 1 section 6: the two RVM BAO+SN+CMB chains (homogeneous / local) agree within Monte Carlo error.
Computed here (no chains needed):
  T3  Part 1 section 2: f sigma8 homogeneous / local - 1 at z = 0, 0.5, 1 and D(0)/D(a = 1e-3), cs.growth, Omega_m 0.297.
  T4  Part 2 P2.2: tanh switches of width w converge to the jump solution (nu = 0.029, 0.074).
  T5  Part 2 P2.2: discretisation of the f sigma8 integrator (n = 3000 vs 30000; jump path vs plain path at nu = 0).
Other tables: Part 1 section 2 tests and Part 2-3 tests -> tests/test_growth.py; P2.5 and the P2.4 velocity check ->
p1b_growth_check.py; P3.3 -> p1c_sigma8.py; figures -> fig_p1_growth*.py."""
import json
import math
from pathlib import Path

import numpy as np

import cosmology_sims as cs
from cosmology_sims.growth import _path
from cosmology_sims.likelihoods.fsigma8 import growth_fs8, growth_path_psi
from cosmology_sims.likelihoods.models import cosmology, flipped_matter, flipped_psi

HERE = Path(__file__).parent
out = []
P = lambda *a: out.append(" ".join(str(x) for x in a))

# T1
R = {f.stem: json.loads(f.read_text()) for f in sorted((HERE / "p1_results").glob("*.json"))}
cpl = {tuple(r["data"]): r for r in R.values() if r["model"] == "cpl"}
P("## T1 fits (n = samples after burn-in; Omega_m, S8 over n_subsample)\n")
P("| tag | rate | n | (N-b)/tau | posterior | chi2 by data set | chi2 | k | vs LCDM dchi2/dAIC/dBIC | vs w0wa dchi2/dAIC/dBIC |")
P("|---|---|---|---|---|---|---|---|---|---|")
for t, r in R.items():
    post = "; ".join(f"{k} {v['mean']:.5g} ± {v['sd']:.3g}" for k, v in r["posterior"].items())
    parts = ", ".join(f"{k} {v:.3f}" for k, v in r["parts"].items())
    c = cpl.get(tuple(r["data"]))
    vc = "—"
    if c:
        d, dk = r["chi2"] - c["chi2"], r["k_params"] - c["k_params"]
        vc = f"{d:+.3f} / {d + 2 * dk:+.3f} / {d + dk * math.log(r['n_data']):+.3f}"
    rate = r.get("growth_rate") or ("density" if r.get("rvm_growth") == "homogeneous" and "fsigma8" in r["data"] else "—")
    P(f"| {t} | {rate} | {r['n_samples']} | {r['n_after_burn_over_tau_max']:.1f} | {post} | {parts} | {r['chi2']:.3f} | "
      f"{r['k_params']} | {r['chi2'] - r['chi2_lcdm']:+.3f} / {r['daic']:+.3f} / {r['dbic']:+.3f} | {vc} |")

# T2
P("\n## T2 RVM BAO+SN+CMB: homogeneous vs local chains (growth does not enter)\n")
a, b = R["rvm_bao+sn+cmb_homogeneous"], R["rvm_bao+sn+cmb_local"]
P(f"best chi2 {a['chi2']:.10g} vs {b['chi2']:.10g}; best fits identical: {a['best'] == b['best']}")
for k in a["posterior"]:
    pa, pb = a["posterior"][k], b["posterior"][k]
    if "mc_se" in pa:
        P(f"- {k}: {pa['mean']:.6g} vs {pb['mean']:.6g}, diff / MC SE = {(pa['mean'] - pb['mean']) / math.hypot(pa['mc_se'], pb['mc_se']):+.2f}")

# T3
P("\n## T3 homogeneous / local growth, same sigma8 today (cs.growth, Omega_m 0.297, sigma8 0.76)\n")
P("| nu | fsigma8 ratio - 1 at z = 0 / 0.5 / 1 | D(0)/D(a=1e-3) ratio - 1 |")
P("|---|---|---|")
for nu in (-5.05e-4, 1e-3, -1e-2, 1e-2):
    c = cs.Cosmology(model="rvm", nu=nu, omega_m=0.297, sigma8=0.76)
    h = cs.growth(c, z=[0, 0.5, 1.0], growth_rate="density")
    l = cs.growth(c, z=[0, 0.5, 1.0], rvm_growth="local")
    Dh, _ = _path(c, None, [0.1], [1.0], nu)
    Dl, _ = _path(c, None, [0.1], [1.0], 0.0)
    r = h.fsigma8 / l.fsigma8 - 1
    P(f"| {nu:+.4g} | {r[0]:+.4%} / {r[1]:+.4%} / {r[2]:+.4%} | {Dh[0, 0] / Dl[0, 0] - 1:+.4%} |")


def flipped(nu, z1=1.22, z2=2.16):
    c = cosmology(0.68, 0.0222, 0.12, model="flipped", nu=nu, z1=z1, z2=z2)
    o = c.omegas()
    E = lambda z: np.array(c.e_of_z(list(np.atleast_1d(np.asarray(z, float)))))
    return E, o["b"] + o["c"], flipped_matter(nu, z1, z2), *flipped_psi(nu, z1, z2)


# T4
P("\n## T4 tanh switches -> jump (max over z = 0, 0.5, 1; smooth n = 40000, jump n = 3000)\n")
P("| nu | w | max abs(D_w/D_jump - 1) | max abs(f_w - f_jump) |")
P("|---|---|---|---|")
xq = np.log(1 / (1 + np.array([0.0, 0.5, 1.0])))
for nu in (0.029, 0.074):
    E, om0, m, psi, jumps = flipped(nu)
    at = lambda xs, ds, fs: (np.interp(xq, xs, ds), np.interp(xq, xs, fs) / np.interp(xq, xs, ds))
    Dj, fj = at(*growth_path_psi(E, om0, m, psi, None, jumps, n=3000))
    for w in (0.08, 0.04, 0.02, 0.01, 0.005):
        ps = lambda a: sum(dp * 0.5 * (1 + np.tanh((np.log(a) - np.log(aj)) / w)) for aj, dp in jumps)
        dps = lambda a: sum(dp * 0.5 / w * (1 - np.tanh((np.log(a) - np.log(aj)) / w) ** 2) for aj, dp in jumps)
        Ds, fs = at(*growth_path_psi(E, om0, m, ps, dps, (), n=40000))
        P(f"| {nu} | {w} | {np.abs(Ds / Dj - 1).max():.1e} | {np.abs(fs - fj).max():.1e} |")

# T5
P("\n## T5 integrator discretisation (fsigma8 at z = 0.02, 0.5, 1, 1.4; density rate)\n")
z = np.array([0.02, 0.5, 1.0, 1.4])
for nu in (0.0, 0.029):
    E, om0, m, psi, jumps = flipped(nu)
    a3 = growth_fs8(E, om0, 0.8, z, matter=m, psi=psi, jumps=jumps, growth_rate="density")
    a30 = growth_fs8(E, om0, 0.8, z, matter=m, psi=psi, jumps=jumps, n=30000, growth_rate="density")
    P(f"- nu = {nu}: jump path n = 3000 vs 30000: {np.abs(a3 / a30 - 1).max():.1e}")
    if nu == 0.0:
        p3, p30 = growth_fs8(E, om0, 0.8, z, matter=m), growth_fs8(E, om0, 0.8, z, matter=m, n=30000)
        P(f"  plain path n = 3000 vs 30000: {np.abs(p3 / p30 - 1).max():.1e}; jump vs plain at n = 30000: "
          f"{np.abs(a30 / p30 - 1).max():.1e}")
(HERE / "p1_growth_tables.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
