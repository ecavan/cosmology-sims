//! Flat LCDM background used by the particle mesh and the field solvers (from kz3d cosmo.rs, 566f633).
//! Units: comoving Mpc/h, c = 1.

pub const HUBBLE_LENGTH: f64 = 2997.92458; // c / H0 in Mpc/h

#[derive(Clone, Copy, Debug)]
pub struct Background {
    /// matter fraction today (flat: the rest is a cosmological constant)
    pub om: f64,
    /// H0 in h/Mpc with c = 1. Set to 0 for a static box (tests).
    pub h0: f64,
}

impl Background {
    pub fn lcdm(om: f64) -> Self {
        Background { om, h0: 1.0 / HUBBLE_LENGTH }
    }
    pub fn e(&self, a: f64) -> f64 {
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
