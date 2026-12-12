"""Paper-one growth test, part 3, step 4 (no fitting): the sigma8 preferred by the f sigma8 data (Gold-2017) for the
flipped RVM with switches fixed at (1.22, 2.16), for comparison with a CMB-normalised sigma8.

The background is taken from the posterior WITHOUT growth data (BAO + SN + CMB, out/chain_p1_flipped_fixed_bao+sn+cmb_
homogeneous.npy), so the growth data enter only once. For each of n random samples (h, omega_b, omega_bc*, nu) the f sigma8
model is linear in sigma8, so with a flat sigma8 prior its likelihood is exactly Gaussian: sigma8* = g C^-1 d / g C^-1 g,
sd 1 / sqrt(g C^-1 g), with g the unit-sigma8 prediction times the fiducial H d_A ratio. The growth-data sigma8 is the
mixture of these Gaussians over the background posterior (mean and sd reported), split into its parts: the mean
statistical sd (the f sigma8 errors) and the sd of sigma8* across the background (nu, Omega_m). Done for the velocity
rate (the ruling) and the density rate, and for LCDM (its own BAO + SN + CMB chain) as reference. S8 = sigma8
sqrt(Omega_m / 0.3) with each sample's Omega_m. Writes p1c_sigma8.json."""
import json
import sys
from pathlib import Path

import numpy as np

import cosmology_sims.likelihoods.fit  # noqa: F401
from cosmology_sims.likelihoods import fsigma8 as FS
from cosmology_sims.likelihoods.models import PARAMS, flipped_matter, flipped_psi, theory

HERE = Path(__file__).parent
z_d, fs8_d, icov, omf = FS.gold2017()
fid = [lambda zz, o=o: np.sqrt(o * (1 + zz) ** 3 + 1 - o) for o in omf]
N = int(sys.argv[1]) if len(sys.argv) > 1 else 2000


def one(model, p, rate):
    c = theory(model, [p[n] for n in PARAMS[model]]).cosmo
    o = c.omegas()
    e = lambda z: np.array(c.e_of_z(list(np.atleast_1d(np.asarray(z, float)))))
    om0 = o["b"] + o["c"]
    if model == "flipped":
        psi, jumps = flipped_psi(p["nu_f"], p["z1"], p["z2"])
        g = FS.growth_fs8(e, om0, 1.0, z_d, flipped_matter(p["nu_f"], p["z1"], p["z2"]), psi=psi, jumps=jumps,
                          growth_rate=rate)
    else:
        g = FS.growth_fs8(e, om0, 1.0, z_d)
    ratio = FS._hda(e, z_d) / np.array([FS._hda(f, np.array([zi]))[0] for f, zi in zip(fid, z_d)])
    g = ratio * g
    a = float(g @ icov @ g)
    return float(g @ icov @ fs8_d) / a, 1 / np.sqrt(a), o["b"] + o["c"] + o["nu_m"]


def mixture(model, tag, names, fixed, rate):
    ch = np.load(HERE / "out" / f"chain_p1_{tag}.npy")
    idx = np.random.default_rng(0).choice(len(ch), size=min(N, len(ch)), replace=False)
    r = np.array([one(model, {**fixed, **dict(zip(names, ch[i]))}, rate) for i in idx])
    s8, sd, om = r.T
    draws = s8[:, None] + sd[:, None] * np.random.default_rng(1).normal(size=(len(s8), 50))
    S8 = draws * np.sqrt(om / 0.3)[:, None]
    return {"chain": tag, "growth_rate": rate, "n_background_samples": int(len(s8)),
            "sigma8_mean": float(draws.mean()), "sigma8_sd": float(draws.std(ddof=1)),
            "stat_sd_mean": float(sd.mean()), "sigma8_star_sd_over_background": float(s8.std(ddof=1)),
            "sigma8_star_mean": float(s8.mean()), "S8_mean": float(S8.mean()), "S8_sd": float(S8.std(ddof=1)),
            "Omega_m_mean": float(om.mean()), "Omega_m_sd": float(om.std(ddof=1))}


FL = ["h", "omega_b", "omega_bc_star", "nu_f"]
out = {"note": __doc__}
for rate in ("velocity", "density"):
    out[f"flipped_fixed_{rate}"] = mixture("flipped", "flipped_fixed_bao+sn+cmb_homogeneous", FL,
                                           {"z1": 1.22, "z2": 2.16}, rate)
    print(json.dumps(out[f"flipped_fixed_{rate}"]))
out["lcdm"] = mixture("lcdm", "lcdm_bao+sn+cmb", ["h", "omega_b", "omega_bc"], {}, "velocity")
print(json.dumps(out["lcdm"]))
(HERE / "p1c_sigma8.json").write_text(json.dumps(out, indent=1))
