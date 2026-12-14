"""Stage 1 tests S1-S5 (pass marks in STAGE1.md, fixed before running). Usage: stage1_tests.py s1|s3b|s2|s4|s5a|s5b
Writes out/stage1_<test>.json; prints PASS/FAIL lines."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import linear as L  # noqa: E402
import sim  # noqa: E402
import cosmology_sims as cs  # noqa: E402
from cosmology_sims import halos  # noqa: E402

OUT = HERE / "out"
OUT.mkdir(exist_ok=True)
P1 = dict(h=0.6798066036374708, omega_b=0.022215832739135306, omega_bc_star=0.14152664139680046,
          nu=0.08804406390111266, z1=1.22, z2=2.16)
res = {}


def report(name, ok, **kw):
    res[name] = dict(pass_=bool(ok), **kw)
    print(f"{name}: {'PASS' if ok else 'FAIL'} {kw}", flush=True)


def onset_bg(nu, z_on=3.0, om_early=0.31):
    return L.onset(om_early * (1 + z_on) ** (3 * nu), nu, z_on)


def s1():
    bg0 = L.onset(0.31, 0.0, 3.0)                       # nu = 0: m = 1, E = LCDM through the user-E path
    tw = L.twin(bg0)
    kw = dict(n=64, box=256.0, steps=50)
    a = sim.run(bg0, "A", tw, **kw)                      # Cosmology(E=E0, matter=1)
    a0 = sim.run(bg0, "A", tw, no_matter=True, **kw)     # Cosmology(E=E0)
    report("S1a", np.array_equal(a["x"], a0["x"]), max_dx=float(np.abs(a["x"] - a0["x"]).max()))
    bgc = L.running_g_own(tw.om0, lambda x: 0.0 * np.asarray(x, float))
    c1 = sim.run(bgc, "C", tw, **kw)                     # mg = g(a) = 1
    c0 = sim.run(bgc, "A", tw, no_matter=True, **kw)     # same E, no mg
    report("S1b", np.array_equal(c1["x"], c0["x"]) and c1["gravity"].mg is not None,
           max_dx=float(np.abs(c1["x"] - c0["x"]).max()), g_max_dev=float(np.max(np.abs(bgc.g(np.geomspace(0.02, 1, 50)) - 1))))
    for r in ("B1", "B2"):
        b = sim.run(bg0, r, tw, **kw)
        pb, pa = b["spectra"][0.0][1], a["spectra"][0.0][1]
        d = float(np.max(np.abs(pb / pa - 1)))
        report(f"S1c_{r}", d < 1e-6, max_rel_dP=d, bitwise_positions=bool(np.array_equal(b["x"], a["x"])))


def s3b():
    bg = onset_bg(0.05)
    tw = L.twin(bg)
    kw = dict(n=64, box=256.0, steps=100)
    plain = sim.run(tw, "A", tw, mode_twin=True, **kw)
    ml = sim.run(tw, "A", tw, mode_twin=True, massless_target=bg.m, **kw)
    n0 = 64**3
    same_x = np.array_equal(ml["x"][:n0], plain["x"])
    same_p = np.array_equal(ml["spectra"][0.0][1], plain["spectra"][0.0][1])
    st = ml["stats"][0.0]
    report("S3b", same_x and same_p, positions_bitwise=bool(same_x), pk_bitwise=bool(same_p),
           injected=st["injected"], intended_weight=st["intended_weight"], expected_weight=n0 * float(bg.m(1.0) / bg.m(0.02)))


def s2(readings=("A", "B1", "B2", "C"), ex=None, tag="", cases=("onset_nu+0.05", "flipped_P1")):
    zs = (1.0, 0.5, 0.0)
    kw = dict(n=128, box=1000.0, steps=200, z_out=zs, base=cs.Cosmology(omega_m=0.31, sigma8=0.0811))
    for case, bg in (("onset_nu+0.05", onset_bg(0.05)), ("flipped_P1", L.flipped(**P1))):
        if case not in cases:
            continue
        tw = L.twin(bg)
        kw["base"] = cs.Cosmology(omega_m=float(tw.om0), sigma8=0.0811)
        t = sim.run(tw, "A", tw, mode_twin=True, **kw)
        ft = t["gravity"].pm.growth(sim.A_INIT)[1]
        gt = L.solve(tw, "A", list(zs) + [1 / sim.A_INIT - 1], start=(sim.A_INIT, ft))
        bgc = L.running_g_own(tw.om0, bg.nu, bg.cuts)
        for r, b in (("A", bg), ("B1", bg), ("B2", bg), ("C", bgc)):
            if r not in readings:
                continue
            m = sim.run(b, r, tw, exchange_kw=ex if r in ("B1", "B2") else None, **kw)
            fm = m["gravity"].pm.growth(sim.A_INIT)[1]
            gm = L.solve(b, r, list(zs) + [1 / sim.A_INIT - 1], start=(sim.A_INIT, fm))
            rows = []
            for i, z in enumerate(zs):
                exp = ((gm.D[i] / gm.D[-1]) / (gt.D[i] / gt.D[-1])) ** 2
                got = sim.large_scale_ratio(m["spectra"][z], t["spectra"][z], 0.03)
                rows.append(dict(z=z, sim=got, ode=float(exp), dev=got / float(exp) - 1))
            ok = all(abs(x["dev"]) < 0.005 for x in rows)
            report(f"S2{tag}_{case}_{r}", ok, rows=rows)
            if r == "B1":   # S3a from the same run
                devs = []
                for z in zs:
                    st = m["stats"][z]
                    a = 1 / (1 + z)
                    devs.append(st["total_weight"] * st["m_init"] / st["n0"] / float(b.m(a)) - 1)
                st0 = m["stats"][0.0]
                report(f"S3a{tag}_{case}", max(abs(d) for d in devs) < 1e-6, rel_dev=devs, injected=st0["injected"],
                       misplaced_rho_m0V=st0["misplaced"], misplaced_over_removed=(
                           st0["misplaced"] / float(b.m(1 / (1 + P1["z2"])) - b.m(1 / (1 + P1["z1"])))
                           if case == "flipped_P1" else None))


def s2_split4():
    """S2 and S3a for B1, B2 rerun with 4 created particles per unit created weight (d_inject: the onset deviation
    falls with the number of created particles). Marks unchanged."""
    s2(("B1", "B2"), dict(split=4), "_split4")


def d_split16():
    """Diagnostic, no mark: S2 onset B1, B2 with split = 16 (convergence in the number of created particles)."""
    s2(("B1", "B2"), dict(split=16), "_split16", cases=("onset_nu+0.05",))


def zhai_bg(xi=-0.27, om=0.2191, h=0.7063):
    ob = 0.0224 / h**2
    oc, ox = om - ob, 1 - om
    rc3 = lambda a: oc + xi * ox * (np.asarray(a, float) ** (3 - xi) - 1) / (3 - xi)   # rho_c a^3 / rho_crit0
    e = lambda a: np.sqrt(ob / np.asarray(a, float) ** 3 + rc3(a) / np.asarray(a, float) ** 3 + ox * np.asarray(a, float) ** (-xi))
    m = lambda a: (ob + rc3(a)) / om
    z0 = lambda a: 0 * np.asarray(a, float)
    return L.Background(e, om, m, z0, z0), ob, float(rc3(1e-8) / oc)


def s4():
    bg, ob, mratio = zhai_bg()
    n, box = 256, 256.0
    ide = cs.Cosmology(h=0.7063, omega_m=0.2191, omega_b=ob, sigma8=1.0674, ns=0.9701,
                       e_func=sim._sc(bg.e), matter_func=sim._sc(bg.m))
    lc = cs.Cosmology(h=0.6732, omega_m=0.3158, omega_b=0.0224 / 0.6732**2, sigma8=0.8120, ns=0.9661)
    out = {}
    for name, c in (("ide", ide), ("lcdm", lc)):
        g = cs.Gravity(c, n=n, box=box, seed=1, a_init=sim.A_INIT, steps=200)
        g.run_to(0.0)
        k, P, modes = cs.power_spectrum(g.pm.deposit(n, 2), box, order=2)
        h = cs.find_halos(np.array(g.pm.positions()), box, min_members=100, omega_m=c.omega_m)
        out[name] = (k, P, h, c)
    k, Pi, hi, ci = out["ide"]
    Pl, hl, cl = out["lcdm"][1], out["lcdm"][2], out["lcdm"][3]
    s = (k > 0) & (k <= 0.1)
    pr = Pi[s] / Pl[s]
    lo, hi_m = 2e13, 1e15
    def obs_exp(h, c):
        nobs = int(np.sum((h.mass >= lo) & (h.mass <= hi_m)))
        mm = np.geomspace(lo, hi_m, 400)
        nexp = float(np.trapezoid(halos.sheth_tormen(c, mm), np.log(mm)) * box**3)
        return nobs, nexp
    ni, ei = obs_exp(hi, ci)
    nl, el = obs_exp(hl, cl)
    ratio = (ni / ei) / (nl / el)
    se = ratio * np.sqrt(1 / max(ni, 1) + 1 / max(nl, 1))
    ok1 = bool(np.all(pr > 1))
    ok2 = 0.45 <= ratio <= 0.80
    report("S4", ok1 and ok2, mass_ratio_mc_early_over_today=mratio, pk_ratio_k_le_0p1=dict(
        k=k[s].tolist(), ratio=pr.tolist()), pk_ratio_k_0p5_1=[float(x) for x in (Pi / Pl)[(k > 0.5) & (k <= 1.0)]],
        halos=dict(n_ide=ni, st_ide=ei, n_lcdm=nl, st_lcdm=el, ratio_of_ratios=ratio, poisson_se=float(se)),
        part_i=ok1, part_ii=ok2)


def bc_eq29(nu, om, z):
    ol = 1 - om
    X = om * (1 + z) ** 3 + ol
    u = brentq(lambda u: u - 1 + nu * np.log(u - nu) - nu * np.log(X - nu), 0.5, 2.0, xtol=1e-15)
    g = 1 / u
    e2 = (X - nu) / (u - nu)
    return g, np.sqrt(e2)


def s5a():
    nu, om = -0.004, 0.3175
    bg = L.running_g_own(om, lambda a: nu + 0 * np.asarray(a, float))
    zz = np.linspace(0, 49, 50)
    ref = np.array([bc_eq29(nu, om, z) for z in zz])
    a = 1 / (1 + zz)
    dg = float(np.max(np.abs(bg.g(a) / ref[:, 0] - 1)))
    de = float(np.max(np.abs(bg.e(a) / ref[:, 1] - 1)))
    report("S5a", max(dg, de) < 1e-6, max_rel_g=dg, max_rel_E=de)


def s5b():
    nu, om, h = -0.004, 0.3175, 0.6711
    base = cs.Cosmology(h=h, omega_m=om, omega_b=0.049, ns=0.9624, sigma8=0.8344)
    tw = L.lcdm(om)
    bgc = L.running_g_own(om, lambda a: nu + 0 * np.asarray(a, float))
    # same amplitude at a = 1e-3 (z ~ 1000): C's linear growth to a_init relative to the twin's
    zi = 1 / sim.A_INIT - 1
    scale = float(L.solve(bgc, "C", [zi]).D[0] / L.solve(tw, "A", [zi]).D[0])
    kw = dict(n=256, box=1024.0, steps=200, z_out=(0.0,), base=base)
    t = sim.run(tw, "A", tw, mode_twin=True, **kw)
    m = sim.run(bgc, "C", tw, extra_scale=scale, **kw)
    r = sim.large_scale_ratio(m["spectra"][0.0], t["spectra"][0.0], 0.2)
    lin = float((L.solve(bgc, "C", [0.0]).D[0] / L.solve(tw, "A", [0.0]).D[0]) ** 2)
    report("S5b", 1.10 <= r <= 1.16, ratio_k_le_0p2=r, ic_scale=scale, linear_C_without_deltaG=lin)


def s5b_bc():
    """S5b rerun against C_BC (Bibiano & Croton's delta G, linear.bc_delta_g), the mark unchanged: [1.10, 1.16]."""
    import dataclasses
    nu, om, h = -0.004, 0.3175, 0.6711
    base = cs.Cosmology(h=h, omega_m=om, omega_b=0.049, ns=0.9624, sigma8=0.8344)
    tw = L.lcdm(om)
    bgc = L.running_g_own(om, lambda a: nu + 0 * np.asarray(a, float))
    g_eff, t = L.bc_delta_g(bgc)
    bgb = dataclasses.replace(bgc, g=g_eff)
    zi = 1 / sim.A_INIT - 1
    x3 = np.log(L.A_INIT)
    f3 = np.interp(x3, t["x"], np.gradient(t["delta"], t["x"])) / np.interp(x3, t["x"], t["delta"])
    gb = L.solve(bgb, "C", [zi, 0.0], start=(L.A_INIT, f3))
    gt = L.solve(tw, "A", [zi, 0.0])
    scale = float(gb.D[0] / gt.D[0])
    lin = float((gb.D[1] / gt.D[1]) ** 2)
    print(f"S5b_bc linear prediction (before the run): P ratio {lin:.4f}, ic_scale {scale:.5f}", flush=True)
    kw = dict(n=256, box=1024.0, steps=200, z_out=(0.0,), base=base)
    tr = sim.run(tw, "A", tw, mode_twin=True, **kw)
    m = sim.run(bgb, "C", tw, extra_scale=scale, **kw)
    r = sim.large_scale_ratio(m["spectra"][0.0], tr["spectra"][0.0], 0.2)
    rl = sim.large_scale_ratio(m["spectra"][0.0], tr["spectra"][0.0], 0.03)
    report("S5b_bc", 1.10 <= r <= 1.16, ratio_k_le_0p2=r, ratio_k_le_0p03=rl, ic_scale=scale, linear_C_bc=lin,
           f_today=float(t["f_eq23"][-1]))


def s7():
    """C runs with C's own initial growth rate (Pm.scale_momenta). S7a: the binding (64^3: momenta x 1.1 exactly in
    float32; scale 1 leaves the run bitwise unchanged). S7b: S2's C cases with
    ic_f = C's growing-mode f_delta at a_init, vs linear.solve from its own growing mode; S2's mark (0.5 %)."""
    import dataclasses
    bgc = L.running_g_own(0.31, lambda a: 0.05 + 0 * np.asarray(a, float))
    mk = lambda: cs.Gravity(sim.cosmo_for(bgc, "C", cs.Cosmology(omega_m=0.31, sigma8=0.811)), n=64, box=256.0,
                            seed=1, a_init=sim.A_INIT, steps=10)
    g0, g1 = mk(), mk()
    p0 = np.array(g1.pm.momenta()).copy()
    g1.pm.scale_momenta(1.1)
    scaled = bool(np.array_equal(np.array(g1.pm.momenta()), (p0 * np.float32(1.1)).astype(np.float32)))
    g1.pm.scale_momenta(1 / 1.1)
    g2 = mk()
    g2.pm.scale_momenta(1.0)
    g0.run_to(0.0)
    g2.run_to(0.0)
    report("S7a", scaled and bool(np.array_equal(np.array(g0.pm.positions()), np.array(g2.pm.positions()))),
           scaled=scaled)
    zs = (1.0, 0.5, 0.0)
    for case, bg in (("onset_nu+0.05", onset_bg(0.05)), ("flipped_P1", L.flipped(**P1))):
        tw = L.twin(bg)
        kw = dict(n=128, box=1000.0, steps=200, z_out=zs, base=cs.Cosmology(omega_m=float(tw.om0), sigma8=0.0811))
        t = sim.run(tw, "A", tw, mode_twin=True, **kw)
        ft = t["gravity"].pm.growth(sim.A_INIT)[1]
        gt = L.solve(tw, "A", list(zs) + [1 / sim.A_INIT - 1], start=(sim.A_INIT, ft))
        bgc = L.running_g_own(tw.om0, bg.nu, bg.cuts)
        f_true = float(L.solve(bgc, "C", [1 / sim.A_INIT - 1]).f_delta[0])
        m = sim.run(bgc, "C", tw, ic_f=f_true, **kw)
        gm = L.solve(bgc, "C", list(zs) + [1 / sim.A_INIT - 1])
        rows = []
        for i, z in enumerate(zs):
            exp = ((gm.D[i] / gm.D[-1]) / (gt.D[i] / gt.D[-1])) ** 2
            got = sim.large_scale_ratio(m["spectra"][z], t["spectra"][z], 0.03)
            rows.append(dict(z=z, sim=got, ode=float(exp), dev=got / float(exp) - 1))
        report(f"S7b_{case}_C", all(abs(x["dev"]) < 0.005 for x in rows), rows=rows, f_true=f_true,
               f_core=float(m["gravity"].pm.growth(sim.A_INIT)[1]))


def s5b_v():
    """S5b and S5b_bc rerun with C's own initial growth rate (s7's fix); marks unchanged, [1.10, 1.16]."""
    import dataclasses
    nu, om, h = -0.004, 0.3175, 0.6711
    base = cs.Cosmology(h=h, omega_m=om, omega_b=0.049, ns=0.9624, sigma8=0.8344)
    tw = L.lcdm(om)
    bgc = L.running_g_own(om, lambda a: nu + 0 * np.asarray(a, float))
    g_eff, t = L.bc_delta_g(bgc)
    x3 = np.log(L.A_INIT)
    f3 = np.interp(x3, t["x"], np.gradient(t["delta"], t["x"])) / np.interp(x3, t["x"], t["delta"])
    zi = 1 / sim.A_INIT - 1
    kw = dict(n=256, box=1024.0, steps=200, z_out=(0.0,), base=base)
    tr = sim.run(tw, "A", tw, mode_twin=True, **kw)
    gt = L.solve(tw, "A", [zi, 0.0])
    for name, b, start in (("S5b_v", bgc, None), ("S5b_bc_v", dataclasses.replace(bgc, g=g_eff), (L.A_INIT, f3))):
        gb = L.solve(b, "C", [zi, 0.0], start=start)
        scale, lin = float(gb.D[0] / gt.D[0]), float((gb.D[1] / gt.D[1]) ** 2)
        m = sim.run(b, "C", tw, extra_scale=scale, ic_f=float(gb.f_delta[0]), **kw)
        r = sim.large_scale_ratio(m["spectra"][0.0], tr["spectra"][0.0], 0.2)
        rl = sim.large_scale_ratio(m["spectra"][0.0], tr["spectra"][0.0], 0.03)
        report(name, 1.10 <= r <= 1.16, ratio_k_le_0p2=r, ratio_k_le_0p03=rl, linear=lin, ic_scale=scale,
               ic_f=float(gb.f_delta[0]))


def d_steps():
    """Diagnostic, no pass mark: S2's onset B1/B2 deviation at 200 vs 400 steps (time-splitting error?)."""
    zs = (1.0, 0.5, 0.0)
    bg = onset_bg(0.05)
    tw = L.twin(bg)
    for steps in (200, 400):
        kw = dict(n=128, box=1000.0, steps=steps, z_out=zs, base=cs.Cosmology(omega_m=float(tw.om0), sigma8=0.0811))
        t = sim.run(tw, "A", tw, mode_twin=True, **kw)
        ft = t["gravity"].pm.growth(sim.A_INIT)[1]
        gt = L.solve(tw, "A", list(zs) + [1 / sim.A_INIT - 1], start=(sim.A_INIT, ft))
        for r in ("B1", "B2"):
            m = sim.run(bg, r, tw, **kw)
            fm = m["gravity"].pm.growth(sim.A_INIT)[1]
            gm = L.solve(bg, r, list(zs) + [1 / sim.A_INIT - 1], start=(sim.A_INIT, fm))
            devs = [sim.large_scale_ratio(m["spectra"][z], t["spectra"][z], 0.03) /
                    float(((gm.D[i] / gm.D[-1]) / (gt.D[i] / gt.D[-1])) ** 2) - 1 for i, z in enumerate(zs)]
            res[f"d_steps_{steps}_{r}"] = devs
            print(f"d_steps {steps} {r} dev(z=1,0.5,0) = {devs}", flush=True)


def d_inject():
    """Diagnostic, no pass mark: S2's onset B deviation with the B1 flow velocity on a 2x finer mesh (smoothing of
    created velocities) and with 4x more, lighter created particles (injection noise). 200 steps, as S2."""
    zs = (1.0, 0.5, 0.0)
    bg = onset_bg(0.05)
    tw = L.twin(bg)
    kw = dict(n=128, box=1000.0, steps=200, z_out=zs, base=cs.Cosmology(omega_m=float(tw.om0), sigma8=0.0811))
    t = sim.run(tw, "A", tw, mode_twin=True, **kw)
    ft = t["gravity"].pm.growth(sim.A_INIT)[1]
    gt = L.solve(tw, "A", list(zs) + [1 / sim.A_INIT - 1], start=(sim.A_INIT, ft))
    for r, name, ex in (("B1", "flow256", dict(flow_mesh=256)), ("B1", "split4", dict(split=4)),
                        ("B2", "split4", dict(split=4))):
        m = sim.run(bg, r, tw, exchange_kw=ex, **kw)
        fm = m["gravity"].pm.growth(sim.A_INIT)[1]
        gm = L.solve(bg, r, list(zs) + [1 / sim.A_INIT - 1], start=(sim.A_INIT, fm))
        devs = [sim.large_scale_ratio(m["spectra"][z], t["spectra"][z], 0.03) /
                float(((gm.D[i] / gm.D[-1]) / (gt.D[i] / gt.D[-1])) ** 2) - 1 for i, z in enumerate(zs)]
        res[f"d_inject_{r}_{name}"] = devs
        print(f"d_inject {r} {name} dev(z=1,0.5,0) = {devs}", flush=True)


def s6():
    import stats
    zs = (0.5, 0.0)
    bg = onset_bg(0.05)
    tw = L.twin(bg)
    kw = dict(n=128, box=1000.0, steps=200, base=cs.Cosmology(omega_m=float(tw.om0), sigma8=0.0811))
    for name, b, r, twin_mode in (("LCDM_twin", tw, "A", True), ("B1_onset_nu+0.05", bg, "B1", False)):
        rows = []
        o = sim.run(b, r, tw, mode_twin=twin_mode, z_out=(), **kw)
        g = o["gravity"]
        f0 = g.pm.growth(sim.A_INIT)[1]
        lin = L.solve(b, r, list(zs), start=(sim.A_INIT, f0))
        for i, z in enumerate(zs):
            g.run_to(z)
            dk, tk = stats.fields_k(g.pm, 128, 1000.0, 1 / (1 + z), lambda a: float(b.e(a)))
            ft = stats.f_theta(stats.spectra(dk, tk, 128, 1000.0), 0.03)
            rows.append(dict(z=z, sim=ft, ode=float(lin.f_theta[i]), dev=ft / float(lin.f_theta[i]) - 1))
        report(f"S6_{name}", all(abs(x["dev"]) < 0.01 for x in rows), rows=rows)


if __name__ == "__main__":
    which = sys.argv[1]
    globals()[which]()
    json.dump(res, open(OUT / f"stage1_{which}.json", "w"), indent=1, default=float)
