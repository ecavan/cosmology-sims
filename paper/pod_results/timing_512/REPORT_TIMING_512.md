# Timing rows at n = 512 and the memory column, cosmology-sims software paper (pod)

Machine: CPU Neoverse-V3; cores (nproc) 96; cpu.max max 100000; RAM 185 GB; Debian GNU/Linux 12 (bookworm); kernel 6.12.68-92.122.amzn2023.aarch64; Python 3.11.18; cosmology-sims 2.1.3 (Location: /home/elijahcavan/v512/lib/python3.11/site-packages)

Idle load average before the first run: 0.25 0.53 0.45

Runs: GR unless stated, box 256 Mpc/h, seed 1, z = 0, 8 threads, one process per run (paper/run_sim.py, unchanged), one run at a time, nothing else on the pod. cosmology-sims 2.1.3 installed with pip (not built from source). Wall = the run_to call. Peak RSS = getrusage of the process (ru_maxrss KiB, converted). memory_estimate = cs.memory_estimate for the matching kind (gravity, cola, fofr, ndgp). Mean ± SE over repeats, n = repeats; the memory rows are one repeat each (no SE). Screened f(R): fR0 = 1e-5. nDGP: r_c H0 = 1.

| config | n | repeats | wall mean ± SE (s) | peak RSS mean ± SE (GB) | memory_estimate (GB) | RSS / estimate |
|---|---|---|---|---|---|---|
| pm200 | 512 | 3 | 2490.37 ± 2.37 | 14.518 ± 0.000 | 11.156 | 1.30 |
| cola20 | 128 | 1 | 5.52 | 0.360 | 0.416 | 0.87 |
| cola20 | 256 | 1 | 46.25 | 2.707 | 2.955 | 0.92 |
| cola20 | 512 | 1 | 389.47 | 21.499 | 23.273 | 0.92 |
| cola20 | 64 | 1 | 0.70 | 0.067 | 0.098 | 0.68 |
| fr | 128 | 1 | 154.78 | 0.343 | 0.414 | 0.83 |
| ndgp | 128 | 1 | 1017.87 | 0.436 | 0.494 | 0.88 |
| pm200 | 128 | 1 | 34.96 | 0.250 | 0.322 | 0.78 |
| pm200 | 256 | 1 | 296.32 | 1.836 | 1.526 | 1.20 |
| pm200 | 64 | 1 | 4.66 | 0.051 | 0.171 | 0.30 |

## Per run (1-minute, 5-minute and 15-minute load average at start and end of run_to)

| tag | wall run_to (s) | setup (s) | peak RSS (GB) | load start | load end |
|---|---|---|---|---|---|
| g_pm200_n512_r1 | 2488.50 | 0.00 | 14.517 | 1.69 / 0.92 / 0.59 | 3.32 / 3.41 / 3.13 |
| g_pm200_n512_r2 | 2487.53 | 0.00 | 14.518 | 3.32 / 3.41 / 3.13 | 3.42 / 3.40 / 3.41 |
| g_pm200_n512_r3 | 2495.08 | 0.00 | 14.519 | 3.42 / 3.40 / 3.41 | 3.20 / 3.14 / 3.33 |
| m_cola20_n128 | 5.52 | 0.00 | 0.360 | 3.79 / 3.30 / 3.31 | 3.56 / 3.26 / 3.29 |
| m_cola20_n256 | 46.25 | 0.00 | 2.707 | 3.56 / 3.26 / 3.29 | 3.05 / 3.19 / 3.27 |
| m_cola20_n512 | 389.47 | 0.00 | 21.499 | 3.05 / 3.19 / 3.27 | 2.89 / 2.90 / 3.08 |
| m_cola20_n64 | 0.70 | 0.00 | 0.067 | 4.03 / 3.34 / 3.32 | 4.03 / 3.34 / 3.32 |
| m_fr_n128 | 154.78 | 0.00 | 0.343 | 2.89 / 2.90 / 3.08 | 4.59 / 3.53 / 3.29 |
| m_ndgp_n128 | 1017.87 | 0.00 | 0.436 | 4.59 / 3.53 / 3.29 | 3.54 / 3.08 / 2.96 |
| m_pm200_n128 | 34.96 | 0.00 | 0.250 | 3.02 / 3.11 / 3.32 | 2.94 / 3.09 / 3.30 |
| m_pm200_n256 | 296.32 | 0.00 | 1.836 | 2.94 / 3.09 / 3.30 | 4.03 / 3.34 / 3.32 |
| m_pm200_n64 | 4.66 | 0.00 | 0.051 | 3.20 / 3.14 / 3.33 | 3.02 / 3.11 / 3.32 |
| probe_pm1_n512 | 37.95 | 0.00 | 14.519 | 0.25 / 0.53 / 0.45 | 1.69 / 0.92 / 0.59 |

