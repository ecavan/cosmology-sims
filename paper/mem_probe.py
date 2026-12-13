"""Item 3 (v2.2-dev): where the peak memory of a Gravity run is set. One process per run; prints one JSON line.
    python mem_probe.py METHOD N [THREADS [STEPS [ckpt]]]   METHOD pm (200 steps) or cola (20 steps); GR, box 256 Mpc/h,
                                                             seed 1, z = 0; "ckpt" also writes one checkpoint after the run
Peak RSS (getrusage ru_maxrss: bytes on macOS, KiB on Linux) is read after each phase; it is a running maximum, so the
first phase at which it reaches its final value is where the peak is set:
  import     after importing the package
  field      after the linear field (Gravity.delta0)
  construct  after building the particle set (Gravity.pm: Zel'dovich or COLA start)
  run        after run_to(z = 0)
  ckpt       after Gravity.checkpoint() (only with "ckpt")
No power spectrum or deposit is computed (those belong to the analysis, not the run)."""
import json
import resource
import sys
import time

RSS_UNIT = 1 if sys.platform == "darwin" else 1024
rss = lambda: resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * RSS_UNIT
method, n = sys.argv[1], int(sys.argv[2])
threads = int(sys.argv[3]) if len(sys.argv) > 3 else 8
steps = int(sys.argv[4]) if len(sys.argv) > 4 else (200 if method == "pm" else 20)
ckpt = len(sys.argv) > 5 and sys.argv[5] == "ckpt"
out = {"method": method, "n": n, "threads": threads, "platform": sys.platform, "steps": steps}
out["import"] = rss()
import cosmology_sims as cs  # noqa: E402
out["version"] = cs.__version__
out["import"] = rss()
import inspect  # noqa: E402
# the same field as v2.1.4 when the installed version has ic_mode (v2.2), so before/after compare only the memory changes
icm = {"ic_mode": "legacy"} if "ic_mode" in inspect.signature(cs.Gravity).parameters else {}
out["ic_mode"] = icm.get("ic_mode", "legacy (v2.1.4)")
sim = cs.Gravity(cs.Cosmology(), n=n, box=256.0, seed=1, steps=steps, method=method, threads=threads, **icm)
t = time.time()
_ = sim.delta0
out["field"] = rss()
_ = sim.pm
out["construct"] = rss()
sim.run_to(z=0)
out["run"] = rss()
out["wall_run_s"] = time.time() - t
if ckpt:
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        sim.checkpoint(d)
        out["ckpt"] = rss()
out["memory_estimate"] = cs.memory_estimate("gravity" if method == "pm" else "cola", n, quiet=True)
print(json.dumps(out))
