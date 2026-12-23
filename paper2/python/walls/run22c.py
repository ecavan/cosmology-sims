# Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: d10dabde622f50a27a842979a79f339824628d7198fa7f1cb60dad457a336c58
"""Follow-up 22 item 3, A3 combined set (SUMMARY_256y addendum 07:20): run22.py plus optional RUNS root and chance CSV. Original docstring: run12.part_b on seeds 51-70 of A, L, A3 (L_C 3, else A), C075 (L_C 0.75, else C).
    run22.py SETTING SEED OUT          -> OUT/b_<setting>_l<seed>.csv (runs in ~/runs_p2/pm256y/<setting>/runs, chance r256y)
    run22.py --selftest                lattice factor checks (f = 1/8 exactly at dx = L_C/2)
    run22.py --regress OUT             part_b on X3 A seed 31 with the general factor -> OUT/b_A_l31.csv (compare to r256s/x3)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run11 as r11  # noqa: E402
import run12 as r12  # noqa: E402

H = r12.H
# setting: (lc, rs, box, scored z)
NEW = {'A': (2, 2, 256, '-0.117'), 'L': (4, 4, 512, '-0.2'), 'A3': (3, 2, 256, '-0.117'), 'C075': (0.75, 1, 128, '-0.013')}


def selftest():
    for s, (lc, rs, box) in {'S': (0.5, 0.5, 64), 'C': (1, 1, 128), 'A': (2, 2, 256), 'L': (4, 4, 512)}.items():
        assert r11.lattice_f(box, lc) == 0.125, s
    for a in (0.5, 0.7123456789, 1.0131):
        assert a * a * 0.125 == a * a / 8.0
    assert abs(r11.lattice_f(256, 3) - (1 / 3) ** 2 / 2) < 1e-15 and abs(r11.lattice_f(128, 0.75) - (2 / 3) ** 2 / 2) < 1e-15
    print('selftest ok')


if __name__ == '__main__':
    if sys.argv[1] == '--selftest':
        selftest(); sys.exit(0)
    if sys.argv[1] == '--regress':
        selftest(); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
        r12.BEP['A'] = (f'{H}/pm256s/x3/A/runs', '-0.117', 'r256s/x3/chance_A.csv')
        r12.part_b('A', 31, out); sys.exit(0)
    s, l, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    lc, rs, box, z = NEW[s]
    # optional (A3 combined set, SUMMARY_256y addendum 07:20): RUNS root and chance CSV relative to results/pm_recipe
    runs = sys.argv[4] if len(sys.argv) > 4 else f'{H}/pm256y/{s}/runs'
    chf = sys.argv[5] if len(sys.argv) > 5 else f'r256y/chance_{s}.csv'
    r11.SET[s] = (runs, lc, rs, box, '-0.3')
    r12.BEP[s] = (runs, z, chf)
    os.makedirs(out, exist_ok=True)
    r12.part_b(s, l, out)
