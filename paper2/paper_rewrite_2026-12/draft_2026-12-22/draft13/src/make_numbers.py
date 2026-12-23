"""Every number of paper 2, computed from committed outputs only.

    python make_numbers.py              writes numbers.tex (one \\newcommand per number, with its source)
    python make_numbers.py --check      exit 1 if numbers.tex is not what the script would write

Block and ARI numbers are recomputed from the scorers' JSON files (results/pm_recipe/r256ad, r256ae). The earlier tests are
read from the committed summaries and reports, settings from the code and run scripts. A number whose source line changes or
disappears stops the script. NAMES (bottom) says how each value is printed.
"""
import csv
import glob
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
P2 = HERE.parents[3]
RES = P2 / "results" / "pm_recipe"
V = {}                                       # key -> (value: float, int or printed str, source)
PM = r"\s*±\s*"
F = r"([+-]?\d+(?:\.\d+)?)"


def put(key, value, src, se=None, n=None):
    for k, v in ((key, value), (key + ".se", se), (key + ".n", n)):
        if v is not None:
            assert k not in V, k
            V[k] = (v, src)


def path(rel):
    c = [RES / rel, P2 / rel, P2.parent / rel.replace("rust/", "crates/")]   # the last: the field code in cosmology-sims
    return next((p for p in c if p.exists()), c[1])


def grab(rel, pattern, *keys, flags=0):
    """the groups of the single match of `pattern` in the file, stored as printed"""
    m = re.findall(pattern, path(rel).read_text(), flags)
    assert len(m) == 1, (rel, pattern, len(m))
    g = m[0] if isinstance(m[0], tuple) else (m[0],)
    assert len(g) == len(keys), (rel, pattern, g)
    for k, v in zip(keys, g):
        if k:
            put(k, v, rel)


def stat(key, x, src):
    x = np.asarray(x, float)
    put(key, x.mean(), src, x.std(ddof=1) / len(x) ** 0.5, len(x))


def span(key, x, src, lo="Min", hi="Max"):
    put(key + lo, min(x), src), put(key + hi, max(x), src)


# ---------------------------------------------------------------- settings
sh = (P2 / "scripts/pm_recipe256s_x3.sh").read_text()
for s, lc, rs, box, z in re.findall(r"\n\s+(\w+)\)\s+lc=([\d.]+)\s+rs=([\d.]+)\s+box=(\d+)\s+outs=\S+\s+ps=\d+ df=[\d.]+ z=(-?[\d.]+);;", sh):
    s = {"P2a": "Wide"}.get(s, s)
    if s in "SCAL" or s == "Wide":
        put("Lc" + s, lc, "scripts/pm_recipe256s_x3.sh"), put("Rs" + s, rs, "scripts/pm_recipe256s_x3.sh")
        put("Box" + s, box, "scripts/pm_recipe256s_x3.sh"), put("z" + s, z, "scripts/pm_recipe256s_x3.sh")
S = "SCAL"
for a, t in (("P1a", "OnsA"), ("P1b", "OnsB"), ("P3a", "OnsC"), ("P3b", "OnsD")):
    grab("SUMMARY_256j.md", rf"\*\*{a}\*\* \(L_C (\d), R_s (\d), box (\d+), z_star ([\d.]+)\)", "Lc" + t, "Rs" + t, "Box" + t, "zs" + t)
grab("PREDICTIONS_22.md", r"- G5: n (\d+), box (\d+) Mpc/h, L_C (\d), z_star (\d), --smooth (\d),", "NgG", "BoxG", "LcG", "zsG", "RsG")
symm = "rust/kz3d/src/bin/symm.rs"
grab(symm, r'num\("om", ([\d.]+)\)', "Om"), grab(symm, r'num\("cap", (\d+)\.0\)', "epsCap"), grab(symm, r'num\("cfl", ([\d.]+)\)', "cfl")
grab(symm, r'num\("refresh", (\d)\.0\)', "refresh"), grab(symm, r'num\("deep", ([\d.]+)\)', "deepThr")
grab(symm, r'num\("ainit", \(([\d.]+) \* a_star\)\.min\(([\d.]+)\)\)', "ainitFac", "ainitMax")
grab(symm, r"\[--pmainit ([\d.]+)\]", "aPM")
md = "python/walls/make_density.py"
grab(md, r"def make\(n, box, seed, smooth=0\.0, om=0\.315, ob=0\.049, h=([\d.]+), ns=([\d.]+), sigma8=([\d.]+)\)", "hub", "ns", "sigmaEight")
put("Ng", 256, "python/walls/analysis27.py (N)"), put("zStar", -0.3, "PREDICTIONS_27.md (--zstar -0.3)")
assert "--zstar -0.3" in path("PREDICTIONS_27.md").read_text() and "N = 256; K = 32; MIN_SETTLED = 28" in path("python/walls/analysis27.py").read_text()
put("aStar", 1 / (1 - 0.3), "1/(1 + z_star)"), put("nRuns", 32, "python/walls/analysis27.py (K)"), put("minSettled", 28, "python/walls/analysis27.py (MIN_SETTLED)")
put("nRunsLess", 31, "nRuns - 1"), put("nHalf", 16, "PREDICTIONS_30.md: runs 0-15 and 16-31"), put("thrLow", 24, "PREDICTIONS_30.md")
put("dxFac", float(V["LcC"][0]) / (float(V["BoxC"][0]) / 256), "L_C / (box/256)")
put("minPiece", 8, "PREDICTIONS_7.md"), put("ampMid", "10^{-4}", symm), put("ampSmall", "10^{-8}", "PREDICTIONS_12.md"), put("ampLarge", "10^{-2}", "PREDICTIONS_12.md")
assert '"amp", 1e-4' in path(symm).read_text() and "amp 1e-8 and amp 1e-2" in path("PREDICTIONS_12.md").read_text()
for t, v in (("ExpA", 31), ("ExpB", 33), ("OneA", 301), ("OneB", 304), ("TwoA", 307), ("TwoB", 312)):
    put("seed" + t, v, "PREDICTIONS_28.md, PREDICTIONS_28C.md, PREDICTIONS_29.md")
