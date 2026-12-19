"""Step-1 diagnostic for the 256^3 recipe test (exploratory, not scored).

For one run:
  - at z = -0.1, -0.2 and at condensation onset (the first output whose symm CSV row has a condensed piece): the
    number of connected pieces of the deep region (eps < -0.1, 6-neighbour, periodic), the largest piece's share of the
    deep region, and how many measured domains (same-sign components, size >= 8, of the condensed region, as symm's
    measure) lie inside that largest piece;
  - from the density dumps: the first grid at which the deep region percolates (a cluster of the non-periodic labelling
    touches two opposite faces of the box), against condensation onset.
    python3 recipe_diag.py RUN_FIELDS RUN_DUMPS SYMM_CSV N BOX LC TAG_IN_FILES [--zstar -0.3 --cap 30]
"""
import argparse, os, sys
import numpy as np
import scipy.ndimage as ndi

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "flood"))
from common import label_periodic  # noqa: E402
import flood_symm as fs  # noqa: E402

ap = argparse.ArgumentParser()
for k in ("fields", "dumps", "csv", "tag"):
    ap.add_argument(k)
ap.add_argument("n", type=int)
ap.add_argument("--zstar", type=float, default=-0.3)
ap.add_argument("--cap", type=float, default=30.0)
o = ap.parse_args()
n, a_star = o.n, 1 / (1 + o.zstar)

rows = [l.strip().split(",") for l in open(o.csv) if l[0] not in "#z"]
onset = next((float(r[0]) for r in rows if int(r[4]) > 0), None)
zname = lambda z: "0" if z == 0 else f"{z:g}"


def at_output(z):
    eps = np.fromfile(f"{o.fields}/eps_{o.tag}_z{zname(z)}.f32", "<f4").reshape(n, n, n).astype(float)
    chi = np.fromfile(f"{o.fields}/chi_{o.tag}_z{zname(z)}.i8", np.int8).reshape(n, n, n).astype(float) / 100
    m = fs.measured(eps, chi)
    lab, cond = m["piece_lab"], m["piece_cond"]
    sz = np.bincount(lab.ravel())
    sz[0] = 0
    big = int(np.argmax(sz))
    deep_total = int(sz.sum())
    n_pieces = int((sz[1:] > 0).sum())
    n_pieces8 = int((sz[1:] >= 8).sum())
    inside = 0
    total = 0
    for sign in (m["cm"] & m["sgn"], m["cm"] & ~m["sgn"]):
        dl, k = label_periodic(sign)
        dsz = np.bincount(dl.ravel(), minlength=k + 1)
        for d in range(1, k + 1):
            if dsz[d] >= 8:
                total += 1
                if np.any(lab[dl == d] == big):
                    inside += 1
    return dict(z=z, pieces=n_pieces, pieces8=n_pieces8, largest_share=sz[big] / max(deep_total, 1),
                largest_condensed=bool(cond[big]), domains=total, domains_in_largest=inside)


zs = [-0.1, -0.2] + ([onset] if onset is not None and onset not in (-0.1, -0.2) else [])
print(f"# {o.tag}: condensation onset (first output with a condensed piece): z = {onset}")
print("z,deep_pieces,deep_pieces_ge8,largest_piece_share,largest_condensed,measured_domains,domains_in_largest")
for z in sorted(zs, reverse=True):
    r = at_output(z)
    print(f"{z},{r['pieces']},{r['pieces8']},{r['largest_share']:.4f},{r['largest_condensed']},{r['domains']},{r['domains_in_largest']}")

grids = []
for line in open(f"{o.dumps}/dumps.txt"):
    if line.strip() and not line.startswith("#"):
        a, f = line.split()
        grids.append((float(a), f))
grids.sort()
first = None
print("# percolation of the deep region in the dumps (spanning cluster, non-periodic labelling)")
print("a,z,deep_frac,largest_share,spans")
for a, f in grids:
    d = np.fromfile(f"{o.dumps}/{f}", "<f4").reshape(n, n, n).astype(float)
    eps = np.clip((a_star / a) ** 3 * d - 1.0, -1.0, o.cap)
    deep = eps < -0.1
    lab, k = ndi.label(deep)
    sz = np.bincount(lab.ravel()); sz[0] = 0
    spans = False
    for ax in range(3):
        lo = np.unique(np.take(lab, 0, axis=ax)); hi = np.unique(np.take(lab, n - 1, axis=ax))
        if np.intersect1d(lo[lo > 0], hi[hi > 0]).size:
            spans = True
    if spans and first is None:
        first = a
    print(f"{a:.5f},{1 / a - 1:.4f},{deep.mean():.4f},{sz.max() / max(sz.sum(), 1):.4f},{spans}")
print(f"# deep region first percolates at a = {first} (z = {1 / first - 1 if first else None}); "
      f"condensation onset z = {onset}"
      + ("; percolating already at the first dump" if first == grids[0][0] else ""))
