"""Tables and the R_s convergence verdict for the PM exploratory symm runs (results/pm_explore*/).

  python pm_explore_summary.py SERIES_NAME CSV_PATTERN RS1,RS2,RS3   e.g.  A results/pm_explore2/symm_pm_d2_A_rs{}.csv 1,0.5,0.25
Prints Markdown. Pass mark (fixed 2026-12-05): A/V at z = 0 and z = -0.2 each change by < 10 % between the two
smallest R_s. Missing runs are reported as such and the verdict is then NOT DETERMINED.
"""
import csv
import os
import sys

ZS = ["0.25", "0.1", "0", "-0.1", "-0.2"]


def load(path):
    if not os.path.exists(path):
        return None, None
    lines = open(path).read().splitlines()
    head = lines[0] if lines and lines[0].startswith("#") else ""
    rows = {r["z"]: r for r in csv.DictReader(l for l in lines if not l.startswith("#"))}
    return head, rows


def table(name, pattern, rs):
    data = {r: load(pattern.format(r)) for r in rs}
    out = [f"## Series {name}\n"]
    for r in rs:
        head, rows = data[r]
        out.append(f"- R_s = {r}: `{pattern.format(r)}`" + (f" ({head.lstrip('# ')})" if head else " MISSING")
                   + ("" if rows is None or len(rows) == len(ZS) else f", only {len(rows)} of {len(ZS)} outputs"))
    out.append("\n**One landscape, so there are no error bars.**\n")
    out.append("| z | " + " | ".join(f"A/V R_s={r}" for r in rs) + " | " + " | ".join(f"broken R_s={r}" for r in rs)
               + " | " + " | ".join(f"cond. share R_s={r}" for r in rs) + " |")
    out.append("|" + "---|" * (1 + 3 * len(rs)))
    for z in ZS:
        cells = []
        for key in ("av", "broken", "share"):
            for r in rs:
                row = (data[r][1] or {}).get(z)
                if row is None:
                    cells.append("-")
                elif key == "av":
                    cells.append(f"{float(row['wall_area_per_volume']):.6f}")
                elif key == "broken":
                    cells.append(f"{float(row['broken_frac']):.3f}")
                else:
                    pc, vp = int(row["pieces_condensed"]), int(row["void_pieces"])
                    cells.append(f"{pc}/{vp} = {pc / vp:.3f}" if vp else f"{pc}/0")
        out.append(f"| {z} | " + " | ".join(cells) + " |")
    a, b = rs[-2], rs[-1]
    out.append(f"\nPass mark: A/V at z = 0 and z = -0.2 each change by less than 10 % between R_s = {a} and R_s = {b}.\n")
    out.append(f"| z | A/V R_s={a} | A/V R_s={b} | change | < 10 %? |\n|---|---|---|---|---|")
    verdict = "PASS"
    for z in ("0", "-0.2"):
        ra, rb = (data[a][1] or {}).get(z), (data[b][1] or {}).get(z)
        if ra is None or rb is None:
            out.append(f"| {z} | - | - | not run | - |")
            verdict = "NOT DETERMINED"
            continue
        va, vb = float(ra["wall_area_per_volume"]), float(rb["wall_area_per_volume"])
        if va == 0:
            out.append(f"| {z} | {va:.6f} | {vb:.6f} | undefined (A/V = 0) | no |")
            verdict = "FAIL" if verdict == "PASS" else verdict
            continue
        c = (vb - va) / va
        ok = abs(c) < 0.10
        out.append(f"| {z} | {va:.6f} | {vb:.6f} | {c * 100:+.1f} % | {'yes' if ok else 'no'} |")
        if not ok and verdict == "PASS":
            verdict = "FAIL"
    out.append(f"\n**Series {name}: {verdict}.**\n")
    return "\n".join(out), data


if __name__ == "__main__":
    text, _ = table(sys.argv[1], sys.argv[2], sys.argv[3].split(","))
    print(text)
