"""Quintessence in the simulation and the growth (instructor 2026-12-11, item 3; STATUS.md E3)."""
import math

import numpy as np

import cosmology_sims as cs


def test_constant_potential_runs_as_lcdm():
    om = 0.315
    q = cs.Cosmology(omega_m=om, V=lambda p: 1.0 + 0 * p, dV=lambda p: 0 * p, phi_i=0.0)
    l = cs.Cosmology(omega_m=om, E=lambda a: math.sqrt(om / a**3 + 1 - om))
    kw = dict(n=32, box=64, seed=1, steps=30, threads=2)
    p1 = cs.Gravity(q, **kw).run_to(z=0).power_spectrum().P
    p0 = cs.Gravity(l, **kw).run_to(z=0).power_spectrum().P
    assert np.abs(p1 / p0 - 1).max() < 1e-6


def test_thawing_growth_and_w():
    lam = 0.8
    c = cs.Cosmology(omega_m=0.3, V=lambda p: np.exp(-lam * p), dV=lambda p: -lam * np.exp(-lam * p), phi_i=0.0)
    w0 = float(c.quintessence.w(1.0))
    assert -0.93 < w0 < -0.87
    g = cs.growth(c, z=[0, 1])
    gl = cs.growth(cs.Cosmology(omega_m=0.3), z=[0, 1])
    assert np.all(np.isfinite(g.fsigma8)) and g.D[0, 1] != gl.D[0, 1]
