# Symmetron domains from the density field (paper 2)

The code for paper 2 is in `crates/kz3d` (the field run, binary `symm`) and `paper2/python` (the predictor and the
scores). It is run as files, not through the `cosmology_sims` package; `cs.Symmetron` is a separate, simpler
implementation of the same field equation. A runnable 64³ version of the whole chain is
`examples/04_symmetron_domains.py`; `paper2/README.md` lists the scripts.

## Model

χ = φ/φ₀ evolves in flat ΛCDM (Ω_m = 0.315) on a periodic lattice:

    χ'' + 2𝓗χ' = ∇²χ − a²μ²[ε(x, a) χ + χ³],   μ² = 1/(2 L_C²)
    ε(x, a) = clip((a_*/a)³ [1 + δ(x, a)] − 1, −1, 30)

Primes are conformal-time derivatives, L_C is the vacuum range of the force and a_* = 1/(1 + z_*) the scale factor
at which the mean density equals the critical density. The symmetry is broken where ε < 0. 1 + δ comes from a
particle-mesh run started from the same linear field (`paper2/python/walls/make_density.py`, Zel'dovich at
a = 0.02), deposited with TSC on the field lattice, smoothed with a Gaussian of radius R_s and interpolated linearly
in a between PM steps (`symm --density pm`). The field does not act on the matter unless `--beta` (fifth force) is
given; `--beta 0` reproduces the run without it bit for bit.

## Measured domains

A deep piece is a connected set of at least 8 sites with ε < −0.1. It is condensed when Σχ² > ¼ Σ(−ε) over the
piece; a condensed site is settled when |χ| > ½ √(−ε).

## The flood-fill predictor

`paper2/python/flood/flood_symm.py --density-dumps DIR --mode A` predicts the domains from the density grids alone
(the ones `symm --dumpdens` wrote, so ε is built exactly as in the field run). Stepping in a from the first broken
site, it forms the operator

    −∇² + a²μ² ε(x, a)

A connected piece of {ε < 0} that has no domain yet becomes a new domain when this operator first has a negative
lowest eigenvalue on it (Dirichlet boundary a margin around the piece; settled neighbours enter with curvature
2|ε|). Broken sites next to a domain then join it, layer by layer. The output is a label map: which sites belong to
the same predicted domain. It predicts groupings, not signs.

## Scoring: purity, chance and skill

`paper2/python/walls/chance_baseline.py`.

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

`paper2/python/walls/run12.py B` builds the negative modes of the local Dirichlet problems on the components of the
dilated set {ε < t} (t the first of −0.5, …, −0.9 whose largest component has at most 2×10⁵ sites, up to 4000 modes)
and gives each site the label of the mode with the largest |ψ| there. It is scored against the flood fill on the
same sites ("same-site") and after growing the mode labels through the condensed region with the flood fill's own
joining rule ("full coverage"), each against its own 200-offset baseline. Only full coverage scores both
predictors on the same sites.
