"""cosmology-sims: cosmology experiments on a laptop (Rust core, Python front). Lengths are comoving Mpc/h."""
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
