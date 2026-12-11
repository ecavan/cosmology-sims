"""D5 (instructor 2026-12-10, second list): the data and simulation workflows run end to end on the worked example of
docs/tutorial.md (paper one's running vacuum) in under 15 minutes on this Mac.
Steps (in a fresh directory): cosmology-sims new rvm_demo --from rvm; cosmology-sims fit rvm_demo.py --data bao sn cmb fsigma8
--chain; cosmology-sims report rvm_demo.py; cosmology-sims simulate rvm_demo.py --n 128 --box 256 --paired --field symmetron
--lc 3; cosmology-sims report rvm_demo.py.
Mark (fixed before the run): every step exits 0, writes its files, total wall time < 900 s.
Usage: python3 d5_workflows.py WORKDIR"""
import subprocess, sys, time
from pathlib import Path

work = Path(sys.argv[1])
work.mkdir(parents=True, exist_ok=True)
exe = str(Path(sys.executable).with_name("cosmology-sims"))
steps = [["new", "rvm_demo", "--from", "rvm"],
         ["fit", "rvm_demo.py", "--data", "bao", "sn", "cmb", "fsigma8", "--chain"],
         ["report", "rvm_demo.py"],
         ["simulate", "rvm_demo.py", "--n", "128", "--box", "256", "--paired", "--field", "symmetron", "--lc", "3"],
         ["report", "rvm_demo.py"]]
want = {1: ["rvm_demo.py"], 2: ["rvm_demo_fit.json", "rvm_demo_chain.npy"], 3: ["rvm_demo_report.html"],
        4: ["rvm_demo_sim.npz", "rvm_demo_sim.json"], 5: ["rvm_demo_report.html", "rvm_demo_report.png"]}
t0, ok = time.time(), True
for i, s in enumerate(steps, 1):
    t = time.time()
    r = subprocess.run([exe, *s], cwd=work, capture_output=True, text=True)
    files = all((work / f).exists() for f in want[i])
    ok &= r.returncode == 0 and files
    print(f"cosmology-sims {' '.join(s)}: exit {r.returncode}, files {'ok' if files else 'MISSING'}, {time.time() - t:.0f} s")
    print("   " + "\n   ".join((r.stdout + r.stderr).strip().splitlines()[-9:]), flush=True)
total = time.time() - t0
ok &= total < 900
print(f"total {total:.0f} s (mark < 900 s)")
print("D5", "PASS" if ok else "FAIL")
sys.exit(0 if ok else 1)