The probe (probe_pm1_n512) is one PM step to z = 0 at n = 512, used only to size the repeats.

## Driver log

```
2026-12-13 01:18:14 machine: CPU Neoverse-V3; cores (nproc) 96; cpu.max max 100000; RAM 185 GB; Debian GNU/Linux 12 (bookworm); kernel 6.12.68-92.122.amzn2023.aarch64; Python 3.11.18; cosmology-sims 2.1.3 (Location: /home/elijahcavan/v512/lib/python3.11/site-packages)
2026-12-13 01:18:14 idle loadavg before first run: 0.25 0.53 0.45
2026-12-13 01:19:01 probe_pm1_n512 rc=0 loadavg start 0.25 0.53 0.45 end 1.69 0.92 0.59; probe_pm1_n512: run 38.0 s, setup 0.0 s, peak RSS 0.01 GB
2026-12-13 01:19:01 one PM step at 512: 37.95 s; projected 3 x PM-200 = 3 x 200 x that x 1.2 -> repeats 3
2026-12-13 02:00:39 g_pm200_n512_r1 rc=0 loadavg start 1.69 0.92 0.59 end 3.32 3.41 3.13; g_pm200_n512_r1: run 2488.5 s, setup 0.0 s, peak RSS 0.01 GB
2026-12-13 02:42:17 g_pm200_n512_r2 rc=0 loadavg start 3.32 3.41 3.13 end 3.42 3.40 3.41; g_pm200_n512_r2: run 2487.5 s, setup 0.0 s, peak RSS 0.01 GB
2026-12-13 03:24:02 g_pm200_n512_r3 rc=0 loadavg start 3.42 3.40 3.41 end 3.20 3.14 3.33; g_pm200_n512_r3: run 2495.1 s, setup 0.0 s, peak RSS 0.01 GB
2026-12-13 03:24:07 m_pm200_n64 rc=0 loadavg start 3.20 3.14 3.33 end 3.02 3.11 3.32; m_pm200_n64: run 4.7 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-13 03:24:43 m_pm200_n128 rc=0 loadavg start 3.02 3.11 3.32 end 2.94 3.09 3.30; m_pm200_n128: run 35.0 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-13 03:29:40 m_pm200_n256 rc=0 loadavg start 2.94 3.09 3.30 end 4.03 3.34 3.32; m_pm200_n256: run 296.3 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-13 03:29:41 m_cola20_n64 rc=0 loadavg start 4.03 3.34 3.32 end 3.79 3.30 3.31; m_cola20_n64: run 0.7 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-13 03:29:47 m_cola20_n128 rc=0 loadavg start 3.79 3.30 3.31 end 3.56 3.26 3.29; m_cola20_n128: run 5.5 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-13 03:30:35 m_cola20_n256 rc=0 loadavg start 3.56 3.26 3.29 end 3.05 3.19 3.27; m_cola20_n256: run 46.2 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-13 03:37:14 m_cola20_n512 rc=0 loadavg start 3.05 3.19 3.27 end 2.89 2.89 3.08; m_cola20_n512: run 389.5 s, setup 0.0 s, peak RSS 0.02 GB
2026-12-13 03:39:49 m_fr_n128 rc=0 loadavg start 2.89 2.89 3.08 end 4.59 3.53 3.29; m_fr_n128: run 154.8 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-13 03:56:47 m_ndgp_n128 rc=0 loadavg start 4.59 3.53 3.29 end 3.54 3.08 2.96; m_ndgp_n128: run 1017.9 s, setup 0.0 s, peak RSS 0.00 GB
2026-12-13 03:56:47 runs done, elapsed 9514 s
```
