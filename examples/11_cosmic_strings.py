"""A global-string network in the radiation era (tests B6 in STATUS.md), about 30 s. The physical equation in
conformal time on a 192^3 lattice (a = tau / tau_end, cores shrink to one cell at the end), from Gaussian noise.
Top: the scaling parameter xi = (string length / volume) t^2 (Hiramatsu et al. 2011, arXiv:1012.5502, eq. 2) against
cosmic time, with their measured xi = 0.87 +- 0.14 (abstract; 512^3 runs) as the expected plateau. Length = (2/3) x
pierced plaquettes (orientation average). Bottom: the strings at the end.
Writes 11_cosmic_strings.png."""
import matplotlib
matplotlib.use("Agg")
import numpy as np
import cosmosims as cs
from cosmosims.plotting import style, WIDTH_IN

n = 192
tau0, tau_end = 4.0, n / 2.0
s = cs.Strings(n, dx=1.0, lam=2.0, eta=1.0, amp=0.1, seed=3)
taus, xis, counts = [], [], []
tau = tau0
for t1 in np.linspace(8, tau_end, 23):
    s.evolve_radiation(tau, t1, tau_ref=tau_end)
    tau = t1
    taus.append(tau); xis.append(s.xi(tau)); counts.append(len(s.strings()))
taus, xis = np.array(taus), np.array(xis)
formed = xis < 3 * np.median(xis[-5:])   # before the network forms, xi counts noise, not strings
t = taus**2 / (2 * tau_end)
print("tau, xi:", [(round(a), round(b, 2)) for a, b in zip(taus[formed], xis[formed])])
style()
import matplotlib.pyplot as plt
fig = plt.figure(figsize=(WIDTH_IN, 10.0))
ax = fig.add_subplot(2, 1, 1)
ax.axhspan(0.87 - 0.14, 0.87 + 0.14, color="0.85", label="Hiramatsu et al. 2011: 0.87 +- 0.14")
ax.plot(t[formed], xis[formed], "o-", label="this run, 192^3")
ax.set_xlabel("cosmic time t [1/m at the end]"); ax.set_ylabel("xi = (length / volume) t^2"); ax.set_ylim(0, 1.6)
ax.legend(fontsize=10)
ax.set_title(f"The network settles at xi ~ {np.median(xis[-5:]):.2f}, below the 512^3 value\n(short dynamic range at 192^3)")
p = s.strings()
a3 = fig.add_subplot(2, 1, 2, projection="3d")
a3.scatter(p[:, 1], p[:, 2], p[:, 3], s=0.6, c="C3")
a3.set_title(f"strings at the end (tau = {tau_end:.0f}): a few long strings per horizon")
fig.savefig("11_cosmic_strings.png")
print("wrote 11_cosmic_strings.png")
