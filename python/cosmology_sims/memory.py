"""Memory estimates, printed before large runs.

Gravity: 0.15 GB + 82 B per particle (measured at 128^3 to 512^3). Symmetron on the PM density: 104 B per site.
"""
from __future__ import annotations

WARN_BYTES = 4e9


def memory_estimate(kind: str, n: int, np: int | None = None, quiet: bool = False) -> float:
    """Estimated peak memory in bytes for kind = "gravity" or "symmetron"; printed unless quiet."""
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
