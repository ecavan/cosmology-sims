"""Physical constants used by the Python layer."""
import math

C_KMS = 299792.458                    # speed of light, km/s (exact)
G_SI = 6.67430e-11                    # CODATA 2018
MPC_M = 3.0856775814913673e22         # IAU 2012: 1 pc = 648000/pi au, au = 149597870700 m
MSUN_KG = 1.98841e30                  # IAU 2015 nominal GM_sun / CODATA 2018 G
# critical density for H0 = 100 h km/s/Mpc, in (M_sun/h) / (Mpc/h)^3
RHO_CRIT = 3 * (1e5 / MPC_M) ** 2 / (8 * math.pi * G_SI) * MPC_M**3 / MSUN_KG


def require_emcee():
    """Import emcee (optional: only MCMC chains need it), or fail with the command that installs it."""
    try:
        import emcee
    except ImportError:
        raise ImportError("MCMC chains need emcee, which is not installed: pip install emcee "
                          "(or pip install 'cosmology-sims[mcmc]')") from None
    return emcee


def default_threads() -> int:
    """Threads when none are given: $COSMOLOGY_SIMS_THREADS if set (e.g. to leave cores free on a shared machine), else all."""
    import os
    return int(os.environ.get("COSMOLOGY_SIMS_THREADS", 0)) or os.cpu_count() or 1
