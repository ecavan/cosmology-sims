# Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: cf0b6d46356c5dd335e985ac96f79e96d610a4d96cfd90e426da7ccf3455f5ef
"""Follow-up 26 Part R (PREDICTIONS_26.md): the full-coverage mode map only, by part B's own map lines; nothing scored.
    modemap26.py RUNS SETTING SEED Z OUTFILE     -> OUTFILE (.npy, int32), the map run12.part_b calls "grown"
    modemap26.py --gate                          X3 A seed 31 must equal FU24 item 1b's ~/runs_p2/pm24mode/A/mode_A_l31_z-0.117.npy
SETTING: S, C, A or L (the X3 lines). No skill, purity, chance or ARI is computed, and no chance CSV is read.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
import flood_symm as fs  # noqa: E402
import chance_baseline as cb  # noqa: E402
import run11 as r11  # noqa: E402
import run12 as r12  # noqa: E402

N = 256
LINES = {'S': (0.5, 0.5, 64), 'C': (1, 1, 128), 'A': (2, 2, 256), 'L': (4, 4, 512)}


def mode_map(runs, s, l, z):
    lc, rs, box = LINES[s]
    r11.SET[s] = (runs, lc, rs, box, '-0.3'); st = r11.setup(s, l); tag = st[5]
    a = round(1 / (1 + float(z)), 6); V = st[-1](a)
    nd, thr, vecs = r11.local_counts(V, a, cap=4000, f=r11.lattice_f(box, lc))
    mode = np.zeros(V.size, np.int32); best = np.zeros(V.size)
    for i, (_, idx, u) in enumerate(vecs, 1):
        au = np.abs(u); win = au > best[idx]; mode[idx[win]] = i; best[idx[win]] = au[win]
    mode = mode.reshape(V.shape)
    ft = f'n256_box{box}_lc{r11.fmt(lc)}_zs-0.3_l{l}_noise0'
    eps = np.fromfile(f'{runs}/fields/{tag}/eps_{ft}_z{z}.f32', '<f4').reshape(N, N, N).astype(np.float64)
    chi = np.fromfile(f'{runs}/fields/{tag}/chi_{ft}_z{z}.i8', np.int8).reshape(N, N, N).astype(np.float64) / 100
    m, _ = cb.parts(eps, chi); cm = m['cm']
    grown = mode.copy()
    for t in r12.THR:
        fs.spread(grown, cm & (eps < t))
    return grown


if __name__ == '__main__':
    if sys.argv[1] == '--gate':
        H = os.path.expanduser('~')
        got = mode_map(f'{H}/pm256s/x3/A/runs', 'A', 31, '-0.117')
        ref = np.load(f'{H}/pm24mode/A/mode_A_l31_z-0.117.npy')
        ok = got.dtype == ref.dtype and np.array_equal(got, ref)
        print('modemap26 gate', 'PASS' if ok else 'FAIL', got.dtype, ref.dtype, int((got != ref).sum()))
        sys.exit(0 if ok else 1)
    runs, s, l, z, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    np.save(out, mode_map(runs, s, l, z))
