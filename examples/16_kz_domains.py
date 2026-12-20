"""Paper 2's domain predictor through cosmology_sims.kz, end to end at 64^3 (96 Mpc/h box, L_C = R_s = 2 Mpc/h,
z_* = -0.3; under a minute on one core). Needs kz-symm: `cargo build --release -p kz3d` in this checkout, or set
COSMOLOGY_SIMS_KZ_SYMM. See docs/symmetron_domains.md.

linear density -> symmetron field on the PM density (kz-symm --density pm) -> flood-fill prediction of the domains
from the density grids alone -> purity, chance purity from 200 periodic shifts, skill.
A box this small holds two or three condensed pieces; in many seeds one sign covers them all and the skill is undefined
(chance purity 1). Seed 2 has both signs. One small landscape is a demonstration, not a measurement: the paper's numbers
are means over landscapes at 256^3 with dx = L_C / 2 (here dx = 0.75 L_C, the coarsest kz-symm accepts)."""
import tempfile

from cosmology_sims import kz

n, box, lc, rs, seed, z = 64, 96, 2, 2, 2, -0.117
tag = f"n{n}_box{box}_lc{lc}_zs-0.3_l{seed}_noise0"
with tempfile.TemporaryDirectory() as d:
    kz.make_density(f"{d}/glin.f32", n=n, box=box, seed=seed)
    kz.run_symm(f"{d}/symm.csv", n=n, np=n, box=box, lc=lc, zstar=-0.3, lseed=seed, noise=0, cap=30, density="pm",
                deconv=2, pmsteps=60, outs=f"0,{z}", smooth=rs, threads=1, glin=f"{d}/glin.f32", save=f"{d}/fields",
                dumpdens=f"{d}/dumps", dumpfrom=0.6, dumpevery=4)
    dom = kz.flood(f"{d}/dumps", f"{d}/fields", f"{d}/cache", n=n, box=box, lc=lc, outs=[z], tag=tag)[z]
    eps, chi = kz.load_fields(f"{d}/fields", tag, z, n)
r = kz.score(eps, chi, dom, lc=lc, box=box, label="example", seed=seed, z=z)
print(f"z = {z}: broken {r['broken_frac']:.3f}, {int(dom.max())} predicted domains")
print(f"purity {r['purity']:.4f}, chance purity {r['purity_chance']:.4f} +- {r['sd_chance']:.4f} (200 shifts): "
      f"skill {r['skill']:.4f}")
