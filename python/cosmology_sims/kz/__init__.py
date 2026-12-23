"""Paper 2: symmetron domains predicted from the density field (flood fill), and their skill score.

Separate from the core: `import cosmology_sims` does not import this module, and nothing here uses the core.
`cs.Symmetron` is a different, simpler implementation of the same field equation. See docs/symmetron_domains.md.

The chain: make_density -> run_symm (kz-symm --density pm --save --dumpdens) -> flood -> load_fields -> score;
mode_partition is the comparator (part B). The code under _vendor/ is the paper's, byte for byte (paper2/python);
this file only runs or loads it. Needs numpy and scipy.
"""
import contextlib, csv, importlib.util, math, os, shutil, subprocess, sys, zlib

import numpy as np

__all__ = ["find_binary", "run_symm", "run_pm", "make_density", "flood", "load_fields", "score", "mode_partition",
           "offsets", "measured_domains", "b1", "b2", "ari", "ari_skill"]

_HERE = os.path.dirname(os.path.abspath(__file__))
# vendored files in dependency order: (bare name they import each other by, folder under _vendor/)
_FILES = (("common", "flood"), ("flood_symm", "flood"), ("cond_scan", "walls"), ("linstab", "walls"),
          ("chance_baseline", "walls"), ("run11", "walls"), ("run12", "walls"), ("score24", "walls"))
_DIRS = dict(_FILES, make_density="walls")  # make_density is only run as a script
_V = {}


def _vendor_path(name):
    return os.path.join(_HERE, "_vendor", _DIRS[name], name + ".py")


@contextlib.contextmanager
def _bare():
    """While inside: the vendored files' bare imports (`import flood_symm`, `from common import ...`, also inside
    functions) find the copies loaded here. On exit sys.path and those sys.modules names are as they were."""
    # ponytail: process-global swap, not thread-safe; give each thread its own process if that matters
    path, before = sys.path[:], {k: sys.modules.get(k) for k, _ in _FILES}
    sys.modules.update(_V)
    try:
        yield
    finally:
        sys.path[:] = path
        for k, m in before.items():
            if m is None:
                sys.modules.pop(k, None)
            else:
                sys.modules[k] = m


def _load():
    if len(_V) < len(_FILES):
        with _bare():
            for name, _ in _FILES:
                if name not in _V:
                    spec = importlib.util.spec_from_file_location(f"{__name__}._vendor.{name}", _vendor_path(name))
                    m = importlib.util.module_from_spec(spec)
                    sys.modules[spec.name] = sys.modules[name] = m
                    spec.loader.exec_module(m)
                    _V[name] = m
    return _V


def find_binary(name):
    """Path of `kz-symm` or `kz-pm`: $COSMOLOGY_SIMS_KZ_SYMM / $COSMOLOGY_SIMS_KZ_PM, then PATH, then
    <repo>/target/release (a source checkout after `cargo build --release -p kz3d`)."""
    env = "COSMOLOGY_SIMS_KZ_" + name.split("-")[-1].upper()
    if os.environ.get(env):
        p = os.environ[env]
        if not (os.path.isfile(p) and os.access(p, os.X_OK)):
            raise FileNotFoundError(f"${env} = {p} is not an executable file")
        return os.path.abspath(p)
    repo = os.path.normpath(os.path.join(_HERE, "..", "..", "..", "target", "release", name))
    for p in (shutil.which(name), repo):
        if p and os.path.isfile(p) and os.access(p, os.X_OK):
            return os.path.abspath(p)
    raise FileNotFoundError(f"{name} not found: not in ${env}, not on PATH, not at {repo}. Build it with "
                            f"`cargo build --release -p kz3d` in a cosmology-sims checkout, then set ${env} to it.")


def _run(name, csv_path, flags):
    args = [find_binary(name)]
    for k, v in flags.items():
        if v is None or v is False:
            continue
        args.append("--" + k)
        if v is not True:
            args.append(str(v))
    if csv_path is None:
        return subprocess.run(args, check=True)
    with open(csv_path, "w") as f:
        return subprocess.run(args, check=True, stdout=f)


