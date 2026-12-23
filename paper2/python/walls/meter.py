"""Run a command and report its wall time and peak resident memory (the child's maxrss; no GNU time on the pods).
    meter.py LOG -- CMD ARGS...     appends "wall_s=.. maxrss_gb=.. rc=.." and the command to LOG; exits with CMD's code
"""
import resource, subprocess, sys, time

log = sys.argv[1]; cmd = sys.argv[sys.argv.index('--') + 1:]
t0 = time.time(); rc = subprocess.call(cmd)
gb = resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss / 2 ** 20   # Linux: kB
with open(log, 'a') as f:
    f.write(f"{time.strftime('%F %T', time.gmtime())} wall_s={time.time() - t0:.0f} maxrss_gb={gb:.2f} rc={rc} cmd={' '.join(cmd)}\n")
sys.exit(rc)
