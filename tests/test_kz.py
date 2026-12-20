"""cosmology_sims.kz (paper 2) stays separate from the core, and its vendored files stay the paper's."""
import filecmp, os, subprocess, sys

import numpy as np
import pytest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BARE = ["common", "flood_symm", "cond_scan", "linstab", "chance_baseline", "run11", "run12"]


def test_core_import_does_not_load_kz():
    code = "import sys, cosmology_sims; print([m for m in sys.modules if m.startswith('cosmology_sims.kz')])"
    assert subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip() == "[]"


def test_core_unchanged_against_main():
    ref = next((r for r in ("main", "origin/main") if subprocess.run(["git", "rev-parse", "--verify", "-q", r],
                cwd=ROOT, capture_output=True).returncode == 0), None)
    if ref is None:
        pytest.skip("no main ref in this checkout (shallow CI clone)")
    d = subprocess.run(["git", "diff", "--stat", ref, "--", "python/cosmology_sims", ":!python/cosmology_sims/kz"],
                       cwd=ROOT, capture_output=True, text=True, check=True).stdout
    assert d == ""


def test_vendored_files_are_the_papers():
    v = os.path.join(ROOT, "python", "cosmology_sims", "kz", "_vendor")
    for sub in ("flood", "walls"):
        for f in sorted(os.listdir(os.path.join(v, sub))):
            if f.endswith(".py"):
                assert filecmp.cmp(os.path.join(v, sub, f), os.path.join(ROOT, "paper2", "python", sub, f), shallow=False), f


def test_score_leaves_sys_path_and_modules_clean():
    from cosmology_sims import kz
    path = sys.path[:]
    n = 16
    sg = np.indices((n, n, n))[0] < n // 2  # two slabs, one per sign
    chi, eps = np.where(sg, 1.0, -1.0), -np.ones((n, n, n))
    dom = np.where(sg, 1, 2).astype(np.int64)
    r = kz.score(eps, chi, dom, lc=0.25, box=n, label="t", seed=1, z="0", nshift=20)
    assert r["purity"] == 1.0 and 0 < r["skill"] <= 1
    assert sys.path == path and not [m for m in BARE if m in sys.modules]


def test_find_binary_error(monkeypatch):
    from cosmology_sims import kz
    monkeypatch.setenv("COSMOLOGY_SIMS_KZ_SYMM", "/nonexistent/kz-symm")
    with pytest.raises(FileNotFoundError, match="COSMOLOGY_SIMS_KZ_SYMM"):
        kz.find_binary("kz-symm")
