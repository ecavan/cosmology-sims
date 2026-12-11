"""A global-string network in the radiation era (tests B6 in STATUS.md). The physical equation in conformal time on a
512^3 lattice (a = tau / tau_end, cores shrink to one cell at the end), from Gaussian noise: run B6.4, which takes about
half an hour, so this example reads its output (validation/v2/b6_4_strings_512.csv and _end.npz, written by
validation/v2/b6_4_strings_512.py). Pass `--live N` to run an N^3 network here instead (192 takes about 30 s).
Top: the scaling parameter xi = (string length / volume) t^2 (Hiramatsu et al. 2011, arXiv:1012.5502, eq. 2) against
cosmic time, with their measured xi = 0.87 +- 0.14 (abstract; 512^3 runs). Length = (2/3) x pierced plaquettes
(orientation average). Bottom: the strings at the end.
Writes 11_cosmic_strings.png."""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import numpy as np
import cosmology_sims as cs
from cosmology_sims.plotting import style, WIDTH_IN

if "--live" in sys.argv:
    n = int(sys.argv[sys.argv.index("--live") + 1])
    tau, tau_end = 4.0, n / 2.0
    s = cs.Strings(n, dx=1.0, lam=2.0, eta=1.0, amp=0.1, seed=3)
    rows = []
    for t1 in np.linspace(8, tau_end, 40):
        s.evolve_radiation(tau, t1, tau_ref=tau_end)
        tau = t1
        rows.append((tau, tau**2 / (2 * tau_end), s.xi(tau)))
    rows, pts = np.array(rows), np.asarray(s.strings())
else:
    v = Path(__file__).resolve().parents[1] / "validation" / "v2"
    rows = np.loadtxt(v / "b6_4_strings_512.csv", delimiter=",")
    end = np.load(v / "b6_4_strings_512_end.npz")
    n, pts = int(end["n"]), end["points"]
    tau_end = n / 2.0
t, xis = rows[:, 1], rows[:, 2]
late = float(np.median(xis[-5:]))
formed = xis < 3 * late   # before the network forms, xi counts noise, not strings
print("t, xi:", [(round(float(a)), round(float(b), 2)) for a, b in zip(t[formed], xis[formed])])
style()
import matplotlib.pyplot as plt
fig = plt.figure(figsize=(WIDTH_IN, 10.0))
ax = fig.add_subplot(2, 1, 1)
ax.axhspan(0.87 - 0.14, 0.87 + 0.14, color="0.85", label="Hiramatsu et al. 2011: 0.87 +- 0.14")
ax.plot(t[formed], xis[formed], "o-", label=f"this run, {n}^3")
ax.set_xlabel("cosmic time t [1/m at the end]"); ax.set_ylabel("xi = (length / volume) t^2"); ax.set_ylim(0, 1.6)
ax.legend(fontsize=10)
lo, hi = 0.87 - 0.14, 0.87 + 0.14
rising = xis[-1] > 1.05 * xis[-5]
inside = np.flatnonzero((xis >= lo) & (xis <= hi) & formed)
enter = f", inside the band from t = {t[inside[0]]:.0f}" if len(inside) and np.all((xis[inside[0]:] >= lo) & (xis[inside[0]:] <= hi)) else ""
state = "still rising" if rising else "flat"
ax.set_title(f"{n}^3: xi = {xis[-1]:.2f} at the end{enter}; {state} over the last five outputs\n"
             f"(Hiramatsu et al.'s 512^3 scaling value is 0.87 +- 0.14)")
a3 = fig.add_subplot(2, 1, 2, projection="3d")
sub = pts[:: max(1, len(pts) // 200000)]
a3.scatter(sub[:, 1], sub[:, 2], sub[:, 3], s=0.3, c="C3")
a3.set_title(f"strings at the end (tau = {tau_end:.0f})")
fig.savefig("11_cosmic_strings.png")
print("wrote 11_cosmic_strings.png")
