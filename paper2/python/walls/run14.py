# Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: 035e46daa4b6288625061e11a75c60dc3bd1d44e4e4a89b9bea439fe10a201ab
"""Follow-up 14 (PREDICTIONS_14.md).
    run14.py G1 SETTING SEED AMP OUT   G_1 from a_c to a_1 on the fine runs (P1a, P3a) or P3b amp 1e-8 -> OUT/g4_*
    run14.py CLK SETTING SEED AMP OUT  per-site p (eps < -0.1, |chi| > 0.5 sqrt(-eps)) at every saved epoch -> OUT/clk4_*
G_1 is run13.part_g1's computation (run12.growth) on the restored follow-up 10 density (~/runs_p2/pm256n/fu10).
"""
import csv, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'flood'))
import run11 as r11  # noqa: E402
import run12 as r12  # noqa: E402
import run13 as r13  # noqa: E402

H, RES = r12.H, r12.RES


def restored(s):
    _, lc, rs, box, zs = r11.SET[s]
    r11.SET[s] = (f'{H}/pm256n/fu10/{s}/runs', lc, rs, box, zs)


def scan(s, l, amp):
    p = f'{RES}/r256n/{s}_a{amp}/c_scan.csv' if s == 'P3b' else f'{RES}/r256n/{s}_a{amp}/c_l{l}_scan.csv'
    return sorted((r for r in csv.DictReader(open(p)) if int(r['lseed']) == l), key=lambda r: float(r['a']))


def part_g1(s, l, amp, out):
    t0 = time.time(); restored(s)
    k = next(csv.DictReader(open(f'{RES}/r256k/k_{s}_l{l}.csv')))
    sc = scan(s, l, amp)
    first = next((r for r in sc if float(r['cond_frac']) > 0), None)
    row = dict(setting=s, lseed=l, amp=amp, a_c=k.get('a_c'), a_1=first['a'] if first else '', first_scan_a=sc[0]['a'],
               last_scan_a=sc[-1]['a'], n_epochs=len(sc))
    wr = lambda: r12.write(out, 'g4', f'{s}_a{amp}', l, row)
    if k.get('onset_status') != 'ok':
        row.update(G1=float('nan'), status='no onset'); return wr()
    if first is None:
        row.update(G1=float('nan'), status='right-censored'); return wr()
    if first is sc[0]:
        row.update(G1=float('nan'), status='left-censored'); return wr()
    a_c, a_1 = float(k['a_c']), float(first['a'])
    if a_1 <= a_c:
        row.update(G1=0.0, status='before onset'); return wr()
    st = r11.setup(s, l); dd, Vof = st[7], st[8]; dx2 = (st[1] / 2) ** 2
    G, ns, pts, L, _ = r12.growth(Vof, dd, a_c, a_1, 0.0, dx2)
    row.update(G1=G, status='ok', solves=ns, lambda0_a1=L[a_1] / dx2, t_s=round(time.time() - t0))
    wr()


def per_site_deep(eps, chi, f=0.5, thr=-0.1):
    deep = eps < thr
    return float((deep & (np.abs(chi) > f * np.sqrt(np.where(deep, -eps, 0.0)))).mean())


def part_clk(s, l, amp, out):
    _, lc, rs, box, zs = r11.SET[s]; lc, rs = r11.fmt(lc), r11.fmt(rs)
    runs = f'{H}/pm256n/{s}_a{amp}/runs'; rows = []
    for r in scan(s, l, amp):
        eps, chi = r13.load(runs, lc, rs, box, zs, l, r11.zstr(float(r['z'])))
        rows.append(dict(setting=s, lseed=l, amp=amp, a=float(r['a']), z=r['z'], cond_frac=float(r['cond_frac']),
                         p=per_site_deep(eps, chi)))
    with open(f'{out}/clk4_{s}_a{amp}_l{l}.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)


def _check():
    eps = np.array([-1.0, -1.0, -0.05, 0.5]); chi = np.array([0.3, 0.6, 0.9, 0.9])
    assert per_site_deep(eps, chi) == 0.25


if __name__ == '__main__':
    _check()
    os.makedirs(sys.argv[5], exist_ok=True)
    {'G1': part_g1, 'CLK': part_clk}[sys.argv[1]](sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5])
