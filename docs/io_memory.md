# Saving runs and memory

`cs.save(path, arrays, settings)` writes `path.npz` and `path.json`. The JSON holds the settings, the cosmology-sims
version, the git commit of the build (`cs.__git_hash__`) and the time. `cs.load(path)` returns `(arrays, meta)`.
`Gravity.save` and `Symmetron.save` call it.

`cs.memory_estimate(kind, n, np)` estimates peak memory: 104 bytes per site for a symmetron run with n = np (measured
111.7 GB at 1024³ on Linux; macOS shows up to 1.45× more resident). Gravity-only runs need about 140 bytes per
particle at the start. Runs over 4 GB print the estimate before they start.
