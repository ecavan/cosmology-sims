"""run_round2.sh sizing: python3 round2_sizing.py SPLIT SCALE CORES THREADS MEM_GB N_SEEDS N_PHASES
-> "workers disk_GB_needed GB_per_job wall_s_per_job". Inputs measured in production (STAGE2), split 4."""
import sys
split, scale, cores, threads, mem, ns, nph = map(float, sys.argv[1:])
f = split / 4
n0 = 16.78                                     # 256^3 particles, millions
# B1 s8 seed 1 + in production (split 4): created particles (millions) at z = 0 and z = 0.5, per coupling
inj = {"nu+0.05": (15.51, 10.64), "flipped": (14.21, 6.54), "nu+0.02": (5.82, 4.07)}
# peak RSS of a production job: 5.8 GB + 0.26 GB per million created particles (STAGE2: A 5.76 GB; B1 s8 split 4
# 9.46-9.78 GB, about 260 B per created particle on all three couplings); +15 % margin
jobmem = max(0.3, 1.15 * scale * (5.8 + 0.26 * f * max(i for i, _ in inj.values())))
workers = int(max(1, min(cores // threads, (0.85 * mem) // jobmem)))
# snapshots: 28 B per particle (pos, mom, w as f32) at z = 0.5 for every job, and at z = 0 for seed 1 +
snap = sum((n0 + f * i5) * ns * nph + (n0 + f * i) for i, i5 in inj.values()) * scale * 28e6 / 1e9
# wall per job for the deadline guard (s, 8 threads): 34 s per million created particles over A's 360 s
est = 360 + 34 * f * max(i for i, _ in inj.values())
print(workers, round(1.2 * snap + 5, 1), round(jobmem, 1), int(scale * est))
