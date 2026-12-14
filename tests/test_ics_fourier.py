"""v2.2 initial conditions drawn per Fourier mode (ic_mode="fourier"), and the legacy mode kept for v2.1.4 results.

(a) the same seed and box at two resolutions: every mode below the coarse Nyquist frequency equal to round-off,
    max |a - b| / rms(|a|) < 1e-12 (linear fields compared in Fourier space, not particle positions).
    The round-off on each coefficient is about eps * log2(n^3) * rms(|a|), the same absolute size for every mode.
    The earlier per-mode metric max |a - b| / |a| divided that by each mode's own amplitude, so over ~2e6 modes it
    was set by the smallest |a| and failed at 128^3/256^3 (1.054e-12) with bitwise-identical draws. It is still
    printed (pytest -s) for the record; STATUS I1a;
(b) legacy mode reproduces v2.1.4 bit for bit (hashes recorded with cosmology-sims 2.1.4 from PyPI, macOS arm64);
(c) fixed and paired starts with the Fourier noise: every mode's power is the input P(k) (D2) and pairs are exact
    negatives;
(d) the measured P(k) of a Fourier-mode field matches the input within cosmic variance.
"""
import hashlib
import platform
import sys

import numpy as np
import pytest

import cosmology_sims as cs
from cosmology_sims import _core

C = cs.Cosmology()
ARGS = (0.0, C.omega_m, C.omega_b, C.h, C.ns, C.sigma8)


def field(n, box, seed, mode, **kw):
    return _core.linear_field(n, box, seed, *ARGS, threads=2, ic_mode=mode, **kw)


def phys_modes(d, box):
    """Physical Fourier coefficients (L/n)^3 FFT(delta): the same at every n for the same mode."""
    n = d.shape[0]
    return np.fft.fftn(d) * (box / n) ** 3


