# Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: cef9f45274da01ce3436563f9d8da36aeeb7492af8c1c693478d6e814ef425d7
"""Follow-up 16 (PREDICTIONS_16.md): run12.part_b on the new-seed runs.
    run16.py SETTING SEED OUT [RUNID]  -> OUT/b_<setting>_l<seed>.csv (RUNID: run folder, default SETTING)
run12.part_b unchanged; only its inputs are pointed at ~/runs_p2/pm256p/<setting>/runs and r256p/chance_<setting>.csv.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run12 as r12  # noqa: E402

Z = {'S': '0.1', 'C': '-0.013', 'A': '-0.117', 'L': '-0.2', 'P2a': '-0.112', 'P2b': '-0.054'}

if __name__ == '__main__':
    s, l, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; rid = sys.argv[4] if len(sys.argv) > 4 else s
    x3 = len(sys.argv) > 5 and sys.argv[5] == 'x3'  # follow-up 19 X3: seeds 31-50 in pm256s/x3, r256s/x3
    assert r12.BEP[s][1] == Z[s], (s, r12.BEP[s])  # same scored epoch as follow-up 12
    r12.BEP[s] = ((f'{r12.H}/pm256s/x3/{rid}/runs', Z[s], f'r256s/x3/chance_{rid}.csv') if x3 else
                  (f'{r12.H}/pm256p/{rid}/runs', Z[s], f'r256p/chance_{rid}.csv'))
    os.makedirs(out, exist_ok=True)
    r12.part_b(s, l, out)
