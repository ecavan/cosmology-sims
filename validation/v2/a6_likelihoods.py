"""A6: joint chi^2 (DESI DR2 BAO + Pantheon+ + compressed CMB, and each part) at paper one's best fits, cosmology-sims v2
against the v1.0.1 code (python/p1 with the cosmo_bg module).
Pass mark (fixed before the run): |chi^2_v2 - chi^2_v1.0.1| < 1e-8 for every part and model.
    COSMOLOGY_SIMS_DATA=DATA python3 a6_likelihoods.py V101_PYTHON_DIR DATA FITS_JSON
(V101_PYTHON_DIR: `git archive v1.0.1 python`; its p1 reads DATA_DIR = <dir>/../data, so DATA is linked there.)"""
import json, os, sys

v101, data, fits = sys.argv[1:4]
sys.path.insert(0, v101)
import p1.data, p1.inference as old  # noqa: E402
p1.data.DATA_DIR = __import__("pathlib").Path(data)
from cosmology_sims import likelihoods as new  # noqa: E402

f = json.load(open(fits))
do, dn = old.load_data("pantheon+"), new.load_data("pantheon+")
worst = 0.0
for model in ("lcdm", "cpl", "rvm", "flipped"):
    x = f[model]["x"]
    po, pn = old.chi2_parts(do, old.theory(model, x)), new.chi2_parts(dn, new.theory(model, x))
    for k in po:
        worst = max(worst, abs(pn[k] - po[k]))
    tot_o, tot_n = sum(po.values()), sum(pn.values())
    print(f"{model:8s} chi2 v1.0.1 {tot_o:.10f}  v2 {tot_n:.10f}  diff {tot_n - tot_o:.1e}  "
          f"(file: {f[model]['chi2']:.10f}); parts bitwise {all(po[k] == pn[k] for k in po)}")
print(f"worst |diff| {worst:.1e}: {'A6 PASS' if worst < 1e-8 else 'A6 FAIL'}")
sys.exit(0 if worst < 1e-8 else 1)
