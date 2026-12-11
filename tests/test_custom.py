"""v2.1 custom models and long runs (instructor 2026-12-10): user G_eff(k, a), user background, user screened
potential, checkpoint / resume. Pass marks as given in STATUS.md (C1a, C1b, C1c, C4)."""
import math

import numpy as np
import pytest

import cosmology_sims as cs

KW = dict(n=32, box=64, seed=1, steps=40, threads=2)
COSMO = cs.Cosmology()


def test_mg_unity_is_gr_bitwise():
    ref = cs.Gravity(COSMO, **KW).run_to(z=0)
    one = cs.Gravity(COSMO, mg=lambda k, a: 1.0, **KW).run_to(z=0)
    assert np.array_equal(ref.positions(), one.positions())
    assert np.array_equal(ref.pm.momenta(), one.pm.momenta())


def _yukawa(k, a, beta=1.0, mu=0.05):
    return 1 + beta * (a * mu) ** 2 / (k**2 + (a * mu) ** 2)


def test_mg_table_reproduces_yukawa():
    """C1a: the built-in Yukawa given as a user G_eff (sampled to the core's table) reproduces it to 1e-6 (positions in
    units of the particle spacing; P(k))."""
    y = cs.Gravity(COSMO, mg=("yukawa", 1.0, 0.05), **KW).run_to(z=0)
    t = cs.Gravity(COSMO, mg=_yukawa, **KW).run_to(z=0)
    d = np.abs(y.positions() - t.positions())
    d = np.minimum(d, KW["box"] - d)
    assert d.max() / (KW["box"] / KW["n"]) < 1e-6
    assert np.abs(t.power_spectrum().P / y.power_spectrum().P - 1).max() < 1e-6


def test_mg_user_table_resampled():
    """A ("table", k, a, G) input is resampled to the core's grid within 1e-6 of the formula for a_init <= a <= 1.
    (A run's positions amplify such differences in the nonlinear regime, so they are not the mark here.)"""
    from cosmology_sims.gravity import mg_table, MG_NA, MG_NK
    k = np.geomspace(1e-3, 20, 2000)
    a = np.geomspace(0.01, 1.5, 1000)
    got = np.array(mg_table(("table", k, a, np.array([_yukawa(k, x) for x in a])), 32, 64, 0.02)[6]).reshape(MG_NA, MG_NK)
    want = np.array(mg_table(_yukawa, 32, 64, 0.02)[6]).reshape(MG_NA, MG_NK)
    ag = np.exp(np.linspace(np.log(0.02 / 1.1), np.log(4.0), MG_NA))
    assert np.abs(got - want)[ag <= 1.0].max() < 1e-6


@pytest.mark.xfail(strict=True, reason="C1b(i) original mark (bitwise), FAIL kept in history; replaced by the ruling of "
                   "2026-12-11 (test_lcdm_callable_matches_builtin)")
def test_lcdm_callable_is_bitwise_lcdm():
    om = COSMO.omega_m
    user = cs.Cosmology(E=lambda a: math.sqrt(om / (a * a * a) + 1.0 - om))
    ref = cs.Gravity(COSMO, **KW).run_to(z=0)
    got = cs.Gravity(user, **KW).run_to(z=0)
    assert np.array_equal(ref.positions(), got.positions())


def test_lcdm_callable_matches_builtin():
    """C1b(i), instructor's ruling 2026-12-11 (replaces bitwise): D and f within 1e-8, P(k, z = 0) within 1e-6 per shell."""
    om = COSMO.omega_m
    user = cs.Cosmology(E=lambda a: math.sqrt(om / (a * a * a) + 1.0 - om))
    g0, g1 = cs.Gravity(COSMO, **KW), cs.Gravity(user, **KW)
    for a in np.geomspace(0.01, 1, 30):
        (d0, f0), (d1, f1) = g0.pm.growth(a), g1.pm.growth(a)
        assert abs(d1 / d0 - 1) < 1e-8 and abs(f1 / f0 - 1) < 1e-8
    p0, p1 = g0.run_to(z=0).power_spectrum(), g1.run_to(z=0).power_spectrum()
    assert np.abs(p1.P / p0.P - 1).max() < 1e-6


def test_user_lcdm_growth_matches_closed_form():
    """Diagnostic for C1b(i): the growth ODE of a user E(a) equal to LCDM vs LCDM's closed form."""
    om = COSMO.omega_m
    g0 = cs.Gravity(COSMO, **KW)
    g1 = cs.Gravity(cs.Cosmology(E=lambda a: math.sqrt(om / (a * a * a) + 1.0 - om)), **KW)
    for a in (0.02, 0.1, 0.5, 1.0):
        (d0, f0), (d1, f1) = g0.pm.growth(a), g1.pm.growth(a)
        assert abs(d1 / d0 - 1) < 1e-8 and abs(f1 / f0 - 1) < 1e-7


def test_custom_chameleon_reproduces_builtin():
    """C1c: a chameleon given as tables (V' = -n lam phi^-(n+1), A' = kappa) reproduces the built-in to 1e-6."""
    n, lam, kappa = 1.0, 1.0, 1.0
    g = 32
    x = np.arange(g) - g / 2
    r2 = x[:, None, None] ** 2 + x[None, :, None] ** 2 + x[None, None, :] ** 2
    rho = 1 + 0.5 * np.exp(-r2 / (2 * 3.0**2))
    phi = np.geomspace(0.1, 10, 4000)
    built = cs.ScreenedField(g, 1.0, "chameleon", (n, lam, kappa), threads=2)
    user = cs.ScreenedField(g, 1.0, "custom", (phi, -n * lam * phi ** -(n + 1), np.full_like(phi, kappa)), threads=2)
    assert abs(user.phi_min(1.3) / built.phi_min(1.3) - 1) < 1e-6
    built.solve(rho, tol=1e-13)
    user.solve(rho, tol=1e-13)
    assert np.abs(user.phi / built.phi - 1).max() < 1e-6


@pytest.mark.parametrize("make", [lambda: cs.Gravity(COSMO, **KW), lambda: cs.Gravity(COSMO, mg=("yukawa", 1, 0.05), **KW),
                                  lambda: cs.Gravity(COSMO, mg=_yukawa, **KW), lambda: cs.FofRGravity(COSMO, 1e-5, **KW),
                                  lambda: cs.NDGPGravity(COSMO, 1.0, **KW)],
                         ids=["gr", "yukawa", "user-mg", "fofr", "ndgp"])
def test_resume_is_bitwise(make, tmp_path):
    """C4: stop at z = 1 with a checkpoint, resume in a new object, continue to z = 0: bitwise equal to running on."""
    full = make().run_to(z=1).run_to(z=0)
    first = make()
    first.run_to(z=1, checkpoint_dir=tmp_path, checkpoint_every=7)
    mg = first.mg if callable(first.mg) else None
    back = cs.Gravity.resume(tmp_path, mg=mg).run_to(z=0)
    assert type(back) is type(full)
    assert np.array_equal(full.positions(), back.positions())
    assert np.array_equal(full.pm.momenta(), back.pm.momenta())
