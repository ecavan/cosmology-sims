"""V2.3 (paper/ojap/V2_TESTS.md): screened nDGP boost P_nDGP/P_GR against nDGPemu
(github.com/BartolomeoF/nDGPemu, commit 8b55f30, version 1.0.1) for r_c H0 = 0.5 and 2 at
z = 1 and z = 0, and r_c H0 = 1 at z = 1 (z = 0 is B8.3). All inside nDGPemu's stated range
(H0 r_c in [0.2, 20], z in [0, 2]; cosmology inside its box).
Setup as B8.3 and V2.1: 256^3, 512 Mpc/h, seed 1, Zel'dovich start at a = 0.02, 100 PM steps,
deconv 2; the GR reference is V2.1's cached run (same initial conditions and steps).
A_s = 2.018377287135815e-9 gives sigma8 = 0.811 for this cosmology (as B8.3).
Mark (fixed before the run): max |sim / nDGPemu - 1| <= 2 % for 0.01566 <= k <= 0.5 h/Mpc, each case.
Resumable: spectra cached in v2_3_pk_*.csv."""
import os, time, importlib.metadata as md
import numpy as np
import cosmology_sims as cs
from nDGPemu import BoostPredictor

HERE = os.path.dirname(os.path.abspath(__file__))
n, box, th = 256, 512.0, int(os.environ.get("THREADS", "4"))
AS = 2.018377287135815e-09
c = cs.Cosmology()
CASES = (("N2", 2.0, (1.0, 0.0)), ("N0.5", 0.5, (1.0, 0.0)), ("N1", 1.0, (1.0,)))


def spectra(name, rc, zs):
    out = os.path.join(HERE, f"v2_3_pk_{name}.csv")
    if os.path.exists(out):
        return np.loadtxt(out, delimiter=",", ndmin=2)
    t = time.time()
    g = cs.NDGPGravity(c, rc, n=n, box=box, seed=1, a_init=0.02, steps=100, deconv=2, threads=th)
    cols = []
    for z in zs:
        ps = g.run_to(z=z).power_spectrum()
        if not cols:
            cols.append(ps.k)
        cols.append(ps.P)
        print(f"{name}: z = {z} at {time.time() - t:.0f} s", flush=True)
    arr = np.column_stack(cols)
    np.savetxt(out, arr, delimiter=",", header=f"k, P at z = {zs}; {name}; 256^3, 512 Mpc/h, seed 1, 100 steps", fmt="%.10e")
    return arr


gr = np.loadtxt(os.path.join(HERE, "v2_1_pk_GR.csv"), delimiter=",")  # k, P(z=1), P(z=0)
GRCOL = {1.0: 1, 0.0: 2}
emu = BoostPredictor()
print(f"nDGPemu {md.version('nDGPemu')}, cosmology-sims {cs.__version__}", flush=True)
ok = True
ONLY = os.environ.get("ONLY")  # run one case only (for a second process on spare cores)
for name, rc, zs in CASES:
    if ONLY and name != ONLY:
        continue
    arr = spectra(name, rc, zs)
    k = arr[:, 0]
    assert np.allclose(k, gr[:, 0])
    sel = (k >= emu.k_vals.min()) & (k <= 0.5)
    for j, z in enumerate(zs):
        sim = arr[sel, 1 + j] / gr[sel, GRCOL[z]]
        b = np.asarray(emu.predict(rc, z, {"Om": c.omega_m, "Ob": c.omega_b, "ns": c.ns, "As": AS, "h": c.h},
                                   k_out=k[sel])).ravel()
        r = sim / b
        w = float(np.max(np.abs(r - 1)))
        ok &= w <= 0.02
        i = int(np.argmax(np.abs(r - 1)))
        print(f"{name} z = {z}: worst |sim / nDGPemu - 1| = {w:.4f} at k = {k[sel][i]:.3f} "
              f"(sim {sim[i]:.4f}, emu {b[i]:.4f}); at k = 0.5: sim {sim[-1]:.4f}, emu {b[-1]:.4f}: "
              f"{'PASS' if w <= 0.02 else 'FAIL'}", flush=True)
print("V2.3 all PASS" if ok else "V2.3: at least one FAIL")
