//! Second-order Lagrangian perturbation theory (2LPT) initial conditions.
//!
//!   x = q + D1 psi1 + D2 psi2,   psi1 = -grad phi1,  lap phi1 = delta0,
//!   psi2 = grad phi2,  lap phi2 = sum_{i<j} (phi1_ii phi1_jj - phi1_ij^2)
//!
//! (Scoccimarro 1998, MNRAS, doi:10.1046/j.1365-8711.1998.01845.x; Crocce, Pueblas & Scoccimarro 2006, MNRAS 373, 369, Sec. 2), with delta0 the
//! linear density contrast today, D1 normalised to 1 today and D2 from its ODE (so D2 < 0, D2 ~ -3/7 D1^2).
//! Momenta p = a^2 dx/dt = a^2 H (f1 D1 psi1 + f2 D2 psi2), f = d ln D / d ln a.
//! The first-order part is exactly `Pm::zeldovich`'s (same displacement and growth functions), so 2LPT differs from the
//! Zel'dovich start only by the D2 term. `Pm::zeldovich` is unchanged.

use crate::cosmo::Background;
use crate::fft::{fft3, freq, freq_odd, C};
use crate::pm::{growth_rate, zeldovich_displacement, Pm};
use std::f64::consts::PI;

/// Linear and second-order growth of flat LCDM by RK4 in ln a, from a = 1e-4 (matter domination: D1 = a,
/// D2 = -3/7 a^2) to a:
///   D'' + (2 + dlnE/dlna) D' - 3/2 Om(a) D = 0,     D2'' + (2 + dlnE/dlna) D2' - 3/2 Om(a) D2 = -3/2 Om(a) D1^2.
/// Returns (D1, f1, D2, f2) with D1(1) = 1 and D2 in the same normalisation (D2 / D1(1)^2 of the raw solution).
pub fn growth2(bg: &Background, a: f64) -> (f64, f64, f64, f64) {
    let raw = |a_end: f64| {
        let x0 = 1e-4f64.ln();
        let n = 4000;
        let h = (a_end.ln() - x0) / n as f64;
        let rhs = |x: f64, y: [f64; 4]| {
            let a = x.exp();
            let e2 = bg.om / (a * a * a) + 1.0 - bg.om;
            let om_a = bg.om / (a * a * a) / e2;
            let fr = 2.0 - 1.5 * om_a;
            [y[1], -fr * y[1] + 1.5 * om_a * y[0], y[3], -fr * y[3] + 1.5 * om_a * (y[2] - y[0] * y[0])]
        };
        let a0 = 1e-4;
        let mut y = [a0, a0, -3.0 / 7.0 * a0 * a0, -6.0 / 7.0 * a0 * a0];
        let mut x = x0;
        for _ in 0..n {
            let k1 = rhs(x, y);
            let k2 = rhs(x + 0.5 * h, std::array::from_fn(|i| y[i] + 0.5 * h * k1[i]));
            let k3 = rhs(x + 0.5 * h, std::array::from_fn(|i| y[i] + 0.5 * h * k2[i]));
            let k4 = rhs(x + h, std::array::from_fn(|i| y[i] + h * k3[i]));
            y = std::array::from_fn(|i| y[i] + h / 6.0 * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]));
            x += h;
        }
        y
    };
    let norm = raw(1.0)[0];
    let y = raw(a);
    (y[0] / norm, y[1] / y[0], y[2] / (norm * norm), y[3] / y[2])
}

