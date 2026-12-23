# Bitwise check of the release build against one committed production run

Run: B1, nu = +0.05, fixed sigma8, seed 101, phase +, 256^3 particles in a 256 Mpc/h box (`B1_nu+0.05_s8_s101p`), one of the
96 realisations behind the headline results. The committed run used core 3a56623 on Linux aarch64 with 8 threads: 1225 s and
9.8 GB. The rule is fixed before the check: **PASS if and only if all eight P(k) arrays have the hashes below.** The z = 0 array is the headline
one. A failure is reported, not adjusted.

Run it on the production platform (Linux aarch64). On an Apple Mac the last digit is known to differ, so a Mac cannot decide it.

```bash
export P3_WORK=/path/with/space            # empty output root, outside the repository
git clone --branch release-2.3.0 --single-branch https://github.com/ecavan/cosmology-sims.git "$P3_WORK/cosmology-sims"
cd "$P3_WORK/cosmology-sims" && git rev-parse HEAD
python3 -m venv "$P3_WORK/venv" && . "$P3_WORK/venv/bin/activate"
pip install maturin numpy scipy pytest && maturin develop --release
cd paper3
P3_N=256 P3_BOX=256 P3_SPLIT=4 P3_OUT="$P3_WORK/check" P3_SNAP="$P3_WORK/snap" OMP_NUM_THREADS=1 \
  python production.py job B1_nu+0.05_s8_s101p --threads 8
python check_release_run.py "$P3_WORK/check/B1_nu+0.05_s8_s101p"
python -c "import sys, platform, numpy, scipy; print(sys.version, platform.platform(), numpy.__version__, scipy.__version__)"
```

Expected: `extra_scale` = 1.1941921865764258, and sha256 of each array's little-endian float64 bytes (shape 3 x 128: k, P, number of modes):

| array | sha256 |
|---|---|
| **pk_0.0000 (z = 0)** | `4c362a8c9a291fad50331a9e6f733f733533e45d073ffff22d7ccf8cd06798d5` |
| pk_0.0202 | `774f4b5aae2d32e02fb3960bd3d5b31444c8085fd76ae1c050fadba828965ff6` |
| pk_0.0408 | `66ef012d97d4cdc4da8e9b5939468fb0e5bb59f0b8599340568460a9963faaa6` |
| pk_0.4703 | `64b5c5d948fe6b48ff1c9dd0c0596cd5c25b4d59cb40e2cd17bcaeed583ee65d` |
| pk_0.5000 | `99ecb496091b7c8493153ea79bb4d2b06fe57a3283539f09ff178880ab4bdbe2` |
| pk_0.5303 | `67709643e4b4d870e80059bd08e44eadfdba4d623a21f9c1ca6228a3ebbdae13` |
| pk_1.0000 | `ce714719828b462d71d8b1fa0234d8cebb81c7f4b36222bfe5244e29fc7f2d03` |
| pk_2.0000 | `a25a882221d2bfb59f6ee82ed1d04570ebe0cc6a1ce275d2951f156870048d1d` |

If `extra_scale` differs, the starting amplitude differs. That number comes from Python (the linear growth integration), so the cause is the
Python environment or the platform, not the simulation code. Report it as such: the check then fails without testing the build.
Two committed runs of this job, on different days, gave these same hashes.
