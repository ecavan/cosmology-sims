# Friends-of-friends haloes (experimental)

```python
from cosmosims.experimental.halos import find_halos, sheth_tormen
h = find_halos(sim.positions(), box=256, b=0.2, min_members=20)
h.members, h.mass, h.centre; h.mass_function(edges)
```

The FoF groups (Davis et al. 1985) use a linking length of b times the mean interparticle spacing, with periodic
boundaries. The search uses a cell list and union–find (`analysis::fof`) and takes 14 s for 256³ particles.

**Status: experimental.** Group membership is exact: on Plummer spheres plus background, the partition equals a
brute-force O(N²) search at three linking lengths (B2.1). The 256³, box-256 PM mass function at z = 0 is within
12 % of Sheth & Tormen (1999, eq. 10) up to N ~ 750 particles, but 25–50 % above it at M > 10¹⁴ M_sun/h, against a 20 %
mark (B2.2, FAIL). See STATUS.md for the numbers and a second seed.

Mass function: Sheth & Tormen 1999, eq. (10), with a = 0.707 and p = 0.3 as given there. A comes from the
normalisation integral, done analytically (0.32218). δc = 1.68647 is the Ω = 1 value quoted in their Sec. 2.
