"""Follow-up 19 X4 (PREDICTIONS_19.md): G_1 on the all-fine-grid reruns (r256s), as run14.part_g1.
    run19.py G1 SETTING SEED AMP OUT  -> OUT/g5_<setting>_a<amp>_l<seed>.csv
"""
import csv, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run14 as r14  # noqa: E402


def scan(s, l, amp):
    p = f'{r14.RES}/r256s/{s}_a{amp}/c_l{l}_scan.csv'
    return sorted((r for r in csv.DictReader(open(p)) if int(r['lseed']) == l), key=lambda r: float(r['a']))


if __name__ == '__main__':
    r14.scan = scan
    w = r14.r12.write
    r14.r12.write = lambda out, pre, s, l, row: w(out, 'g5' if pre == 'g4' else pre, s, l, row)
    os.makedirs(sys.argv[5], exist_ok=True)
    r14.part_g1(sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5])
