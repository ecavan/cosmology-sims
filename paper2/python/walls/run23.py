# Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: 55d984200501870ad37139e95ec43a3480d69728416b51f0d130b992fa4de8b9
"""Follow-up 23 item 2 (PREDICTIONS_23.md): run12.part_b on A3s seeds 71-90 (L_C 3, R_s 3, box 384, n 256) at the scored z.
    run23.py SEED OUT Z [CHANCE]  -> OUT/b_A3s_l<seed>.csv (runs ~/runs_p2/pm256z/A3s/runs, chance r256z/chance_A3s.csv, or
                                     CHANCE relative to results/pm_recipe: the FU23b precision extension)
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run11 as r11  # noqa: E402
import run12 as r12  # noqa: E402

if __name__ == '__main__':
    l, out, z = int(sys.argv[1]), sys.argv[2], sys.argv[3]
    runs = f'{r12.H}/pm256z/A3s/runs'
    assert r11.lattice_f(384, 3) == 0.125
    r11.SET['A3s'] = (runs, 3, 3, 384, '-0.3')
    r12.BEP['A3s'] = (runs, z, sys.argv[4] if len(sys.argv) > 4 else 'r256z/chance_A3s.csv')
    os.makedirs(out, exist_ok=True)
    r12.part_b('A3s', l, out)
