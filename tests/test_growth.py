"""Growth in the fits (marks fixed before the runs, STATUS.md D1a, D1b)."""
import numpy as np
import pytest
from scipy.optimize import minimize

import cosmology_sims as cs
from cosmology_sims import _core
from cosmology_sims.gravity import _core_mg
from cosmology_sims.growth import A_INIT, _path
from cosmology_sims.likelihoods.fsigma8 import chi2_fs8, growth_fs8


def test_lcdm_growth_rate_vs_omega_m_055():
    """D1a: LCDM f(z) within 1 % of Omega_m(z)^0.55 for z in [0, 2]."""
    c = cs.Cosmology()
    z = np.linspace(0, 2, 41)
    g = cs.growth(c, k=0.1, z=z)
    om = c.omega_m * (1 + z) ** 3 / (c.omega_m * (1 + z) ** 3 + 1 - c.omega_m)
    assert np.abs(g.f[0] / om**0.55 - 1).max() < 0.01


@pytest.mark.parametrize("mg", [None, ("yukawa", 1.0, 0.05), ("fr", 0.05), ("hs", 1e-5)])
def test_growth_matches_mg_linear_growth(mg):
    """D1a: the built-in models agree with mg_linear_growth to 1e-8."""
    c = cs.Cosmology()
    ks, zs = [0.003, 0.03, 0.1, 1.0], [3.0, 1.0, 0.5, 0.0]
    D, _ = _path(c, mg, ks, [1 / (1 + z) for z in zs])
    kind, *p = _core_mg(mg, c) if mg else ("gr",)
    ref = np.array([_core.mg_linear_growth(c.omega_m, kind, ks, A_INIT, 1 / (1 + z), *p) for z in zs]).T
    assert np.abs(D / ref - 1).max() < 1e-8


def test_growth_custom_models_run():
    c = cs.Cosmology(E=lambda a: (0.3 / a**3 + 0.7 * a ** (-0.3)) ** 0.5, omega_m=0.3)
    g = cs.growth(c, k=[0.01, 0.1], z=[0, 1], mg=lambda k, a: 1 + 0.1 * a)
    assert np.all(np.isfinite(g.fsigma8)) and g.D[0, 0] == pytest.approx(1.0)


def _E(om):
    return lambda z: np.sqrt(om * (1 + np.asarray(z)) ** 3 + 1 - om)


def test_fast_growth_matches_cs_growth():
    z = np.array([0.0, 0.5, 1.4])
    g = cs.growth(cs.Cosmology(omega_m=0.3, sigma8=0.8), z=z)
    assert np.abs(growth_fs8(_E(0.3), 0.3, 0.8, z) / g.fsigma8 - 1).max() < 1e-5


def test_gold2017_planck15_chi2():
    """D1b: Nesseris et al. 2017 (arXiv:1703.10538) Sec. 3: Planck15 LCDM (Omega_m 0.3156, sigma8 0.831) chi2 = 22.8."""
    assert abs(chi2_fs8(_E(0.3156), 0.3156, 0.831) - 22.8) < 0.05


def test_gold2017_lcdm_best_fit():
    """D1b: their LCDM best fit chi2 = 11.8, Omega_0m = 0.21 (sigma8 = 0.88: see STATUS.md, D1b)."""
    r = minimize(lambda p: chi2_fs8(_E(p[0]), p[0], p[1]) if 0.05 < p[0] < 0.9 else 1e30, [0.3, 0.8],
                 method="Nelder-Mead", options={"xatol": 1e-7, "fatol": 1e-9})
    assert abs(r.fun - 11.8) < 0.05
    assert abs(r.x[0] - 0.21) < 0.005


def test_fit_lists_data_and_priors():
    from cosmology_sims.likelihoods.fit import citations
    c = citations(["bao", "union3", "cmb", "fsigma8"], ["bbn"])
    assert any("DESI DR2 BAO" in x for x in c) and any("Union3" in x for x in c) and any("Gold-2017" in x for x in c)
    assert any("BBN" in x for x in c) and len(c) == 5


