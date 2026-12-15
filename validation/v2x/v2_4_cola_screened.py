"""V2.4 (paper/ojap/V2_TESTS.md): COLA with the screened solvers against PM-200.
Setup as D4: 128^3, 256 Mpc/h, Zel'dovich start at a = 0.02, deconv 2; COLA 20 steps (uniform in a) vs PM 200 steps
(uniform in ln a) from the same start; seeds 1, 2, 3. Models: screened f(R) |f_R0| = 1e-5 and nDGP r_c H0 = 1, and
GR as a control (D4, not marked here). Mark (fixed before the run): for each screened model, the seed-mean of
P_COLA / P_PM in every shell with k <= 0.5 h/Mpc within 1 %. Resumable: spectra cached in v2_4_pk_*.csv."""
import os, time
import numpy as np
import cosmology_sims as cs

HERE = os.path.dirname(os.path.abspath(__file__))
th = int(os.environ.get("THREADS", "4"))
c = cs.Cosmology()
MODELS = {"GR": lambda **kw: cs.Gravity(c, **kw), "F5": lambda **kw: cs.FofRGravity(c, 1e-5, **kw),
          "N1": lambda **kw: cs.NDGPGravity(c, 1.0, **kw)}


def pk(model, method, seed):
    out = os.path.join(HERE, f"v2_4_pk_{model}_{method}_s{seed}.csv")
    if os.path.exists(out):
        return np.loadtxt(out, delimiter=",")
    t = time.time()
    steps = 20 if method == "cola" else 200
    g = MODELS[model](n=128, box=256.0, seed=seed, a_init=0.02, steps=steps, deconv=2, threads=th, method=method)
    ps = g.run_to(z=0).power_spectrum()
    arr = np.column_stack([ps.k, ps.P])
    np.savetxt(out, arr, delimiter=",", header=f"k, P(z=0); {model} {method} seed {seed}", fmt="%.10e")
    print(f"{model} {method} seed {seed}: {time.time() - t:.0f} s", flush=True)
    return arr


ok = True
for model in ("F5", "GR", "N1"):
    ratios = []
    for seed in (1, 2, 3):
        co, pm = pk(model, "cola", seed), pk(model, "pm", seed)
        ratios.append(co[:, 1] / pm[:, 1])
    k = co[:, 0]
    sel = k <= 0.5
    mean = np.mean(ratios, axis=0)[sel]
    se = np.std(ratios, axis=0, ddof=1)[sel] / np.sqrt(3)
    i = int(np.argmax(np.abs(mean - 1)))
    w = float(abs(mean[i] - 1))
    verdict = "control, not marked" if model == "GR" else ("PASS" if w <= 0.01 else "FAIL")
    if model != "GR":
        ok &= w <= 0.01
    print(f"{model}: worst |<P_COLA/P_PM> - 1| = {w:.4f} +- {se[i]:.4f} at k = {k[sel][i]:.3f} (k <= 0.5): {verdict}", flush=True)
print("V2.4 PASS" if ok else "V2.4: at least one FAIL")
