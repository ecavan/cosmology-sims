"""Independent check of the boundary score (FIGURE_NOTES.md round 4). Written from the registered text only
(PREDICTIONS_24.md for B1, B2 and measured domains; PREDICTIONS_25.md for the score), without reading the pod
session's code. Landscapes: C seed 31 and A seed 31 (local reruns, rerun_s31.sh).
    python boundary_check.py --selftest
    python boundary_check.py C|A"""
import sys
import numpy as np
import style as S
import chance_baseline as cb
from common import label_periodic


def measured_domains(settled, sgn, minsize=8):
    """face-connected periodic same-sign regions of settled sites, >= minsize sites; labels 1.., 0 elsewhere"""
    out = np.zeros(settled.shape, np.int64); n = 0
    for s in (True, False):
        lab, k = label_periodic(settled & (sgn == s))
        sz = np.bincount(lab.ravel(), minlength=k + 1)
        keep = np.flatnonzero(sz >= minsize); keep = keep[keep > 0]
        remap = np.zeros(k + 1, np.int64); remap[keep] = np.arange(n + 1, n + 1 + keep.size); n += keep.size
        out = np.where(lab > 0, remap[lab], out)
    return out


def b1(eps):
    """connected components (face, periodic) of {eps < -0.1}"""
    return label_periodic(eps < -0.1)[0]


def b2(eps):
    """watershed basins by steepest descent over the 6 face neighbours (periodic; ties to the lower flat index), one
    basin per local minimum, no merging; labels kept on broken sites (eps < 0) only. Reading of the tie rule: each
    site points to the smallest (eps, flat index) among itself and its 6 neighbours; a minimum points to itself."""
    shp = eps.shape; idx = np.arange(eps.size).reshape(shp)
    best_v, best_i = eps.copy(), idx.copy()
    for ax in range(3):
        for sh in (1, -1):
            v, i = np.roll(eps, sh, ax), np.roll(idx, sh, ax)
            take = (v < best_v) | ((v == best_v) & (i < best_i))
            best_v = np.where(take, v, best_v); best_i = np.where(take, i, best_i)
    t = best_i.ravel()
    while True:                      # pointer jumping to each site's minimum
        t2 = t[t]
        if np.array_equal(t2, t):
            break
        t = t2
    _, lab = np.unique(t, return_inverse=True)
    lab = lab.reshape(shp) + 1
    return np.where(eps < 0, lab, 0)


def selftest():
    n = 16; x = np.arange(n)
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    def well(c):
        d = [np.minimum(abs(A - c_), n - abs(A - c_)) for A, c_ in zip((X, Y, Z), c)]
        return sum(dd ** 2 for dd in d)
    eps = np.minimum(well((4, 4, 4)), well((12, 12, 12) )) / 20.0 - 0.5
    l2 = b2(eps)
    assert len(np.unique(l2[l2 > 0])) == 2, np.unique(l2)
    assert l2[4, 4, 4] != l2[12, 12, 12] and l2[4, 4, 4] > 0
    assert (l2[eps >= 0] == 0).all()
    l1 = b1(eps); assert l1.max() == 2
    s = np.zeros((n, n, n), bool); s[0:2, 0, 0] = True; s[n - 1, 0, 0] = True    # 3 sites joined across the edge
    s[5:9, 5:7, 5] = True                                                         # 8 sites
    md = measured_domains(s, np.ones_like(s)); assert md.max() == 1 and (md > 0).sum() == 8
    # neighbour rules: domains 1 and 2 on a line in x, gap of broken sites between them
    n = 32; dom = np.zeros((n, n, n), np.int64); eps = np.ones((n, n, n))
    dom[5, 5, 0:3] = 1; dom[5, 5, 9:12] = 2          # 6 empty sites x 3..8 -> path of 7 steps
    eps[5, 5, 3:9] = -0.5
    P1, P2, _ = neighbour_pairs(dom, eps); assert P1 == set() and P2 == {(1, 2)}, (P1, P2)
    eps[5, 5, 3:9] = 0.5                              # unbroken gap: no path
    assert neighbour_pairs(dom, eps)[2] == set()
    dom[5, 5, 9:12] = 0; dom[5, 5, 10:13] = 2; eps[5, 5, 3:10] = -0.5   # 7 gap sites -> 8 steps: still a pair
    assert neighbour_pairs(dom, eps)[1] == {(1, 2)}
    dom[5, 5, 10:13] = 0; dom[5, 5, 11:14] = 2; eps[5, 5, 3:11] = -0.5  # 8 gap sites -> 9 steps: not a pair
    assert neighbour_pairs(dom, eps)[2] == set()
    dom[5, 5, 11:14] = 0; dom[5, 5, 9:12] = 2; eps[5, 5, 3:9] = -0.5; dom[5, 5, 6] = 3   # third domain blocks
    P1, P2, _ = neighbour_pairs(dom, eps); assert (1, 2) not in P2, P2
    dom[:] = 0; dom[5, 5, n - 1] = 1; dom[5, 5, 1] = 2   # L1 distance 2 across the periodic edge
    assert neighbour_pairs(dom, np.ones((n, n, n)))[0] == {(1, 2)}
    dom[:] = 0; dom[5, 5, n - 1] = 1; dom[5, 6, 0] = 2   # diagonal: L1 2
    assert neighbour_pairs(dom, np.ones((n, n, n)))[0] == {(1, 2)}
    dom[:] = 0; dom[5, 5, 0] = 1; dom[5, 6, 2] = 2       # L1 3, no gap: not a pair
    assert neighbour_pairs(dom, np.ones((n, n, n)))[2] == set()
    # majority: tie to the smaller label; none
    mj = majorities(np.array([1, 1, 1, 1, 2, 2]), np.array([7, 3, 7, 3, 0, 0]))
    assert mj[1] == 3 and mj[2] == -1
    # shares on a hand case: pairs (1,2) opp, (1,3) same, (2,3) opp; majorities 5, 5, 6
    so, ss, no, ns, ne = shares(np.array([[1, 2], [1, 3], [2, 3]]), np.array([0, 1, 0, 1], bool), np.array([-1, 5, 6, 5]))
    assert (so, ss, no, ns, ne) == (1.0, 1.0, 2, 1, 0)
    # roll direction: P_o[x] = P[x - o] equals np.roll(P, o, axis=(0, 1, 2))
    rng = np.random.default_rng(0); Pm = rng.integers(0, 9, (8, 8, 8)); o = (3, 5, 1)
    zz, yy, xx = np.indices(Pm.shape)
    assert np.array_equal(Pm[(zz - o[0]) % 8, (yy - o[1]) % 8, (xx - o[2]) % 8], np.roll(Pm, o, axis=(0, 1, 2)))
    print("selftest ok")


