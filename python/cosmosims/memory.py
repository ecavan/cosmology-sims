"""Memory estimates printed before large runs.

Bytes per particle / site, from the code's own arrays (kz3d memory set, measured with a counting allocator in
cosmology-research results/pm_explore2/MEMORY.md):
  particle mesh: positions, momenta, forces in f32 (36 B per particle) + two complex mesh buffers (32 B per cell);
                 the Zel'dovich start adds a transient ~64 B per particle;
  symmetron on the PM density (n = np): 104 B per site in all;
  measured peak RSS: 111.7 GB for n = np = 1024 on Linux (= 104 B per site); macOS keeps up to ~1.3-1.45x the
  live heap resident.
"""
from __future__ import annotations

WARN_BYTES = 4e9


def memory_estimate(kind: str, n: int, np: int | None = None, quiet: bool = False) -> float:
    """Estimated peak memory in bytes for kind = "gravity" (np^3 particles, mesh np^3) or "symmetron"
    (field n^3 on a PM run with np^3 particles). Printed when quiet is False."""
    np = np or n
    if kind == "gravity":
        live = (36 + 32 + 64) * np**3 + 8 * np**3  # + the linear field held by Python
    elif kind == "symmetron":
        live = 104 * n**3 + (36 + 32) * max(np**3 - n**3, 0) + 8 * np**3
    else:
        raise ValueError(kind)
    est = float(live)
    if not quiet:
        print(f"cosmosims memory estimate: {kind} n={n} np={np}: about {est / 1e9:.1f} GB "
              f"(Linux; macOS may show up to 1.45x)")
    return est


def check(kind: str, n: int, np: int | None = None) -> float:
    """Print the estimate when it exceeds 4 GB (called before every run)."""
    est = memory_estimate(kind, n, np, quiet=True)
    if est > WARN_BYTES:
        memory_estimate(kind, n, np)
    return est
