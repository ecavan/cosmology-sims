"""Runs the frozen benchmark (PLAN.md): for each seed, the cosmology-sims GR run (which also writes the shared
Gadget ICs), then FML GR, then F5 and nDGP in both codes. One run at a time, THREADS threads each, every process under
/usr/bin/time -v. Resumable: a run whose JSON exists is skipped. Log: OUT/log.txt.
    python run_all.py OUT NBODY TEMPLATE"""
import json
import re
import subprocess
import sys
import time
from pathlib import Path

out, nbody, template = Path(sys.argv[1]).resolve(), sys.argv[2], sys.argv[3]
N, BOX, STEPS, THREADS, SEEDS = 128, 256.0, 200, 4, (1, 2, 3)
PY = sys.executable
HERE = Path(__file__).resolve().parent
out.mkdir(parents=True, exist_ok=True)
log = open(out / "log.txt", "a")


def say(msg):
    line = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
    print(line, flush=True)
    log.write(line + "\n"); log.flush()


def timed(cmd, tag):
    t0 = time.perf_counter()
    p = subprocess.run(["/usr/bin/time", "-v", *cmd], cwd=HERE, capture_output=True, text=True)
    wall = time.perf_counter() - t0
    (out / f"{tag}.time.txt").write_text(p.stdout + "\n----\n" + p.stderr)
    rss = re.search(r"Maximum resident set size \(kbytes\): (\d+)", p.stderr)
    return p.returncode, wall, int(rss.group(1)) if rss else None


for seed in SEEDS:
    for model in ("gr", "fr", "ndgp"):
        tag = f"cs_{model}_s{seed}"
        if not (out / f"{tag}.json").exists():
            say(f"start {tag}")
            cmd = [PY, "run_cs.py", model, str(N), str(BOX), str(seed), str(STEPS), str(out), str(THREADS)]
            rc, wall, rss = timed(cmd + (["ics"] if model == "gr" else []), tag)
            if rc == 0:
                d = json.loads((out / f"{tag}.json").read_text())
                d.update(process_wall_s=wall, process_maxrss_kB=rss)
                (out / f"{tag}.json").write_text(json.dumps(d, indent=1))
            say(f"end {tag} rc={rc} wall={wall:.1f}s maxrss={rss}kB")
        tag = f"fml_{model}_s{seed}"
        if not (out / f"{tag}.json").exists():
            say(f"start {tag}")
            rc, wall, rss = timed([PY, "run_fml.py", model, str(N), str(BOX), str(seed), str(STEPS), str(out),
                                   str(THREADS), nbody, template], tag + ".outer")
            say(f"end {tag} rc={rc} (FML rc in JSON) wall={wall:.1f}s")
say("ALL DONE")