# ---- PREDICTIONS_25 item 2, written from its text --------------------------------------------------------------------
def settled_from_text(eps, chi):
    """steps 1-4 of PREDICTIONS_25 "Settled sites" (checked against chance_baseline.parts below)"""
    D = eps < -0.1
    lab, k = label_periodic(D)
    s2 = np.bincount(lab.ravel(), weights=(chi * chi).ravel(), minlength=k + 1)
    se = np.bincount(lab.ravel(), weights=(-eps).ravel(), minlength=k + 1)
    cond = s2 > 0.25 * se; cond[0] = False
    C = cond[lab]
    return C & (np.abs(chi) > 0.5 * np.sqrt(np.maximum(-eps, 0)))


def nbrs(fl, n):
    """the 6 periodic face neighbours of flat indices fl (order [z, y, x])"""
    z, y, x = fl // (n * n), (fl // n) % n, fl % n
    out = []
    for dz, dy, dx in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
        out.append(((z + dz) % n) * n * n + ((y + dy) % n) * n + (x + dx) % n)
    return np.concatenate(out)


def neighbour_pairs(dom, eps):
    """rule (i): L1 distance <= 2 (all 24 offsets with 1 <= |o|_1 <= 2); rule (ii): R = a, 7 times R |= dil(R) & G,
    b reached if dil(R) meets b. Returns (set of unordered pairs from (i), from (ii), union)."""
    n = dom.shape[0]
    offs = set()
    for a_ in range(3):
        for s in (1, -1, 2, -2):
            o = [0, 0, 0]; o[a_] = s; offs.add(tuple(o))
    for a_ in range(3):
        for b_ in range(a_ + 1, 3):
            for s in (1, -1):
                for t in (1, -1):
                    o = [0, 0, 0]; o[a_] = s; o[b_] = t; offs.add(tuple(o))
    assert len(offs) == 24
    P1 = set()
    for o in offs:
        r = np.roll(dom, o, axis=(0, 1, 2))
        m = (dom > 0) & (r > 0) & (dom != r)
        u = np.unique(np.minimum(dom[m], r[m]).astype(np.int64) * (1 << 32) + np.maximum(dom[m], r[m]))
        P1.update((int(k >> 32), int(k & 0xFFFFFFFF)) for k in u)
    G = ((eps < 0) & (dom == 0)).ravel(); fd = dom.ravel()
    order = np.argsort(fd, kind="stable"); cnt = np.bincount(fd, minlength=int(fd.max()) + 1)
    starts = np.concatenate([[0], np.cumsum(cnt)])
    P2 = set()
    for a in range(1, fd.max() + 1):
        sites = order[starts[a]:starts[a + 1]]
        visited = np.zeros(0, np.int64); frontier = sites
        for _ in range(7):
            nb = np.unique(nbrs(frontier, n)); nb = nb[G[nb]]
            nb = np.setdiff1d(nb, visited, assume_unique=True)
            if nb.size == 0:
                break
            visited = np.union1d(visited, nb); frontier = nb
        R = np.concatenate([sites, visited])
        hit = np.unique(fd[np.unique(nbrs(R, n))])
        P2.update((min(a, int(b)), max(a, int(b))) for b in hit if b > 0 and b != a)
    return P1, P2, P1 | P2


