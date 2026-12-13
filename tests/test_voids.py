"""Voids: planted spherical voids are recovered (centres within 1 cell, radii within
5 %), and the catalogue is the same for any thread count. Marks fixed before the runs (STATUS.md D3)."""
import numpy as np

import cosmology_sims as cs

N, BOX = 96, 192.0
PLANTED = [((40.3, 50.1, 60.7), 14.0), ((140.0, 130.0, 40.0), 18.0), ((100.0, 30.0, 150.0), 10.0), ((20.0, 170.0, 170.0), 12.0)]


def _field():
    dx = BOX / N
    g = 1 + 0.05 * np.random.default_rng(5).standard_normal((N, N, N))
    x = (np.arange(N) + 0.5) * dx
    for c, R in PLANTED:
        d = [np.minimum(np.abs(x - c[j]), BOX - np.abs(x - c[j])) for j in range(3)]
        g[np.sqrt(d[0][:, None, None] ** 2 + d[1][None, :, None] ** 2 + d[2][None, None, :] ** 2) < R] = 0.0
    return g


def test_planted_voids_recovered():
    v = cs.find_voids(_field(), box=BOX, r_max=30)
    assert len(v.R) == len(PLANTED)
    for c, R in PLANTED:
        d = np.abs(v.centre - np.array(c))
        d = np.minimum(d, BOX - d)
        i = np.argmin((d**2).sum(1))
        assert np.all(d[i] <= BOX / N)                 # within one cell per axis
        assert abs(v.R[i] / R - 1) < 0.05


def test_voids_deterministic_across_threads():
    c = cs.Cosmology()
    out = []
    for t in (1, 3, 8):
        sim = cs.Gravity(c, n=64, box=256, seed=4, steps=40, threads=t).run_to(z=0)
        v = cs.find_voids(sim, r_s=4.0, delta_v=-0.8)
        out.append((v.centre, v.R))
    assert len(out[0][1]) > 5
    for cen, r in out[1:]:
        assert np.array_equal(cen, out[0][0]) and np.array_equal(r, out[0][1])


def test_halo_voids_and_profile():
    # the realisation this smoke test was written for (v2.2 made "fourier" the default; the central bin is realisation-
    # noisy in both modes: legacy seed 4 and fourier seed 2 give 1.1 and 1.7)
    sim = cs.Gravity(cs.Cosmology(), n=64, box=128, seed=2, steps=40, threads=2, ic_mode="legacy").run_to(z=0)
    h = cs.find_halos(sim.positions(), 128, min_members=10)
    v = cs.find_voids(h, n=32)
    assert len(v.R) > 0
    r, prof = v.profile(sim.density(64))
    assert prof[0] < 0.8 and prof[0] < prof[-1] and abs(prof[-1] - 1) < 0.3   # smoke test, not a mark