def common(dk, n_coarse):
    """The modes with every |k_i| < n_coarse / 2 (below the coarse Nyquist), as a (kz, ky, kx) signed-index cube."""
    n = dk.shape[0]
    idx = np.r_[0:n_coarse // 2, n - n_coarse // 2 + 1:n]
    return dk[np.ix_(idx, idx, idx)]


@pytest.mark.parametrize("n1,n2", [(32, 64), (128, 256)])
def test_fourier_modes_independent_of_resolution(n1, n2):
    box = 256.0
    a = common(phys_modes(field(n1, box, 11, "fourier"), box), n1)
    b = common(phys_modes(field(n2, box, 11, "fourier"), box), n1)
    a, b = a.ravel()[1:], b.ravel()[1:]                     # drop k = 0 (zero in both)
    d = np.abs(a - b)
    per_mode, vs_rms = np.max(d / np.abs(a)), d.max() / np.sqrt(np.mean(np.abs(a) ** 2))
    print(f"I1a {n1}/{n2}: max|a-b|/|a| = {per_mode:.3e} (old metric), max|a-b|/rms|a| = {vs_rms:.3e}")
    assert vs_rms < 1e-12
    # the legacy field is not resolution-independent (this is what the new mode fixes)
    la = common(phys_modes(field(n1, box, 11, "legacy"), box), n1).ravel()[1:]
    lb = common(phys_modes(field(n2, box, 11, "legacy"), box), n1).ravel()[1:]
    assert np.median(np.abs(la - lb) / np.abs(la)) > 0.5


def test_fourier_nyquist_planes_and_reality():
    n = 32
    dk = np.fft.fftn(field(n, 64.0, 3, "fourier"))
    h = n // 2
    assert np.all(np.abs(dk[h, :, :]) < 1e-9) and np.all(np.abs(dk[:, h, :]) < 1e-9) and np.all(np.abs(dk[:, :, h]) < 1e-9)
    assert abs(dk[0, 0, 0]) < 1e-9


V214 = {"plain": "d1fd4e891ab1e7019f15b312556225548ca7fd106cfc7017e79e7e2cdf3fa550",
        "fixed": "a5e9e5bf873f5cffb3342c79aacbb08c45d6e4ad72151d0d331a3f6f28135b62",
        "table": "6ca55bf2e3b7de1610883ded8cd07a7ed3155242868d53141290f057916754b5",
        "gravity": "93215301c8846ff608fe5d20b595552d64a6683ee059289230fa1f307e6b5771"}


@pytest.mark.skipif(not (sys.platform == "darwin" and platform.machine() == "arm64"),
                    reason="hashes recorded on macOS arm64; floating-point libraries differ elsewhere")
def test_legacy_reproduces_v214_bitwise():
    h = lambda a: hashlib.sha256(np.ascontiguousarray(a).tobytes()).hexdigest()
    assert h(_core.linear_field(32, 64.0, 1, 0.0, 0.315, 0.049, 0.674, 0.965, 0.811, 2)) == V214["plain"]
    assert h(_core.linear_field(32, 64.0, 7, 1.5, 0.3, 0.05, 0.7, 0.96, 0.8, 2, fixed=True)) == V214["fixed"]
    k = np.geomspace(1e-3, 10, 50)
    p = 1e4 * k / (1 + (k / 0.02) ** 3)
    assert h(_core.linear_field_table(32, 64.0, 3, list(k), list(p), 0.0, 2)) == V214["table"]
    sim = cs.Gravity(cs.Cosmology(), n=32, box=64, seed=2, steps=10, threads=2, ic_mode="legacy").run_to(z=0)
    assert h(sim.positions()) == V214["gravity"]


def test_fixed_and_paired_fourier():
    n, box = 32, 128.0
    d = cs.Gravity(C, n=n, box=box, seed=5, fixed=True, threads=2).delta0
    dk = np.fft.fftn(d)
    kf = 2 * np.pi / box
    f = np.fft.fftfreq(n, 1.0 / n)
    kz, ky, kx = np.meshgrid(f, f, f, indexing="ij")
    k = kf * np.sqrt(kx**2 + ky**2 + kz**2)
    ok = (k > 0) & (np.abs(kx) < n // 2) & (np.abs(ky) < n // 2) & (np.abs(kz) < n // 2)
    pk_in = C.linear_pk(k[ok])
    pk = np.abs(dk[ok]) ** 2 * box**3 / n**6
    assert np.max(np.abs(pk / pk_in - 1)) < 1e-6              # D2: every mode has exactly the input power
    pair = cs.Gravity(C, n=n, box=box, seed=5, fixed=True, paired=True, threads=2).delta0
    assert np.array_equal(pair, -d)


def test_fourier_pk_matches_input_within_cosmic_variance():
    n, box = 128, 512.0
    d = field(n, box, 21, "fourier")
    k, p, modes = cs.power_spectrum(d, box, order=0)
    k, p, modes = np.asarray(k), np.asarray(p), np.asarray(modes)
    sel = (k > 0) & (k < 0.8 * np.pi * n / box) & (modes >= 20)
    z = (p[sel] / C.linear_pk(k[sel]) - 1) / np.sqrt(2.0 / modes[sel])   # Gaussian field: var(P)/P^2 = 2/N_modes
    assert np.all(np.abs(z) < 5), np.abs(z).max()
    assert abs(np.mean(z**2) - 1) < 0.35, np.mean(z**2)       # chi2 per shell ~ 1 (about 70 shells)


@pytest.mark.parametrize("n1,n2", [(32, 64), (128, 256)])
def test_fourier_noise_draws_identical_across_resolution(n1, n2):
    # the draws themselves, before any FFT: every mode below the coarse Nyquist bitwise equal
    a, b = common(_core.fourier_noise(n1, 11), n1), common(_core.fourier_noise(n2, 11), n1)
    assert np.array_equal(a, b)
    u2 = np.abs(b) ** 2
    assert abs(np.mean(u2[u2 > 0]) - 1) < 0.01               # unit variance on the drawn modes (k = 0, Nyquist are zero)