def test_linear_pk_uses_the_models_own_growth():
    from cosmology_sims import _core
    k = np.geomspace(1e-3, 5, 40)
    c = cs.Cosmology()
    for z in (0.0, 0.5, 1.0, 3.0):   # LCDM unchanged: the old formula, EH no-wiggle times growth(a)^2
        old = np.array(_core.linear_pk(list(k), c.omega_m, c.omega_b, c.h, c.ns, c.sigma8)) * c.growth(1 / (1 + z))[0] ** 2
        assert np.max(np.abs(c.linear_pk(k, z) / old - 1)) < 1e-6
    w = cs.Cosmology(model="cpl", w0=-0.85, wa=-0.6)
    D = cs.growth(w, k=0.1, z=[1.0, 0.0]).D[0]
    assert np.max(np.abs(w.linear_pk(k, 1.0) / w.linear_pk(k, 0.0) / (D[0] / D[1]) ** 2 - 1)) < 1e-4
    # and it differs from LCDM growth by more than the tolerance, so the test can fail
    assert abs((D[0] / D[1]) ** 2 / w.growth(0.5)[0] ** 2 - 1) > 1e-3


# Running vacuum: homogeneous vacuum decay (Gomez-Valent & Sola, Psi = 3 nu H) is the default linear growth for "rvm";
# the old equation (local, mass-proportional decay, as in the simulations) stays available as rvm_growth="local".
Z_RVM = [0.0, 0.5, 1.0, 2.0]


def _fs8_part(nu, rvm_growth="homogeneous", sigma8=0.8):
    import sys
    import cosmology_sims.likelihoods.fit  # noqa: F401  (the module, not the function the package re-exports)
    F = sys.modules["cosmology_sims.likelihoods.fit"]
    p = {"h": 0.677, "omega_b": 0.02223, "omega_bc_star": 0.1414, "nu": nu, "sigma8": sigma8}
    return F._builtin_model("rvm", p, {"fsigma8"}, None, rvm_growth)["fsigma8"]


def test_rvm_homogeneous_nu_zero_is_lcdm():
    lc = cs.growth(cs.Cosmology(omega_m=0.3), k=[0.1], z=Z_RVM)
    for nu in (0.0, 1e-10):   # nu = 0 is LCDM; a tiny nu runs the decay terms and must stay on LCDM
        g = cs.growth(cs.Cosmology(model="rvm", nu=nu, omega_m=0.3), k=[0.1], z=Z_RVM)
        assert np.abs(g.D / lc.D - 1).max() < 1e-8 and np.abs(g.f / lc.f - 1).max() < 1e-8, nu
    p = {"h": 0.677, "omega_b": 0.02223, "omega_bc": 0.1414, "sigma8": 0.8}
    import sys
    F = sys.modules["cosmology_sims.likelihoods.fit"]
    lcdm = F._builtin_model("lcdm", p, {"fsigma8"}, None)["fsigma8"]
    for nu in (0.0, 1e-10):
        assert abs(_fs8_part(nu) / lcdm - 1) < 1e-8, nu


@pytest.mark.parametrize("nu", [0.01, -0.01])
def test_rvm_homogeneous_matter_era_growth_rate(nu):
    # Omega_Lambda negligible (z = 30-50): D ~ a^(1 - 3 nu) exactly for this equation
    g = cs.growth(cs.Cosmology(model="rvm", nu=nu, omega_m=0.3), k=[0.1], z=[30.0, 50.0])
    assert np.abs(g.f - (1 - 3 * nu)).max() < 1e-3
    # and the local equation does not give 1 - 3 nu (so the check can fail)
    gl = cs.growth(cs.Cosmology(model="rvm", nu=nu, omega_m=0.3), k=[0.1], z=[30.0], rvm_growth="local")
    assert abs(gl.f[0, 0] - (1 - 3 * nu)) > 0.01
    # the likelihood's integrator (fsigma8.growth_fs8) agrees with cs.growth on the same (no-radiation) background
    c = cs.Cosmology(model="rvm", nu=nu, omega_m=0.3, sigma8=0.8)
    e = c.pm_background()[0]
    E = lambda z: np.array([e(1 / (1 + x)) for x in np.atleast_1d(z)])
    fs8 = growth_fs8(E, 0.3, 0.8, np.array(Z_RVM), matter=lambda x: np.asarray(x, float) ** (3 * nu), decay_nu=nu)
    assert np.abs(fs8 / cs.growth(c, z=Z_RVM).fsigma8 - 1).max() < 1e-5


