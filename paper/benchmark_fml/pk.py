"""One power-spectrum estimator applied to both codes' particles: CIC on an N^3 grid, window deconvolved, no shot-noise
subtraction, bins of width k_f; ratios at a target k are log-interpolated between bin centres."""
import numpy as np


def power(x, box, ng):
    x = np.mod(x, box) / box * ng
    i = np.floor(x).astype(np.int64)
    d = x - i
    rho = np.zeros((ng, ng, ng))
    for dx in (0, 1):
        wx = d[:, 0] if dx else 1 - d[:, 0]
        for dy in (0, 1):
            wy = d[:, 1] if dy else 1 - d[:, 1]
            for dz in (0, 1):
                wz = d[:, 2] if dz else 1 - d[:, 2]
                np.add.at(rho, ((i[:, 0] + dx) % ng, (i[:, 1] + dy) % ng, (i[:, 2] + dz) % ng), wx * wy * wz)
    delta = rho / rho.mean() - 1
    dk = np.fft.rfftn(delta)
    kf = 2 * np.pi / box
    k1 = np.fft.fftfreq(ng, 1 / ng)
    kz = np.fft.rfftfreq(ng, 1 / ng)
    KX, KY, KZ = np.meshgrid(k1, k1, kz, indexing="ij")
    W = (np.sinc(KX / ng) * np.sinc(KY / ng) * np.sinc(KZ / ng)) ** 2
    P = np.abs(dk / W) ** 2 * box**3 / ng**6
    kk = np.sqrt(KX**2 + KY**2 + KZ**2)
    wgt = np.where(KZ == 0, 1, 2) * np.where((KZ == ng // 2) & (ng % 2 == 0), 0.5, 1)
    b = np.rint(kk).astype(np.int64)
    nb = ng // 2
    m = (b >= 1) & (b <= nb)
    cnt = np.bincount(b[m], weights=wgt[m], minlength=nb + 1)
    ps = np.bincount(b[m], weights=(wgt * P)[m], minlength=nb + 1)
    ks = np.bincount(b[m], weights=(wgt * kk)[m], minlength=nb + 1)
    ok = cnt > 0
    return ks[ok] / cnt[ok] * kf, ps[ok] / cnt[ok], cnt[ok]


def at(k, P, kt):
    return float(np.exp(np.interp(np.log(kt), np.log(k), np.log(P))))
