"""Follow-up 11 (PREDICTIONS_11.md): lowest eigenpairs of the linearised operator of symm on the whole periodic box,
    H(a) = -Lap / dx^2 + a^2 mu^2 eps(x, a),   mu^2 = 1 / (2 L_C^2),
in lattice units Hl = dx^2 H = -lap7 + V, V = dx^2 a^2 mu^2 eps; physical eigenvalues are lambda_l / dx^2.
Same stencil as the field solver (cosmo.rs force_into: periodic 7-point, sum of 6 neighbours - 6 chi, over dx^2) and the
same eps: flood_symm.DensityDumps.eps (the Python copy of Symmetron::eps_into: the smoothed 1 + delta grids that symm
--dumpdens wrote, linear in a between grids, clip((a_*/a)^3 (1 + delta) - 1, -1, cap)). Hubble friction is not in H.
Solver: block LOBPCG (scipy) with an exact-kinetic FFT preconditioner (-lap7 + s)^-1; the stencil is threaded numpy.
    python3 linstab.py --selftest      tests 1 (eps = const) and 2 (spherical well) on synthetic data
"""
import math, os, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np, scipy.fft as sfft, scipy.optimize as so
from scipy.sparse.linalg import LinearOperator, lobpcg

TH = int(os.environ.get('LS_THREADS', '8'))
_POOL = ThreadPoolExecutor(TH)