def test_rvm_local_option_keeps_its_previous_numbers():
    # values from cosmology-sims 2.1.3 (before the homogeneous option existed), same calls
    old = {0.01: ([1.0, 0.775367155876533, 0.6153988162021836, 0.4260018584494454],
                  [0.5082888251611007, 0.7398962701899403, 0.8577916898351313, 0.9433863225200424]),
           -0.01: ([1.0, 0.7709897998486711, 0.6082137973770383, 0.4169161771332665],
                   [0.5173195232768085, 0.7586022274537286, 0.8808395112245161, 0.9681467818477265])}
    for nu, (D, f) in old.items():
        g = cs.growth(cs.Cosmology(model="rvm", nu=nu, omega_m=0.3), k=[0.1], z=Z_RVM, rvm_growth="local")
        assert np.abs(g.D[0] - D).max() < 1e-12 and np.abs(g.f[0] - f).max() < 1e-12
    assert _fs8_part(0.005, "local") == pytest.approx(22.119974686827508, rel=1e-10)
    assert _fs8_part(-0.005, "local") == pytest.approx(12.715745341428786, rel=1e-10)
    assert abs(_fs8_part(0.005) - 22.119974686827508) > 0.01   # the default changed
    with pytest.raises(ValueError):
        cs.growth(cs.Cosmology(), rvm_growth="local")


# General homogeneous exchange: psi = dln m/dln a, D'' + (2 + dlnE + psi) D' - (3/2 Om_m - 2 psi - psi' - psi dlnE) D = 0;
# a jump in psi (flipped RVM switches) makes D' jump by -delta_psi D.
def _rvm_inputs(nu):
    c = cs.Cosmology(model="rvm", nu=nu, omega_m=0.3)
    e = c.pm_background()[0]
    return (lambda z: np.array([e(1 / (1 + x)) for x in np.atleast_1d(z)])), (lambda a: np.asarray(a, float) ** (3 * nu))


@pytest.mark.parametrize("nu", [0.01, -0.01, -5e-4])
def test_general_psi_reproduces_constant_nu(nu):
    from cosmology_sims.likelihoods.fsigma8 import psi_from_matter
    E, m = _rvm_inputs(nu)
    z = np.array([0.0, 0.3, 0.5, 1.0, 1.4])
    ref = growth_fs8(E, 0.3, 0.8, z, matter=m, decay_nu=nu)
    p, dp = psi_from_matter(m)
    assert np.abs(growth_fs8(E, 0.3, 0.8, z, matter=m, psi=p, dpsi=dp) / ref - 1).max() < 1e-8


def _flipped(nu, z1=1.22, z2=2.16):
    from cosmology_sims.likelihoods.models import cosmology, flipped_matter, flipped_psi
    c = cosmology(0.68, 0.0222, 0.12, model="flipped", nu=nu, z1=z1, z2=z2)
    o = c.omegas()
    E = lambda z: np.array(c.e_of_z(list(np.atleast_1d(np.asarray(z, float)))))
    return E, o["b"] + o["c"], flipped_matter(nu, z1, z2), *flipped_psi(nu, z1, z2)


@pytest.mark.parametrize("nu", [0.029, 0.074])
def test_flipped_jump_is_the_limit_of_smooth_switches(nu):
    from cosmology_sims.likelihoods.fsigma8 import growth_path_psi
    E, om0, m, psi, jumps = _flipped(nu)
    xq = np.log(1 / (1 + np.array([0.0, 0.5, 1.0])))

    def at(xs, ds, fs):
        d = np.interp(xq, xs, ds)
        return d, np.interp(xq, xs, fs) / d

    Dj, fj = at(*growth_path_psi(E, om0, m, psi, None, jumps, n=3000))
    errs = []
    for w in (0.04, 0.02, 0.01):   # each switch a tanh of width w in ln a
        ps = lambda a: sum(dp * 0.5 * (1 + np.tanh((np.log(a) - np.log(aj)) / w)) for aj, dp in jumps)
        dps = lambda a: sum(dp * 0.5 / w * (1 - np.tanh((np.log(a) - np.log(aj)) / w) ** 2) for aj, dp in jumps)
        Ds, fs = at(*growth_path_psi(E, om0, m, ps, dps, (), n=40000))
        errs.append((np.abs(Ds / Dj - 1).max(), np.abs(fs - fj).max()))
    errs = np.array(errs)
    assert np.all(np.diff(errs, axis=0) < 0), errs          # falls monotonically in D and in f
    assert errs[-1, 0] < 1e-4 and errs[-1, 1] < 1e-4, errs
    # without the jump the solution is wrong by much more than that (so the check can fail)
    Dn, fn = at(*growth_path_psi(E, om0, m, psi, None, [(a, 0.0) for a, _ in jumps], n=3000))
    assert np.abs(fn - fj).max() > 1e-2


