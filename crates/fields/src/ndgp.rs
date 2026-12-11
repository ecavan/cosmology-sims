//! Normal-branch DGP (nDGP) with Vainshtein screening, quasi-static, on a periodic mesh.
//!
//! Brane-bending mode (Koyama & Silva 2007; as written in Winther et al. 2015, MNRAS, doi:10.1093/mnras/stv2253, eqs. 15-17):
//!   lap(phi) + rc^2 / (3 beta a^2) [(lap phi)^2 - (d_i d_j phi)^2] = 8 pi G a^2 delta_rho / (3 beta),  Phi = Phi_N + phi / 2,
//!   beta(a) = 1 + 2 H rc (1 + Hdot / (3 H^2)) = 1 + 2 (H / H0)(rc H0)(1 - Om(a) / 2)   (flat LCDM background).
//! In the PM's variable psi = a phi / 2 (comoving Mpc/h, c = 1, 8 pi G a^2 rho_bar = 3 H0^2 Om / a):
//!   lap psi + alpha [(lap psi)^2 - (psi_ij)^2] = s,   alpha = 2 rc^2 / (3 beta a^3),   s = H0^2 Om delta / (2 beta),
//!   lap(phi~) = (3/2) Om H0^2 delta + lap psi        (linear limit: G_eff / G = 1 + 1 / (3 beta)).
//! Solver: Newton steps; each linear solve J v = -R by BiCGSTAB right-preconditioned with the exact inverse of the
//! discrete Laplacian (FFT); backtracking on the residual norm. Second derivatives: 3-point (ii) and 4-point (ij).

use gravity::fft::{fft3, C};
use gravity::idx;
use gravity::pm::SourceHook;
use std::f64::consts::PI;
use std::sync::{Arc, Mutex};

pub struct Galileon {
    pub n: usize,
    pub dx: f64,
    pub threads: usize,
    pub psi: Vec<f64>,
}

#[derive(Clone, Copy)]
struct Nb {
    xm: usize,
    xp: usize,
    ym: usize,
    yp: usize,
    zm: usize,
    zp: usize,
}

impl Galileon {
    pub fn new(n: usize, dx: f64, threads: usize) -> Self {
        Galileon { n, dx, threads: threads.max(1), psi: vec![0.0; n * n * n] }
    }

    #[inline]
    fn nb(n: usize, x: usize, y: usize, z: usize) -> Nb {
        Nb {
            xm: if x == 0 { n - 1 } else { x - 1 },
            xp: if x == n - 1 { 0 } else { x + 1 },
            ym: if y == 0 { n - 1 } else { y - 1 },
            yp: if y == n - 1 { 0 } else { y + 1 },
            zm: if z == 0 { n - 1 } else { z - 1 },
            zp: if z == n - 1 { 0 } else { z + 1 },
        }
    }

    /// (xx, yy, zz, xy, xz, yz) second derivatives of v at (x, y, z)
    #[inline]
    fn d2(v: &[f64], n: usize, h2: f64, x: usize, y: usize, z: usize) -> [f64; 6] {
        let b = Self::nb(n, x, y, z);
        let c = v[idx(n, x, y, z)];
        let g = |a: usize, bb: usize, cc: usize| v[idx(n, a, bb, cc)];
        [
            (g(b.xp, y, z) + g(b.xm, y, z) - 2.0 * c) / h2,
            (g(x, b.yp, z) + g(x, b.ym, z) - 2.0 * c) / h2,
            (g(x, y, b.zp) + g(x, y, b.zm) - 2.0 * c) / h2,
            (g(b.xp, b.yp, z) - g(b.xp, b.ym, z) - g(b.xm, b.yp, z) + g(b.xm, b.ym, z)) / (4.0 * h2),
            (g(b.xp, y, b.zp) - g(b.xp, y, b.zm) - g(b.xm, y, b.zp) + g(b.xm, y, b.zm)) / (4.0 * h2),
            (g(x, b.yp, b.zp) - g(x, b.yp, b.zm) - g(x, b.ym, b.zp) + g(x, b.ym, b.zm)) / (4.0 * h2),
        ]
    }

