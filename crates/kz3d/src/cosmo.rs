//! The symmetron field on an expanding background with a prescribed matter density (no back-reaction).
//!
//! Units: comoving lengths and conformal time in Mpc/h, c = 1. chi = phi / phi_0.
//!
//!   chi'' + 2 Hc chi' = lap(chi) - a^2 mu^2 [ eps(x, a) chi + chi^3 ],      mu^2 = 1 / (2 L_C^2)
//!   eps(x, a) = clamp( R - 1, -1, eps_cap ),   R = rho_m / rho_* = (a_* / a)^3 (1 + delta(x, a))
//!   1 + delta(x, a) = exp( D(a) G(x) - D(a)^2 s^2 / 2 )        (lognormal; G = linear field today, variance s^2)
//!
//! ' = d/d(conformal time), Hc = a H, flat LCDM. L_C = 1 / (sqrt(2) mu) is the range of the force in
//! vacuum (lambda_0 of Llinares & Pogosian 2014; L_C of Christiansen, Adamek & Kunz 2026). a_* is the
//! scale factor at which the mean density equals rho_*. A static wall in vacuum is tanh(a x / (2 L_C)).
//! Leapfrog (kick-drift) with the friction term centred. eps is capped from above (eps_cap) because
//! very dense sites would need a far smaller time step and the field there is pinned at zero anyway.

use crate::{idx, rng::Rng};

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

#[derive(Clone, Copy, Debug)]
pub struct Model {
    pub n: usize,
    /// comoving lattice spacing, Mpc/h
    pub dx: f64,
    /// conformal time step, Mpc/h
    pub dt: f64,
    /// range of the force in vacuum, Mpc/h
    pub lc: f64,
    /// scale factor at which the mean density equals rho_*
    pub a_star: f64,
    /// upper cap on eps = rho/rho_* - 1
    pub eps_cap: f64,
    pub threads: usize,
    pub bg: Background,
}

/// 1 + delta on the lattice at two scale factors a0 < a1 (e.g. consecutive particle-mesh steps). Replaces
/// the lognormal density in `eps_into`, linearly interpolated in a.
pub struct DensityBracket {
    pub a0: f64,
    pub a1: f64,
    /// stored in f32 (memory); eps is computed from them in f64
    pub d0: Vec<f32>,
    pub d1: Vec<f32>,
}

pub struct Symmetron {
    pub m: Model,
    /// evolved density (None: lognormal from g)
    pub dens: Option<DensityBracket>,
    pub a: f64,
    pub chi: Vec<f64>,
    /// chi' at the half step before the current time
    pub pi: Vec<f64>,
    /// linear density field today, G(x). Only the lognormal density uses it after `new`; with a density
    /// bracket the caller may free it (eps uses chi.len() for the lattice size).
    pub g: Vec<f64>,
    pub g_var: f64,
}

impl Symmetron {
    pub fn new(m: Model, g: Vec<f64>, a_init: f64) -> Self {
        let len = m.n * m.n * m.n;
        assert_eq!(g.len(), len);
        assert!(m.dt < m.dx / 3f64.sqrt(), "unstable: need dt < dx / sqrt(3)");
        let mean = g.iter().sum::<f64>() / len as f64;
        let g_var = g.iter().map(|v| (v - mean) * (v - mean)).sum::<f64>() / len as f64;
        Symmetron { m, dens: None, a: a_init, chi: vec![0.0; len], pi: vec![0.0; len], g, g_var }
    }

    /// Small random initial field, at rest.
    pub fn seed(&mut self, amp: f64, seed: u64) {
        let mut rng = Rng::new(seed ^ 0xC05A_0C05_A0C0_5A00);
        for v in self.chi.iter_mut() {
            *v = amp * rng.gaussian();
        }
        self.start_from_rest();
    }

    /// Set pi (held at the previous half step) so that chi' = 0 at the current time.
    pub fn start_from_rest(&mut self) {
        let force = self.force();
        let half = 0.5 * self.m.dt;
        for (p, f) in self.pi.iter_mut().zip(force) {
            *p = -half * f;
        }
    }

    /// eps at every site for scale factor a
    pub fn eps_field(&self, a: f64) -> Vec<f64> {
        let mut out = vec![0.0; self.chi.len()];
        self.eps_into(a, &mut out);
        out
    }

    /// (pref, w, cap) for eps = clamp(pref ((1 - w) d0 + w d1) - 1, -1, cap) from a density bracket at a.
    pub fn bracket_coeffs(&self, b: &DensityBracket, a: f64) -> (f64, f64, f64) {
        let w = (a - b.a0) / (b.a1 - b.a0);
        assert!((-1e-9..=1.0 + 1e-9).contains(&w), "a = {a} outside the density bracket [{}, {}]", b.a0, b.a1);
        ((self.m.a_star / a).powi(3), w, self.m.eps_cap)
    }

