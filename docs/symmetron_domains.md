# Symmetron domains from the density field (paper 2)

The code for paper 2 is the submodule `cosmology_sims.kz` (Python: the predictor, the scores and thin wrappers) and
the crate `crates/kz3d` (the field run, binary `kz-symm`; also `kz-pm`, `onevoid`, `voids`). The submodule is
separate from the core: `import cosmology_sims` does not import it, and `cs.Symmetron` is a different, simpler
implementation of the same field equation. A runnable 64³ version of the whole chain is
`examples/16_kz_domains.py`. The paper's scripts are in `paper2/python` (see `paper2/README.md`);
`cosmology_sims.kz` runs or loads copies of them.

```python
from cosmology_sims import kz
kz.make_density("glin.f32", n=64, box=96, seed=2)
kz.run_symm("symm.csv", n=64, np=64, box=96, lc=2, zstar=-0.3, lseed=2, noise=0, cap=30, density="pm", deconv=2,
            pmsteps=60, outs="0,-0.117", smooth=2, threads=1, glin="glin.f32", save="fields", dumpdens="dumps",
            dumpfrom=0.6, dumpevery=4)
tag = "n64_box96_lc2_zs-0.3_l2_noise0"
dom = kz.flood("dumps", "fields", "cache", n=64, box=96, lc=2, outs=[-0.117], tag=tag)[-0.117]
eps, chi = kz.load_fields("fields", tag, -0.117, 64)
print(kz.score(eps, chi, dom, lc=2, box=96, label="example", seed=2, z=-0.117)["skill"])
```

## Model

χ = φ/φ₀ evolves in flat ΛCDM (Ω_m = 0.315) on a periodic lattice:

    χ'' + 2𝓗χ' = ∇²χ − a²μ²[ε(x, a) χ + χ³],   μ² = 1/(2 L_C²)
    ε(x, a) = clip((a_*/a)³ [1 + δ(x, a)] − 1, −1, 30)

Primes are conformal-time derivatives, L_C is the vacuum range of the force and a_* = 1/(1 + z_*) the scale factor
at which the mean density equals the critical density. The symmetry is broken where ε < 0. 1 + δ comes from a
particle-mesh run started from the same linear field (`paper2/python/walls/make_density.py`, Zel'dovich at
a = 0.02), deposited with TSC on the field lattice, smoothed with a Gaussian of radius R_s and interpolated linearly
in a between PM steps (`kz-symm --density pm`). The field does not act on the matter unless `--beta` (fifth force) is
given; `--beta 0` reproduces the run without it bit for bit.

## Measured domains

A deep piece is a connected set of at least 8 sites with ε < −0.1. It is condensed when Σχ² > ¼ Σ(−ε) over the
piece; a condensed site is settled when |χ| > ½ √(−ε).

## The flood-fill predictor

`kz.flood` (`flood_symm.py --density-dumps DIR --mode A`) predicts the domains from the density grids alone
(the ones `kz-symm --dumpdens` wrote, so ε is built exactly as in the field run). Stepping in a from the first broken
site, it forms the operator

    −∇² + a²μ² ε(x, a)

and applies two rules in this order. Broken sites next to a domain join it, layer by layer; where two domains reach the
same site, the higher label takes it. Then a connected piece of {ε < 0} that still has no domain becomes a new domain
if this operator has a negative lowest eigenvalue on it (Dirichlet boundary a margin around the piece; sites already in
a domain enter with curvature 2|ε|, other broken sites outside the piece with zero). Pieces of fewer than 20 sites, or
under 0.15 of the volume of a ball of radius π/(2k) at the piece's deepest site, are not tested. The output is a label map: which sites belong to
the same predicted domain. It predicts groupings, not signs.

## Scoring: purity, chance and skill

`kz.score` (the functions of `chance_baseline.py`; the same shift seeds and minimum shift).

- **Purity**: on the deep, settled sites inside predicted domains, the share of sites that carry their predicted
  domain's majority sign.
- **Chance purity**: the mean purity of the same label map rolled by 200 random periodic offsets (each component at
  least 8 L_C) against the unshifted field. The offsets are seeded by crc32 of (label, seed, z), so a rerun gives
  the same numbers; a different label draws a different set of offsets.
- **Skill** = (purity − chance) / (1 − chance): 0 at chance, 1 for a perfect map, undefined when the chance purity
  is 1 (one sign covers the condensed region).

**Raw purity is not a valid score.** When one sign dominates the condensed region any map scores high: at matched
broken fraction the flood map's purity in setting A is 0.837 ± 0.026 against a chance purity of 0.782 ± 0.020
(n = 7). Only the skill compares predictions across landscapes and settings.

## Comparator: the mode partition