put("seedOldA", 4, "PREDICTIONS_12.md"), put("seedOldB", 30, "PREDICTIONS_16.md")
r11 = "python/walls/run11.py"
grab(r11, r"thr_eps=\((-0\.5), -0\.6, -0\.7, -0\.8, (-0\.9)\)", "tFirst", "tLast")
grab(r11, r"maxcomp=(\d)00_000", "maxComp"), put("maxCompExp", "10^5", r11)
grab("PREDICTIONS_12.md", r"Up to (\d+) modes, at most (\d+) per component", "modeCap", "compCap")
grab("PREDICTIONS_28.md", r"\*\*the (\d+) offsets\*\*", "nOffsets"), grab("PREDICTIONS_28.md", r"with mc = ceil\((\d) L_C / dx\)", "minShift")
# ---------------------------------------------------------------- noise runs (seeds 31-33)
D27 = {tuple((d["setting"], d["lseed"])): d for d in (json.load(open(f)) for f in glob.glob(str(RES / "r256ad/analysis/a27_*.json")))}
assert len(D27) == 12
s27 = "r256ad/analysis/a27_*.json"
span("flips", [d["c"]["flips_vs_modal"] for d in D27.values()], s27)
put("nExpl", len(D27), s27)
assert all(d["a"]["share_fixed"] == 0 for d in D27.values())
put("pLow", 0.1, "python/walls/analysis27.py (part_a)"), put("pHigh", 0.9, "python/walls/analysis27.py (part_a)")
h = np.array([d["a"]["hist_p_20bins"] for d in D27.values()])
assert (h[:, 5:16].sum(1) / h.sum(1)).min() > 0.999
put("pMostLow", 0.25, s27 + " (more than 99.9 % in every landscape)"), put("pMostHigh", 0.80, s27 + " (more than 99.9 % in every landscape)")
put("dFour", 4, s27), put("dEight", 8, s27), put("dSixteen", 16, s27)
for d, t in (("8", "Eight"), ("16", "Sixteen")):
    span("corr" + t, [x["b"][d]["fluct_corr"]["mean"] for x in D27.values()], s27)
for q, t in (("same", "Same"), ("diff", "Diff")):
    span("corr" + t, [x["d"]["16"][q]["fluct_corr"]["mean"] for x in D27.values()], s27)
sett = [100 * np.mean([D27[s, l]["a"]["eligible_sites"] for l in (31, 32, 33)]) / 256 ** 3 for s in S]
span("settled", sett, s27 + " (setting means)")
# ---------------------------------------------------------------- blocks and ARI
E = {(d["setting"], d["lseed"]): d for d in (json.load(open(f)) for f in glob.glob(str(RES / "r256ae/E/e28_*.json")))}
C = {(d["setting"], d["lseed"]): d for g in ("C28", "C29") for d in (json.load(open(f)) for f in glob.glob(str(RES / f"r256ae/{g}/c28_*.json")))}
R1, R2 = [301, 302, 303, 304], list(range(307, 313))
ALL = R1 + R2
assert len(E) == 12 and len(C) == 40
sc = "r256ae/C28, C29 (c28_*.json)"
sk = lambda s, l, p: C[s, l]["b"][p]["ari_skill"]
for g, L in (("One", R1), ("Two", R2), ("All", ALL)):
    for s in S:
        for p, t in (("flood", "Flood"), ("mode", "Mode"), ("B2", "Basins")):
            stat(f"{t}{g}{s}", [sk(s, l, p) for l in L], sc)
put("nOne", 4, sc), put("nTwo", 6, sc), put("nSeeds", 10, sc), put("nSettings", 4, sc), put("nMaps", 4, sc), put("nLand", len(C), sc)
pool = {s: V["FloodAll" + s][0] for s in S}
put("FloodShortMin", min(pool[s] for s in "SCA"), sc), put("FloodShortMax", max(pool[s] for s in "SCA"), sc)
rnd = [V[f"Flood{g}{s}"][0] for g in ("One", "Two") for s in "SCA"]
span("FloodRound", rnd, sc + " (means of each round, S, C, A)")
base = {k: max(sk(*k, "B1"), sk(*k, "B2")) for k in C}
put("BaseMax", max(base.values()), sc)
put("MarginMin", math.floor(1000 * min(sk(*k, "flood") - base[k] for k in C)) / 1000, sc + ", rounded down")
put("nAboveBase", sum(sk(*k, "flood") > base[k] for k in C), sc)
span("purBasins", [d["b"]["B2"]["purity_skill"] for d in E.values()], "r256ae/E/e28_*.json")
put("ModeUnlabelled", max(100 * (1 - d["b"]["mode"]["sites"] / d["eligible_sites"]) for d in C.values()), sc)
for t, ss in (("SC", "SC"), ("A", "A"), ("L", "L")):
    k = [x for x in C if x[0] in ss]
    span("Blocks" + t, [C[x]["a"]["blocks"] for x in k], sc), span("TopTen" + t, [C[x]["a"]["top10"] for x in k], sc)
    span("Merged" + t, [C[x]["c"]["blocks"] for x in k], sc)
# registered readings

p28 = path("PREDICTIONS_28C.md").read_text()
assert "flood ARI skill >= 0.30 in all 12" in p28 and "flood ARI skill >= 0.10 in 4 of 4" in p28 and "flood > mode in >= 10 of 12" in p28
assert "**>= 14/18**" in path("PREDICTIONS_29.md").read_text()
put("markOne", 0.30, "PREDICTIONS_28C.md"), put("markFive", 0.10, "PREDICTIONS_28C.md"), put("needOne", 10, "PREDICTIONS_28C.md"), put("needTwo", 14, "PREDICTIONS_29.md")
for g, L in (("One", R1), ("Two", R2), ("All", ALL)):
    sca = [(s, l) for s in "SCA" for l in L]
    f = [sk(*k, "flood") for k in sca]
    put("SCA" + g, len(sca), sc), put("AllLand" + g, 4 * len(L), sc)
    put("PassSkill" + g, sum(x >= 0.30 for x in f), sc), put("MinSkill" + g, min(f), sc)
    d = [sk(*k, "flood") - sk(*k, "mode") for k in sca]
    put("PassMode" + g, sum(x > 0 for x in d), sc), stat("DiffMode" + g, d, sc)
    e = [sk("L", l, "mode") - sk("L", l, "flood") for l in L]
    put("PassL" + g, sum(x > 0 for x in e), sc), stat("DiffL" + g, e, sc)
    put("PassKeep" + g, sum(sk("L", l, "flood") >= 0.10 for l in L), sc), put("MinL" + g, min(sk("L", l, "flood") for l in L), sc)
    put("PassBase" + g, sum(sk(s, l, "flood") > base[s, l] for s in S for l in L), sc)
