"""Memory estimates printed before large runs.

Bytes per particle / site, from the code's own arrays (kz3d memory set, measured with a counting allocator in
cosmology-research results/pm_explore2/MEMORY.md):
  particle mesh: positions, momenta, forces in f32 (36 B per particle) + two complex mesh buffers (32 B per cell);
                 the Zel'dovich start adds a transient ~64 B per particle;
  symmetron on the PM density (n = np): 104 B per site in all;
  measured peak RSS: 111.7 GB for n = np = 1024 on Linux (= 104 B per site); macOS keeps up to ~1.3-1.45x the
  live heap resident.
Gravity alone (2026-12-10, Apple M-series, macOS, Python 3.13, 11 steps, peak RSS from /usr/bin/time -l):
  128^3: 0.24 GB, 256^3: 1.71 GB, 512^3: 10.73 GB, i.e. 114, 102, 80 B per particle. The asymptote is the live
  set, 76 B per particle (positions, momenta, forces 36 + two complex mesh buffers 32 + the linear field 8); the
  Zel'dovich start's transient is freed before the run. The estimate is 0.15 GB + 82 B per particle (within -10 % /
  +4 % of those three), so 1024^3 is about 88 GB. (The 150 GB printed before v2.1 added the start-up transient to the
  live set; the 112 GB measured for the larger 1024^3 run was the symmetron run, 104 B per site.)
  Analysis calls (density, power_spectrum) add about 40 B per grid cell while they run.
"""
from __future__ import annotations

WARN_BYTES = 4e9


def memory_estimate(kind: str, n: int, np: int | None = None, quiet: bool = False) -> float:
    """Estimated peak memory in bytes for kind = "gravity" (np^3 particles, mesh np^3) or "symmetron"
    (field n^3 on a PM run with np^3 particles). Printed when quiet is False."""
    np = np or n
    if kind == "gravity":
        live = 0.15e9 + 82 * np**3  # measured, see the module docstring
    elif kind == "symmetron":
        live = 104 * n**3 + (36 + 32) * max(np**3 - n**3, 0) + 8 * np**3
    else:
        raise ValueError(kind)
    est = float(live)
    if not quiet:
        print(f"cosmology-sims memory estimate: {kind} n={n} np={np}: about {est / 1e9:.1f} GB "
              f"(Linux; macOS may show up to 1.45x)")
    return est


def check(kind: str, n: int, np: int | None = None) -> float:
    """Print the estimate when it exceeds 4 GB (called before every run)."""
    est = memory_estimate(kind, n, np, quiet=True)
    if est > WARN_BYTES:
        memory_estimate(kind, n, np)
    return est
