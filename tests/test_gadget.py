"""B3: Gadget-2 snapshot export (format 1). Write a snapshot, read it back with (a) a reader written here from the
GADGET-2 user's guide (Sec. 6.1, Table 4; no code shared with the writer) and (b) pynbody when installed.
Pass mark (fixed before the run): positions, velocities, IDs and every header field equal to the values intended,
bitwise."""
import math
import struct

import numpy as np
import pytest

import cosmology_sims as cs
from cosmology_sims.constants import C_KMS


def read_gadget2_format1(path):
    """Minimal reader from the guide: blocks bracketed by 4-byte lengths; header per Table 4."""
    with open(path, "rb") as f:
        def block():
            (n,) = struct.unpack("<I", f.read(4))
            data = f.read(n)
            (m,) = struct.unpack("<I", f.read(4))
            assert n == m, "block length fields differ"
            return data
        hb = block()
        assert len(hb) == 256
        fields = struct.unpack("<6I6dddii6Iiiddddii6Ii", hb[:196])
        h = dict(npart=fields[0:6], massarr=fields[6:12], time=fields[12], redshift=fields[13], flag_sfr=fields[14],
                 flag_feedback=fields[15], nall=fields[16:22], flag_cooling=fields[22], num_files=fields[23],
                 box_size=fields[24], omega0=fields[25], omega_lambda=fields[26], hubble_param=fields[27],
                 flag_age=fields[28], flag_metals=fields[29], nall_hw=fields[30:36], flag_entr_ics=fields[36])
        assert hb[196:] == bytes(60)
        n = sum(h["npart"])
        pos = np.frombuffer(block(), "<f4").reshape(n, 3)
        vel = np.frombuffer(block(), "<f4").reshape(n, 3)
        ids = np.frombuffer(block(), "<u4")
        assert f.read() == b"", "trailing data (no mass block expected)"
    return h, pos, vel, ids


@pytest.fixture(scope="module")
def snap(tmp_path_factory):
    cosmo = cs.Cosmology()
    sim = cs.Gravity(cosmo, n=32, box=100, seed=3, steps=40).run_to(z=0.5)
    path = tmp_path_factory.mktemp("g") / "snap_000"
    sim.save_gadget(path)
    return sim, path


def expected(sim):
    a = sim.a
    x = sim.positions().astype(np.float64)
    p = sim.pm.momenta().astype(np.float64)
    return (x * 1000.0).astype(np.float32), (p * (C_KMS / (a * math.sqrt(a)))).astype(np.float32)


def test_roundtrip_spec_reader(snap):
    sim, path = snap
    h, pos, vel, ids = read_gadget2_format1(path)
    n = sim.n**3
    pe, ve = expected(sim)
    assert np.array_equal(pos.view(np.uint32), pe.view(np.uint32))
    assert np.array_equal(vel.view(np.uint32), ve.view(np.uint32))
    assert np.array_equal(ids, np.arange(1, n + 1, dtype=np.uint32))
    want = dict(npart=(0, n, 0, 0, 0, 0), massarr=(0.0, sim.particle_mass() / 1e10, 0.0, 0.0, 0.0, 0.0), time=sim.a,
                redshift=1 / sim.a - 1, flag_sfr=0, flag_feedback=0, nall=(0, n, 0, 0, 0, 0), flag_cooling=0,
                num_files=1, box_size=100.0 * 1000.0, omega0=0.315, omega_lambda=1 - 0.315, hubble_param=0.674,
                flag_age=0, flag_metals=0, nall_hw=(0,) * 6, flag_entr_ics=0)
    for k, v in want.items():
        got = h[k]
        if isinstance(v, tuple):
            assert all(struct.pack("<d" if isinstance(x, float) else "<i", x) == struct.pack("<d" if isinstance(x, float) else "<i", y)
                       for x, y in zip(got, v)), (k, got, v)
        else:
            assert struct.pack("<d" if isinstance(v, float) else "<i", got) == struct.pack("<d" if isinstance(v, float) else "<i", v), (k, got, v)


def test_roundtrip_pynbody(snap):
    pynbody = pytest.importorskip("pynbody")
    sim, path = snap
    s = pynbody.load(str(path))
    pe, ve = expected(sim)
    order = np.argsort(np.asarray(s["iord"]))
    assert np.array_equal(np.asarray(s["iord"])[order], np.arange(1, sim.n**3 + 1))
    assert np.array_equal(np.asarray(s["pos"], dtype=np.float32)[order].view(np.uint32), pe.view(np.uint32))
    assert np.array_equal(np.asarray(s["vel"], dtype=np.float32)[order].view(np.uint32), ve.view(np.uint32))
    # header as pynbody parsed it (raw values; pynbody's own unit configuration is not part of the file)
    h = s.header
    assert h.time == sim.a and h.redshift == 1 / sim.a - 1 and h.BoxSize == 1e5 and h.Omega0 == 0.315
    assert h.OmegaLambda == 1 - 0.315 and h.HubbleParam == 0.674 and h.num_files == 1
    assert list(h.npart) == [0, sim.n**3, 0, 0, 0, 0] and list(h.npartTotal) == [0, sim.n**3, 0, 0, 0, 0]
    assert h.mass[1] == sim.particle_mass() / 1e10 and list(h.NallHW) == [0] * 6
