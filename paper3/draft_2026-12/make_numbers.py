"""Every number of the paper 3 article, computed from committed outputs only.

    python make_numbers.py              writes numbers.tex (one \\newcommand per number, with its source)
    python make_numbers.py --check      exit 1 if numbers.tex is not what the script would write

Band ratios, E, g, spacing and box changes, history fractions and R(k) are recomputed from the committed spectra
(paper3/out/**/result.npz) at full precision. Fits, large-scale offsets, validity checks and halo counts are read from
the scorers' text files. Registered marks are read from the registration text, settings from result.json or the code.
A number whose source line changes or disappears stops the script. NAMES (bottom) says how each value is printed.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
P3 = HERE.parent
OUT = P3 / "out"
sys.path.insert(0, str(HERE))
import r_of_k as rk  # noqa: E402

V = {}                                       # key -> (value: float, int or printed str, source)
PM = r"\s*±\s*"
F = r"([+-]?\d+(?:\.\d+)?)"


def put(key, value, src, se=None, n=None):
    for k, v in ((key, value), (key + ".se", se), (key + ".n", n)):
        if v is not None:
            assert k not in V, k
            V[k] = (v, src)


def text(rel):
    return (P3 / rel).read_text()


def grab(rel, pattern, *keys):
    """the groups of the single match of `pattern` in the file, stored as printed"""
    m = re.findall(pattern, text(rel))
    assert len(m) == 1, (rel, pattern, len(m))
    g = m[0] if isinstance(m[0], tuple) else (m[0],)
    assert len(g) == len(keys), (rel, pattern, g)
    for k, v in zip(keys, g):
        if k:
            put(k, v, rel)


def mse(x):
    x = np.asarray(x, float)
    return x.mean(), x.std(ddof=1) / len(x) ** 0.5, len(x)


def stat(key, x, src, scale=100.0):
    m, s, n = mse(x)
    put(key, scale * m, src, scale * s, n)


def unpaired(key, a, b, src):
    """ratio of two independent means, minus 1, in %"""
    (m, s, _), (r, t, _) = mse(a), mse(b)
    q = m / r
    put(key, 100 * (q - 1), src, 100 * q * ((s / m) ** 2 + (t / r) ** 2) ** 0.5)


def real(a, b):
    return [f"s{s}{p}" for s in range(a, b + 1) for p in "pm"]


_cache = {}


def spec(dirs, job, z="0.0000"):
    for d in dirs.split():
        f = OUT / d / job / "result.npz"
        if f.exists():
            if (f, z) not in _cache:
                _cache[f, z] = np.load(f)[f"pk_{z}"]
            return _cache[f, z]
    raise FileNotFoundError((dirs, job))


def ratio(a, b, lo=0.5, hi=1.0):
    k, P, N = a
    s = (k > lo) & (k <= hi)
    assert np.array_equal(N[s], b[2][s])
    return float((N[s] * P[s] / b[1][s]).sum() / N[s].sum())


def R(rule, x, dirs, da=None, tag="nu+0.05_s8", z="0.0000", ref="A", **kw):
    return np.array([ratio(spec(dirs, f"{rule}_{tag}_{i}", z), spec(da or dirs, f"{ref}_{tag}_{i}", z), **kw) for i in x])


# ---------------------------------------------------------------- band ratios by configuration (nu = +0.05, fixed sigma8)
LC = "production round3/x2_s8 round3/x13_s8 round3/x14_s8"
LM = "round3/b_512 round5/item4 round5/item1"
MF = "round4/box256 round6/item3"
s = "paper3/out/{%s}/*/result.npz"
r = {"HomLC": R("B1", real(1, 4), LC), "HomLCMore": R("B1", real(1, 24), LC), "RestLC": R("B2", real(1, 4), LC),
     "RestLCMore": R("B2", real(1, 24), LC), "SecLC": R("B1p", real(1, 4), "round6/b1p_512box", LC),
     "HomLM": R("B1", real(1, 4), LM), "HomLMMid": R("B1", real(1, 6), LM), "HomLMAll": R("B1", real(1, 8), LM),
     "RestLM": R("B2", real(1, 4), LM), "HomMM": R("B1", real(101, 148), "round5/item3"),
     "HomMF": R("B1", real(1, 4), MF), "HomMFMore": R("B1", real(1, 9), MF)}
for v, b in (("Hom", "B1"), ("Rest", "B2"), ("Sec", "B1p")):
    r[v + "SM"], r[v + "SF"] = R(b, real(201, 296), "round6/item1"), R(b, real(201, 400), "round6/item2")
where = {"LC": LC, "LM": LM, "MM": "round5/item3", "MF": MF, "SM": "round6/item1", "SF": "round6/item2"}
for k, x in r.items():
    c = re.sub("Hom|Rest|Sec|More|Mid|All", "", k)
    stat("R" + k, x, s % where[c].replace(" ", ","), 1.0)
stat("Order", r["RestLM"] - r["HomLM"], s % LM.replace(" ", ","), 1.0)
stat("cSpacingHomFour", r["HomLM"][:4] / r["HomLC"][:4] - 1, s % "production,round3/b_512")
stat("cSpacingHomEight", r["HomLM"] / r["HomLC"] - 1, s % "production,round3/b_512")
stat("cSpacingHom", r["HomLMMid"] / r["HomLCMore"][:12] - 1, s % "production,round3/x2_s8,round3/b_512")
stat("cSpacingRest", r["RestLM"] / r["RestLC"] - 1, s % "production,round3/b_512,round5/item1")
unpaired("cBoxSpacingFirst", r["HomMF"], r["HomLM"], s % "round4/box256,round3/b_512")
unpaired("cBox", r["HomMM"], r["HomLMMid"], s % "round5/item3,round3/b_512")
unpaired("cBoxSmall", r["HomSM"], r["HomMM"], s % "round6/item1,round5/item3")
unpaired("cBoxSpacing", r["HomMFMore"], r["HomLMAll"], s % "round4/box256,round6/item3,round3/b_512,round5/item4")
for v in ("Hom", "Rest", "Sec"):
    stat("cFine" + v, r[v + "SF"][:192] / r[v + "SM"] - 1, s % "round6/item1,round6/item2")
    m, e = V["cFine" + v][0], V["cFine" + v + ".se"][0]
    put("cFine" + v + "Bound", abs(m) + 2 * e, "|mean| + 2 SE of cFine" + v)
put("cBoxSpacingBound", abs(V["cBoxSpacing"][0]) + 2 * V["cBoxSpacing.se"][0], "|mean| + 2 SE of cBoxSpacing")
put("cDifference", V["cFineHom"][0] - V["cBoxSpacing"][0], "cFineHom - cBoxSpacing",
    (V["cFineHom.se"][0] ** 2 + V["cBoxSpacing.se"][0] ** 2) ** 0.5)
X9 = real(41, 42)
f9, m9 = R("B1", X9, "round9b/b512"), R("B1", X9, "round9b/b256")
stat("cSameBox", f9 / m9 - 1, s % "round9b/b512,round9b/b256")
pool = np.concatenate([r["HomMFMore"], f9])
put("nPool", len(pool), s % "round4/box256,round6/item3,round9b/b512")
unpaired("cPool", pool, r["HomMM"], s % "round4/box256,round6/item3,round9b/b512,round5/item3")
unpaired("cPoolRef", pool, r["HomLMAll"], s % "round4/box256,round6/item3,round9b/b512,round3/b_512,round5/item4")
TW = {"A": "Loc", "B1": "Hom", "B2": "Rest"}
for v, k in TW.items():
    a = np.array([ratio(spec("round2_n512", f"{v}_nu+0.05_fa_{x}"), spec("round2_n512", f"twin_onset_fa_{x}")) for x in real(1, 2)])
    b = np.array([ratio(spec("production", f"{v}_nu+0.05_fa_{x}"), spec("production", f"twin_onset_fa_{x}")) for x in real(1, 2)])
    stat("cFixedAmp" + k, a / b - 1, s % "round2_n512,production")
# ---------------------------------------------------------------- the two particle schemes
for c, d, x in (("LC", "round6/b1p_512box", real(1, 4)), ("SM", "round6/item1", real(201, 296)), ("SF", "round6/item2", real(201, 400))):
    stat("g" + c, R("B1p", x, d, "production" if c == "LC" else d, ref="B1") - 1, s % d)
stat("gSameSeeds", R("B1p", real(1, 2), "round6/b1p_512box", "production", ref="B1") - 1, s % "round6/b1p_512box,production")
FA = "round6/item0b/b1prime_pod"
stat("gFixedAmp", R("B1p", real(1, 2), FA, "production", "nu+0.05_fa", ref="B1") - 1, s % (FA + ",production"))
stat("gLarge", R("B1p", real(1, 4), "round6/b1p_512box", "production", ref="B1", lo=0.0, hi=0.05) - 1, s % "round6/b1p_512box,production")
# ---------------------------------------------------------------- E(nu) and E(z), growth history: 256^3/256, seeds 101-148
X = real(101, 148)
ND = {"PFive": ("nu+0.05_s8", "round5/item3 round7/ref"), "PThreeFive": ("nu+0.035_s8", "round8/item2"), "PTwo": ("nu+0.02_s8", "round7/item1"),
      "POne": ("nu+0.01_s8", "round7/item3"), "MOne": ("nu-0.01_s8", "round8/item1"), "MTwo": ("nu-0.02_s8", "round8/item1"),
      "MFive": ("nu-0.05_s8", "round7/item2")}
E = {}
for t, (tag, d) in ND.items():
    for v, k in (("B1", "Hom"), ("B2", "Rest")):
        if v == "B2" and t in ("MOne", "MTwo"):
            continue
        E[k + t] = R(v, X, d, tag=tag) - 1
        stat("E" + k + t, E[k + t], s % d.replace(" ", ","))


def rho(key, a, b):
    (m, e, n), (q, t, _) = mse(a), mse(b)
    cov = np.cov(a, b)[0, 1] / n
    x = m / q
    put(key, x, "ratio of the two means over the same realisations; see E macros", abs(x) * (e * e / m ** 2 + t * t / q ** 2 - 2 * cov / (m * q)) ** 0.5, n)


for k in ("Hom", "Rest"):
    rho("rho" + k + "PTwo", E[k + "PTwo"], E[k + "PFive"])
    rho("rho" + k + "POne", E[k + "POne"], E[k + "PFive"])
rho("rhoHomMTwo", E["HomMTwo"], E["HomMFive"])
rho("rhoHomMOne", E["HomMOne"], E["HomMFive"])
put("EoverNuPOne", V["EHomPOne"][0] / 1.0, "EHomPOne / (100 nu)")
put("EoverNuPFive", V["EHomPFive"][0] / 5.0, "EHomPFive / (100 nu)")
Lz = {}
for z, a, b in re.findall(r"\n\| (2|1|0\.5|0) \| (\d\.\d{5}) \| (\d\.\d{5}) \|", text("draft_2026-12/ez_checks.txt")):
    Lz[z] = (float(a), float(b))
assert len(Lz) == 4 and Lz["0"] == (1.0, 1.0)
for i, (k, v, hn) in enumerate((("Hom", "B1", "histv2"), ("Rest", "B2", "histB2v2"))):
    for z, t in (("2", "ZTwo"), ("1", "ZOne"), ("0.5", "ZHalf"), ("0", "")):
        zz = f"{float(z):.4f}"
        e = R(v, X, "round5/item3 round7/ref", z=zz) - 1
        h = np.array([ratio(spec("round10/hist", f"{hn}_{x}", zz), spec("round5/item3", f"A_nu+0.05_s8_{x}", zz)) for x in X]) - 1
        src = s % "round5/item3,round7/ref,round10/hist"
        if t:
            stat("E" + k + t, e, src)
        stat("EH" + k + t, h, src)
        stat("q" + k + t, h / e, src, 1.0)
        nb, nh = (1 + e) / Lz[z][i] - 1, (1 + h) / Lz[z][i] - 1
        g = re.findall(rf"\n\| {re.escape(z)} \| {F}{PM}{F} \(n 96\) \| {F}{PM}{F} \(n 96\) \| {F}{PM}{F} \(n 96\) \| {F}{PM}{F} \(n 96\) \|", text("draft_2026-12/ez_checks.txt"))
        assert len(g) == 1 and abs(float(g[0][4 * i + 2]) - 100 * nb.mean()) < 2e-3       # Lz is printed to five decimals
        put("Enl" + k + t, g[0][4 * i + 2], "draft_2026-12/ez_checks.txt", g[0][4 * i + 3])
        put("F" + k + t, nh.mean() / nb.mean(), src + "; linear ratio from draft_2026-12/ez_checks.txt")
        if k == "Hom" and not t:
            put("qHomMedian", float(np.median(h / e)), src)
            put("qHomMeans", h.mean() / e.mean(), src)
H4 = real(25, 32)
e = R("B1", H4, "round4/item3") - 1
h = np.array([ratio(spec("round4/item3", f"hist4_{x}"), spec("round4/item3", f"A_nu+0.05_s8_{x}")) for x in H4]) - 1
stat("EHomEarly", e, s % "round4/item3")
stat("qHomEarly", h / e, s % "round4/item3", 1.0)
grab("out/round4/item3.txt", r"\| 2\.0 \| (1\.\d+) \|", "LinHomZTwoRaw")
put("LinHomZTwo", 100 * (float(V.pop("LinHomZTwoRaw")[0]) - 1), "out/round4/item3.txt")
shot = [float(x) for x in re.findall(r"\| [\d.]+ \| (0\.0\d+) \|\n", text("STAGE10.md"))]
assert len(shot) == 12
put("ShotMax", 100 * max(shot), "STAGE10.md (n 1)")
# ---------------------------------------------------------------- R(k)
k, _, rH = rk.load("H")
for v, t in (("B1", "Hom"), ("B2", "Rest")):
    j = int(np.searchsorted(k, 1.5))
    w = (1.5 - k[j - 1]) / (k[j] - k[j - 1])
    stat("RkEnd" + t, (1 - w) * rH[v][:, j - 1] + w * rH[v][:, j], "draft_2026-12/r_of_k.py, 256^3/256", 1.0)
m = rH["B1"].mean(0)
up = [k[i] + (1 - m[i]) * (k[i + 1] - k[i]) / (m[i + 1] - m[i]) for i in range(len(k) - 1) if k[i] < 1.571 and (m[i] - 1) * (m[i + 1] - 1) < 0]
assert len(up) == 2
put("kCrossLow", up[0], "draft_2026-12/r_of_k.py, 256^3/256: mean R(k) of B1 crosses 1")
put("kCrossHigh", up[1], "draft_2026-12/r_of_k.py, 256^3/256: mean R(k) of B1 crosses 1")
se = rH["B1"].std(0, ddof=1) / len(X) ** 0.5
near = k[(k < 1.571) & (m >= m.max() - se[m.argmax()])]
put("kPeakLow", near.min(), "draft_2026-12/r_of_k.py, 256^3/256, B1: lowest bin within 1 SE of the maximum")
put("kPeakHigh", near.max(), "draft_2026-12/r_of_k.py, 256^3/256, B1: highest bin within 1 SE of the maximum")
rt = "draft_2026-12/r_of_k.txt"
grab(rt, r"B1 \(b\) \|d\| <= 1 %: holds up to k = ([\d.]+);", "kAgreeHom")
grab(rt, r"B2 \(b\) \|d\| <= 1 %: holds up to k = [\d.]+; first failure k = [\d.]+: d = " + F + PM + F + " %", "dRestBin", "dRestBin.se")
# ---------------------------------------------------------------- scorer output: fits, offsets, validity checks
S8 = "out/round8/scores.txt"
for v, t in (("B1", "Hom"), ("B2", "Rest")):
    grab(S8, rf"\| {v} \|(?: {F}{PM}{F} % \|){{4}} {F}{PM}{F} \| {F}{PM}{F} \|".replace(F + PM + F + " %", r"[+-][\d.]+ ± [\d.]+ %"),
         "aFit" + t, "aFit" + t + ".se", "bFit" + t, "bFit" + t + ".se")
nu = np.array([-0.05, -0.02, -0.01, 0.01, 0.02, 0.035, 0.05])
y, e = (np.array([V[f"EHom{t}{q}"][0] / 100 for t in ("MFive", "MTwo", "MOne", "POne", "PTwo", "PThreeFive", "PFive")]) for q in ("", ".se"))
M = np.stack([nu, nu ** 2]) / e
C = np.linalg.inv(M @ M.T)
c = C @ (M @ (y / e))
g = re.findall(rf"B1: a = {F}{PM}{F}, b = {F}{PM}{F},", text("draft_2026-12/fit_enu.txt"))
assert len(g) == 1 and np.allclose([float(x) for x in g[0]], [c[0], C[0, 0] ** 0.5, c[1], C[1, 1] ** 0.5], rtol=2e-3, atol=0)     # fit_enu.py used the printed E values
put("aAll", c[0], "weighted fit to the seven E values, as fit_enu.py", C[0, 0] ** 0.5)
put("bAll", c[1], "weighted fit to the seven E values, as fit_enu.py", C[1, 1] ** 0.5)
S7 = "out/round7/scores.txt"
t7 = text(S7).split("## Large-scale offset")[1]
for nu, t in (("+0.05", "PFive"), ("+0.02", "PTwo"), ("+0.01", "POne"), ("-0.05", "MFive")):
    g = re.findall(rf"\| {re.escape(nu)} \| {F}{PM}{F} % \| {F}{PM}{F} % \| {F}{PM}{F} % \|", t7)
    assert len(g) == 1
    for i, (v, b) in enumerate((("Loc", "A"), ("Hom", "B1"), ("Rest", "B2"))):
        tag, d = ND[t]                        # at fixed sigma8 the linear expectation of P/P_twin at z = 0 is 1
        a = np.array([ratio(spec(d, f"{b}_{tag}_{x}"), spec("round7/twins", f"twin_onset_fa_{x}"), 0.0, 0.05) for x in X]) - 1
        stat("o" + v + t, a, s % (d.replace(" ", ",") + ",round7/twins"))
        assert (f"{V['o' + v + t][0]:+.3f}", f"{V['o' + v + t + '.se'][0]:.3f}") == g[0][2 * i:2 * i + 2], (v, t, g)
put("oLocBound", float(np.ceil(100 * abs(V["oLocPFive"][0])) / 100), "oLocPFive, rounded up (\"within ... of linear theory\")")
I1 = "out/round4/item1.txt"
b1, b2 = text(I1).split("## B2")
dev = [float(x) for x in re.findall(r"dev\([\d.]+x\) = " + F + PM + r"[\d.]+ %", b1 + b2)]
assert len(dev) == 6
put("oFixedAmpMax", max(map(abs, dev)), I1)
g = re.findall(rf"dev = {F}{PM}{F} % \(n 8\); fa curve at that amplitude {F}{PM}{F} %", b1)
assert len(g) == 1
put("oScaled", g[0][0], I1, g[0][1])
put("oCurve", g[0][2], I1, g[0][3])
I2 = "out/round5/item2.txt"
bd = [float(x) for x in re.findall(r"\|x\| \+ 2 SE = ([\d.]+) %", text(I2))]
assert len(bd) == 2
put("xSecond", max(bd), I2 + " (|mean| + 2 SE, larger rule)")
bins = [[(float(a), float(b)) for a, b in re.findall(r"(0\.\d{4}): ([+-][\d.]+) ±", l)] for l in text(I2).splitlines() if l.strip().startswith("0.0157")]
assert len(bins) == 2 and all(len(x) == 8 for x in bins)
put("oFund", float(np.mean([abs(x[0][1]) for x in bins])), I2 + " (first bin, mean of the two rules)")
put("oPlateau", float(np.mean([abs(y) for x in bins for q, y in x if 0.045 < q < 0.09])), I2 + " (bins 0.0498 to 0.0868, mean of the two rules)")
put("kPlateauLow", bins[0][3][0], I2)
put("kPlateauHigh", bins[0][6][0], I2)
gates = [float(x) for f in ("out/round7/gate.txt", "out/round8/gate.txt") for x in re.findall(r"\| ([+-]0\.\d{5}) \| True \|", text(f))]
assert len(gates) == 28
put("devGate", 100 * max(gates, key=abs), "out/round7/gate.txt, out/round8/gate.txt")
for nu, t in ((r"\+0\.07", "devPSeven"), (r"-0\.07", "devMSeven")):
    g = re.findall(rf"\| {nu} \| B1 \| 0\.0 \|.*\| ([+-]0\.\d{{5}}) \| False \|", text("out/round9b/gate.txt"))
    assert len(g) == 1
    put(t, 100 * float(g[0]), "out/round9b/gate.txt")
# ---------------------------------------------------------------- frozen predictions and the 512^3 deficit
S2 = "STAGE2.md"
grab(S2, r"\| P1 linear scales \(1 %\) \| \*\*FAIL\*\* \| (\d+)/(\d+) pass\. All (\d) fails are flipped B, about ([+-][\d.]+) %", "LinPass", "LinTotal", "LinFails", "LinFailDev")
fr = "out/round3/flipped_r3_score.md"
row = re.findall(r"\| B[12] \| flipped \| [\d.]+ \| [\d.]+ ± [\d.]+ \(n (\d+)\) \| [\d.]+ \| [+-][\d.]+ \| (PASS|FAIL) \|", text(fr))
assert len(row) == 8
put("LinLater", sum(x[1] == "PASS" for x in row), fr, n=int(row[0][0]))
put("LinLaterTotal", len(row), fr)
grab(S2, r"P2 B vs A at fixed sigma8 \| FAIL \(all (3); B1/A ([\d.]+)-([\d.]+)\)", "nCouplings", "BandRatioLow", "BandRatioHigh")
grab(S2, r"P3 f_theta_pi - f_delta \(2 %\) \| FAIL \((\d+)/(\d+)\) \| \*\*FAIL\*\* as frozen \(ruling 5b\) \| theta_pi was weighted\. Post-freeze D/psi = ([\d.]+)-([\d.]+)",
     "VelPass", "VelTotal", "DpsiLow", "DpsiHigh")
grab(S2, r"P3 RSD P2/P0 \(\+4 to \+6 %\) \| FAIL \(([+-][\d.]+) ± ([\d.]+) %\)", "RsdFirst", "RsdFirst.se")
g = re.findall(r"\| nu\+0\.05 \| ([+-][\d.]+) ± ([\d.]+) \(n (\d+)\) \| \[0\.04", text("out/round2_step2/rsd_table.md"))
assert len(g) == 1
put("RsdAgain", 100 * float(g[0][0]), "out/round2_step2/rsd_table.md", 100 * float(g[0][1]), int(g[0][2]))
grab("out/round3/x13_x14.txt", rf"\(P2/P0\)_A - 1: {F}{PM}{F} % \(n (\d+)\)", "RsdMore", "RsdMore.se", "RsdMore.n")
grab(S2, r"P4 sign \| FAIL \('phys' (\d+)/(\d+)", "HaloSign", "HaloSignTotal")
grab(S2, r"P4 size \(x1\.5\) \| FAIL \((\d+)/(\d+)", "HaloSize", "HaloSizeTotal")
grab(S2, r"P4 B deeper than A \| FAIL \(strict; 'phys' (\d+)/(\d+)", "HaloDeep", "HaloDeepTotal")
grab(S2, r"P4 fixed sigma8 within 10 % \| FAIL \((\d+)/(\d+)", "HaloFixed", "HaloFixedTotal")
grab(S2, r"P5 misplaced mass < 1 % \| PASS \| Exactly (0) in all (\d+) flipped-B runs", "Misplaced", "Misplaced.n")
b = "out/round2_n512/score_3b.md"
grab(b, rf"z = 0: deficit 512 = {F}{PM}{F} % \(n (\d)\); prediction {F} %", "Deficit", "Deficit.se", "Deficit.n", "DeficitPred")
# ---------------------------------------------------------------- continuum test (Appendix A)
FC = "draft_2026-12/fit_continuum.txt"
for v, t in (("B1", "Hom"), ("B1p", "Sec"), ("B2", "Rest")):
    b = re.split(r"\n# B(?:1|1p|2)\n", text(FC))[["B1", "B1p", "B2"].index(v) + 1]
    full, test = b.split("## Test:")[0], b.split("### primary")[1].split("### secondary")[0]
    q = lambda p, x: (lambda m: (m[0] if isinstance(m[0], tuple) else (m[0],)) if len(m) == 1 else sys.exit(f"{v}: {p}"))(re.findall(p, x))
    a = q(rf"\na = {F}{PM}{F}, p = {F}{PM}{F} \(boot", full)
    put("Ma" + t, a[0], FC, a[1]), put("Mp" + t, a[2], FC, a[3])
    a = q(r"chi\^2/dof = ([\d.]+) \(dof (\d+)\)", full)
    put("Mchi" + t, a[0], FC), put("Mdof" + t, a[1], FC)
    a = q(rf"M2b \(b free\):.*b = {F}{PM}{F} Mpc/h; chi\^2 = [\d.]+, chi\^2/dof = ([\d.]+)", b)
    put("Bterm" + t, a[0], FC, a[1]), put("ChiBfree" + t, a[2], FC)
    put("ChiBzero" + t, q(r"M2a \(b = 0\): points \d+ \(of \d+\), dof \d+;.*chi\^2/dof = ([\d.]+)", b)[0], FC)
    put("dChi" + t, q(r"Delta chi\^2 = chi\^2\(M2a\) - chi\^2\(M2b\) = ([\d.]+)", b)[0], FC)
    if v == "B1p":
        continue
    a = q(rf"; a = {F}{PM}{F}, p = {F}{PM}{F}; chi", test)
    put("Ta" + t, a[0], FC, a[1]), put("Tp" + t, a[2], FC, a[3])
    for box, bt in (("128", "S"), ("256", "M")):
        if v == "B2" and box == "256":
            continue
        a = q(rf"\| {box} \| \d+\^3/\d+ \| {F}{PM}{F} \| {F}{PM}{F} \(n (\d+)\) \| ([\d.]+) \| ([\d.]+) \|", test)
        put("Pred" + t + bt, a[0], FC, a[1]), put("Meas" + t + bt, a[2], FC, a[3], int(a[4]))
        put("Diff" + t + bt, a[5], FC), put("Tol" + t + bt, a[6], FC)
for t, p in (("TpHom", r"B1, M1 training fit \(h = 2 and 1\): p = ([\d.]+)"), ("MpRest", r"B2, M1 full fit \(all spacings\): p = ([\d.]+)")):
    fd = "draft_2026-12/fit_continuum_digits.txt"
    g = re.findall(p, text(fd))
    assert len(g) == 1 and abs(float(g[0]) - float(V[t][0])) < 6e-4
    V[t] = (g[0], fd)
g = re.findall(r"\| (B1p?|B2) \| \d+\^3/\d+ \| [\d.]+ \| \d+ \|", text(FC))
for v, t in (("B1", "Hom"), ("B1p", "Sec"), ("B2", "Rest")):
    put("nConfig" + t, g.count(v), FC)
grab(FC, r"B = (\d+) bootstrap resamples", "nBoot")
grab(FC, r"## Configurations used \(bins with centre k <= ([\d.]+)\)", "kFitMax")
put("nNodes", re.findall(r"piecewise linear on (\d+) nodes", text(FC))[0], FC)
# ---------------------------------------------------------------- registered marks (registration text)
PR = "PREDICTIONS.md"


def mark(pattern, *keys, rel=PR):
    m = re.findall(pattern, text(rel))
    assert m and len(set(m)) == 1, (pattern, m)
    g = m[0] if isinstance(m[0], tuple) else (m[0],)
    for k, v in zip(keys, g):
        put(k, v, rel)


mark(r"\(fixed primordial amplitude, the run's own start\) within (1) %", "markLinear")
mark(r"mean over the two phases is within (0\.3) % at every z", "markGate")
mark(r"- nu = 0\.05: (0\.95) to (0\.99);", "markBandLow", "markBandHigh")
mark(r"within (2) % of psi for k", "markVel")
mark(r"E\(0\.02\)/E\(0\.05\) lies inside \[(0\.25), (0\.55)\]", "markRhoTwoLow", "markRhoTwoHigh")
mark(r"same reading as item 1 against \[(0\.1), (0\.3)\]", "markRhoOneLow", "markRhoOneHigh")
mark(r"\"history does not explain it\" if mean\(q\) \+ 2 SE < (0\.5);", "markQ")
mark(r"\"second order in the model's amplitude\"\*\* if \|mean\(x\)\| \+ 2 SE <= (0\.3) %", "markSecond")
mark(r"interval mean ± (1\.96) SE lies within ±(1) %", "zNinetyFive", "markSameBox")
mark(r"- Over k <= 0\.03, each variant within (0\.5) % of its linear value", "markCase")
mark(r"Size: within a factor of (1\.5) of the deficit", "markHaloSize")
mark(r"Under (1) % of the removed mass", "markMisplaced")
mark(r"\"mesh-converged at 1 %\" if \|c\| \+ 2 SE <= (1)\.0 %", "markMesh")
mark(r"\"128 box usable\" if \|R/R_ref - 1\| \+ 2 SE <= (1)\.0 %", "markBox")
mark(r"\+ 2 SE <= (1)\.0 %, R_ref = 512\^3", "markBoxLM")
mark(r"\+(4) to \+(6) %\. It falls", "markRsdLow", "markRsdHigh")
mark(r"predicted to agree within (10) %", "markHaloFixed")
mark(r"\"numerical\" if \|g\| \+ 2 SE <= (1\.0) %; \"persists\" if g - 2 SE >= (1\.5) %;", "markNum", "markPersist")
mark(r"H1: nu = (-0\.004)", "NuBC")
grab("STAGE5.md", r"\"converged\" iff \\\|change\\\| \+ 2 SE <= (0\.5) %", "markFirst")
grab("STAGE7.md", r"\| 3 \| .*?\+ 2 SE <= (1) %", "markMeshBox")
put("markAgree", 1, "draft_2026-12/r_of_k.py, criterion (b)")
# ---------------------------------------------------------------- settings
cfg = {"M": ("round5/item3/B1_nu+0.05_s8_s101p", 256, 256), "S": ("round6/item1/B1_nu+0.05_s8_s201p", 128, 128),
       "F": ("round6/item2/B1_nu+0.05_s8_s201p", 256, 128), "L": ("round3/b_512/B1_nu+0.05_s8_s1p", 512, 512),
       "C": ("production/B1_nu+0.05_s8_s1p", 256, 512), "MF": ("round6/item3/B1_nu+0.05_s8_s5p", 512, 256)}
J = {}
for c, (d, n, box) in cfg.items():
    J[c] = json.loads((OUT / d / "result.json").read_text())
    assert (J[c]["n"], J[c]["box"]) == (n, box), (c, J[c]["n"], J[c]["box"])
js = "result.json of each configuration"
for t, c in (("S", "S"), ("M", "M"), ("L", "L")):
    put("Ng" + t, J[c]["n"], js), put("Box" + t, int(J[c]["box"]), js)
put("DxMid", J["M"]["box"] / J["M"]["n"], js), put("DxFine", J["F"]["box"] / J["F"]["n"], js), put("DxCoarse", J["C"]["box"] / J["C"]["n"], js)
assert J["S"]["box"] / J["S"]["n"] == J["L"]["box"] / J["L"]["n"] == 1 and J["MF"]["box"] / J["MF"]["n"] == 0.5
put("nSteps", J["M"]["steps"], js)
put("AmpHom", J["M"]["extra_scale"], "out/" + cfg["M"][0] + "/result.json")
b2 = json.loads((OUT / "round7/ref/B2_nu+0.05_s8_s101p/result.json").read_text())
put("AmpRest", b2["extra_scale"], "out/round7/ref/B2_nu+0.05_s8_s101p/result.json")
grab("production.py", r"L\.onset\((0\.\d+) \* \(1 \+ (3)\.0\)", "OmTwin", "zOn")
grab("production.py", r"sigma8=(0\.\d+) \* AMP", "sigmaEight")
grab("sim.py", r"A_INIT = 1 / (\d+)", "aInv")
put("zStart", int(V.pop("aInv")[0]) - 1, "sim.py")
grab("linear.py", r"A_INIT = 1e-(\d)", "aExp")
put("aLinStart", "10^{-" + V.pop("aExp")[0] + "}", "linear.py")
zo = J["M"]["z_out"]
for v, t in ((0.0, "zZero"), (0.5, "zHalf"), (1.0, "zOne"), (2.0, "zTwo")):
    assert v in zo
    put(t, v, js)
put("BandLo", 0.5, "band of make_numbers.ratio (as score_production.band)"), put("BandHi", 1.0, "band of make_numbers.ratio (as score_production.band)")
put("BandLarge", 0.05, "large-scale band, PREDICTIONS.md")
for t, (tag, d) in ND.items():
    put("Nu" + t, float(re.match(r"nu([+-][\d.]+)_", tag)[1]), "coupling in the job names")
put("NuPSeven", 0.07, "out/round9b/gate job names")
for t, v in (("NuOne", "POne"), ("NuTwo", "PTwo"), ("NuFive", "PFive"), ("NuSeven", "PSeven")):
    put(t, V["Nu" + v][0], "coupling in the job names")
put("PropTwo", 0.02 / 0.05, "0.02/0.05"), put("PropOne", 0.01 / 0.05, "0.01/0.05")
for t, v in (("ampLow", "0.5"), ("ampHigh", "1.5")):
    assert (OUT / f"round4/amp{v}").is_dir()
    put(t, float(v), f"out/round4/amp{v}")
put("ampOne", 1.0, "out/production (unscaled amplitude)")
put("kQuote", 1.5, "make_numbers.py: wavenumber at which R(k) is quoted")
put("oFund.n", int(re.findall(r"x = measured/predicted.*?\(n (\d)\)", text(I2))[0]), I2)
put("qSEBound", 0.001, "bound; the script checks both SEs")
assert max(V["qHomZTwo.se"][0], V["qRestZTwo.se"][0]) < 0.001
put("nHead", len(X), "seeds 101-148, two phases")
sets = {"MM": (["round5/item3", "round9b/b256"], "A_nu+0.05_s8_"), "LM": (["round3/b_512", "round5/item4"], "A_nu+0.05_s8_"), "SM": (["round6/item1"], "A_nu+0.05_s8_"),
        "SF": (["round6/item2"], "A_nu+0.05_s8_"), "MF": (["round4/box256", "round6/item3", "round9b/b512"], "A_nu+0.05_s8_"),
        "LC": (["production", "round3/x2_s8", "round3/x13_s8", "round4/item3"], "A_nu+0.05_s8_")}
for t, (d, j) in sets.items():
    put("nTot" + t, len({p.name for q in d for p in (OUT / q).glob(j + "*") if (p / "result.npz").exists()}), s % ",".join(d))


# ---------------------------------------------------------------- printing
def show(key, d, mode):
    """mode: + signed; p positive, no sign; a absolute value of a negative number"""
    v, src = V[key]
    if isinstance(v, str) and not re.fullmatch(r"[+-]?\d+(\.\d+)?", v):
        return v, src
    from decimal import Decimal, ROUND_HALF_EVEN
    x = Decimal(v) if isinstance(v, (str, int)) else Decimal(repr(float(v)))
    if mode == "p":
        assert x >= 0, f"{key} is negative now: the text prints it without a sign"
    if mode == "a":
        assert x < 0, f"{key} is not negative now: the text prints its size"
        x = -x
    q = Decimal(1).scaleb(-d)
    if isinstance(v, str) and abs(x - x.quantize(q, ROUND_HALF_EVEN)) * 2 == q:
        print(f"TIE: {key} = {v} printed with {d} decimals: the source file is rounded too coarsely to decide")
    return format(x, ("+" if mode == "+" else "") + f".{d}f"), src


def main():
    rows = [l.split() for l in NAMES.strip().splitlines()]
    out = ["% Written by make_numbers.py. Do not edit: change the script or the outputs it reads.", ""]
    for name, key, d, mode in rows:
        t, src = show(key, int(d), mode)
        out.append(f"\\newcommand{{\\{name}}}{{{t}}}% {src}")
    out = "\n".join(out) + "\n"
    f = HERE / "numbers.tex"
    if "--check" in sys.argv:
        ok = f.read_text() == out
        print("numbers.tex is", "up to date" if ok else "OUT OF DATE")
        sys.exit(0 if ok else 1)
    f.write_text(out)
    unused = sorted(k for k in V if k not in {r[1] for r in rows})
    print(len(rows), "macros,", len({r[1] for r in rows}), "values; computed but not used:", " ".join(unused))


NAMES = """
zOn zOn 0 p
NuPFive NuPFive 2 +
EHomPFive EHomPFive 3 +
EHomPFiveShort EHomPFive 2 +
EHomPFiveShortPlain EHomPFive 2 p
EHomPFiveShorterPlain EHomPFive 1 p
EHomPFiveShortestPlain EHomPFive 0 p
EHomPFiveSE EHomPFive.se 3 p
EHomPFiveSEShort EHomPFive.se 2 p
EHomPFiveSEShorter EHomPFive.se 1 p
ERestPFive ERestPFive 3 +
ERestPFiveShort ERestPFive 2 +
ERestPFiveShorterPlain ERestPFive 1 p
ERestPFiveShortestPlain ERestPFive 0 p
ERestPFiveSE ERestPFive.se 3 p
ERestPFiveSEShort ERestPFive.se 2 p
ERestPFiveSEShorter ERestPFive.se 1 p
BandLo BandLo 1 p
BandHi BandHi 0 p
zZero zZero 0 p
NuMFive NuMFive 2 +
gSM gSM 3 +
gSMShortPlain gSM 2 p
gSMShorterPlain gSM 1 p
DxMid DxMid 0 p
cFineHomBound cFineHomBound 0 p
cFineRestBound cFineRestBound 0 p
zTwo zTwo 0 p
nHead nHead 0 p
EHHom EHHom 2 +
EHHomPlain EHHom 2 p
EHHomSE EHHom.se 2 p
BandLarge BandLarge 2 p
oRestPFive oRestPFive 3 +
oRestPFiveShortPlain oRestPFive 2 a
oRestPFiveShorterPlain oRestPFive 1 a
oScaled oScaled 2 +
oScaledShortPlain oScaled 0 a
oLocBound oLocBound 2 p
xSecond xSecond 2 p
OmTwin OmTwin 2 p
sigmaEight sigmaEight 3 p
AmpHom AmpHom 3 p
AmpRest AmpRest 3 p
nSteps nSteps 0 p
zStart zStart 0 p
zOne zOne 0 p
zHalf zHalf 1 p
NgM NgM 0 p
BoxM BoxM 0 p
nTotMM nTotMM 0 p
cSameBoxN cSameBox.n 0 p
NgL NgL 0 p
BoxL BoxL 0 p
nTotLM nTotLM 0 p
DxCoarse DxCoarse 0 p
NgS NgS 0 p
BoxS BoxS 0 p
nTotSM nTotSM 0 p
DxFine DxFine 1 p
nTotMF nTotMF 0 p
nTotSF nTotSF 0 p
nTotLC nTotLC 0 p
markMesh markMesh 0 p
NuFive NuFive 2 p
markGate markGate 1 p
NuMTwo NuMTwo 2 +
NuMOne NuMOne 2 +
devGate devGate 2 +
NuPOne NuPOne 2 +
NuPThreeFive NuPThreeFive 3 +
NuPTwo NuPTwo 2 +
markLinear markLinear 0 p
NuSeven NuSeven 2 p
devPSeven devPSeven 2 +
devMSeven devMSeven 2 +
NuPSeven NuPSeven 2 +
RHomSFN RHomSF.n 0 p
Order Order 4 +
OrderPlain Order 4 p
OrderSE Order.se 4 p
OrderN Order.n 0 p
kCrossLow kCrossLow 1 p
kCrossHigh kCrossHigh 1 p
kPeakLow kPeakLow 1 p
kPeakHigh kPeakHigh 2 p
RkEndHom RkEndHom 3 p
RkEndHomSE RkEndHom.se 3 p
kQuote kQuote 1 p
RkEndRest RkEndRest 3 p
RkEndRestSE RkEndRest.se 3 p
markAgree markAgree 0 p
kAgreeHom kAgreeHom 1 p
dRestBin dRestBin 1 p
dRestBinSE dRestBin.se 1 p
RHomLC RHomLC 4 p
RHomLCShort RHomLC 3 p
RHomLCSE RHomLC.se 4 p
RHomLCSEShort RHomLC.se 3 p
RHomLCN RHomLC.n 0 p
RHomLCMore RHomLCMore 4 p
RHomLCMoreSE RHomLCMore.se 4 p
RHomLCMoreN RHomLCMore.n 0 p
RRestLC RRestLC 4 p
RRestLCSE RRestLC.se 4 p
RRestLCN RRestLC.n 0 p
RRestLCMore RRestLCMore 4 p
RRestLCMoreSE RRestLCMore.se 4 p
RRestLCMoreN RRestLCMore.n 0 p
RSecLC RSecLC 4 p
RSecLCSE RSecLC.se 4 p
RSecLCN RSecLC.n 0 p
RHomLM RHomLM 4 p
RHomLMSE RHomLM.se 4 p
RHomLMN RHomLM.n 0 p
RHomLMMid RHomLMMid 4 p
RHomLMMidSE RHomLMMid.se 4 p
RHomLMMidN RHomLMMid.n 0 p
RHomLMAll RHomLMAll 4 p
RHomLMAllSE RHomLMAll.se 4 p
RHomLMAllN RHomLMAll.n 0 p
RRestLM RRestLM 4 p
RRestLMSE RRestLM.se 4 p
RRestLMN RRestLM.n 0 p
RHomMM RHomMM 4 p
RHomMMSE RHomMM.se 4 p
RHomMMN RHomMM.n 0 p
ERestPFiveN ERestPFive.n 0 p
RHomSM RHomSM 4 p
RHomSMSE RHomSM.se 4 p
RHomSMN RHomSM.n 0 p
RRestSM RRestSM 4 p
RRestSMSE RRestSM.se 4 p
RRestSMN RRestSM.n 0 p
RSecSM RSecSM 4 p
RSecSMSE RSecSM.se 4 p
RSecSMN RSecSM.n 0 p
RHomMF RHomMF 4 p
RHomMFSE RHomMF.se 4 p
RHomMFN RHomMF.n 0 p
RHomMFMore RHomMFMore 4 p
RHomMFMoreSE RHomMFMore.se 4 p
RHomMFMoreN RHomMFMore.n 0 p
RHomSF RHomSF 4 p
RHomSFSE RHomSF.se 4 p
RRestSF RRestSF 4 p
RRestSFSE RRestSF.se 4 p
RRestSFN RRestSF.n 0 p
RSecSF RSecSF 4 p
RSecSFSE RSecSF.se 4 p
RSecSFN RSecSF.n 0 p
EHomPThreeFive EHomPThreeFive 3 +
EHomPThreeFiveSE EHomPThreeFive.se 3 p
ERestPThreeFive ERestPThreeFive 3 +
ERestPThreeFiveSE ERestPThreeFive.se 3 p
ERestPThreeFiveN ERestPThreeFive.n 0 p
EHomPTwo EHomPTwo 3 +
EHomPTwoSE EHomPTwo.se 3 p
ERestPTwo ERestPTwo 3 +
ERestPTwoSE ERestPTwo.se 3 p
ERestPTwoN ERestPTwo.n 0 p
EHomPOne EHomPOne 3 +
EHomPOneShortPlain EHomPOne 2 p
EHomPOneSE EHomPOne.se 3 p
EHomPOneSEShort EHomPOne.se 2 p
ERestPOne ERestPOne 3 +
ERestPOneShortPlain ERestPOne 2 p
ERestPOneSE ERestPOne.se 3 p
ERestPOneSEShort ERestPOne.se 2 p
ERestPOneN ERestPOne.n 0 p
EHomMOne EHomMOne 3 +
EHomMOneSE EHomMOne.se 3 p
EHomMOneN EHomMOne.n 0 p
EHomMTwo EHomMTwo 3 +
EHomMTwoSE EHomMTwo.se 3 p
EHomMTwoN EHomMTwo.n 0 p
EHomMFive EHomMFive 3 +
EHomMFiveShort EHomMFive 2 +
EHomMFiveSE EHomMFive.se 3 p
EHomMFiveSEShort EHomMFive.se 2 p
ERestMFive ERestMFive 3 +
ERestMFiveSE ERestMFive.se 3 p
ERestMFiveN ERestMFive.n 0 p
markRhoTwoLow markRhoTwoLow 2 p
markRhoTwoHigh markRhoTwoHigh 2 p
NuTwo NuTwo 2 p
markRhoOneLow markRhoOneLow 1 p
markRhoOneHigh markRhoOneHigh 1 p
NuOne NuOne 2 p
PropTwo PropTwo 1 p
PropOne PropOne 1 p
rhoHomPTwo rhoHomPTwo 3 p
rhoHomPTwoSE rhoHomPTwo.se 3 p
rhoHomPOne rhoHomPOne 3 p
rhoHomPOneSE rhoHomPOne.se 3 p
rhoRestPTwo rhoRestPTwo 3 p
rhoRestPTwoSE rhoRestPTwo.se 3 p
rhoRestPOne rhoRestPOne 3 p
rhoRestPOneSE rhoRestPOne.se 3 p
rhoHomMTwo rhoHomMTwo 3 p
rhoHomMTwoSE rhoHomMTwo.se 3 p
rhoHomMOne rhoHomMOne 3 p
rhoHomMOneSE rhoHomMOne.se 3 p
aFitHom aFitHom 2 p
aFitHomSE aFitHom.se 2 p
bFitHom bFitHom 1 +
bFitHomSE bFitHom.se 1 p
aFitRest aFitRest 2 p
aFitRestSE aFitRest.se 2 p
bFitRest bFitRest 1 +
bFitRestSE bFitRest.se 1 p
aAll aAll 3 p
aAllSE aAll.se 3 p
bAll bAll 2 +
bAllSE bAll.se 2 p
gLC gLC 3 +
gLCShort gLC 2 +
gLCShorterPlain gLC 1 p
gLCSE gLC.se 3 p
gLCSEShort gLC.se 2 p
gLCN gLC.n 0 p
gSMSE gSM.se 3 p
gSMN gSM.n 0 p
gSF gSF 3 +
gSFSE gSF.se 3 p
gSFN gSF.n 0 p
markNum markNum 1 p
markNumShort markNum 0 p
markPersist markPersist 1 p
gFixedAmp gFixedAmp 2 p
gFixedAmpSE gFixedAmp.se 2 p
gSameSeeds gSameSeeds 2 p
gSameSeedsSE gSameSeeds.se 2 p
gLarge gLarge 2 p
cFixedAmpLoc cFixedAmpLoc 2 +
cFixedAmpLocSE cFixedAmpLoc.se 2 p
cFixedAmpHom cFixedAmpHom 2 +
cFixedAmpHomSE cFixedAmpHom.se 2 p
cFixedAmpRest cFixedAmpRest 2 +
cFixedAmpRestSE cFixedAmpRest.se 2 p
cFixedAmpRestN cFixedAmpRest.n 0 p
cSpacingHomFour cSpacingHomFour 2 +
cSpacingHomFourSE cSpacingHomFour.se 2 p
cSpacingHomFourN cSpacingHomFour.n 0 p
cSpacingHomEight cSpacingHomEight 2 +
cSpacingHomEightSE cSpacingHomEight.se 2 p
cSpacingHomEightN cSpacingHomEight.n 0 p
cSpacingHom cSpacingHom 2 +
cSpacingHomPlain cSpacingHom 2 p
cSpacingHomSE cSpacingHom.se 2 p
cSpacingHomN cSpacingHom.n 0 p
cSpacingRest cSpacingRest 2 +
cSpacingRestPlain cSpacingRest 2 p
cSpacingRestSE cSpacingRest.se 2 p
cSpacingRestN cSpacingRest.n 0 p
cBoxSpacingFirst cBoxSpacingFirst 2 +
cBoxSpacingFirstSE cBoxSpacingFirst.se 2 p
markFirst markFirst 1 p
cBox cBox 2 +
cBoxSE cBox.se 2 p
markBoxLM markBoxLM 0 p
cBoxSmall cBoxSmall 2 +
cBoxSmallSE cBoxSmall.se 2 p
markBox markBox 0 p
cFineHom cFineHom 3 +
cFineHomShort cFineHom 2 +
cFineHomSE cFineHom.se 3 p
cFineHomSEShort cFineHom.se 2 p
cFineHomN cFineHom.n 0 p
cFineRest cFineRest 3 +
cFineRestShort cFineRest 2 +
cFineRestSE cFineRest.se 3 p
cFineRestSEShort cFineRest.se 2 p
cFineRestN cFineRest.n 0 p
cFineSec cFineSec 3 +
cFineSecShort cFineSec 2 +
cFineSecSE cFineSec.se 3 p
cFineSecSEShort cFineSec.se 2 p
cFineSecN cFineSec.n 0 p
cBoxSpacing cBoxSpacing 3 +
cBoxSpacingShort cBoxSpacing 2 +
cBoxSpacingSE cBoxSpacing.se 3 p
cBoxSpacingSEShort cBoxSpacing.se 2 p
markMeshBox markMeshBox 0 p
cDifference cDifference 3 +
cDifferenceSE cDifference.se 3 p
cSameBox cSameBox 3 +
cSameBoxShort cSameBox 1 +
cSameBoxSE cSameBox.se 3 p
cSameBoxSEShort cSameBox.se 1 p
zNinetyFive zNinetyFive 2 p
markSameBox markSameBox 0 p
nPool nPool 0 p
cPool cPool 2 +
cPoolSE cPool.se 2 p
cPoolRef cPoolRef 2 +
cPoolRefSE cPoolRef.se 2 p
markQ markQ 1 p
qHom qHom 3 p
qHomShort qHom 2 p
qHomSE qHom.se 3 p
qHomSEShort qHom.se 2 p
EHRest EHRest 2 +
EHRestSE EHRest.se 2 p
qRest qRest 3 +
qRestSE qRest.se 3 p
qHomMedian qHomMedian 2 p
qHomMeans qHomMeans 2 p
EHomEarly EHomEarly 1 p
qHomEarly qHomEarly 3 p
qHomEarlyShort qHomEarly 2 p
qHomEarlySE qHomEarly.se 3 p
qHomEarlySEShort qHomEarly.se 2 p
qHomEarlyN qHomEarly.n 0 p
EHomZTwo EHomZTwo 2 +
EHomZTwoShortPlain EHomZTwo 0 p
EHomZTwoSE EHomZTwo.se 2 p
EHHomZTwo EHHomZTwo 2 +
EHHomZTwoSE EHHomZTwo.se 2 p
qHomZTwo qHomZTwo 3 p
qHomZTwoShort qHomZTwo 2 p
qSEBound qSEBound 3 p
EnlHomZTwo EnlHomZTwo 3 +
EnlHomZTwoShortPlain EnlHomZTwo 1 p
EnlHomZTwoSE EnlHomZTwo.se 3 p
EHomZOne EHomZOne 2 +
EHomZOneSE EHomZOne.se 2 p
EHHomZOne EHHomZOne 2 +
EHHomZOneSE EHHomZOne.se 2 p
qHomZOne qHomZOne 3 p
qHomZOneSE qHomZOne.se 3 p
EnlHomZOne EnlHomZOne 3 +
EnlHomZOneSE EnlHomZOne.se 3 p
EHomZHalf EHomZHalf 2 +
EHomZHalfSE EHomZHalf.se 2 p
EHHomZHalf EHHomZHalf 2 +
EHHomZHalfSE EHHomZHalf.se 2 p
qHomZHalf qHomZHalf 3 p
qHomZHalfShort qHomZHalf 2 p
qHomZHalfSE qHomZHalf.se 3 p
EnlHomZHalf EnlHomZHalf 3 +
EnlHomZHalfSE EnlHomZHalf.se 3 p
EnlHom EnlHom 3 +
EnlHomShortPlain EnlHom 1 p
EnlHomSE EnlHom.se 3 p
ERestZTwo ERestZTwo 2 +
ERestZTwoSE ERestZTwo.se 2 p
EHRestZTwo EHRestZTwo 2 +
EHRestZTwoSE EHRestZTwo.se 2 p
qRestZTwo qRestZTwo 3 p
qRestZTwoShort qRestZTwo 2 p
EnlRestZTwo EnlRestZTwo 3 +
EnlRestZTwoSE EnlRestZTwo.se 3 p
ERestZOne ERestZOne 2 +
ERestZOneSE ERestZOne.se 2 p
EHRestZOne EHRestZOne 2 +
EHRestZOneSE EHRestZOne.se 2 p
qRestZOne qRestZOne 3 p
qRestZOneSE qRestZOne.se 3 p
EnlRestZOne EnlRestZOne 3 +
EnlRestZOneSE EnlRestZOne.se 3 p
ERestZHalf ERestZHalf 2 +
ERestZHalfSE ERestZHalf.se 2 p
EHRestZHalf EHRestZHalf 2 +
EHRestZHalfSE EHRestZHalf.se 2 p
qRestZHalf qRestZHalf 3 p
qRestZHalfShort qRestZHalf 2 p
qRestZHalfSE qRestZHalf.se 3 p
EnlRestZHalf EnlRestZHalf 3 +
EnlRestZHalfSE EnlRestZHalf.se 3 p
EnlRest EnlRest 3 +
EnlRestSE EnlRest.se 3 p
FHomZTwo FHomZTwo 2 p
FRestZTwo FRestZTwo 2 p
FHom FHom 2 p
FRest FRest 2 +
ShotMax ShotMax 0 p
oHomPFive oHomPFive 3 +
oHomPFiveShortPlain oHomPFive 2 a
oHomPFiveSE oHomPFive.se 3 p
oHomPFiveSEShort oHomPFive.se 2 p
oRestPFiveSE oRestPFive.se 3 p
oRestPFiveSEShort oRestPFive.se 2 p
oLocPFive oLocPFive 3 +
oLocPFiveShort oLocPFive 2 +
oLocPFiveSE oLocPFive.se 3 p
oLocPTwo oLocPTwo 3 +
oLocPTwoSE oLocPTwo.se 3 p
oHomPTwo oHomPTwo 3 +
oHomPTwoSE oHomPTwo.se 3 p
oRestPTwo oRestPTwo 3 +
oRestPTwoSE oRestPTwo.se 3 p
oLocPOne oLocPOne 3 +
oLocPOneSE oLocPOne.se 3 p
oHomPOne oHomPOne 3 +
oHomPOneSE oHomPOne.se 3 p
oRestPOne oRestPOne 3 +
oRestPOneSE oRestPOne.se 3 p
oLocMFive oLocMFive 3 +
oLocMFiveSE oLocMFive.se 3 p
oHomMFive oHomMFive 3 +
oHomMFiveSE oHomMFive.se 3 p
oRestMFive oRestMFive 3 +
oRestMFiveSE oRestMFive.se 3 p
oFundN oFund.n 0 p
oFixedAmpMax oFixedAmpMax 2 p
ampLow ampLow 1 p
ampOne ampOne 0 p
ampHigh ampHigh 1 p
oScaledSE oScaled.se 2 p
oCurve oCurve 2 +
oCurveSE oCurve.se 2 p
markSecond markSecond 1 p
oFund oFund 1 p
oPlateau oPlateau 0 p
kPlateauLow kPlateauLow 2 p
kPlateauHigh kPlateauHigh 2 p
LinPass LinPass 0 p
LinTotal LinTotal 0 p
LinFails LinFails 0 p
LinFailDev LinFailDev 1 +
LinLater LinLater 0 p
LinLaterTotal LinLaterTotal 0 p
LinLaterN LinLater.n 0 p
markBandLow markBandLow 2 p
markBandHigh markBandHigh 2 p
nCouplings nCouplings 0 p
BandRatioLow BandRatioLow 3 p
BandRatioHigh BandRatioHigh 3 p
markVel markVel 0 p
VelPass VelPass 0 p
VelTotal VelTotal 0 p
DpsiLow DpsiLow 3 p
DpsiHigh DpsiHigh 3 p
markRsdLow markRsdLow 0 +
markRsdHigh markRsdHigh 0 +
RsdFirst RsdFirst 1 +
RsdFirstSE RsdFirst.se 1 p
RsdAgain RsdAgain 2 +
RsdAgainSE RsdAgain.se 2 p
RsdAgainN RsdAgain.n 0 p
RsdMore RsdMore 2 +
RsdMoreSE RsdMore.se 2 p
RsdMoreN RsdMore.n 0 p
HaloSign HaloSign 0 p
HaloSignTotal HaloSignTotal 0 p
markHaloSize markHaloSize 1 p
HaloSize HaloSize 0 p
HaloSizeTotal HaloSizeTotal 0 p
HaloDeep HaloDeep 0 p
HaloDeepTotal HaloDeepTotal 0 p
markHaloFixed markHaloFixed 0 p
HaloFixed HaloFixed 0 p
HaloFixedTotal HaloFixedTotal 0 p
markMisplaced markMisplaced 0 p
Misplaced Misplaced 0 p
MisplacedN Misplaced.n 0 p
NuBC NuBC 3 +
markCase markCase 1 p
DeficitPred DeficitPred 2 +
Deficit Deficit 3 +
DeficitSE Deficit.se 3 p
DeficitN Deficit.n 0 p
qHomN qHom.n 0 p
qRestN qRest.n 0 p
EoverNuPOne EoverNuPOne 2 p
EoverNuPFive EoverNuPFive 2 p
LinHomZTwo LinHomZTwo 0 p
kFitMax kFitMax 1 p
nConfigHom nConfigHom 0 p
nConfigSec nConfigSec 0 p
nConfigRest nConfigRest 0 p
nBoot nBoot 0 p
nNodes nNodes 0 p
MeasHomSN MeasHomS.n 0 p
MeasHomMN MeasHomM.n 0 p
MaHom MaHom 4 +
MaHomSE MaHom.se 4 p
MpHom MpHom 2 p
MpHomSE MpHom.se 2 p
MchiHom MchiHom 3 p
MdofHom MdofHom 0 p
PredHomS PredHomS 4 p
PredHomSSE PredHomS.se 4 p
MeasHomS MeasHomS 4 p
MeasHomSSE MeasHomS.se 4 p
PredHomM PredHomM 4 p
PredHomMSE PredHomM.se 4 p
MeasHomM MeasHomM 4 p
MeasHomMSE MeasHomM.se 4 p
BtermHom BtermHom 3 +
BtermHomSE BtermHom.se 3 p
dChiHom dChiHom 1 p
MaSec MaSec 4 +
MaSecSE MaSec.se 4 p
MpSec MpSec 2 p
MpSecSE MpSec.se 2 p
MchiSec MchiSec 3 p
MdofSec MdofSec 0 p
BtermSec BtermSec 3 +
BtermSecSE BtermSec.se 3 p
dChiSec dChiSec 1 p
MaRest MaRest 4 +
MaRestSE MaRest.se 4 p
MpRest MpRest 2 p
MpRestSE MpRest.se 2 p
MchiRest MchiRest 3 p
MdofRest MdofRest 0 p
PredRestS PredRestS 4 p
PredRestSSE PredRestS.se 4 p
MeasRestS MeasRestS 4 p
MeasRestSSE MeasRestS.se 4 p
BtermRest BtermRest 3 +
BtermRestSE BtermRest.se 3 p
dChiRest dChiRest 1 p
DiffHomS DiffHomS 4 p
TolHomS TolHomS 4 p
DiffHomM DiffHomM 4 p
TolHomM TolHomM 4 p
DiffRestS DiffRestS 4 p
TolRestS TolRestS 4 p
TaHom TaHom 4 +
TaHomSE TaHom.se 4 p
TpHom TpHom 2 p
TpHomSE TpHom.se 2 p
TaRest TaRest 4 +
TaRestSE TaRest.se 4 p
TpRest TpRest 2 p
TpRestSE TpRest.se 2 p
ChiBzeroHom ChiBzeroHom 3 p
ChiBfreeHom ChiBfreeHom 3 p
ChiBzeroSec ChiBzeroSec 3 p
ChiBfreeSec ChiBfreeSec 3 p
ChiBzeroRest ChiBzeroRest 3 p
ChiBfreeRest ChiBfreeRest 3 p
aLinStart aLinStart 0 p
"""

if __name__ == "__main__":
    main()
