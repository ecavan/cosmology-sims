"""Follow-up 24 item 2 (PREDICTIONS_24.md; item 1 is empty by Eli's ruling): flood against two simple baselines.

    score24.py SETTING SEED OUT     -> OUT/s24_<setting>_l<seed>.csv (one row per landscape)
    score24.py 1b SET SEED OUT MODEFILE   item 1b step 3: flood and the saved full-coverage mode map (part B with
                                    KZ_SAVE_MODE) on the same scored sites -> OUT/s24b_<set>_l<seed>.csv
    score24.py --regress            gate: flood's purity skill for A3s seed 71 equals the committed part B
                                    (r256z/b_A3s_l71.csv full_flood_skill) and chance CSV (r256z/chance_A3s.csv skill)
                                    values exactly

Everything is computed at the setting's scored z from the saved fields (eps, chi) and the flood map (flood_symm cache),
as run12.part_b reads them. No mode map is built or used, and nothing is simulated or regenerated.

Definitions (PREDICTIONS_24):
  measured domains: connected (face, periodic) same-sign regions of settled sites, >= 8 sites (chance_baseline.parts
      gives dm, settled, sgn);
  scored sites of the pair (flood, baseline): dm & settled & (measured domain) & (flood > 0) & (baseline > 0);
  ARI: adjusted Rand index between predicted labels and measured domains on those sites; chance = mean ARI over the same
      200 offsets (np.roll of the predicted map, as chance_baseline/part B; rolled-in label 0 is its own cluster);
      ARI skill = (ARI - chance) / (1 - chance);
  purity skill: part B's full-coverage skill, run12.skill_on(dm, settled, sgn, map, offs);
  B1: label_periodic(eps < -0.1); B2: steepest-descent basins of eps (6 neighbours, periodic, ties to the lower flat
      index), one basin per local minimum, no merging, kept on broken sites (eps < 0).
"""
import csv, math, os, sys, time, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
import run12 as r12  # noqa: E402
import chance_baseline as cb  # noqa: E402
import flood_symm as fs  # noqa: E402
from common import label_periodic  # noqa: E402

H = os.path.expanduser('~'); N = 256
# setting: (runs root, L_C, R_s, box, scored z, chance CSV relative to results/pm_recipe)
SETS = {
    'S': (f'{H}/pm256s/x3/S/runs', 0.5, 0.5, 64, '0.1', 'r256s/x3/chance_S.csv'),
    'C': (f'{H}/pm256s/x3/C/runs', 1, 1, 128, '-0.013', 'r256s/x3/chance_C.csv'),
    'A': (f'{H}/pm256s/x3/A/runs', 2, 2, 256, '-0.117', 'r256s/x3/chance_A.csv'),
    'L': (f'{H}/pm256s/x3/L/runs', 4, 4, 512, '-0.2', 'r256s/x3/chance_L.csv'),
    'A_51': (f'{H}/pm256y/A/runs', 2, 2, 256, '-0.117', 'r256y/chance_A.csv'),
    'L_51': (f'{H}/pm256y/L/runs', 4, 4, 512, '-0.2', 'r256y/chance_L.csv'),
    'A3s': (f'{H}/pm256z/A3s/runs', 3, 3, 384, '-0.17', 'r256z/chance_A3s.csv'),
}


def ari(x, y):
    """adjusted Rand index of two integer labelings of the same sites (Hubert & Arabie 1985)"""
    x = np.asarray(x, np.int64); y = np.asarray(y, np.int64); n = x.size
    if n < 2:
        return float('nan')
    _, xi = np.unique(x, return_inverse=True); _, yi = np.unique(y, return_inverse=True)
    ny = int(yi.max()) + 1
    nij = np.unique(xi * ny + yi, return_counts=True)[1].astype(np.float64)
    c2 = lambda v: v * (v - 1) / 2
    sij = c2(nij).sum(); sa = c2(np.bincount(xi).astype(np.float64)).sum(); sb = c2(np.bincount(yi).astype(np.float64)).sum()
    exp = sa * sb / c2(float(n)); mx = 0.5 * (sa + sb)
    return float((sij - exp) / (mx - exp)) if mx != exp else float('nan')


def measured_domains(settled, sgn, minsize=8):
    out = np.zeros(settled.shape, np.int32); nxt = 0
    for s in (True, False):
        lab, k = label_periodic(settled & ((sgn > 0) == s))
        if k == 0:
            continue
        sz = np.bincount(lab.ravel()); keep = np.flatnonzero(sz >= minsize); keep = keep[keep > 0]
        remap = np.zeros(k + 1, np.int32); remap[keep] = np.arange(nxt + 1, nxt + 1 + keep.size); nxt += keep.size
        out = np.where(lab > 0, remap[lab], out)
    return out


def b1(eps):
    return label_periodic(eps < -0.1)[0].astype(np.int32)


def b2(eps):
    """steepest-descent basins (6 neighbours, periodic; ties to the lower flat index), kept on eps < 0"""
    n = eps.shape[0]; e = eps.ravel(); idx = np.arange(e.size, dtype=np.int64).reshape(eps.shape)
    best = idx.ravel().copy(); bv = e.copy()
    for ax in range(3):
        for sh in (1, -1):
            j = np.roll(idx, sh, axis=ax).ravel(); v = e[j]
            better = (v < bv) | ((v == bv) & (j < best))
            best = np.where(better, j, best); bv = np.where(better, v, bv)
    p = best
    while True:                      # pointer doubling to the local minimum
        q = p[p]
        if np.array_equal(q, p):
            break
        p = q
    _, lab = np.unique(p, return_inverse=True)
    lab = (lab + 1).astype(np.int32).reshape(eps.shape)
    return np.where(eps < 0, lab, 0)


