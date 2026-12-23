"""Follow-up 19 X2 (PREDICTIONS_19.md): the other judgement calls of the Christiansen et al. criterion, scored as run17.
    run19x2.py SETTING SEED RUNS OUT  -> OUT/x2_<setting>_l<seed>.csv
X2a: ball of diameter L_C (radius L_C/2 = 1 cell, 7 cells), every cell eps < 0.
X2b: ball of radius L_C (33 cells), ball-mean eps < 0.
X2c: eps Gaussian-smoothed with sigma = L_C (periodic FFT), smoothed eps < 0 pointwise.
Domains: connected components (6-neighbour, periodic) of the qualifying set, as run17 (J4).
"""
import csv, math, os, sys, zlib
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run17 as r17  # noqa: E402

cb, N, label_periodic = r17.cb, r17.N, r17.label_periodic


def ball_mean(eps, r):
    acc = np.zeros_like(eps); b = r17.ball(r)
    for o in b:
        acc += np.roll(eps, o, axis=(0, 1, 2))
    return acc / len(b)


def gauss(eps, sigma_cells):
    k = np.fft.fftfreq(eps.shape[0]) * 2 * np.pi
    k2 = k[:, None, None] ** 2 + k[None, :, None] ** 2 + k[None, None, :] ** 2
    return np.real(np.fft.ifftn(np.fft.fftn(eps) * np.exp(-0.5 * k2 * sigma_cells ** 2)))


def variants(eps, rc):
    return {'x2a': r17.qualifying(eps, max(1, rc // 2)), 'x2b': ball_mean(eps, rc) < 0, 'x2c': gauss(eps, rc) < 0}


def run(s, l, runs, out):
    lc, rs, box, z = r17.SET[s]; lc, rs = r17.fmt(lc), r17.fmt(rs)
    tag, ft = f'lc{lc}_rs{rs}_box{box}_l{l}', f'n{N}_box{box}_lc{lc}_zs-0.3_l{l}_noise0'
    eps = np.fromfile(f'{runs}/fields/{tag}/eps_{ft}_z{z}.f32', '<f4').reshape(N, N, N).astype(np.float64)
    chi = np.fromfile(f'{runs}/fields/{tag}/chi_{ft}_z{z}.i8', np.int8).reshape(N, N, N).astype(np.float64) / 100
    flood = np.load(f'{runs}/cache/{tag}/dom_{ft}_A_z{float(z)}.npy')
    m, settled = cb.parts(eps, chi)
    mc = math.ceil(8 * float(lc) / (float(box) / N) - 1e-9)
    offs = cb.offsets(N, mc, 200, zlib.crc32(f'{s},{l},{z}'.encode()))
    rc = round(float(lc) / (float(box) / N))
    row = dict(setting=s, lseed=l, z=z, r_cells=rc)
    row['flood_skill'] = r17.skill(m['dm'], settled, m['sgn'], flood, offs)[2]
    for k, q in variants(eps, rc).items():
        lab, n = label_periodic(q)
        p, c, sk = r17.skill(m['dm'], settled, m['sgn'], lab.astype(np.int64), offs)
        row.update({f'{k}_skill': sk, f'{k}_purity': p, f'{k}_chance': c, f'{k}_domains': n, f'{k}_frac': float(q.mean())})
    row['valid'] = int(m['pieces_cond'] >= 1 and m['domains_cond'] >= 1)
    with open(f'{out}/x2_{s}_l{l}.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(row)); w.writeheader(); w.writerow(row)
    print(row, flush=True)


def _check():
    eps = np.ones((12, 12, 12)); eps[2:9, 2:9, 2:9] = -1
    v = variants(eps, 2)
    assert v['x2a'].sum() == 5 ** 3  # radius-1 ball inside the 7^3 cube: 3..7
    assert v['x2b'][5, 5, 5] and not v['x2b'][0, 0, 0]
    g = gauss(np.full((8, 8, 8), -0.3), 2.0); assert np.allclose(g, -0.3)  # smoothing keeps a constant


if __name__ == '__main__':
    _check()
    if sys.argv[1] == 'check':
        print('ok'); sys.exit()
    os.makedirs(sys.argv[4], exist_ok=True)
    run(sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4])
