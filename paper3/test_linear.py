"""Stage 0 tests L1-L5; pass marks in paper3/STAGE0.md, fixed before the first run."""
import csv
import dataclasses
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import solve_ivp

import cosmology_sims as cs
import linear as L

Z = np.linspace(0, 3, 31)
ROOT = Path(__file__).resolve().parents[1]
P1 = dict(h=0.6798066036374708, omega_b=0.022215832739135306, omega_bc_star=0.14152664139680046,
          nu=0.08804406390111266, z1=1.22, z2=2.16)      # paper/p1_results/flipped_fixed_...fsigma8_homogeneous_velocity
S8_P1 = 0.6754844307120765


def rel(a, b):
    return float(np.max(np.abs(np.asarray(a) / np.asarray(b) - 1)))


def test_L1_nu_zero_is_lcdm():
    ref = L.solve(L.lcdm(0.31), "A", Z)
    bg = L.onset(0.31, 0.0, 3.0)
    cases = [(bg, r) for r in ("A", "B1", "B2")] + [(L.running_g_on(bg), "C"),
                                                    (L.running_g_own(0.31, bg.nu, bg.cuts), "C")]
    for b, r in cases:
        g = L.solve(b, r, Z)
        for k in ("D", "f_delta", "f_theta"):
            print("L1", r, k, rel(getattr(g, k), getattr(ref, k)))
            assert rel(getattr(g, k), getattr(ref, k)) < 1e-10, (r, k)


@pytest.mark.parametrize("reading", ["A", "B1", "B2"])
def test_L2_proposal_second_order(reading):
    nu, om = 0.05, 0.31
    bg = L.onset(om, nu, np.inf)
    psi = 3 * nu                                           # constant; psi' = 0
    def rhs(x, y):
        a = np.exp(x)
        E, Om = float(bg.e(a)), float(bg.om_a(a))
        Lg = float(bg.dlne(a))
        d, dp = y
        if reading == "A":
            return [dp, -(2 + Lg) * dp + 1.5 * Om * d]
        if reading == "B1":
            return [dp, -(2 + Lg + psi) * dp + (1.5 * Om - psi * (2 + Lg)) * d]
        return [dp, -(2 + Lg + 2 * psi) * dp + (1.5 * Om - psi * (2 + Lg + psi)) * d]
    g = L.solve(bg, reading, Z)
    # same start as the module: its growing mode at a_init
    g0 = L.solve(bg, reading, [1 / L.A_INIT - 1])
    r = solve_ivp(rhs, (np.log(L.A_INIT), 0), [L.A_INIT, L.A_INIT * g0.f_delta[0]], method="DOP853",
                  rtol=1e-12, atol=1e-18, dense_output=True)
    D2 = r.sol(np.log(1 / (1 + Z)))[0]
    print("L2", reading, rel(D2, g.D))
    assert rel(D2, g.D) < 1e-6


def test_L3_constant_nu_vs_cs_growth():
    nu, om = 0.02, 0.31
    c = cs.Cosmology(omega_m=om, model="rvm", nu=nu)
    bg = L.onset(om, nu, np.inf)
    for reading, mode in (("A", "local"), ("B1", "homogeneous")):
        ref = cs.growth(c, k=0.1, z=Z, rvm_growth=mode, growth_rate="density")
        g = L.solve(bg, reading, Z)
        print("L3", reading, rel(g.D / g.D0, ref.D[0]), rel(g.f_delta, ref.f[0]))
        assert rel(g.D / g.D0, ref.D[0]) < 1e-3, reading
        assert rel(g.f_delta, ref.f[0]) < 1e-3, reading


def test_L4_paper_one_flipped_curve():
    rows = list(csv.DictReader(open(ROOT / "paper" / "fig_p1_growth_paper.csv")))
    bg = L.flipped(**P1)
    for kind, attr in (("velocity", "f_theta"), ("density", "f_delta")):
        sel = [r for r in rows if r["series"].startswith("flipped RVM") and r["kind"] == kind]
        z = np.array([float(r["x"]) for r in sel])
        y = np.array([float(r["y"]) for r in sel])
        g = L.solve(bg, "B1", z)
        fs8 = S8_P1 * g.D / g.D0 * getattr(g, attr)
        assert len(z) == 403, (kind, len(z))
        print("L4", kind, rel(fs8, y))
        assert rel(fs8, y) < 1e-3, kind


