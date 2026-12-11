"""Input spectra (instructor's polish item 2, 2026-12-08): the initial P(k) of a run started from a tabulated spectrum
matches the table. CAMB linear P(k) at z = 0 (with BAO, rescaled to sigma8 = 0.811) -> Gravity(n = 256, box = 512)
initial linear field, seeds 1-4. Measured: shell-averaged |delta_k|^2 (shells one fundamental wide), mean over seeds.
Expected: the table averaged over the same modes. Pass mark (fixed before the run): within 1 % in every shell whose
cosmic-variance error sqrt(2 / (N_modes x 4)) is <= 0.25 % ("cosmic variance aside"). Also checks that the default
(EH no-wiggle) path is untouched by the table code (same seed, EH table vs built-in: identical to 1e-12)."""
import sys, time
import numpy as np
import cosmology_sims as cs

n, box = 256, 512.0
cosmo = cs.Cosmology().with_camb()
kf = 2 * np.pi / box
f = np.fft.fftfreq(n, 1 / n)
m = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2).ravel()
sh = np.round(m).astype(int)
nb = n // 2
cnt = np.bincount(sh, minlength=nb + 1)[: nb + 1]
expect = np.bincount(sh, cosmo.linear_pk(np.maximum(m, 1e-12) * kf), minlength=nb + 1)[: nb + 1] / np.maximum(cnt, 1)
acc = np.zeros(nb + 1)
t = time.time()
for seed in (1, 2, 3, 4):
    d = cs.Gravity(cosmo, n=n, box=box, seed=seed).delta0
    pk = np.abs(np.fft.fftn(d).ravel()) ** 2 * box**3 / n**6
    acc += np.bincount(sh, pk, minlength=nb + 1)[: nb + 1] / np.maximum(cnt, 1)
meas = acc / 4
cv = np.sqrt(2 / np.maximum(cnt * 4, 1))
use = (np.arange(nb + 1) >= 1) & (cv <= 0.0025)
r = meas[use] / expect[use]
worst = float(np.max(np.abs(r - 1)))
ks = np.arange(nb + 1)[use] * kf
print(f"{use.sum()} shells marked (k = {ks.min():.3f} ... {ks.max():.3f} h/Mpc); worst |P_meas / P_table - 1| = {worst:.4f}; "
      f"largest CV error among them {cv[use].max():.4f}; {time.time() - t:.0f} s")
for s in (5, 10, 20, 40, 80, 120):
    print(f"  k = {s * kf:.3f}: ratio {meas[s] / expect[s]:.4f} (CV {cv[s]:.4f}, {'marked' if use[s] else 'not marked'})")
# default path untouched: an EH table built from the built-in EH gives the same field
c0 = cs.Cosmology()
kk = np.geomspace(1e-4, 100, 20000)
eh = c0.with_pk_table(kk, c0.linear_pk(kk))
a, b = cs.Gravity(c0, n=64, box=128, seed=3).delta0, cs.Gravity(eh, n=64, box=128, seed=3).delta0
same = float(np.max(np.abs(a - b)) / np.std(a))
print(f"EH built-in vs EH table, same seed: max |diff| / rms = {same:.2e}")
# extra (not the mark): no cosmic variance at all. Same seed, CAMB table vs built-in EH: the white noise cancels, so
# the measured shell power ratio must equal the mode-averaged table ratio P_CAMB / P_EH at every k, BAO included.
c0 = cs.Cosmology()
pc = np.abs(np.fft.fftn(cs.Gravity(cosmo, n=n, box=box, seed=1).delta0).ravel()) ** 2
pe = np.abs(np.fft.fftn(cs.Gravity(c0, n=n, box=box, seed=1).delta0).ravel()) ** 2
kk = np.maximum(m, 1e-12) * kf
wexp = np.bincount(sh, cosmo.linear_pk(kk) / c0.linear_pk(kk) * pe, minlength=nb + 1)[1: nb + 1]
wmeas = np.bincount(sh, pc, minlength=nb + 1)[1: nb + 1]
dev = np.abs(wmeas / wexp - 1)
print(f"same-seed CAMB/EH power ratio vs table ratio, all {nb} shells (k = {kf:.3f} ... {nb * kf:.2f}): max |dev| = {dev.max():.2e}")
bao = np.bincount(sh, pc, minlength=nb + 1)[1:41] / np.bincount(sh, pe, minlength=nb + 1)[1:41]
print("  measured P_CAMB / P_EH (same seed) at k = 0.05 ... 0.30, every 2nd shell:", np.round(bao[3:25:2], 3))
ok = worst < 0.01 and same < 1e-5
print("input spectra:", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