`kz.mode_partition` (`run12.py B`) builds the negative modes of the local Dirichlet problems on the components of the
dilated set {ε < t} (t the first of −0.5, …, −0.9 whose largest component has at most 2×10⁵ sites, up to 4000 modes)
and gives each site the label of the mode with the largest |ψ| there. It is scored against the flood fill on the
same sites ("same-site") and after growing the mode labels through the condensed region with the flood fill's own
joining rule ("full coverage"), each against its own 200-offset baseline. Only full coverage scores both
predictors on the same sites.

## Building the field binaries from source

The pip wheel contains the Python side of `cosmology_sims.kz` but not the two Rust programs it drives, `kz-symm`
(field run on particle-mesh density) and `kz-pm` (particle-mesh run). Build them from a source checkout:

```bash
git clone https://github.com/ecavan/cosmology-sims && cd cosmology-sims
cargo build --release -p kz3d          # -> target/release/kz-symm, target/release/kz-pm (and onevoid, voids)
export COSMOLOGY_SIMS_KZ_SYMM=$PWD/target/release/kz-symm
export COSMOLOGY_SIMS_KZ_PM=$PWD/target/release/kz-pm
```

`kz.find_binary` looks at these variables first, then `PATH`, then `<repo>/target/release`. kz3d has no
dependencies beyond the Rust standard library.

## API (`cosmology_sims.kz`)

| name | what |
|---|---|
| `find_binary(name)` | path of `kz-symm` or `kz-pm`: `$COSMOLOGY_SIMS_KZ_SYMM` / `$COSMOLOGY_SIMS_KZ_PM`, then `PATH`, then `<repo>/target/release`; `FileNotFoundError` if none |
| `run_symm(csv=None, **flags)` | run `kz-symm`, `--key value` per keyword (`True`: bare flag, `None`/`False`: left out); the per-epoch CSV (stdout) goes to `csv`. Returns the `CompletedProcess`; raises on a non-zero exit |
| `run_pm(csv=None, **flags)` | the same for `kz-pm` |
| `make_density(out, *, n, box, seed, smooth=0.0)` | linear density field (Eisenstein-Hu no-wiggle; little-endian f32, n³) for `--glin` |
| `flood(dumps, fields, cache, *, n, box, lc, outs, tag, zstar=-0.3, cap=30.0, mode="A", out=None, workers=1)` | the flood-fill predictor; returns `{z: label map}` (int32, 0 = no domain), also saved in `cache`; with `out`, appends the comparison row to that CSV |
| `load_fields(fields, tag, z, n)` | `(eps, chi)` of one saved `kz-symm` output, float64 |
| `score(eps, chi, dom, *, lc, box, label, seed, z, nshift=200)` | purity, `purity_chance`, `sd_chance`, `skill`, `z_score`, `broken_frac`, `dominant_sign_share`, `condensed_frac`, `min_shift_cells` (dict) |
| `mode_partition(setting, seed, out, *, runs, z, chance_csv, save_mode=None)` | part B for one of the paper's 256³ settings (S, C, A, L, P2a, P2b): `runs` holds `fields/`, `dumps/`, `cache/` of the landscape, `z` is the scored redshift as a string, `chance_csv` the chance table that scored it. Writes `out/b_{setting}_l{seed}.csv`, returns its row. With `save_mode` (a folder), also saves the full-coverage mode map to `save_mode/mode_{setting}_l{seed}_z{z}.npy` (output only) |
| `offsets(n, *, lc, box, label, seed, z, nshift=200)` | the periodic shifts `score` and part B use |
| `measured_domains(settled, sgn, minsize=8)` | face-connected, periodic, same-sign regions of settled sites with at least `minsize` sites (int32 labels) |
| `b1(eps)` | baseline B1: connected components (face, periodic) of {ε < −0.1} |
| `b2(eps)` | baseline B2: steepest-descent basins of ε (6 neighbours, periodic), one per local minimum, kept on ε < 0 |
| `ari(x, y)` | adjusted Rand index of two labelings (Hubert & Arabie 1985) |
| `ari_skill(pred, meas, site, offs)` | `(ARI, chance ARI, ARI skill, sites)` on the mask `site`; chance is the mean ARI over `pred` rolled by `offs` |

`kz-symm --saveat Z1,..` (with `--save`) writes the chi/eps fields only at the listed outputs (each must be in
`--outs`); the run, its CSV and its density dumps are unchanged (`paper2/GATES.md`, gate e).

File tags: `kz-symm` names its outputs `n{n}_box{box}_lc{L_C}_zs{z_*}_l{seed}_noise0` (`tag` above), with numbers
in Rust's shortest form (`box96`, `lc2`, `zs-0.3`).

The skill is seeded: the shifts come from crc32 of `"label,seed,z"`, so the same inputs give the same number, and
`score` with `label="C"`, `seed=4`, `z="-0.013"` on the setting C seed 4 run reproduces the paper's table entry
exactly (`paper2/GATES.md`, gate a). `score` and `mode_partition` load the paper's files in process without leaving their
module names (`common`, `flood_symm`, ...) on `sys.path` or in `sys.modules`; this is not thread-safe (use processes).
