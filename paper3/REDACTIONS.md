# Redactions

Machine names, home paths and host fields were removed from the files below for the release. Nothing else in the
records was changed: no number, date, verdict or registration text.

- Compute nodes are `node01` to `node37`, the same number for the same machine in every file.
- `$P3_WORK` is the output root of the runs, and `$VENV_<name>` a Python environment.
- In the scripts these are environment variables (see README.md). `production.py` and `split_conv.py` no longer
  write the host name to `result.json`.
- `test_round10_score.py` skips the part that needs spectra when they are absent.

A checksum quoted in a PREDICTIONS or STAGE file refers to the file as it was used in the run, not to the copy here.
The sha256 of each file before redaction:

| file | sha256 before |
|---|---|
| `PREDICTIONS.md` | `169e3ca9f9d90379d8721237bb7f29e9164b211ea679325acf3d86e00d20e4fe` |
| `PREDICTIONS_B1PRIME.md` | `612bb5a779a2e372984ef4a97d45e98b2f257c9efa34abb1112b7e2417225037` |
| `STAGE10.md` | `a82c4b69f91d2a2ee2fd70d0a91c0755a26d162435864636397fbadd147b734a` |
| `STAGE11.md` | `b87e5666d503adb17ae60d2d2f9d834fd0fc547e8a1dcf51f652c28cc0684556` |
| `STAGE12.md` | `697fc8edc7cc9c7860448852ab18fb258385852fd545081a93247a58f663b60a` |
| `STAGE2.md` | `17dac5adfbc8152f818d28251d9cde60d5a3310a6c3bca7ec9ab3e2e0f20aedb` |
| `STAGE3.md` | `d13491f0b7e90632dbb58c06a54d98023c4b3911f0838037b33ab6d961a6d4d1` |
| `STAGE4.md` | `818df9c187d994870b0f5103b3cca527520d9574bfbbc84659ab3be44829ab3f` |
| `STAGE5.md` | `3f033fea844e5f4b3adb079959f1020f0f9a5419a16643c4da2366bb71f1dff3` |
| `STAGE6.md` | `36b3be4fb34cb76d97edf686cc53bfd06e0dfb7034135201f9853db21d35baf6` |
| `STAGE7.md` | `01260a66f0a65252f23ee3b283a98796b136ed5ac05ffb4af1a5304f150028db` |
| `STAGE8.md` | `87c3dab162ec558d4dc8cf2984ac388fd277aa33ee785436731d9433bd5edb5d` |
| `STAGE9.md` | `8b8b1dda819fc189f57c87d92340e4a0a6d0d73b25dab1238a0d75c4e6c43a49` |
| `b1prime_run.sh` | `c313369e4222c9e018053aaf350ed64546e5b8e7813f0bdc6cfc202ac2d2aa61` |
| `draft_2026-12/ez_checks.py` | `83e208a79c82bb89467ca58df3307521c3386fe8bde59b1825ae478cee55c9bd` |
| `draft_2026-12/rerun_weights.py` | `a5c80f509a4c011a50ef6c8976fcdddd11175c3f1cefee6de5056cdc21eff264` |
| `production.py` | `2bcd9a6ea4b4a9ff7e8826e0039206727fe73e16bd3436aa2f0c26d771e03038` |
| `rescore_snapshots.py` | `da4bcdb028eaf934604d44ad84dd1cb47116be4ad36080aa4e7872c93d452839` |
| `round10_run.sh` | `4d538377dc3eacd183740f2f54dddb9baf997f9f0723a14deb10639463cd4456` |
| `round10_specs.py` | `f88a19f7332a8cacdef18eb08d6032ee79c673f91869b57aa3ff20408cbc596e` |
| `round2_launch.sh` | `7df6325015d03452f5c294573607a4f237799ceb6184b630335ce3bcb92ffe40` |
| `round2_launch2.sh` | `d692f2d708c49859f82df26d0d6d7a2d65f70693049d4ec68cbdaf24866c85f3` |
| `round2_repool.sh` | `0f907264421e4baa611b5315f296b4fe22a3bb01a167048761dfd4ff6d4cea1d` |
| `round2_specs.py` | `1b0fbb88a83d1fbefb96f6cbdca956698940ca492075b1feee9064fb35a59055` |
| `round2_step1.sh` | `0ccb23153d693586c0586791f75f81b85c9231337d072fcb1e0e54bd9e7bd785` |
| `round3_hist.py` | `3fdd200ba484fe7ccf13ec139090bbb9733f6276e60ef765fea6b700c1084466` |
| `round8_pool.sh` | `19f2caaf3a611a2be2feb8c416762c8ed8a2c35cf045ba5001bc4f5c892183db` |
| `round8_specs.py` | `a5c638be4013ceebeaed227f722c68db42a0fb96ed8a051c7ec61e170e9ec0d6` |
| `round9_pool.sh` | `001d01c2d19ec98554749c041e80dadbf3143f7dae68ff285f9e145a06a49cf2` |
| `round9_pool_np.sh` | `836fe4a054fd4f06b69db43a6de80fc98dd33f142b91241470c07fe322d6f39c` |
| `round9_specs.py` | `b9c3eff0844317f53ad82a31018c197eccf84dd6bbe7e2698df6c7078b2a8b6d` |
| `round9_specs_b.py` | `0552305e4e6e4bf66f74b3a480cf6f5868684bf1f47ae521217e4e09c4d50400` |
| `split_conv.py` | `d4e767910f12777c3a94fd493e08aabc67fbf08862f150895d649bd0d76aa1b5` |

## Outside `paper3/`

The home path was removed from two traceback lines of an older log (`/.../cosmology-sims/` is now `cosmology-sims/`);
nothing else in it was changed. In the three timing files, the home directory of the package path is now `$HOME/`.

| file | sha256 before |
|---|---|
| `validation/v2/d5_workflows.run1.out.txt` | `c11859f4be9fc8382f17c1c5e2eae194f3d70d5086c68b891650620839d9e7c8` |
| `paper/pod_results/timing_512/REPORT_TIMING_512.md` | `91fe941e7544893993245e91039fd51994e77f75af7ddc88080bec46756b0b6b` |
| `paper/pod_results/timing_512/out/report_stdout.txt` | `01e3e241aecda1bcca7ae5c63438073d1b7c32f95e78a8f4656ee66d9a11f5f5` |
| `paper/pod_results/timing_512/out/timing_log.txt` | `93a3ad9c1625d81cdb6d7c8ccfa96b1d43ebfdba2e2608a3a32f48a1b8d71abc` |