/// Second-order displacement psi2 = grad phi2 (3 values per node) from the linear density contrast today.
pub fn second_order_displacement(delta0: &[f64], n: usize, boxl: f64, threads: usize) -> Vec<f64> {
    let len = n * n * n;
    assert_eq!(delta0.len(), len);
    let kf = 2.0 * PI / boxl;
    let mut dk: Vec<C> = delta0.iter().map(|&v| C::new(v, 0.0)).collect();
    fft3(&mut dk, n, false, threads);
    let kvec = |f: usize, odd: bool| {
        let (x, y, z) = (f % n, (f / n) % n, f / (n * n));
        let fq = |i| if odd { freq_odd(i, n) } else { freq(i, n) };
        [kf * fq(x), kf * fq(y), kf * fq(z)]
    };
    // phi1_ij = F^-1[ k_i k_j delta_k / k^2 ]  (lap phi1 = delta0, phi1_k = -delta_k / k^2, d_i d_j -> -k_i k_j)
    let deriv = |i: usize, j: usize| {
        let mut w = dk.clone();
        for (f, v) in w.iter_mut().enumerate() {
            let k = kvec(f, i != j);
            let kk = kvec(f, false);
            let k2 = kk[0] * kk[0] + kk[1] * kk[1] + kk[2] * kk[2];
            *v = if k2 > 0.0 { v.scale(k[i] * k[j] / k2) } else { C::default() };
        }
        fft3(&mut w, n, true, threads);
        w.iter().map(|c| c.re).collect::<Vec<f64>>()
    };
    let (dxx, dyy, dzz) = (deriv(0, 0), deriv(1, 1), deriv(2, 2));
    let mut src: Vec<f64> = (0..len).map(|f| dxx[f] * dyy[f] + dxx[f] * dzz[f] + dyy[f] * dzz[f]).collect();
    drop((dxx, dyy, dzz));
    for (i, j) in [(0, 1), (0, 2), (1, 2)] {
        let d = deriv(i, j);
        for (s, v) in src.iter_mut().zip(&d) {
            *s -= v * v;
        }
    }
    drop(dk);
    // phi2_k = -S_k / k^2; psi2 = grad phi2 -> i k phi2_k = -i k S_k / k^2
    let mut sk: Vec<C> = src.iter().map(|&v| C::new(v, 0.0)).collect();
    drop(src);
    fft3(&mut sk, n, false, threads);
    let mut psi = vec![0.0; 3 * len];
    for axis in 0..3 {
        let mut w = sk.clone();
        for (f, v) in w.iter_mut().enumerate() {
            let kk = kvec(f, false);
            let k2 = kk[0] * kk[0] + kk[1] * kk[1] + kk[2] * kk[2];
            let kj = kvec(f, true)[axis];
            *v = if k2 > 0.0 { v.times_i(-kj / k2) } else { C::default() };
        }
        fft3(&mut w, n, true, threads);
        for (f, v) in w.iter().enumerate() {
            psi[3 * f + axis] = v.re;
        }
    }
    psi
}

impl Pm {
    /// Particles on the np^3 grid, displaced with 2LPT at a_init (see the module docs).
    #[allow(clippy::too_many_arguments)]
    pub fn lpt2(np: usize, nm: usize, boxl: f64, bg: Background, delta0: &[f64], a_init: f64, threads: usize, deconv: i32) -> Self {
        assert!(bg.h0 > 0.0, "PM needs an expanding background");
        let psi1 = zeldovich_displacement(delta0, np, boxl, threads);
        let psi2 = second_order_displacement(delta0, np, boxl, threads);
        let d1 = bg.growth(a_init);
        let (_, _, d2, f2) = growth2(&bg, a_init);
        let h = bg.h0 * bg.e(a_init);
        let v1 = a_init * a_init * d1 * growth_rate(&bg, a_init) * h;
        let v2 = a_init * a_init * d2 * f2 * h;
        let dq = boxl / np as f64;
        let len = np * np * np;
        let (mut x, mut p) = (vec![0.0f32; 3 * len], vec![0.0f32; 3 * len]);
        for f in 0..len {
            let q = [(f % np) as f64 * dq, ((f / np) % np) as f64 * dq, (f / (np * np)) as f64 * dq];
            for j in 0..3 {
                let (a, b) = (psi1[3 * f + j], psi2[3 * f + j]);
                x[3 * f + j] = (q[j] + d1 * a + d2 * b).rem_euclid(boxl) as f32;
                p[3 * f + j] = (v1 * a + v2 * b) as f32;
            }
        }
        let mut pm = Pm::from_parts(np, nm, boxl, bg, a_init, x, p, vec![0.0; 3 * len], threads, deconv);
        pm.compute_force();
        pm
    }
}
