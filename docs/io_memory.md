# Saving runs and memory

`cs.save(path, arrays, settings)` writes `path.npz` and `path.json`. The JSON holds the settings, the cosmology-sims
version, the git commit of the build (`cs.__git_hash__`) and the time. `cs.load(path)` returns `(arrays, meta)`.
`Gravity.save` and `Symmetron.save` call it.

`cs.memory_estimate(kind, n, np)` estimates peak memory: 104 bytes per site for a symmetron run with n = np (measured
111.7 GB at 1024³ on Linux; macOS shows up to 1.45× more resident). Gravity-only runs need about 140 bytes per
particle at the start. Runs over 4 GB print the estimate before they start.

The kinds "cola", "fofr" and "ndgp" are peak RSS measured on macOS (Apple M4 Pro, 8 threads, 2026-12-12; see
`memory.py`): COLA 0.053 GB + 173 B per particle (64³ to 512³), screened f(R) 0.15 GB + 126 B and nDGP
0.15 GB + 164 B per particle (both measured at 128³ only, n³ scaling assumed). `Gravity` picks the kind from the
method and class.
