"""Paper 3 ruling 4: re-measure the z = 0 snapshots (seed 1, + phase, one per configuration) with the fixed code and
compare with the stored production results: weighted P(k) (CIC, same estimator as production) and halo masses
(cs.find_halos with weights, linking length from the 256^3 lattice, >= 100 particles).  usage: p3rescore.py NAME..."""
import json, os, sys
from pathlib import Path
import numpy as np
import cosmology_sims as cs

H = Path(os.environ.get("P3_WORK", "p3_work"))
SNAP, OUT = H / "out" / "snapshots", H / "out" / "production"


def cic(x, w, n, box):
    """weighted CIC, the core's convention (pm.rs deposit_with order 2: cell i covers [i, i+1) dx, nodes at cell
    corners), normalised to 1 + delta"""
    u = x / box * n
    i0 = np.floor(u).astype(np.int64); d = u - i0
    g = np.zeros(n ** 3)
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                wt = w * (d[:, 0] if a else 1 - d[:, 0]) * (d[:, 1] if b else 1 - d[:, 1]) * (d[:, 2] if c else 1 - d[:, 2])
                g += np.bincount((((i0[:, 2] + c) % n) * n + (i0[:, 1] + b) % n) * n + (i0[:, 0] + a) % n, wt, n ** 3)
    g = g.reshape(n, n, n)
    return g / g.mean()


for name in sys.argv[1:]:
    job = name
    meta = json.loads((OUT / job / "result.json").read_text()); res = np.load(OUT / job / "result.npz")
    n, box, om0 = meta["n"], meta["box"], meta["om0_today"]
    x = np.load(SNAP / f"{name}_z0_pos.npy").astype(np.float64)
    wp = SNAP / f"{name}_z0_w.npy"
    w = np.load(wp).astype(np.float64) if wp.exists() else np.ones(len(x))
    k, P, m = cs.power_spectrum(cic(x, w, n, box), box, order=2, threads=8)
    ks, Ps, ms = res["pk_0.0000"]
    s = (ks > 0) & (ks <= 0.05)
    lin = float(np.sum(ms[s] * P[s] / Ps[s]) / np.sum(ms[s]) - 1)
    s2 = (ks > 0.5) & (ks <= 1.0)
    sml = float(np.sum(ms[s2] * P[s2] / Ps[s2]) / np.sum(ms[s2]) - 1)
    h = cs.find_halos(x.astype(np.float32), box, 0.2, 100, om0, weights=w, n_lattice=n)
    hm, hs = np.sort(h.mass), np.sort(res["halo_mass"])
    same = len(hm) == len(hs) and np.allclose(hm, hs, rtol=1e-5)
    print(json.dumps(dict(job=job, particles=len(x), pk_rel_dev_k_le_0p05=lin, pk_rel_dev_0p5_1=sml, halos_new=len(hm),
                          halos_stored=len(hs), halo_masses_equal=bool(same),
                          max_rel_halo_dev=float(np.max(np.abs(hm / hs - 1))) if len(hm) == len(hs) and len(hs) else None)), flush=True)
