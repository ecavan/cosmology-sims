"""Tests for flood_symm.py (run: python3 test_flood_symm.py; also collected by pytest).

(i)  one round void of depth k^2 in surroundings kappa^2: a domain forms only above
     R_c = (pi - atan(k / kappa)) / k (continuum s-wave threshold); the lattice threshold must be within 5 %.
(ii) on a toy landscape, flood_steps with eps = clip(g - level, -1, 1) must reproduce flood.py's domains exactly
     (sequential mode), and the parallel mode must agree on almost every site.
(iii) the cosmology helpers reproduce cosmo.rs: growth factor D(1) = 1 and D(a) ~ a deep in matter domination.
(iv) --density-dumps: grids of 1 + delta written from the lognormal map at every flood step (f32, as symm --dumpdens)
     give exactly the native lognormal-mode prediction.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flood_symm as fs
import flood


def void_eps(n, R, k, kap):
    a = np.arange(n) - n // 2
    z, y, x = np.meshgrid(a, a, a, indexing='ij')
    return np.where(z * z + y * y + x * x <= R * R, -k * k, kap * kap)


def lowest_for(R, n=64, k=0.15, kap=0.3):
    eps = void_eps(n, R, k, kap)
    dom = fs.flood_steps(lambda s: eps, [0], [0], mode='A')[0]
    return int(dom.max())


def test_one_void():
    k, kap = 0.15, 0.3
    rc = (np.pi - np.arctan(k / kap)) / k
    assert lowest_for(0.9 * rc) == 0, 'void below R_c filled'
    assert lowest_for(1.1 * rc) == 1, 'void above R_c stayed empty'
    lo, hi = 0.9 * rc, 1.1 * rc
    for _ in range(8):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if lowest_for(mid) == 0 else (lo, mid)
    print(f'one void: continuum R_c = {rc:.3f}, lattice threshold in [{lo:.3f}, {hi:.3f}] sites')
    assert abs(0.5 * (lo + hi) - rc) / rc < 0.05


def toy_landscape(n=48, ell=4.0, seed=3):
    rng = np.random.default_rng(seed)
    f = np.fft.fftn(rng.standard_normal((n, n, n)))
    kk = np.fft.fftfreq(n) * 2 * np.pi
    kz, ky, kx = np.meshgrid(kk, kk, kk, indexing='ij')
    g = np.real(np.fft.ifftn(f * np.exp(-0.5 * (kx * kx + ky * ky + kz * kz) * ell * ell)))
    return g / g.std()


def test_toy_reproduces_flood():
    n = 48; g = toy_landscape(n); dl = 0.05; levels = [-1.0, -0.5]
    flood.N = n  # flood.py's lowest_eig reads the lattice size from this module global
    ref = flood.flood(g, levels, dl=dl, verbose=False)
    lev0 = np.floor(g.min() / dl) * dl
    steps = []
    lev = lev0
    while lev < max(levels) - 1e-9:
        lev = round(lev + dl, 6); steps.append(lev)
    eps_of = lambda l: np.clip(g - l, -1, 1)
    mine = fs.flood_steps(eps_of, steps, levels, mode='A', workers=1)
    for l in levels:
        assert ref[l].max() > 0, 'toy landscape grew no domains'
        assert np.array_equal(ref[l], mine[l]), f'level {l}: {int((ref[l] != mine[l]).sum())} sites differ'
        print(f'toy level {l}: {int(ref[l].max())} domains, identical to flood.py')
    par = fs.flood_steps(eps_of, steps, levels, mode='A', workers=4)
    for l in levels:
        assert np.array_equal(par[l], mine[l]), f'parallel level {l}: {int((par[l] != mine[l]).sum())} sites differ'
        print(f'toy level {l}: parallel mode {int(par[l].max())} domains, identical to sequential')


def test_background():
    bg = fs.Background(0.315)
    assert abs(bg.growth(1.0) - 1.0) < 1e-12
    r = bg.growth(0.02) / bg.growth(0.01)
    assert abs(r - 2.0) < 0.01, r


def test_density_dumps_match_lognormal():
    import tempfile
    n, dx, lc, zstar, cap = 48, 1.0, 1.0, -0.3, 30.0
    g = 1.0 * toy_landscape(n, ell=3.0, seed=5); g_var = float(((g - g.mean()) ** 2).mean())
    bg = fs.Background(0.315); a_star = 1 / (1 + zstar); mu2 = 1 / (2 * lc ** 2)
    aout = [round(1 / (1 + z), 6) for z in (-0.1, -0.2)]
    steps = sorted(set(fs.a_grid(g, g_var, a_star, bg, max(aout), 0.01)) | set(aout))
    native = fs.flood_steps(lambda a: (dx * dx * a * a * mu2) * fs.symm_eps(g, g_var, a, a_star, bg, cap),
                            steps, aout, mode='A')
    with tempfile.TemporaryDirectory() as d:
        with open(f'{d}/dumps.txt', 'w') as idx:
            for i, a in enumerate(steps):
                D = bg.growth(a)
                np.exp(D * g - 0.5 * D * D * g_var).astype('<f4').tofile(f'{d}/dens_{i:04d}.f32')
                idx.write(f'{float(a)!r} dens_{i:04d}.f32\n')
        dd = fs.DensityDumps(d, n)
        dumped = fs.flood_steps(lambda a: (dx * dx * a * a * mu2) * dd.eps(a, a_star, cap), steps, aout, mode='A')
    for a in aout:
        assert native[a].max() > 1, f'a = {a}: too few domains for a real test'
        assert np.array_equal(native[a], dumped[a]), f'a = {a}: {int((native[a] != dumped[a]).sum())} sites differ'
        print(f'dumps a = {a}: {int(native[a].max())} domains, identical to the lognormal mode')


if __name__ == '__main__':
    test_background(); print('background ok')
    test_one_void(); print('one void ok')
    test_toy_reproduces_flood(); print('toy ok')
    test_density_dumps_match_lognormal(); print('dumps ok')
    print('ALL PASS')
