"""Domain-size distribution of saved symm fields: volumes of the condensed same-sign domains (>= 8 sites; the
`domains_condensed` of symm), binned in factors of 2 in volume.

    python3 domsize.py OUT.md OUT.csv BOX N TAG=CHI.i8,EPS.f32 [TAG=...]
CSV: one row per field and bin (lower edge V in (Mpc/h)^3, count, share of condensed volume).
"""
import sys
import numpy as np
import flood_symm as fs


def sizes(eps, chi):
    return fs.measured(eps, chi)['dom_sizes']


def table(vol_sites, dx, cond_sites):
    """bins of the domain volume V = sites dx^3 in factors of 2, from 8 sites up"""
    v = vol_sites * dx ** 3
    lo = 8 * dx ** 3
    k = np.floor(np.log2(v / lo)).astype(int)
    rows = []
    for b in range(int(k.max()) + 1 if v.size else 0):
        m = k == b
        rows.append((lo * 2 ** b, int(m.sum()), float(vol_sites[m].sum() / cond_sites)))
    return rows


def main():
    out_md, out_csv, boxl, n = sys.argv[1], sys.argv[2], float(sys.argv[3]), int(sys.argv[4])
    dx = boxl / n
    md = ['# Domain-size distribution (condensed same-sign domains, >= 8 sites)', '',
          f'Box {boxl:g} Mpc/h, n{n}, dx = {dx:g} Mpc/h. V in (Mpc/h)^3; bins are factors of 2 in V; '
          'share = share of the condensed volume. d_eq = (6 V / pi)^(1/3), the diameter of a ball of volume V.', '']
    csv = ['field,V_low,count,vol_share']
    for arg in sys.argv[5:]:
        tag, files = arg.split('=')
        chi_f, eps_f = files.split(',')
        chi = np.fromfile(chi_f, dtype=np.int8).reshape(n, n, n).astype(np.float64) / 100
        eps = np.fromfile(eps_f, dtype='<f4').reshape(n, n, n).astype(np.float64)
        m = fs.measured(eps, chi)
        s = m['dom_sizes'].astype(float); cond = float(m['cm'].sum())
        rows = table(s, dx, cond)
        v = s * dx ** 3
        deq = (6 * v / np.pi) ** (1 / 3)
        vb = m['broken_frac'] * boxl ** 3
        md += [f'## {tag}', '',
               f'{s.size} domains; mean V {v.mean():.4g}, median V {np.median(v):.4g}, largest V {v.max():.4g} '
               f'(Mpc/h)^3 = {s.max() / cond:.3f} of the condensed volume; mean d_eq {deq.mean():.3g}, median d_eq '
               f'{np.median(deq):.3g} Mpc/h; (V_broken / N)^(1/3) = {(vb / s.size) ** (1 / 3):.3g} Mpc/h; '
               f'condensed share of the broken volume {cond / max(float((eps < 0).sum()), 1):.3f}.', '',
               '| V from | to | d_eq from (Mpc/h) | count | share of condensed volume |', '|---|---|---|---|---|']
        for lo, c, sh in rows:
            md.append(f'| {lo:.4g} | {2 * lo:.4g} | {(6 * lo / np.pi) ** (1 / 3):.3g} | {c} | {sh:.4f} |')
            csv.append(f'{tag},{lo:.6g},{c},{sh:.6f}')
        md.append('')
        print(md[-len(rows) - 6], flush=True)
    open(out_md, 'w').write('\n'.join(md) + '\n')
    open(out_csv, 'w').write('\n'.join(csv) + '\n')


if __name__ == '__main__':
    main()