def run_symm(csv=None, **flags):
    """Run kz-symm with `--key value` for each keyword (True: bare flag; None/False: left out). The per-epoch CSV
    (stdout) goes to the file `csv`. E.g. run_symm('out.csv', n=64, box=96, lc=2, density='pm', glin='g.f32', ...)."""
    return _run("kz-symm", csv, flags)


def run_pm(csv=None, **flags):
    """Run kz-pm like run_symm."""
    return _run("kz-pm", csv, flags)


def _script(name, *args):
    subprocess.run([sys.executable, _vendor_path(name), *[str(a) for a in args]], check=True)


def make_density(out, *, n, box, seed, smooth=0.0):
    """Linear density field (little-endian f32, n^3) for kz-symm --glin; returns `out`."""
    _script("make_density", "--n", n, "--box", box, "--seed", seed, "--smooth", smooth, "--out", out)
    return out


def flood(dumps, fields, cache, *, n, box, lc, outs, tag, zstar=-0.3, cap=30.0, mode="A", out=None, workers=1):
    """The flood-fill predictor from the density grids kz-symm --dumpdens wrote (`dumps`). `outs`: redshifts;
    `fields`, `tag`: the run's --save folder and file tag (n{n}_box{box}_lc{lc}_zs{zstar}_l{seed}_noise0), for the
    comparison row appended to `out` (CSV) if given. Returns {z: predicted domain labels (int32, 0 = none)}."""
    zs = ",".join(str(z) for z in outs)
    args = ["--density-dumps", dumps, "--n", n, "--box", box, "--lc", lc, "--zstar", zstar, "--cap", cap,
            "--mode", mode, f"--outs={zs}", "--fields", fields, "--tag", tag, "--workers", workers, "--cache", cache]
    _script("flood_symm", *args, *(["--out", out] if out else []))
    return {float(z): np.load(f"{cache}/dom_{tag}_{mode}_z{float(z)}.npy") for z in outs}


def load_fields(fields, tag, z, n):
    """(eps, chi) of one saved kz-symm output (--save folder `fields`, file tag `tag`, redshift z), float64."""
    fz = "0" if float(z) == 0 else f"{float(z):g}"
    eps = np.fromfile(f"{fields}/eps_{tag}_z{fz}.f32", "<f4").reshape(n, n, n).astype(np.float64)
    chi = np.fromfile(f"{fields}/chi_{tag}_z{fz}.i8", np.int8).reshape(n, n, n).astype(np.float64) / 100
    return eps, chi


def score(eps, chi, dom, *, lc, box, label, seed, z, nshift=200):
    """Purity of the label map `dom` against the field, chance purity from `nshift` periodic shifts (each component
    at least 8 L_C), skill = (purity - chance) / (1 - chance). As chance_baseline.py: the shifts are seeded by
    crc32 of "label,seed,z", with z written as in the chance CSVs (e.g. '-0.013'), so a rerun gives the same numbers."""
    cb = _load()["chance_baseline"]
    with _bare():
        n = dom.shape[0]
        m, settled = cb.parts(eps, chi)
        p = cb.purity(m["dm"], settled, m["sgn"], dom)
        mc = math.ceil(8 * float(lc) / (float(box) / n) - 1e-9)
        offs = cb.offsets(n, mc, nshift, zlib.crc32(f"{label},{seed},{z}".encode()))
        pc, sd = cb.chance(m["dm"], settled, m["sgn"], dom, offs)
        sk, zz = cb.stats(p, pc, sd)
        f = float(m["sgn"][m["cm"]].mean()) if m["cm"].any() else float("nan")
    return dict(setting=label, lseed=seed, z=z, lc=lc, box=box, purity=p, purity_chance=pc, sd_chance=sd, skill=sk,
                z_score=zz, broken_frac=m["broken_frac"], dominant_sign_share=max(f, 1 - f),
                condensed_frac=float(m["cm"].mean()), nshift=nshift, min_shift_cells=mc)


