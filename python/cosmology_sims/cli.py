"""The `cosmology-sims` command: demo, run, compare, estimate.

    cosmology-sims demo                                  # 64^3 GR run; a window if there is a display, else a PNG
    cosmology-sims run --model fofr --n 128 --box 256 --z 0 --out runs/f5
    cosmology-sims compare --models gr,yukawa,fofr,ndgp --n 64 --box 128 --out compare.png
    cosmology-sims estimate --model ndgp --n 512          # memory and time for this machine
    cosmology-sims new mymodel [--from rvm]               # a model file to edit (docs/tutorial.md)
    cosmology-sims fit mymodel.py --data bao sn cmb fsigma8 [--chain]
    cosmology-sims simulate mymodel.py --n 128 --box 256 [--paired] [--field symmetron]
    cosmology-sims report mymodel.py                      # mymodel_report.html / .png
"""
from __future__ import annotations

import argparse
import math
import os
import sys
import time
from cosmology_sims.constants import default_threads

MODELS = {"gr": (), "yukawa": (0.3, 0.05), "fofr": (1e-5,), "ndgp": (1.0,)}
HELP_PARAM = "model parameters: yukawa beta,mu (default 0.3,0.05); fofr |f_R0| (1e-5); ndgp r_c H0 (1)"


def make(model: str, cosmo, param=None, **kw):
    import cosmology_sims as cs
    p = tuple(param) if param else MODELS[model]
    if model == "gr":
        return cs.Gravity(cosmo, **kw)
    if model == "yukawa":
        return cs.Gravity(cosmo, mg=("yukawa", *p), **kw)
    if model == "fofr":
        return cs.FofRGravity(cosmo, p[0], **kw)
    if model == "ndgp":
        return cs.NDGPGravity(cosmo, p[0], **kw)
    raise ValueError(model)


def _label(model, param=None):
    p = tuple(param) if param else MODELS[model]
    if model == "gr":
        return "GR"
    if model == "yukawa":
        return f"Yukawa beta={p[0]:g}, mu={p[1]:g}"
    return f"f(R) |f_R0|={p[0]:g}" if model == "fofr" else f"nDGP r_c H0={p[0]:g}"


def _show_or_save(fig, out, default):
    import matplotlib
    interactive = out is None and matplotlib.get_backend().lower() not in ("agg", "pdf", "svg", "ps", "cairo", "template")
    if interactive and (sys.platform == "darwin" or os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")):
        import matplotlib.pyplot as plt
        plt.show()
    else:
        fig.savefig(out or default, dpi=110, bbox_inches="tight")
        print(f"wrote {out or default}")


def cmd_demo(a):
    import cosmology_sims as cs
    t = time.time()
    sim = cs.Gravity(cs.Cosmology(), n=64, box=128, seed=a.seed, steps=60, threads=a.threads).run_to(z=0, progress=True)
    print(f"64^3 particles, 128 Mpc/h, z = 49 -> 0 in {time.time() - t:.1f} s")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(10, 4.6))
    sim.plot_slice(ax=ax[0])
    sim.power_spectrum().plot(vs="linear", ax=ax[1])
    fig.tight_layout()
    _show_or_save(fig, a.out, "cosmology_sims_demo.png")


def cmd_run(a):
    import numpy as np
    import cosmology_sims as cs
    sim = make(a.model, cs.Cosmology(), a.param, n=a.n, box=a.box, seed=a.seed, steps=a.steps, threads=a.threads)
    sim.run_to(z=a.z, progress=True, checkpoint_dir=a.checkpoint_dir, checkpoint_every=a.checkpoint_every)
    npz, js = sim.save(a.out)
    ps = sim.power_spectrum()
    np.savetxt(str(npz)[:-4] + "_pk.csv", np.c_[ps.k, ps.P, ps.modes], delimiter=",", header="k_h_per_Mpc,P_Mpc3_per_h3,modes")
    print(f"wrote {npz}, {js}, {str(npz)[:-4]}_pk.csv")


