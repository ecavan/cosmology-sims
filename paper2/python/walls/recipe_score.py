"""Score the 256^3 recipe test (results/pm_recipe/r256): per-landscape table and the fixed rule per setting.

Per landscape and z: predicted vs measured domain count, purity, wall share within 3 sites of predicted boundaries
(flood_symm compare: wall_near_r3), its chance baseline (base_r3), the largest predicted domain's share of all
predicted domain sites (from the flood cache), and the largest measured domain's share of the condensed region.
Rule (fixed in advance, unchanged), per setting (L_C, R_s, z), means over landscapes:
  PASS  purity >= 0.90 and share >= 2 x baseline;  FAIL  purity < 0.75 or share < 1.5 x baseline;  PARTIAL otherwise.
Overall PASS needs every setting PASS.     python3 recipe_score.py RESULTS_DIR RUNS_DIR [b|c|LC,RS,BOX] [N]
(b: the follow-up settings of results/pm_recipe/PREDICTIONS_2.md; c: those of PREDICTIONS_3.md; LC,RS,BOX: one setting,
as in the 512^3 runs r512_pod*; default: the first test's. N: grid size, default 256.)
The purity SE is the sample std over landscapes / sqrt(n) (reported only; not part of the rule).
"""
import csv, os, sys
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "flood"))
from common import label_periodic  # noqa: E402
import flood_symm as fs  # noqa: E402

S, R = sys.argv[1:3]
arg = (sys.argv[3:4] or [""])[0]
N = int(sys.argv[4]) if len(sys.argv) > 4 else 256
num = lambda x: int(float(x)) if float(x).is_integer() else float(x)
SETTINGS = [tuple(num(x) for x in arg.split(","))] if "," in arg else {
    "b": [(1, 0.5, 128), (1.5, 1, 256), (1, 2, 128)], "c": [(2, 2, 256), (2, 1, 128)]}.get(
    arg, [(2, 0.5, 256), (2, 1, 256), (1, 1, 128)])
zname = lambda z: "0" if z == 0 else f"{z:g}"


def largest_measured(tag, ft, z, n=N):
    f = f"{R}/fields/{tag}"
    eps = np.fromfile(f"{f}/eps_{ft}_z{zname(z)}.f32", "<f4").reshape(n, n, n).astype(float)
    chi = np.fromfile(f"{f}/chi_{ft}_z{zname(z)}.i8", np.int8).reshape(n, n, n).astype(float) / 100
    m = fs.measured(eps, chi)
    sizes = []
    for s in (m["cm"] & m["sgn"], m["cm"] & ~m["sgn"]):
        lab, k = label_periodic(s)
        sz = np.bincount(lab.ravel(), minlength=k + 1)[1:]
        sizes += list(sz[sz >= 8])
    return max(sizes) / max(m["cm"].sum(), 1) if sizes else float("nan")


def largest_predicted(tag, ft, z):
    p = f"{R}/cache/{tag}/dom_{ft}_A_z{z}.npy"
    if not os.path.exists(p):
        return float("nan")
    dom = np.load(p)
    c = np.bincount(dom.ravel())[1:]
    return c.max() / c.sum() if c.size and c.sum() else float("nan")


rows, verdicts = [], []
print("## Per landscape\n")
print("| L_C | R_s | box | lseed | z | predicted domains | measured domains | purity | share r<=3 | baseline | share / baseline | largest predicted domain share | largest measured domain share |")
print("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
for lc, rs, box in SETTINGS:
    for z in (-0.1, -0.2):
        got = []
        for l in (1, 2, 3):
            tag = f"lc{lc}_rs{rs}_box{box}_l{l}"; ft = f"n{N}_box{box}_lc{lc}_zs-0.3_l{l}_noise0"
            fc = f"{S}/flood_{tag}.csv"
            r = next((x for x in csv.DictReader(open(fc)) if float(x["z"]) == z), None) if os.path.exists(fc) else None
            if r is None:
                print(f"| {lc} | {rs} | {box} | {l} | {z} | not finished | | | | | | | |")
                continue
            pur, sh, base = float(r["purity"]), float(r["wall_near_r3"]), float(r["base_r3"])
            lp, lm = largest_predicted(tag, ft, z), largest_measured(tag, ft, z)
            got.append((pur, sh, base))
            ratio = sh / base if base > 0 else float("nan")
            print(f"| {lc} | {rs} | {box} | {l} | {z} | {r['pred_domains']} | {r['meas_domains']} | {pur:.4f} | {sh:.4f} | "
                  f"{base:.4f} | {ratio:.2f} | {lp:.4f} | {lm:.4f} |")
        if len(got) == 3:
            pur = np.mean([g[0] for g in got]); sh = np.mean([g[1] for g in got]); base = np.mean([g[2] for g in got])
            if pur >= 0.90 and sh >= 2 * base:
                v = "PASS"
            elif pur < 0.75 or sh < 1.5 * base:
                v = "FAIL"
            else:
                v = "PARTIAL"
            se = np.std([g[0] for g in got], ddof=1) / np.sqrt(3)
            verdicts.append((lc, rs, box, z, 3, pur, se, sh, base, v))
        else:
            verdicts.append((lc, rs, box, z, len(got), np.nan, np.nan, np.nan, np.nan, "not scored"))
print("\n## Scoring (means over landscapes; rule fixed in advance)\n")
print("| L_C | R_s | box | z | landscapes | mean purity | purity SE | mean share | mean baseline | share / baseline | verdict |")
print("|---|---|---|---|---|---|---|---|---|---|---|")
for lc, rs, box, z, k, pur, se, sh, base, v in verdicts:
    print(f"| {lc} | {rs} | {box} | {z} | {k} of 3 | {pur:.4f} | {se:.4f} | {sh:.4f} | {base:.4f} | "
          f"{(sh / base if base else float('nan')):.2f} | **{v}** |")
vs = [v[-1] for v in verdicts]
overall = "PASS" if all(v == "PASS" for v in vs) else ("not scored" if all(v == "not scored" for v in vs) else
                                                       "not PASS" if "not scored" not in vs else "incomplete")
print(f"\n**Overall: {overall}**" + (" (every setting PASS)" if overall == "PASS" else ""))
