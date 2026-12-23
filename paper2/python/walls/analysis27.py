# Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: 8bd5a38c326f6a5d784b2101c92ec343d9cd0abb7e183c45576f0552c1cb9f27
"""FU27 analysis (PREDICTIONS_27.md; exploratory, no readings): (a)-(d) for one setting and landscape from the kept files.
    analysis27.py SETTING SEED OUT     -> OUT/a27_<s>_l<seed>.json
Reads ~/runs_p2/pm27/kept/<s>/l<l>/{sign_n<k>.i8, settled_n<k>.bits} for k = 0..31 and the X3 flood map (md5 checked).
"""
import hashlib, json, math, os, sys, zlib
import numpy as np

H = os.path.expanduser('~'); N = 256; K = 32; MIN_SETTLED = 28; NPAIRS = 200_000; DS = (1, 2, 4, 8, 16)
LINE = {'S': (0.5, 0.5, 64, '0.1'), 'C': (1, 1, 128, '-0.013'), 'A': (2, 2, 256, '-0.117'), 'L': (4, 4, 512, '-0.2')}
MD5 = {('S', 31): 'e88cb21d59029d522897ce1137f18702', ('S', 32): 'c2b9b3dde824c7549a71440108ec7d85', ('S', 33): '260d51e190c2009ce19c0d91c58a2735',
       ('C', 31): '8ac73cff35f696e1e5e8d5b35d2ccd22', ('C', 32): 'e4cad8d87502251f1370318ac1db6af3', ('C', 33): 'fbaa7abf0d31967f79dda63354616788',
       ('A', 31): '9e2ff7fb02445164c32dcf97d5e6da27', ('A', 32): '68d3825b5ea4f392e32579a8400a82b9', ('A', 33): '670123ee19900f3ff097d94588b8c270',
       ('L', 31): '498b53e2e8207c9ee70e00282df8df36', ('L', 32): 'c1a4d91f8a769325bbfc4863d8f44443', ('L', 33): '2b6f4bf10dccd53da17c90249e8f8896'}
fmt = lambda v: f'{v:g}'


def ms(x):
    x = np.asarray(x, float); x = x[np.isfinite(x)]
    return dict(mean=float(x.mean()) if x.size else float('nan'),
                se=float(x.std(ddof=1) / math.sqrt(x.size)) if x.size > 1 else float('nan'), n=int(x.size))


def part_a(sign, settled):
    """sign, settled: (K, n^3). p = settled & chi > 0 runs / settled runs, over sites settled in >= MIN_SETTLED runs"""
    cnt = settled.sum(0); elig = cnt >= MIN_SETTLED
    pos = (settled & (sign > 0)).sum(0)
    p = pos[elig] / cnt[elig]
    hist = np.histogram(p, bins=20, range=(0.0, 1.0))[0]
    fixed = float(((p < 0.1) | (p > 0.9)).mean()) if p.size else float('nan')
    return elig, dict(eligible_sites=int(elig.sum()), hist_p_20bins=hist.tolist(), share_fixed=fixed)


def pairs(elig, n, sep, rng):
    E = np.flatnonzero(elig)
    i = E[rng.integers(0, E.size, NPAIRS)]
    ax = rng.integers(0, 3, NPAIRS); dr = rng.integers(0, 2, NPAIRS) * 2 - 1
    z, y, x = np.unravel_index(i, (n, n, n))
    c = [z, y, x]
    c = [(c[a] + np.where(ax == a, dr * sep, 0)) % n for a in range(3)]
    j = np.ravel_multi_index(c, (n, n, n))
    keep = elig[j]
    return i[keep], j[keep]


