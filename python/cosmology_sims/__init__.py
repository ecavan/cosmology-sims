"""cosmology-sims: gravity and fields-on-gravity simulations on a laptop (Rust core, Python front).

    import cosmology_sims as cs
    cosmo = cs.Cosmology(h=0.674, omega_m=0.315, sigma8=0.811)
    sim = cs.Gravity(cosmo, n=128, box=256, seed=1).run_to(z=0)
    sim.power_spectrum().plot(vs="linear")
    field = cs.Symmetron(sim, L_C=2, z_star=-0.3).run_to(z=-0.2)

Lengths are comoving Mpc/h. Paper one's archived code is at tag v1.0.1 of this repository (DOI in CITATION.cff).
"""
from . import _core
from .cosmology import Cosmology
from .compare import compare
from .growth import Growth, growth
from .voids import Voids, find_voids
from .rsd import Multipoles, rsd_multipoles
from .fields import Lattice, Symmetron
from .fofr import FofRGravity
from .gravity import Gravity, PairedResult, run_paired
from .halos import Halos, find_halos
from .io import load, save
from .memory import memory_estimate
from .ndgp import NDGPGravity
from .spectrum import PowerSpectrum, power_spectrum
from .screened import ScreenedField
from .strings import Strings

__version__ = _core.__version__
__git_hash__ = _core.__git_hash__

__all__ = ["Cosmology", "Gravity", "FofRGravity", "NDGPGravity", "Halos", "find_halos", "Symmetron", "Lattice", "Strings", "ScreenedField", "PowerSpectrum", "power_spectrum", "save", "load",
           "memory_estimate", "compare", "run_paired", "PairedResult", "growth", "Growth", "find_voids", "Voids", "rsd_multipoles", "Multipoles", "__version__", "__git_hash__"]
