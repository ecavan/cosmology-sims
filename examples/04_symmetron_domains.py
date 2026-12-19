"""Paper 2's domain predictor, end to end at 64^3 (96 Mpc/h box, L_C = R_s = 2 Mpc/h, z_* = -0.3; under a minute).
Linear density (make_density.py) -> symmetron field on the PM density (kz3d's `symm`, from `cargo build --release -p kz3d`)
-> flood-fill prediction of the domains from the density grids alone (flood_symm.py, mode A) -> purity, chance purity
from 200 periodic shifts and skill (chance_baseline.py). Prints the skill; run files go to a temporary folder.
See docs/symmetron_domains.md.
A box this small holds two or three condensed pieces; in many seeds one sign covers them all and the skill is undefined
(chance purity 1). Seed 2 has both signs. One small landscape is a demonstration, not a measurement: the paper's numbers
are means over landscapes at 256^3 with dx = L_C / 2 (here dx = 0.75 L_C, the coarsest symm accepts)."""
import math, os, subprocess, sys, tempfile, zlib
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
SYMM, P2 = os.path.join(ROOT, "target", "release", "symm"), os.path.join(ROOT, "paper2", "python")
sys.path.insert(0, os.path.join(P2, "walls"))
import chance_baseline as cb  # noqa: E402

n, box, lc, rs, seed, z = 64, 96, 2, 2, 2, -0.117
tag = f"n{n}_box{box}_lc{lc}_zs-0.3_l{seed}_noise0"
with tempfile.TemporaryDirectory() as d:
    run = lambda *a: subprocess.run([str(x) for x in a], check=True, stdout=subprocess.DEVNULL)
    run(sys.executable, f"{P2}/walls/make_density.py", "--n", n, "--box", box, "--seed", seed, "--smooth", 0,
        "--out", f"{d}/glin.f32")
    run(SYMM, "--n", n, "--np", n, "--box", box, "--lc", lc, "--zstar", -0.3, "--lseed", seed, "--noise", 0,
        "--cap", 30, "--density", "pm", "--deconv", 2, "--pmsteps", 60, "--outs", f"0,{z}", "--smooth", rs,
        "--threads", 1, "--glin", f"{d}/glin.f32", "--save", f"{d}/fields", "--dumpdens", f"{d}/dumps",
        "--dumpfrom", 0.6, "--dumpevery", 4)
    # crates/cli also has a binary called symm (without --dumpdens); the last cargo build decides which one is here
    assert os.path.exists(f"{d}/dumps/dumps.txt"), "target/release/symm is not kz3d's: run cargo build --release -p kz3d"
    run(sys.executable, f"{P2}/flood/flood_symm.py", "--density-dumps", f"{d}/dumps", "--n", n, "--box", box,
        "--lc", lc, "--zstar", -0.3, "--cap", 30, "--mode", "A", f"--outs={z}", "--fields", f"{d}/fields",
        "--tag", tag, "--cache", f"{d}/cache")
    eps = np.fromfile(f"{d}/fields/eps_{tag}_z{z}.f32", "<f4").reshape(n, n, n).astype(np.float64)
    chi = np.fromfile(f"{d}/fields/chi_{tag}_z{z}.i8", np.int8).reshape(n, n, n).astype(np.float64) / 100
    dom = np.load(f"{d}/cache/dom_{tag}_A_z{z}.npy")
m, settled = cb.parts(eps, chi)
p = cb.purity(m["dm"], settled, m["sgn"], dom)
offs = cb.offsets(n, math.ceil(8 * lc / (box / n)), 200, zlib.crc32(f"example,{seed},{z}".encode()))
pc, sd = cb.chance(m["dm"], settled, m["sgn"], dom, offs)
skill = cb.stats(p, pc, sd)[0]
print(f"z = {z}: broken {m['broken_frac']:.3f}, {int(dom.max())} predicted domains")
print(f"purity {p:.4f}, chance purity {pc:.4f} +- {sd:.4f} (200 shifts): skill {skill:.4f}")
