"""A5: the Rust linear field (`linfield`, gravity::ics) against make_density.py with the same seed.
Pass mark (fixed before the run): P(k) ratio within 1e-6 of 1 in every shell. Also reports whether the fields are
bitwise equal (as f32) and the largest absolute difference.
    python3 a5_linear_field.py MAKE_DENSITY_PY LINFIELD_BIN OUTDIR"""
import subprocess, sys, time
import numpy as np

md, lf, out = sys.argv[1:4]
ok = True
for n, box, seed, smooth in [(64, 64.0, 1, 0.0), (128, 256.0, 1, 0.0), (64, 128.0, 7, 2.0)]:
    a, b = f'{out}/py_{n}_{seed}.f32', f'{out}/rs_{n}_{seed}.f32'
    subprocess.run([sys.executable, md, '--n', str(n), '--box', str(box), '--seed', str(seed), '--smooth', str(smooth), '--out', a], check=True, capture_output=True)
    subprocess.run([lf, '--n', str(n), '--box', str(box), '--seed', str(seed), '--smooth', str(smooth), '--out', b], check=True, capture_output=True)
    ga, gb = np.fromfile(a, '<f4').astype(float).reshape(n, n, n), np.fromfile(b, '<f4').astype(float).reshape(n, n, n)
    kf = 2 * np.pi / box
    f = np.fft.fftfreq(n, 1 / n)
    m = np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2)
    sh = np.round(m).astype(int).ravel()
    pa = np.bincount(sh, np.abs(np.fft.fftn(ga)).ravel() ** 2); pb = np.bincount(sh, np.abs(np.fft.fftn(gb)).ravel() ** 2)
    r = pb[1:n // 2 + 1] / pa[1:n // 2 + 1]
    worst = float(np.abs(r - 1).max())
    bit = bool(np.array_equal(np.fromfile(a, '<u4'), np.fromfile(b, '<u4')))
    nd = int((np.fromfile(a, '<u4') != np.fromfile(b, '<u4')).sum())
    print(f'n={n} box={box} seed={seed} smooth={smooth}: max |P_rs/P_py - 1| = {worst:.2e} over {len(r)} shells; '
          f'f32 bitwise {bit} ({nd} of {n**3} values differ); max |diff| {np.abs(ga - gb).max():.2e}')
    ok &= worst < 1e-6
print('A5 PASS' if ok else 'A5 FAIL')
sys.exit(0 if ok else 1)
