"""Pre-registered expectations for the follow-up recipe runs (instructor 2026-12-10): per setting, the mean over
landscapes of the flood's predicted domain count N_pred at z = -0.1. Rule (fixed by the instructor before the runs):
N_pred >= 20 -> expect PASS or PARTIAL; N_pred < 10 -> expect FAIL; otherwise no prediction.
Reads ONLY the pred_domains column of the z = -0.1 rows (no purity or share is read or printed).
    python3 recipe_predict.py RESULTS_DIR"""
import csv, sys
import numpy as np

S = sys.argv[1]
SETTINGS = [(1, 0.5, 128), (1.5, 1, 256), (1, 2, 128)]
print("| L_C | R_s | box | N_pred (lseed 1, 2, 3) at z = -0.1 | mean | expected verdict |")
print("|---|---|---|---|---|---|")
for lc, rs, box in SETTINGS:
    n = []
    for l in (1, 2, 3):
        rows = csv.DictReader(open(f"{S}/flood_lc{lc:g}_rs{rs:g}_box{box}_l{l}.csv"))
        n.append(int(next(r["pred_domains"] for r in rows if float(r["z"]) == -0.1)))
    m = float(np.mean(n))
    exp = "PASS or PARTIAL" if m >= 20 else "FAIL" if m < 10 else "no prediction"
    print(f"| {lc:g} | {rs:g} | {box} | {', '.join(map(str, n))} | {m:.1f} | {exp} |")
