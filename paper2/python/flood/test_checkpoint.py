"""test_checkpoint.py: a real box-128 flood (version A) run uninterrupted, then stopped and resumed from a mid-run
checkpoint, must give identical domain arrays; both must equal a reference prediction from an earlier code version.
    python3 test_checkpoint.py LANDSCAPE N BOX LC ZSTAR REF_DIR TAG CKPT_DIR
REF_DIR (or 'none' for the resume check only) holds dom_{TAG}_A_z{z}.npy (flood_symm --cache output) for z = 0 and -0.2. Exits 1 on any difference."""
import glob, os, sys, time
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import flood_symm as fs  # noqa: E402

land, n, box, lc, zstar, ref, tag, cdir = sys.argv[1:9]
n, box, lc, zstar = int(n), float(box), float(lc), float(zstar)
dx = box / n; bg = fs.Background(); a_star = 1 / (1 + zstar); mu2 = 1 / (2 * lc * lc)
g = np.fromfile(land, dtype='<f4').reshape(n, n, n).astype(np.float64); gv = float(((g - g.mean()) ** 2).mean())
aout = [1.0, 1.25]
steps = sorted(set(fs.a_grid(g, gv, a_star, bg, max(aout), 0.005)) | set(aout))
eps_of = lambda a: (dx * dx * a * a * mu2) * fs.symm_eps(g, gv, a, a_star, bg)
os.makedirs(cdir, exist_ok=True)
t = time.time()
W = int(os.environ.get('WORKERS', '1'))
full = fs.flood_steps(eps_of, steps, aout, mode='A', key_field=g, ckpt=f'{cdir}/ck', ckpt_every=0, workers=W)
print(f'uninterrupted: {time.time() - t:.0f}s, {len(steps)} steps', flush=True)
cks = sorted(glob.glob(f'{cdir}/ck_step*.npz'))
mid = cks[len(cks) // 2]
t = time.time()
resumed = fs.flood_steps(eps_of, steps, aout, mode='A', key_field=g, resume=mid, workers=W)
print(f'resumed from {os.path.basename(mid)}: {time.time() - t:.0f}s', flush=True)
ok = True
for a, z in zip(aout, ('0.0', '-0.2')):
    r = np.load(f'{ref}/dom_{tag}_A_z{z}.npy') if ref != 'none' else full[a]  # 'none': resume check only
    same_resume = np.array_equal(full[a], resumed[a]); same_ref = np.array_equal(full[a], r)
    print(f'a = {a}: resumed == uninterrupted: {same_resume}; == reference: {same_ref} '
          f'({int(full[a].max())} vs {int(r.max())} domains)', flush=True)
    ok &= same_resume and same_ref
print('CHECKPOINT TEST PASS' if ok else 'CHECKPOINT TEST FAIL')
sys.exit(0 if ok else 1)
