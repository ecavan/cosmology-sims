# Install and first run

Needs Rust (stable) and Python ≥ 3.9.

```bash
git clone https://github.com/ecavan/cosmology-sims && cd cosmology-sims
python3 -m venv .venv && . .venv/bin/activate
pip install maturin numpy scipy matplotlib emcee
maturin develop --release
python examples/01_first_gravity_run.py      # ~10 s, writes 01_first_gravity_run.png
```

The import name is `cosmology_sims`; the compiled part is `cosmology_sims._core`.
