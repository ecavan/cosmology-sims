"""Checks for the f32 / buffer-reuse memory changes to the PM code (instructor, 2026-12-05).

  pk  OLD_PREFIX NEW_PREFIX       P(k) from `pm` (f64 vs f32 particles): max |P_new / P_old - 1| for k < 1.5 h/Mpc
                                  at a = 0.25, 0.5, 1. Pass mark 1e-4.
  csv OLD.csv NEW.csv             symm CSVs (old vs new code): A/V at every output, relative change. Pass mark 1 %.
"""
import csv
import sys


def pk(prefix, a):
    rows = [l.split(",") for l in open(f"{prefix}_a{a}.csv") if l[0].isdigit()]
    return [(float(k), float(p)) for k, p, *_ in rows]


def check_pk(old, new):
    ok = True
    print("| a | shells (k < 1.5) | max abs(P_f32 / P_f64 - 1) | at k | < 1e-4? |\n|---|---|---|---|---|")
    for a in ("0.25", "0.5", "1"):
        po, pn = pk(old, a), pk(new, a)
        assert [k for k, _ in po] == [k for k, _ in pn], "different k shells"
        d = [(abs(n / o - 1), k) for (k, o), (_, n) in zip(po, pn) if k < 1.5 and o > 0]
        worst, kw = max(d)
        ok &= worst < 1e-4
        print(f"| {a} | {len(d)} | {worst:.2e} | {kw:.3f} | {'yes' if worst < 1e-4 else 'no'} |")
    print(f"\n**P(k) check: {'PASS' if ok else 'FAIL'}.**")


def check_csv(old, new):
    rd = lambda p: list(csv.DictReader(l for l in open(p) if not l.startswith("#")))
    ro, rn = rd(old), rd(new)
    assert [r["z"] for r in ro] == [r["z"] for r in rn]
    ok = True
    print("| z | A/V old | A/V new | change | < 1 %? | broken old / new | condensed links old / new |\n|---|---|---|---|---|---|---|")
    for o, n in zip(ro, rn):
        vo, vn = float(o["wall_area_per_volume"]), float(n["wall_area_per_volume"])
        # A/V is wall_links_condensed x dx^2 / box^3: use the exact integer counts for the change
        lo, ln = int(o["wall_links_condensed"]), int(n["wall_links_condensed"])
        if lo == 0:
            c, good = ("0 = 0", True) if ln == 0 else ("from 0", False)
        else:
            rel = (ln - lo) / lo
            c, good = f"{rel * 100:+.3f} %", abs(rel) < 0.01
        ok &= good
        print(f"| {o['z']} | {vo:.6f} | {vn:.6f} | {c} | {'yes' if good else 'no'} | {o['broken_frac']} / {n['broken_frac']} "
              f"| {o['wall_links_condensed']} / {n['wall_links_condensed']} |")
    print(f"\n**symm CSV check: {'PASS' if ok else 'FAIL'}.**")


if __name__ == "__main__":
    {"pk": check_pk, "csv": check_csv}[sys.argv[1]](sys.argv[2], sys.argv[3])
