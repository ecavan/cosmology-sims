# Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: 44f85adbcd462786050949971ace4aa394c8339246663b05481151f9ef0c608e
"""Follow-up 6 step 1: chance baseline for purity (PREDICTIONS_6.md).

For one landscape and epoch: purity of the saved predicted basin map (flood cache dom_*.npy) against the saved field,
exactly as flood_symm.compare(); then the same purity with the predicted map shifted by a random periodic offset
(np.roll on all three axes, each component at least 8 L_C from zero, i.e. in [m, n - m] cells with m = ceil(8 L_C / dx)),
against the unshifted measured field, NSHIFT times.
  purity_chance = mean over shifts, sd = their standard deviation (ddof 1),
  skill = (purity - purity_chance) / (1 - purity_chance),  z = (purity - purity_chance) / sd.
Also: broken fraction (eps < 0) and dominant-sign share = max(f, 1 - f), f = fraction of the condensed region with chi >= 0.
Shifts are seeded from (setting, lseed, z), so a rerun gives the same numbers.

  chance_baseline.py --selftest
  chance_baseline.py RUNS RESULTS OUT_CSV SETTING LC RS BOX SEEDS ZS [NSHIFT] [WORKERS]
      e.g. ~/runs_p2/pm256d/runs results/pm_recipe/r256d out.csv A 2 2 256 4,5,6,7,8,9,10 -0.1,-0.2 200 28
"""
import csv, math, os, sys, zlib
from multiprocessing import Pool
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
from common import label_periodic  # noqa: E402
import flood_symm as fs  # noqa: E402

N = int(os.environ.get('KZ_N', '256'))  # lattice size (FU24 item 3: 512); default 256 as before
ZS = os.environ.get('KZ_ZSTAR', '-0.3')  # z_star of the run (file tags); default as follow-ups 6-8


def parts(eps, chi, frac=0.5, deep=0.1):
    """measured region and settled sites, as flood_symm.compare()"""
    m = fs.measured(eps, chi, deep)
    settled = m['cm'] & (np.abs(chi) > frac * np.sqrt(np.maximum(-eps, 0)))
    return m, settled


def purity(dm, settled, sgn, dom):
    """flood_symm.compare() purity, line for line"""
    inm = dm & (dom > 0)
    nd = int(dom.max()) + 1
    w = settled & inm
    pos = np.bincount(dom[w], weights=sgn[w].astype(float), minlength=nd); tot = np.bincount(dom[w], minlength=nd)
    return float(np.maximum(pos, tot - pos)[1:].sum() / max(tot[1:].sum(), 1))


def offsets(n, mcells, k, seed):
    rng = np.random.default_rng(seed)
    return [tuple(int(x) for x in rng.integers(mcells, n - mcells + 1, 3)) for _ in range(k)]


def chance(dm, settled, sgn, dom, offs):
    p = np.array([purity(dm, settled, sgn, np.roll(dom, o, axis=(0, 1, 2))) for o in offs])
    return p.mean(), p.std(ddof=1)


def stats(p, pc, sd):
    return (p - pc) / (1 - pc), (p - pc) / sd if sd > 0 else float('nan')


def job(a):
    R, S, setting, lc, rs, box, l, z, nshift = a
    n = N; tag = f'lc{lc}_rs{rs}_box{box}_l{l}'; ft = f'n{n}_box{box}_lc{lc}_zs{ZS}_l{l}_noise0'
    eps = np.fromfile(f'{R}/fields/{tag}/eps_{ft}_z{z}.f32', '<f4').reshape(n, n, n).astype(np.float64)
    chi = np.fromfile(f'{R}/fields/{tag}/chi_{ft}_z{z}.i8', np.int8).reshape(n, n, n).astype(np.float64) / 100
    dom = np.load(f'{R}/cache/{tag}/dom_{ft}_A_z{float(z)}.npy')
    m, settled = parts(eps, chi)
    p = purity(m['dm'], settled, m['sgn'], dom)
    pcsv = float('nan')
    for row in csv.DictReader(open(f'{S}/flood_{tag}.csv')):
        if float(row['z']) == float(z):
            pcsv = float(row['purity'])
    mc = math.ceil(8 * float(lc) / (float(box) / n) - 1e-9)
    offs = offsets(n, mc, nshift, zlib.crc32(f'{setting},{l},{z}'.encode()))
    pc, sd = chance(m['dm'], settled, m['sgn'], dom, offs)
    sk, zz = stats(p, pc, sd)
    f = float(m['sgn'][m['cm']].mean()) if m['cm'].any() else float('nan')
    return dict(setting=setting, lseed=l, z=z, lc=lc, rs=rs, box=box, purity=p, purity_flood_csv=pcsv,
                purity_chance=pc, sd_chance=sd, skill=sk, z_score=zz, broken_frac=m['broken_frac'],
                dominant_sign_share=max(f, 1 - f), condensed_frac=float(m['cm'].mean()), nshift=nshift,
                min_shift_cells=mc)


def selftest():
    """perfect prediction -> skill 1 (1e-12); independent random prediction -> skill 0 within 2 SE"""
    from scipy.ndimage import gaussian_filter
    n, mc = 64, 8
    def sign_field(seed):
        return gaussian_filter(np.random.default_rng(seed).standard_normal((n, n, n)), 3, mode='wrap') >= 0
    def labels(sg):  # sign components, 1-based, both signs
        a, ka = label_periodic(sg); b, kb = label_periodic(~sg)
        return np.where(sg, a, np.where(b > 0, b + ka, 0)).astype(np.int64)
    eps = -np.ones((n, n, n))
    out = []
    for r in range(20):
        sg = sign_field(1000 + r); chi = np.where(sg, 1.0, -1.0)
        m, settled = parts(eps, chi)
        assert m['cm'].all() and settled.all()
        offs = offsets(n, mc, 200, r)
        if r == 0:
            dom = labels(sg); p = purity(m['dm'], settled, m['sgn'], dom); pc, sd = chance(m['dm'], settled, m['sgn'], dom, offs)
            sk = stats(p, pc, sd)[0]
            print(f'perfect: purity {p!r}, chance {pc:.4f} +- {sd:.4f}, skill {sk!r}')
            assert abs(sk - 1) < 1e-12
        dom = labels(sign_field(5000 + r)); p = purity(m['dm'], settled, m['sgn'], dom)
        pc, sd = chance(m['dm'], settled, m['sgn'], dom, offs); out.append(stats(p, pc, sd)[0])
    out = np.array(out); mu, se = out.mean(), out.std(ddof=1) / np.sqrt(out.size)
    print(f'independent: skill {mu:+.4f} +- {se:.4f} (n = {out.size}), |mean| / SE = {abs(mu) / se:.2f}')
    assert abs(mu) < 2 * se
    print('selftest OK')


if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']:
        selftest(); sys.exit()
    R, S, out, setting, lc, rs, box, seeds, zs = sys.argv[1:10]
    nshift = int(sys.argv[10]) if len(sys.argv) > 10 else 200; workers = int(sys.argv[11]) if len(sys.argv) > 11 else 1
    jobs = [(os.path.expanduser(R), S, setting, lc, rs, box, int(l), z, nshift) for l in seeds.split(',') for z in zs.split(',')]
    with Pool(workers) as p:
        rows = p.map(job, jobs, chunksize=1)
    with open(out, 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
    for r in rows:
        print(', '.join(f'{k}={v:.4g}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items()), flush=True)
