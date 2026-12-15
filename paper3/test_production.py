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
