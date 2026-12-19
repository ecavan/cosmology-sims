"""Paper 3 runs: model and LCDM twin from the same phases, for readings A, B1, B2 and C (STAGE1.md).

    out = run(bg, "B1", twin=L.twin(bg), n=128, box=1000, z_out=(1, 0.5, 0))
    out["spectra"][z] = (k, P), out["stats"][z] = exchange bookkeeping (B only)

bg is a `linear.Background`. The fixed-amplitude field is made for the twin; the model's field is rescaled so that
delta(a_init) is the same in both (fixed primordial amplitude). The core's own IC growth (reading-A ODE, no g) sets the
start velocities: this is LCDM at z = 49 for late onset.
"""
from __future__ import annotations

import dataclasses
import math

import numpy as np

import cosmology_sims as cs
import linear as L

A_INIT = 1 / 50


def _sc(f):
    return lambda a: float(np.asarray(f(np.asarray(a, float))))


def ic_growth(bg):
    """D(a_init)/D(1) of the core's IC table for this background (reading-A ODE, g = 1)."""
    b = dataclasses.replace(bg, g=lambda a: 1.0)
    g = L.solve(b, "A", [1 / A_INIT - 1, 0.0])
    return g.D[0] / g.D[1]


def cosmo_for(bg, reading, base, lcdm=False):
    """The package Cosmology of a run: plain LCDM (the core's closed form) for a twin, else E(a) of bg with m(a)
    for A and B (B's source comes from the particle weights; m(a) still sets the core's IC growth table), none for C."""
    kw = dict(h=base.h, omega_m=float(bg.om0), omega_b=base.omega_b, sigma8=base.sigma8, ns=base.ns)
    if lcdm:
        return cs.Cosmology(**kw)
    return cs.Cosmology(**kw, e_func=_sc(bg.e), matter_func=None if reading == "C" else _sc(bg.m))


def run(bg, reading, twin, *, n=128, box=1000.0, seed=1, steps=200, z_out=(0.0,), base=None, threads=None,
        mode_twin=False, extra_scale=1.0, massless_target=None, deconv=2, no_matter=False, exchange_kw=None, ic_f=None, paired=False):
    """Run `reading` on `bg` (or the twin itself with mode_twin=True). Returns spectra, positions at the last z, stats.
    extra_scale multiplies the model's initial amplitude (C from early times: its linear growth before a_init).
    paired=True flips the twin's phases (Angulo & Pontzen 2016); the model copies the twin's delta0, so it inherits the flip."""
    base = base or cs.Cosmology(omega_m=float(twin.om0), sigma8=0.811)
    tw = cs.Gravity(cosmo_for(twin, "A", base, lcdm=True), n=n, box=box, seed=seed, a_init=A_INIT, steps=steps, fixed=True,
                    paired=paired, threads=threads, deconv=deconv)
    delta0 = tw.delta0
    if mode_twin:
        g = tw
    else:
        mg = None
        if reading == "C":
            gf = bg.g
            mg = lambda k, a: np.full_like(np.asarray(k, float), float(gf(min(float(a), 1.0))))
        g = cs.Gravity(cosmo_for(bg, "C" if no_matter else reading, base), n=n, box=box, seed=seed, a_init=A_INIT, steps=steps,
                       threads=threads, mg=mg, deconv=deconv)
        g._delta0 = delta0 * (ic_growth(twin) / ic_growth(bg)) * extra_scale
    pm = g.pm
    if ic_f is not None and not mode_twin:   # initial growth rate the core's g = 1 table does not give (C runs)
        pm.scale_momenta(ic_f / pm.growth(A_INIT)[1])
    if reading in ("B1", "B2", "B1p") and not mode_twin:   # B1p: PREDICTIONS_B1PRIME.md
        pm.set_exchange({"B1": 1, "B2": 2, "B1p": 3}[reading], _sc(bg.m), **(exchange_kw or {}))
    if massless_target is not None:
        pm.set_exchange(1, _sc(massless_target), massless=True)
    out = {"spectra": {}, "stats": {}}
    for z in sorted(z_out, reverse=True):
        g.run_to(z)
        k, P, modes = cs.power_spectrum(pm.deposit(n, 2), box, order=2, threads=g.threads)
        out["spectra"][z] = (k, P, modes)
        out["stats"][z] = pm.exchange_stats()
    out["x"] = np.array(pm.positions())
    out["gravity"] = g
    return out


def large_scale_ratio(sp_m, sp_t, kmax):
    """Mode-weighted mean of P_m/P_t over 0 < k <= kmax."""
    k, Pm, modes = sp_m
    Pt = sp_t[1]
    s = (k > 0) & (k <= kmax)
    return float(np.sum(modes[s] * Pm[s] / Pt[s]) / np.sum(modes[s]))
