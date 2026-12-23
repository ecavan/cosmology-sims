"""Follow-up 17 (PREDICTIONS_17.md): the Christiansen, Hassani & Mota (2401.02410, App. B) local criterion as a domain
predictor, scored like the flood recipe.
    run17.py SETTING SEED RUNS OUT   -> OUT/q_<setting>_l<seed>.csv
Most literal reading (J1-J4): a site qualifies at the scored epoch if every site within a ball of radius L_C has
eps < 0 (periodic erosion of {eps < 0} by the 33-cell ball of radius 2 cells, since L_C / dx = 2 in every setting);
predicted domains = connected components (6-neighbour, periodic) of the qualifying set. Skill exactly as
chance_baseline.job (purity on deep & labelled settled sites, 200 shifts seeded by crc32(setting,seed,z)).
"""
import csv, math, os, sys, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
from common import label_periodic  # noqa: E402
import chance_baseline as cb  # noqa: E402

N = 256
SET = {'S': (0.5, 0.5, 64, '0.1'), 'C': (1, 1, 128, '-0.013'), 'A': (2, 2, 256, '-0.117'), 'L': (4, 4, 512, '-0.2'),
       'P2a': (1, 2, 128, '-0.112'), 'P2b': (2, 1, 256, '-0.054')}
fmt = lambda v: f'{v:g}'


def ball(r):
    return [(i, j, k) for i in range(-r, r + 1) for j in range(-r, r + 1) for k in range(-r, r + 1) if i * i + j * j + k * k <= r * r]


def qualifying(eps, r_cells):
    neg = eps < 0; q = neg.copy()
    for o in ball(r_cells):
        if o != (0, 0, 0):
            q &= np.roll(neg, o, axis=(0, 1, 2))
    return q


def their_map(eps, r_cells=2):
    lab, k = label_periodic(qualifying(eps, r_cells))
    return lab.astype(np.int64), k


def skill(dm, settled, sgn, dom, offs):
    p = cb.purity(dm, settled, sgn, dom); pc, sd = cb.chance(dm, settled, sgn, dom, offs)
    return p, pc, cb.stats(p, pc, sd)[0]


def run(s, l, runs, out):
    lc, rs, box, z = SET[s]; lc, rs = fmt(lc), fmt(rs)
    tag, ft = f'lc{lc}_rs{rs}_box{box}_l{l}', f'n{N}_box{box}_lc{lc}_zs-0.3_l{l}_noise0'
    eps = np.fromfile(f'{runs}/fields/{tag}/eps_{ft}_z{z}.f32', '<f4').reshape(N, N, N).astype(np.float64)
    chi = np.fromfile(f'{runs}/fields/{tag}/chi_{ft}_z{z}.i8', np.int8).reshape(N, N, N).astype(np.float64) / 100
    flood = np.load(f'{runs}/cache/{tag}/dom_{ft}_A_z{float(z)}.npy')
    m, settled = cb.parts(eps, chi)
    mc = math.ceil(8 * float(lc) / (float(box) / N) - 1e-9)
    offs = cb.offsets(N, mc, 200, zlib.crc32(f'{s},{l},{z}'.encode()))
    r_cells = round(float(lc) / (float(box) / N))
    dom, k = their_map(eps, r_cells)
    pf, cf, sf = skill(m['dm'], settled, m['sgn'], flood, offs)
    pt, ct, st = skill(m['dm'], settled, m['sgn'], dom, offs)
    row = dict(setting=s, lseed=l, z=z, r_cells=r_cells, ball_cells=len(ball(r_cells)), flood_purity=pf, flood_chance=cf,
               flood_skill=sf, their_purity=pt, their_chance=ct, their_skill=st, their_domains=k,
               their_broken_frac=float((dom > 0).mean()), their_labelled_deep_share=float(((dom > 0) & m['dm']).sum() / max(m['dm'].sum(), 1)),
               broken_frac=m['broken_frac'], condensed_frac=float(m['cm'].mean()),
               valid=int(m['pieces_cond'] >= 1 and m['domains_cond'] >= 1))
    with open(f'{out}/q_{s}_l{l}.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(row)); w.writeheader(); w.writerow(row)
    print(row, flush=True)


def _check():
    assert len(ball(2)) == 33
    eps = np.ones((12, 12, 12)); eps[2:9, 2:9, 2:9] = -1  # a 7^3 underdense cube
    q = qualifying(eps, 2)
    assert q.sum() == 27 and q[4:7, 4:7, 4:7].all()  # only the 3^3 core has its whole radius-2 ball inside
    eps2 = -np.ones((8, 8, 8)); assert qualifying(eps2, 2).all()  # periodic: all-negative box qualifies everywhere
    dom, k = their_map(eps, 2); assert k == 1


if __name__ == '__main__':
    _check()
    if sys.argv[1] == 'check':
        print('ok'); sys.exit()
    os.makedirs(sys.argv[4], exist_ok=True)
    run(sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4])