put("DiffLOneInSE", V["DiffLOne"][0] / V["DiffLOne.se"][0], sc)
low = [(s, l) for s in "SCA" for l in ALL if sk(s, l, "flood") < 0.30]
assert [s for s, _ in low] == list("SCCAA"), low       # the text names the settings of the five landscapes
for (s, l), t in zip(low, "ABCDE"):
    put("lowSeed" + t, l, sc)
put("MinExplore", min(E[s, l]["b"]["flood"]["ari_skill"] for s in "SCA" for l in (31, 32, 33)), "r256ae/E/e28_*.json")
exc = [l for l in ALL if sk("L", l, "mode") <= sk("L", l, "flood")]
assert len(exc) == 1
put("excSeed", exc[0], sc)
put("SeedsPositive", sum(np.mean([sk(s, l, "flood") - sk(s, l, "mode") for s in "SCA"]) > 0 for l in ALL), sc)
# definition variants (FU30)
f30 = "r256ae/F30/f30_*.json"
G = {(d["setting"], d["lseed"]): d["v"] for d in (json.load(open(f)) for f in glob.glob(str(RES / f30)))}
q = lambda s, v, p: np.array([G[s, l][v]["b"][p]["ari_skill"] for l in ALL])
mean = {(s, v): q(s, v, "flood").mean() for s in S for v in ("t24", "t28", "t32", "r0_15", "r16_31")}
put("MoveMax", max(abs(mean[s, a] - mean[s, b]) for s in "SCA" for a in ("t24", "t28", "t32") for b in ("t24", "t28", "t32")), f30)
for v, t in (("t24", "Low"), ("t32", "High")):
    stat("FloodThr" + t, q("L", v, "flood"), f30), stat("ModeThr" + t, q("L", v, "mode"), f30)
put("MoveL", mean["L", "t32"] - mean["L", "t24"], f30)
put("FloodHalfOneA", mean["A", "r0_15"], f30), put("FloodHalfTwoA", mean["A", "r16_31"], f30)
stat("HalfOneL", q("L", "r0_15", "flood") - q("L", "t28", "flood"), f30), stat("HalfTwoL", q("L", "r16_31", "flood") - q("L", "t28", "flood"), f30)
put("HalfMaxMove", max(abs(q(s, v, "flood") - q(s, "t28", "flood")).max() for s in S for v in ("r0_15", "r16_31")), f30)
nb = lambda v: np.mean([G["L", l][v]["a"]["blocks"] for l in ALL])
put("BlocksMeanL", round(nb("t28"), -1), f30 + ", to the nearest 10"), put("BlocksHalfL", round((nb("r0_15") + nb("r16_31")) / 2, -1), f30 + ", mean of the halves, to the nearest 10")
for s in "SCA":                                          # means over the ten fresh landscapes, to the nearest integer
    m = {v: np.mean([G[s, l][v]["a"]["blocks"] for l in ALL]) for v in ("t28", "r0_15", "r16_31")}
    put("BlocksMean" + s, m["t28"], f30), put("BlocksHalf" + s, (m["r0_15"] + m["r16_31"]) / 2, f30 + ", mean of the two halves")
cf = [100 * np.mean([float(r["condensed_frac"]) for r in csv.DictReader(open(RES / f"r256s/x3/chance_{s}.csv"))]) for s in S]
assert 37 < min(cf) and max(cf) < 41
put("condensed", round(np.mean(cf), -1), "r256s/x3/chance_{S,C,A,L}.csv, to the nearest 10 %")
cc = [float(x) for b in (HERE / "seed_corr.txt").read_text().split("setting S:")[0].split("seed ")[1:] for i, l in enumerate(b.splitlines()[1:5]) for x in l.split()[i + 1:]]
assert len(cc) == 12
span("corrSeed", cc, "draft6/src/seed_corr.txt (seeds 301, 302)")
grab("SUMMARY_256ab.md", rf"C at 512³, the 34 complete seeds of 101-140 \| (\d+) \| \*\*{F}{PM}{F}\*\*", "ResHigh.n", "ResHigh", "ResHigh.se")
a25 = [float(next(csv.DictReader(open(f)))["ari_skill"]) for f in sorted(glob.glob(str(RES / "r256ab/a25/a25_C_l*.csv")))]
assert len(a25) == 20
stat("ResLow", a25, "r256ab/a25/a25_C_l*.csv")
# ---------------------------------------------------------------- onset (first condensation)
grab("SUMMARY_256m.md", r"which is ([\d.]+)-([\d.]+) here \(median ([\d.]+), Q1 [\d.]+, Q3 [\d.]+; n (\d+) runs", "fricMin", "fricMax", "fricMed", "fricN")
grab("SUMMARY_256l.md", r"Fine-grid pool: n = (\d+) \(27 expected\); median ([\d.]+), Q1 ([\d.]+), Q3 ([\d.]+), Q3/Q1 ([\d.]+)\.", "onePctN", "onePct", "onePctLow", "onePctHigh", "onePctRatio")
put("lnAmp", math.log(1e4), "ln(10^4)"), put("ampInv", "10^4", "1/A"), put("onePctMark", 1, "PREDICTIONS_12.md: condensed fraction > 0.01")
grab("paper_rewrite_2026-12/draft_2026-12-19/figures/onset_check.txt", r"raw CSVs: n (\d+), s = ([\d.]+), 95% bootstrap \[([\d.]+), ([\d.]+)\]", "sPool.n", "sPool", "sPoolLow", "sPoolHigh")
grab("SUMMARY_256s.md", r"s = ([\d.]+), 95% interval \[([\d.]+), ([\d.]+)\]\*\* \(2000 landscape resamples", "sFine", "sFineLow", "sFineHigh")
for a, t in (("P1a", "OnsA"), ("P3a", "OnsC"), ("P1b", "OnsB"), ("P3b", "OnsD")):
    grab("SUMMARY_256n.md", rf"\| {a} \| (7) \| ([\d.]+) \| {F}{PM}{F} \|", "cOns" + t + ".n", "sOwn" + t, "old", "old.se")
    old = float(V.pop("old")[0]), float(V.pop("old.se")[0])
    c = [float(x) for x in re.findall(rf"\| {a} \| \d+ \| [\d.]+ \| [\d.]+ \| [\d.]+ \| ([\d.]+) \|", path("SUMMARY_256n.md").read_text().split("Per landscape: G_1")[1].split("Notes")[0])]
    assert len(c) == 7 and abs(np.mean(c) - old[0]) < 6e-3 and abs(np.std(c, ddof=1) / 7 ** 0.5 - old[1]) < 6e-3
    put("c" + t, float(np.mean(c)), "SUMMARY_256n.md (per landscape)", float(np.std(c, ddof=1) / 7 ** 0.5))
    grab("SUMMARY_256m.md", rf"\| {a} \|.*\| {F}{PM}{F} \(2000 resamples\) \|", "sSet" + t, "sSet" + t + ".se")
