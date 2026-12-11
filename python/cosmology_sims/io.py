"""Save and load runs: arrays in .npz, settings and provenance in a JSON file beside it."""
from __future__ import annotations

import datetime
import json
from pathlib import Path

import numpy as np

from . import _core


def save(path, arrays: dict, settings: dict) -> tuple[Path, Path]:
    """Write PATH.npz (arrays) and PATH.json (settings, cosmology-sims version, git hash of the build, time)."""
    p = Path(path)
    if p.suffix in (".npz", ".json", ".h5"):
        p = p.with_suffix("")
    p.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(p.with_suffix(".npz"), **{k: np.asarray(v) for k, v in arrays.items()})
    meta = {"settings": settings, "cosmology_sims_version": _core.__version__, "git_hash": _core.__git_hash__,
            "created": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")}
    p.with_suffix(".json").write_text(json.dumps(meta, indent=2, default=float))
    return p.with_suffix(".npz"), p.with_suffix(".json")


def load(path) -> tuple[dict, dict]:
    """(arrays, metadata) of a run written by `save`."""
    p = Path(path)
    if p.suffix in (".npz", ".json", ".h5"):
        p = p.with_suffix("")
    with np.load(p.with_suffix(".npz")) as z:
        arrays = {k: z[k] for k in z.files}
    return arrays, json.loads(p.with_suffix(".json").read_text())
