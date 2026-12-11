//! Flat LCDM background used by the particle mesh and the field solvers (from kz3d cosmo.rs, 566f633).
//! Units: comoving Mpc/h, c = 1.

pub const HUBBLE_LENGTH: f64 = 2997.92458; // c / H0 in Mpc/h

#[derive(Clone, Copy, Debug)]
pub struct Background {
    /// matter fraction today (flat: the rest is a cosmological constant)
    pub om: f64,
    /// H0 in h/Mpc with c = 1. Set to 0 for a static box (tests).
    pub h0: f64,
    /// a user expansion history (None = flat LCDM with `om`): E(a), the matter dilution and the growth from them
    pub ext: Option<&'static BgExt>,
}

/// A user background: E(a) = H / H0 and m(a) = a^3 rho_m(a) / rho_m0 (1 when matter is conserved; a^(3 nu) for the
/// running vacuum). The linear growth comes from the ODE
///   D'' + (2 + dlnE/dlna) D' - 3/2 Om m(a) / (a^3 E^2) D = 0   (' = d/dln a),
/// started on the matter-era growing mode D = a at a = 1e-4 (E must be matter dominated there), tabulated on a grid
/// uniform in ln a up to a = 4 and normalised to D(1) = 1.
pub struct BgExt {
    pub e: Box<dyn Fn(f64) -> f64 + Send + Sync>,
    pub matter: Box<dyn Fn(f64) -> f64 + Send + Sync>,
    lna0: f64,
    dlna: f64,
    d: Vec<f64>,
    f: Vec<f64>,
}

impl std::fmt::Debug for BgExt {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        write!(f, "BgExt(user E(a))")
    }
}

/// 4-point Lagrange interpolation weights on a uniform grid of n >= 4 points at fractional index u (clamped to the
/// grid): (first index, weights).
pub fn lagr4(u: f64, n: usize) -> (usize, [f64; 4]) {
    let u = u.clamp(0.0, (n - 1) as f64);
    let i = (u.floor() as usize).clamp(1, n - 3);
    let t = u - i as f64;
    (
        i - 1,
        [
            -t * (t - 1.0) * (t - 2.0) / 6.0,
            (t + 1.0) * (t - 1.0) * (t - 2.0) / 2.0,
            -(t + 1.0) * t * (t - 2.0) / 2.0,
            (t + 1.0) * t * (t - 1.0) / 6.0,
        ],
    )
}

impl BgExt {
    pub fn new(om: f64, e: Box<dyn Fn(f64) -> f64 + Send + Sync>, matter: Box<dyn Fn(f64) -> f64 + Send + Sync>) -> Self {
        let (x0, x1, n) = (1e-4f64.ln(), 4f64.ln(), 8000usize);
        let h = (x1 - x0) / n as f64;
        let rhs = |x: f64, y: [f64; 2]| {
            let a = x.exp();
            let (ea, eps) = (e(a), 1e-5);
            let dlne = ((e(a * (1.0 + eps))).ln() - (e(a * (1.0 - eps))).ln()) / ((1.0 + eps).ln() - (1.0 - eps).ln());
            let om_a = om * matter(a) / (a * a * a * ea * ea);
            [y[1], -(2.0 + dlne) * y[1] + 1.5 * om_a * y[0]]
        };
        let mut y = [1e-4, 1e-4];
        let (mut d, mut f) = (vec![y[0]], vec![1.0]);
        let mut x = x0;
        for _ in 0..n {
            let k1 = rhs(x, y);
            let k2 = rhs(x + 0.5 * h, [y[0] + 0.5 * h * k1[0], y[1] + 0.5 * h * k1[1]]);
            let k3 = rhs(x + 0.5 * h, [y[0] + 0.5 * h * k2[0], y[1] + 0.5 * h * k2[1]]);
            let k4 = rhs(x + h, [y[0] + h * k3[0], y[1] + h * k3[1]]);
            for i in 0..2 {
                y[i] += h / 6.0 * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]);
            }
            x += h;
            d.push(y[0]);
            f.push(y[1] / y[0]);
        }
        let mut ext = BgExt { e, matter, lna0: x0, dlna: h, d, f };
        let d1 = ext.interp(&ext.d, 1.0);
        ext.d.iter_mut().for_each(|v| *v /= d1);
        ext
    }
    fn interp(&self, v: &[f64], a: f64) -> f64 {
        let (i, w) = lagr4((a.ln() - self.lna0) / self.dlna, v.len());
        (0..4).map(|j| w[j] * v[i + j]).sum()
    }
    /// D(a), D(1) = 1
    pub fn growth(&self, a: f64) -> f64 {
        self.interp(&self.d, a)
    }
    /// dlnD / dln a
    pub fn rate(&self, a: f64) -> f64 {
        self.interp(&self.f, a)
    }
}

impl Background {
    pub fn lcdm(om: f64) -> Self {
        Background { om, h0: 1.0 / HUBBLE_LENGTH, ext: None }
    }
    /// A user background (leaked: it lives as long as the program; a few hundred kB per call).
    // ponytail: leaked so Background stays Copy; an Arc if many backgrounds are made in one process
    pub fn custom(om: f64, ext: BgExt) -> Self {
        Background { om, h0: 1.0 / HUBBLE_LENGTH, ext: Some(Box::leak(Box::new(ext))) }
    }
    /// a^3 rho_m(a) / rho_m0 (1 for LCDM)
    pub fn matter(&self, a: f64) -> f64 {
        self.ext.map_or(1.0, |x| (x.matter)(a))
    }
    pub fn e(&self, a: f64) -> f64 {
        if let Some(x) = self.ext {
            return (x.e)(a);
        }
        (self.om / (a * a * a) + 1.0 - self.om).sqrt()
    }
    /// conformal Hubble rate a H
    pub fn hc(&self, a: f64) -> f64 {
        a * self.h0 * self.e(a)
    }
    /// advance a by conformal time d (midpoint rule): da/d eta = a^2 H0 E(a)
    pub fn advance(&self, a: f64, d: f64) -> f64 {
        let f = |a: f64| a * a * self.h0 * self.e(a);
        let mid = a + 0.5 * d * f(a);
        a + d * f(mid)
    }
    /// linear growth factor, normalised to 1 today: D ~ E(a) * integral_0^a da' / (a' E(a'))^3
    pub fn growth(&self, a: f64) -> f64 {
        if let Some(x) = self.ext {
            return x.growth(a);
        }
        let raw = |a: f64| {
            let m = 2000;
            let h = a / m as f64;
            let f = |x: f64| if x <= 0.0 { 0.0 } else { (x * self.e(x)).powi(-3) };
            // integrand ~ x^{3/2} near 0: Simpson is fine
            let mut s = f(0.0) + f(a);
            for i in 1..m {
                s += if i % 2 == 1 { 4.0 } else { 2.0 } * f(i as f64 * h);
            }
            self.e(a) * s * h / 3.0
        };
        raw(a) / raw(1.0)
    }
}
