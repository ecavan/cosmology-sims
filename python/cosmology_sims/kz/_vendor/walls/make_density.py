"""Linear density contrast today on an n^3 periodic grid, with the LCDM power spectrum.

    python3 make_density.py --n 256 --box 128 --seed 1 --out g_n256_box128_s1.f32

Writes little-endian float32, n^3 values, x fastest: the format `symm --landscape` reads.
Spectrum: P(k) ~ k^ns T(k)^2 with the Eisenstein & Hu (1998) no-wiggle transfer function,
normalised to sigma8. --smooth R applies a Gaussian filter exp(-k^2 R^2 / 2) (default 2 Mpc/h). `symm` turns this linear field
into a density with the lognormal map 1 + delta = exp(D G - D^2 s^2 / 2) (Coles & Jones 1991), which is a
fair mock only when the rms s of G is of order one or less: at 0.5 Mpc/h cells the unsmoothed linear rms is
about 4, far outside that range. The smoothing radius therefore sets the smallest voids and is a modelling
choice to be scanned, not a derived number. Needs numpy only.
"""
import argparse
import numpy as np


def transfer_eh_nowiggle(k, om, ob, h, tcmb=2.7255):
    """Eisenstein & Hu 1998, eqs. 26, 28-31. k in h/Mpc."""
    omh2, obh2, fb = om * h * h, ob * h * h, ob / om
    theta = tcmb / 2.7
    s = 44.5 * np.log(9.83 / omh2) / np.sqrt(1.0 + 10.0 * obh2**0.75)  # Mpc
    alpha = 1.0 - 0.328 * np.log(431.0 * omh2) * fb + 0.38 * np.log(22.3 * omh2) * fb * fb
    kmpc = k * h
    gamma = om * h * (alpha + (1.0 - alpha) / (1.0 + (0.43 * kmpc * s) ** 4))
    q = k * theta * theta / gamma
    l0 = np.log(2.0 * np.e + 1.8 * q)
    c0 = 14.2 + 731.0 / (1.0 + 62.5 * q)
    return l0 / (l0 + c0 * q * q)


def sigma_r(r, om, ob, h, ns):
    """rms of the unnormalised spectrum in a top-hat sphere of radius r (Mpc/h)."""
    k = np.logspace(-4, 2, 4000)
    x = k * r
    w = 3.0 * (np.sin(x) - x * np.cos(x)) / x**3
    integrand = k**3 * k**ns * transfer_eh_nowiggle(k, om, ob, h) ** 2 * w * w / (2.0 * np.pi**2)
    return np.sqrt(np.trapezoid(integrand, np.log(k)))


def make(n, box, seed, smooth=0.0, om=0.315, ob=0.049, h=0.674, ns=0.965, sigma8=0.811):
    amp = (sigma8 / sigma_r(8.0, om, ob, h, ns)) ** 2
    kf = 2.0 * np.pi / box
    kx = np.fft.fftfreq(n, 1.0 / n) * kf
    kz = np.fft.rfftfreq(n, 1.0 / n) * kf
    k = np.sqrt(kx[:, None, None] ** 2 + kx[None, :, None] ** 2 + kz[None, None, :] ** 2)
    pk = np.zeros_like(k)
    nz = k > 0
    pk[nz] = amp * k[nz] ** ns * transfer_eh_nowiggle(k[nz], om, ob, h) ** 2
    rng = np.random.default_rng(seed)
    white = np.fft.rfftn(rng.standard_normal((n, n, n)))  # <|white_k|^2> = n^3
    # delta(x) = (1/V) sum_k delta_k e^{ikx}, <|delta_k|^2> = V P(k); numpy's irfftn divides by n^3
    delta_k = white * np.sqrt(pk * n**3 / box**3) * np.exp(-0.5 * (k * smooth) ** 2)
    return np.fft.irfftn(delta_k, s=(n, n, n), axes=(0, 1, 2)), amp


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--box", type=float, required=True, help="comoving side, Mpc/h")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--smooth", type=float, default=2.0, help="Gaussian smoothing radius, Mpc/h (0 = none)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    g, _ = make(a.n, a.box, a.seed, a.smooth)
    g.astype("<f4").tofile(a.out)  # C order [z, y, x]: x fastest
    print(f"wrote {a.out}: n={a.n} box={a.box} Mpc/h cell={a.box / a.n:.3f} Mpc/h smooth={a.smooth} Mpc/h rms={g.std():.3f} min={g.min():.2f} max={g.max():.2f}")