grab("SUMMARY_256m.md", r"linear \[0\.8,(1\.2)\] \|\n\| P3b", "sEdge")
t = path("SUMMARY_256m.md").read_text()
assert "The other 25 landscapes are monotone" in t
put("notMonotone", 28 - 25, "SUMMARY_256m.md")
for a, t in (("C", "C"), ("P2a", "Wide")):
    for amp, u in (("1e-8", "Small"), ("1e-2", "Large")):
        g = re.findall(rf"\| {a} \| {amp} \| (\d) \| {F}{PM}{F} \| [\d.]+ \| {F}{PM}{F} \| yes \|", path("SUMMARY_256l.md").read_text())
        assert len(g) == 1
        put(f"purAmp{u}{t}", g[0][1], "SUMMARY_256l.md", g[0][2], g[0][0])
grab("SUMMARY_256w.md", rf"FU17 on its 4-output grid gave\n\s+C {F}{PM}{F} and P2a {F}{PM}{F} ", "purAmpMidC", "purAmpMidC.se", "purAmpMidWide", "purAmpMidWide.se")
grab("SUMMARY_256w.md", r"as a check on the reruns: C [\d.]+ ± [\d.]+, P2a [\d.]+ ± [\d.]+ \(n (\d)\)", "purAmpMid.n")
grab("SUMMARY_256o.md", rf"\*\*b = {F}; 95% interval \[{F}, {F}\]\*\*", "bLnM", "bLnMLow", "bLnMHigh")
grab("SUMMARY_256o.md", r"Landscapes with M at all three amplitudes: (\d+)", "bLnM.n")
grab("SUMMARY_256o.md", r"M is (\d)-(\d+) cells \(median (\d)-(\d)\)", "Mmin", "Mmax", "MmedLow", "MmedHigh")
grab("SUMMARY_256o.md", r"0\.5 ln M_l spans only (\d)-([\d.]+), while c_l spans ([\d.]+)-(\d+)\.", "lnMmin", "lnMmax", "cMin", "cMax")
# ---------------------------------------------------------------- fifth force
grab("SUMMARY_256w.md", r"measured P_beta/P_0, k <= (0\.1) \(2552 modes\) \| \*\*([\d.]+)\*\*", "kFifth", "PbA")
grab("REPORT_SUN.md", r"\| 1, seed 3 \|.*?\| ([\d.]+); ratios", "PbB"), grab("REPORT_SUN.md", r"\| 1, seed 4 \|.*?\| ([\d.]+); ratios", "PbC")
grab("REPORT_SUN.md", rf"consistent {F}{PM}{F} % \(X1\) and {F}{PM}{F} % \(X2\) \(n (\d)\)", "shortA", "shortA.se", "shortB", "shortB.se", "shortB.n")
grab("REPORT_SUN.md", r"\| 1, seed 3 \|.*?\\\|measured/predicted - 1\\\| < 0\.0(\d) with", "markFifth")
grab("REPORT_FRI.md", r"\| ([\d.]+) against ([\d.]+) \(ratio 0\.938\)", "PbOld", "PbOldPred")
grab("REPORT_FRI.md", r"reaches the minimum only by a ≈ ([\d.]+),", "aReach")
put("betaOne", 1, "PREDICTIONS_21.md"), put("aEnd", 1, "PREDICTIONS_20.md (G5, a = 1)"), put("aStarOne", 1, "a_* < 1")
grab("SUMMARY_256w.md", r"a\*³ = ([\d.]+)e-8, against", "Kval"), put("KExp", "10^{-8}", "SUMMARY_256w.md")
K = lambda t, z: float(V["Lc" + t][0]) ** 2 * (1 + float(z)) ** 3                # K is proportional to L_C^2 / a_*^3, Eq. (fifth)
put("KratLow", K("OnsC", V["zsOnsC"][0]) / K("C", -0.3), "L_C^2 / a_*^3, P3a over C"), put("KratHigh", K("OnsB", V["zsOnsB"][0]) / K("C", -0.3), "L_C^2 / a_*^3, P1b over C")
z = re.findall(r"\| (C|P2a) \(z = -0\.\d+\) \| ((?:0, )*0) \|", path("SUMMARY_256w.md").read_text())   # zero-epoch changes of a_1
assert [r[0] for r in z] == ["C", "P2a"]
put("nFifth", sum(len(r[1].split(", ")) for r in z), "SUMMARY_256w.md, C and P2a")
grab("REPORT_SAT.md", r"moves a_1 by zero epochs in (14)/14 landscapes", "nFifthB")
grab("SUMMARY_256w.md", r"\| C \(z = -0\.013\) \|.*\| ([+-][\d.]+)e-7 ± ([\d.]+)e-6 \|", "dSkillC", "dSkillC.se")
V["dSkillC"] = (float(V["dSkillC"][0]) / 10, "SUMMARY_256w.md, in units of 1e-6")
grab("SUMMARY_256w.md", r"\| P2a \(z = -0\.112\) \|.*\| ([+-][\d.]+)e-6 ± ([\d.]+)e-7 \|", "dSkillWide", "dSkillWide.se")
V["dSkillWide.se"] = (float(V["dSkillWide.se"][0]) / 10, "SUMMARY_256w.md, in units of 1e-6")
put("skillExp", "10^{-6}", "SUMMARY_256w.md"), put("nSeven", 7, "SUMMARY_256w.md")
grab("SUMMARY_256x.md", rf"mean skill \| \*\*{F}{PM}{F}\*\* \(n (\d),", "GSkill", "GSkill.se", "GSkill.n")
grab("SUMMARY_256x.md", r"quantity at a = ([\d.]+) a\*", "GEpoch")
grab("SUMMARY_256x.md", r"Condensed fraction ([\d.]+) ±", "GCondRaw"), put("GCond", 100 * float(V.pop("GCondRaw")[0]), "SUMMARY_256x.md")
fr = [r for f in sorted(glob.glob(str(RES / "r256x/it2/res/chance_s*_b0.csv"))) for r in csv.DictReader(open(f))]
assert len(fr) == 7 and abs(np.mean([float(r["dominant_sign_share"]) for r in fr]) - 0.975) < 6e-4
put("GSign", 100 * np.mean([float(r["dominant_sign_share"]) for r in fr]), "r256x/it2/res/chance_s*_b0.csv")
cells = re.findall(rf"\| (\d), ([\d.]+), ([\d.]+) a\* \| (?:{F}{PM}{F}|undefined) \| (\d) \| {F} %{PM}{F} \|", path("REPORT_MON.md").read_text())
assert len(cells) == 12
rm = "REPORT_MON.md, item 3 per cell"
for i, (t, u) in enumerate((("Lc", ("GridLcLow", "GridLcHigh")), ("z", ("GridzA", "GridzB", "GridzC")), ("a", ("GridaLow", "GridaHigh")))):
    vals = sorted({float(c[i]) for c in cells}, reverse=t == "z")
    assert len(vals) == len(u)
    for k, v in zip(u, vals):
        put(k, v, rm)
