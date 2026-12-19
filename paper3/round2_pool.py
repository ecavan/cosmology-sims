"""Round 2 pool for one pod: runs a job list under a core budget and a memory budget, resumable, with a last-start
deadline and a free-disk floor. No rm, no mv.

    python round2_pool.py SPEC.jsonl LOG [--cores 80] [--mem-frac 0.85] [--last-start 2026-12-18T14:00:00+00:00]
                                         [--min-free-gb 200] [--disk PATH]

SPEC: one JSON object per line, in priority order: {"job", "cmd": [argv], "done": path, "threads", "mem_gb"} and
optional "block" (when it does not fit, its cores and memory are held back from later jobs) and "latest" (ISO time
after which it is not started) and "after" (a claim name that must exist first: priority across pools), "claim" (claim name, default the job
name: needed when the same job name runs at another resolution or in another directory).
A job is skipped when `done` exists. A job starts only when its threads fit the free cores and its mem_gb fits the
memory budget (mem_frac x MemTotal, minus the mem_gb of running jobs and of --external jobs still alive).
--external PID:MEM_GB:THREADS (repeatable) counts a job started outside this pool (e.g. by an earlier pool) until
its PID exits. `done` is checked again just before each start. Larger jobs never block
smaller ones behind them (first fit in list order). Each job's stdout/stderr goes to LOG.<job>.
"""
import argparse
import datetime as dt
import json
import os
import shutil
import subprocess
import time


def now():
    return dt.datetime.now(dt.timezone.utc)


def alive(pid):
    """True while pid runs; a zombie (its parent pool was stopped, nobody reaps it) counts as ended"""
    try:
        return open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


def pod_load(known):
    """(threads, GB) held by every live split_conv.py/production.py job on this pod, whichever pool started it:
    threads from its --threads, memory = the spec estimate for that job name (known) or 1.3 x its current RSS."""
    th = gb = big = 0.0
    for d in os.listdir("/proc"):
        if not d.isdigit() or not alive(d):
            continue
        try:
            a = open(f"/proc/{d}/cmdline").read().split("\0")
            if "job" not in a or not any(x.endswith(("split_conv.py", "production.py")) for x in a):
                continue
            job = a[a.index("job") + 1]
            th += int(a[a.index("--threads") + 1]) if "--threads" in a else 8
            rss = int(next(l for l in open(f"/proc/{d}/status") if l.startswith("VmRSS")).split()[1]) / 2**20
            m = known[job]["mem_gb"] if job in known else 1.3 * rss
            gb += m
            big += m if known.get(job, {}).get("block") else 0
        except (OSError, ValueError, StopIteration, IndexError):
            pass
    return th, gb, big


def claim(d, job):
    """Atomically claim `job` on the shared home (O_EXCL), so pods with overlapping lists never run the same job"""
    os.makedirs(d, exist_ok=True)
    try:
        os.close(os.open(os.path.join(d, job), os.O_CREAT | os.O_EXCL | os.O_WRONLY))
        return True
    except FileExistsError:
        return False