    pub fn eps_into(&self, a: f64, out: &mut [f64]) {
        let pref = (self.m.a_star / a).powi(3);
        let cap = self.m.eps_cap;
        let per = self.chi.len().div_ceil(self.m.threads);
        if let Some(b) = &self.dens {
            let (pref, w, cap) = self.bracket_coeffs(b, a);
            std::thread::scope(|s| {
                for ((o, d0), d1) in out.chunks_mut(per).zip(b.d0.chunks(per)).zip(b.d1.chunks(per)) {
                    s.spawn(move || {
                        for ((o, d0), d1) in o.iter_mut().zip(d0).zip(d1) {
                            *o = (pref * ((1.0 - w) * *d0 as f64 + w * *d1 as f64) - 1.0).clamp(-1.0, cap);
                        }
                    });
                }
            });
            return;
        }
        let d = self.m.bg.growth(a);
        let shift = 0.5 * d * d * self.g_var;
        std::thread::scope(|s| {
            for (o, g) in out.chunks_mut(per).zip(self.g.chunks(per)) {
                s.spawn(move || {
                    for (o, g) in o.iter_mut().zip(g) {
                        *o = (pref * (d * g - shift).exp() - 1.0).clamp(-1.0, cap);
                    }
                });
            }
        });
    }

    /// right-hand side lap(chi) - a^2 mu^2 (eps chi + chi^3) at the current time
    pub fn force(&self) -> Vec<f64> {
        let eps = self.eps_field(self.a);
        let mut out = vec![0.0; self.chi.len()];
        self.force_into(&eps, &mut out);
        out
    }

    fn force_into(&self, eps: &[f64], out: &mut [f64]) {
        self.force_into_by(|f| eps[f], out)
    }

    /// As force_into, with eps at flat index f given by `eps_of(f)`.
    fn force_into_by<E: Fn(usize) -> f64 + Sync>(&self, eps_of: E, out: &mut [f64]) {
        let n = self.m.n;
        let inv = 1.0 / (self.m.dx * self.m.dx);
        let am2 = self.a * self.a / (2.0 * self.m.lc * self.m.lc);
        let chi = &self.chi;
        let plane = n * n;
        let per = n.div_ceil(self.m.threads);
        let eps_of = &eps_of;
        std::thread::scope(|s| {
            for (c, chunk) in out.chunks_mut(per * plane).enumerate() {
                s.spawn(move || {
                    for (dz, pl) in chunk.chunks_mut(plane).enumerate() {
                        let z = c * per + dz;
                        let (zm, zp) = (if z == 0 { n - 1 } else { z - 1 }, if z == n - 1 { 0 } else { z + 1 });
                        for y in 0..n {
                            let (ym, yp) = (if y == 0 { n - 1 } else { y - 1 }, if y == n - 1 { 0 } else { y + 1 });
                            for x in 0..n {
                                let (xm, xp) = (if x == 0 { n - 1 } else { x - 1 }, if x == n - 1 { 0 } else { x + 1 });
                                let f = idx(n, x, y, z);
                                let c0 = chi[f];
                                let lap = chi[idx(n, xm, y, z)] + chi[idx(n, xp, y, z)] + chi[idx(n, x, ym, z)] + chi[idx(n, x, yp, z)]
                                    + chi[idx(n, x, y, zm)] + chi[idx(n, x, y, zp)] - 6.0 * c0;
                                pl[y * n + x] = inv * lap - am2 * (eps_of(f) * c0 + c0 * c0 * c0);
                            }
                        }
                    }
                });
            }
        });
    }

    /// One leapfrog step of conformal time dt. `eps` must be eps_field(self.a); it changes slowly, so
    /// the caller may refresh it every few steps.
    pub fn step_with(&mut self, eps: &[f64], scratch: &mut Vec<f64>) {
        self.step_with_by(|f| eps[f], scratch)
    }

    /// As step_with, with eps at flat index f given by `eps_of(f)`.
    pub fn step_with_by<E: Fn(usize) -> f64 + Sync>(&mut self, eps_of: E, scratch: &mut Vec<f64>) {
        scratch.resize(self.chi.len(), 0.0);
        self.force_into_by(eps_of, scratch);
        let dt = self.m.dt;
        let h = self.m.bg.hc(self.a) * dt;
        let (c1, c2) = ((1.0 - h) / (1.0 + h), dt / (1.0 + h));
        let per = self.chi.len().div_ceil(self.m.threads);
        std::thread::scope(|s| {
            for ((p, f), c) in self.pi.chunks_mut(per).zip(scratch.chunks(per)).zip(self.chi.chunks_mut(per)) {
                s.spawn(move || {
                    for ((p, f), c) in p.iter_mut().zip(f).zip(c.iter_mut()) {
                        *p = c1 * *p + c2 * f;
                        *c += dt * *p;
                    }
                });
            }
        });
        self.a = self.m.bg.advance(self.a, dt);
    }

    /// A fixed number of steps (tests).
    pub fn run_to_steps(&mut self, steps: usize) {
        let mut scratch = Vec::new();
        let eps = self.eps_field(self.a);
        for _ in 0..steps {
            self.step_with(&eps, &mut scratch);
        }
    }

    /// Evolve to scale factor a_end, refreshing eps every `refresh` steps.
    pub fn run_to(&mut self, a_end: f64, refresh: usize) {
        let mut scratch = Vec::new();
        let mut eps = self.eps_field(self.a);
        let mut k = 0;
        while self.a < a_end {
            if k % refresh == 0 && k > 0 {
                self.eps_into(self.a, &mut eps);
            }
            self.step_with(&eps, &mut scratch);
            k += 1;
        }
    }
}
