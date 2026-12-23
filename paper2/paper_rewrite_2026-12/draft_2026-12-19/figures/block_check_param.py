# Redacted copy: machine names, IP addresses and home paths replaced (2 lines). sha256 of the original: 9f408a7f46ab9c57b63ea9e5ad93111bbc929607314ac905fc219520aebd8beb
"""FU28 block check with every input an argument (Eli's ruling, round 10). Same logic as block_check.py at eb99fc6:
blocks, ari_skill, load from block_check.py and b1, b2 from boundary_check.py, imported unchanged; B1 and B2 are
rebuilt from the eps field, flood is the given map; chance key crc32("<label>,<seed>,<z>"), mc = ceil(8 L_C / dx).
Output lines are formatted exactly as block_check.py's, so for C seed 31 they are byte-identical to its output.

    python block_check_param.py selftest
    python block_check_param.py verify  --setting S --seed 301 --kept DIR --manifest M1 [M2 ...]
    python block_check_param.py run     --setting S --seed 301 --z 0.1 --lc 0.5 --box 64 --kept DIR --eps EPS.f32 --flood DOM.npy
    python block_check_param.py test-c31 --kept DIR --eps EPS.f32 --flood DOM.npy --expect block_check_C31.txt
        (runs C seed 31 and checks every result line equals the committed eb99fc6 output byte for byte)"""
import sys, os, math, zlib, hashlib, argparse, io, contextlib, tempfile
import numpy as np
from block_check import blocks, ari_skill, load, N, NR, MIN_SETTLED
from boundary_check import b1, b2


def manifest(setting, seed, paths):
    key = f"/kept/{setting}/l{seed}/"; want = {}
    for m in paths:
        for line in open(m):
            p = line.split()
            if len(p) == 3 and key in p[0]:
                want[p[0].split(key, 1)[1]] = (int(p[1]), p[2])
    return want


def verify(setting, seed, kept, paths):
    want = manifest(setting, seed, paths)
    need = [f"sign_n{k}.i8" for k in range(NR)] + [f"settled_n{k}.bits" for k in range(NR)]
    miss = [f for f in need if f not in want]
    assert not miss, f"not in the manifests: {miss}"
    for f in need:
        b = open(os.path.join(kept, f), "rb").read()
        assert len(b) == want[f][0] and hashlib.sha256(b).hexdigest() == want[f][1], f
    print(f"verify: {len(need)}/{len(need)} files match the manifests (size and sha256)")


def run(setting, seed, z, lc, box, kept, eps_path, flood_path, label=None):
    import chance_baseline as cb
    label = label or setting
    sg, ns = load(kept)
    lab, sz = blocks(sg, ns)
    tot = sz.sum()
    print(f"{setting} seed {seed} z {z}: reliably settled sites {int(tot)} (settled in >= {MIN_SETTLED}/{NR}); blocks {sz.size}; "
          f"share largest 1 {sz[:1].sum() / tot:.12g}, 3 {sz[:3].sum() / tot:.12g}, 10 {sz[:10].sum() / tot:.12g}; "
          f"sizes of the 10 largest {sz[:10].tolist()}", flush=True)
    eps = np.fromfile(eps_path, "<f4").reshape(N, N, N).astype(np.float64)     # as style.fields
    mc = math.ceil(8 * lc / (box / N))
    offs = cb.offsets(N, mc, 200, zlib.crc32(f"{label},{seed},{z}".encode()))
    flood = np.load(flood_path)
    for name, P in (("flood", flood), ("B1", b1(eps)), ("B2", b2(eps))):
        a, c, sk, nd, nsit, nl = ari_skill(lab, P, offs)
        print(f"  {name}: ARI {a:.12g}  ARI skill {sk:.12g} | chance {c:.12g} (defined offsets {nd}/200); "
              f"sites {nsit}; labels on sites {nl}", flush=True)


def result_lines(text):
    return [l for l in text.splitlines() if " seed " in l and ": reliably settled" in l or l.startswith("  flood:")
            or l.startswith("  B1:") or l.startswith("  B2:")]


