"""The two workflows: a model file -> fit to data -> simulate -> one report page (docs/tutorial.md).

    cosmology-sims new mymodel [--from rvm]          # writes mymodel.py (commented template)
    cosmology-sims fit mymodel.py --data bao sn cmb fsigma8 [--chain]
    cosmology-sims simulate mymodel.py --n 128 --box 256 [--paired] [--field symmetron --lc 2 --zstar -0.3]
    cosmology-sims report mymodel.py                 # mymodel_report.html and mymodel_report.png

Files next to the model: NAME_fit.json (+ NAME_chain.npy), NAME_sim.npz (+ NAME_sim.json).
"""
from __future__ import annotations

import base64
import importlib.util
import io
import json
import math
import time
from pathlib import Path

import numpy as np

TEMPLATE = '''"""cosmology-sims model file: {name}. Edit E(z) (and, if you like, matter(a) and G_eff(k, a)), PARAMS and BUILTIN.
Used by: cosmology-sims fit {name}.py; cosmology-sims simulate {name}.py; cosmology-sims report {name}.py  (docs/tutorial.md)."""
import numpy as np
from cosmology_sims import likelihoods as L

NAME = "{name}"

# Use a built-in model's theory for the fits (paper one's code, incl. its early-universe treatment): "lcdm", "cpl",
# "rvm" or None to use E(z) below. With a built-in, PARAMS must be its parameters (likelihoods.models.PARAMS) + sigma8.
BUILTIN = {builtin}

# Flat priors: name -> (low, high, start). h, omega_b, omega_bc (physical densities) are required; sigma8 for f sigma8.
PARAMS = {params}


def E(z, {sig}**_):
    """H(z) / H0 for numpy z. Write late-time changes on top of LCDM with photons and neutrinos (L.lcdm_E), so the
    early universe stays LCDM's (the CMB and BAO sound horizons assume it)."""
{e_body}


def matter(a, {sig}**_):
    """a^3 rho_m(a) / rho_m(today): 1 if matter is conserved."""
{m_body}


# Optional: a scale-dependent force law for the simulation and the growth, G_eff(k, a) / G (k in h/Mpc). None = GR.
G_eff = None
'''

PRESETS = {
    "w0wa": dict(builtin="None", params='''{
    "h": (0.5, 0.9, 0.675), "omega_b": (0.0206, 0.0239, 0.02223), "omega_bc": (0.121, 0.164, 0.1414),
    "w0": (-3.0, 1.0, -0.85), "wa": (-3.0, 2.0, -0.6), "sigma8": (0.4, 1.3, 0.8),
}''', sig="h, omega_b, omega_bc, w0=-1.0, wa=0.0, ", e_body='''    e, ode = L.lcdm_E(h, omega_b, omega_bc), L.omega_de(h, omega_b, omega_bc)
    z = np.asarray(z, float)
    f_de = (1 + z) ** (3 * (1 + w0 + wa)) * np.exp(-3 * wa * z / (1 + z))
    return np.sqrt(e(z) ** 2 + ode * (f_de - 1))''', m_body="    return np.ones_like(np.asarray(a, float))"),
    "rvm": dict(builtin='"rvm"', params='''{
    "h": (0.5, 0.9, 0.677), "omega_b": (0.0206, 0.0239, 0.02223), "omega_bc_star": (0.121, 0.164, 0.1414),
    "nu": (-0.05, 0.05, 0.0), "sigma8": (0.4, 1.3, 0.8),
}''', sig="h, omega_b, omega_bc_star, nu=0.0, ", e_body='''    # running vacuum (paper one): rho_vac = rho_vac0 + nu (rho_crit(H) - rho_crit0); not used by the fits (BUILTIN)
    # nor the simulation (Cosmology(model="rvm")); kept to show the form. Late-time, matter + vacuum:
    om = omega_bc_star / h**2
    z = np.asarray(z, float)
    return np.sqrt((om * (1 + z) ** (3 * (1 - nu)) + 1 - om - nu) / (1 - nu))''',
                m_body="    return np.asarray(a, float) ** (3 * nu)"),
}


def new_model(name: str, preset: str = "w0wa", directory=".") -> Path:
    """Write NAME.py from a preset ("w0wa": a user E(z); "rvm": paper one's running vacuum through the built-in model)."""
    p = Path(directory) / f"{name}.py"
    if p.exists():
        raise FileExistsError(f"{p} exists; choose another name")
    pr = PRESETS[preset]
    p.write_text(TEMPLATE.format(name=name, **pr))
    return p


