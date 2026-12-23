"""Paper 3 production: the paired (phase-flipped) start. pytest paper3/test_production.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import linear as L  # noqa: E402
import sim  # noqa: E402
import production  # noqa: E402


def test_paired_flip_inherited_by_model():
    bg = L.onset(0.31 * 4 ** 0.15, 0.05, 3.0)
    tw = L.twin(bg)
    kw = dict(n=32, box=128.0, steps=5, z_out=())
    out = {p: sim.run(bg, "A", tw, paired=p, **kw)["gravity"] for p in (False, True)}
    d0, d1 = np.asarray(out[False].delta0), np.asarray(out[True].delta0)
    assert np.abs(d0).max() > 0 and np.array_equal(d1, -d0)
    twins = {p: sim.run(tw, "A", tw, mode_twin=True, paired=p, **kw)["gravity"] for p in (False, True)}
    assert np.array_equal(np.asarray(twins[True].delta0), -np.asarray(twins[False].delta0))
    t = np.asarray(twins[False].delta0)                          # model = twin x one constant (fixed amplitude)
    c = float((d0 * t).sum() / (t * t).sum())
    assert c > 0 and np.allclose(d0, c * t, rtol=1e-6, atol=1e-12)


def test_job_list():
    production._check()


def test_round4_knobs_default_and_set(monkeypatch):
    """Round 4: P3_AMP scales the base sigma8 (twin and model), P3_BOX the box; unset they reproduce production."""
    import importlib
    import production as pr
    monkeypatch.delenv("P3_AMP", raising=False)
    monkeypatch.delenv("P3_BOX", raising=False)
    pr = importlib.reload(pr)
    assert pr.BOX == 512.0 and pr.AMP == 1.0
    assert abs(pr.setup("twin_onset_fa_s1p")[2]["base"].sigma8 - 0.811) < 1e-12
    monkeypatch.setenv("P3_AMP", "1.5")
    monkeypatch.setenv("P3_BOX", "256")
    pr = importlib.reload(pr)
    _, _, kw, _ = pr.setup("B1_nu+0.05_fa_s1p")
    assert pr.BOX == 256.0 and kw["box"] == 256.0 and abs(kw["base"].sigma8 - 1.2165) < 1e-12
    monkeypatch.delenv("P3_AMP")
    monkeypatch.delenv("P3_BOX")
    importlib.reload(pr)


def test_round9_sumw_readout_leaves_power_bitwise():
    """Round 9: reading the weights for sum w, sum w^2 (P3_SUMW) leaves the power spectrum bitwise unchanged:
    two identical small B1 runs, one reading pm.weights() before each spectrum, give equal P(k) at every output."""
    import numpy as np
    import cosmology_sims as cs
    import linear as L
    import production as pr
    import sim
    bg = pr._onset_bg(L, 0.05)
    tw = L.twin(bg)
    out = []
    for read in (False, True):
        o = sim.run(bg, "B1", tw, n=16, box=64.0, steps=20, seed=3, z_out=(), threads=1, exchange_kw=dict(split=4))
        g, pm = o["gravity"], o["gravity"].pm
        ps = []
        for z in (2.0, 1.0, 0.0):
            g.run_to(z)
            if read:
                w = np.asarray(pm.weights(), np.float64)
                assert w.size > 16 ** 3 and np.isfinite(np.sum(w * w))
            ps.append(cs.power_spectrum(pm.deposit(16, 2), 64.0, order=2, threads=1)[1])
        out.append(ps)
    assert all(np.array_equal(a, b) for a, b in zip(*out))
