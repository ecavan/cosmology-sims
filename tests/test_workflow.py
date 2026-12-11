"""Regression test for the D5 failure: `simulate --field symmetron` (Symmetron.chi is a method)."""
import json

import numpy as np

from cosmology_sims.workflow import new_model, simulate_model


def test_simulate_with_symmetron(tmp_path):
    p = new_model("m", "w0wa", tmp_path)
    best = {"h": 0.675, "omega_b": 0.02223, "omega_bc": 0.1414, "w0": -0.9, "wa": -0.2, "sigma8": 0.8}
    lcdm = {"h": 0.675, "omega_b": 0.02223, "omega_bc": 0.1414, "sigma8": 0.8}
    (tmp_path / "m_fit.json").write_text(json.dumps({"best": best, "best_lcdm": lcdm}))
    out, info = simulate_model(p, n=32, box=64, steps=20, field="symmetron", lc=3.0, threads=2)
    assert out["symmetron_chi_slice"].shape == (32, 32)
    assert 0 <= info["symmetron"]["broken_frac"] <= 1
    assert np.all(np.isfinite(out["model_P"]))