def load_model(path):
    path = Path(path)
    spec = importlib.util.spec_from_file_location(path.stem, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    for attr in ("PARAMS", "E"):
        if not hasattr(mod, attr):
            raise ValueError(f"{path} has no {attr}")
    mod.BUILTIN = getattr(mod, "BUILTIN", None)
    mod.G_eff = getattr(mod, "G_eff", None)
    mod.matter = getattr(mod, "matter", None)
    return mod


def _stem(path):
    p = Path(path)
    return p.with_name(p.stem)


def _omega_bc(p):
    return p.get("omega_bc", p.get("omega_bc_star"))


def fit_model(path, data=("bao", "sn", "cmb", "fsigma8"), chain=False, nsteps=400, nwalkers=16, burn=150, priors=()):
    """Fit the model file to the data; writes NAME_fit.json (and NAME_chain.npy). Returns the FitResult."""
    from . import likelihoods as L
    m = load_model(path)
    if m.BUILTIN:
        model = m.BUILTIN
    else:
        def model(**p):
            out = {"E": lambda z: m.E(z, **p)}
            if m.matter is not None:
                out["matter"] = lambda a: m.matter(a, **p)
            if m.G_eff is not None:   # the growth uses G_eff at k = 0.1 h/Mpc (scale-independent approximation)
                out["g_eff"] = lambda a: np.asarray([m.G_eff(np.array([0.1]), float(x), **p)[0] for x in np.atleast_1d(a)])
            return out
        model.__name__ = getattr(m, "NAME", Path(path).stem)
    t = time.time()
    res = L.fit(model, dict(m.PARAMS), data=list(data), chain=chain, nsteps=nsteps, nwalkers=nwalkers, burn=burn,
                priors=tuple(priors))
    s = _stem(path)
    out = {"model": getattr(m, "NAME", s.name), "data": list(data), "names": res.names, "best": res.best, "chi2": res.chi2,
           "parts": res.parts, "n_data": res.n_data, "chi2_lcdm": res.chi2_lcdm, "best_lcdm": res.best_lcdm,
           "dchi2": res.dchi2, "aic": res.aic, "bic": res.bic, "daic": res.daic, "dbic": res.dbic, "seconds": time.time() - t,
           "priors": list(priors), "citations": res.extra.get("citations", [])}
    if res.chain is not None:
        np.save(str(s) + "_chain.npy", res.chain)
        out["chain"] = str(s) + "_chain.npy"
        out["mean"] = dict(zip(res.names, res.chain.mean(0).tolist()))
        out["std"] = dict(zip(res.names, res.chain.std(0).tolist()))
    Path(str(s) + "_fit.json").write_text(json.dumps(out, indent=2, default=float))
    return res


def _read_fit(path):
    f = Path(str(_stem(path)) + "_fit.json")
    if not f.exists():
        raise FileNotFoundError(f"{f}: run `cosmology-sims fit {path}` first")
    return json.loads(f.read_text())


def _cosmologies(m, fit):
    """(model Cosmology, LCDM Cosmology) for the simulations from the best fits (no radiation in the PM background)."""
    import cosmology_sims as cs
    p, pl = fit["best"], fit["best_lcdm"]
    s8 = p.get("sigma8", 0.811)
    s8l = pl.get("sigma8", s8)

    def base(q, sig):
        h = q["h"]
        return dict(h=h, omega_b=q["omega_b"] / h**2, omega_m=_omega_bc(q) / h**2, sigma8=sig)
    lc = cs.Cosmology(**base(pl, s8l))
    if m.BUILTIN == "lcdm":
        mc = cs.Cosmology(**base(p, s8))
    elif m.BUILTIN == "cpl":
        mc = cs.Cosmology(**base(p, s8), model="cpl", w0=p["w0"], wa=p["wa"])
    elif m.BUILTIN == "rvm":
        from .likelihoods.models import rvm_omega_c0
        b = base(p, s8)
        b["omega_m"] = (rvm_omega_c0(p["h"], p["omega_b"], p["omega_bc_star"], p["nu"]) + p["omega_b"]) / p["h"] ** 2
        mc = cs.Cosmology(**b, model="rvm", nu=p["nu"])
    else:
        kw = {k: v for k, v in p.items()}
        om = _omega_bc(p) / p["h"] ** 2
        e0 = float(m.E(np.array([0.0]), **kw)[0])
        mc = cs.Cosmology(**base(p, s8), E=lambda a: float(m.E(np.array([1 / a - 1]), **kw)[0]) / e0,
                          matter=(lambda a: float(np.asarray(m.matter(a, **kw)))) if m.matter else None)
        mc.omega_m = om
    return mc, lc


def simulate_model(path, n=128, box=256.0, z=0.0, seed=1, steps=100, paired=False, field=None, lc=2.0, zstar=-0.3,
                   z_field=-0.2, threads=None):
    """Run the model (best fit) and LCDM (its best fit on the same data) from the same seed; measure P(k), haloes,
    voids, density slices; with field="symmetron" also the symmetron on the LCDM run. Writes NAME_sim.npz/json."""
    import cosmology_sims as cs
    m = load_model(path)
    fit = _read_fit(path)
    mc, lcos = _cosmologies(m, fit)
    mg = (lambda k, a: m.G_eff(k, a, **fit["best"])) if m.G_eff else None
    kw = dict(n=n, box=box, seed=seed, steps=steps, threads=threads)
    out, info, t0 = {}, {"n": n, "box": box, "z": z, "seed": seed, "steps": steps, "paired": paired}, time.time()
    for tag, cos, g in (("model", mc, mg), ("lcdm", lcos, None)):
        if paired:
            pair = cs.run_paired(cs.Gravity, z=z, cosmo=cos, mg=g, **kw)
            sim, ps = pair.sims[0], pair.power_spectrum()
        else:
            sim = cs.Gravity(cos, mg=g, **kw).run_to(z=z)
            ps = sim.power_spectrum()
        d = sim.density(n, 2 * box / n)
        out[f"{tag}_slice"] = d[:, :, : max(1, n // 16)].mean(2).astype("f4")
        out[f"{tag}_k"], out[f"{tag}_P"] = ps.k, ps.P
        h = cs.find_halos(sim.positions(), box, min_members=20, omega_m=cos.omega_m)
        out[f"{tag}_halo_mass"] = h.mass
        v = cs.find_voids(sim, r_s=2 * box / n, delta_v=-0.8)
        out[f"{tag}_void_R"] = v.R
        rr, prof = v.profile(sim.density(n))
        out[f"{tag}_void_profile"] = np.c_[rr, prof]
        if tag == "lcdm" and field == "symmetron":
            sy = cs.Symmetron(cs.Gravity(cos, **kw), L_C=lc, z_star=zstar).run_to(z=z_field)
            info["symmetron"] = {"L_C": lc, "z_star": zstar, "z": sy.z, **{k: float(v) for k, v in sy.measure().items()}}
            out["symmetron_chi_slice"] = sy.chi()[:, :, 0].astype("f4")
    info["seconds"] = time.time() - t0
    s = _stem(path)
    np.savez_compressed(str(s) + "_sim.npz", **out)
    Path(str(s) + "_sim.json").write_text(json.dumps(info, indent=2, default=float))
    return out, info


def _png(fig):
    b = io.BytesIO()
    fig.savefig(b, format="png", dpi=100, bbox_inches="tight")
    return base64.b64encode(b.getvalue()).decode()


def report(path):
    """One page: constraints, comparison with LCDM, w(z) and f sigma8(z) against data; with a simulation also density
    and ratio-to-LCDM slices, P/P_LCDM, halo mass function, void size function (and the symmetron). Writes
    NAME_report.html (figures embedded) and NAME_report.png."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import cosmology_sims as cs
    from .likelihoods.fsigma8 import gold2017, growth_fs8
    m = load_model(path)
    fit = _read_fit(path)
    s = _stem(path)
    p, pl = fit["best"], fit["best_lcdm"]
    simf = Path(str(s) + "_sim.npz")
    sim = dict(np.load(simf)) if simf.exists() else None
    siminfo = json.loads(Path(str(s) + "_sim.json").read_text()) if sim is not None else None
    nrow = 2 if sim is None else 4
    fig, ax = plt.subplots(nrow, 3, figsize=(14, 4.2 * nrow))
    # row 1: constraints
    if "chain" in fit and Path(fit["chain"]).exists():
        ch = np.load(fit["chain"])
        names = fit["names"]
        extra = [n for n in names if n not in ("h", "omega_b", "omega_bc", "omega_bc_star", "sigma8")]
        pairs = [(names.index(extra[0]), names.index("h"))] if extra else [(names.index("h"), names.index("omega_b"))]
        if "sigma8" in names:
            pairs.append((names.index(extra[0] if extra else "h"), names.index("sigma8")))
        for j, (a_, b_) in enumerate(pairs[:2]):
            ax[0, j].plot(ch[:, a_], ch[:, b_], ".", ms=1, alpha=0.2, color="#0072B2")
            ax[0, j].plot(p[names[a_]], p[names[b_]], "*", color="#D55E00", ms=10)
            ax[0, j].set_xlabel(names[a_]); ax[0, j].set_ylabel(names[b_])
        ax[0, 0].set_title("posterior samples (emcee)")
    else:
        ax[0, 0].text(0.5, 0.5, "no chain: cosmology-sims fit --chain", ha="center", transform=ax[0, 0].transAxes)
        ax[0, 1].axis("off")
    ax[0, 2].axis("off")
    lines = [f"{fit['model']}: {', '.join(fit['data'])} ({fit['n_data']} points)"]
    for n_ in fit["names"]:
        e = f" +- {fit['std'][n_]:.4f}" if "std" in fit else ""
        lines.append(f"{n_:>13s} = {p[n_]:.5f}{e}")
    lines += ["", "data: " + ", ".join(fit["data"]), f"chi2 = {fit['chi2']:.2f} (LCDM {fit['chi2_lcdm']:.2f})", f"delta chi2 = {fit['dchi2']:.2f}",
              f"delta AIC = {fit['daic']:.2f}   delta BIC = {fit['dbic']:.2f}", "(negative AIC/BIC: model preferred)"]
    ax[0, 2].text(0, 1, "\n".join(lines), va="top", family="monospace", fontsize=9, transform=ax[0, 2].transAxes)
    # row 2: w(z), E/E_LCDM, f sigma8
    z = np.linspace(0.0, 2.5, 120)
    mc, lcos = _cosmologies(m, fit)
    e_m = np.array([_e_pm(mc, x) for x in z])
    e_l = np.array([_e_pm(lcos, x) for x in z])
    om, oml = mc.omega_m, lcos.omega_m
    mat = (lambda a: 1.0) if mc.pm_background() is None or mc.pm_background()[1] is None else mc.pm_background()[1]
    rho_de = e_m**2 - om * (1 + z) ** 3 * np.array([mat(1 / (1 + x)) for x in z])
    w = -1 + np.gradient(np.log(np.abs(rho_de)), np.log(1 + z)) / 3
    ax[1, 0].plot(z, w, color="#D55E00", label=fit["model"]); ax[1, 0].axhline(-1, color="0.3", ls="--", label="LCDM")
    ax[1, 0].set_xlabel("z"); ax[1, 0].set_ylabel("w_eff(z) (matter as in the model)"); ax[1, 0].legend()
    ax[1, 1].plot(z, e_m / e_l, color="#D55E00"); ax[1, 1].axhline(1, color="0.3", ls="--")
    ax[1, 1].set_xlabel("z"); ax[1, 1].set_ylabel("H(z) / H_LCDM(z) (best fits)")
    zd, fd, icov, _ = gold2017()
    ax[1, 2].errorbar(zd, fd, np.sqrt(np.diag(np.linalg.inv(icov))), fmt="o", color="0.4", ms=3, label="Gold-2017")
    zz = np.linspace(0.01, 2, 80)
    for cos, lab, col, s8 in ((mc, fit["model"], "#D55E00", p.get("sigma8", 0.811)),
                              (lcos, "LCDM", "0.2", pl.get("sigma8", 0.811))):
        e = lambda x, c=cos: np.array([_e_pm(c, v) for v in np.atleast_1d(x)])
        bg = cos.pm_background()
        ax[1, 2].plot(zz, growth_fs8(e, cos.omega_m, s8, zz, matter=None if bg is None else bg[1]), color=col, label=lab)
    ax[1, 2].set_xlabel("z"); ax[1, 2].set_ylabel("f sigma8(z)"); ax[1, 2].legend(fontsize=8)
    html_sim = ""
    if sim is not None:
        box = siminfo["box"]
        ext = [0, box, 0, box]
        for j, tag in enumerate(("model", "lcdm")):
            ax[2, j].imshow(np.log10(np.maximum(sim[f"{tag}_slice"].T, 1e-3)), origin="lower", extent=ext, cmap="magma",
                            vmin=-0.8, vmax=1.0)
            ax[2, j].set_title(f"{fit['model'] if tag == 'model' else 'LCDM'}: log10(1 + delta)")
        r = np.log10(np.maximum(sim["model_slice"], 1e-3) / np.maximum(sim["lcdm_slice"], 1e-3))
        im = ax[2, 2].imshow(r.T, origin="lower", extent=ext, cmap="RdBu_r", vmin=-0.25, vmax=0.25)
        ax[2, 2].set_title("log10(rho / rho_LCDM)"); fig.colorbar(im, ax=ax[2, 2], shrink=0.8)
        k = sim["model_k"]
        ax[3, 0].semilogx(k, sim["model_P"] / sim["lcdm_P"], color="#D55E00"); ax[3, 0].axhline(1, color="0.5")
        ax[3, 0].set_xlabel("k (h/Mpc)"); ax[3, 0].set_ylabel("P / P_LCDM")
        mb = np.geomspace(1e12, 1e16, 13)
        for tag, col in (("model", "#D55E00"), ("lcdm", "0.2")):
            c, _ = np.histogram(sim[f"{tag}_halo_mass"], mb)
            sel = c > 0
            ax[3, 1].errorbar(np.sqrt(mb[1:] * mb[:-1])[sel], (c / box**3 / np.diff(np.log(mb)))[sel],
                              (np.sqrt(c) / box**3 / np.diff(np.log(mb)))[sel], color=col, capsize=2, label=tag)
            rb = np.geomspace(2 * box / siminfo["n"], 40, 9)
            cv, _ = np.histogram(sim[f"{tag}_void_R"], rb)
            sv = cv > 0
            ax[3, 2].errorbar(np.sqrt(rb[1:] * rb[:-1])[sv], (cv / box**3 / np.diff(np.log(rb)))[sv],
                              (np.sqrt(cv) / box**3 / np.diff(np.log(rb)))[sv], color=col, capsize=2,
                              label=f"{tag} ({len(sim[f'{tag}_void_R'])} voids)")
        for a_ in (ax[3, 1], ax[3, 2]):
            a_.set_xscale("log"); a_.set_yscale("log"); a_.legend(fontsize=8)
        ax[3, 1].set_xlabel("M (M_sun/h)"); ax[3, 1].set_ylabel("dn/dlnM [(h/Mpc)^3]"); ax[3, 1].set_title("FoF haloes")
        ax[3, 2].set_xlabel("R (Mpc/h)"); ax[3, 2].set_ylabel("dn/dlnR"); ax[3, 2].set_title("voids")
        html_sim = (f"<p>Simulation: {siminfo['n']}^3 particles, {box:g} Mpc/h, z = {siminfo['z']}, seed {siminfo['seed']}"
                    f"{', paired-and-fixed' if siminfo['paired'] else ''}; {siminfo['seconds']:.0f} s.</p>")
        if "symmetron" in siminfo:
            sy = siminfo["symmetron"]
            html_sim += ("<p>Symmetron on the LCDM run (L_C = {L_C}, z_* = {z_star}) at z = {z:.2f}: broken fraction "
                         "{broken_frac:.3f}, domains {domains:.0f} (condensed {domains_condensed:.0f}), wall area per "
                         "volume {wall_area_per_volume:.4f} h/Mpc.</p>").format(**sy)
    fig.suptitle(f"{fit['model']}: constraints, comparison with LCDM" + (" and simulation" if sim is not None else ""))
    fig.tight_layout()
    png = Path(str(s) + "_report.png")
    fig.savefig(png, dpi=100, bbox_inches="tight")
    rows = "".join(f"<tr><td>{n_}</td><td>{p[n_]:.5f}</td><td>{fit.get('std', {}).get(n_, float('nan')):.5f}</td></tr>"
                   for n_ in fit["names"])
    html = f"""<!doctype html><html><head><meta charset="utf-8"><title>{fit['model']} report</title>
<style>body{{font-family:system-ui,sans-serif;max-width:1100px;margin:2em auto;padding:0 16px}}td,th{{padding:2px 10px}}
img{{max-width:100%}}</style></head><body><h1>{fit['model']}</h1>
<p>Data: {', '.join(fit['data'])} ({fit['n_data']} points). Fit in {fit['seconds']:.0f} s.</p>
<p>Sources:</p><ul>{''.join(f"<li>{c}</li>" for c in fit.get('citations', []))}</ul>
<table><tr><th>parameter</th><th>best fit</th><th>chain std</th></tr>{rows}</table>
<p>chi2 = {fit['chi2']:.2f}; LCDM on the same data {fit['chi2_lcdm']:.2f}: delta chi2 = {fit['dchi2']:.2f},
delta AIC = {fit['daic']:.2f}, delta BIC = {fit['dbic']:.2f} (negative: the model is preferred).</p>{html_sim}
<img src="data:image/png;base64,{_png(fig)}"></body></html>"""
    out = Path(str(s) + "_report.html")
    out.write_text(html)
    plt.close(fig)
    return out, png


def _e_pm(cos, z):
    """E(z) of the simulations' background (no radiation) for a Cosmology."""
    bg = cos.pm_background()
    a = 1 / (1 + z)
    if bg is None:
        return math.sqrt(cos.omega_m / a**3 + 1 - cos.omega_m)
    return bg[0](a)
