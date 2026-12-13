# Timing run for the cosmology-sims paper (fig 6), pod

Cores: the pod has no CPU quota (cgroup cpu.max = max) and is the only workload pod on its node (only node daemonsets such as the Datadog agent share it), so cores are not shared with other jobs. The home directory (outputs) is a shared NFS volume used by other pods.

Machine: Neoverse-V3; nproc 96; cpu.max max 100000; RAM 185 GB; Debian GNU/Linux 12 (bookworm); kernel 6.12.68-92.122.amzn2023.aarch64; Python 3.11.18; cosmology-sims 2.1.3

Runs: box 256 Mpc/h, seed 1, z = 0, 8 threads, one process per run (paper/run_sim.py), one run at a time, 3 repeats each. Wall = the run_to call. Peak RSS = getrusage of the process (Linux ru_maxrss is KiB, converted). memory_estimate = cs.memory_estimate for the matching kind (gravity for PM-200, cola, fofr, ndgp). Mean ± SE over repeats, n = repeats. fig6_timing_pod.py is fig6_timing.py with only those two changes and the plot title.

| config | n | threads | repeats | wall mean ± SE (s) | peak RSS mean ± SE (GB) | memory_estimate (GB) | RSS / estimate | mean load1 at start |
|---|---|---|---|---|---|---|---|---|
| pm200 | 64 | 8.0 | 3 | 4.61 ± 0.02 | 0.051 ± 0.000 | 0.171 | 0.30 | 2.34 |
| pm200 | 128 | 8.0 | 3 | 34.96 ± 0.02 | 0.250 ± 0.000 | 0.322 | 0.78 | 2.98 |
| pm200 | 256 | 8.0 | 3 | 294.65 ± 0.73 | 1.835 ± 0.000 | 1.526 | 1.20 | 4.89 |
| cola20 | 64 | 8.0 | 3 | 0.68 ± 0.00 | 0.067 ± 0.000 | 0.098 | 0.68 | 2.98 |
| cola20 | 128 | 8.0 | 3 | 5.34 ± 0.01 | 0.360 ± 0.000 | 0.416 | 0.87 | 2.78 |
| cola20 | 256 | 8.0 | 3 | 45.19 ± 0.13 | 2.709 ± 0.000 | 2.955 | 0.92 | 3.57 |
| cola20 | 512 | 8.0 | 3 | 381.74 ± 0.96 | 21.499 ± 0.000 | 23.273 | 0.92 | 2.92 |
| fr | 128 | 8.0 | 3 | 154.60 ± 0.29 | 0.343 ± 0.000 | 0.414 | 0.83 | 2.68 |
| ndgp | 128 | 8.0 | 3 | 1000.26 ± 1.24 | 0.437 ± 0.001 | 0.494 | 0.89 | 5.85 |

## Per run (1-minute load average at start and end)

