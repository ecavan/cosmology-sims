"""Particle-mesh gravity in a periodic box (Zel'dovich or 2LPT start)."""
from __future__ import annotations

import json
import zipfile
import math
import os
import sys
import time
from pathlib import Path

import numpy as np

from . import _core, memory
from .spectrum import PowerSpectrum, power_spectrum
from .constants import default_threads

# the (k, a) grid a user G_eff(k, a) is sampled on: uniform in ln k and ln a, 4-point Lagrange interpolation in the core
MG_NK, MG_NA, MG_A_MAX = 1024, 512, 4.0


def _core_mg(mg, cosmo):
    """(kind, p1, p2) for _core from the public mg tuple."""
    if mg[0] == "hs":
        return ("hs_linear", float(mg[1]), cosmo.omega_m)
    return (mg[0], *map(float, mg[1:]))


def mg_table(mg, n: int, box: float, a_init: float):
    """Sample a user G_eff(k, a) / G (a callable or ("table", k, a, G)) on the grid the core interpolates."""
    kf = 2 * math.pi / box
    lk = np.linspace(math.log(0.5 * kf), math.log(2 * math.sqrt(3) * kf * n / 2), MG_NK)
    la = np.linspace(math.log(a_init / 1.1), math.log(MG_A_MAX), MG_NA)
    k = np.exp(lk)
    if callable(mg):
        g = np.array([np.broadcast_to(np.asarray(mg(k, float(a)), float), k.shape) for a in np.exp(la)])
    elif isinstance(mg, tuple) and mg[0] == "table":
        from scipy.interpolate import RegularGridInterpolator
        tk, ta, tg = (np.asarray(x, float) for x in mg[1:4])
        if tg.shape != (len(ta), len(tk)):
            raise ValueError("table G must have shape (len(a), len(k))")
        f = RegularGridInterpolator((np.log(ta), np.log(tk)), tg, method="cubic")
        A, K = np.meshgrid(np.clip(la, np.log(ta[0]), np.log(ta[-1])), np.clip(lk, np.log(tk[0]), np.log(tk[-1])),
                           indexing="ij")
        g = f(np.stack([A, K], -1))
    else:
        raise ValueError(mg)
    if not np.all(np.isfinite(g)):
        raise ValueError("G_eff(k, a) is not finite on the sampling grid")
    return lk[0], lk[1] - lk[0], MG_NK, la[0], la[1] - la[0], MG_NA, list((g - 1.0).ravel())


def _is_custom_mg(mg):
    return callable(mg) or (isinstance(mg, tuple) and len(mg) > 0 and mg[0] == "table")


