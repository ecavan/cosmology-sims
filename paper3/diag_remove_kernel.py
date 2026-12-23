"""Paper 3 flipped-B trace (diagnostic, no sims): kernel mismatch of Pm::remove on the z = 0 snapshots.
Pm::remove takes from particle i the fraction r / rho_i of its weight, with rho_i the TSC interpolation (at the particle)
of the TSC-deposited weight on the nm^3 force mesh, r = dW / nm^3. The uniform part removes r * S, S = sum_i w_i / rho_i;
the rest, dW (1 - S / nm^3), is then taken from all particles in proportion to weight (no change to delta).
R = S / nm^3 = share of each removal that is actually uniform per volume (1 for a uniform box).
usage: p3diag.py SNAPDIR NM name..."""
import sys
import numpy as np

BOX = 512.0


def tsc_w(u):
    """indices (3, N) of the nearest point and the three 1-D TSC weights for offsets -1, 0, +1"""
    i = np.rint(u).astype(np.int64)
    d = u - i
    return i, (0.5 * (0.5 - d) ** 2, 0.75 - d * d, 0.5 * (0.5 + d) ** 2)


def ratio(x, w, nm):
    u = x / BOX * nm
    idx, ws = zip(*[tsc_w(u[:, j]) for j in range(3)])
    rho = np.zeros(nm ** 3)
    comb = [(a, b, c) for a in range(3) for b in range(3) for c in range(3)]
    def cell(a, b, c):
        return (((idx[0] + a - 1) % nm) * nm + (idx[1] + b - 1) % nm) * nm + (idx[2] + c - 1) % nm
    for a, b, c in comb:
        rho += np.bincount(cell(a, b, c), w * ws[0][a] * ws[1][b] * ws[2][c], nm ** 3)
    rho_i = np.zeros(len(x))
    for a, b, c in comb:
        rho_i += ws[0][a] * ws[1][b] * ws[2][c] * rho[cell(a, b, c)]
    S = np.sum(w / rho_i)
    return S / nm ** 3, float(np.mean(rho_i < 0.1)), float(np.median(rho_i))


if __name__ == '__main__':
    d, nm = sys.argv[1], int(sys.argv[2])
    for name in sys.argv[3:]:
        x = np.load(f'{d}/{name}_z0_pos.npy').astype(np.float64)
        try:
            w = np.load(f'{d}/{name}_z0_w.npy').astype(np.float64)
        except FileNotFoundError:
            w = np.ones(len(x))
        R, low, med = ratio(x, w, nm)
        print(f'{name}: N {len(x)}, sum w {w.sum():.1f}, R = S/nm^3 = {R:.4f}, share of particles with rho_i < 0.1: {low:.4f}, median rho_i {med:.3f}', flush=True)
