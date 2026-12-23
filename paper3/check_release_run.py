"""Compare a rerun of B1_nu+0.05_s8_s101p (256^3, 256 Mpc/h) with the committed run, bitwise (RELEASE_CHECK.md).
    python check_release_run.py RUN_DIR        exit 0 on PASS, 1 on FAIL"""
import hashlib
import json
import re
import sys
from pathlib import Path

import numpy as np

want = dict(re.findall(r"(pk_\d\.\d{4}).*?`([0-9a-f]{64})`", (Path(__file__).parent / "RELEASE_CHECK.md").read_text()))
assert len(want) == 8
d = Path(sys.argv[1])
z, meta = np.load(d / "result.npz"), json.loads((d / "result.json").read_text())
ok = True
print("extra_scale", repr(meta["extra_scale"]), "same" if meta["extra_scale"] == 1.1941921865764258 else "DIFFERENT")
for k in sorted(want):
    h = hashlib.sha256(z[k].astype("<f8").tobytes()).hexdigest()
    ok &= h == want[k]
    print(k, h, "same" if h == want[k] else "DIFFERENT")
print("RELEASE CHECK", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
