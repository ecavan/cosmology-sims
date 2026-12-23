"""Follow-up 13 (PREDICTIONS_13.md).
    run13.py G1 SETTING SEED AMP OUT    G_1 from a_c to a_1 (first epoch with a condensed site), as run12 part A1 -> OUT/g3_*
    run13.py TEST SETTING SEED OUT      second clock test at follow-up 11's a_m (S, P2a) -> OUT/clkt_*
    run13.py CLK SETTING SEED AMP OUT   per-site fraction p_f at every saved epoch of the E2-type runs -> OUT/clk_*
"""
import csv, glob, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
import flood_symm as fs  # noqa: E402
import run11 as r11  # noqa: E402
import run12 as r12  # noqa: E402

H, N, RES = r12.H, 256, r12.RES
FS = (0.25, 0.5, 0.75)


def scan_dir(s, amp):
    return f'{RES}/r256l/E2_{s}_a1e-4' if amp == '1e-4' else f'{RES}/r256m/{s}_a{amp}'


def runs_dir(s, amp):
    return f'{H}/pm256l/E2_{s}_a1e-4/runs' if amp == '1e-4' else f'{H}/pm256m/{s}_a{amp}/runs'


def part_g1(s, l, amp, out):
    t0 = time.time()
    k = next(csv.DictReader(open(f'{RES}/r256k/k_{s}_l{l}.csv')))
    sc = sorted((r for r in csv.DictReader(open(f'{scan_dir(s, amp)}/c_scan.csv')) if int(r['lseed']) == l), key=lambda r: float(r['a']))
    first = next((r for r in sc if float(r['cond_frac']) > 0), None)
    row = dict(setting=s, lseed=l, amp=amp, a_c=k.get('a_c'), a_1=first['a'] if first else '', first_scan_a=sc[0]['a'],
               last_scan_a=sc[-1]['a'], n_epochs=len(sc))
    if k.get('onset_status') != 'ok':
        row.update(G1=float('nan'), status='no onset'); r12.write(out, 'g3', f'{s}_a{amp}', l, row); return
    if first is None:
        row.update(G1=float('nan'), status='right-censored'); r12.write(out, 'g3', f'{s}_a{amp}', l, row); return
    if first is sc[0]:
        row.update(G1=float('nan'), status='left-censored'); r12.write(out, 'g3', f'{s}_a{amp}', l, row); return
    a_c, a_1 = float(k['a_c']), float(first['a'])
    if a_1 <= a_c:
        row.update(G1=0.0, status='before onset'); r12.write(out, 'g3', f'{s}_a{amp}', l, row); return
    st = r11.setup(s, l); dd, Vof = st[7], st[8]; dx2 = (st[1] / 2) ** 2
    G, ns, pts, L, _ = r12.growth(Vof, dd, a_c, a_1, 0.0, dx2)
    row.update(G1=G, status='ok', solves=ns, lambda0_a1=L[a_1] / dx2, t_s=round(time.time() - t0))
    r12.write(out, 'g3', f'{s}_a{amp}', l, row)


def per_site(eps, chi):
    neg = eps < 0; r = np.sqrt(np.where(neg, -eps, 0.0)); ac = np.abs(chi)
    return {f: float((neg & (ac > f * r)).mean()) for f in FS}


def load(runs, lc, rs, box, zs, l, z):
    tag, ft = f'lc{lc}_rs{rs}_box{box}_l{l}', f'n256_box{box}_lc{lc}_zs{zs}_l{l}_noise0'
    chi = np.fromfile(f'{runs}/fields/{tag}/chi_{ft}_z{z}.i8', np.int8).reshape(N, N, N).astype(np.float64) / 100
    eps = np.fromfile(f'{runs}/fields/{tag}/eps_{ft}_z{z}.f32', '<f4').reshape(N, N, N).astype(np.float64)
    return eps, chi


def part_test(s, l, out):
    k = next(csv.DictReader(open(f'{RES}/r256k/k_{s}_l{l}.csv')))
    row = dict(setting=s, lseed=l, a_m=k.get('a_m'))
    if not k.get('a_m'):
        row.update(status='no a_m'); r12.write(out, 'clkt', s, l, row); return
    runs, lc, rs, box, zs, tag, zl, dd, Vof = r11.setup(s, l)
    z = min(zl, key=lambda z: abs(1 / (1 + z) - float(k['a_m'])))
    eps, chi = load(runs, r11.fmt(lc), r11.fmt(rs), box, zs, l, r11.zstr(z))
    p = per_site(eps, chi)
    row.update(z=z, a=1 / (1 + z), measured=float(fs.measured(eps, chi)['cm'].mean()), status='ok', **{f'p{f}': p[f] for f in FS})
    r12.write(out, 'clkt', s, l, row)


def part_clk(s, l, amp, out):
    _, lc, rs, box, zs = r11.SET[s]
    runs = runs_dir(s, amp); lc, rs = r11.fmt(lc), r11.fmt(rs)
    sc = sorted((r for r in csv.DictReader(open(f'{scan_dir(s, amp)}/c_scan.csv')) if int(r['lseed']) == l), key=lambda r: float(r['a']))
    rows = []
    for r in sc:
        eps, chi = load(runs, lc, rs, box, zs, l, r11.zstr(float(r['z'])))
        p = per_site(eps, chi)
        rows.append(dict(setting=s, lseed=l, amp=amp, a=float(r['a']), z=r['z'], cond_frac=float(r['cond_frac']), **{f'p{f}': p[f] for f in FS}))
    with open(f'{out}/clk_{s}_a{amp}_l{l}.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)


def _check():
    eps = np.array([-1.0, -1.0, -0.25, 0.5]); chi = np.array([0.3, 0.6, 0.3, 0.9])
    p = per_site(eps, chi)
    assert p == {0.25: 0.75, 0.5: 0.5, 0.75: 0.0}, p


if __name__ == '__main__':
    _check()
    cmd = sys.argv[1]
    if cmd == 'TEST':
        part_test(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    else:
        os.makedirs(sys.argv[5], exist_ok=True)
        {'G1': part_g1, 'CLK': part_clk}[cmd](sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5])