def pair_stats(sign, settled, i, j):
    si = np.where(sign[:, i] > 0, 1.0, -1.0); sj = np.where(sign[:, j] > 0, 1.0, -1.0)
    both = settled[:, i] & settled[:, j]; nb = both.sum(0)
    agree = np.where(nb > 0, (both & (si == sj)).sum(0) / np.maximum(nb, 1), np.nan)
    w = both.astype(float)
    mi = (w * si).sum(0) / np.maximum(nb, 1); mj = (w * sj).sum(0) / np.maximum(nb, 1)
    cov = (w * (si - mi) * (sj - mj)).sum(0); vi = (w * (si - mi) ** 2).sum(0); vj = (w * (sj - mj) ** 2).sum(0)
    ok = (nb > 1) & (vi > 1e-12) & (vj > 1e-12)
    corr = np.where(ok, cov / np.sqrt(np.where(ok, vi * vj, 1.0)), np.nan)
    return agree, corr


def part_c(sign, settled):
    f = np.array([(sign[r][settled[r]] > 0).mean() if settled[r].any() else np.nan for r in range(sign.shape[0])])
    dom = np.maximum(f, 1 - f); maj = np.where(f > 0.5, 1, np.where(f < 0.5, -1, 0))
    vals, cnts = np.unique(maj, return_counts=True); modal = int(vals[np.argmax(cnts)])
    return dict(dominant_share=ms(dom), frac_pos_per_run=f.tolist(), majority_plus=int((maj == 1).sum()),
                majority_minus=int((maj == -1).sum()), majority_tied=int((maj == 0).sum()), modal_majority=modal,
                flips_vs_modal=int((maj != modal).sum()))


def analyse(sign, settled, flood, n, sepsites, rngseed):
    elig, a = part_a(sign, settled)
    out = dict(a=a, c=part_c(sign, settled), b={}, d={})
    for d, sep in sepsites.items():
        rng = np.random.default_rng(rngseed(d))
        i, j = pairs(elig, n, sep, rng)
        ag, co = pair_stats(sign, settled, i, j)
        out['b'][d] = dict(pairs=int(i.size), agreement=ms(ag), fluct_corr=ms(co), corr_undefined=int(np.isnan(co).sum()))
        fi, fj = flood[i], flood[j]; lab = (fi > 0) & (fj > 0); same = lab & (fi == fj); diff = lab & (fi != fj)
        out['d'][d] = dict(same=dict(pairs=int(same.sum()), agreement=ms(ag[same]), fluct_corr=ms(co[same])),
                           diff=dict(pairs=int(diff.sum()), agreement=ms(ag[diff]), fluct_corr=ms(co[diff])),
                           unlabelled=int((~lab).sum()))
    return out


def load(s, l):
    Kd = f'{H}/pm27/kept/{s}/l{l}'; n3 = N ** 3
    sign = np.stack([np.fromfile(f'{Kd}/sign_n{k}.i8', np.int8) for k in range(K)])
    settled = np.stack([np.unpackbits(np.fromfile(f'{Kd}/settled_n{k}.bits', np.uint8))[:n3].astype(bool) for k in range(K)])
    lc, rs, box, z = LINE[s]
    f = f'{H}/pm256s/x3/{s}/runs/cache/lc{fmt(lc)}_rs{fmt(rs)}_box{box}_l{l}/dom_n256_box{box}_lc{fmt(lc)}_zs-0.3_l{l}_noise0_A_z{float(z)}.npy'
    assert hashlib.md5(open(f, 'rb').read()).hexdigest() == MD5[(s, l)], f'flood map md5 mismatch {f}'
    return sign, settled, np.load(f).ravel()


if __name__ == '__main__':
    s, l, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; os.makedirs(out, exist_ok=True)
    lc, rs, box, z = LINE[s]; dx = box / N
    sign, settled, flood = load(s, l)
    res = analyse(sign, settled, flood, N, {d: int(round(d * lc / dx)) for d in DS},
                  lambda d: zlib.crc32(f'FU27,{s},{l},{d}'.encode()))
    res.update(setting=s, lseed=l, z=z, runs=K)
    json.dump(res, open(f'{out}/a27_{s}_l{l}.json', 'w'), indent=1)