def test_flipped_python_matter_matches_the_background():
    import cosmology_sims._core as C
    from cosmology_sims.likelihoods.models import flipped_matter
    nu, z1, z2 = 0.029, 1.22, 2.16
    b = C.Background(h=0.68, ombh2=0.0222, omch2=0.12, model="flipped", nu=nu, z1=z1, z2=z2, m_nu=0.0)
    o = b.omegas()
    om0, de, m = o["b"] + o["c"], o["de"], flipped_matter(nu, z1, z2)
    a1, a2, n1, n2 = 1 / (1 + z1), 1 / (1 + z2), 3 * (1 - nu), 3 * (1 + nu)
    m1 = om0 * a1 ** -n1
    v1 = de + (3 - n1) / n1 * (m1 - om0)
    v2 = v1 + (3 - n2) / n2 * (m1 * (a2 / a1) ** -n2 - m1)
    a = np.array([1.0, 0.6, a1 * 1.0001, a1 * 0.9999, 0.4, a2 * 1.0001, a2 * 0.9999, 0.2, 0.01])
    r = om0 * m(a) / a**3
    vac = np.where(a >= a1, de + (3 - n1) / n1 * (r - om0), np.where(a >= a2, v1 + (3 - n2) / n2 * (r - m1), v2))
    e2 = r + vac + o["r"] / a**4
    assert np.abs(e2 / np.array(b.e_of_z(list(1 / a - 1))) ** 2 - 1).max() < 1e-12


def test_flipped_nu_zero_fsigma8_is_lcdm():
    # nu = 0: the jump path (grid split at the switches) and the plain path solve the same equation; both carry
    # ~9e-7 discretisation error at the likelihood's n = 3000 and agree to 2e-9 at n = 30000
    E, om0, m, psi, jumps = _flipped(0.0)
    z = np.array([0.02, 0.5, 1.0, 1.4])
    plain = growth_fs8(E, om0, 0.8, z, matter=m, n=30000)
    assert np.abs(growth_fs8(E, om0, 0.8, z, matter=m, psi=psi, jumps=jumps, n=30000) / plain - 1).max() < 1e-8
    import sys
    F = sys.modules["cosmology_sims.likelihoods.fit"]
    lc = F._builtin_model("lcdm", {"h": 0.677, "omega_b": 0.02223, "omega_bc": 0.1414, "sigma8": 0.8}, {"fsigma8"}, None)
    for g in ("homogeneous", "local"):
        p = {"h": 0.677, "omega_b": 0.02223, "omega_bc_star": 0.1414, "nu_f": 0.0, "z1": 1.22, "z2": 2.16,
             "sigma8": 0.8}
        assert abs(F._builtin_model("flipped", p, {"fsigma8"}, None, g)["fsigma8"] / lc["fsigma8"] - 1) < 5e-6


# Part 3: redshift-space distortions measure the velocity growth rate f_theta = -theta/delta = f_delta + psi.
@pytest.mark.parametrize("nu", [0.029, 0.074])
def test_f_theta_minus_f_delta_is_psi_on_both_sides_of_each_switch(nu):
    from cosmology_sims.likelihoods.fsigma8 import growth_rates
    E, om0, m, psi, jumps = _flipped(nu)
    eps = 1e-7
    z = np.array([1 / (aj * np.exp(s * eps)) - 1 for aj, _ in jumps for s in (-1, 1)])   # just before, just after
    r = growth_rates(E, om0, z, m, psi, None, jumps)
    assert np.abs(r["f_theta"] - r["f_delta"] - r["psi"]).max() < 1e-10
    assert np.allclose(r["psi"], [0.0, -3 * nu, -3 * nu, 3 * nu])          # psi takes the side's value
    # theta is continuous across each switch, f_delta is not: D f_theta matches on both sides
    vt, vd = r["D"] * r["f_theta"], r["D"] * r["f_delta"]
    assert np.abs(vt[::2] - vt[1::2]).max() < 1e-5
    assert np.abs(vd[::2] - vd[1::2]).min() > 0.02   # 0.036 at z2 for nu = 0.029


