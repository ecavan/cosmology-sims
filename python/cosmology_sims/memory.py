"""Memory estimates, printed before large runs.

Gravity (PM) and COLA (v2.2): peak RSS of the run itself (field, start, run_to; no power spectrum), measured with
paper/mem_probe.py on an Apple M4 Pro MacBook Pro (macOS 26, 48 GB, 8 threads), GR, box 256 Mpc/h, seed 1, at 64^3,
128^3 and 256^3, 3 repeats each (paper/logs/item3/after2.jsonl, 2026-12-13); the fit matches all three sizes to 0.2 %:
  gravity  0.0315 GB +  92 B per particle   (PM; v2.1.4 was 0.15 GB + 82 B, from older Linux runs)
  cola     0.0314 GB + 120 B per particle   (COLA; v2.1.4 was 0.053 GB + 173 B)
Not remeasured after the v2.2 changes (macOS, 8 threads, paper/fig6_timing.csv, 2026-12-12, including the power
spectrum afterwards):
  fofr  0.15 GB + 126 B per particle   (screened f(R) F5, PM-200, measured at 128^3 only; n^3 scaling assumed)
  ndgp  0.15 GB + 164 B per particle   (nDGP rc H0 = 1, PM-200, measured at 128^3 only; n^3 scaling assumed)
Symmetron on the PM density: 104 B per site (Linux). Linux peak RSS was 13-20 % below macOS's at 64-256^3 in the 2.1.3 runs (pod vs this Mac).
Measuring P(k) after a run (deposit and FFT on the n^3 grid) adds about 24 B per particle on top of these.
"""
from __future__ import annotations

WARN_BYTES = 4e9

# kind: (constant bytes, bytes per particle); macOS peak RSS (see the module docstring)
_PER_PARTICLE = {"gravity": (0.0315e9, 92), "cola": (0.0314e9, 120), "fofr": (0.15e9, 126), "ndgp": (0.15e9, 164)}


def memory_estimate(kind: str, n: int, np: int | None = None, quiet: bool = False) -> float:
    """Estimated peak memory in bytes; kind = "gravity" (PM), "cola", "fofr", "ndgp" or "symmetron". Printed unless quiet.

    "gravity", "cola", "fofr" and "ndgp" are measured peak RSS on macOS (module docstring); "symmetron" on Linux.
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
        where = "Linux; macOS may show up to 1.45x" if kind == "symmetron" else "macOS peak RSS"
        print(f"cosmology-sims memory estimate: {kind} n={n} np={np}: about {est / 1e9:.1f} GB ({where})")
    return est


def check(kind: str, n: int, np: int | None = None) -> float:
    """Print the estimate when it exceeds 4 GB (called before every run)."""
    est = memory_estimate(kind, n, np, quiet=True)
    if est > WARN_BYTES:
        memory_estimate(kind, n, np)
    return est
