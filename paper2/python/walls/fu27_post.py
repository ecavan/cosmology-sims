"""FU27 (PREDICTIONS_27.md) post-processing of one run: keep the int8 sign of chi and the packed settled mask.
    fu27_post.py EPS.f32 CHI.i8 OUT_SIGN.i8 OUT_SETTLED.bits      (n = 256)
sign = np.sign(saved int8 chi) (0 where the saved chi is 0); settled = chance_baseline.parts (FU25 definition);
the mask is np.packbits of the C-order 256^3 booleans, and the round trip is checked before exit 0.
    fu27_post.py --selftest
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chance_baseline as cb  # noqa: E402

N = 256


def post(eps_f, chi_f, out_sign, out_bits, n=N):
    eps = np.fromfile(eps_f, '<f4').reshape(n, n, n).astype(np.float64)
    c8 = np.fromfile(chi_f, np.int8).reshape(n, n, n)
    _, settled = cb.parts(eps, c8.astype(np.float64) / 100)
    sign = np.sign(c8).astype(np.int8)
    bits = np.packbits(settled.ravel())
    sign.tofile(out_sign); bits.tofile(out_bits)
    back = np.unpackbits(np.fromfile(out_bits, np.uint8))[:n ** 3].astype(bool).reshape(n, n, n)
    s2 = np.fromfile(out_sign, np.int8).reshape(n, n, n)
    assert np.array_equal(back, settled) and np.array_equal(s2, sign), 'round trip failed'
    assert os.path.getsize(out_sign) == n ** 3 and os.path.getsize(out_bits) == n ** 3 // 8
    assert not (settled & (sign == 0)).any(), 'a settled site with sign 0'
    return int(settled.sum()), float((sign[settled] > 0).mean()) if settled.any() else float('nan')


if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']:
        import tempfile
        d = tempfile.mkdtemp(); n = 16; rng = np.random.default_rng(0)
        eps = (rng.standard_normal((n, n, n)) - 0.5).astype('<f4'); chi = (rng.integers(-60, 61, (n, n, n))).astype(np.int8)
        eps.tofile(f'{d}/e.f32'); chi.tofile(f'{d}/c.i8')
        ns, fp = post(f'{d}/e.f32', f'{d}/c.i8', f'{d}/s.i8', f'{d}/m.bits', n=n)
        assert os.path.getsize(f'{d}/m.bits') == n ** 3 // 8
        print('fu27_post selftest PASS', ns, fp); sys.exit(0)
    ns, fp = post(*sys.argv[1:5])
    print(f'settled {ns} frac_pos {fp:.6f}')