def running_elsewhere(job):
    """True if a live process on this pod already runs `job` (e.g. one started by an earlier pool)"""
    for d in os.listdir("/proc"):
        if d.isdigit() and int(d) != os.getpid() and alive(d):
            try:
                if f"\0{job}\0" in open(f"/proc/{d}/cmdline").read():
                    return True
            except OSError:
                pass
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("log")
    ap.add_argument("--cores", type=int, default=80)
    ap.add_argument("--mem-frac", type=float, default=0.85)
    ap.add_argument("--last-start", default="2026-12-18T14:00:00+00:00")
    ap.add_argument("--min-free-gb", type=float, default=200.0)
    ap.add_argument("--disk", default=os.path.expanduser("~"))
    ap.add_argument("--external", action="append", default=[])
    ap.add_argument("--small-cap", type=float, default=0.0, help="pod-wide only: memory of all non-block jobs on the pod "
                    "(other pools too) plus a new job may not exceed this (keeps room for a block job's next start)")
    ap.add_argument("--claims", help="shared directory of claim files (one per started job, all pods)")
    ap.add_argument("--pod-wide", action="store_true", help="count every job process on the pod (other pools too); "
                    "memory from the specs in --known files or 1.3 x RSS")
    ap.add_argument("--known", action="append", default=[], help="spec files whose mem_gb estimates apply to running jobs")
    a = ap.parse_args()
    last = dt.datetime.fromisoformat(a.last_start)
    todo = [json.loads(x) for x in open(a.spec) if x.strip()]
    mem_total = a.mem_frac * int(next(l for l in open("/proc/meminfo") if l.startswith("MemTotal")).split()[1]) / 2**20
    ext = [(int(p), float(m), int(t)) for p, m, t in (e.split(":") for e in a.external)]
    known = {d["job"]: d for f in a.known + [a.spec] for d in map(json.loads, filter(str.strip, open(f)))}

    def say(m):
        with open(a.log, "a") as f:
            f.write(f"{now().isoformat(timespec='seconds')} {m}\n")
    say(f"pool start: {len(todo)} jobs, cores {a.cores}, memory budget {mem_total:.0f} GB, last start {a.last_start}")
    todo = [j for j in todo if not os.path.exists(j["done"]) or say(f"done already {j['job']}")]
    todo = [j for j in todo if j["mem_gb"] <= mem_total or say(f"never fits here ({j['mem_gb']} GB): {j['job']}")]
    running = {}
    stopped = False
    while todo or running or ext:
        for name, (p, j, t0) in list(running.items()):
            if p.poll() is not None:
                say(f"end {name} rc={p.returncode} wall {time.time() - t0:.0f} s")
                del running[name]
        if todo and not stopped:
            if now() >= last:
                say(f"LAST START {a.last_start} reached: not starting {len(todo)} job(s): {' '.join(j['job'] for j in todo)}")
                stopped, todo = True, []
            elif shutil.disk_usage(a.disk).free / 2**30 < a.min_free_gb:
                say(f"DISK: free < {a.min_free_gb} GB on {a.disk}; not starting {len(todo)} job(s)")
                stopped, todo = True, []
        ext = [e for e in ext if alive(e[0]) or say(f"external {e[0]} ended")]
        if a.pod_wide:
            th, gb, big = pod_load(known)
            cores, mem = a.cores - th, mem_total - gb
            small = gb - big
        else:
            big = sum(r["mem_gb"] for _, r, _ in running.values() if r.get("block"))
            cores = a.cores - sum(j["threads"] for _, j, _ in running.values()) - sum(e[2] for e in ext)
            mem = mem_total - sum(j["mem_gb"] for _, j, _ in running.values()) - sum(e[1] for e in ext)
        for j in list(todo):
            if os.path.exists(j["done"]):
                say(f"done already {j['job']}")
                todo.remove(j)
                continue
            if j.get("latest") and now() >= dt.datetime.fromisoformat(j["latest"]):
                say(f"LATEST {j['latest']} passed: not starting {j['job']}")
                todo.remove(j)
                continue
            aft = j.get("after") or []
            aft = [aft] if isinstance(aft, str) else aft
            if aft and not (a.claims and all(os.path.exists(os.path.join(a.claims, x)) for x in aft)):
                continue                         # waits until that (higher-priority) job has been started somewhere
            fits = j["threads"] <= cores and j["mem_gb"] <= mem
            if fits and a.pod_wide and a.small_cap and not j.get("block"):
                fits = small + j["mem_gb"] <= a.small_cap
            if not fits and j.get("block"):
                if mem_total - big >= j["mem_gb"]:     # it fits once the small jobs end: hold its place
                    cores, mem = cores - j["threads"], mem - j["mem_gb"]
                continue
            if fits and not running_elsewhere(j["job"]):
                if a.claims and not claim(a.claims, j.get("claim", j["job"])):
                    say(f"claimed by another pod: {j['job']}")
                    todo.remove(j)
                    continue
                env = dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1")
                f = open(f"{a.log}.{j['job']}", "a")
                running[j["job"]] = (subprocess.Popen(j["cmd"], stdout=f, stderr=subprocess.STDOUT, env=env), j, time.time())
                say(f"start {j['job']} threads {j['threads']} mem_est {j['mem_gb']} GB")
                cores -= j["threads"]
                mem -= j["mem_gb"]
                if a.pod_wide and not j.get("block"):
                    small += j["mem_gb"]
                todo.remove(j)
        if not running and not ext and todo and all(j["threads"] > a.cores or j["mem_gb"] > mem_total for j in todo):
            say(f"CANNOT FIT: {' '.join(j['job'] for j in todo)}")
            break
        time.sleep(15)
    say("pool ALL DONE")


if __name__ == "__main__":
    main()