def test_L5_running_g_own_background():
    nu, om = 0.05, 0.31
    bg = L.running_g_own(om, lambda a: nu + 0 * np.asarray(a, float))
    r = solve_ivp(lambda x, y: [-3 * om * np.exp(-3 * x) / (1 + nu * np.log(y[0]))], (0, np.log(L.A_INIT)), [1.0],
                  method="DOP853", rtol=1e-12, atol=1e-14, dense_output=True)
    a = 1 / (1 + Z)
    e2 = r.sol(np.log(a))[0]
    print("L5", rel(bg.e(a), np.sqrt(e2)), rel(bg.g(a), 1 / (1 + nu * np.log(e2))))
    assert rel(bg.e(a), np.sqrt(e2)) < 1e-6
    assert rel(bg.g(a), 1 / (1 + nu * np.log(e2))) < 1e-6


def test_L6_b2_falls_back_to_b1_when_psi_negative():
    bg = L.onset(0.31, -0.05, np.inf)
    g1, g2 = L.solve(bg, "B1", Z), L.solve(bg, "B2", Z)
    for k in ("D", "f_delta", "f_theta"):
        print("L6", k, rel(getattr(g2, k), getattr(g1, k)))
        assert rel(getattr(g2, k), getattr(g1, k)) < 1e-10, k


def test_L7_start_option():
    bg = L.onset(0.31, 0.05, 3.0)
    for r in ("A", "B1", "B2"):
        g0 = L.solve(bg, r, Z)
        f0 = L.solve(bg, r, [1 / L.A_INIT - 1]).f_delta[0]
        g1 = L.solve(bg, r, Z, start=(L.A_INIT, f0))
        print("L7", r, rel(g1.D, g0.D))
        assert rel(g1.D, g0.D) < 1e-10, r


def _bc():
    bg = L.running_g_own(0.3175, lambda a: -0.004 + 0 * np.asarray(a, float))
    return bg, *L.bc_delta_g(bg)


@pytest.mark.xfail(strict=True, reason="failed its mark at 2.5e-5 (2026-12-14): solve()'s frozen-coefficient start "
                   "at a = 1e-3 has f_delta 1.013151 vs Eq. 25's 1.013214; kept as a record, see L8b")
def test_L8_c_bc_second_order_reproduces_eq25():
    """Bibiano & Croton: Eq. 23 with G~ = G (1 + f) gives the Eq. 25 growth. Mark (fixed before running): 1e-5."""
    bg, g_eff, t = _bc()
    bgb = dataclasses.replace(bg, g=g_eff)
    zz = np.array([100.0, 10.0, 1.0, 0.0])
    D = L.solve(bgb, "C", list(zz) + [1 / L.A_INIT - 1]).D
    d25 = np.interp(np.log(1 / (1 + np.append(zz, 1 / L.A_INIT - 1))), t["x"], t["delta"])
    print("L8", rel(D[:-1] / D[-1], d25[:-1] / d25[-1]))
    assert rel(D[:-1] / D[-1], d25[:-1] / d25[-1]) < 1e-5


def test_L9_c_bc_eq23_and_eq24_agree():
    """f from Eq. 23 (inverted) vs Eq. 24 (integrated), a in [1e-3, 1]. Mark (fixed before running): 1e-6 absolute."""
    bg, g_eff, t = _bc()
    sel = t["x"] >= np.log(1e-3)
    dev = np.max(np.abs(t["f_eq23"][sel] - t["f_eq24"][sel]))
    print("L9", dev)
    assert dev < 1e-6


def test_L8b_c_bc_from_eq25_start():
    """Added after L8 failed (its diagnosis): as L8, but solve() starts from Eq. 25's own f_delta at a = 1e-3.
    Same mark, 1e-5."""
    bg, g_eff, t = _bc()
    bgb = dataclasses.replace(bg, g=g_eff)
    zz = np.array([100.0, 10.0, 1.0, 0.0, 1 / L.A_INIT - 1])
    x = np.log(1 / (1 + zz))
    d25 = np.interp(x, t["x"], t["delta"])
    f0 = np.interp(x[-1], t["x"], np.gradient(t["delta"], t["x"])) / d25[-1]
    D = L.solve(bgb, "C", zz, start=(L.A_INIT, f0)).D
    print("L8b", rel(D[:-1] / D[-1], d25[:-1] / d25[-1]))
    assert rel(D[:-1] / D[-1], d25[:-1] / d25[-1]) < 1e-5
