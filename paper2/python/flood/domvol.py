"""domvol.py: volume-weighted domain statistics for measured (symm field) and predicted (flood_symm) domains.

Measured domains: same-sign components of the condensed region with >= 8 sites (symm / lib.rs, via flood_symm.measured).
Predicted domains: flood_symm labels restricted to the condensed region (the same volume as the measured ones), >= 8.
Per field and kind: share of the condensed volume in the largest domain and in the largest two; volume-weighted mean
size V_w = sum(V^2)/sum(V) as the equivalent diameter (6 V_w / pi)^(1/3); number of domains with equivalent diameter
>= 10 and >= 20 Mpc/h; share of measured walls (condensed sign-change links) with an end in a domain of that kind
whose equivalent diameter is < 10 Mpc/h.
    python3 domvol.py --eps E.f32 --chi C.i8 --n N --box B [--dom DOM.npy] --label TEXT --out OUT.csv
"""
import argparse, csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import label_periodic  # noqa: E402
import flood_symm as fs  # noqa: E402


def stats(lab, cm, sgn, dx, minsize=8):
    """lab: domain labels (0 = none) on the box; only sites in cm count. Returns the dict of statistics."""
    lab = np.where(cm, lab, 0)
    sz = np.bincount(lab.ravel())
    sz[0] = 0
    keep = sz >= minsize
    v = sz[keep] * dx ** 3
    vc = cm.sum() * dx ** 3
    d_eq = lambda x: (6 * x / np.pi) ** (1 / 3)
    vs = np.sort(v)[::-1]
    small = np.zeros(sz.size, bool); small[keep] = d_eq(sz[keep] * dx ** 3) < 10
    nw = ns = 0
    for ax in range(3):
        wl = cm & np.roll(cm, -1, ax) & (sgn != np.roll(sgn, -1, ax))
        nw += int(wl.sum())
        ns += int((wl & (small[lab] | small[np.roll(lab, -1, ax)])).sum())
    return dict(n_dom=int(keep.sum()), top1=float(vs[0] / vc) if vs.size else 0.0,
                top2=float(vs[:2].sum() / vc) if vs.size else 0.0,
                vw_deq=float(d_eq((v ** 2).sum() / v.sum())) if v.size else float('nan'),
                n_ge10=int((d_eq(v) >= 10).sum()), n_ge20=int((d_eq(v) >= 20).sum()),
                walls_small=ns / max(nw, 1), walls=nw)


def measured_labels(cm, chi):
    """same-sign components of the condensed region (lib.rs components), one label array"""
    out = np.zeros(cm.shape, np.int64); off = 0
    for m in (cm & (chi >= 0), cm & (chi < 0)):
        lab, k = label_periodic(m)
        out += np.where(lab > 0, lab + off, 0); off += k
    return out


def main():
    p = argparse.ArgumentParser()
    for k, t in [('eps', str), ('chi', str), ('n', int), ('box', float), ('dom', str), ('label', str), ('out', str)]:
        p.add_argument('--' + k, type=t)
    o = p.parse_args()
    n = o.n; dx = o.box / n
    chi = np.fromfile(o.chi, dtype=np.int8).reshape(n, n, n).astype(np.float64) / 100
    eps = np.fromfile(o.eps, dtype='<f4').reshape(n, n, n).astype(np.float64)
    m = fs.measured(eps, chi)
    cm, sgn = m['cm'], m['sgn']
    rows = [dict(kind='measured', **stats(measured_labels(cm, chi), cm, sgn, dx))]
    if o.dom:
        rows.append(dict(kind='predicted', **stats(np.load(o.dom).astype(np.int64), cm, sgn, dx)))
    new = not os.path.exists(o.out)
    with open(o.out, 'a', newline='') as f:
        w = csv.DictWriter(f, ['label', 'kind', 'n_dom', 'top1', 'top2', 'vw_deq', 'n_ge10', 'n_ge20', 'walls_small', 'walls'])
        if new:
            w.writeheader()
        for r in rows:
            w.writerow(dict(label=o.label, **r))
            print(o.label, r, flush=True)


if __name__ == '__main__':
    main()
