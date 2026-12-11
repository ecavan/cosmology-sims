"""Paired-and-fixed initial conditions and COLA (instructor's second list, items 2 and 4; STATUS.md D2, D4)."""
import numpy as np

import cosmology_sims as cs

C = cs.Cosmology()


def _shell_mean_pin(n, box, k_meas):
    kf = 2 * np.pi / box
    f = np.fft.fftfreq(n, 1 / n)
    m = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2).ravel()
    sh = np.round(m).astype(int)
    p = np.zeros(m.size)
    p[m > 0] = C.linear_pk(kf * m[m > 0])
    return np.array([p[sh == s].mean() for s in range(1, len(k_meas) + 1)])


def test_fixed_amplitudes_give_input_pk():
    """D2: fixed amplitudes give the input P(k) at the start to 1e-6 per shell (Angulo & Pontzen 2016)."""
    n, box = 64, 256.0
    g = cs.Gravity(C, n=n, box=box, seed=3, fixed=True, threads=2)
    k, p, _ = cs.power_spectrum(g.delta0, box)
    want = _shell_mean_pin(n, box, k)
    full = k <= np.pi * n / box   # shells up to the Nyquist frequency
    assert np.abs(p[full] / want[full] - 1).max() < 1e-6


def test_paired_partner_is_negated():
    a = cs.Gravity(C, n=32, box=64, seed=2, fixed=True, threads=2).delta0
    b = cs.Gravity(C, n=32, box=64, seed=2, fixed=True, paired=True, threads=2).delta0
    assert np.array_equal(a, -b)


def test_default_initial_conditions_unchanged():
    a = cs.Gravity(C, n=32, box=64, seed=2, threads=2).delta0
    b = cs.Gravity(C, n=32, box=64, seed=2, fixed=False, paired=False, threads=2).delta0
    assert np.array_equal(a, b)


def test_cola_resume_bitwise(tmp_path):
    kw = dict(n=32, box=64, seed=1, steps=10, method="cola", lpt=2, threads=2)
    full = cs.Gravity(C, **kw).run_to(z=1).run_to(z=0)
    cs.Gravity(C, **kw).run_to(z=1, checkpoint_dir=tmp_path)
    back = cs.Gravity.resume(tmp_path).run_to(z=0)
    assert np.array_equal(full.positions(), back.positions()) and np.array_equal(full.pm.momenta(), back.pm.momenta())


def test_cola_close_to_pm_small():
    kw = dict(n=32, box=64, seed=1, threads=2)
    ref = cs.Gravity(C, steps=200, **kw).run_to(z=0).power_spectrum()
    co = cs.Gravity(C, steps=20, method="cola", **kw).run_to(z=0).power_spectrum()
    sel = ref.k <= 0.5
    assert np.abs(co.P[sel] / ref.P[sel] - 1).max() < 0.02
