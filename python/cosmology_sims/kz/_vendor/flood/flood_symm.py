"""Landscape-only prediction of the domains in the expanding-universe model (`symm`).

Step the scale factor a from the first broken site to the output redshift. At each step the linear operator is
    -lap + a^2 mu^2 eps(x, a),   mu^2 = 1 / (2 L_C^2),
with eps exactly as in symm (cosmo.rs: lognormal map, clip to [-1, cap]). In lattice units (multiply by dx^2) the
operator is -lap_lattice + eps_eff, eps_eff = dx^2 a^2 mu^2 eps; eigenvalues in 1/(Mpc/h)^2 are lambda_lat / dx^2.

Version A (pure eigenvalue): a connected piece of {eps < 0} with no domain becomes a new domain when the operator
first has a negative lowest eigenvalue on it (computed as in flood.py: settled neighbours count with curvature
+2|eps|, other unsettled pieces are neutral, Dirichlet at a box `margin` sites around the piece).
Version B (growth time): as A, but the piece becomes a domain only once the integral of sqrt(-lambda_min) over
conformal time since it went unstable exceeds N (keyed by the piece's deepest site, as flood.py does for tau).
In both, broken sites next to a domain join it (layered, max label, as flood.py).
Speed-only prefilter copied from flood.py: pieces < 20 sites, or smaller than 0.15 x the volume of a ball of the
continuum critical radius pi / (2 sqrt(depth)), are not tested.

    python3 flood_symm.py --landscape G.f32 --n 512 --box 256 --lc 1 --zstar -0.3 --mode A \
        --outs 0,-0.2 --fields DIR --tag TAG --out OUT.csv [--N 8] [--da 0.005] [--workers 32] [--cache DIR]
Writes one CSV row per output redshift with the predicted-vs-measured comparison (`compare`).

--density-dumps DIR replaces the lognormal map by the density grids symm --dumpdens wrote (DIR/dumps.txt): eps(x, a) is
built exactly as symm does, 1 + delta linear in a between consecutive grids, eps = clip((a_*/a)^3 (1 + delta) - 1,
-1, cap) in f64. --landscape is then not used; the step grid starts at the first grid where some site is broken
(or at the first grid, with a warning, if sites are broken there already). Pieces are keyed by their deepest eps site.
"""
import argparse, faulthandler, os, sys, time
import numpy as np, scipy.ndimage as ndi, scipy.sparse.linalg as sla
from concurrent.futures import ProcessPoolExecutor

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import label_periodic, links, dilate_periodic  # noqa: E402

HUBBLE_LENGTH = 2997.92458  # c / H0 in Mpc/h, as cosmo.rs
NB = ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))


class Background:
    """Flat LCDM as cosmo.rs (same Simpson rule for the growth factor)."""
    def __init__(self, om=0.315):
        self.om, self.h0 = om, 1.0 / HUBBLE_LENGTH

    def e(self, a):
        return np.sqrt(self.om / a**3 + 1.0 - self.om)

    def growth(self, a):
        def raw(a):
            m = 2000; h = a / m
            x = np.arange(m + 1) * h
            f = np.zeros_like(x); f[1:] = (x[1:] * self.e(x[1:])) ** -3.0
            w = np.ones(m + 1); w[1:m:2] = 4.0; w[2:m:2] = 2.0
            return self.e(a) * (w * f).sum() * h / 3.0
        return raw(a) / raw(1.0)

    def deta(self, a0, a1, m=64):
        """conformal time (Mpc/h) between a0 and a1: integral da / (a^2 H0 E(a))"""
        a = np.linspace(a0, a1, m + 1)
        f = 1.0 / (a * a * self.h0 * self.e(a))
        return float(np.trapezoid(f, a)) if hasattr(np, 'trapezoid') else float(np.trapz(f, a))


def symm_eps(g, g_var, a, a_star, bg, cap=30.0):
    """eps(x, a) = clamp((a_*/a)^3 exp(D G - D^2 s^2 / 2) - 1, -1, cap), as Symmetron::eps_into"""
    d = bg.growth(a)
    pref = (a_star / a) ** 3
    return np.clip(pref * np.exp(d * g - 0.5 * d * d * g_var) - 1.0, -1.0, cap)


