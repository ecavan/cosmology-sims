# Install and first run

```bash
pip install cosmology-sims
cosmology-sims demo            # a 64³ run in a few seconds: density slice and P(k)
```

Wheels are built for Linux and macOS (x86_64 and arm64), Python ≥ 3.9. Plotting needs `matplotlib`; MCMC needs
`emcee`.

## From source

Needs Rust (stable).

```bash
git clone https://github.com/ecavan/cosmology-sims && cd cosmology-sims
python3 -m venv .venv && . .venv/bin/activate
pip install maturin numpy scipy matplotlib emcee
maturin develop --release
python examples/01_first_gravity_run.py      # about 10 s, writes 01_first_gravity_run.png
```

The import name is `cosmology_sims`; the command is `cosmology-sims` (short: `csims`).
