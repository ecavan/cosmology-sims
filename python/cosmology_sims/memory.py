"""Memory estimates, printed before large runs.

Gravity (PM): 0.15 GB + 82 B per particle (measured at 128^3 to 512^3). Symmetron on the PM density: 104 B per site.
COLA, screened f(R) and nDGP: peak RSS measured on macOS (Apple M4 Pro, 8 threads; paper/fig6_timing.csv, 2026-12-12):
  cola  0.053 GB + 173 B per particle  (COLA-20 at 64^3 to 512^3; within 25 % of every measured size)
  fofr  0.15 GB + 126 B per particle   (screened f(R) F5, PM-200, measured at 128^3 only; n^3 scaling assumed)
  ndgp  0.15 GB + 164 B per particle   (nDGP rc H0 = 1, PM-200, measured at 128^3 only; n^3 scaling assumed)
"""
from __future__ import annotations

WARN_BYTES = 4e9

# kind: (constant bytes, bytes per particle); the last three are macOS peak RSS (see the module docstring)
_PER_PARTICLE = {"gravity": (0.15e9, 82), "cola": (0.053e9, 173), "fofr": (0.15e9, 126), "ndgp": (0.15e9, 164)}


def memory_estimate(kind: str, n: int, np: int | None = None, quiet: bool = False) -> float:
    """Estimated peak memory in bytes; kind = "gravity" (PM), "cola", "fofr", "ndgp" or "symmetron". Printed unless quiet.

    "cola", "fofr" and "ndgp" are measured peak RSS on macOS (module docstring); "gravity" and "symmetron" on Linux.
    """
    np = np or n
    if kind in _PER_PARTICLE:
        c, b = _PER_PARTICLE[kind]
        live = c + b * np**3
    elif kind == "symmetron":
        live = 104 * n**3 + (36 + 32) * max(np**3 - n**3, 0) + 8 * np**3
    else:
        raise ValueError(f"kind must be one of {sorted(_PER_PARTICLE) + ['symmetron']}, not {kind!r}")
    est = float(live)
    if not quiet:
        where = "macOS peak RSS" if kind in ("cola", "fofr", "ndgp") else "Linux; macOS may show up to 1.45x"
        print(f"cosmology-sims memory estimate: {kind} n={n} np={np}: about {est / 1e9:.1f} GB ({where})")
    return est


def check(kind: str, n: int, np: int | None = None) -> float:
    """Print the estimate when it exceeds 4 GB (called before every run)."""
    est = memory_estimate(kind, n, np, quiet=True)
    if est > WARN_BYTES:
        memory_estimate(kind, n, np)
    return est