def ari_skill(pred, meas, site, offs):
    a0 = ari(pred[site], meas[site])
    ch = np.array([ari(np.roll(pred, o, axis=(0, 1, 2))[site], meas[site]) for o in offs])
    c = float(ch.mean())
    return a0, c, (a0 - c) / (1 - c) if c < 1 else float('nan'), int(site.sum())


def maps(s, l):
    runs, lc, rs, box, z, chf = SETS[s]
    fmt = lambda v: f'{v:g}'
    tag = f'lc{fmt(lc)}_rs{fmt(rs)}_box{box}_l{l}'; ft = f'n256_box{box}_lc{fmt(lc)}_zs-0.3_l{l}_noise0'
    eps = np.fromfile(f'{runs}/fields/{tag}/eps_{ft}_z{z}.f32', '<f4').reshape(N, N, N).astype(np.float64)
    chi = np.fromfile(f'{runs}/fields/{tag}/chi_{ft}_z{z}.i8', np.int8).reshape(N, N, N).astype(np.float64) / 100
    flood = np.load(f'{runs}/cache/{tag}/dom_{ft}_A_z{float(z)}.npy')
    m, settled = cb.parts(eps, chi)
    crow = next(r for r in csv.DictReader(open(f'{r12.RES}/{chf}')) if int(r['lseed']) == l and float(r['z']) == float(z))
    mc = math.ceil(8 * float(lc) / (float(box) / N) - 1e-9)
    offs = cb.offsets(N, mc, 200, zlib.crc32(f"{crow['setting']},{l},{crow['z']}".encode()))
    return dict(eps=eps, dm=m['dm'], settled=settled, sgn=m['sgn'], flood=flood, offs=offs, z=z, crow=crow)


def score(s, l):
    t0 = time.time(); M = maps(s, l); dm, settled, sgn, offs = M['dm'], M['settled'], M['sgn'], M['offs']
    meas = measured_domains(settled, sgn); base = dm & settled & (meas > 0)
    P = {'flood': M['flood'], 'B1': b1(M['eps']), 'B2': b2(M['eps'])}
    row = dict(setting=s, lseed=l, z=M['z'], meas_domains_box=int(meas.max()), csv_flood_skill=float(M['crow']['skill']))
    for k, mp in P.items():
        row[f'{k}_purity_skill'] = float(r12.skill_on(dm, settled, sgn, mp, offs)[2])
    for pa, pb in (('flood', 'B1'), ('flood', 'B2')):
        site = base & (P[pa] > 0) & (P[pb] > 0); tag = f'{pa}_{pb}'
        row[f'{tag}_sites'] = int(site.sum()); row[f'{tag}_meas_domains'] = int(np.unique(meas[site]).size)
        for k in (pa, pb):
            a0, c, sk, _ = ari_skill(P[k], meas, site, offs)
            row.update({f'{tag}_{k}_pred_domains': int(np.unique(P[k][site]).size), f'{tag}_{k}_ari': a0,
                        f'{tag}_{k}_ari_chance': c, f'{tag}_{k}_ari_skill': sk})
    row['t_s'] = round(time.time() - t0)
    return row, M


def score1b(s, l, modefile):
    """FU24 item 1b step 3: the pair (flood, mode) with the same machinery as item 2's pairs"""
    t0 = time.time(); M = maps(s, l); dm, settled, sgn, offs = M['dm'], M['settled'], M['sgn'], M['offs']
    mode = np.load(modefile)
    meas = measured_domains(settled, sgn); site = dm & settled & (meas > 0) & (M['flood'] > 0) & (mode > 0)
    row = dict(setting=s, lseed=l, z=M['z'], meas_domains_box=int(meas.max()), sites=int(site.sum()),
               meas_domains=int(np.unique(meas[site]).size))
    for k, mp in (('flood', M['flood']), ('mode', mode)):
        a0, c, sk, _ = ari_skill(mp, meas, site, offs)
        row.update({f'{k}_pred_labels': int(np.unique(mp[site]).size), f'{k}_ari': a0, f'{k}_ari_chance': c,
                    f'{k}_ari_skill': sk, f'{k}_purity_skill': float(r12.skill_on(dm, settled, sgn, mp, offs)[2])})
    row['t_s'] = round(time.time() - t0)
    return row


def write(out, row, pre='s24'):
    os.makedirs(out, exist_ok=True)
    with open(f"{out}/{pre}_{row['setting']}_l{row['lseed']}.csv", 'w', newline='') as fh:
        w = csv.DictWriter(fh, list(row)); w.writeheader(); w.writerow(row)
    print(row, flush=True)


if __name__ == '__main__':
    if sys.argv[1] == '--regress':
        M = maps('A3s', 71)
        got = float(r12.skill_on(M['dm'], M['settled'], M['sgn'], M['flood'], M['offs'])[2])
        b = float(next(csv.DictReader(open(f'{r12.RES}/r256z/b_A3s_l71.csv')))['full_flood_skill'])
        c = float(M['crow']['skill'])
        ok = got == b == c
        print(f'flood purity skill A3s l71: rebuilt {got!r}, part B {b!r}, chance CSV {c!r}', 'PASS' if ok else 'FAIL')
        sys.exit(0 if ok else 1)
    if sys.argv[1] == '1b':
        write(sys.argv[4], score1b(sys.argv[2], int(sys.argv[3]), sys.argv[5]), pre='s24b'); sys.exit(0)
    row, _ = score(sys.argv[1], int(sys.argv[2])); write(sys.argv[3], row)