| tag | wall run_to (s) | setup (s) | peak RSS (GB) | load1 start | load1 end |
|---|---|---|---|---|---|
| c128_fr_s1_r1 | 154.86 | 0.00 | 0.344 | 2.87 | 6.00 |
| c128_fr_s1_r2 | 154.03 | 0.00 | 0.344 | 2.45 | 5.68 |
| c128_fr_s1_r3 | 154.91 | 0.00 | 0.343 | 2.71 | 5.87 |
| c128_ndgp_s1_r1 | 998.59 | 0.00 | 0.436 | 6.00 | 2.66 |
| c128_ndgp_s1_r2 | 999.51 | 0.00 | 0.439 | 5.68 | 2.71 |
| c128_ndgp_s1_r3 | 1002.67 | 0.00 | 0.436 | 5.87 | 2.30 |
| g_cola20_n128_r1 | 5.33 | 0.00 | 0.360 | 2.01 | 7.64 |
| g_cola20_n128_r2 | 5.32 | 0.00 | 0.360 | 2.97 | 3.86 |
| g_cola20_n128_r3 | 5.36 | 0.00 | 0.360 | 3.37 | 3.18 |
| g_cola20_n256_r1 | 45.45 | 0.00 | 2.709 | 4.08 | 3.33 |
| g_cola20_n256_r2 | 45.11 | 0.00 | 2.709 | 3.75 | 3.65 |
| g_cola20_n256_r3 | 45.00 | 0.00 | 2.709 | 2.86 | 2.87 |
| g_cola20_n512_r1 | 383.63 | 0.00 | 21.499 | 2.30 | 3.57 |
| g_cola20_n512_r2 | 381.07 | 0.00 | 21.499 | 3.57 | 3.04 |
| g_cola20_n512_r3 | 380.51 | 0.00 | 21.499 | 2.88 | 2.48 |
| g_cola20_n64_r1 | 0.68 | 0.00 | 0.067 | 1.80 | 1.80 |
| g_cola20_n64_r2 | 0.68 | 0.00 | 0.067 | 3.14 | 3.14 |
| g_cola20_n64_r3 | 0.69 | 0.00 | 0.068 | 3.99 | 3.99 |
| g_pm200_n128_r1 | 34.99 | 0.00 | 0.250 | 1.80 | 2.01 |
| g_pm200_n128_r2 | 34.96 | 0.00 | 0.250 | 3.14 | 2.97 |
| g_pm200_n128_r3 | 34.93 | 0.00 | 0.251 | 3.99 | 3.37 |
| g_pm200_n256_r1 | 295.55 | 0.00 | 1.836 | 7.64 | 4.08 |
| g_pm200_n256_r2 | 295.20 | 0.00 | 1.835 | 3.86 | 3.75 |
| g_pm200_n256_r3 | 293.21 | 0.00 | 1.834 | 3.18 | 2.86 |
| g_pm200_n64_r1 | 4.65 | 0.00 | 0.051 | 0.04 | 1.80 |
| g_pm200_n64_r2 | 4.60 | 0.00 | 0.051 | 3.33 | 3.14 |
| g_pm200_n64_r3 | 4.59 | 0.00 | 0.052 | 3.65 | 3.99 |

## Skipped for the 3 h budget

- none

## Driver log

