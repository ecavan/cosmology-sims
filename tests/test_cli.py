"""v2.1 command line and cs.compare (smoke tests: they run and write their files)."""
import subprocess
import sys

import matplotlib

matplotlib.use("Agg")

import cosmology_sims as cs
from cosmology_sims.cli import estimate, main


def test_run_writes_files(tmp_path):
    main(["run", "--model", "yukawa", "--n", "16", "--box", "32", "--steps", "10", "--threads", "2", "--out", str(tmp_path / "r")])
    for suffix in (".npz", ".json", "_pk.csv"):
        assert (tmp_path / f"r{suffix}").exists()


def test_compare_writes_png(tmp_path):
    main(["compare", "--models", "gr,yukawa,ndgp", "--n", "16", "--box", "32", "--steps", "10", "--threads", "2",
          "--out", str(tmp_path / "c.png")])
    assert (tmp_path / "c.png").stat().st_size > 10000


def test_compare_function_rejects_mismatched_runs():
    c = cs.Cosmology()
    a, b = cs.Gravity(c, n=16, box=32, steps=5, threads=2), cs.Gravity(c, n=16, box=64, steps=5, threads=2)
    try:
        cs.compare([a, b])
    except ValueError:
        return
    raise AssertionError("expected ValueError")


def test_estimate_positive():
    e = estimate("fofr", 32, steps=20, threads=2)
    assert e["memory_gb"] > 0 and e["total_s"] > 0 and e["steps"] == 20


def test_console_script_demo(tmp_path):
    out = tmp_path / "demo.png"
    r = subprocess.run([sys.executable, "-m", "cosmology_sims.cli", "demo", "--threads", "2", "--out", str(out)],
                       capture_output=True, text=True, timeout=600)
    assert r.returncode == 0, r.stderr
    assert out.exists()


def test_compare_void_panel(tmp_path):
    c = cs.Cosmology()
    sims = [cs.Gravity(c, n=32, box=128, steps=20, threads=2).run_to(z=0),
            cs.NDGPGravity(c, 1.0, n=32, box=128, steps=20, threads=2).run_to(z=0)]
    fig = cs.compare(sims, ["GR", "nDGP"], voids=True, path=tmp_path / "v.png")
    assert len(fig.axes) >= 7 and (tmp_path / "v.png").exists()