def selftest(workdir=None):
    """1. block_check's own selftest; 2. on a synthetic 256^3 landscape, run() prints exactly what block_check.main
    prints for C seed 31 (byte for byte); 3. manifest parsing and a corrupted file."""
    import block_check as v1
    import style as S
    v1.selftest()
    rng = np.random.default_rng(7)
    with tempfile.TemporaryDirectory(dir=workdir) as d:
        tag, ft, z = "lc1_rs1_box128_l31", "n256_box128_lc1_zs-0.3_l31_noise0", "-0.013"
        kept = os.path.join(d, "kept"); os.makedirs(kept)
        fdir = os.path.join(d, "fields", tag); cdir = os.path.join(d, "cache", tag); os.makedirs(fdir); os.makedirs(cdir)
        settled = np.zeros(N ** 3, bool); settled[:: 997] = True                 # ~17k eligible sites: fast
        base = np.where(np.arange(N ** 3) % 2 == 0, 1, -1).astype(np.int8)
        for k in range(NR):
            sg = base.copy(); sg[rng.integers(0, N ** 3, 4000)] *= -1
            sg.tofile(os.path.join(kept, f"sign_n{k}.i8"))
            np.packbits(settled).tofile(os.path.join(kept, f"settled_n{k}.bits"))
        eps = rng.normal(0, 1, N ** 3).astype("<f4"); eps.tofile(os.path.join(fdir, f"eps_{ft}_z{z}.f32"))
        np.zeros(N ** 3, np.int8).tofile(os.path.join(fdir, f"chi_{ft}_z{z}.i8"))
        flood = (np.arange(N ** 3) // (N ** 3 // 7) + 1).astype(np.int64).reshape(N, N, N)
        np.save(os.path.join(cdir, f"dom_{ft}_A_z{float(z)}.npy"), flood)
        old = S.RUNS; S.RUNS = d
        try:
            o1, o2 = io.StringIO(), io.StringIO()
            with contextlib.redirect_stdout(o1):
                v1.main("C", kept)
            with contextlib.redirect_stdout(o2):
                run("C", 31, z, 1.0, 128.0, kept, os.path.join(fdir, f"eps_{ft}_z{z}.f32"),
                    os.path.join(cdir, f"dom_{ft}_A_z{float(z)}.npy"))
        finally:
            S.RUNS = old
        assert o1.getvalue() == o2.getvalue(), "run() output differs from block_check.main"
        lines = [f"~/runs_p2/pm28/kept/C/l31/{f} {os.path.getsize(os.path.join(kept, f))} "
                 f"{hashlib.sha256(open(os.path.join(kept, f), 'rb').read()).hexdigest()}"
                 for f in sorted(os.listdir(kept))]
        lines.append(f"~/runs_p2/pm28/kept/C/l310/sign_n0.i8 1 {'0' * 64}")
        man = os.path.join(d, "manifest_9.txt"); open(man, "w").write("\n".join(lines) + "\n")
        verify("C", 31, kept, [man])
        open(os.path.join(kept, "sign_n0.i8"), "r+b").write(b"\x07")
        try:
            verify("C", 31, kept, [man]); raise SystemExit("verify missed a corrupted file")
        except AssertionError:
            pass
    print("selftest_param ok (output byte-identical to block_check.main on a synthetic landscape)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["selftest", "verify", "run", "test-c31"])
    for a in ("setting", "kept", "eps", "flood", "label", "z", "expect", "workdir"):
        ap.add_argument("--" + a)
    ap.add_argument("--seed", type=int); ap.add_argument("--lc", type=float); ap.add_argument("--box", type=float)
    ap.add_argument("--manifest", nargs="+")
    a = ap.parse_args()
    if a.cmd == "selftest":
        selftest(a.workdir)
    elif a.cmd == "verify":
        verify(a.setting, a.seed, a.kept, a.manifest)
    elif a.cmd == "run":
        run(a.setting, a.seed, a.z, a.lc, a.box, a.kept, a.eps, a.flood, a.label)
    else:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            run("C", 31, "-0.013", 1.0, 128.0, a.kept, a.eps, a.flood)
        got, want = result_lines(buf.getvalue()), result_lines(open(a.expect).read())
        print(buf.getvalue(), end="")
        assert len(want) == 4 and got == want, "C31 output differs from the committed eb99fc6 output"
        print("test-c31: 4/4 result lines byte-identical to", a.expect)


if __name__ == "__main__":
    main()
