"""Paper 3 weight audit (Eli's ruling 1, 2026-12-15): every measurement that touches mass uses particle weights.
A box where half the particles are split into two coincident copies of weight 0.5 must give the same P(k), halo masses,
theta_pi spectra and RSD multipoles as the unweighted box.   pytest paper3/test_weights.py
(The core's pm.deposit, used for P(k), is tested the same way in crates/gravity/tests/weights_exchange.rs.)"""
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import cosmology_sims as cs  # noqa: E402
import production  # noqa: E402
import stats  # noqa: E402

BOX, NL = 64.0, 16


def boxes(seed=3):
    """(unweighted x, p, w), (split x, p, w): clustered particles so FoF finds groups; the first half of the particles
    are each replaced by two coincident copies of weight 0.5."""
    r = np.random.default_rng(seed)
    n = NL ** 3
    cen = r.uniform(0, BOX, (12, 3))
    x = (cen[r.integers(0, 12, n)] + r.normal(0, 0.6, (n, 3))) % BOX
    x[: n // 4] = r.uniform(0, BOX, (n // 4, 3))                  # some field particles
    p = r.normal(0, 50, (n, 3))
    h = n // 2
    xs = np.concatenate([x, x[:h]]); ps = np.concatenate([p, p[:h]])
    ws = np.concatenate([np.full(h, 0.5), np.ones(n - h), np.full(h, 0.5)])
    return (x.astype(np.float32), p.astype(np.float32), np.ones(n, np.float32)), (xs.astype(np.float32), ps.astype(np.float32), ws.astype(np.float32))


def fake_pm(x, p, w, a=0.8):
    return SimpleNamespace(positions=lambda: x, momenta=lambda: p, weights=lambda: w, a=a)


def test_find_halos_weighted_masses():
    (x, _, w), (xs, _, ws) = boxes()
    h0 = cs.find_halos(x, BOX, 0.2, 1, 0.3, weights=w, n_lattice=NL)
    h1 = cs.find_halos(xs, BOX, 0.2, 1, 0.3, weights=ws, n_lattice=NL)
    assert len(h0.mass) > 10 and np.sort(h0.mass).max() > 50 * h0.particle_mass
    np.testing.assert_allclose(np.sort(h1.mass), np.sort(h0.mass), rtol=1e-6)
    # unweighted call unchanged: masses = members x Omega_m rho_crit V / n
    hu = cs.find_halos(x, BOX, 0.2, 1, 0.3)
    np.testing.assert_allclose(np.sort(hu.mass), np.sort(h0.mass), rtol=1e-6)
    # and the old unweighted call on the split box is wrong (counts copies, shorter linking length): the bug
    hb = cs.find_halos(xs, BOX, 0.2, 1, 0.3)
    assert not np.allclose(np.sort(hb.mass)[-5:], np.sort(h0.mass)[-5:], rtol=1e-3)


def test_production_halo_masses():
    (x, p, w), (xs, ps, ws) = boxes()
    m0, _ = production.halo_masses(fake_pm(x, p, w), BOX, NL, 0.3)
    m1, _ = production.halo_masses(fake_pm(xs, ps, ws), BOX, NL, 0.3)
    # the 100-member floor counts particles, so the split box (more particles per group) can keep extra small groups;
    # every group kept in the unweighted box must appear in the split box with the same mass
    assert len(m0) > 0
    for m in m0:
        assert np.min(np.abs(m1 - m)) < 1e-6 * m


def test_fields_k_spectra():
    (x, p, w), (xs, ps, ws) = boxes()
    e = lambda a: 1.0
    s0 = stats.spectra(*stats.fields_k(fake_pm(x, p, w), 32, BOX, 0.8, e), 32, BOX)
    s1 = stats.spectra(*stats.fields_k(fake_pm(xs, ps, ws), 32, BOX, 0.8, e), 32, BOX)
    for a, b in zip(s0, s1):
        np.testing.assert_allclose(b, a, rtol=1e-9, atol=1e-12)


def test_rsd_multipoles_weighted():
    (x, p, w), (xs, ps, ws) = boxes()
    cos = SimpleNamespace(omega_m=0.3, pm_background=lambda: None)
    m0 = cs.rsd_multipoles(SimpleNamespace(n=32, box=BOX, pm=fake_pm(x, p, w), cosmo=cos))
    m1 = cs.rsd_multipoles(SimpleNamespace(n=32, box=BOX, pm=fake_pm(xs, ps, ws), cosmo=cos))
    for f in ("P0", "P2", "P_real"):
        np.testing.assert_allclose(getattr(m1, f), getattr(m0, f), rtol=1e-9, atol=1e-12)
    # without weights the split box differs (the production-round bug)
    pm_nw = SimpleNamespace(positions=lambda: xs, momenta=lambda: ps, a=0.8)
    mb = cs.rsd_multipoles(SimpleNamespace(n=32, box=BOX, pm=pm_nw, cosmo=cos))
    assert not np.allclose(mb.P0, m0.P0, rtol=1e-3)
