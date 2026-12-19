"""PREDICTIONS_B1PRIME.md G1: nu = 0 null. B1p on the nu = 0 onset background must be bitwise reading A's run
(stage1_tests S1 settings: n = 64, box 256, 50 steps). Writes out/b1prime/g1_null.json; last line PASS or FAIL."""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import linear as L  # noqa: E402
import sim  # noqa: E402

bg0 = L.onset(0.31, 0.0, 3.0)
tw = L.twin(bg0)
kw = dict(n=64, box=256.0, steps=50, threads=3)
a = sim.run(bg0, "A", tw, **kw)
b = sim.run(bg0, "B1p", tw, **kw)
same_x = bool(np.array_equal(a["x"], b["x"]))
same_p = bool(np.array_equal(a["spectra"][0.0][1], b["spectra"][0.0][1]))
st = b["stats"][0.0]
res = dict(positions_bitwise=same_x, pk_bitwise=same_p, max_dx=float(np.abs(a["x"] - b["x"]).max()),
           stats=dict(st), m_of_a=[float(bg0.m(x)) for x in (0.02, 0.5, 1.0)], git=sim.cs.__git_hash__)
res["pass"] = same_x and same_p
out = HERE / "out" / "b1prime"
out.mkdir(parents=True, exist_ok=True)
(out / "g1_null.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res))
print("G1 PASS" if res["pass"] else "G1 FAIL")
