"""score_ckpt.py: score a flood from a checkpoint once it has passed an output step (the checkpoint stores the
predicted domains at each output already reached). Same comparison as flood_symm.main (compare(), r = 2, 3, 4),
one CSV row per output found; also saves the domain array next to --cache for step 3.
    python3 score_ckpt.py --ckpt CK.npz --n 512 --box 256 --lc 2 --fields DIR --tag TAG --out OUT.csv [--cache DIR]
"""
import argparse, csv, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flood_symm as fs  # noqa: E402

p = argparse.ArgumentParser()
for k, t in [('ckpt', str), ('n', int), ('box', float), ('lc', float), ('fields', str), ('tag', str), ('out', str),
             ('cache', str)]:
    p.add_argument('--' + k, type=t)
o = p.parse_args()
z = np.load(o.ckpt)
rows = []
for i, a in enumerate(z['res_a']):
    zz = round(1 / float(a) - 1, 6)
    fz = '0' if zz == 0 else f'{zz:g}'
    dom = z[f'res_{i}']
    if o.cache:
        os.makedirs(o.cache, exist_ok=True)
        np.save(f'{o.cache}/dom_{o.tag}_A_z{float(zz)}.npy', dom)
    n = o.n
    chi = np.fromfile(f'{o.fields}/chi_{o.tag}_z{fz}.i8', dtype=np.int8).reshape(n, n, n).astype(np.float64) / 100
    eps = np.fromfile(f'{o.fields}/eps_{o.tag}_z{fz}.f32', dtype='<f4').reshape(n, n, n).astype(np.float64)
    r, _ = fs.compare(eps, chi, dom, o.box / n, o.box)
    r.update(tag=o.tag, mode='A', N=None, z=zz, flood_s=-1, n=n, box=o.box, lc=o.lc)
    rows.append(r)
    print(r, flush=True)
if rows:
    new = not os.path.exists(o.out)
    with open(o.out, 'a', newline='') as f:
        w = csv.DictWriter(f, list(rows[0]))
        if new:
            w.writeheader()
        w.writerows(rows)
