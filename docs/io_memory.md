# Saving runs and memory

`cs.save(path, arrays, settings)` writes `path.npz` and `path.json`. The JSON holds the settings, the cosmology-sims
version, the git commit of the build (`cs.__git_hash__`) and the time. `cs.load(path)` returns `(arrays, meta)`.
`Gravity.save` and `Symmetron.save` call it.

`cs.memory_estimate(kind, n, np)` estimates peak memory; runs over 4 GB print the estimate before they start. `Gravity`
picks the kind from the method and class.

| kind | estimate | measured on |
|---|---|---|
| "gravity" (PM) | 0.0315 GB + 92 B per particle | Apple M4 Pro, macOS, 8 threads; 64³, 128³ and 256³, 3 repeats each (v2.2) |
| "cola" | 0.0314 GB + 120 B per particle | the same machine and sizes (v2.2) |
| "fofr" | 0.15 GB + 126 B per particle | macOS, 128³ only, v2.1.4, including the power spectrum afterwards |
| "ndgp" | 0.15 GB + 164 B per particle | as "fofr" |
| "symmetron" | 104 B per site | Linux, up to 1024³ (111.7 GB) |

The "gravity" and "cola" numbers are the run itself (linear field, start, `run_to`) and fit all three sizes to 0.2 %.
Measuring P(k) afterwards (deposit and FFT on the n³ grid) adds about 24 B per particle. Linux showed 13-20 % less
resident memory than macOS for the same runs (2.1.3 pod runs). Measured on: `paper/mem_probe.py`,
`paper/logs/item3/`.

v2.2 removed three copies:
- the start grid is no longer copied into Rust (`Pm` borrows the numpy array) and is freed once the particles exist
  (`Gravity.delta0` makes it again, identically, if asked for);
- COLA computes the LPT force element by element instead of in three temporary arrays per kick (bitwise the same);
- `checkpoint()` writes the same `.npz` one array at a time.

Peak RSS at 256³ (M4 Pro, 8 threads, mean ± SE, n = 3):
- PM-200: 1.7087 ± 0.0004 GB → 1.5749 ± 0.0000 GB.
- COLA-20: 2.9846 ± 0.0004 GB → 2.0446 ± 0.0001 GB.
- One checkpoint adds 0.622 ± 0.000 GB → 0.150 ± 0.068 GB.