```
2026-12-12 13:40:41 machine: Neoverse-V3; nproc 96; cpu.max max 100000; RAM 185 GB; Debian GNU/Linux 12 (bookworm); kernel 6.12.68-92.122.amzn2023.aarch64; Python 3.11.18; cosmology-sims 2.1.3
2026-12-12 13:40:41 idle loadavg before first run: 0.04 0.25 0.20
2026-12-12 13:40:46 g_pm200_n64_r1 rc=0 load1 start 0.04 end 1.80; g_pm200_n64_r1: run 4.7 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:40:47 g_cola20_n64_r1 rc=0 load1 start 1.80 end 1.80; g_cola20_n64_r1: run 0.7 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:41:22 g_pm200_n128_r1 rc=0 load1 start 1.80 end 2.01; g_pm200_n128_r1: run 35.0 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:41:27 g_cola20_n128_r1 rc=0 load1 start 2.01 end 7.64; g_cola20_n128_r1: run 5.3 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:46:24 g_pm200_n256_r1 rc=0 load1 start 7.64 end 4.08; g_pm200_n256_r1: run 295.6 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:47:11 g_cola20_n256_r1 rc=0 load1 start 4.08 end 3.33; g_cola20_n256_r1: run 45.4 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:47:15 g_pm200_n64_r2 rc=0 load1 start 3.33 end 3.14; g_pm200_n64_r2: run 4.6 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:47:16 g_cola20_n64_r2 rc=0 load1 start 3.14 end 3.14; g_cola20_n64_r2: run 0.7 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:47:51 g_pm200_n128_r2 rc=0 load1 start 3.14 end 2.97; g_pm200_n128_r2: run 35.0 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:47:57 g_cola20_n128_r2 rc=0 load1 start 2.97 end 3.86; g_cola20_n128_r2: run 5.3 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:52:54 g_pm200_n256_r2 rc=0 load1 start 3.86 end 3.75; g_pm200_n256_r2: run 295.2 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:53:40 g_cola20_n256_r2 rc=0 load1 start 3.75 end 3.65; g_cola20_n256_r2: run 45.1 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:53:45 g_pm200_n64_r3 rc=0 load1 start 3.65 end 3.99; g_pm200_n64_r3: run 4.6 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:53:46 g_cola20_n64_r3 rc=0 load1 start 3.99 end 3.99; g_cola20_n64_r3: run 0.7 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:54:21 g_pm200_n128_r3 rc=0 load1 start 3.99 end 3.37; g_pm200_n128_r3: run 34.9 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:54:26 g_cola20_n128_r3 rc=0 load1 start 3.37 end 3.18; g_cola20_n128_r3: run 5.4 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 13:59:21 g_pm200_n256_r3 rc=0 load1 start 3.18 end 2.86; g_pm200_n256_r3: run 293.2 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 14:00:07 g_cola20_n256_r3 rc=0 load1 start 2.86 end 2.87; g_cola20_n256_r3: run 45.0 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 14:02:42 c128_fr_s1_r1 rc=0 load1 start 2.87 end 6.00; c128_fr_s1_r1: run 154.9 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 14:19:21 c128_ndgp_s1_r1 rc=0 load1 start 6.00 end 2.66; c128_ndgp_s1_r1: run 998.6 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 14:21:56 c128_fr_s1_r2 rc=0 load1 start 2.66 end 5.68; c128_fr_s1_r2: run 154.0 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 14:38:36 c128_ndgp_s1_r2 rc=0 load1 start 5.68 end 2.71; c128_ndgp_s1_r2: run 999.5 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 14:41:11 c128_fr_s1_r3 rc=0 load1 start 2.71 end 5.87; c128_fr_s1_r3: run 154.9 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 14:57:54 c128_ndgp_s1_r3 rc=0 load1 start 5.87 end 2.30; c128_ndgp_s1_r3: run 1002.7 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-12 15:04:28 g_cola20_n512_r1 rc=0 load1 start 2.30 end 3.57; g_cola20_n512_r1: run 383.6 s, setup 0.0 s, peak RSS 0.02 GB
2026-12-12 15:10:58 g_cola20_n512_r2 rc=0 load1 start 3.57 end 2.88; g_cola20_n512_r2: run 381.1 s, setup 0.0 s, peak RSS 0.02 GB
2026-12-12 15:17:28 g_cola20_n512_r3 rc=0 load1 start 2.88 end 2.47; g_cola20_n512_r3: run 380.5 s, setup 0.0 s, peak RSS 0.02 GB
2026-12-12 15:17:28 runs done, elapsed 5807 s
pm200   n=  64: wall      4.6 +- 0.0 s, RSS 0.051 +- 0.000 GB (estimate 0.171, ratio 0.30), load 2.3, n = 3
pm200   n= 128: wall     35.0 +- 0.0 s, RSS 0.250 +- 0.000 GB (estimate 0.322, ratio 0.78), load 3.0, n = 3
pm200   n= 256: wall    294.7 +- 0.7 s, RSS 1.835 +- 0.000 GB (estimate 1.526, ratio 1.20), load 4.9, n = 3
cola20  n=  64: wall      0.7 +- 0.0 s, RSS 0.067 +- 0.000 GB (estimate 0.098, ratio 0.68), load 3.0, n = 3
cola20  n= 128: wall      5.3 +- 0.0 s, RSS 0.360 +- 0.000 GB (estimate 0.416, ratio 0.87), load 2.8, n = 3
cola20  n= 256: wall     45.2 +- 0.1 s, RSS 2.709 +- 0.000 GB (estimate 2.955, ratio 0.92), load 3.6, n = 3
cola20  n= 512: wall    381.7 +- 1.0 s, RSS 21.499 +- 0.000 GB (estimate 23.273, ratio 0.92), load 2.9, n = 3
fr      n= 128: wall    154.6 +- 0.3 s, RSS 0.343 +- 0.000 GB (estimate 0.414, ratio 0.83), load 2.7, n = 3
ndgp    n= 128: wall   1000.3 +- 1.2 s, RSS 0.437 +- 0.001 GB (estimate 0.494, ratio 0.89), load 5.9, n = 3
2026-12-12 15:17:31 ALL DONE
```
