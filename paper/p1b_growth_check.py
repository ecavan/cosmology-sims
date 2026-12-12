"""Paper-one growth test, part 2, no fitting of nu.
(5) The flipped RVM at the quoted full-likelihood values (de Cruz Perez et al., as quoted in paper one: nu = 0.029,
    z1 = 1.22, z2 = 2.16). The background parameters (h, omega_b, omega_bc*) are not quoted, so they are the best fit
    to BAO + SN + CMB with nu and the switches held there. f sigma8(z) and chi2 against Gold-2017 with sigma8 free
    (chi2 is quadratic in sigma8, so the minimum is exact), for the growth options:
      homogeneous / density   f = dlnD/dlna (the likelihood's definition)
      homogeneous / velocity  f = -theta/delta = dlnD/dlna + psi (what the RSD velocity term measures when matter is
                              not conserved; a cross-check, not in the package)
      local                   the old equation
    and LCDM at its own BAO + SN + CMB best fit, sigma8 free, for reference.
(V) The same velocity cross-check at the best fits of the part-2 fits with f sigma8 (p1_results), sigma8 re-profiled.
Writes p1b_growth_check.json and p1b_growth_check.csv (the f sigma8 curves of (5))."""
import csv
import json
import sys
from pathlib import Path

import numpy as np

import cosmology_sims.likelihoods as L
import cosmology_sims.likelihoods.fit  # noqa: F401
from cosmology_sims.likelihoods import fsigma8 as FS
from cosmology_sims.likelihoods.models import flipped_matter, flipped_psi, theory, PARAMS

F = sys.modules["cosmology_sims.likelihoods.fit"]
HERE = Path(__file__).parent
z_d, fs8_d, icov, omf = FS.gold2017()
NU, Z1, Z2 = 0.029, 1.22, 2.16


def inputs(model, p):
    """E(z), Omega_m0, m(a), psi(a), jumps the likelihood uses (rvm: psi = 3 nu, matter as in fit)."""
    c = theory(model, [p[n] for n in PARAMS[model]]).cosmo
    o = c.omegas()
    e = lambda z: np.array(c.e_of_z(list(np.atleast_1d(np.asarray(z, float)))))
    om0 = o["b"] + o["c"]
    if model == "flipped":
        psi, jumps = flipped_psi(p["nu_f"], p["z1"], p["z2"])
        return e, om0, flipped_matter(p["nu_f"], p["z1"], p["z2"]), psi, jumps
    if model == "rvm":
        nu = p["nu"]
        k = 4 * nu / (1 + 3 * nu)
        big_a = o["c"] + o["b"] + k * o["r"]
        return e, om0, (lambda a: (big_a * np.asarray(a) ** (3 * nu) - k * o["r"] / np.asarray(a)) / om0), \
            (lambda a: 3 * nu + 0 * np.asarray(a, float)), []
    return e, om0, (lambda a: 1.0 + 0 * np.asarray(a, float)), (lambda a: 0 * np.asarray(a, float)), []


def g_unit(model, p, how, z):
    """f sigma8 / sigma8 at z (sigma8 = 1) for how in density | velocity | local."""
    e, om0, m, psi, jumps = inputs(model, p)
    if how == "local":
        return FS.growth_fs8(e, om0, 1.0, z, matter=m)
    xs, ds, fs = FS.growth_path_psi(e, om0, m, psi, None, jumps)
    lz = np.log(1 / (1 + np.asarray(z, float)))
    d1 = ds[-1]
    if how == "density":
        return np.interp(lz, xs, fs) / d1
    # velocity: (D' + psi D) / D(1); psi evaluated on the a > a_j side at nodes exactly on a switch is irrelevant here
    return (np.interp(lz, xs, fs) + psi(np.exp(lz)) * np.interp(lz, xs, ds)) / d1


def profile_sigma8(model, p, how):
    """(sigma8*, chi2_min) of Gold-2017 with sigma8 free (exact: model linear in sigma8, fiducial ratio included)."""
    e = inputs(model, p)[0]
    fid = [lambda zz, o=o: np.sqrt(o * (1 + zz) ** 3 + 1 - o) for o in omf]
    ratio = FS._hda(e, z_d) / np.array([FS._hda(f, np.array([zi]))[0] for f, zi in zip(fid, z_d)])
    g = ratio * g_unit(model, p, how, z_d)
    s8 = float(g @ icov @ fs8_d / (g @ icov @ g))
    v = fs8_d - s8 * g
    return s8, float(v @ icov @ v)


out = {"note": __doc__}
# (5) background at the quoted values
bg = L.fit("flipped", data=["bao", "sn", "cmb"], fixed={"nu_f": NU, "z1": Z1, "z2": Z2}, compare_lcdm=False)
pq = {**bg.best, "nu_f": NU, "z1": Z1, "z2": Z2}
lc = L.fit("lcdm", data=["bao", "sn", "cmb"], compare_lcdm=False)
o = theory("flipped", [pq[n] for n in PARAMS["flipped"]]).cosmo.omegas()
rows, zz = [], np.linspace(0, 2, 81)
res5 = {"background_best_fit": bg.best, "background_chi2": bg.chi2, "background_parts": bg.parts,
        "lcdm_background_chi2": lc.chi2, "Omega_m": o["b"] + o["c"] + o["nu_m"], "options": {}}
for how in ("density", "velocity", "local"):
    s8, c2 = profile_sigma8("flipped", pq, how)
    res5["options"][how] = {"sigma8": s8, "chi2_fs8": c2}
    rows += [[f"flipped quoted, {how}", z, s8 * v] for z, v in zip(zz, g_unit("flipped", pq, how, zz))]
s8l, c2l = profile_sigma8("lcdm", lc.best, "density")
res5["lcdm"] = {"sigma8": s8l, "chi2_fs8": c2l, "best": lc.best}
rows += [["lcdm, BAO+SN+CMB best fit", z, s8l * v] for z, v in zip(zz, g_unit("lcdm", lc.best, "density", zz))]
out["quoted_values"] = res5
print(json.dumps(res5, indent=1, default=float))

# (V) velocity cross-check at the part-2 / part-1 best fits with f sigma8
vel = {}
for f in sorted((HERE / "p1_results").glob("*fsigma8*.json")):
    r = json.loads(f.read_text())
    if r["model"] not in ("rvm", "flipped") or r.get("rvm_growth") != "homogeneous":
        continue
    p = {**r.get("fixed", {}), **{k: v for k, v in r["best"].items() if k not in ("Omega_m", "H0", "S8")}}
    d = {how: dict(zip(("sigma8", "chi2_fs8"), profile_sigma8(r["model"], p, how))) for how in ("density", "velocity")}
    d["fit_sigma8"], d["fit_chi2_fs8"] = r["best"]["sigma8"], r["parts"]["fsigma8"]
    vel[f.stem] = d
    print(f.stem, json.dumps(d, default=float))
out["velocity_check_at_best_fits"] = vel
(HERE / "p1b_growth_check.json").write_text(json.dumps(out, indent=1, default=float))
with open(HERE / "p1b_growth_check.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["series", "z", "fsigma8"])
    w.writerows(rows)
