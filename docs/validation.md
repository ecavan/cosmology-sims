# Validation

Every feature has a known-answer test: an analytic result, a published number, or an independent code. Pass marks are
written down before a test runs. The full record, with every test, its mark, its result and the recorded failures,
is [STATUS.md](https://github.com/ecavan/cosmology-sims/blob/main/STATUS.md) in the repository.

| Feature | Checked against | Agreement |
|---|---|---|
| Linear growth, any model | Ω_m(z)^0.55 for ΛCDM, z = 0–2 | 0.5 % |
| Particle-mesh gravity | halofit (Takahashi et al. 2012) | P(k) within 5 % for 0.15 < k < 1 h/Mpc |
| 2LPT starts | analytic second-order growth | 2 × 10⁻⁴ |
| COLA, 20 steps | the 200-step run, k ≤ 0.5 h/Mpc | 0.5 % |
| Fixed-amplitude starts | the input P(k) | 10⁻¹³ |
| Haloes (friends-of-friends) | Watson et al. 2013 mass function, 512³ | within 14 % |
| Voids | planted spherical voids | centres 0.5 cell, radii 2.5 % |
| Redshift-space multipoles | Kaiser (1987) | P0 0.1 %, P2 0.7 % |
| Yukawa, linear f(R) | linear-theory P/P_GR | 0.2 % |
| Screened Hu-Sawicki f(R), F5 | e-MANTIS emulator, k ≤ 0.5 h/Mpc | 1.3 % |
| nDGP with Vainshtein screening | nDGPemu emulator, k ≤ 0.5 h/Mpc | 0.8 % |
| Chameleon | exact radial solution for a sphere | 0.2 % |
| Cosmic strings | string profile; winding conservation | 2 × 10⁻⁴; exact |
| Quintessence | ΛCDM limit; Scherrer & Sen 2008 thawing w(z) | 10⁻¹⁵; Δw = 0.003 |
| BAO, supernova, CMB likelihoods | published DESI DR2, Pantheon+, Union3 and DES-SN5YR ΛCDM results | reproduced |
| f σ8 likelihood | Nesseris, Pantazis & Perivolaropoulos 2017, χ² | reproduced |

## Known limits

- The friends-of-friends mass function exceeds Sheth-Tormen by 16–65 % above 10¹⁴ M☉/h; it matches Watson et al. 2013,
  which was fitted to friends-of-friends haloes.
- Screened f(R) is validated at |f_R0| = 10⁻⁵ only; 10⁻⁶ is untested.
- The string network at 512³ has not yet reached the scaling plateau of Hiramatsu et al. 2011.
- Paired-and-fixed starts cut the scatter of P(k) by 5–770× for k < 0.09 h/Mpc at z = 0, falling to about 3× by
  k ≈ 0.1.
- Cosmic chronometers are not included: the published result could not be reproduced from the public covariance.

## Run the tests

```bash
cargo test --release
pytest tests
```