def mode_partition(setting, seed, out, *, runs, z, chance_csv, save_mode=None):
    """Part B (run12.part_b): the local negative-mode partition against the flood fill, same-site and full coverage.
    `setting`: one of the paper's 256^3 settings (S, C, A, L, P2a, P2b); `runs`: folder with fields/, dumps/ and
    cache/ for this landscape; `z`: scored redshift as a string (e.g. '-0.117'); `chance_csv`: the chance CSV that
    scored it (gives the shift seeds). Writes out/b_{setting}_l{seed}.csv and returns that row (strings).
    `save_mode`: a folder; part B then also saves its full-coverage mode map (KZ_SAVE_MODE, output only) to
    save_mode/mode_{setting}_l{seed}_z{z}.npy."""
    v = _load(); r11, r12 = v["run11"], v["run12"]
    if setting not in r11.SET:
        raise ValueError(f"setting {setting!r} is not one of {sorted(r11.SET)}")
    saved = (r12.BEP.get(setting), r12.RES, r11.SET[setting])
    env = os.environ.get("KZ_SAVE_MODE")
    os.makedirs(out, exist_ok=True)
    try:
        r12.BEP[setting] = (os.fspath(runs), str(z), os.path.basename(chance_csv))
        r12.RES = os.path.dirname(os.path.abspath(chance_csv))
        os.environ.pop("KZ_SAVE_MODE", None)
        if save_mode is not None:
            os.environ["KZ_SAVE_MODE"] = os.fspath(save_mode)
        with _bare():
            r12.part_b(setting, int(seed), os.fspath(out))
    finally:
        if env is None:
            os.environ.pop("KZ_SAVE_MODE", None)
        else:
            os.environ["KZ_SAVE_MODE"] = env
        if saved[0] is None:
            r12.BEP.pop(setting, None)
        else:
            r12.BEP[setting] = saved[0]
        r12.RES, r11.SET[setting] = saved[1], saved[2]
    with open(f"{out}/b_{setting}_l{seed}.csv", newline="") as f:
        return next(csv.DictReader(f))


def offsets(n, *, lc, box, label, seed, z, nshift=200):
    """The `nshift` periodic shifts `score` and part B use (chance_baseline.offsets, seeded by crc32 "label,seed,z",
    each component at least 8 L_C)."""
    cb = _load()["chance_baseline"]
    mc = math.ceil(8 * float(lc) / (float(box) / n) - 1e-9)
    with _bare():
        return cb.offsets(n, mc, nshift, zlib.crc32(f"{label},{seed},{z}".encode()))


def _s24(name, *args):
    f = getattr(_load()["score24"], name)
    with _bare():
        return f(*args)


def measured_domains(settled, sgn, minsize=8):
    """Measured domains (score24): face-connected, periodic, same-sign regions of settled sites, >= minsize sites;
    int32 labels, 0 = none. `settled`, `sgn` as chance_baseline.parts gives them."""
    return _s24("measured_domains", settled, sgn, minsize)


def b1(eps):
    """Baseline B1 (score24): connected components (face, periodic) of {eps < -0.1}; int32 labels, 0 = none."""
    return _s24("b1", eps)


def b2(eps):
    """Baseline B2 (score24): steepest-descent basins of eps (6 neighbours, periodic, ties to the lower flat index),
    one per local minimum, kept on eps < 0; int32 labels, 0 = none."""
    return _s24("b2", eps)


def ari(x, y):
    """Adjusted Rand index of two integer labelings of the same sites (score24; Hubert & Arabie 1985)."""
    return _s24("ari", x, y)


def ari_skill(pred, meas, site, offs):
    """(ARI, chance ARI, ARI skill, sites) of the label map `pred` against `meas` on the boolean mask `site`; chance
    is the mean ARI over np.roll(pred, o) for o in `offs` (e.g. from `offsets`). score24.ari_skill."""
    return _s24("ari_skill", pred, meas, site, offs)
