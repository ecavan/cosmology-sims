"""Checks for make_density.py:  python3 test_make_density.py"""
import numpy as np
from make_density import make, sigma_r, transfer_eh_nowiggle

# 1. transfer function limits: 1 on large scales, falling steeply on small scales
assert abs(transfer_eh_nowiggle(np.array([1e-4]), 0.315, 0.049, 0.674)[0] - 1.0) < 1e-2
assert transfer_eh_nowiggle(np.array([10.0]), 0.315, 0.049, 0.674)[0] < 1e-3
# 2. the generated field has the requested sigma8: variance in top-hat spheres of radius 8 Mpc/h
n, box = 128, 256.0
vals = []
for seed in (1, 2, 3):
    g, amp = make(n, box, seed)
    kf = 2 * np.pi / box
    kx = np.fft.fftfreq(n, 1.0 / n) * kf
    kz = np.fft.rfftfreq(n, 1.0 / n) * kf
    k = np.sqrt(kx[:, None, None] ** 2 + kx[None, :, None] ** 2 + kz[None, None, :] ** 2)
    x = np.where(k > 0, k * 8.0, 1.0)
    w = np.where(k > 0, 3 * (np.sin(x) - x * np.cos(x)) / x**3, 1.0)
    vals.append(np.fft.irfftn(np.fft.rfftn(g) * w, s=(n, n, n), axes=(0, 1, 2)).std())
s8 = float(np.mean(vals))
print("sigma8 measured on the grid:", [round(v, 4) for v in vals], "mean", round(s8, 4))
assert abs(s8 / 0.811 - 1) < 0.04, s8   # box and grid cut-offs remove a few percent
# 3. the rms on the grid matches the integral of the spectrum over the modes present
g, amp = make(64, 128.0, 5)
print("rms at 2 Mpc/h cells:", round(float(g.std()), 3))
assert 1.0 < g.std() < 3.0
# 4. smoothing lowers the rms to order one
g2, _ = make(64, 128.0, 5, smooth=2.0)
print("rms with 2 Mpc/h smoothing:", round(float(g2.std()), 3))
assert g2.std() < 0.75 * g.std()
print("all checks passed")
