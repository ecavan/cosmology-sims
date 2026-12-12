"""Item F: fit LCDM or w0wa (cpl) to a data combination with the installed package's likelihoods.fit (emcee chain).
    python f_likelihood.py MODEL DATA [NWALKERS NSTEPS BURN]      e.g.  cpl bao,sn 32 6000 1000
Writes out/chain_MODEL_DATA.npy (flat chain after burn-in; large, not in git) and f_results/MODEL_DATA.json:
best fit, chi2 and parts, posterior mean and sd (and the Monte Carlo SE of the mean, sd sqrt(tau / N_steps / walkers)),
derived Omega_m (= omega_b + omega_c + massive nu, from the package's Background), H0, emcee autocorrelation times
and N_steps / tau."""
import json
import sys
import time
from pathlib import Path

import numpy as np

import cosmology_sims.likelihoods as L
from cosmology_sims.likelihoods.models import cosmology

HERE = Path(__file__).parent
model, data = sys.argv[1], sys.argv[2].split(",")
DERIVE_ONLY = "derive" in sys.argv[3:]   # recompute derived Omega_m from the saved chain, no new fit
nw, ns, burn = (int(v) for v in (sys.argv[3:6] if len(sys.argv) > 5 and not DERIVE_ONLY else (24, 3000, 500)))
tag = f"{model}_{'+'.join(data)}"
if DERIVE_ONLY:
    js = HERE / "f_results" / f"{tag}.json"
    d = json.loads(js.read_text())
    ch = np.load(HERE / "out" / f"chain_{tag}.npy")
    o = cosmology  # noqa
    def _om(h, wb, wbc):
        q = cosmology(h, wb, wbc - wb).omegas()
        return q["b"] + q["c"] + q["nu_m"]
    idx = np.random.default_rng(0).choice(len(ch), size=min(2000, len(ch)), replace=False)
    om = np.array([_om(*ch[i, :3]) for i in idx])
    d["posterior"]["Omega_m"] = {"mean": float(om.mean()), "sd": float(om.std(ddof=1)), "n_subsample": int(len(om))}
    d["best_Omega_m"] = _om(d["best"]["h"], d["best"]["omega_b"], d["best"]["omega_bc"])
    d["note"] = "Omega_m recomputed (derive): the first pass passed omega_bc as omega_c"
    js.write_text(json.dumps(d, indent=1, default=float))
    print(tag, "Omega_m", round(om.mean(), 4), "+-", round(om.std(ddof=1), 4))
    raise SystemExit
t0 = time.time()
r = L.fit(model, data=data, chain=True, nwalkers=nw, nsteps=ns, burn=burn, seed=1)
wall = time.time() - t0
ch = r.chain
(HERE / "out").mkdir(exist_ok=True)
np.save(HERE / "out" / f"chain_{tag}.npy", ch)


def omega_m(h, wb, wbc):
    o = cosmology(h, wb, wbc - wb).omegas()   # the third parameter is omega_b + omega_c (as in models.theory)
    return o["b"] + o["c"] + o["nu_m"]


# derived Omega_m on a thinned subsample (2000 points) of the chain
idx = np.random.default_rng(0).choice(len(ch), size=min(2000, len(ch)), replace=False)
om = np.array([omega_m(*ch[i, :3]) for i in idx])
tau = np.asarray(r.tau, float) if r.tau is not None else np.full(len(r.names), np.nan)
steps_after_burn = ns - burn
post = {}
for j, n in enumerate(r.names):
    mean, sd = float(ch[:, j].mean()), float(ch[:, j].std(ddof=1))
    lo, med, hi = np.percentile(ch[:, j], [15.865, 50, 84.135])
    post[n] = {"mean": mean, "sd": sd, "median": float(med), "lo68": float(lo), "hi68": float(hi),
               "mc_se": float(sd * np.sqrt(tau[j] / (steps_after_burn * nw))), "tau": float(tau[j])}
post["Omega_m"] = {"mean": float(om.mean()), "sd": float(om.std(ddof=1)), "n_subsample": int(len(om))}
post["H0"] = {"mean": float(100 * ch[:, 0].mean()), "sd": float(100 * ch[:, 0].std(ddof=1))}
out = {"model": model, "data": data, "nwalkers": nw, "nsteps": ns, "burn": burn, "n_samples": int(len(ch)),
       "wall_s": wall, "best": r.best, "best_Omega_m": omega_m(r.best["h"], r.best["omega_b"], r.best["omega_bc"]),
       "chi2": r.chi2, "parts": r.parts, "n_data": r.n_data, "chi2_lcdm": r.chi2_lcdm, "dchi2": r.dchi2,
       "daic": r.daic, "dbic": r.dbic, "posterior": post, "tau_max": float(np.nanmax(tau)),
       "steps_over_tau_min": float(steps_after_burn / np.nanmax(tau)), "citations": r.extra.get("citations")}
(HERE / "f_results").mkdir(exist_ok=True)
(HERE / "f_results" / f"{tag}.json").write_text(json.dumps(out, indent=1, default=float))
print(r.summary())
print(f"{tag}: {len(ch)} samples, tau max {out['tau_max']:.1f}, (N-burn)/tau {out['steps_over_tau_min']:.0f}, "
      f"Omega_m {post['Omega_m']['mean']:.4f} +- {post['Omega_m']['sd']:.4f}, wall {wall:.0f} s")
