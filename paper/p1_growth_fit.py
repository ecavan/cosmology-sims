"""Paper-one growth test: fit LCDM or RVM with the installed package's likelihoods.fit (emcee chain).
    python p1_growth_fit.py MODEL DATA GROWTH [NWALKERS NSTEPS BURN [FIXED]]
    e.g.  rvm bao,sn,cmb,fsigma8 homogeneous 32 8000 1500;   flipped bao,sn,cmb homogeneous 32 8000 1500 z1=1.22,z2=2.16
GROWTH: "homogeneous" (the default for rvm and flipped) or "local" (the only option up to 2.1.3); used by rvm and
flipped. "homogeneous:velocity" / "homogeneous:density" also sets fit(growth_rate=...) (the package default is velocity;
Parts 1-2 used density). With f sigma8 data and homogeneous growth the tag gets "_velocity" for the velocity rate, so the
Part 1-2 (density) results keep their names. FIXED: name=value pairs held fixed (fit(fixed=...)); the tag gets "_fixed".
Writes out/chain_p1_TAG.npy (flat chain after burn-in; not in git) and p1_results/TAG.json: best fit, chi2 by data set,
LCDM on the same data (delta chi2, AIC, BIC), posterior mean, sd and Monte Carlo SE of every parameter, derived
Omega_m (= omega_b + omega_c + massive nu, from the model's Background), H0, sigma8, S8 = sigma8 sqrt(Omega_m / 0.3),
autocorrelation times and (N - burn) / tau_max."""
import json
import sys
import time
from pathlib import Path

import numpy as np

import cosmology_sims.likelihoods as L
from cosmology_sims.likelihoods.models import PARAMS, theory

HERE = Path(__file__).parent
model, data = sys.argv[1], sys.argv[2].split(",")
growth, _, rate = sys.argv[3].partition(":")
rate = rate or "velocity"
nw, ns, burn = (int(v) for v in sys.argv[4:7]) if len(sys.argv) > 6 else (32, 8000, 1500)
fixed = {k: float(v) for k, v in (kv.split("=") for kv in sys.argv[7].split(","))} if len(sys.argv) > 7 else {}
tag = f"{model}{'_fixed' if fixed else ''}_{'+'.join(data)}" + (f"_{growth}" if model in ("rvm", "flipped") else "")
if model in ("rvm", "flipped") and growth == "homogeneous" and "fsigma8" in data and rate == "velocity":
    tag += "_velocity"


def omega_m(p):
    p = {**fixed, **p}
    o = theory(model, [p[n] for n in PARAMS[model]]).cosmo.omegas()
    return o["b"] + o["c"] + o["nu_m"]


t0 = time.time()
r = L.fit(model, data=data, chain=True, nwalkers=nw, nsteps=ns, burn=burn, seed=1, rvm_growth=growth, fixed=fixed, growth_rate=rate)
wall = time.time() - t0
ch = r.chain
(HERE / "out").mkdir(exist_ok=True)
np.save(HERE / "out" / f"chain_p1_{tag}.npy", ch)
tau = np.asarray(r.tau, float) if r.tau is not None else np.full(len(r.names), np.nan)
n_after = ns - burn
post = {}
for j, n in enumerate(r.names):
    mean, sd = float(ch[:, j].mean()), float(ch[:, j].std(ddof=1))
    lo, med, hi = np.percentile(ch[:, j], [15.865, 50, 84.135])
    post[n] = {"mean": mean, "sd": sd, "median": float(med), "lo68": float(lo), "hi68": float(hi),
               "mc_se": float(sd * np.sqrt(tau[j] / (n_after * nw))), "tau": float(tau[j])}
# derived quantities on a random subsample of the chain (Omega_m needs the model's Background per sample)
NSUB = 4000
idx = np.random.default_rng(0).choice(len(ch), size=min(NSUB, len(ch)), replace=False)
om = np.array([omega_m(dict(zip(r.names, ch[i]))) for i in idx])
post["Omega_m"] = {"mean": float(om.mean()), "sd": float(om.std(ddof=1)), "n_subsample": int(len(om))}
post["H0"] = {"mean": float(100 * ch[:, 0].mean()), "sd": float(100 * ch[:, 0].std(ddof=1))}
if "sigma8" in r.names:
    s8 = ch[idx, r.names.index("sigma8")] * np.sqrt(om / 0.3)
    post["S8"] = {"mean": float(s8.mean()), "sd": float(s8.std(ddof=1)), "n_subsample": int(len(s8))}
best_om = omega_m(r.best)
best = dict(r.best, Omega_m=best_om, H0=100 * r.best["h"])
if "sigma8" in r.best:
    best["S8"] = r.best["sigma8"] * np.sqrt(best_om / 0.3)
out = {"model": model, "data": data, "rvm_growth": growth if model in ("rvm", "flipped") else None, "fixed": fixed, "growth_rate": rate,
       "nwalkers": nw, "nsteps": ns,
       "burn": burn, "n_samples": int(len(ch)), "wall_s": wall, "best": best, "chi2": r.chi2, "parts": r.parts,
       "n_data": r.n_data, "k_params": len(r.names), "chi2_lcdm": r.chi2_lcdm, "best_lcdm": r.best_lcdm,
       "dchi2_lcdm_minus_model": r.dchi2, "daic": r.daic, "dbic": r.dbic, "posterior": post,
       "tau_max": float(np.nanmax(tau)), "n_after_burn_over_tau_max": float(n_after / np.nanmax(tau)),
       "cs_version": L.__dict__.get("__version__") or __import__("cosmology_sims").__version__,
       "citations": r.extra.get("citations")}
(HERE / "p1_results").mkdir(exist_ok=True)
(HERE / "p1_results" / f"{tag}.json").write_text(json.dumps(out, indent=1, default=float))
print(r.summary())
print(f"{tag}: {len(ch)} samples, tau max {out['tau_max']:.1f}, (N-burn)/tau {out['n_after_burn_over_tau_max']:.0f}, "
      f"Omega_m {post['Omega_m']['mean']:.4f} +- {post['Omega_m']['sd']:.4f}, wall {wall:.0f} s")