    fn par<F: Fn(usize, usize, usize) -> f64 + Sync>(&self, out: &mut [f64], f: F) {
        let n = self.n;
        let plane = n * n;
        let per = n.div_ceil(self.threads) * plane;
        let f = &f;
        std::thread::scope(|s| {
            for (c, chunk) in out.chunks_mut(per).enumerate() {
                s.spawn(move || {
                    for (o, v) in chunk.iter_mut().enumerate() {
                        let i = c * per + o;
                        *v = f(i % n, (i / n) % n, i / plane);
                    }
                });
            }
        });
    }

    /// R(psi) = lap psi + alpha [(lap psi)^2 - psi_ij psi_ij] - s
    pub fn residual(&self, alpha: f64, s: &[f64], out: &mut [f64]) {
        let (n, h2) = (self.n, self.dx * self.dx);
        let psi = &self.psi;
        self.par(out, |x, y, z| {
            let d = Self::d2(psi, n, h2, x, y, z);
            let lap = d[0] + d[1] + d[2];
            let nl = 2.0 * (d[0] * d[1] + d[0] * d[2] + d[1] * d[2] - d[3] * d[3] - d[4] * d[4] - d[5] * d[5]);
            lap + alpha * nl - s[idx(n, x, y, z)]
        });
    }

    /// Jacobian of the residual at psi applied to v.
    fn jac(&self, alpha: f64, v: &[f64], out: &mut [f64]) {
        let (n, h2) = (self.n, self.dx * self.dx);
        let psi = &self.psi;
        self.par(out, |x, y, z| {
            let p = Self::d2(psi, n, h2, x, y, z);
            let q = Self::d2(v, n, h2, x, y, z);
            let lap = q[0] + q[1] + q[2];
            let nl = 2.0
                * (p[0] * q[1] + q[0] * p[1] + p[0] * q[2] + q[0] * p[2] + p[1] * q[2] + q[1] * p[2]
                    - 2.0 * (p[3] * q[3] + p[4] * q[4] + p[5] * q[5]));
            lap + alpha * nl
        });
    }

    /// Exact inverse of the 7-point Laplacian on the periodic grid (zero mode set to zero).
    fn inv_lap(&self, r: &[f64]) -> Vec<f64> {
        let n = self.n;
        let h2 = self.dx * self.dx;
        let mut c: Vec<C> = r.iter().map(|&v| C::new(v, 0.0)).collect();
        fft3(&mut c, n, false, self.threads);
        let eig = |i: usize| 2.0 * ((2.0 * PI * i as f64 / n as f64).cos() - 1.0) / h2;
        for (f, v) in c.iter_mut().enumerate() {
            let l = eig(f % n) + eig((f / n) % n) + eig(f / (n * n));
            *v = if l != 0.0 { v.scale(1.0 / l) } else { C::default() };
        }
        fft3(&mut c, n, true, self.threads);
        c.iter().map(|v| v.re).collect()
    }

    /// Newton with preconditioned BiCGSTAB. Returns (Newton steps, Krylov iterations, final max |R|).
    pub fn solve(&mut self, alpha: f64, s: &[f64], tol: f64, max_newton: usize) -> (usize, usize, f64) {
        let len = self.psi.len();
        let dot = |a: &[f64], b: &[f64]| a.iter().zip(b).map(|(p, q)| p * q).sum::<f64>();
        let demean = |v: &mut [f64]| {
            let m = v.iter().sum::<f64>() / v.len() as f64;
            v.iter_mut().for_each(|x| *x -= m);
        };
        let mut r = vec![0.0; len];
        let mut kry = 0;
        for it in 0..max_newton {
            self.residual(alpha, s, &mut r);
            demean(&mut r);
            let rmax = r.iter().fold(0.0f64, |m, v| m.max(v.abs()));
            if rmax < tol {
                return (it, kry, rmax);
            }
            // BiCGSTAB on J w = -r with right preconditioner M^-1 = lap^-1 (solve J M^-1 y = -r, w = M^-1 y)
            let b: Vec<f64> = r.iter().map(|v| -v).collect();
            let mut y = vec![0.0; len];
            let mut res = b.clone();
            let rhat = res.clone();
            let (mut rho, mut al, mut om) = (1.0, 1.0, 1.0);
            let (mut v, mut p) = (vec![0.0; len], vec![0.0; len]);
            let bn = dot(&b, &b).sqrt();
            let mut tmp = vec![0.0; len];
            for _ in 0..200 {
                let rho_new = dot(&rhat, &res);
                let beta = (rho_new / rho) * (al / om);
                rho = rho_new;
                for i in 0..len {
                    p[i] = res[i] + beta * (p[i] - om * v[i]);
                }
                let mp = self.inv_lap(&p);
                self.jac(alpha, &mp, &mut v);
                demean(&mut v);
                al = rho / dot(&rhat, &v);
                let sv: Vec<f64> = (0..len).map(|i| res[i] - al * v[i]).collect();
                kry += 1;
                if dot(&sv, &sv).sqrt() < 1e-8 * bn {
                    for i in 0..len {
                        y[i] += al * p[i];
                    }
                    break;
                }
                let ms = self.inv_lap(&sv);
                self.jac(alpha, &ms, &mut tmp);
                demean(&mut tmp);
                om = dot(&tmp, &sv) / dot(&tmp, &tmp);
                for i in 0..len {
                    y[i] += al * p[i] + om * sv[i];
                    res[i] = sv[i] - om * tmp[i];
                }
                if dot(&res, &res).sqrt() < 1e-8 * bn {
                    break;
                }
            }
            let w = self.inv_lap(&y);
            // backtracking on the residual 2-norm
            let r0 = dot(&r, &r);
            let old = self.psi.clone();
            let mut t = 1.0;
            loop {
                for i in 0..len {
                    self.psi[i] = old[i] + t * w[i];
                }
                self.residual(alpha, s, &mut tmp);
                demean(&mut tmp);
                if dot(&tmp, &tmp) < r0 || t < 1e-3 {
                    break;
                }
                t *= 0.5;
            }
        }
        self.residual(alpha, s, &mut r);
        demean(&mut r);
        (max_newton, kry, r.iter().fold(0.0f64, |m, v| m.max(v.abs())))
    }