def cmd_compare(a):
    import cosmology_sims as cs
    models = a.models.split(",")
    cosmo = cs.Cosmology()
    sims = []
    for m in models:
        t = time.time()
        sims.append(make(m, cosmo, None, n=a.n, box=a.box, seed=a.seed, steps=a.steps, threads=a.threads).run_to(z=a.z))
        print(f"{m}: {time.time() - t:.1f} s")
    fig = cs.compare(sims, [_label(m) for m in models])
    _show_or_save(fig, a.out, "cosmology_sims_compare.png")


def estimate(model: str, n: int, steps: int = 200, z: float = 0.0, threads: int | None = None, param=None) -> dict:
    """Peak memory (the measured model in cosmology_sims.memory) and wall time from two short timed probes on this machine
    (64^3 and 128^3 particles, the start and a few steps each): time = fixed + c N log N, fitted to the probes, for the
    start and per step, times the number of steps to z."""
    import cosmology_sims as cs
    mem = cs.memory_estimate("gravity", n, quiet=True)
    if model in ("fofr", "ndgp"):  # the screened solvers keep a field and solver work arrays on the mesh
        mem += 48 * n**3
    probes = sorted({min(64, n), min(128, n)})
    k, meas = 3, []
    for p in probes:
        sim = make(model, cs.Cosmology(), param, n=p, box=2.0 * p, steps=steps, threads=threads)
        t0 = time.perf_counter()
        sim.pm
        t1 = time.perf_counter()
        sim.run_to(a=sim.a_init * (1 / sim.a_init) ** (k / steps))
        meas.append((p**3 * math.log(p**3), t1 - t0, (time.perf_counter() - t1) / k))
    x = n**3 * math.log(n**3)

    def extrap(i):
        if len(meas) == 1:
            return meas[0][i]
        (x1, *t1), (x2, *t2) = meas
        c = max((t2[i - 1] - t1[i - 1]) / (x2 - x1), 0.0)
        return max(t2[i - 1] + c * (x - x2), t2[i - 1])

    start, step = extrap(1), extrap(2)
    nsteps = max(1, round(steps * math.log((1 / (1 + z)) / sim.a_init) / math.log(1 / sim.a_init)))
    return {"memory_gb": mem / 1e9, "start_s": start, "step_s": step, "steps": nsteps, "total_s": start + step * nsteps,
            "probe_n": probes[-1]}


def cmd_estimate(a):
    e = estimate(a.model, a.n, a.steps, a.z, a.threads, param=a.param)
    t = e["total_s"]
    human = f"{t / 3600:.1f} h" if t > 5400 else f"{t / 60:.1f} min" if t > 90 else f"{t:.0f} s"
    print(f"{a.model} n = {a.n}: memory about {e['memory_gb']:.1f} GB (Linux; macOS may show up to 1.45x); "
          f"time about {human} ({e['steps']} steps of ~{e['step_s']:.2g} s, start ~{e['start_s']:.2g} s; "
          f"from 64^3 and {e['probe_n']}^3 probes on this machine, threads = {a.threads or default_threads()}; rough, +-50 %)")


def cmd_new(a):
    from cosmology_sims.workflow import new_model
    p = new_model(a.name, a.preset)
    print(f"wrote {p}: edit E(z), PARAMS (and BUILTIN, G_eff); then `cosmology-sims fit {p}`")


def cmd_fit(a):
    from cosmology_sims.workflow import fit_model
    res = fit_model(a.model, data=a.data, chain=a.chain, nsteps=a.nsteps, nwalkers=a.nwalkers, burn=a.burn,
                    priors=a.priors)
    print(res.summary())
    print("data and priors used:\n  " + "\n  ".join(res.extra.get("citations", [])))


def cmd_simulate(a):
    from cosmology_sims.workflow import simulate_model
    _, info = simulate_model(a.model, n=a.n, box=a.box, z=a.z, seed=a.seed, steps=a.steps, paired=a.paired, field=a.field,
                             lc=a.lc, zstar=a.zstar, z_field=a.z_field, threads=a.threads)
    print(f"simulated in {info['seconds']:.0f} s" + (f"; symmetron: {info['symmetron']}" if "symmetron" in info else ""))


