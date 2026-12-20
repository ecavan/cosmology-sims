"""Analysis for the particle-mesh validation (results/pm_validation/SUMMARY.md). Reads the spectra and stats that
`pm` writes (runs/pm_validation/<tag>_a<a>.csv) and writes small CSVs to results/pm_validation/.

    python3 pm_validation.py v1|v2|v3|v4|v5|v6|v7 [--deconv D] [--runs DIR] [--res DIR]
    python3 pm_validation.py v4 --tag TAG --kmax 0.05 --out NAME      (V4 on another run, e.g. box 2048)
    python3 pm_validation.py truncate --fin IN --nin 512 --fout OUT --nout 256 --box 256
    python3 pm_validation.py v5b                                       (one-realisation np 256 vs 512)

Each subcommand prints its headline numbers and pass/fail against the fixed pass marks. Needs numpy (camb for v6).
"""
import argparse
import csv
import glob
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
from make_density import make, sigma_r, transfer_eh_nowiggle  # noqa: E402

OM, OB, H, NS, S8 = 0.315, 0.049, 0.674, 0.965, 0.811


def spec(runs, tag, a):
    f = glob.glob(f"{runs}/{tag}_a{a}.csv")
    if not f:
        f = [p for p in glob.glob(f"{runs}/{tag}_a*.csv") if abs(float(p.rsplit("_a", 1)[1][:-4]) - a) < 1e-9]
    assert f, f"no spectrum {tag} a={a} in {runs}"
    d = np.loadtxt(f[0], delimiter=",", skiprows=1)
    return d[:, 0], d[:, 1]


def a_init_of(runs, tag):
    a = sorted(float(p.rsplit("_a", 1)[1][:-4]) for p in glob.glob(f"{runs}/{tag}_a*.csv"))
    return a[0]


def growth(a):
    """Linear growth factor normalised to 1 today, as kz3d::cosmo::Background::growth (flat LCDM, no radiation)."""
    e = lambda x: np.sqrt(OM / x**3 + 1 - OM)
    raw = lambda x: e(x) * np.trapezoid((np.linspace(1e-8, x, 20001) * e(np.linspace(1e-8, x, 20001))) ** -3.0, np.linspace(1e-8, x, 20001))
    return raw(a) / raw(1.0)


def write(path, header, rows):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)
    print("wrote", path)