def test_velocity_rate_with_psi_zero_is_identical():
    # psi = 0: the rate argument never reaches the arithmetic. Mark 1e-12 relative, not bitwise: on macos-15-intel two
    # calls of the same code path differed by 2 ulp (STATUS.md, pass-mark change 2026-12-12)
    import sys
    F = sys.modules["cosmology_sims.likelihoods.fit"]
    same = lambda a, b: abs(a["fsigma8"] / b["fsigma8"] - 1) < 1e-12
    lc = {"h": 0.677, "omega_b": 0.02223, "omega_bc": 0.1414, "sigma8": 0.8}
    assert same(F._builtin_model("lcdm", lc, {"fsigma8"}, None, "homogeneous", "velocity"),
                F._builtin_model("lcdm", lc, {"fsigma8"}, None, "homogeneous", "density"))
    for g in ("homogeneous", "local"):   # nu = 0: psi = 0
        p = {"h": 0.677, "omega_b": 0.02223, "omega_bc_star": 0.1414, "nu_f": 0.0, "z1": 1.22, "z2": 2.16,
             "sigma8": 0.8}
        assert same(F._builtin_model("flipped", p, {"fsigma8"}, None, g, "velocity"),
                    F._builtin_model("flipped", p, {"fsigma8"}, None, g, "density"))
    p = {"h": 0.677, "omega_b": 0.02223, "omega_bc_star": 0.1414, "nu": 0.004, "sigma8": 0.8}   # local: psi absent
    assert same(F._builtin_model("rvm", p, {"fsigma8"}, None, "local", "velocity"),
                F._builtin_model("rvm", p, {"fsigma8"}, None, "local", "density"))
    c = cs.Cosmology(model="rvm", nu=0.01, omega_m=0.3)
    g = cs.growth(c, z=[0, 1], rvm_growth="homogeneous")
    assert np.abs(g.f_theta - g.f - 0.03).max() < 1e-12
    gl = cs.growth(c, z=[0, 1], rvm_growth="local")
    gd = cs.growth(c, z=[0, 1], rvm_growth="local", growth_rate="density")
    assert np.abs(gl.fsigma8 / gd.fsigma8 - 1).max() < 1e-12


def test_density_rate_reproduces_part2_chi2():
    # best fits and chi2_fsigma8 of the paper-one growth test, Part 2 (density rate, homogeneous growth)
    import sys
    F = sys.modules["cosmology_sims.likelihoods.fit"]
    cases = [("rvm", {"h": 0.6876372810094213, "omega_b": 0.022234069871211827, "omega_bc_star": 0.14131556558426595,
                      "nu": -0.0005038609325795176, "sigma8": 0.7621560422869011}, 12.663188334148849),
             ("flipped", {"z1": 1.22, "z2": 2.16, "h": 0.6808790730753135, "omega_b": 0.022268509681855727,
                          "omega_bc_star": 0.1408597912983341, "nu_f": 0.05255481375484789,
                          "sigma8": 0.9174527428301673}, 12.016814550696399),
             ("flipped", {"h": 0.6754790341168624, "omega_b": 0.022272974004800886,
                          "omega_bc_star": 0.14084519711182716, "nu_f": 0.07404491228692797,
                          "z1": 1.4000000003273905, "z2": 2.327881765543239, "sigma8": 0.995233822140094},
              12.240264701798072)]
    for model, p, ref in cases:
        got = F._builtin_model(model, p, {"fsigma8"}, None, "homogeneous", "density")["fsigma8"]
        assert abs(got / ref - 1) < 1e-8, (model, got, ref)
        vel = F._builtin_model(model, p, {"fsigma8"}, None, "homogeneous", "velocity")["fsigma8"]
        assert abs(vel - ref) > 1e-3   # the default changed


def test_fit_seed_gives_identical_chains():
    # fit(seed=...) seeds the starting ball, the restarts and emcee's own generator: same seed, same chain
    pytest.importorskip("emcee")
    from cosmology_sims.likelihoods import fit
    run = lambda seed: fit("lcdm", data=["fsigma8"], params={"h": (0.6, 0.75, 0.677), "omega_b": (0.0215, 0.023, 0.0222),
                                                               "omega_bc": (0.13, 0.15, 0.14), "sigma8": (0.5, 1.1, 0.8)},
                           chain=True, nwalkers=10, nsteps=40, burn=10, seed=seed, restarts=1, compare_lcdm=False,
                           d=False)
    a, b, c = run(3), run(3), run(4)
    assert np.array_equal(a.chain, b.chain)
    assert not np.array_equal(a.chain, c.chain)