def hmul(x, V, out=None):
    """(-lap7 + V) x, periodic; x is (n, n, n) or (n, n, n, k); threaded over slabs of axis 0"""
    n = x.shape[0]; vv = V if x.ndim == 3 else V[..., None]
    out = np.empty_like(x) if out is None else out
    def slab(r):
        i0, i1 = r; idx = np.arange(i0, i1)
        xs = x[i0:i1]; o = out[i0:i1]
        np.multiply(6.0 + vv[i0:i1], xs, out=o)
        o -= x[(idx - 1) % n]; o -= x[(idx + 1) % n]
        o[:, 1:] -= xs[:, :-1]; o[:, :-1] -= xs[:, 1:]; o[:, 0] -= xs[:, -1]; o[:, -1] -= xs[:, 0]
        o[:, :, 1:] -= xs[:, :, :-1]; o[:, :, :-1] -= xs[:, :, 1:]; o[:, :, 0] -= xs[:, :, -1]; o[:, :, -1] -= xs[:, :, 0]
    step = max(1, n // (4 * TH))
    list(_POOL.map(slab, [(i, min(i + step, n)) for i in range(0, n, step)]))
    return out


def lap_symbol(n):
    k = 2 * (1 - np.cos(2 * np.pi * np.arange(n) / n))
    kr = k[: n // 2 + 1]
    return k[:, None, None] + k[None, :, None] + kr[None, None, :]


def operators(V, s):
    n = V.shape[0]; N = n ** 3
    den = 1.0 / (lap_symbol(n) + s)
    def mm(X):
        X = np.asarray(X); k = X.shape[1] if X.ndim == 2 else 1
        return hmul(X.reshape(n, n, n, k) if k > 1 or X.ndim == 2 else X.reshape(n, n, n), V).reshape(X.shape)
    def pc(X):
        X = np.asarray(X); k = X.shape[1] if X.ndim == 2 else 1
        Y = sfft.rfftn(X.reshape(n, n, n, k), axes=(0, 1, 2), workers=TH)
        Y *= den[..., None]
        return sfft.irfftn(Y, s=(n, n, n), axes=(0, 1, 2), workers=TH).reshape(X.shape)
    A = LinearOperator((N, N), matvec=mm, matmat=mm, dtype=np.float64)
    M = LinearOperator((N, N), matvec=pc, matmat=pc, dtype=np.float64)
    return A, M


def lowest(V, k=1, X0=None, tol=1e-6, maxiter=400, seed=0):
    """lowest k eigenpairs of -lap7 + V (lattice units): (w ascending, X (N, k), residual norms)"""
    n = V.shape[0]; N = n ** 3
    s = max(0.05, -float(V.min()) + 0.05)
    A, M = operators(V, s)
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((N, k))
    if X0 is not None:
        m = min(k, X0.shape[1]); X[:, :m] = X0[:, :m]
    w, X = lobpcg(A, X, M=M, largest=False, tol=tol, maxiter=maxiter)
    o = np.argsort(w); w, X = w[o], X[:, o]
    R = A.matmat(X) - X * w
    return w, X, np.linalg.norm(R, axis=0)


def v90(psi):
    """smallest share of sites holding 90% of sum psi^2"""
    p = np.sort((psi.ravel() ** 2))[::-1]; c = np.cumsum(p)
    return float((np.searchsorted(c, 0.9 * c[-1]) + 1) / p.size)


def well_ground(V0, R):
    """continuum ground state of -Lap + V, V = -V0 for r < R else 0: E = -kappa^2, k cot(kR) = -kappa, k^2 = V0 - kappa^2"""
    f = lambda kap: math.sqrt(V0 - kap * kap) / math.tan(math.sqrt(V0 - kap * kap) * R) + kap
    ks = np.linspace(1e-6, math.sqrt(V0) - 1e-9, 20000); fv = [f(x) for x in ks]
    roots = [so.brentq(f, ks[i], ks[i + 1]) for i in range(len(ks) - 1)
             if np.sign(fv[i]) != np.sign(fv[i + 1]) and abs(fv[i]) < 1e3 and abs(fv[i + 1]) < 1e3]
    return -max(roots) ** 2


def selftest():
    # 1: eps = const -> lambda_0 = a^2 mu^2 eps exactly (lattice: V const, lambda_l = V; physical = V / dx^2)
    for epsc in (-0.37, 0.21):
        n, a, lc = 32, 1.1, 1.0; dx = lc / 2; mu2 = 1 / (2 * lc * lc)
        V = np.full((n, n, n), dx * dx * a * a * mu2 * epsc)
        w, X, r = lowest(V, k=2, tol=1e-10)
        lam = w[0] / dx ** 2; ex = a * a * mu2 * epsc
        print(f'test 1: eps = {epsc}: lambda_0 = {lam:.12f}, a^2 mu^2 eps = {ex:.12f}, diff {abs(lam - ex):.2e}')
        assert abs(lam - ex) < 1e-8
    # 2a: spherical square well, depth V0, sites with r < R (lattice units, dx = 1), against the continuum ground state
    #     of the well with the same volume (R_eff = (3 N_in / 4 pi)^(1/3): the lattice sphere is a staircase).
    #     kappa * (n - 2R) ~ 11, so the periodic images do not shift the level (a shallow well, R 24 / V0 0.01 with
    #     kappa * gap ~ 4, was 1.4% low from the images)
    n, R, V0 = 128, 20.0, 0.03
    g = np.arange(n) - n / 2 + 0.5
    r = np.sqrt(g[:, None, None] ** 2 + g[None, :, None] ** 2 + g[None, None, :] ** 2)
    V = np.where(r < R, -V0, 0.0)
    reff = (3 * int((r < R).sum()) / (4 * math.pi)) ** (1 / 3)
    w, X, res = lowest(V, k=1, tol=1e-9)
    ex = well_ground(V0, reff)
    print(f'test 2a: square well R = {R} (R_eff {reff:.4f}), V0 = {V0}: lambda_0 = {w[0]:.6e}, continuum {ex:.6e}, '
          f'rel diff {abs(w[0] / ex - 1):.2e}, v90 {v90(X[:, 0]):.4f}')
    assert abs(w[0] / ex - 1) < 0.01
    # 2b: harmonic well V = c r^2 - V0: continuum ground state 3 sqrt(c) - V0
    c, V0 = 1e-4, 0.05
    V = c * r * r - V0
    w, X, res = lowest(V, k=1, tol=1e-9)
    ex = 3 * math.sqrt(c) - V0
    print(f'test 2b: harmonic well c = {c}, V0 = {V0}: lambda_0 = {w[0]:.6e}, continuum {ex:.6e}, rel diff {abs(w[0] / ex - 1):.2e}')
    assert abs(w[0] / ex - 1) < 0.01
    # hmul against an explicit sparse matrix on a random field (stencil check)
    import scipy.sparse as sp
    n = 6; V = np.random.default_rng(1).standard_normal((n, n, n)); x = np.random.default_rng(2).standard_normal((n, n, n))
    I = sp.identity(n); D = sp.diags([2 * np.ones(n), -np.ones(n - 1), -np.ones(n - 1)], [0, 1, -1], format='lil')
    D = D.tolil(); D[0, n - 1] = -1; D[n - 1, 0] = -1; D = D.tocsr()
    L = sp.kron(sp.kron(D, I), I) + sp.kron(sp.kron(I, D), I) + sp.kron(sp.kron(I, I), D)
    assert np.allclose(hmul(x, V).ravel(), L @ x.ravel() + V.ravel() * x.ravel())
    print('stencil check ok')


if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']:
        selftest()
