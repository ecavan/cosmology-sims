"""Release check 2.3.0 (PREDICTIONS_REL230.md): compare rerun spectra with the committed ones, bit for bit.
    python release_check_230.py NEW_DIR REF_DIR     # each holds <job>/result.npz"""
import sys
from pathlib import Path
import numpy as np

JOBS = ("A_nu+0.05_s8_s101p", "B1_nu+0.05_s8_s101p")


def compare(new, ref, keys):
    """[(key, bitwise equal, largest |new - ref| / |ref|)]; a missing key or another shape or dtype is a FAIL."""
    out = []
    for k in keys:
        if k not in new or k not in ref or new[k].shape != ref[k].shape or new[k].dtype != ref[k].dtype:
            out.append((k, False, float("nan")))
            continue
        a, b = new[k], ref[k]
        with np.errstate(divide="ignore", invalid="ignore"):
            d = np.where(a == b, 0.0, np.abs(a - b) / np.abs(b))
        d = d[~(np.isnan(a) & np.isnan(b))]
        out.append((k, a.tobytes() == b.tobytes(), float(d.max()) if d.size else 0.0))
    return out


def _check():
    r = dict(x=np.array([1.0, 2.0]))
    assert compare(r, dict(r), ["x"]) == [("x", True, 0.0)]
    n = dict(x=np.array([1.0, np.nextafter(2.0, 3.0)]))
    assert compare(n, r, ["x"])[0][1] is False and 0 < compare(n, r, ["x"])[0][2] < 1e-15
    assert compare({}, r, ["x"])[0][1] is False


if __name__ == "__main__":
    _check()
    for j in JOBS:
        new, ref = (dict(np.load(Path(d) / j / "result.npz")) for d in sys.argv[1:3])
        z0 = [k for k in sorted(ref) if k.endswith("_0.0000") and k.startswith(("pk_", "tpi_"))]
        rest = [k for k in sorted(ref) if k not in z0]
        r = compare(new, ref, z0)
        print(f"{j}/result.npz z=0: {'PASS' if z0 and all(e for _, e, _ in r) else 'FAIL'}")
        for k, e, d in r:
            print(f"  {k}: {'equal' if e else 'DIFFERENT'}, largest relative difference {d:.3g}")
        r = compare(new, ref, rest)
        print(f"  (descriptive) other arrays bitwise equal: {sum(e for _, e, _ in r)}/{len(r)}"
              + "".join(f"\n    {k}: DIFFERENT, {d:.3g}" for k, e, d in r if not e))
