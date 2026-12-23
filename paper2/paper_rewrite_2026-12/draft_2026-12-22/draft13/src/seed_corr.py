"""Correlation, site by site, of the linear density fields of one seed in the four settings (each smoothed at its R_s), and
between two seeds. Uses python/walls/make_density.py, the committed generator.   python seed_corr.py > seed_corr.txt"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "python" / "walls"))
import make_density as m  # noqa: E402

S = {"S": (64, 0.5), "C": (128, 1), "A": (256, 2), "L": (512, 4)}        # box, R_s in Mpc/h
G = {l: {s: m.make(256, b, l, r)[0].ravel() for s, (b, r) in S.items()} for l in (301, 302)}
for l, g in G.items():
    print(f"seed {l}: settings S, C, A, L")
    for row in np.corrcoef([g[s] for s in S]):
        print("  " + "  ".join(f"{x:.4f}" for x in row))
for s in S:
    print(f"setting {s}: seeds 301 and 302: {np.corrcoef(G[301][s], G[302][s])[0, 1]:+.4f}")