def majorities(dom_sites_d, labels):
    """majority label per domain among its sites with label > 0; ties to the smallest label; -1 = none"""
    nd = int(dom_sites_d.max()) + 1
    m = labels > 0
    d, p = dom_sites_d[m].astype(np.int64), labels[m].astype(np.int64)
    maj = np.full(nd, -1, np.int64)
    if d.size == 0:
        return maj
    key, c = np.unique(d * (1 << 32) + p, return_counts=True)
    kd, kp = key >> 32, key & 0xFFFFFFFF
    o = np.lexsort((kp, -c, kd))                  # by domain, then count desc, then label asc
    kd, kp = kd[o], kp[o]
    first = np.r_[True, kd[1:] != kd[:-1]]
    maj[kd[first]] = kp[first]
    return maj


def shares(pairs, dsign, maj):
    a, b = pairs[:, 0], pairs[:, 1]
    inc = (maj[a] >= 0) & (maj[b] >= 0)
    opp = dsign[a] != dsign[b]
    no, ns = int((inc & opp).sum()), int((inc & ~opp).sum())
    diff = maj[a] != maj[b]
    so = (diff & inc & opp).sum() / no if no else float("nan")
    ss = (~diff & inc & ~opp).sum() / ns if ns else float("nan")
    return so, ss, no, ns, int((~inc).sum())


SETS = {"C": ("lc1_rs1_box128_l31", "n256_box128_lc1_zs-0.3_l31_noise0", "-0.013", 1.0, 128.0),
        "A": ("lc2_rs2_box256_l31", "n256_box256_lc2_zs-0.3_l31_noise0", "-0.117", 2.0, 256.0)}


def main(s):
    import math, zlib
    tag, ft, z, lc, box = SETS[s]; n = S.N
    eps, chi = S.fields(f"{S.RUNS}/fields/{tag}", ft, z)
    eps = eps.astype(np.float64); chi = chi.astype(np.float64)
    m, settled = cb.parts(eps, chi)
    st2 = settled_from_text(eps, chi)
    assert np.array_equal(settled, st2), "settled sites: text and chance_baseline.parts differ"
    sgn = chi >= 0
    assert np.array_equal(sgn, m["sgn"]), "site sign differs from parts"
    dom = measured_domains(settled, sgn)
    nd = int(dom.max())
    fd = dom.ravel(); sites = np.flatnonzero(fd); dsite = fd[sites]
    dsign = np.zeros(nd + 1, bool); dsign[dsite] = sgn.ravel()[sites]
    P1, P2, P = neighbour_pairs(dom, eps)
    pairs = np.array(sorted(P), np.int64)
    flood = np.load(f"{S.RUNS}/cache/{tag}/dom_{ft}_A_z{float(z)}.npy")
    maps = {"flood": flood, "B1": b1(eps), "B2": b2(eps)}
    mc = math.ceil(8 * lc / (box / n) - 1e-9)
    offs = cb.offsets(n, mc, 200, zlib.crc32(f"{s},31,{z}".encode()))
    zz, yy, xx = sites // (n * n), (sites // n) % n, sites % n
    print(f"{s} seed 31 z {z}: measured domains {nd}; neighbour pairs {len(P)} (rule i {len(P1)}, rule ii {len(P2)}, "
          f"both {len(P1 & P2)}); opposite-sign {int((dsign[pairs[:, 0]] != dsign[pairs[:, 1]]).sum())}, "
          f"same-sign {int((dsign[pairs[:, 0]] == dsign[pairs[:, 1]]).sum())}; mc {mc}; offsets[0] {offs[0]}")
    for name, Pm in maps.items():
        so, ss, no, ns, ne = shares(pairs, dsign, majorities(dsite, Pm.ravel()[sites]))
        raw = (so + ss) / 2 - 0.5
        ch = []
        for o in offs:          # P_o[x] = P[x - o]
            lab = Pm[(zz - o[0]) % n, (yy - o[1]) % n, (xx - o[2]) % n]
            so_, ss_, *_ = shares(pairs, dsign, majorities(dsite, lab))
            ba = (so_ + ss_) / 2
            if np.isfinite(ba):
                ch.append(ba - 0.5)
        chance = float(np.mean(ch))
        print(f"  {name}: s_opp {so:.12g}  s_same {ss:.12g}  score {raw - chance:.12g}  | raw {raw:.12g}  chance "
              f"{chance:.12g} (defined offsets {len(ch)}/200); pairs opposite {no}, same {ns}, excluded {ne}; "
              f"labels {int(Pm.max())}")


if __name__ == "__main__":
    if sys.argv[1] == "--selftest":
        selftest(); sys.exit()
    main(sys.argv[1])
