"""A2: cosmology_sims._core.Background against cosmo-bg from cosmology-sims main (the `cosmo_bg` module built from it).
Pass mark (fixed before the run): max relative difference < 1e-12 for E(z), D_M, D_H, D_L, D_V, w_eff and the CPL fit,
200 redshifts, 4 models.    python3 a2_background.py   (needs both modules importable)"""
import sys
import numpy as np
import cosmo_bg
from cosmology_sims import _core

zs = list(np.concatenate([np.geomspace(1e-3, 1100.0, 199), [0.0]]))
zw = [z for z in zs if 0 < z <= 10]
models = [dict(model="lcdm"), dict(model="cpl", w0=-0.75, wa=-0.8), dict(model="rvm", nu=0.0012),
          dict(model="flipped", nu=0.03, z1=1.2, z2=2.2)]
base = dict(h=0.677, ombh2=0.02223, omch2=0.1192, m_nu=0.06)
worst = 0.0
for kw in models:
    a, b = cosmo_bg.Cosmology(**base, **kw), _core.Background(**base, **kw)
    for name, args in [("e_of_z", (zs,)), ("d_m", (zs,)), ("d_h", (zs,)), ("d_l", (zs,)), ("d_v", (zs,)), ("w_eff", (zw,))]:
        x, y = np.array(getattr(a, name)(*args)), np.array(getattr(b, name)(*args))
        ok = np.isfinite(x) & (x != 0)
        r = float(np.max(np.abs(y[ok] / x[ok] - 1))) if ok.any() else 0.0
        same = bool(np.array_equal(x, y, equal_nan=True))
        worst = max(worst, r)
        print(f"{kw['model']:8s} {name:7s}: max rel diff {r:.1e}, bitwise {same}")
    fa, fb = a.fit_cpl(), b.fit_cpl()
    r = max(abs(p / q - 1) for p, q in zip(fb, fa) if q != 0)
    worst = max(worst, r)
    print(f"{kw['model']:8s} fit_cpl: {fa} vs {fb}: max rel diff {r:.1e}")
    for name in ("r_d_integral", "z_drag_eh98"):
        p, q = getattr(a, name)(), getattr(b, name)()
        worst = max(worst, abs(q / p - 1)); print(f"{kw['model']:8s} {name}: {p} vs {q}")
print(f"worst {worst:.2e}: {'A2 PASS' if worst < 1e-12 else 'A2 FAIL'}")
sys.exit(0 if worst < 1e-12 else 1)
