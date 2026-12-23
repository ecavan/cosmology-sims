"""cosmology_sims.kz (paper 2) stays separate from the core, and its vendored files stay the paper's."""
import filecmp, os, subprocess, sys

import numpy as np
import pytest

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BARE = ["common", "flood_symm", "cond_scan", "linstab", "chance_baseline", "run11", "run12", "score24"]


def test_core_import_does_not_load_kz():
    code = "import sys, cosmology_sims; print([m for m in sys.modules if m.startswith('cosmology_sims.kz')])"
    assert subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip() == "[]"


def test_core_unchanged_against_main():
    ref = next((r for r in ("origin/main", "main") if subprocess.run(["git", "rev-parse", "--verify", "-q", r],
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


def _two_wells(n=16):
    g = np.indices((n, n, n))
    return np.minimum(((g - 4) ** 2).sum(0), ((g - 12) ** 2).sum(0)) * 0.01 - 0.5


def test_b1():
    from cosmology_sims import kz
    eps = _two_wells()
    lab = kz.b1(eps)
    assert lab.max() == 2 and np.array_equal(lab, kz._V["score24"].b1(eps))
    slab = np.zeros((8, 8, 8)); slab[[0, 1, 7]] = -1  # crosses the periodic x face
    assert kz.b1(slab).max() == 1


def test_b2():
    from cosmology_sims import kz
    eps = _two_wells()
    lab = kz.b2(eps)
    assert lab[4, 4, 4] > 0 and lab[12, 12, 12] > 0 and lab[4, 4, 4] != lab[12, 12, 12]
    assert len(np.unique(lab[eps < 0])) == 2 and (lab[eps >= 0] == 0).all()
    assert np.array_equal(lab, kz._V["score24"].b2(eps))


def test_ari():
    from cosmology_sims import kz
    path = sys.path[:]
    x = np.array([0, 0, 1, 1])
    assert kz.ari(x, x) == 1.0 and kz.ari(x, np.array([5, 5, 2, 2])) == 1.0
    assert abs(kz.ari(x, np.array([0, 0, 1, 2])) - 0.5714285714285715) < 1e-12
    n = 16
    pred = np.where(np.indices((n, n, n))[0] < n // 2, 1, 2).astype(np.int32)
    offs = kz.offsets(n, lc=0.25, box=n, label="t", seed=1, z="0", nshift=20)
    a0, c, sk, ns = kz.ari_skill(pred, pred.copy(), np.ones(pred.shape, bool), offs)
    assert a0 == 1.0 and c < 1 and sk == 1.0 and ns == n ** 3
    assert sys.path == path and not [m for m in BARE if m in sys.modules]


def test_mode_partition_save_mode(monkeypatch, tmp_path):
    from cosmology_sims import kz
    r12 = kz._load()["run12"]
    seen = []

    def fake(s, l, out):
        seen.append(os.environ.get("KZ_SAVE_MODE"))
        with open(f"{out}/b_{s}_l{l}.csv", "w") as f:
            f.write("setting,lseed\n%s,%d\n" % (s, l))

    monkeypatch.setattr(r12, "part_b", fake)
    kw = dict(runs=tmp_path, z="-0.117", chance_csv=str(tmp_path / "c.csv"))
    monkeypatch.delenv("KZ_SAVE_MODE", raising=False)
    kz.mode_partition("A", 31, tmp_path, save_mode=tmp_path / "m", **kw)
    assert seen[-1] == str(tmp_path / "m") and "KZ_SAVE_MODE" not in os.environ
    monkeypatch.setenv("KZ_SAVE_MODE", "other")
    kz.mode_partition("A", 31, tmp_path, save_mode=tmp_path / "m", **kw)
    assert seen[-1] == str(tmp_path / "m") and os.environ["KZ_SAVE_MODE"] == "other"
    kz.mode_partition("A", 31, tmp_path, **kw)
    assert seen[-1] is None and os.environ["KZ_SAVE_MODE"] == "other"


def test_symm_saveat(tmp_path):
    from cosmology_sims import kz
    try:
        kz.find_binary("kz-symm")
    except FileNotFoundError:
        pytest.skip("kz-symm not built")
    n, box, z = 32, 48, "-0.117"
    g = kz.make_density(str(tmp_path / "g.f32"), n=n, box=box, seed=2)
    k = dict(n=n, np=n, box=box, lc=2, zstar=-0.3, lseed=2, noise=0, cap=30, density="pm", deconv=2, pmsteps=30,
             outs=f"0,{z}", smooth=2, threads=1, glin=g)
    for d, extra in (("all", {}), ("at", {"saveat": z})):
        os.makedirs(tmp_path / d)
        kz.run_symm(str(tmp_path / f"{d}.csv"), save=str(tmp_path / d), **k, **extra)
    assert filecmp.cmp(tmp_path / "all.csv", tmp_path / "at.csv", shallow=False)
    at = sorted(os.listdir(tmp_path / "at"))
    assert len(at) == 2 and all(z in f for f in at)
    assert all(filecmp.cmp(tmp_path / "all" / f, tmp_path / "at" / f, shallow=False) for f in at)
    os.makedirs(tmp_path / "bad")
    with pytest.raises(subprocess.CalledProcessError):
        kz.run_symm(str(tmp_path / "bad.csv"), save=str(tmp_path / "bad"), **k, saveat="0.5")


def test_vendored_test_score24():
    r = subprocess.run([sys.executable, os.path.join(ROOT, "paper2", "python", "walls", "test_score24.py")],
                       capture_output=True, text=True)
    assert r.returncode == 0 and "test_score24 PASS" in r.stdout
