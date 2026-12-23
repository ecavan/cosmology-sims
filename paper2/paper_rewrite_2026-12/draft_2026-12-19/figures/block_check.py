"""Independent check of FU28 Part E blocks (FIGURE_NOTES.md round 8). Written from the text of PREDICTIONS_28.md
("Block", Part E (a), (b)) only, without reading the pod session's code (analysis28e.py or later). B1, B2 and ARI are
mine (boundary_check.py, xdomain_check.py). Landscape: C seed 31 only; kept FU27 files pulled to KEPT (sha256 checked
against r256ad/manifest_2.txt by verify()).
    python block_check.py --selftest
    python block_check.py verify <kept dir>
    python block_check.py C <kept dir>"""
import sys, os, math, zlib, hashlib
import numpy as np
from boundary_check import b1, b2, SETS
from xdomain_check import ari

N, NR, MIN_SETTLED = 256, 32, 28


def load(kept, nr=NR, n=N):
    """sign (nr, n^3) int8 and settled count per site"""
    sg = np.empty((nr, n ** 3), np.int8); ns = np.zeros(n ** 3, np.int16)
    for k in range(nr):
        sg[k] = np.fromfile(f"{kept}/sign_n{k}.i8", np.int8)
        ns += np.unpackbits(np.fromfile(f"{kept}/settled_n{k}.bits", np.uint8))[:n ** 3].astype(np.int16)
    return sg, ns


def blocks(sg, ns, min_settled=MIN_SETTLED):
    """block label per site (0 = not reliably settled): reliably settled = settled in >= min_settled runs; block =
    identical sign vectors over all runs (values -1, 0, +1, every run). Labels 1.. by decreasing size."""
    el = np.flatnonzero(ns >= min_settled)
    key = np.zeros(el.size, np.int64)
    for k in range(sg.shape[0]):                   # base-3 code of the vector: exact for <= 39 runs
        key = key * 3 + (sg[k, el].astype(np.int64) + 1)
    u, inv, cnt = np.unique(key, return_inverse=True, return_counts=True)
    order = np.argsort(-cnt, kind="stable"); rank = np.empty_like(order); rank[order] = np.arange(1, u.size + 1)
    lab = np.zeros(sg.shape[1], np.int64); lab[el] = rank[inv]
    return lab, np.sort(cnt)[::-1]


def ari_skill(lab, P, offs, n=N):
    """sites: reliably settled sites with P > 0; ARI of P against blocks; chance: mean ARI over np.roll(P, o) on the
    same sites (a rolled-in 0 is one cluster), undefined offsets left out; skill = (ARI - chance)/(1 - chance)"""
    Pf = P.ravel(); sites = np.flatnonzero((lab > 0) & (Pf > 0)); t = lab[sites]
    a = ari(t, Pf[sites])
    zz, yy, xx = sites // (n * n), (sites // n) % n, sites % n
    ch = [v for o in offs if np.isfinite(v := ari(t, P[(zz - o[0]) % n, (yy - o[1]) % n, (xx - o[2]) % n]))]
    c = float(np.mean(ch))
    return a, c, (a - c) / (1 - c), len(ch), sites.size, np.unique(Pf[sites]).size


def selftest():
    n, nr = 4, 5
    sg = np.ones((nr, n ** 3), np.int8); ns = np.full(n ** 3, nr, np.int16)
    sg[:, :10] = np.array([1, -1, 1, -1, 1])[:, None]       # block of 10
    sg[:, 10:13] = np.array([1, -1, 1, -1, 0])[:, None]     # differs only by a 0 entry: own block of 3
    sg[2, 13] = -1                                          # single-site block
    ns[60:] = 3                                             # 4 sites not reliably settled (min 4 of 5 here)
    lab, sz = blocks(sg, ns, min_settled=4)
    assert (lab[60:] == 0).all() and lab[:60].min() == 1
    assert list(sz) == [46, 10, 3, 1], sz                    # 60 - 10 - 3 - 1 = 46 all-plus
    assert len(set(lab[:10])) == 1 and lab[0] != lab[10] and lab[13] not in (lab[0], lab[10], lab[14])
    # a vector differing in an unsettled run still splits the block (vectors are taken in every run)
    ns2 = ns.copy(); sg2 = sg.copy(); sg2[4, 20] = -1
    assert blocks(sg2, ns2, 4)[1].size == 5
    import chance_baseline as cb
    m = 16; lab3 = np.zeros(m ** 3, np.int64); lab3[: m ** 3 // 2] = 1; lab3[m ** 3 // 2:] = 2
    a, c, sk, nd, ns_, nl = ari_skill(lab3, lab3.reshape(m, m, m).copy(), cb.offsets(m, 2, 20, 5), n=m)
    assert a == 1.0 and sk == 1.0 and nd == 20 and ns_ == m ** 3 and nl == 2
    print("selftest ok")


def verify(kept):
    man = os.path.join(os.path.dirname(__file__), "../../../results/pm_recipe/r256ad/manifest_2.txt")
    want = {}
    for line in open(man):
        p, sz, h = line.split()
        if "/kept/C/l31/" in p:
            want[os.path.basename(p)] = (int(sz), h)
    assert len(want) == 2 * NR, len(want)
    for f, (sz, h) in sorted(want.items()):
        b = open(f"{kept}/{f}", "rb").read()
        assert len(b) == sz and hashlib.sha256(b).hexdigest() == h, f
    print(f"verify: {len(want)}/{len(want)} files match manifest_2.txt (size and sha256)")


def main(s, kept):
    import style as S
    import chance_baseline as cb
    tag, ft, z, lc, box = SETS[s]
    sg, ns = load(kept)
    lab, sz = blocks(sg, ns)
    tot = sz.sum()
    print(f"{s} seed 31 z {z}: reliably settled sites {int(tot)} (settled in >= {MIN_SETTLED}/{NR}); blocks {sz.size}; "
          f"share largest 1 {sz[:1].sum() / tot:.12g}, 3 {sz[:3].sum() / tot:.12g}, 10 {sz[:10].sum() / tot:.12g}; "
          f"sizes of the 10 largest {sz[:10].tolist()}", flush=True)
    eps, _ = S.fields(f"{S.RUNS}/fields/{tag}", ft, z)
    mc = math.ceil(8 * lc / (box / N))
    offs = cb.offsets(N, mc, 200, zlib.crc32(f"{s},31,{z}".encode()))
    flood = np.load(f"{S.RUNS}/cache/{tag}/dom_{ft}_A_z{float(z)}.npy")
    for name, P in (("flood", flood), ("B1", b1(eps)), ("B2", b2(eps))):
        a, c, sk, nd, nsit, nl = ari_skill(lab, P, offs)
        print(f"  {name}: ARI {a:.12g}  ARI skill {sk:.12g} | chance {c:.12g} (defined offsets {nd}/200); "
              f"sites {nsit}; labels on sites {nl}", flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "--selftest":
        selftest()
    elif sys.argv[1] == "verify":
        verify(sys.argv[2])
    else:
        main(sys.argv[1], sys.argv[2])
