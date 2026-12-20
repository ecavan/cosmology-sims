"""csvdiff.py A B: compare two symm per-epoch CSVs (comment lines skipped). Prints 'MATCH' or 'DIFF', the number of
rows compared and the largest absolute difference over numeric cells; row counts must agree."""
import sys


def rows(p):
    return [r.split(',') for r in open(p).read().splitlines() if r and not r.startswith('#')]


def diff(a, b):
    if len(a) != len(b) or any(len(x) != len(y) for x, y in zip(a, b)) or a[:1] != b[:1]:
        return 'DIFF shape', len(a), len(b), float('inf')
    m, same = 0.0, True
    for x, y in zip(a[1:], b[1:]):
        for u, v in zip(x, y):
            same &= u == v
            try:
                m = max(m, abs(float(u) - float(v)))
            except ValueError:
                pass
    return ('MATCH' if same else 'DIFF'), len(a) - 1, len(b) - 1, m


if __name__ == '__main__':
    assert diff([['z', 'a'], ['1', '2']], [['z', 'a'], ['1', '2']])[0] == 'MATCH'
    assert diff([['z', 'a'], ['1', '2']], [['z', 'a'], ['1', '2.5']])[3] == 0.5
    print(*diff(rows(sys.argv[1]), rows(sys.argv[2])))