def verdict(ok):
    return "PASS" if ok else "FAIL"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("test")
    ap.add_argument("--deconv", type=int, default=0)
    ap.add_argument("--runs", default="runs/pm_validation")
    ap.add_argument("--res", default="results/pm_validation")
    ap.add_argument("--tag")
    ap.add_argument("--kmax", type=float, default=0.1)
    ap.add_argument("--out")
    ap.add_argument("--fin")
    ap.add_argument("--fout")
    ap.add_argument("--nin", type=int)
    ap.add_argument("--nout", type=int)
    ap.add_argument("--box", type=float, default=256.0)
    o = ap.parse_args()
    R, S, D = o.runs, o.res, o.deconv
    os.makedirs(S, exist_ok=True)

    if o.test == "v1":
        rows, bad = [], []
        for a in (0.25, 0.5, 1.0):
            k, p0 = spec(R, "v1_d0", a)
            _, p1 = spec(R, "v1_d1", a)
            _, p2 = spec(R, "v1_d2", a)
            for i in range(len(k)):
                rows.append([a, f"{k[i]:.5f}", f"{p0[i]:.5e}", f"{p1[i]:.5e}", f"{p2[i]:.5e}", f"{p1[i] / p0[i]:.4f}", f"{p2[i] / p0[i]:.4f}"])
            for name, p in (("d0", p0), ("d1", p1), ("d2", p2)):
                n = len(k)
                tail = p[-1] / p[n // 2 - 1]  # P at the mesh Nyquist shell over P at half of it
                rise = p[-1] / p[int(0.75 * n) - 1]
                print(f"a={a} {name}: P(k_Nyq)/P(k_Nyq/2) = {tail:.3f}, P(k_Nyq)/P(0.75 k_Nyq) = {rise:.3f}")
                if rise > 1.0:
                    bad.append(f"{name} power rises toward Nyquist at a={a} ({rise:.2f})")
            for name, r in (("d1", p1 / p0), ("d2", p2 / p0)):
                print(f"a={a} {name}/d0: min {r.min():.3f} max {r.max():.3f} (at k={k[r.argmax()]:.3f}); k<1: max {r[k < 1].max():.3f}")
            if (p2 / p0).max() > 2:
                bad.append(f"d2 exceeds d0 by >2 at a={a}")
        write(f"{S}/v1_deconv_ratio.csv", ["a", "k", "P_d0", "P_d1", "P_d2", "d1_over_d0", "d2_over_d0"], rows)
        print("V1 instability flags:", bad or "none")

    elif o.test == "v2":
        k, p100 = spec(R, f"v2_s100_d{D}", 1.0)
        _, p200 = spec(R, f"v1_d{D}", 1.0)
        _, p400 = spec(R, f"v2_s400_d{D}", 1.0)
        m = k < 1
        dev = np.abs(p200 / p400 - 1)[m].max()
        dev100 = np.abs(p100 / p400 - 1)[m].max()
        write(f"{S}/v2_steps.csv", ["k", "P100", "P200", "P400", "200_over_400", "100_over_400"],
              [[f"{k[i]:.5f}", f"{p100[i]:.5e}", f"{p200[i]:.5e}", f"{p400[i]:.5e}", f"{p200[i] / p400[i]:.4f}", f"{p100[i] / p400[i]:.4f}"] for i in range(len(k))])
        print(f"V2 max |P200/P400 - 1| for k<1: {dev:.4f} (mark 0.02) {verdict(dev < 0.02)}; 100 vs 400: {dev100:.4f}")

    elif o.test == "v3":
        k, p50 = spec(R, f"v1_d{D}", 1.0)
        _, p100 = spec(R, f"v3_ai100_d{D}", 1.0)
        m = k < 1
        dev = np.abs(p100 / p50 - 1)[m].max()
        write(f"{S}/v3_start.csv", ["k", "P_ainit_1/50", "P_ainit_1/100", "ratio"],
              [[f"{k[i]:.5f}", f"{p50[i]:.5e}", f"{p100[i]:.5e}", f"{p100[i] / p50[i]:.4f}"] for i in range(len(k))])
        print(f"V3 max |P(1/100)/P(1/50) - 1| for k<1: {dev:.4f} (mark 0.03) {verdict(dev < 0.03)}")

    elif o.test == "v4":
        tag = o.tag or f"v1_d{D}"
        ai = a_init_of(R, tag)
        k, pi = spec(R, tag, ai)
        rows, worst = [], 0.0
        for a in (0.25, 0.5, 1.0):
            _, p = spec(R, tag, a)
            want = (growth(a) / growth(ai)) ** 2
            for i in np.where(k < o.kmax)[0]:
                r = p[i] / pi[i] / want
                worst = max(worst, abs(r - 1))
                rows.append([a, f"{k[i]:.5f}", f"{r:.4f}"])
                print(f"V4 a={a} k={k[i]:.4f}: P/P_init / (D/D_init)^2 = {r:.4f}")
        write(f"{S}/{o.out or 'v4_linear_growth'}.csv", ["a", "k", "ratio_to_D2"], rows)
        print(f"V4 {tag} k<{o.kmax} worst |ratio - 1| = {worst:.4f} (mark 0.02) {verdict(worst < 0.02)}")

    elif o.test == "v5":
        k5, p5 = spec(R, f"v5_np512_d{D}", 1.0)
        k2, p2 = spec(R, f"v1_d{D}", 1.0)
        n = len(k2)
        r = p5[:n] / p2
        write(f"{S}/v5_np512.csv", ["k", "P_np512", "P_np256", "ratio_512_over_256"],
              [[f"{k5[i]:.5f}", f"{p5[i]:.5e}", f"{p2[i]:.5e}" if i < n else "", f"{r[i]:.4f}" if i < n else ""] for i in range(len(k5))])
        for kk in (0.1, 0.3, 0.5, 1.0, 2.0, 3.0):
            i = np.abs(k2 - kk).argmin()
            print(f"V5 k={k2[i]:.3f}: P512/P256 = {r[i]:.3f}")

    elif o.test == "v6":
        import camb
        k5, p5 = spec(R, f"v5_np512_d{D}", 1.0)
        pars = camb.set_params(H0=100 * H, ombh2=OB * H * H, omch2=(OM - OB) * H * H, mnu=0.0, num_massive_neutrinos=0,
                               ns=NS, As=2.1e-9, WantTransfer=True, kmax=20.0)
        pars.set_matter_power(redshifts=[0.0], kmax=20.0, nonlinear=False)
        r = camb.get_results(pars)
        s8 = r.get_sigma8_0()
        pars.InitPower.set_params(As=2.1e-9 * (S8 / s8) ** 2, ns=NS)
        pars.NonLinearModel.set_params(halofit_version="takahashi")
        pars.set_matter_power(redshifts=[0.0], kmax=20.0, nonlinear=True)
        res = camb.get_results(pars)
        kh_nl, _, pk_nl = res.get_matter_power_spectrum(minkh=1e-3, maxkh=10, npoints=800)
        pars.set_matter_power(redshifts=[0.0], kmax=20.0, nonlinear=False)
        res_l = camb.get_results(pars)
        kh_l, _, pk_l = res_l.get_matter_power_spectrum(minkh=1e-3, maxkh=10, npoints=800)
        print(f"camb {camb.__version__}: sigma8 after normalisation {res_l.get_sigma8_0():.4f}")
        amp = (S8 / sigma_r(8.0, OM, OB, H, NS)) ** 2
        rows = []
        for i in np.where(k5 <= 2.0)[0]:
            kk = k5[i]
            nl = np.interp(np.log(kk), np.log(kh_nl), pk_nl[0])
            lin = np.interp(np.log(kk), np.log(kh_l), pk_l[0])
            ehnw = amp * kk**NS * transfer_eh_nowiggle(kk, OM, OB, H) ** 2
            rows.append([f"{kk:.5f}", f"{p5[i]:.5e}", f"{nl:.5e}", f"{p5[i] / nl:.4f}", f"{ehnw / lin:.4f}"])
        write(f"{S}/v6_halofit{'_d%d' % D if D else ''}.csv", ["k", "P_pm_np512", "P_halofit_takahashi", "pm_over_halofit", "linear_ehnw_over_camb"], rows)
        for kk in (0.05, 0.1, 0.2, 0.5, 1.0, 1.5, 2.0):
            j = int(np.abs(np.array([float(r[0]) for r in rows]) - kk).argmin())
            print(f"V6 k={rows[j][0]}: PM/halofit {rows[j][3]}, linear EH no-wiggle / camb {rows[j][4]}")

    elif o.test == "v7":
        rows = list(csv.reader(open(f"{R}/v5_np512_d{D}_stats.csv")))
        g, _ = make(512, 256.0, 1, 2.0)
        s2 = g.var()
        ln = np.exp(g - 0.5 * s2)
        rho = ln  # as symm: 1 + delta = exp(D G - D^2 s^2 / 2), D = 1, not renormalised
        rows.append(["lognormal a=1", "512", "2.0", f"{(rho - 1).var():.6f}", f"{(rho <= 0).mean():.6f}", f"{(rho < 0.5).mean():.6f}", f"{(rho < 0.2).mean():.6f}"])
        write(f"{S}/v7_empty_regions.csv", rows[0], rows[1:])
        for r in rows:
            print(" ".join(r))
    elif o.test == "truncate":
        # keep the Fourier modes of the nin^3 field that fit an nout^3 grid (|m| < nout/2 per axis; the nout
        # Nyquist planes, which have no unique partner, are dropped); same sky, no block averaging
        nin, nout = o.nin, o.nout
        f = np.fromfile(o.fin, dtype="<f4").reshape(nin, nin, nin).astype(np.float64)
        F = np.fft.rfftn(f)
        del f
        h = nout // 2
        keep = np.r_[0:h, nin - h + 1:nin]
        G = F[np.ix_(keep, keep, np.arange(h))]  # last axis: 0..h-1 (rfft half), Nyquist plane dropped
        G = np.concatenate([G[:h], np.zeros((1, nout - 1, h), complex), G[h:]], axis=0)
        G = np.concatenate([G[:, :h], np.zeros((nout, 1, h), complex), G[:, h:]], axis=1)
        G = np.concatenate([G, np.zeros((nout, nout, 1), complex)], axis=2) * (nout / nin) ** 3
        g = np.fft.irfftn(G, s=(nout, nout, nout), axes=(0, 1, 2))
        g.astype("<f4").tofile(o.fout)
        # check: same P(k) and same phases at low k
        Fb = np.fft.rfftn(np.fromfile(o.fout, dtype="<f4").reshape(nout, nout, nout).astype(np.float64)) * (nin / nout) ** 3
        kf = 2 * np.pi / o.box
        m = np.fft.fftfreq(nout, 1.0 / nout)
        mz = np.arange(h + 1)
        mm = np.sqrt(m[:, None, None] ** 2 + m[None, :, None] ** 2 + mz[None, None, :] ** 2)
        A = F[np.ix_(keep_full(nin, nout), keep_full(nin, nout), mz)]
        rows = []
        for b in range(1, h // 2 + 1):
            sel = (np.rint(mm) == b)
            pa, pb = (np.abs(A[sel]) ** 2).mean(), (np.abs(Fb[sel]) ** 2).mean()
            dph = np.abs(np.angle(Fb[sel] / A[sel])).max()
            rows.append([f"{b * kf:.5f}", f"{pb / pa:.6f}", f"{dph:.2e}"])
        write(f"{S}/v5b_truncation_check.csv", ["k", "P_trunc_over_P_orig", "max_phase_diff_rad"], rows)
        print(f"truncate: wrote {o.fout}, rms {g.std():.3f}; shells k <= {h // 2 * kf:.3f}: P ratio {min(float(r[1]) for r in rows):.6f}..{max(float(r[1]) for r in rows):.6f}, max phase diff {max(float(r[2]) for r in rows):.1e} rad")

    elif o.test == "v5b":
        rows = []
        for a in (0.25, 0.5, 1.0):
            sp = {f"{n}d{d}": spec(R, f"v5_np512_d{d}" if n == 512 else f"v5b_np256_d{d}", a) for n in (256, 512) for d in (0, 2)}
            k = sp["256d0"][0]
            n = len(k)
            assert np.allclose(sp["512d0"][0][:n], k, rtol=1e-3), "shells differ"
            for i in range(n):
                rows.append([a, f"{k[i]:.5f}"] + [f"{sp[f'256d{x}'][1][i] / sp[f'512d{y}'][1][i]:.4f}" for x in (0, 2) for y in (0, 2)])
            for kk in (0.1, 0.3, 0.5, 1.0, 1.5):
                i = int(np.abs(k - kk).argmin())
                print(f"V5b a={a} k={k[i]:.3f}: " + " ".join(f"256d{x}/512d{y}={sp[f'256d{x}'][1][i] / sp[f'512d{y}'][1][i]:.3f}" for x in (0, 2) for y in (0, 2)))
            for x in (0, 2):
                for y in (0, 2):
                    r = sp[f"256d{x}"][1] / sp[f"512d{y}"][1][:n]
                    print(f"V5b a={a} 256d{x}/512d{y}: max |r-1| for k<1.5 = {np.abs(r[k < 1.5] - 1).max():.3f}")
        write(f"{S}/v5b_one_realisation.csv", ["a", "k", "256d0_over_512d0", "256d0_over_512d2", "256d2_over_512d0", "256d2_over_512d2"], rows)

    else:
        sys.exit(f"unknown test {o.test}")


def keep_full(nin, nout):
    """Indices of the nin grid holding the integer wavenumbers 0..nout/2-1, (nout/2 Nyquist: zero), -(nout/2-1)..-1,
    in nout-grid order; the Nyquist slot points at +nout/2 of the nin grid (compared only where it was zeroed)."""
    h = nout // 2
    return np.r_[0:h + 1, nin - h + 1:nin]


if __name__ == "__main__":
    main()