b = max((c for c in cells if c[3]), key=lambda c: float(c[3]))
put("GridSkill", b[3], rm, b[4]), put("nGrid", 7, "REPORT_MON.md")
b = max(cells, key=lambda c: float(c[6]))
put("GridBoost", b[6], rm, b[7])
grab("REPORT_MON.md", r"a cell is usable if skill >= ([\d.]+) with mean - 2 SE > 0 and >= 5 finite, AND the predicted linear boost \(X2\) has mean - 2 SE >= (\d) %", "markUse", "markBoost")
grab("SUMMARY_256u.md", r"epochs counting \(z_score >= 2\) \| \*\*(\d) of (\d+)\*\*", "AsGood", "AsTotal")
grab("SUMMARY_256u.md", r"changed its domain map by at most ([\d.]+) % of condensed cells", "AsMap")
g = max(float(x) for x in re.findall(r"<= ([\d.]+)e-3 and", path("REPORT_SAT.md").read_text()))
put("dropped", g / 10, "REPORT_SAT.md (rms(dropped)/rms(kept fifth force), in %)")
# ---------------------------------------------------------------- numerical methods
nt = "pm_draft/NOTES.md"
grab(nt, r"linear theory, (\d+)\^3, shells 1-4 of the box, a = ([\d.]+):", "NgLin", "aLin")
g = re.findall(r"window divided out twice: ([\d.]+), ([\d.]+), ([\d.]+), ([\d.]+);", path(nt).read_text())
assert len(g) == 1
span("lin", [float(x) for x in g[0]], nt + " (four shells)")
steps = [int(x) for x in re.findall(r" ps=(\d+) ", sh)] + [int(re.search(r"\(pmsteps (\d+), to 1\.30 a_star\)", path("SUMMARY_256n.md").read_text())[1]),
         int(re.search(r"--pmsteps (\d+)", (P2 / "scripts/fu22_pod1/it2_run.sh").read_text())[1]), int(re.search(r"pmsteps (239) by the step rule", path("PREDICTIONS_12.md").read_text())[1])]
span("steps", steps, "pm_recipe256s_x3.sh, SUMMARY_256n.md (P3b), fu22_pod1/it2_run.sh (G5), PREDICTIONS_12.md (C, P2a)")
t5 = "SUMMARY_256t.md"
grab(t5, r"- Setting C, seed (\d+), recipe", "seedOut"), grab(t5, r"- L1 = (\d+) epochs", "outA"), grab(t5, r"29 midpoints \((\d+) epochs\)", "outB")
grab(t5, r"\| 190 \(after it\) \| 4 \| \*\*all 16,777,216 cells differ\*\*, max \\\|Δ\\\| ([\d.]+)e-5", "chiMove"), put("chiExp", "10^{-5}", t5)
grab(t5, r"condensed pieces, every L1 epoch \| \| \| equal \((30)/30\)", "outEqual")
grab(t5, r"flood skill at z = -0\.013 \(same map, same 200 shifts\) \| ([\d.]+) \| ([\d.]+) \|", "outSkillA", "outSkillB")
grab(t5, r"of the skill's chance sd \(([\d.]+)\)", "outSd"), put("nOut", 1, t5)
g = [[float(x) for x in l.split(",")] for l in re.findall(r"\| (?:same|full)_mode_skill \| ([\d., ]+) \|", path("PREDICTIONS_22.md").read_text())]
assert [len(x) for x in g] == [4, 4]
span("arpA", [max(x) - min(x) for x in g], "PREDICTIONS_22.md addendum (A seed 31, 4 runs)")
grab("paper_rewrite_2026-12/draft_2026-12-19/FIGURE_NOTES.md", r"run-to-run spread of ([\d.]+)-([\d.]+) in mode skill", "arpLMin", "arpLMax")
grab("REPORT_MON.md", r"1, 6, 12, 8, 6 and (24) in the second", "degen")
grab("REPORT_MON.md", r"dx/L_C = 1/3: N_D (\d) vs (\d); 2/3: (\d+) vs (\d+)\.", "torA", "torAall", "torB", "torBall")
grab("REPORT_MON.md", r"every component with m <= (\d+) \|", "compSmall"), grab("REPORT_MON.md", r"0 mismatches \| (\d+) components \|", "nCompSmall")
grab("REPORT_MON.md", r"reproduced \| (\d+) components × 3 seeds", "nCompLarge"), grab("REPORT_MON.md", r"in all (\d+) components of two real", "nCompAll")
# ---------------------------------------------------------------- critical size
sz = "results/pod_2026-12-05/sizerule_tables.md"
rows = re.findall(rf"\n\| {F} \| {F} \| {F} \| {F} \({F}\) \| {F} \| {F} \| (yes|NO) \| {F} \| \S+(?: \((\d+)\))? \|", path(sz).read_text())
assert len(rows) == 6
for r, t in zip(rows, "ABCDEF"):
    for k, v in zip(("eIn", "eOut", "Rc", "Rlat", "", "Rempty", "Rfill"), r):
        if k:
            put(k + t, v, sz)