class Gravity:
    """Particle-mesh N-body: n^3 particles in a box of side `box` Mpc/h, started at a_init from a Gaussian field.

    cosmo: flat LCDM, w0wa ("cpl"), running vacuum ("rvm") or your own E(a).
    steps: kick-drift-kick steps from a_init to a = 1, uniform in ln a.
    deconv: power of the TSC window divided out of the force (0-2; default 2), or 3 for the exact linear response.
    smooth: Gaussian filter (Mpc/h) on the linear field.
    lpt: 1 = Zel'dovich start, 2 = second-order LPT (LCDM only).
    method: "pm", or "cola" (Tassev, Zaldarriaga & Eisenstein 2013; about 20 steps suffice).
    fixed, paired: fixed-amplitude and phase-flipped starts (Angulo & Pontzen 2016); see `run_paired`.
    ic_mode: how the initial white noise is drawn. "fourier" (default from v2.2): each Fourier mode from a generator
        keyed on (seed, kx, ky, kz), so the same seed gives the same large-scale modes at any n (and in a Gadget export);
        modes on the Nyquist planes are zero. "legacy": real-space white noise cell by cell, as in every version up to
        2.1.4 (the field then depends on n); use it to reproduce earlier results bit for bit.
    mg: G_eff(k, a) / G without screening: None, ("yukawa", beta, mu), ("fr", m), ("hs", fr0), a callable f(k, a)
        or ("table", k, a, G). See cosmology_sims.modified_gravity.
    """

    def __init__(self, cosmo, n: int = 128, box: float = 256.0, seed: int = 1, a_init: float = 0.02,
                 steps: int = 200, deconv: int = 2, smooth: float = 0.0, threads: int | None = None,
                 lpt: int = 1, mg=None, fixed: bool = False, paired: bool = False, method: str = "pm",
                 ic_mode: str = "fourier"):
        if method not in ("pm", "cola"):
            raise ValueError("method is 'pm' or 'cola'")
        if ic_mode not in ("fourier", "legacy"):
            raise ValueError("ic_mode is 'fourier' or 'legacy'")
        self.ic_mode = ic_mode
        self.method = method
        self._bg = cosmo.pm_background()
        if self._bg is not None and lpt != 1:
            raise ValueError("2LPT starts are for LCDM only")
        if n & (n - 1):
            raise ValueError("n must be a power of two")
        if mg is not None and not _is_custom_mg(mg) and mg[0] not in ("yukawa", "fr", "hs"):
            raise ValueError("mg must be None, ('yukawa', beta, mu), ('fr', m), ('hs', fr0), a callable f(k, a) "
                             "or ('table', k, a, G)")
        self.cosmo, self.n, self.box, self.seed = cosmo, n, float(box), seed
        self.a_init, self.steps, self.deconv, self.smooth, self.lpt = a_init, steps, deconv, smooth, lpt
        self.threads = threads or default_threads()
        self.fixed, self.paired = bool(fixed), bool(paired)
        self.mg = mg if _is_custom_mg(mg) else (tuple(mg) if mg is not None else None)
        self._delta0 = None
        self._pm = None
        self._done = 0

    @property
    def delta0(self) -> np.ndarray:
        """The linear density contrast today on the particle grid (made on first use)."""
        if self._delta0 is None:
            self._delta0 = self._linear_field()
        return self._delta0

    def _linear_field(self):
        c = self.cosmo
        fx = {"fixed": True} if self.fixed else {}
        if c.pk_table is not None:
            d = _core.linear_field_table(self.n, self.box, self.seed, list(c.pk_table[0]), list(c.pk_table[1]),
                                         self.smooth, self.threads, ic_mode=self.ic_mode, **fx)
        else:
            d = _core.linear_field(self.n, self.box, self.seed, self.smooth, c.omega_m, c.omega_b, c.h, c.ns, c.sigma8,
                                   self.threads, ic_mode=self.ic_mode, **fx)
        return -d if self.paired else d

    @property
    def settings(self) -> dict:
        mg = "custom" if _is_custom_mg(self.mg) else self.mg
        return {"kind": "gravity", "class": type(self).__name__, "n": self.n, "box": self.box, "seed": self.seed,
                "a_init": self.a_init, "steps": self.steps, "deconv": self.deconv, "smooth": self.smooth, "lpt": self.lpt,
                "mg": mg, "fixed": self.fixed, "paired": self.paired, "method": self.method, "ic_mode": self.ic_mode,
                "a": self.a, "cosmology": self.cosmo.to_dict()}

    def _bg_args(self):
        return {} if self._bg is None else {"e_fn": self._bg[0], "m_fn": self._bg[1]}

    def _attach(self, pm, compute: bool = True):
        """Switch on this run's modified gravity on a new particle set (subclasses add their solvers)."""
        if self.mg is None:
            return
        if _is_custom_mg(self.mg):
            pm.set_mod_gravity_table(*mg_table(self.mg, self.n, self.box, self.a_init))
        else:
            pm.set_mod_gravity(*_core_mg(self.mg, self.cosmo))

    @property
    def pm(self) -> "_core.Pm":
        if self._pm is None:
            memory.check("cola" if self.method == "cola" else getattr(self, "_mem_kind", "gravity"), self.n)
            cola = {"cola": True} if self.method == "cola" else {}
            self._pm = _core.Pm(self.delta0, self.box, self.cosmo.omega_m, self.a_init, self.threads, self.deconv, self.lpt,
                                **self._bg_args(), **cola)
            self._attach(self._pm)
            # the particles now hold the initial conditions: free the n^3 float64 grid for the rest of the run
            # (v2.2; `delta0` regenerates it, identically, if asked for again, e.g. by Symmetron)
            self._delta0 = None
        return self._pm

    @property
    def a(self) -> float:
        return self._pm.a if self._pm is not None else self.a_init

    @property
    def z(self) -> float:
        return 1 / self.a - 1

    def growth(self, a: float) -> float:
        """Linear growth D(a) of this run's background, D(1) = 1."""
        return self.pm.growth(a)[0]

    def run_to(self, z: float = 0.0, a: float | None = None, progress: bool = False, checkpoint_dir=None,
               checkpoint_every: int = 10):
        """Advance to redshift z (or scale factor a). Returns self.

        progress: print step, a, elapsed and remaining time.
        checkpoint_dir, checkpoint_every: write a checkpoint that `Gravity.resume` continues bitwise.
        """
        a = a if a is not None else 1 / (1 + z)
        pm = self.pm
        if a <= pm.a:
            return self
        if self.method == "cola":  # steps uniform in a (COLA's usual schedule)
            target = max(round(self.steps * (a - self.a_init) / (1 - self.a_init)), self._done + 1)
            da = (a - pm.a) / (target - self._done)
            nxt = lambda: pm.a + da
        else:
            span = math.log(1 / self.a_init)
            target = max(round(self.steps * math.log(a / self.a_init) / span), self._done + 1)
            r = (a / pm.a) ** (1 / (target - self._done))
            nxt = lambda: pm.a * r
        t0, first = time.time(), self._done
        for i in range(self._done, target):
            pm.step_to(a if i + 1 == target else nxt())
            self._done = i + 1
            if progress:
                el = time.time() - t0
                left = el / (self._done - first) * (target - self._done)
                print(f"\rstep {self._done}/{target}  a = {pm.a:.4f} (z = {1 / pm.a - 1:.3f})  {el:.0f} s, "
                      f"~{left:.0f} s left ", end="", file=sys.stderr, flush=True)
            if checkpoint_dir is not None and (self._done % checkpoint_every == 0 or self._done == target):
                self.checkpoint(checkpoint_dir)
        if progress:
            print(file=sys.stderr)
        return self

    def checkpoint(self, directory) -> Path:
        """Write DIRECTORY/checkpoint.npz: positions, momenta, forces, a, step count, solver state and settings."""
        d = Path(directory)
        d.mkdir(parents=True, exist_ok=True)
        pm = self.pm
        # the same .npz as np.savez, written one array at a time so only one copy of a particle array exists in Python
        # at once (v2.2; before, positions, momenta and forces were all copied out together)
        small = {"a": pm.a, "done": self._done, "settings": json.dumps(self.settings, default=float),
                 "version": _core.__version__}
        getters = [("x", pm.positions), ("p", pm.raw_momenta), ("g", pm.forces)]
        if pm.cola_state() is not None:
            getters += [("psi1", lambda: np.asarray(pm.cola_state()[0])), ("psi2", lambda: np.asarray(pm.cola_state()[1]))]
        hs = pm.hook_state()
        if hs is not None:
            small["hook_a"] = hs[1]
            getters.append(("hook_field", lambda: np.asarray(pm.hook_state()[0])))
        del hs
        tmp = d / "checkpoint.tmp.npz"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_STORED, allowZip64=True) as z:
            for name, get in getters:
                with z.open(name + ".npy", "w", force_zip64=True) as fh:
                    np.lib.format.write_array(fh, np.asanyarray(get()), allow_pickle=False)
            for name, v in small.items():
                with z.open(name + ".npy", "w", force_zip64=True) as fh:
                    np.lib.format.write_array(fh, np.asanyarray(v), allow_pickle=False)
        os.replace(tmp, d / "checkpoint.npz")
        return d / "checkpoint.npz"

    @classmethod
    def resume(cls, path, cosmo=None, mg=None, threads: int | None = None):
        """Continue a run from its checkpoint, bitwise. A user E(a) or G_eff is not saved: pass `cosmo` / `mg` again."""
        from .cosmology import Cosmology
        p = Path(path)
        p = p / "checkpoint.npz" if p.is_dir() else p
        with np.load(p) as z:
            st = json.loads(str(z["settings"]))
            x, pp, g, a, done = z["x"], z["p"], z["g"], float(z["a"]), int(z["done"])
            hook = (z["hook_field"], float(z["hook_a"])) if "hook_field" in z.files else None
            psi = (z["psi1"], z["psi2"]) if "psi1" in z.files else None
        klass = {c.__name__: c for c in _gravity_classes()}[st["class"]]
        if cosmo is None:
            cd = {k: v for k, v in st["cosmology"].items() if k not in ("e_func", "matter_func")}
            if cd.get("model") == "custom":
                raise ValueError("this run used a user E(a): pass cosmo=")
            if cd.get("pk_table") is not None:
                cd["pk_table"] = tuple(np.array(v) for v in cd["pk_table"])
            cosmo = Cosmology(**cd)
        smg = st["mg"]
        if smg == "custom" and mg is None:
            raise ValueError("this run used a user G_eff(k, a): pass mg=")
        kw = dict(n=st["n"], box=st["box"], seed=st["seed"], a_init=st["a_init"], steps=st["steps"], deconv=st["deconv"],
                  smooth=st["smooth"], threads=threads, lpt=st["lpt"], mg=mg if smg == "custom" else smg,
                  fixed=st.get("fixed", False), paired=st.get("paired", False), method=st.get("method", "pm"),
                  ic_mode=st.get("ic_mode", "legacy"))  # checkpoints before v2.2 have no ic_mode: they were legacy
        sim = klass._from_settings(cosmo, st, kw)
        sim._pm = _core.Pm.from_state(x, pp, g, a, sim.box, cosmo.omega_m, sim.threads, sim.deconv, **sim._bg_args())
        if psi is not None:
            sim._pm.set_cola_state(psi[0], psi[1])
        sim._attach(sim._pm, compute=False)
        if hook is not None:
            sim._pm.set_hook_state(hook[0], hook[1])
        sim._done = done
        return sim

    @classmethod
    def _from_settings(cls, cosmo, st, kw):
        return cls(cosmo, **kw)

    def positions(self) -> np.ndarray:
        return self.pm.positions()

    def density(self, n: int | None = None, r_s: float = 0.0) -> np.ndarray:
        """1 + delta on an n^3 grid (TSC deposit), optionally Gaussian-filtered with radius r_s Mpc/h."""
        return self.pm.density(n or self.n, r_s)

    def power_spectrum(self) -> PowerSpectrum:
        """P(k) of the particles: TSC deposit on the n^3 grid with the window divided out."""
        k, p, m = power_spectrum(self.pm.deposit(self.n, 3), self.box, order=3, threads=self.threads)
        return PowerSpectrum(k, p, m, self.z, self.cosmo)

    def plot_slice(self, ax=None, path=None, r_s: float = 1.0, title: str | None = None):
        from .plotting import plot_slice
        return plot_slice(self.density(self.n, r_s), self.box, ax=ax, log=True, cmap="magma",
                          title=title or f"log10(1 + delta), z = {self.z:.2f}", path=path)

    def particle_mass(self) -> float:
        """Particle mass in M_sun/h (Omega_m rho_crit box^3 / n^3)."""
        from .constants import RHO_CRIT
        return self.cosmo.omega_m * RHO_CRIT * self.box**3 / self.n**3

    def save_gadget(self, path):
        """Gadget-2 snapshot (format 1; kpc/h, km/s with u = v / sqrt(a), 1e10 M_sun/h; IDs 1..n^3 in grid order)."""
        self.pm.write_gadget(str(path), self.particle_mass() / 1e10, self.cosmo.h)
        return path

    def save(self, path):
        from .io import save
        return save(path, {"positions": self.positions(), "momenta": self.pm.momenta()}, self.settings)


def _gravity_classes():
    from .fofr import FofRGravity
    from .ndgp import NDGPGravity
    return [Gravity, FofRGravity, NDGPGravity]


class PairedResult:
    """The two runs of a paired-and-fixed pair and their mean power spectrum."""

    def __init__(self, sims):
        self.sims = sims

    def power_spectrum(self) -> PowerSpectrum:
        a, b = (s.power_spectrum() for s in self.sims)
        return PowerSpectrum(a.k, 0.5 * (a.P + b.P), a.modes, a.z, a.cosmo)

    def density(self, n=None, r_s: float = 0.0):
        return self.sims[0].density(n, r_s)


def run_paired(make, z: float = 0.0, fixed: bool = True, **kw) -> PairedResult:
    """Run a paired-and-fixed pair (Angulo & Pontzen 2016) to redshift z; results are the mean of the two.

        pair = cs.run_paired(cs.Gravity, cosmo=cosmo, n=128, box=512)
    """
    sims = [make(fixed=fixed, paired=p, **kw).run_to(z=z) for p in (False, True)]
    return PairedResult(sims)
