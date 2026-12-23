# Redacted copy: machine names, IP addresses and home paths replaced (3 lines). sha256 of the original: 7f92600d5efcce0d66ebc13aa48a5c569dc4232e931680a57e6668172a3c0758
"""Follow-up 5 step 1: per-landscape field statistics for r256d (lseed 4-10) at z = -0.1, -0.2.
broken_frac = (eps < 0).mean(); largest-piece fraction = largest periodic piece of eps < 0 / all eps < 0 sites;
largest measured / predicted domain share exactly as recipe_score.py (largest_measured, largest_predicted)."""
import csv, os, sys
import numpy as np
P = os.path.expanduser("~/runs_p2/pm256e/repo/p2-kibble-zurek/python")
sys.path.insert(0, P + "/flood")
from common import label_periodic
import flood_symm as fs
R = os.path.expanduser("~/runs_p2/pm256d/runs"); N = 256
w = csv.writer(open(os.path.expanduser("~/runs_p2/pm256e/step1_fields.csv"), "w", newline=""))
w.writerow(["setting", "lseed", "z", "broken_frac", "largest_piece_frac_broken", "largest_measured_share", "largest_predicted_share"])
for name, lc, rs, box in (("A", 2, 2, 256), ("control", 1, 1, 128)):
    for l in range(4, 11):
        tag = f"lc{lc}_rs{rs}_box{box}_l{l}"; ft = f"n{N}_box{box}_lc{lc}_zs-0.3_l{l}_noise0"
        for z in ("-0.1", "-0.2"):
            f = f"{R}/fields/{tag}"
            eps = np.fromfile(f"{f}/eps_{ft}_z{z}.f32", "<f4").reshape(N, N, N).astype(float)
            chi = np.fromfile(f"{f}/chi_{ft}_z{z}.i8", np.int8).reshape(N, N, N).astype(float) / 100
            br = eps < 0
            lab, k = label_periodic(br)
            lp = np.bincount(lab.ravel(), minlength=k + 1)[1:].max() / br.sum() if k else float("nan")
            m = fs.measured(eps, chi); sizes = []
            for s in (m["cm"] & m["sgn"], m["cm"] & ~m["sgn"]):
                lb, kk = label_periodic(s); sz = np.bincount(lb.ravel(), minlength=kk + 1)[1:]; sizes += list(sz[sz >= 8])
            lm = max(sizes) / max(m["cm"].sum(), 1) if sizes else float("nan")
            dp = f"{R}/cache/{tag}/dom_{ft}_A_z{float(z)}.npy"
            if os.path.exists(dp):
                c = np.bincount(np.load(dp).ravel())[1:]; lpd = c.max() / c.sum() if c.size and c.sum() else float("nan")
            else:
                lpd = float("nan")
            w.writerow([name, l, z, br.mean(), lp, lm, lpd]); print(name, l, z, round(br.mean(), 4), round(lp, 4), round(lm, 4), round(lpd, 4), flush=True)
