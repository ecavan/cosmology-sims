"""Fast checks of the Python API (pytest tests/). The physics is tested in the Rust crates (cargo test) and in
validation/; these check that the Python layer passes things through unchanged."""
import os
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

import cosmology_sims as cs
from cosmology_sims import _core

ROOT = Path(__file__).resolve().parents[1]


def test_background_basics():
    c = cs.Cosmology()
    assert abs(c.E(0.0)[0] - 1) < 1e-12
    z = np.array([0.5, 1.0, 2.0])
    assert np.allclose(c.luminosity_distance(z), (1 + z) * c.comoving_distance(z), rtol=1e-14)
    assert np.allclose(c.w_eff(z), -1, atol=1e-9)
    w0, wa, _ = cs.Cosmology(model="cpl", w0=-0.8, wa=-0.5).fit_cpl()
    assert abs(w0 + 0.8) < 1e-6 and abs(wa + 0.5) < 1e-6


def test_linear_field_seeded_and_normalised():
    a = _core.linear_field(32, 64.0, 3)
    assert np.array_equal(a, _core.linear_field(32, 64.0, 3))
    assert not np.array_equal(a, _core.linear_field(32, 64.0, 4))
    k, p, m = cs.power_spectrum(a, 64.0)
    lin = cs.Cosmology().linear_pk(k)
    # one realisation: the mode-weighted mean ratio over all shells is 1 within cosmic variance
    r = np.sum(m * p / lin) / m.sum()
    assert abs(r - 1) < 0.1, r


def test_gravity_run_and_save(tmp_path):
    sim = cs.Gravity(cs.Cosmology(), n=16, box=32, seed=1, steps=20).run_to(z=0)
    assert abs(sim.a - 1) < 1e-12
    x = sim.positions()
    assert x.shape == (16**3, 3) and np.all((x >= 0) & (x < 32))
    npz, js = sim.save(tmp_path / "run")
    arrays, meta = cs.load(tmp_path / "run")
    assert np.array_equal(arrays["positions"], x)
    assert meta["settings"]["n"] == 16 and meta["git_hash"] == cs.__git_hash__ and meta["cosmology_sims_version"] == cs.__version__


def test_memory_estimate_prints_over_4gb(capsys):
    cs.memory.check("symmetron", 64)
    assert capsys.readouterr().out == ""
    cs.memory.check("symmetron", 512)
    assert "memory estimate" in capsys.readouterr().out


def test_lattice_quench_breaks_symmetry():
    lat = cs.Lattice(16, dt=0.1, temp=1e-4, seed=2)
    lat.step(-1.0, steps=600)
    assert np.mean(np.abs(lat.phi)) > 0.8


@pytest.mark.skipif(shutil.which("cargo") is None, reason="needs cargo to build the symm command")
def test_symmetron_matches_symm_command(tmp_path):
    """The Python SymmetronPm gives the symm --density pm CSV numbers exactly (same f32 linear field)."""
    subprocess.run(["cargo", "build", "--release", "-q", "--bin", "symm"], cwd=ROOT, check=True)
    n, box = 32, 32.0
    g = _core.linear_field(n, box, 1).astype(np.float32)
    g.tofile(tmp_path / "g.f32")
    outs = [0.0, -0.1, -0.2]
    csv = subprocess.run([str(ROOT / "target/release/symm"), "--n", "32", "--np", "32", "--box", "32", "--lc", "2",
                          "--zstar", "-0.3", "--lseed", "1", "--noise", "0", "--density", "pm", "--glin",
                          str(tmp_path / "g.f32"), "--pmsteps", "100", "--deconv", "2", "--smooth", "1", "--outs",
                          "0,-0.1,-0.2", "--threads", "2"], check=True, capture_output=True, text=True).stdout
    rows = [r.split(",") for r in csv.splitlines()[2:]]
    s = _core.SymmetronPm(g.astype(np.float64), box, n, 2.0, -0.3, -0.2, 1.0, pmsteps=100, threads=2)
    for z, row in zip(outs, rows):
        s.run_to(z)
        m = s.measure()
        assert f"{s.a:.5}" == row[1] or f"{s.a:.5f}" == row[1]
        assert int(m["wall_links_condensed"]) == int(row[6]) and int(m["domains"]) == int(row[8])
        assert f"{m['broken_frac']:.4f}" == row[2] and f"{m['mean_abs_chi']:.4f}" == row[10]


def test_delta_c_spherical_collapse():
    """delta_c for Omega = 1 equals the value Sheth & Tormen 1999 quote (1.68647, Sec. 2) to 1e-5."""
    from cosmology_sims.halos import delta_c, DELTA_C_EDS
    assert abs(delta_c(1.0) / DELTA_C_EDS - 1) < 1e-5
    assert 1.66 < delta_c(0.315) < 1.686


def test_missing_emcee_names_the_pip_command(monkeypatch):
    import sys
    from cosmology_sims.constants import require_emcee
    monkeypatch.setitem(sys.modules, "emcee", None)          # makes `import emcee` raise ImportError
    with pytest.raises(ImportError, match="pip install emcee"):
        require_emcee()


def test_memory_estimate_measured_kinds():
    # peak RSS [GB] measured on macOS (M4 Pro, 8 threads), mean of 3 repeats. gravity and cola: the run itself after the
    # v2.2 memory changes (paper/mem_probe.py, paper/logs/item3/after2.jsonl, 2026-12-13); fofr, ndgp: 2.1.4 runs
    # including the power spectrum (paper/fig6_timing.csv, 2026-12-12), not remeasured
    measured = {("gravity", 64): 0.0556, ("gravity", 128): 0.2244, ("gravity", 256): 1.5749,
                ("cola", 64): 0.0629, ("cola", 128): 0.2831, ("cola", 256): 2.0446,
                ("fofr", 128): 0.4141, ("ndgp", 128): 0.4925}
    for (kind, n), gb in measured.items():
        est = cs.memory_estimate(kind, n, quiet=True) / 1e9
        assert abs(est / gb - 1) < 0.25, (kind, n, est, gb)
