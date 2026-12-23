"""Round 2 pool specs from MEASURED step-1 peaks (STAGE3 deviation 1: the first sizing used production's 9.8 GB B1
peak and 0.26 GB per million created particles; split_conv jobs measured 2.4 GB (split 4) and 11.3 GB (split 64)).
    python round2_specs.py KIND SEEDS... > spec.jsonl      KIND: step1 | n512 (3a without B, which needs S*; 3b)
    python round2_specs.py prod N SPLIT TAG JOB...  > spec.jsonl   explicit production.py jobs at n^3 and split, out
        $P3_WORK/r2/out/<TAG>, velocity snapshots (P3_VEL_SNAP=1 for TAG step2*) to $P3_WORK/r2/snapshots_<TAG> (pod lists are disjoint by hand)
Production-job memory (measured: A 512^3 45.4 GB = 8 x 256^3's 5.7; production B peak 5.8 + 0.26 GB per million
particles created, Stage 2): 1.3 x (5.8 + 0.26 x (split/4) x created_at_split4[coupling]) x (n/256)^3.
Memory per job = 1.3 x measured (or scaled) peak; threads keep threads x lanes <= 80 per pod. No rm, no mv."""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PY = sys.executable
R2 = Path(os.environ.get("P3_WORK", "p3_work")) / "r2"


def sc(j, t, mem):
    import split_conv as s
    return dict(job=j, cmd=[PY, str(HERE / "split_conv.py"), "job", j, "--threads", str(t)],
                done=str(s.OUT / j / "result.json"), threads=t, mem_gb=round(mem, 1))


def prod(j, t, mem, out, env):
    e = [f"{k}={v}" for k, v in dict(env, P3_OUT=out).items()]
    return dict(job=j, cmd=["env", *e, PY, str(HERE / "production.py"), "job", j, "--threads", str(t)],
                done=f"{out}/{j}/result.json", threads=t, mem_gb=round(mem, 1))


kind, args = sys.argv[1], sys.argv[2:]
spec = []
if kind == "step1":          # remaining step-1 jobs (done ones are skipped by the pool)
    for s in args:
        spec += [sc(f"B1_s{s}{p}_split64", 16, 1.3 * 11.3) for p in "pm"]
        spec += [sc(f"B1_s{s}{p}_split16", 8, 1.3 * 4.2) for p in "pm"]
        spec += [sc(f"{r}_s{s}{p}", 8, 1.3 * 2.4) for p in "pm" for r in ("null", "twin", "A")]
        spec += [sc(f"B1_s{s}{p}_split4", 8, 1.3 * 2.4) for p in "pm"]
elif kind == "n512":         # 3a (A, twin; B needs S*) and 3b (flipped B1 fa at split 4 + flipped twin), 512^3
    out, env = str(R2 / "out" / "n512"), dict(P3_N=512, P3_SNAP=R2 / "snapshots_n512")
    for s in args:          # production peaks at 256^3: A/twin 5.8 GB, B1 flipped split 4 9.5 GB; x 8 particles
        spec += [prod(f"{r}_s{s}{p}", 16, 1.3 * 8 * m, out, env) for p in "pm"
                 for r, m in (("A_nu+0.05_fa", 5.8), ("twin_onset_fa", 5.8), ("B1_flipped_fa", 9.5), ("twin_flipped_fa", 5.8))]
elif kind == "prod":
    n, split, tag, inj = int(args[0]), int(args[1]), args[2], {"nu+0.05": 15.5, "flipped": 14.2, "nu+0.02": 5.8}
    out = str(R2 / "out" / tag)
    env = dict(P3_N=n, P3_SPLIT=split, P3_VEL_SNAP=int(tag.startswith("step2")), P3_SNAP=R2 / f"snapshots_{tag}")
    for j in args[3:]:
        r, c = j.split("_")[:2]
        m = 1.3 * (5.8 + (0.26 * split / 4 * inj[c] if r in ("B1", "B2") else 0)) * (n / 256) ** 3
        spec.append(prod(j, 16 if n > 256 else 8, m, out, env))
        if n > 256:     # 512^3 B takes ~2 h: hold its place, and start none after 12:30 (results pulled by 15:00)
            spec[-1].update(block=True, latest=os.environ.get("P3_LATEST", "2026-12-18T12:30:00+00:00"))
print("\n".join(json.dumps(d) for d in spec))
