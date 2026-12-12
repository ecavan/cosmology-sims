"""Seeded reruns (2.1.4, fit(seed=1) seeds emcee) against the earlier unseeded results, for every quoted chain.
Compares each quoted number at the precision P1_GROWTH_REPORT.md quotes it (DIGITS below) and flags a change in a
quoted digit. Best fits are deterministic (Nelder-Mead, seeded restarts) and should not change; posteriors move by
Monte Carlo noise. Reads p1_results/TAG.json (seeded) and p1_results/unseeded/TAG.json. Writes p1d_compare.md."""
import json
from pathlib import Path

HERE = Path(__file__).parent
TAGS = ["lcdm_bao+sn+cmb", "lcdm_bao+sn+cmb+fsigma8", "cpl_bao+sn+cmb", "cpl_bao+sn+cmb+fsigma8",
        "rvm_bao+sn+cmb_homogeneous", "rvm_bao+sn+cmb+fsigma8_homogeneous_velocity",
        "flipped_fixed_bao+sn+cmb_homogeneous", "flipped_fixed_bao+sn+cmb+fsigma8_homogeneous_velocity",
        "flipped_fixed_bao+sn+cmb+fsigma8_homogeneous"]
# decimals quoted in the report (mean and sd use the same number)
DIGITS = {"h": 5, "omega_b": 6, "omega_bc": 5, "omega_bc_star": 5, "w0": 3, "wa": 2, "nu": 5, "nu_f": 4, "sigma8": 3,
          "S8": 3, "Omega_m": 4, "H0": 2}
fmt = lambda v, d: f"{v:.{d}f}"
rows, flags = [], []
for t in TAGS:
    new = json.loads((HERE / "p1_results" / f"{t}.json").read_text())
    old = json.loads((HERE / "p1_results" / "unseeded" / f"{t}.json").read_text())
    for k, d in DIGITS.items():
        if k not in new["posterior"]:
            continue
        a, b = old["posterior"][k], new["posterior"][k]
        for q in ("mean", "sd"):
            o, n = fmt(a[q], d), fmt(b[q], d)
            se = b.get("mc_se")
            rows.append([t, f"{k} {q}", o, n, "" if o == n else "CHANGED",
                         f"{(b[q] - a[q]) / se:+.2f}" if (se and q == "mean") else ""])
            if o != n:
                flags.append(f"{t}: {k} {q} {o} -> {n}")
    # (N - burn)/tau, quoted as an integer
    o, n = f"{old['n_after_burn_over_tau_max']:.0f}", f"{new['n_after_burn_over_tau_max']:.0f}"
    rows.append([t, "(N-burn)/tau", o, n, "" if o == n else "changed (not a result)", ""])
    # best fit and chi2: deterministic, quoted to 3 decimals (chi2) and 2 (deltas)
    for k in new["parts"]:
        o, n = fmt(old["parts"][k], 3), fmt(new["parts"][k], 3)
        rows.append([t, f"chi2_{k}", o, n, "" if o == n else "CHANGED", ""])
        if o != n:
            flags.append(f"{t}: chi2_{k} {o} -> {n}")
    for k, key, d in (("chi2", "chi2", 3), ("dAIC", "daic", 2), ("dBIC", "dbic", 2)):
        o, n = fmt(old[key], d), fmt(new[key], d)
        rows.append([t, k, o, n, "" if o == n else "CHANGED", ""])
        if o != n:
            flags.append(f"{t}: {k} {o} -> {n}")
out = ["| chain | quantity | earlier (unseeded) | seeded 2.1.4 | flag | shift / MC SE |", "|---|---|---|---|---|---|"]
out += ["| " + " | ".join(r) + " |" for r in rows]
out += ["", f"Changed quoted digits: {len(flags)}"] + [f"- {f}" for f in flags]
(HERE / "p1d_compare.md").write_text("\n".join(out) + "\n")
print("\n".join(out[-len(flags) - 1:]))
