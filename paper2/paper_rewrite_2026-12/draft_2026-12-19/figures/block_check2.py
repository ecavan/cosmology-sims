# Redacted copy: machine names, IP addresses and home paths replaced (2 lines). sha256 of the original: 3339e9b7f4e405909ff6df27bfea9747ce9841ad3cd78971ad96de55e68877bd
"""FU28 Part C block check for any setting and seed (FIGURE_NOTES.md round 9). Same block, ARI and chance code as
block_check.py (eb99fc6), imported unchanged; only the inputs differ, because the Part C landscapes keep no eps field:
  - setting and seed are arguments; the chance key is crc32("<setting>,<seed>,<z>") (PREDICTIONS_28: label and z of the
    committed X3 chance CSV row of that setting), mc = ceil(8 L_C / dx);
  - files are verified (size and sha256) against r256ae/C/manifest_*.txt and manifest_maps_*.txt (the lines of
    /kept/<setting>/l<seed>/);
  - flood, B1 and B2 are the maps the Part C driver saved in <kept>/maps/ (not rebuilt here: no eps is kept).
    python block_check2.py --selftest
    python block_check2.py verify <setting> <seed> <kept dir>
    python block_check2.py run <setting> <seed> <kept dir>"""
import sys, os, glob, math, zlib, hashlib, tempfile
import numpy as np
from block_check import blocks, ari_skill, load, selftest as selftest_v1, N, NR, MIN_SETTLED

SETTINGS = {"S": (0.5, 64, "0.1"), "C": (1.0, 128, "-0.013"), "A": (2.0, 256, "-0.117"), "L": (4.0, 512, "-0.2")}
HERE = os.path.dirname(os.path.abspath(__file__))
MANDIR = os.path.join(HERE, "../../../results/pm_recipe/r256ae/C")


def manifest(s, seed, mandir=MANDIR):
    """{path relative to the kept dir: (size, sha256)} for /kept/<s>/l<seed>/ from every manifest*.txt in mandir"""
    key = f"/kept/{s}/l{seed}/"; want = {}
    for m in sorted(glob.glob(os.path.join(mandir, "manifest*.txt"))):
        for line in open(m):
            p = line.split()
            if len(p) == 3 and key in p[0]:
                want[p[0].split(key, 1)[1]] = (int(p[1]), p[2])
    return want


def verify(s, seed, kept, mandir=MANDIR):
    want = manifest(s, seed, mandir)
    need = [f"sign_n{k}.i8" for k in range(NR)] + [f"settled_n{k}.bits" for k in range(NR)] + list(map_files(s, seed).values())
    miss = [f for f in need if f not in want]
    assert not miss, f"not in the manifests: {miss}"
    for f in need:
        b = open(os.path.join(kept, f), "rb").read()
        assert len(b) == want[f][0] and hashlib.sha256(b).hexdigest() == want[f][1], f
    print(f"verify: {len(need)}/{len(need)} files match the manifests (size and sha256); {len(want)} manifest lines for "
          f"{s}/l{seed}")


def map_files(s, seed):
    lc, box, z = SETTINGS[s]
    return {"flood": f"maps/dom_n256_box{box}_lc{lc:g}_zs-0.3_l{seed}_noise0_A_z{float(z)}.npy",
            "B1": "maps/B1.npy", "B2": "maps/B2.npy"}


def run(s, seed, kept):
    import chance_baseline as cb
    lc, box, z = SETTINGS[s]
    sg, ns = load(kept)
    lab, sz = blocks(sg, ns)
    tot = sz.sum()
    print(f"{s} seed {seed} z {z}: reliably settled sites {int(tot)} (settled in >= {MIN_SETTLED}/{NR}); blocks {sz.size}; "
          f"share largest 1 {sz[:1].sum() / tot:.12g}, 3 {sz[:3].sum() / tot:.12g}, 10 {sz[:10].sum() / tot:.12g}; "
          f"sizes of the 10 largest {sz[:10].tolist()}", flush=True)
    mc = math.ceil(8 * lc / (box / N))
    offs = cb.offsets(N, mc, 200, zlib.crc32(f"{s},{seed},{z}".encode()))
    print(f"  mc {mc}; offsets[0] {offs[0]}", flush=True)
    for name, f in map_files(s, seed).items():
        P = np.load(os.path.join(kept, f))
        assert P.shape == (N, N, N), (name, P.shape)
        a, c, sk, nd, nsit, nl = ari_skill(lab, P, offs)
        print(f"  {name}: ARI {a:.12g}  ARI skill {sk:.12g} | chance {c:.12g} (defined offsets {nd}/200); "
              f"sites {nsit}; labels on sites {nl}", flush=True)


def selftest():
    selftest_v1()
    with tempfile.TemporaryDirectory() as d:
        kept = os.path.join(d, "kept"); os.makedirs(os.path.join(kept, "maps"))
        lines = []
        files = [f"sign_n{k}.i8" for k in range(NR)] + [f"settled_n{k}.bits" for k in range(NR)] + list(map_files("L", 302).values())
        for i, f in enumerate(files):
            b = bytes([i % 256]) * 8
            open(os.path.join(kept, f), "wb").write(b)
            lines.append(f"~/runs_p2/pm28/kept/L/l302/{f} {len(b)} {hashlib.sha256(b).hexdigest()}")
        lines.append(f"~/runs_p2/pm28/kept/L/l3020/{files[0]} 8 {'0' * 64}")   # another landscape: must be ignored
        open(os.path.join(d, "manifest_9.txt"), "w").write("\n".join(lines) + "\n")
        verify("L", 302, kept, d)
        open(os.path.join(kept, files[0]), "wb").write(b"\x01" * 8)            # corrupt one file: must fail
        try:
            verify("L", 302, kept, d); raise SystemExit("verify missed a corrupted file")
        except AssertionError:
            pass
    assert map_files("S", 301)["flood"] == "maps/dom_n256_box64_lc0.5_zs-0.3_l301_noise0_A_z0.1.npy"
    assert all(math.ceil(8 * lc / (box / N)) == 16 for lc, box, _ in SETTINGS.values())
    print("selftest2 ok")


if __name__ == "__main__":
    if sys.argv[1] == "--selftest":
        selftest()
    elif sys.argv[1] == "verify":
        verify(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    else:
        run(sys.argv[2], int(sys.argv[3]), sys.argv[4])
