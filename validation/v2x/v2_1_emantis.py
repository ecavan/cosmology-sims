"""V2.1 / V2.2 (paper/ojap/V2_TESTS.md): screened Hu-Sawicki f(R) boost P_fR/P_GR against e-MANTIS 1.4.0
for |f_R0| = 1e-4, 1e-5, 1e-6 at z = 1 and z = 0.
Setup as B7.2: 256^3, 512 Mpc/h, seed 1, Zel'dovich start at a = 0.02, 100 PM steps (uniform in ln a), deconv 2,
each f(R) run from the same initial conditions as the GR run. Mark (fixed before the run): max |sim / e-MANTIS - 1|
<= 2 % for e-MANTIS's lowest k bin <= k <= 0.5 h/Mpc, each case. Resumable: spectra cached in v2_1_pk_*.csv."""
import os, sys, time, importlib.metadata as md
import numpy as np
import cosmology_sims as cs
from emantis import FofrBoost

HERE = os.path.dirname(os.path.abspath(__file__))
n, box, th = 256, 512.0, int(os.environ.get("THREADS", "4"))
c = cs.Cosmology()
ZS = (1.0, 0.0)


def spectra(name, fr0):
    out = os.path.join(HERE, f"v2_1_pk_{name}.csv")
    if os.path.exists(out):
        return np.loadtxt(out, delimiter=",")
    t = time.time()
    kw = dict(n=n, box=box, seed=1, a_init=0.02, steps=100, deconv=2, threads=th)
    g = cs.Gravity(c, **kw) if fr0 is None else cs.FofRGravity(c, fr0, **kw)
    cols = []
    for z in ZS:
        ps = g.run_to(z=z).power_spectrum()
        if not cols:
            cols.append(ps.k)
        cols.append(ps.P)
        print(f"{name}: z = {z} at {time.time() - t:.0f} s", flush=True)
    arr = np.column_stack(cols)
    np.savetxt(out, arr, delimiter=",", header=f"k, P(z=1), P(z=0); {name}; 256^3, 512 Mpc/h, seed 1, 100 steps", fmt="%.10e")
    return arr


gr = spectra("GR", None)
emu = FofrBoost(verbose=False)
ok = True
print(f"emantis {md.version('emantis')}, cosmology-sims {cs.__version__}")
for name, fr0 in (("F5", 1e-5), ("F4", 1e-4), ("F6", 1e-6)):
    fr = spectra(name, fr0)
    k = fr[:, 0]
    sel = (k >= emu.kbins.min()) & (k <= 0.5)
    for j, z in enumerate(ZS):
        sim = fr[sel, 1 + j] / gr[sel, 1 + j]
        b = np.asarray(emu.predict_boost(c.omega_m, c.sigma8, -np.log10(fr0), 1 / (1 + z), k=k[sel])).ravel()
        r = sim / b
        w = float(np.max(np.abs(r - 1)))
        ok &= w <= 0.02
        i = int(np.argmax(np.abs(r - 1)))
        print(f"{name} z = {z}: worst |sim / e-MANTIS - 1| = {w:.4f} at k = {k[sel][i]:.3f} "
              f"(sim {sim[i]:.4f}, emu {b[i]:.4f}); at k = 0.5: sim {sim[-1]:.4f}, emu {b[-1]:.4f}: "
              f"{'PASS' if w <= 0.02 else 'FAIL'}", flush=True)
print("V2.1/V2.2 all PASS" if ok else "V2.1/V2.2: at least one FAIL")
