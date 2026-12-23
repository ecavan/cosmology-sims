<!-- Redacted copy: machine names, IP addresses and home paths replaced (1 lines). sha256 of the original: 1607ac20a844da7a394b47d72c469f931f38491e6dcfbf96f45e4bcb72e027dc -->
# PREDICTIONS_31 (2026-12-22): slice export for paper 2's figures. No scores, no readings. Pushed before the export runs.

1. **What.** From kept data only (~/runs_p2/pm28/kept/{S,C,A,L}/l301, every input checked by sha256 against r256ae/C/manifest_*.txt
   and manifest_maps_*.txt first), slice128.py writes r256ae/slice/<s>_l301_iz128.npz: index 128 of the FIRST axis of the
   C-order 256^3 arrays, a[128], as r256ad/slice/C_l31_iz128.npz. Nothing existing is changed.
2. **Arrays** (256 x 256 each):
   - eligible: settled in >= 28 of 32 runs.
   - n_settled: runs in which the site is settled. n_pos: runs in which it is settled AND chi > 0. n_pos_all: runs with
     chi > 0, settled or not.
   - p_pos = n_pos / n_settled on eligible sites, NaN elsewhere. This is FU27's definition (analysis27.part_a: only the
     runs where the site is settled). The all-runs version is n_pos_all / 32.
   - block: identical 32-run sign vectors, from analysis28e.blocks on the FULL 3D box, then sliced. 0 = not eligible.
     Ids 1, 2, ... are in order of decreasing block size in the full box; ties keep analysis28e.blocks' own order
     (byte order of the sign vectors).
   - flood, mode, B1, B2: labels of the saved maps, sliced as they are.