    /// lap(psi) with the same stencil.
    pub fn laplacian(&self) -> Vec<f64> {
        let (n, h2) = (self.n, self.dx * self.dx);
        let mut out = vec![0.0; self.psi.len()];
        let psi = &self.psi;
        self.par(&mut out, |x, y, z| {
            let d = Self::d2(psi, n, h2, x, y, z);
            d[0] + d[1] + d[2]
        });
        out
    }
}

/// beta(a) of normal-branch DGP on a flat LCDM background.
pub fn beta(a: f64, om: f64, rc_h0: f64) -> f64 {
    let e2 = om / (a * a * a) + 1.0 - om;
    let om_a = om / (a * a * a) / e2;
    1.0 + 2.0 * e2.sqrt() * rc_h0 * (1.0 - 0.5 * om_a)
}

pub type NdgpStats = Arc<Mutex<Vec<(f64, usize, usize, f64)>>>;

/// PM source hook for nDGP: S = delta + lap psi / ((3/2) Om H0^2).
/// Also returns the hook's state (the brane-bending field, its warm start; see fields::fofr::HookState).
pub fn ndgp_hook(rc_h0: f64, om: f64, h0: f64, nm: usize, boxl: f64, threads: usize) -> (SourceHook, NdgpStats, crate::fofr::HookState) {
    let stats: NdgpStats = Arc::new(Mutex::new(Vec::new()));
    let st = stats.clone();
    let mut g = Galileon::new(nm, boxl / nm as f64, threads);
    let rc = rc_h0 / h0;
    let state: crate::fofr::HookState = Arc::new(Mutex::new((std::mem::take(&mut g.psi), f64::NAN)));
    let shared = state.clone();
    let hook = move |delta: &[f64], a: f64| -> Vec<f64> {
        let mut guard = shared.lock().unwrap();
        std::mem::swap(&mut g.psi, &mut guard.0);
        guard.1 = a;
        let b = beta(a, om, rc_h0);
        let alpha = 2.0 * rc * rc / (3.0 * b * a * a * a);
        let s: Vec<f64> = delta.iter().map(|d| h0 * h0 * om * d / (2.0 * b)).collect();
        let smax = s.iter().fold(0.0f64, |m, v| m.max(v.abs()));
        let (it, kr, res) = g.solve(alpha, &s, 1e-6 * smax.max(1e-300), 30);
        st.lock().unwrap().push((a, it, kr, res));
        let lap = g.laplacian();
        let k = 1.0 / (1.5 * om * h0 * h0);
        std::mem::swap(&mut g.psi, &mut guard.0);
        delta.iter().zip(&lap).map(|(d, l)| d + k * l).collect()
    };
    (Box::new(hook), stats, state)
}