def box_of(coords, n, margin):
    """index arrays of a periodic box around a piece (flood.py's unwrap) and the piece's local coordinates"""
    out, loc = [], []
    for v in coords:
        v0 = v[0]; v = (v - v0 + n // 2) % n - n // 2 + v0
        lo, hi = v.min() - margin, v.max() + margin + 1
        out.append(np.arange(lo, hi) % n); loc.append(v - lo)
    return np.ix_(*out), tuple(loc)


def lowest_local(eps, member, d, v0=None, want_vec=False, sign_only=False):
    """lowest eigenvalue of -lap + eps on a box (Dirichlet outside), with flood.py's rules for the surroundings.
    v0 (optional): a positive start vector (the previous step's eigenvector). If it gives a positive Barta bound,
    lambda_min >= min_i (H v)_i / v_i > 0 (exact: H has non-positive off-diagonals), the piece is stable and that bound
    is returned without eigsh; otherwise eigsh starts from v0. want_vec: return (lambda, eigenvector or None)."""
    eps = np.where(d > 0, 2 * np.abs(eps), eps)
    eps = np.where((eps < 0) & ~member & (d == 0), 0.0, eps)
    sh = eps.shape

    def mv(v):
        u = v.reshape(sh); out = (6 + eps) * u
        for ax in range(3):
            s1 = [slice(None)] * 3; s2 = [slice(None)] * 3
            s1[ax] = slice(1, None); s2[ax] = slice(None, -1)
            out[tuple(s1)] -= u[tuple(s2)]; out[tuple(s2)] -= u[tuple(s1)]
        return out.ravel()
    size = eps.size
    if size < 64:
        return (1.0, None) if want_vec else 1.0
    def barta(x):  # exact lower bound on lambda_min for a positive x (H has non-positive off-diagonals)
        x = np.abs(x.reshape(-1)); x = x + 1e-12 * x.max()
        return float((mv(x) / x).min())

    def rq(x):  # Rayleigh quotient: an exact upper bound on lambda_min
        x = x.reshape(-1)
        return float(x @ mv(x) / (x @ x))
    if v0 is not None:
        bound = barta(v0)
        if bound > 0:
            return (bound, v0) if want_vec else bound
        if sign_only and rq(v0) < 0:
            return (rq(v0), v0) if want_vec else rq(v0)
    else:
        v0 = member.ravel().astype(float) + 0.01
    op = sla.LinearOperator((size, size), matvec=mv, dtype=float)
    if sign_only:  # stable certificate: CG on H u = 1; if u > 0 and the exact Barta bound of u is > 0, lambda_min > 0
        u, _ = sla.cg(op, np.ones(size), x0=np.abs(v0.reshape(-1)), rtol=0.05, maxiter=400)
        if np.isfinite(u).all() and u.min() > 0:
            bound = barta(u)
            if bound > 0:
                return (bound, u) if want_vec else bound
    if sign_only and size > 2e7:  # ARPACK segfaults on these boxes (runs 5-6, exit 139 in eigsh): LOBPCG instead,
        w, lv = sla.lobpcg(op, np.abs(v0.reshape(-1, 1)) + 1e-6, largest=False, tol=1e-6, maxiter=300)
        lv = lv[:, 0]                # then the same exact certificates; the LOBPCG value only if both are silent
        r = rq(lv)
        if r < 0:
            return (r, lv) if want_vec else r
        bound = barta(lv)
        if bound > 0:
            return (bound, lv) if want_vec else bound
        return (float(w[0]), lv) if want_vec else float(w[0])
    if sign_only:  # version A needs only the sign: a loose solve, then the two exact certificates on its vector
        _, lv = sla.eigsh(op, k=1, which='SA', tol=1e-1, v0=v0.reshape(-1), ncv=min(24, size - 1))
        lv = lv[:, 0]
        r = rq(lv)
        if r < 0:
            return (r, lv) if want_vec else r
        bound = barta(lv)
        if bound > 0:
            return (bound, lv) if want_vec else bound
        v0 = lv  # inconclusive: the full solve below, as before
    w, vec = sla.eigsh(sla.LinearOperator((size, size), matvec=mv, dtype=float), k=1, which='SA', tol=1e-3,
                       v0=v0.reshape(-1), ncv=min(24, size - 1))
    return (float(w[0]), vec[:, 0]) if want_vec else float(w[0])


def _lowest_job(args):
    return lowest_local(*args[:4], want_vec=True, sign_only=args[4])


def carry(prev, ix):
    """the previous step's eigenvector of a piece (prev = (index arrays, vector)) moved onto the new box ix;
    None if there is none. Sites not in the old box get a small positive value."""
    if prev is None:
        return None
    oix, ov = prev
    oax = [a.reshape(-1) for a in oix]; nax = [a.reshape(-1) for a in ix]
    maps = []
    for o, nw in zip(oax, nax):
        pos = {}
        for i, val in enumerate(o.tolist()):
            pos.setdefault(val, i)
        maps.append(np.array([pos.get(val, -1) for val in nw.tolist()]))
    ov = np.abs(ov.reshape([len(o) for o in oax]))
    v = np.full([len(x) for x in nax], 1e-3 * ov.max())
    ok = [np.flatnonzero(m >= 0) for m in maps]
    if all(k.size for k in ok):
        v[np.ix_(*ok)] = np.maximum(ov[np.ix_(*[m[k] for m, k in zip(maps, ok)])], 1e-3 * ov.max())
    return v.reshape(-1)


def spread(dom, S):
    """broken sites next to a domain join it, one layer at a time, taking the largest neighbouring label"""
    n = dom.shape[0]; df = dom.reshape(-1); sf = S.reshape(-1)
    cand = np.flatnonzero(sf & (df == 0))
    while cand.size:
        z, r = np.divmod(cand, n * n); y, x = np.divmod(r, n)
        lab = np.zeros(cand.size, df.dtype)
        nbs = []
        for dz, dy, dx in NB:
            q = ((z + dz) % n) * n * n + ((y + dy) % n) * n + (x + dx) % n
            nbs.append(q); np.maximum(lab, df[q], out=lab)
        hit = lab > 0
        if not hit.any():
            break
        new = cand[hit]; df[new] = lab[hit]
        z, r = np.divmod(new, n * n); y, x = np.divmod(r, n)
        nxt = np.unique(np.concatenate([((z + dz) % n) * n * n + ((y + dy) % n) * n + (x + dx) % n for dz, dy, dx in NB]))
        cand = nxt[sf[nxt] & (df[nxt] == 0)]


def flood_steps(eps_of, steps, outputs, mode='A', N=None, rate=None, key_field=None, margin=6, workers=1,
                verbose=False, ckpt=None, ckpt_every=1800.0, resume=None):
    """Run the recipe over `steps` (increasing). eps_of(s) -> eps_eff in lattice units (operator -lap + eps_eff).
    mode 'A': a piece becomes a domain at its first negative eigenvalue. mode 'B': once the sum over steps of
    rate(s0, s1) * sqrt(-lambda_lat) exceeds N (rate = conformal-time step / dx). workers = 1 tests the pieces
    one after another with the domains updated in between (exactly flood.py); workers > 1 tests every piece of a
    step in parallel against the domains at the start of that step, then walks the pieces in the same order and redoes
    (in order) any piece whose box holds a domain made earlier in that step, so the result equals workers = 1. Returns {output step: domain labels (int32)}."""
    outs = sorted(outputs, key=lambda s: steps.index(s))
    dom = None; ndom = 0; G = {}; res = {}; prev = None; t0 = time.time(); ntest = 0; VEC = {}; NEWVEC = {}
    pool = ProcessPoolExecutor(workers) if workers > 1 else None
    start = 0; tck = time.time()
    if resume:  # state after a finished step; warm-start vectors are not saved (they change speed, not the sign)
        z = np.load(resume, allow_pickle=False)
        assert [round(x, 6) for x in z['steps']] == [round(x, 6) for x in steps], 'checkpoint is for another step grid'
        dom = z['dom'].copy(); n = dom.shape[0]; ndom = int(z['ndom']); ntest = int(z['ntest']); start = int(z['done']) + 1
        prev = steps[start - 1]
        G = {int(k): float(v) for k, v in zip(z['gk'], z['gv'])}
        res = {float(a): z[f'res_{i}'] for i, a in enumerate(z['res_a'])}
        outs = [o for o in outs if o not in res]
        if verbose:
            print(f'  resumed from {resume}: step {prev}, {ndom} domains', flush=True)
    for si in range(start, len(steps)):
        s = steps[si]
        eps = eps_of(s)
        if dom is None:
            dom = np.zeros(eps.shape, np.int32); n = eps.shape[0]
        S = eps < 0
        spread(dom, S)
        lab, k = label_periodic(S & (dom == 0))
        if k:
            sz = np.bincount(lab.ravel(), minlength=k + 1)
            idx = np.flatnonzero(lab)  # same as -ndi.minimum(eps, lab, 1..k), without sorting the whole box
            dep = np.full(k + 1, np.inf); np.minimum.at(dep, lab.reshape(-1)[idx], eps.reshape(-1)[idx])
            depth = -dep[1:]
            ok = [i for i in range(1, k + 1) if sz[i] >= 20 and
                  sz[i] >= 0.15 * (4 * np.pi / 3) * (np.pi / (2 * np.sqrt(min(depth[i - 1], 1.0)))) ** 3]
            objs = ndi.find_objects(lab) if ok else []
            jobs = []
            for i in ok:
                sl = objs[i - 1]
                c = np.nonzero(lab[sl] == i)
                coords = tuple(ci + sli.start for ci, sli in zip(c, sl))
                jobs.append((i, coords))

            def pkey(coords):  # a piece is named by its deepest site (of key_field, else eps), as B's clock
                kf = eps if key_field is None else key_field
                flat = np.ravel_multi_index(coords, eps.shape)
                return int(flat[np.argmin(kf.reshape(-1)[flat])])

            def test(i, coords):
                ix, loc = box_of(coords, n, margin)
                member = np.zeros(eps[ix].shape, bool); member[loc] = True
                return ix, member

            if pool is None:
                lams = None
            else:
                args = []; ixs = []
                for i, coords in jobs:
                    ix, member = test(i, coords)
                    ixs.append(ix)
                    args.append((eps[ix], member, dom[ix], carry(VEC.get(pkey(coords)), ix), mode == 'A'))
                lams = list(pool.map(_lowest_job, args, chunksize=1))
            NEWVEC = {}
            fresh = np.zeros(dom.shape, bool) if pool is not None else None  # domains made during this step
            for j, (i, coords) in enumerate(jobs):
                if lams is not None and fresh[ixs[j]].any():  # a domain made earlier in this step is in this box:
                    lams[j] = None                            # the parallel answer is stale, redo it in order
                if lams is None or lams[j] is None:
                    ix, member = test(i, coords)
                    lam, vec = lowest_local(eps[ix], member, dom[ix], carry(VEC.get(pkey(coords)), ix), want_vec=True,
                                            sign_only=(mode == 'A'))
                else:
                    (lam, vec), ix = lams[j], ixs[j]
                if vec is not None:
                    NEWVEC[pkey(coords)] = (ix, vec)
                ntest += 1
                if lam >= 0:
                    continue
                if mode == 'A':
                    grown = True
                else:
                    kf = eps if key_field is None else key_field
                    flat = np.ravel_multi_index(coords, eps.shape)
                    key = int(flat[np.argmin(kf.reshape(-1)[flat])])
                    G[key] = G.get(key, 0.0) + (rate(prev, s) * np.sqrt(-lam) if prev is not None else 0.0)
                    grown = G[key] >= N
                if grown:
                    ndom += 1; dom[coords] = ndom
                    if fresh is not None:
                        fresh[coords] = True
        VEC = NEWVEC if k else {}
        prev = s
        if outs and s == outs[0]:
            res[outs.pop(0)] = dom.copy()
            if verbose:
                print(f'  step {s}: {ndom} domains, {ntest} eigen tests, {time.time() - t0:.0f}s', flush=True)
        if ckpt and (time.time() - tck > ckpt_every or ckpt_every <= 0) and si < len(steps) - 1:
            ra = sorted(res)
            np.savez_compressed(f'{ckpt}_step{si:04d}.npz', dom=dom, ndom=ndom, ntest=ntest, done=si,
                                steps=np.array(steps), gk=np.array(list(G), np.int64), gv=np.array(list(G.values())),
                                res_a=np.array(ra), **{f'res_{i}': res[a] for i, a in enumerate(ra)})
            tck = time.time()
            if verbose:
                print(f'  checkpoint {ckpt}_step{si:04d}.npz', flush=True)
        if verbose and si % 10 == 0:
            print(f'  step {s}: {ndom} domains, {ntest} eigen tests, {time.time() - t0:.0f}s', flush=True)
    if pool is not None:
        pool.shutdown()
    return res


def components_sign(cm, chi):
    """same-sign components of the condensed region (periodic), as lib.rs components"""
    out = []
    for m in (cm & (chi >= 0), cm & (chi < 0)):
        lab, k = label_periodic(m)
        out.append(np.bincount(lab.ravel(), minlength=k + 1)[1:])
    return np.concatenate(out)


def measured(eps, chi, deep=0.1):
    """symm's measure (lib.rs): deep pieces, condensed pieces, walls and domains in the condensed region"""
    dm = eps < -deep
    lab, k = label_periodic(dm)
    s2 = ndi.sum(chi * chi, lab, np.arange(1, k + 1)); se = ndi.sum(-eps, lab, np.arange(1, k + 1))
    sz = np.bincount(lab.ravel(), minlength=k + 1)[1:]
    cond = np.concatenate([[False], np.asarray(s2) > 0.25 * np.asarray(se)])
    cm = cond[lab]
    sgn = chi >= 0
    doms = components_sign(cm, chi)
    return dict(dm=dm, cm=cm, sgn=sgn, broken_frac=float((eps < 0).mean()), pieces=int((sz >= 8).sum()),
                pieces_cond=int(((sz >= 8) & cond[1:]).sum()), walls_cond=links(cm, sgn),
                domains_cond=int((doms >= 8).sum()), dom_sizes=doms[doms >= 8], piece_lab=lab, piece_cond=cond)


def compare(eps, chi, dom, dx, boxl, rs=(2, 3, 4), deep=0.1, frac=0.5):
    """predicted domains vs a saved field. Measured walls = sign-change links inside the condensed region (the
    wall_links_condensed of symm, i.e. what A/V counts). Settled sites = condensed and |chi| > frac sqrt(-eps)."""
    m = measured(eps, chi, deep)
    dm, cm, sgn = m['dm'], m['cm'], m['sgn']
    settled = cm & (np.abs(chi) > frac * np.sqrt(np.maximum(-eps, 0)))
    inm = dm & (dom > 0)
    nd = int(dom.max()) + 1
    w = settled & inm
    pos = np.bincount(dom[w], weights=sgn[w].astype(float), minlength=nd); tot = np.bincount(dom[w], minlength=nd)
    purity = float(np.maximum(pos, tot - pos)[1:].sum() / max(tot[1:].sum(), 1))
    maj = np.where(pos * 2 >= tot, 1, -1); dsett = tot >= 8
    bmask = np.zeros(dom.shape, bool); pl = {}
    for ax in range(3):
        d2 = np.roll(dom, -1, ax); pair = inm & np.roll(inm, -1, ax) & (dom != d2)
        bmask |= pair; bmask |= np.roll(pair, 1, ax)
        lo = np.minimum(dom[pair], d2[pair]).astype(np.int64); hi = np.maximum(dom[pair], d2[pair]).astype(np.int64)
        for kk in np.unique(lo * nd + hi):
            pl[int(kk)] = 1
    keys = np.array(list(pl), np.int64)
    if keys.size:
        A, B = keys // nd, keys % nd; okp = dsett[A] & dsett[B]
        opp = float((maj[A] != maj[B])[okp].mean()) if okp.any() else float('nan'); npairs = int(okp.sum())
    else:
        opp, npairs = float('nan'), 0
    pred_sizes = np.bincount(dom[inm], minlength=nd)[1:]
    pred_n = int((pred_sizes >= 8).sum())
    # pieces of the deep region holding a predicted domain (the quantity version B's N is calibrated on)
    lab = m['piece_lab']; psz = np.bincount(lab.ravel())
    has = np.zeros(psz.size, bool); has[np.unique(lab[inm])] = True; has[0] = False
    vb = m['broken_frac'] * boxl ** 3
    res = dict(purity=purity, opp_pairs=opp, n_pairs=npairs, pred_domains=pred_n, meas_domains=m['domains_cond'],
               pred_pieces=int((has & (psz >= 8)).sum()), meas_pieces_cond=m['pieces_cond'], meas_pieces=m['pieces'],
               pred_size=(vb / pred_n) ** (1 / 3) if pred_n else float('nan'),
               meas_size=(vb / m['domains_cond']) ** (1 / 3) if m['domains_cond'] else float('nan'),
               meas_walls=m['walls_cond'], broken_frac=m['broken_frac'], settled_frac=float(settled.sum() / max(cm.sum(), 1)))
    for r in rs:
        near = dilate_periodic(bmask, r)
        nw = aw = 0
        for ax in range(3):
            wl = cm & np.roll(cm, -1, ax) & (sgn != np.roll(sgn, -1, ax))
            aw += int(wl.sum()); nw += int((wl & near).sum())
        res[f'wall_near_r{r}'] = nw / max(aw, 1)
        res[f'base_r{r}'] = float((settled & near).sum() / max(settled.sum(), 1))
    return res, m


class DensityDumps:
    """1 + delta(x, a) from symm --dumpdens grids, linear in a between consecutive grids (as DensityBracket)."""
    def __init__(self, d, n):
        self.d, self.n, self.cache = d, n, {}
        rows = {}
        for line in open(os.path.join(d, 'dumps.txt')):
            if line.strip() and not line.startswith('#'):
                a, f = line.split()
                rows[float(a)] = f
        self.a = sorted(rows); self.f = [rows[a] for a in self.a]

    def grid(self, i):
        if i not in self.cache:
            if len(self.cache) >= 2:  # steps increase: keep only the most recent grids
                self.cache.pop(min(self.cache))
            self.cache[i] = np.fromfile(os.path.join(self.d, self.f[i]), dtype='<f4').reshape(self.n, self.n, self.n)
        return self.cache[i]

    def eps(self, a, a_star, cap):
        """eps(x, a) = clip((a_*/a)^3 ((1 - w) d0 + w d1) - 1, -1, cap), as Symmetron::eps_into"""
        i = int(np.searchsorted(self.a, a, side='right')) - 1
        assert 0 <= i < len(self.a), f'a = {a} before the first density grid ({self.a[0]})'
        if i == len(self.a) - 1:
            # outputs are a rounded to 6 digits (1.666667) while dumps.txt holds full precision (1.6666666666666667)
            assert abs(a - self.a[i]) <= max(1e-6, 1e-6 * self.a[i]), f'a = {a} after the last density grid ({self.a[i]})'
            i -= 1
        a0, a1 = self.a[i], self.a[i + 1]
        w = min((a - a0) / (a1 - a0), 1.0)  # within the tolerance past the last grid: use the last grid, no extrapolation
        d = (1.0 - w) * self.grid(i).astype(np.float64) + w * self.grid(i + 1).astype(np.float64)
        return np.clip((a_star / a) ** 3 * d - 1.0, -1.0, cap)

    def first_broken(self, a_star, cap):
        """first grid with a site at eps < 0, and whether the first grid is broken already"""
        for i, a in enumerate(self.a):
            if (a_star / a) ** 3 * float(self.grid(i).min()) - 1.0 < 0:
                return a, i == 0
        return self.a[-1], False


def a_grid(g, g_var, a_star, bg, a_end, da):
    """steps in a from just before the first broken site (the deepest site breaks first) to a_end"""
    gmin = float(g.min())
    f = lambda a: (a_star / a) ** 3 * np.exp(bg.growth(a) * gmin - 0.5 * bg.growth(a) ** 2 * g_var) - 1.0
    lo, hi = 0.05, a_end
    if f(hi) >= 0:
        return [a_end]
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if f(mid) >= 0 else (lo, mid)
    a0 = np.floor(lo / da) * da
    return [round(a, 6) for a in np.arange(a0, a_end - 1e-9, da)] + [a_end]


def main():
    faulthandler.enable()  # a C-level crash (run 5 lost 4 floods to exit 139) leaves a Python stack in the log
    p = argparse.ArgumentParser()
    for k, t, d in [('landscape', str, None), ('n', int, None), ('box', float, None), ('lc', float, 1.0),
                    ('zstar', float, -0.3), ('om', float, 0.315), ('cap', float, 30.0), ('mode', str, 'A'),
                    ('N', float, None), ('outs', str, '0'), ('fields', str, None), ('tag', str, None),
                    ('out', str, None), ('da', float, 0.005), ('workers', int, 1), ('cache', str, None),
                    ('ckpt', str, None), ('ckpt_every', float, 1800.0), ('resume', str, None),
                    ('density-dumps', str, None)]:
        p.add_argument('--' + k, type=t, default=d)
    o = p.parse_args()
    n = o.n; dx = o.box / n; bg = Background(o.om); a_star = 1 / (1 + o.zstar); mu2 = 1 / (2 * o.lc ** 2)
    zs = [float(z) for z in o.outs.split(',')]
    aout = [round(1 / (1 + z), 6) for z in zs]
    if o.density_dumps:
        dd = DensityDumps(o.density_dumps, n); g = None
        a0, early = dd.first_broken(a_star, o.cap)
        if early:
            print(f'# WARNING: sites are broken at the first density grid (a = {a0}); breaking before it is not seen',
                  flush=True)
        # steps on the lattice of multiples of da (as a_grid), so runs with different dump spacings step alike
        k0 = max(int(np.floor(a0 / o.da + 1e-9)), int(np.ceil(dd.a[0] / o.da - 1e-9)))
        steps = [round(k * o.da, 6) for k in range(k0, int(np.ceil(max(aout) / o.da)))]
        steps = sorted(set(a for a in steps if dd.a[0] <= a < max(aout)) | set(aout))
        eps_of = lambda a: (dx * dx * a * a * mu2) * dd.eps(a, a_star, o.cap)
    else:
        g = np.fromfile(o.landscape, dtype='<f4').reshape(n, n, n).astype(np.float64)  # [z, y, x]
        g_var = float(((g - g.mean()) ** 2).mean())
        steps = sorted(set(a_grid(g, g_var, a_star, bg, max(aout), o.da)) | set(aout))
        eps_of = lambda a: (dx * dx * a * a * mu2) * symm_eps(g, g_var, a, a_star, bg, o.cap)
    rate = lambda a0, a1: bg.deta(a0, a1) / dx
    cname = lambda z: f'{o.cache}/dom_{o.tag}_{o.mode}{"" if o.N is None else "_N" + str(o.N)}_z{z}.npy'
    t0 = time.time()
    if o.cache and all(os.path.exists(cname(z)) for z in zs):
        doms = {a: np.load(cname(z)) for z, a in zip(zs, aout)}  # prediction already made (landscape only)
        print(f'# {o.tag} mode {o.mode} N {o.N}: predictions from cache', flush=True)
    else:
        print(f'# {o.tag} mode {o.mode} N {o.N}: {len(steps)} steps a = {steps[0]} .. {steps[-1]}', flush=True)
        doms = flood_steps(eps_of, steps, aout, mode=o.mode, N=o.N, rate=rate, key_field=g, workers=o.workers,
                           verbose=True, ckpt=o.ckpt, ckpt_every=o.ckpt_every, resume=o.resume)
        if o.cache:
            os.makedirs(o.cache, exist_ok=True)
            for z, a in zip(zs, aout):
                np.save(cname(z), doms[a])
    tflood = time.time() - t0
    rows = []
    for z, a in zip(zs, aout):
        fz = '0' if z == 0 else f'{z:g}'  # symm writes the redshift with Rust's {} format: 0, -0.2, 0.25
        chi_f = f'{o.fields}/chi_{o.tag}_z{fz}.i8'; eps_f = f'{o.fields}/eps_{o.tag}_z{fz}.f32'
        if not os.path.exists(chi_f):
            print(f'  no field {chi_f}', flush=True); continue
        chi = np.fromfile(chi_f, dtype=np.int8).reshape(n, n, n).astype(np.float64) / 100
        eps = np.fromfile(eps_f, dtype='<f4').reshape(n, n, n).astype(np.float64)
        r, _ = compare(eps, chi, doms[a], dx, o.box)
        r.update(tag=o.tag, mode=o.mode, N=o.N, z=z, flood_s=round(tflood), n=n, box=o.box, lc=o.lc)
        rows.append(r)
        print('  ' + ', '.join(f'{k}={v:.4g}' if isinstance(v, float) else f'{k}={v}' for k, v in r.items()), flush=True)
    if o.out and rows:
        import csv
        keys = list(rows[0])
        new = not os.path.exists(o.out)
        with open(o.out, 'a', newline='') as f:
            wr = csv.DictWriter(f, keys)
            if new:
                wr.writeheader()
            wr.writerows(rows)


if __name__ == '__main__':
    main()
