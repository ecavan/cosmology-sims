"""Check flood_symm's symm helpers against a saved symm run: eps(x, a) vs the saved eps field, and `measured`
vs the CSV row (broken_frac, pieces, pieces_condensed, wall_links_condensed, domains_condensed).

    python3 check_symm_field.py LANDSCAPE.f32 N BOX ZSTAR CSV FIELDDIR TAG Z
"""
import sys, csv
import numpy as np
import flood_symm as fs

land, n, boxl, zstar, csvf, fdir, tag, z = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), *sys.argv[5:9]
row = [r for r in csv.DictReader(l for l in open(csvf) if not l.startswith('#')) if float(r['z']) == float(z)][0]
g = np.fromfile(land, dtype='<f4').reshape(n, n, n).astype(np.float64)
gv = float(((g - g.mean()) ** 2).mean())
bg = fs.Background(0.315)
eps_py = fs.symm_eps(g, gv, float(row['a']), 1 / (1 + zstar), bg)
eps = np.fromfile(f'{fdir}/eps_{tag}_z{z}.f32', dtype='<f4').reshape(n, n, n).astype(np.float64)
chi = np.fromfile(f'{fdir}/chi_{tag}_z{z}.i8', dtype=np.int8).reshape(n, n, n).astype(np.float64) / 100
d = np.abs(eps_py - eps)
print(f'eps: max |python - saved| = {d.max():.2e} (a from the CSV has 5 decimals), sign agreement {float(((eps_py < 0) == (eps < 0)).mean()):.6f}')
m = fs.measured(eps, chi)
for k_csv, k_py in [('broken_frac', 'broken_frac'), ('void_pieces', 'pieces'), ('pieces_condensed', 'pieces_cond'),
                    ('wall_links_condensed', 'walls_cond'), ('domains_condensed', 'domains_cond')]:
    print(f'{k_csv}: csv {row[k_csv]}  python {m[k_py]}')