g = [float(r[2]) - float(r[3]) for r in rows]
span("below", g, sz)
odd = [r for r in rows if r[7] == "NO"]
assert len(odd) == 1
put("oddAbove", float(odd[0][5]) - float(odd[0][3]), sz), put("oddTime", round(int(odd[0][9]), -2), sz + ", to the nearest 100"), put("oddAmp", 100 * float(odd[0][8]), sz)
grab(sz, r"n(\d+), deterministic, t = (\d+)\n", "NgVoid", "tVoid"), grab(sz, r"Radii in steps of ([\d.]+)\.", "dR")
put("RcLow", math.pi / 2 * math.sqrt(2), "Eq. (rc): pi/(2k) with mu^2 = 1/(2 L_C^2), eps_0 = 1"), put("RcHigh", math.pi * math.sqrt(2), "Eq. (rc): pi/k, same")


# ---------------------------------------------------------------- flood-fill size cuts
grab("python/flood/flood_symm.py", r"if sz\[i\] >= (\d+) and\n\s+sz\[i\] >= ([\d.]+) \* \(4 \* np\.pi / 3\)", "floodMinSites", "floodMinFrac")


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
fricMin fricMin 3 p
fricMax fricMax 3 p
fricMed fricMed 3 p
fricN fricN 0 p
minPiece minPiece 0 p
deepThr deepThr 1 p
dropped dropped 1 p
LcG LcG 0 p
zsG zsG 0 p
betaOne betaOne 0 p
kFifth kFifth 1 p
aEnd aEnd 0 p
PbA PbA 4 p
PbB PbB 4 p
PbC PbC 4 p
shortA shortA 2 p
shortASE shortA.se 2 p
shortB shortB 2 p
shortBSE shortB.se 2 p
shortBN shortB.n 0 p
markFifth markFifth 0 p
PbOld PbOld 4 p
PbOldPred PbOldPred 4 p
aReach aReach 1 p
aStar aStar 2 p
Kval Kval 0 p
KExp KExp 0 p
nFifth nFifth 0 p
dSkillC dSkillC 1 +
dSkillCSE dSkillC.se 1 p
skillExp skillExp 0 p
dSkillWide dSkillWide 1 +
dSkillWideSE dSkillWide.se 1 p
nSeven nSeven 0 p
KratLow KratLow 0 p
KratHigh KratHigh 0 p
nFifthB nFifthB 0 p
GEpoch GEpoch 1 p
GSkill GSkill 4 +
GSkillSE GSkill.se 4 p
GSkillN GSkill.n 0 p
GCond GCond 0 p
GSign GSign 0 p
GridLcLow GridLcLow 0 p
GridLcHigh GridLcHigh 0 p
GridzA GridzA 0 p
GridzB GridzB 1 p
GridzC GridzC 1 p
GridaLow GridaLow 2 p
GridaHigh GridaHigh 2 p
nGrid nGrid 0 p
markUse markUse 1 p
markBoost markBoost 0 p
GridSkill GridSkill 3 p
GridSkillSE GridSkill.se 3 p
GridBoost GridBoost 2 p
GridBoostSE GridBoost.se 2 p
AsGood AsGood 0 p
AsTotal AsTotal 0 p
AsMap AsMap 2 p
Om Om 3 p
Ng Ng 0 p
epsCap epsCap 0 p
ainitFac ainitFac 1 p
ainitMax ainitMax 1 p
ampMid ampMid 0 p
ampSmall ampSmall 0 p
ampLarge ampLarge 0 p
sigmaEight sigmaEight 3 p
ns ns 3 p
hub hub 3 p
aPM aPM 2 p
NgLin NgLin 0 p
linMin linMin 3 p
linMax linMax 3 p
aLin aLin 2 p
stepsMin stepsMin 0 p
stepsMax stepsMax 0 p
refresh refresh 0 p
cfl cfl 1 p
seedOut seedOut 0 p
outA outA 0 p
outB outB 0 p
chiMove chiMove 1 p
chiExp chiExp 0 p
outEqual outEqual 0 p
outSkillA outSkillA 6 p
outSkillB outSkillB 6 p
outSd outSd 3 p
nOut nOut 0 p
arpAMin arpAMin 3 p
arpAMax arpAMax 3 p
arpLMin arpLMin 3 p
arpLMax arpLMax 3 p
degen degen 0 p
torA torA 0 p
torAall torAall 0 p
torB torB 0 p
torBall torBall 0 p
seedExpA seedExpA 0 p
nCompSmall nCompSmall 0 p
compSmall compSmall 0 p
nCompLarge nCompLarge 0 p
nCompAll nCompAll 0 p
onePctMark onePctMark 0 p
onePct onePct 1 p
onePctLow onePctLow 1 p
onePctHigh onePctHigh 1 p
onePctN onePctN 0 p
ampInv ampInv 0 p
lnAmp lnAmp 2 p
onePctRatio onePctRatio 2 p
sPool sPool 3 p
sPoolLow sPoolLow 3 p
sPoolHigh sPoolHigh 3 p
sPoolN sPool.n 0 p
sFine sFine 3 p
sFineLow sFineLow 3 p
sFineHigh sFineHigh 3 p
sOwnOnsA sOwnOnsA 3 p
sOwnOnsC sOwnOnsC 3 p
sOwnOnsB sOwnOnsB 3 p
sOwnOnsD sOwnOnsD 3 p
notMonotone notMonotone 0 p
sSetOnsB sSetOnsB 2 p
sSetOnsBSE sSetOnsB.se 2 p
sEdge sEdge 1 p
purAmpSmallC purAmpSmallC 3 p
purAmpSmallCSE purAmpSmallC.se 3 p
purAmpSmallCN purAmpSmallC.n 0 p
purAmpLargeC purAmpLargeC 3 p
purAmpLargeCSE purAmpLargeC.se 3 p
purAmpLargeCN purAmpLargeC.n 0 p
purAmpMidC purAmpMidC 3 p
purAmpMidCSE purAmpMidC.se 3 p
purAmpMidN purAmpMid.n 0 p
purAmpSmallWide purAmpSmallWide 3 p
purAmpSmallWideSE purAmpSmallWide.se 3 p
purAmpSmallWideN purAmpSmallWide.n 0 p
purAmpLargeWide purAmpLargeWide 3 p
purAmpLargeWideSE purAmpLargeWide.se 3 p
purAmpLargeWideN purAmpLargeWide.n 0 p
purAmpMidWide purAmpMidWide 3 p
purAmpMidWideSE purAmpMidWide.se 3 p
nSettings nSettings 0 p
cOnsOnsBN cOnsOnsB.n 0 p
sSetOnsC sSetOnsC 2 p
sSetOnsCSE sSetOnsC.se 2 p
sSetOnsA sSetOnsA 2 p
sSetOnsASE sSetOnsA.se 2 p
sSetOnsD sSetOnsD 2 p
sSetOnsDSE sSetOnsD.se 2 p
cOnsA cOnsA 1 p
cOnsASE cOnsA.se 1 p
cOnsC cOnsC 1 p
cOnsCSE cOnsC.se 1 p
cOnsB cOnsB 1 p
cOnsBSE cOnsB.se 1 p
cOnsD cOnsD 1 p
cOnsDSE cOnsD.se 1 p
bLnM bLnM 3 p
bLnMLow bLnMLow 1 +
bLnMHigh bLnMHigh 1 p
bLnMN bLnM.n 0 p
Mmin Mmin 0 p
Mmax Mmax 0 p
MmedLow MmedLow 0 p
MmedHigh MmedHigh 0 p
lnMmin lnMmin 0 p
lnMmax lnMmax 1 p
cMin cMin 1 p
cMax cMax 0 p
seedExpB seedExpB 0 p
seedOneA seedOneA 0 p
seedOneB seedOneB 0 p
seedTwoA seedTwoA 0 p
seedTwoB seedTwoB 0 p
seedOldA seedOldA 0 p
seedOldB seedOldB 0 p
zStar zStar 1 +
condensed condensed 0 p
zS zS 1 p
zL zL 1 +
NgG NgG 0 p
dxFac dxFac 0 p
LcS LcS 1 p
RsS RsS 1 p
BoxS BoxS 0 p
LcC LcC 0 p
RsC RsC 0 p
BoxC BoxC 0 p
zC zC 3 +
LcA LcA 0 p
RsA RsA 0 p
BoxA BoxA 0 p
zA zA 3 +
LcL LcL 0 p
RsL RsL 0 p
BoxL BoxL 0 p
LcWide LcWide 0 p
RsWide RsWide 0 p
BoxWide BoxWide 0 p
zWide zWide 3 +
LcOnsA LcOnsA 0 p
RsOnsA RsOnsA 0 p
BoxOnsA BoxOnsA 0 p
zsOnsA zsOnsA 1 p
LcOnsB LcOnsB 0 p
RsOnsB RsOnsB 0 p
BoxOnsB BoxOnsB 0 p
zsOnsB zsOnsB 1 p
LcOnsC LcOnsC 0 p
RsOnsC RsOnsC 0 p
BoxOnsC BoxOnsC 0 p
zsOnsC zsOnsC 1 p
LcOnsD LcOnsD 0 p
RsOnsD RsOnsD 0 p
BoxOnsD BoxOnsD 0 p
zsOnsD zsOnsD 1 p
RsG RsG 0 p
BoxG BoxG 0 p
RcLow RcLow 1 p
RcHigh RcHigh 1 p
NgVoid NgVoid 0 p
dR dR 2 p
belowMin belowMin 2 p
belowMax belowMax 2 p
oddAbove oddAbove 2 p
oddTime oddTime 0 p
oddAmp oddAmp 0 p
tVoid tVoid 0 p
eInA eInA 1 p
eOutA eOutA 1 p
RcA RcA 3 p
RlatA RlatA 3 p
RemptyA RemptyA 2 p
RfillA RfillA 1 p
eInB eInB 1 p
eOutB eOutB 1 p
RcB RcB 3 p
RlatB RlatB 3 p
RemptyB RemptyB 1 p
RfillB RfillB 2 p
eInC eInC 1 p
eOutC eOutC 1 p
RcC RcC 3 p
RlatC RlatC 3 p
RemptyC RemptyC 1 p
RfillC RfillC 2 p
eInD eInD 1 p
eOutD eOutD 1 p
RcD RcD 3 p
RlatD RlatD 3 p
RemptyD RemptyD 2 p
RfillD RfillD 1 p
eInE eInE 2 p
eOutE eOutE 1 p
RcE RcE 3 p
RlatE RlatE 3 p
RemptyE RemptyE 1 p
RfillE RfillE 2 p
eInF eInF 1 p
eOutF eOutF 1 p
RcF RcF 3 p
RlatF RlatF 3 p
RemptyF RemptyF 1 p
RfillF RfillF 2 p
nRuns nRuns 0 p
flipsMin flipsMin 0 p
flipsMax flipsMax 0 p
nAboveBase nAboveBase 0 p
nLand nLand 0 p
FloodShortMin FloodShortMin 2 p
FloodShortMax FloodShortMax 2 p
FloodAllL FloodAllL 3 p
FloodAllLShort FloodAllL 2 p
FloodAllLShorter FloodAllL 1 p
PassModeAll PassModeAll 0 p
SCAAll SCAAll 0 p
PassLAll PassLAll 0 p
nSeeds nSeeds 0 p
minSettled minSettled 0 p
nRunsLess nRunsLess 0 p
tFirst tFirst 1 +
tLast tLast 1 +
maxComp maxComp 0 p
maxCompExp maxCompExp 0 p
modeCap modeCap 0 p
compCap compCap 0 p
ModeUnlabelled ModeUnlabelled 1 p
nOffsets nOffsets 0 p
minShift minShift 0 p
purBasinsMin purBasinsMin 2 p
purBasinsMax purBasinsMax 2 p
BaseMax BaseMax 2 p
needTwo needTwo 0 p
SCATwo SCATwo 0 p
needOne needOne 0 p
SCAOne SCAOne 0 p
corrSeedMin corrSeedMin 2 p
corrSeedMax corrSeedMax 2 p
nExpl nExpl 0 p
pLow pLow 1 p
pHigh pHigh 1 p
pMostLow pMostLow 2 p
pMostHigh pMostHigh 2 p
settledMin settledMin 0 p
settledMax settledMax 0 p
dFour dFour 0 p
corrEightMin corrEightMin 2 p
corrEightMax corrEightMax 2 p
dEight dEight 0 p
corrSixteenMin corrSixteenMin 2 p
corrSixteenMax corrSixteenMax 2 p
dSixteen dSixteen 0 p
corrSameMin corrSameMin 2 p
corrSameMax corrSameMax 2 p
corrDiffMin corrDiffMin 2 p
corrDiffMax corrDiffMax 2 p
BlocksSCMin BlocksSCMin 0 p
BlocksSCMax BlocksSCMax 0 p
BlocksAMin BlocksAMin 0 p
BlocksAMax BlocksAMax 0 p
BlocksLMin BlocksLMin 0 p
BlocksLMax BlocksLMax 0 p
TopTenSCMin TopTenSCMin 2 p
TopTenSCMax TopTenSCMax 2 p
TopTenAMin TopTenAMin 2 p
TopTenAMax TopTenAMax 2 p
TopTenLMin TopTenLMin 2 p
TopTenLMax TopTenLMax 2 p
MergedSCMin MergedSCMin 0 p
MergedSCMax MergedSCMax 0 p
MergedAMin MergedAMin 0 p
MergedAMax MergedAMax 0 p
MergedLMin MergedLMin 0 p
MergedLMax MergedLMax 0 p
BlocksMeanL BlocksMeanL 0 p
BlocksHalfL BlocksHalfL 0 p
nOne nOne 0 p
FloodOneS FloodOneS 3 p
FloodOneSSE FloodOneS.se 3 p
ModeOneS ModeOneS 3 p
ModeOneSSE ModeOneS.se 3 p
FloodOneC FloodOneC 3 p
FloodOneCSE FloodOneC.se 3 p
ModeOneC ModeOneC 3 p
ModeOneCSE ModeOneC.se 3 p
FloodOneA FloodOneA 3 p
FloodOneASE FloodOneA.se 3 p
ModeOneA ModeOneA 3 p
ModeOneASE ModeOneA.se 3 p
FloodOneL FloodOneL 3 p
FloodOneLSE FloodOneL.se 3 p
ModeOneL ModeOneL 3 p
ModeOneLSE ModeOneL.se 3 p
nTwo nTwo 0 p
FloodTwoS FloodTwoS 3 p
FloodTwoSSE FloodTwoS.se 3 p
ModeTwoS ModeTwoS 3 p
ModeTwoSSE ModeTwoS.se 3 p
FloodTwoC FloodTwoC 3 p
FloodTwoCSE FloodTwoC.se 3 p
ModeTwoC ModeTwoC 3 p
ModeTwoCSE ModeTwoC.se 3 p
FloodTwoA FloodTwoA 3 p
FloodTwoASE FloodTwoA.se 3 p
ModeTwoA ModeTwoA 3 p
ModeTwoASE ModeTwoA.se 3 p
FloodTwoL FloodTwoL 3 p
FloodTwoLSE FloodTwoL.se 3 p
ModeTwoL ModeTwoL 3 p
ModeTwoLSE ModeTwoL.se 3 p
FloodAllS FloodAllS 3 p
FloodAllSSE FloodAllS.se 3 p
ModeAllS ModeAllS 3 p
FloodAllC FloodAllC 3 p
FloodAllCSE FloodAllC.se 3 p
ModeAllC ModeAllC 3 p
FloodAllA FloodAllA 3 p
FloodAllASE FloodAllA.se 3 p
ModeAllA ModeAllA 3 p
FloodAllLSE FloodAllL.se 3 p
ModeAllL ModeAllL 3 p
ModeAllLSE ModeAllL.se 3 p
nMaps nMaps 0 p
markOne markOne 2 p
PassSkillOne PassSkillOne 0 p
MinSkillOne MinSkillOne 3 p
PassSkillTwo PassSkillTwo 0 p
MinSkillTwo MinSkillTwo 3 p
PassBaseOne PassBaseOne 0 p
AllLandOne AllLandOne 0 p
PassBaseTwo PassBaseTwo 0 p
AllLandTwo AllLandTwo 0 p
PassModeOne PassModeOne 0 p
DiffModeOne DiffModeOne 3 p
DiffModeOneSE DiffModeOne.se 3 p
PassModeTwo PassModeTwo 0 p
DiffModeTwo DiffModeTwo 3 p
DiffModeTwoSE DiffModeTwo.se 3 p
PassLOne PassLOne 0 p
DiffLOne DiffLOne 3 p
DiffLOneSE DiffLOne.se 3 p
PassLTwo PassLTwo 0 p
DiffLTwo DiffLTwo 3 p
DiffLTwoSE DiffLTwo.se 3 p
markFive markFive 2 p
PassKeepOne PassKeepOne 0 p
MinLOne MinLOne 3 p
PassKeepTwo PassKeepTwo 0 p
MinLTwo MinLTwo 3 p
MarginMin MarginMin 3 p
BasinsAllA BasinsAllA 3 p
BasinsAllASE BasinsAllA.se 3 p
BasinsAllL BasinsAllL 3 p
BasinsAllLSE BasinsAllL.se 3 p
lowSeedA lowSeedA 0 p
lowSeedB lowSeedB 0 p
lowSeedC lowSeedC 0 p
lowSeedD lowSeedD 0 p
lowSeedE lowSeedE 0 p
MinExplore MinExplore 2 p
DiffLOneInSE DiffLOneInSE 1 p
excSeed excSeed 0 p
SeedsPositive SeedsPositive 0 p
thrLow thrLow 0 p
MoveMax MoveMax 2 p
FloodThrLow FloodThrLow 3 p
FloodThrLowSE FloodThrLow.se 3 p
FloodThrHigh FloodThrHigh 3 p
FloodThrHighSE FloodThrHigh.se 3 p
MoveL MoveL 2 p
ModeThrLow ModeThrLow 3 p
ModeThrLowSE ModeThrLow.se 3 p
ModeThrHigh ModeThrHigh 3 p
ModeThrHighSE ModeThrHigh.se 3 p
nHalf nHalf 0 p
FloodHalfOneA FloodHalfOneA 3 p
FloodHalfTwoA FloodHalfTwoA 3 p
HalfOneL HalfOneL 3 p
HalfOneLSE HalfOneL.se 3 p
HalfTwoL HalfTwoL 3 p
HalfTwoLSE HalfTwoL.se 3 p
HalfMaxMove HalfMaxMove 2 p
ResHigh ResHigh 3 p
ResHighSE ResHigh.se 3 p
ResHighN ResHigh.n 0 p
ResLow ResLow 3 p
ResLowSE ResLow.se 3 p
ResLowN ResLow.n 0 p
FloodRoundMin FloodRoundMin 1 p
FloodRoundMax FloodRoundMax 1 p
BlocksMeanS BlocksMeanS 0 p
BlocksHalfS BlocksHalfS 0 p
BlocksMeanC BlocksMeanC 0 p
BlocksHalfC BlocksHalfC 0 p
BlocksMeanA BlocksMeanA 0 p
BlocksHalfA BlocksHalfA 0 p
floodMinSites floodMinSites 0 p
floodMinFrac floodMinFrac 2 p
"""

if __name__ == "__main__":
    main()
