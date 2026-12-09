# Gallery

Each picture is written by the example of the same number in `examples/`. All run on a laptop in about 1 minute or
less; times are in STATUS.md.

| | |
|---|---|
| ![](gallery/01_first_gravity_run.png) | **01 — first gravity run.** 64³ particles, 128 Mpc/h, Zel'dovich start at z = 49 and run to z = 0: log₁₀(1 + δ) in a slice. Gravity has built filaments, knots and voids. |
| ![](gallery/02_power_spectrum_vs_linear.png) | **02 — power spectrum.** Top: P(k) at z = 1 and 0 against linear theory. They agree on large scales, and gravity adds power at k > 0.1 h/Mpc. Bottom: the same seed run from a CAMB spectrum (`Cosmology.with_camb()`), divided by the no-wiggle run. The shared white noise cancels, so the BAO wiggles show directly; they survive on large scales and wash out by k ≈ 0.3. |
| ![](gallery/03_symmetron_walls.png) | **03 — symmetron domain walls.** 128³, 128 Mpc/h, L_C = 2 Mpc/h, z_* = −0.3, at z = −0.2, in the slice with the most walls. Red and blue are the two field signs, black lines are the walls (χ = 0 inside the broken region), and grey is the edge of the broken region. |
| ![](gallery/04_fit_w0wa_to_desi.png) | **04 — dark energy fit.** w0wa fitted to DESI DR2 BAO, Pantheon+ and the compressed CMB prior. Top: emcee samples. Bottom: the best-fit w(z) and where it crosses −1. |
| ![](gallery/06_2lpt_vs_zeldovich.png) | **06 — 2LPT starts.** P(k, z = 0) from a z = 9 start, against a z = 99 2LPT start. 2LPT stays within ~1 %; a Zel'dovich start at z = 9 loses up to 8 % of the small-scale power (start-up transients). |
| ![](gallery/07_fof_halos.png) | **07 — haloes.** Friends-of-friends (b = 0.2) mass function at 128³ against Watson et al. 2013 and Sheth & Tormen 1999, with bins under 10 haloes left out. At 512³ (test B2.3) Watson holds to 14 %, while Sheth–Tormen falls 10–45 % short at the massive end. |
| ![](gallery/08_gadget_export.png) | **08 — Gadget export.** A run written as a Gadget-2 snapshot and read back with a 30-line reader: a 10 Mpc/h slab of particles. |
| ![](gallery/09_modified_gravity.png) | **09 — modified gravity without screening.** Top: G_eff/G today. MOG's weak field with Moffat & Rahvar's α = 8.89 and μ = 0.042 kpc⁻¹ is 9.9 G on every PM scale, so it is drawn but not simulated (its cosmology is not modelled). Linearised Hu–Sawicki f(R) with its scale-dependent mass reaches 4/3 G. Bottom: paired PM runs against linear theory for \|f_R0\| = 10⁻⁵ and 10⁻⁶. |
| ![](gallery/10_chameleon_on_pm.png) | **10 — chameleon and dilaton.** The quasi-static field on a z = 0 PM density, both models tuned to a 4 Mpc/h Compton length. Left: the field relative to its mean-density value. Right: relative to the minimum for the local density (0 = screened). The colour bars are shared by both models. |
| ![](gallery/11_cosmic_strings.png) | **11 — cosmic strings.** A global-string network in the radiation era, 192³. Top: the scaling parameter ξ = (length / volume) t². It settles near 0.56, below the 0.87 ± 0.14 of Hiramatsu et al. 2011 at 512³; the dynamic range here is short. Bottom: the strings at the end. |
| ![](gallery/12_fofr.png) | **12 — screened f(R).** Hu–Sawicki F5 and F6 against GR at z = 0, with the e-MANTIS emulator dashed. At this small size F5 follows the emulator to k ≈ 0.3, while F6 exceeds it at k > 0.3. That gap is not tested (STATUS.md, open items); B7.2 tests F5 at 256³ to 1.3 %. |
| ![](gallery/13_ndgp.png) | **13 — nDGP.** Normal-branch DGP with Vainshtein screening: P/P_GR − 1 at z = 0 for r_c H₀ = 1 and 5. The boost is close to scale-independent on large scales. |