def cmd_report(a):
    from cosmology_sims.workflow import report
    html, png = report(a.model)
    print(f"wrote {html} and {png}")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="cosmology-sims", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--seed", type=int, default=1)
    common.add_argument("--threads", type=int, default=None, help="default: all cores")
    d = sub.add_parser("demo", parents=[common], help="64^3 GR run: density slice and P(k)")
    d.add_argument("--out", help="write this PNG instead of opening a window")
    d.set_defaults(f=cmd_demo)
    for name, f, hlp in (("run", cmd_run, "one run, saved as OUT.npz / OUT.json / OUT_pk.csv"),
                         ("compare", cmd_compare, "the same initial conditions under several models")):
        r = sub.add_parser(name, parents=[common], help=hlp)
        if name == "run":
            r.add_argument("--model", choices=MODELS, default="gr")
            r.add_argument("--param", type=lambda s: [float(x) for x in s.split(",")], help=HELP_PARAM)
            r.add_argument("--checkpoint-dir", dest="checkpoint_dir")
            r.add_argument("--checkpoint-every", dest="checkpoint_every", type=int, default=10)
            r.add_argument("--out", required=True)
        else:
            r.add_argument("--models", default="gr,yukawa,fofr,ndgp")
            r.add_argument("--out", help="write this PNG instead of opening a window")
        r.add_argument("--n", type=int, default=64)
        r.add_argument("--box", type=float, default=128.0)
        r.add_argument("--z", type=float, default=0.0)
        r.add_argument("--steps", type=int, default=60)
        r.set_defaults(f=f)
    e = sub.add_parser("estimate", parents=[common], help="memory and time of a run on this machine")
    e.add_argument("--model", choices=MODELS, default="gr")
    e.add_argument("--param", type=lambda s: [float(x) for x in s.split(",")], help=HELP_PARAM)
    e.add_argument("--n", type=int, required=True)
    e.add_argument("--z", type=float, default=0.0)
    e.add_argument("--steps", type=int, default=200)
    e.set_defaults(f=cmd_estimate)
    nw = sub.add_parser("new", help="write a model file to edit")
    nw.add_argument("name")
    nw.add_argument("--from", dest="preset", choices=["w0wa", "rvm"], default="w0wa",
                    help="w0wa: your own E(z) (default); rvm: paper one's running vacuum")
    nw.set_defaults(f=cmd_new)
    ft = sub.add_parser("fit", help="fit a model file to data")
    ft.add_argument("model")
    ft.add_argument("--data", nargs="+", default=["bao", "sn", "cmb", "fsigma8"],
                    help="any of bao, sn (Pantheon+) or pantheon+ / union3 / des5y, cmb, fsigma8")
    ft.add_argument("--priors", nargs="*", default=[], choices=["h0_shoes", "bbn"],
                    help="optional Gaussian priors (off by default): SH0ES H0, BBN omega_b")
    ft.add_argument("--chain", action="store_true", help="also an emcee chain (for the report's constraints)")
    ft.add_argument("--nsteps", type=int, default=400)
    ft.add_argument("--nwalkers", type=int, default=16)
    ft.add_argument("--burn", type=int, default=150)
    ft.set_defaults(f=cmd_fit)
    sm = sub.add_parser("simulate", parents=[common], help="simulate the best fit and LCDM from the same seed")
    sm.add_argument("model")
    sm.add_argument("--n", type=int, default=128)
    sm.add_argument("--box", type=float, default=256.0)
    sm.add_argument("--z", type=float, default=0.0)
    sm.add_argument("--steps", type=int, default=100)
    sm.add_argument("--paired", action="store_true", help="paired-and-fixed initial conditions (Angulo & Pontzen 2016)")
    sm.add_argument("--field", choices=["symmetron"], help="also a field on the LCDM run")
    sm.add_argument("--lc", type=float, default=2.0, help="symmetron Compton length L_C (Mpc/h)")
    sm.add_argument("--zstar", type=float, default=-0.3, help="symmetron transition redshift")
    sm.add_argument("--z-field", dest="z_field", type=float, default=-0.2, help="redshift the field is run to")
    sm.set_defaults(f=cmd_simulate)
    rp = sub.add_parser("report", help="one page: constraints, comparison with LCDM, simulation")
    rp.add_argument("model")
    rp.set_defaults(f=cmd_report)
    a = ap.parse_args(argv)
    a.f(a)


if __name__ == "__main__":
    main()
