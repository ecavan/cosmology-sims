"""Minimal Gadget-2 format-1 reader (positions only), for snapshots written by cosmology-sims and FML."""
import glob
import struct

import numpy as np


def _block(f):
    (n,) = struct.unpack("<i", f.read(4))
    data = f.read(n)
    (m,) = struct.unpack("<i", f.read(4))
    assert n == m, "bad Fortran record"
    return data


def read_positions(path):
    """Positions in Mpc/h (Gadget stores kpc/h by convention; the header box size tells the unit) and the header."""
    files = sorted(glob.glob(path + ".*")) or [path]
    files = [p for p in files if p.split(".")[-1].isdigit()] or files
    pos = []
    for p in files:
        with open(p, "rb") as f:
            h = _block(f)
            npart = struct.unpack("<6i", h[:24])
            time, z = struct.unpack("<2d", h[72:88])
            box = struct.unpack("<d", h[128:136])[0]
            x = np.frombuffer(_block(f), dtype="<f4").reshape(-1, 3)
            pos.append(x.astype(np.float64))
    x = np.concatenate(pos)
    unit = 1000.0 if box > 5000 else 1.0   # kpc/h -> Mpc/h for the boxes used here (<= 1000 Mpc/h)
    return x / unit, {"a": time, "z": z, "box": box / unit, "npart": npart}
