//! Particle-mesh N-body for the matter, flat LCDM, periodic box. Gives symm a density that has evolved
//! under gravity instead of the lognormal mock. The field does not act on the matter.
//!
//! Units: comoving lengths in Mpc/h, c = 1, H0 = 1 / 2997.92458 h/Mpc (`Background`). Scale factor a is the
//! time variable. For a particle with comoving position x and p = a^2 dx/dt:
//!
//!   dx/da = p / (a^3 H),      dp/da = g(x) / (a^2 H),      g = -grad(phi~),   lap(phi~) = (3/2) Om H0^2 delta
//!
//! (phi~ = a * Newtonian potential, so it depends on a only through delta). Kick-drift-kick leapfrog; the
//! factors int da / (a^2 H) and int da / (a^3 H) are integrated over each step (Quinn et al. 1997).
//!
//! Mesh: nm^3 cells, triangular-shaped-cloud deposit and interpolation, FFT Poisson solve with Green's
//! function 1 / k^2 and the gradient taken in Fourier space. Use nm = np: with nm = 2 np the particle lattice
//! sits at the mesh Nyquist frequency and its sidebands give a spurious force while displacements are small.
//! The force is therefore smoothed below about two mesh cells.
//! Initial conditions: Zel'dovich, x = q + D(a) psi(q), psi = -grad lap^-1 delta_0, from the linear density
//! contrast today delta_0 on the particle grid (the file python/walls/make_density.py writes with --smooth 0).
//! All grid values sit at the nodes x = i * spacing, flat index (z * n + y) * n + x.
//! Memory: particle positions, momenta and forces are stored in f32 (all arithmetic in f64), and the two
//! complex mesh buffers of the force calculation are kept between steps (`release_buffers` frees them).

use crate::cosmo::Background;
use crate::fft::{fft3, freq, freq_odd, C};
use std::f64::consts::PI;

/// See `Pm::source`.
pub type SourceHook = Box<dyn FnMut(&[f64], f64) -> Vec<f64> + Send + Sync>;

pub struct Pm {
    /// particles per side
    pub np: usize,
    /// force-mesh cells per side
    pub nm: usize,
    /// box side, Mpc/h
    pub boxl: f64,
    pub bg: Background,
    pub a: f64,
    /// positions, 3 per particle, in [0, boxl] (f32 rounding can give boxl itself, which wraps to 0)
    pub x: Vec<f32>,
    /// p = a^2 dx/dt, 3 per particle
    pub p: Vec<f32>,
    /// g = -grad(phi~) at the particles for the current positions
    pub g: Vec<f32>,
    pub threads: usize,
    /// how many times the triangular-shaped-cloud window is divided out of the force: 0, 1 or 2
    /// (2 corrects both the deposit and the interpolation)
    pub deconv: i32,
    /// modified gravity: G_eff(k, a) / G in the Poisson solve (None = GR; see crate::mg)
    pub mg: Option<crate::mg::ModGravity>,
    /// source hook for screened modified gravity: given delta on the force mesh and a, returns S such that
    /// lap(phi~) = (3/2) Om H0^2 S (None = GR, S = delta). Used by f(R) (fields::fofr).
    pub source: Option<SourceHook>,
    /// COLA stepping (Tassev, Zaldarriaga & Eisenstein 2013, JCAP 06, 036): the LPT displacements, and `p` then holds
    /// the momentum relative to the LPT trajectory (None = plain PM)
    pub cola: Option<Cola>,
    /// particle weights in units of an initial particle's mass (empty = all 1). Used by `exchange` only.
    pub w: Vec<f32>,
    /// uniform vacuum-matter exchange (paper 3, reading B): None = off
    pub exchange: Option<Exchange>,
    /// mesh buffers of compute_force (density / potential in k-space, one force component), kept between steps
    buf: Vec<C>,
    buf2: Vec<C>,
}

/// Add the nearest-grid-point (order 1), cloud-in-cell (order 2) or triangular-shaped-cloud (order 3) weights of
/// every particle at `x` to an n^3 grid through `add(particle, cell, weight)`.
fn deposit_with<F: FnMut(usize, usize, f64)>(x: &[f32], boxl: f64, n: usize, order: i32, mut add: F) {
    assert!((1..=3).contains(&order));
    let scale = n as f64 / boxl;
    let wrap = |i: i64| i.rem_euclid(n as i64) as usize;
    for (ip, q) in x.chunks_exact(3).enumerate() {
        let (mut i0, mut w) = ([0i64; 3], [[0.0f64; 3]; 3]);
        for j in 0..3 {
            let u = q[j] as f64 * scale;
            if order == 1 {
                i0[j] = u.floor() as i64;
                w[j] = [1.0, 0.0, 0.0];
            } else if order == 2 {
                let i = u.floor();
                let d = u - i;
                i0[j] = i as i64;
                w[j] = [1.0 - d, d, 0.0];
            } else {
                let i = u.round();
                let d = u - i;
                i0[j] = i as i64 - 1;
                w[j] = [0.5 * (0.5 - d) * (0.5 - d), 0.75 - d * d, 0.5 * (0.5 + d) * (0.5 + d)];
            }
        }
        let m = order as usize;
        for c in 0..m {
            let z = wrap(i0[2] + c as i64);
            for b in 0..m {
                let y = wrap(i0[1] + b as i64);
                let wzy = w[2][c] * w[1][b];
                for a in 0..m {
                    add(ip, (z * n + y) * n + wrap(i0[0] + a as i64), wzy * w[0][a]);
                }
            }
        }
    }
}

/// Multiply the k-space grid by the Gaussian filter exp(-k^2 r_s^2 / 2).
fn gaussian_filter(dk: &mut [C], n: usize, boxl: f64, r_s: f64) {
    let kf = 2.0 * PI / boxl;
    for z in 0..n {
        for y in 0..n {
            for x in 0..n {
                let k2 = kf * kf * (freq(x, n).powi(2) + freq(y, n).powi(2) + freq(z, n).powi(2));
                let f = (z * n + y) * n + x;
                dk[f] = dk[f].scale((-0.5 * k2 * r_s * r_s).exp());
            }
        }
    }
}

/// Simpson integral of f over [a0, a1].
fn simpson<F: Fn(f64) -> f64>(f: F, a0: f64, a1: f64) -> f64 {
    let m = 64;
    let h = (a1 - a0) / m as f64;
    let mut s = f(a0) + f(a1);
    for i in 1..m {
        s += if i % 2 == 1 { 4.0 } else { 2.0 } * f(a0 + i as f64 * h);
    }
    s * h / 3.0
}

/// d ln D / d ln a
pub fn growth_rate(bg: &Background, a: f64) -> f64 {
    if let Some(x) = bg.ext {
        return x.rate(a);
    }
    let e = 1e-4;
    (bg.growth(a * (1.0 + e)).ln() - bg.growth(a * (1.0 - e)).ln()) / ((1.0 + e).ln() - (1.0 - e).ln())
}

#[inline]
fn sinc(x: f64) -> f64 {
    if x.abs() < 1e-12 { 1.0 } else { x.sin() / x }
}

/// Window of a mass assignment of order `order` (2 = cloud-in-cell, 3 = triangular-shaped cloud) for the
/// integer wavenumber (mx, my, mz) on a grid of n points.
#[inline]
pub fn window(order: i32, n: usize, mx: f64, my: f64, mz: f64) -> f64 {
    let s = |m: f64| sinc(PI * m / n as f64);
    (s(mx) * s(my) * s(mz)).powi(order)
}

/// deconv = 3: the exact linear response of TSC deposit + TSC interpolation for particles at the mesh nodes (the
/// linear regime of a grid start), R = [sum_i k_i sin(k_i h) / h prod_{j != i} c(k_j) / k^2] prod_j c(k_j), with
/// c(k) = 0.75 + 0.25 cos(k h) the node-sampled TSC kernel. Dividing the Green's function by R makes linear growth
/// exact on the mesh for particles near their grid positions (deconv = 2 divides by W^2 = prod sinc^6(k_j h / 2), which
/// agrees only to O((k h)^2)). Integer wavenumbers (mx, my, mz) on an n-point grid.
pub fn linear_response(n: usize, mx: f64, my: f64, mz: f64) -> f64 {
    let t = |m: f64| 2.0 * PI * m / n as f64; // k h
    let (a, b, c3) = (t(mx), t(my), t(mz));
    let c = |x: f64| 0.75 + 0.25 * x.cos();
    let k2 = a * a + b * b + c3 * c3;
    if k2 == 0.0 {
        return 1.0;
    }
    let r1 = (a * a.sin() * c(b) * c(c3) + b * b.sin() * c(a) * c(c3) + c3 * c3.sin() * c(a) * c(b)) / k2;
    r1 * c(a) * c(b) * c(c3)
}

/// Zel'dovich displacement field psi (3 values per node) from the linear density contrast today.
pub fn zeldovich_displacement(delta0: &[f64], n: usize, boxl: f64, threads: usize) -> Vec<f64> {
    assert_eq!(delta0.len(), n * n * n);
    let kf = 2.0 * PI / boxl;
    let mut dk: Vec<C> = delta0.iter().map(|&v| C::new(v, 0.0)).collect();
    fft3(&mut dk, n, false, threads);
    let mut psi = vec![0.0; 3 * n * n * n];
    for axis in 0..3 {
        let mut w = dk.clone();
        for z in 0..n {
            for y in 0..n {
                for x in 0..n {
                    let f = (z * n + y) * n + x;
                    let k2 = kf * kf * (freq(x, n).powi(2) + freq(y, n).powi(2) + freq(z, n).powi(2));
                    let kj = kf * freq_odd([x, y, z][axis], n);
                    // psi_k = i k delta_k / k^2
                    w[f] = if k2 > 0.0 { w[f].times_i(kj / k2) } else { C::default() };
                }
            }
        }
        fft3(&mut w, n, true, threads);
        for (f, v) in w.iter().enumerate() {
            psi[3 * f + axis] = v.re;
        }
    }
    psi
}

impl Pm {
    /// Particles on the np^3 grid, displaced with the Zel'dovich approximation at a_init.
    #[allow(clippy::too_many_arguments)]
    pub fn zeldovich(np: usize, nm: usize, boxl: f64, bg: Background, delta0: &[f64], a_init: f64, threads: usize, deconv: i32) -> Self {
        assert!(bg.h0 > 0.0, "PM needs an expanding background");
        assert!((0..=3).contains(&deconv), "deconv must be 0, 1, 2 or 3");
        let psi = zeldovich_displacement(delta0, np, boxl, threads);
        let d = bg.growth(a_init);
        // p = a^2 dx/dt = a^2 (dD/dt) psi = a^2 D f H psi
        let vel = a_init * a_init * d * growth_rate(&bg, a_init) * bg.h0 * bg.e(a_init);
        let dq = boxl / np as f64;
        let len = np * np * np;
        let (mut x, mut p) = (vec![0.0f32; 3 * len], vec![0.0f32; 3 * len]);
        for f in 0..len {
            let q = [(f % np) as f64 * dq, ((f / np) % np) as f64 * dq, (f / (np * np)) as f64 * dq];
            for j in 0..3 {
                x[3 * f + j] = (q[j] + d * psi[3 * f + j]).rem_euclid(boxl) as f32;
                p[3 * f + j] = (vel * psi[3 * f + j]) as f32;
            }
        }
        drop(psi);
        let mut pm = Pm::from_parts(np, nm, boxl, bg, a_init, x, p, vec![0.0; 3 * len], threads, deconv);
        pm.compute_force();
        pm
    }

    /// A particle set from its state (e.g. a checkpoint); `g` must be the force for these positions.
    #[allow(clippy::too_many_arguments)]
    pub fn from_parts(
        np: usize, nm: usize, boxl: f64, bg: Background, a: f64, x: Vec<f32>, p: Vec<f32>, g: Vec<f32>, threads: usize, deconv: i32,
    ) -> Self {
        assert!((0..=3).contains(&deconv), "deconv must be 0, 1, 2 or 3");
        assert!(x.len() == 3 * np * np * np && p.len() == x.len() && g.len() == x.len());
        Pm { np, nm, boxl, bg, a, x, p, g, threads, deconv, mg: None, source: None, cola: None, w: Vec::new(), exchange: None,
             buf: Vec::new(), buf2: Vec::new() }
    }

    /// Switch on modified gravity (or back to GR with None) and recompute the force for the current positions.
    pub fn set_mod_gravity(&mut self, mg: Option<crate::mg::ModGravity>) {
        self.mg = mg;
        self.compute_force();
    }

    /// Free the mesh buffers (they are allocated again by the next force calculation).
    pub fn release_buffers(&mut self) {
        self.buf = Vec::new();
        self.buf2 = Vec::new();
    }

    /// Number of particles (np^3 unless `exchange` has injected some).
    pub fn particles(&self) -> usize {
        self.x.len() / 3
    }


    /// 1 + delta on an n^3 grid by cloud-in-cell (order 2) or triangular-shaped-cloud (order 3) assignment.
    pub fn deposit(&self, n: usize, order: i32) -> Vec<f64> {
        let mut grid = vec![0.0; n * n * n];
        let wts = &self.w;
        if wts.is_empty() {
            deposit_with(&self.x, self.boxl, n, order, |_, i, w| grid[i] += w);
        } else {
            deposit_with(&self.x, self.boxl, n, order, |ip, i, w| grid[i] += w * wts[ip] as f64);
        }
        // weighted: divide by the mean weight so that the result is 1 + delta
        let mean_w = if wts.is_empty() { 1.0 } else { wts.iter().map(|&v| v as f64).sum::<f64>() / (self.np * self.np * self.np) as f64 };
        let norm = (n as f64 / self.np as f64).powi(3) / mean_w;
        for v in grid.iter_mut() {
            *v *= norm;
        }
        grid
    }

    /// 1 + delta on the n^3 field grid: triangular-shaped-cloud assignment, then a Gaussian filter
    /// exp(-k^2 r_s^2 / 2) if r_s > 0 (n must then be a power of two).
    pub fn density(&self, n: usize, r_s: f64) -> Vec<f64> {
        let mut grid = self.deposit(n, 3);
        if r_s > 0.0 {
            let mut dk: Vec<C> = grid.iter().map(|&v| C::new(v, 0.0)).collect();
            fft3(&mut dk, n, false, self.threads);
            gaussian_filter(&mut dk, n, self.boxl, r_s);
            fft3(&mut dk, n, true, self.threads);
            for (g, v) in grid.iter_mut().zip(&dk) {
                *g = v.re.max(0.0);
            }
        }
        grid
    }

    /// As `density`, written as f32 into `out`. When n is the mesh size it works in the force mesh buffer, so
    /// it needs no further memory.
    pub fn density_into(&mut self, n: usize, r_s: f64, out: &mut [f32]) {
        assert_eq!(out.len(), n * n * n);
        if n != self.nm {
            for (o, v) in out.iter_mut().zip(self.density(n, r_s)) {
                *o = v as f32;
            }
            return;
        }
        let mut dk = std::mem::take(&mut self.buf);
        dk.clear();
        dk.resize(n * n * n, C::default());
        assert!(self.w.is_empty(), "density_into: unweighted particles only");
        deposit_with(&self.x, self.boxl, n, 3, |_, i, w| dk[i].re += w);
        let norm = (n as f64 / self.np as f64).powi(3);
        for v in dk.iter_mut() {
            v.re *= norm;
        }
        if r_s > 0.0 {
            fft3(&mut dk, n, false, self.threads);
            gaussian_filter(&mut dk, n, self.boxl, r_s);
            fft3(&mut dk, n, true, self.threads);
            for (o, v) in out.iter_mut().zip(&dk) {
                *o = v.re.max(0.0) as f32;
            }
        } else {
            for (o, v) in out.iter_mut().zip(&dk) {
                *o = v.re as f32;
            }
        }
        self.buf = dk;
    }

    /// g = -grad(phi~) at every particle, for the current positions.
    pub fn compute_force(&mut self) {
        let (nm, threads) = (self.nm, self.threads);
        let kf = 2.0 * PI / self.boxl;
        let mut pref = 1.5 * self.bg.om * self.bg.h0 * self.bg.h0;
        let massive_exchange = self.exchange.as_ref().is_some_and(|e| !e.massless);
        if massive_exchange {
            // weights carry the mass: a^3 rho_m / rho_m0 in a cell = m_init * (weighted deposit) * norm; the k = 0
            // mode is dropped, so subtracting 1 rather than the mean is harmless
            pref *= self.exchange.as_ref().unwrap().m_init;
        } else if self.bg.ext.is_some() {
            pref *= self.bg.matter(self.a); // the source is a^3 rho_m(a) delta (running vacuum: rho_m a^3 not constant)
        }
        let len = nm * nm * nm;
        let (mut dk, mut w) = (std::mem::take(&mut self.buf), std::mem::take(&mut self.buf2));
        dk.clear();
        dk.resize(len, C::default());
        w.resize(len, C::default());
        let wts = &self.w;
        if wts.is_empty() {
            deposit_with(&self.x, self.boxl, nm, 3, |_, i, wt| dk[i].re += wt);
        } else {
            deposit_with(&self.x, self.boxl, nm, 3, |ip, i, wt| dk[i].re += wt * wts[ip] as f64);
        }
        let norm = (nm as f64 / self.np as f64).powi(3);
        for v in dk.iter_mut() {
            *v = C::new(v.re * norm - 1.0, 0.0);
        }
        if let Some(hook) = self.source.as_mut() {
            let delta: Vec<f64> = dk.iter().map(|c| c.re).collect();
            let s = hook(&delta, self.a);
            for (v, sv) in dk.iter_mut().zip(s) {
                v.re = sv;
            }
        }
        fft3(&mut dk, nm, false, threads);
        // Green's function 1 / k^2, divided by the assignment window `deconv` times. Dividing it out boosts the
        // modes near the mesh Nyquist frequency (up to ~3000x at the corner for deconv = 2).
        let dec = self.deconv;
        let (mg, a_force) = (self.mg, self.a);
        for z in 0..nm {
            for y in 0..nm {
                for x in 0..nm {
                    let k2 = kf * kf * (freq(x, nm).powi(2) + freq(y, nm).powi(2) + freq(z, nm).powi(2));
                    let f = (z * nm + y) * nm + x;
                    let w = if dec == 3 {
                        linear_response(nm, freq(x, nm), freq(y, nm), freq(z, nm))
                    } else if dec > 0 {
                        window(3, nm, freq(x, nm), freq(y, nm), freq(z, nm)).powi(dec)
                    } else {
                        1.0
                    };
                    dk[f] = if k2 <= 0.0 {
                        C::default()
                    } else if let Some(m) = &mg {
                        dk[f].scale(pref * m.ratio(k2.sqrt(), a_force) / (k2 * w))
                    } else {
                        dk[f].scale(pref / (k2 * w))
                    };
                }
            }
        }
        let scale = nm as f64 / self.boxl;
        for axis in 0..3 {
            w.copy_from_slice(&dk);
            for z in 0..nm {
                for y in 0..nm {
                    for x in 0..nm {
                        let f = (z * nm + y) * nm + x;
                        // g_k = i k (3/2) Om H0^2 delta_k / k^2
                        w[f] = w[f].times_i(kf * freq_odd([x, y, z][axis], nm));
                    }
                }
            }
            fft3(&mut w, nm, true, threads);
            let w = &w;
            let per = self.particles().div_ceil(threads);
            std::thread::scope(|s| {
                for (gc, xc) in self.g.chunks_mut(3 * per).zip(self.x.chunks(3 * per)) {
                    s.spawn(move || {
                        for (g, q) in gc.chunks_exact_mut(3).zip(xc.chunks_exact(3)) {
                            let q = [q[0] as f64, q[1] as f64, q[2] as f64];
                            // triangular-shaped-cloud interpolation, the same weights as the deposit
                            let (mut ix, mut wt) = ([[0usize; 3]; 3], [[0.0f64; 3]; 3]);
                            for j in 0..3 {
                                let u = q[j] * scale;
                                let i = u.round();
                                let d = u - i;
                                let i = i as i64;
                                for (c, o) in [-1i64, 0, 1].iter().enumerate() {
                                    ix[j][c] = (i + o).rem_euclid(nm as i64) as usize;
                                }
                                wt[j] = [0.5 * (0.5 - d) * (0.5 - d), 0.75 - d * d, 0.5 * (0.5 + d) * (0.5 + d)];
                            }
                            let mut acc = 0.0;
                            for c in 0..3 {
                                for b in 0..3 {
                                    let row = (ix[2][c] * nm + ix[1][b]) * nm;
                                    let wzy = wt[2][c] * wt[1][b];
                                    for a in 0..3 {
                                        acc += wzy * wt[0][a] * w[row + ix[0][a]].re;
                                    }
                                }
                            }
                            g[axis] = acc as f32;
                        }
                    });
                }
            });
        }
        self.buf = dk;
        self.buf2 = w;
    }

    fn kick(&mut self, a0: f64, a1: f64) {
        let bg = self.bg;
        let k = simpson(|a| 1.0 / (a * a * bg.h0 * bg.e(a)), a0, a1);
        for (p, g) in self.p.iter_mut().zip(&self.g) {
            *p = (*p as f64 + k * *g as f64) as f32;
        }
    }

    fn drift(&mut self, a0: f64, a1: f64) {
        let bg = self.bg;
        let d = simpson(|a| 1.0 / (a * a * a * bg.h0 * bg.e(a)), a0, a1);
        let boxl = self.boxl;
        for (x, p) in self.x.iter_mut().zip(&self.p) {
            *x = (*x as f64 + d * *p as f64).rem_euclid(boxl) as f32;
        }
    }

    /// One kick-drift-kick step to scale factor a1.
    pub fn step_to(&mut self, a1: f64) {
        if self.cola.is_some() {
            return self.cola_step(a1);
        }
        let a0 = self.a;
        assert!(a1 > a0);
        let mid = (a0 * a1).sqrt();
        self.kick(a0, mid);
        self.drift(a0, a1);
        // the force is for the positions at a1 (GR does not read self.a; G_eff(k, a) does)
        self.a = a1;
        self.compute_force();
        self.kick(mid, a1);
        if self.exchange.is_some() {
            self.exchange_step();
        }
    }

    /// `steps` steps uniform in ln a to a_end.
    pub fn run_to(&mut self, a_end: f64, steps: usize) {
        let r = (a_end / self.a).powf(1.0 / steps as f64);
        for i in 0..steps {
            let a1 = if i + 1 == steps { a_end } else { self.a * r };
            self.step_to(a1);
        }
    }

    /// Total momentum divided by the summed |momentum|, per axis.
    pub fn momentum_imbalance(&self) -> [f64; 3] {
        let (mut s, mut t) = ([0.0; 3], [0.0; 3]);
        for p in self.p.chunks_exact(3) {
            for j in 0..3 {
                s[j] += p[j] as f64;
                t[j] += (p[j] as f64).abs();
            }
        }
        [s[0] / t[0].max(1e-300), s[1] / t[1].max(1e-300), s[2] / t[2].max(1e-300)]
    }
}

/// Uniform vacuum-matter exchange (paper 3, reading B): matter appears (or disappears) uniformly in space, so the
/// comoving mass grows as target(a) while the clustered mass is untouched.
///
/// Weights are in units of one initial particle; the total comoving mass is m_init * sum(w) / N0 in units of
/// rho_m0 V (m_init = target(a_init)). After every step the total weight is brought to N0 target(a) / m_init:
/// - creation: ceil(dW) particles of weight dW / ceil(dW) at the next points of the R3 low-discrepancy sequence
///   (Roberts 2018), with the local mass-weighted momentum (mode 1, B1: created with the flow) or at rest (mode 2,
///   B2); for massless = true they get weight 0 (test 3: bookkeeping and injection without gravity);
/// - removal (target falling): the same mass per unit volume at the mesh resolution (TSC-smoothed density), capped
///   at the local mass; the shortfall (the misplaced mass) is taken from all particles in proportion to their weight
///   and summed in `misplaced`. Removed
///   matter leaves with the local velocity (momenta unchanged), in both modes.
/// The force is recomputed after a change. Not with COLA; not saved by checkpoints.
pub struct Exchange {
    pub mode: u8,
    pub target: Box<dyn Fn(f64) -> f64 + Send + Sync>,
    pub m_init: f64,
    pub n0: usize,
    pub massless: bool,
    /// next index of the R3 sequence
    pub seq: u64,
    /// intended total weight (differs from sum(w) only when massless)
    pub intended: f64,
    /// particles injected so far
    pub injected: usize,
    /// cumulative misplaced mass of capped removal, in units of rho_m0 V
    pub misplaced: f64,
    /// mesh for the B1 flow momentum (0: the force mesh); diagnostic of the smoothing of created velocities
    pub flow_nm: usize,
    /// created particles per unit of created weight (1: ceil(dW) particles); diagnostic of injection noise
    pub split: usize,
}

impl Exchange {
    pub fn new(mode: u8, target: Box<dyn Fn(f64) -> f64 + Send + Sync>, a_init: f64, n0: usize, massless: bool) -> Self {
        assert!((1..=3).contains(&mode), "mode 1 (B1), 2 (B2) or 3 (B1p)");
        let m_init = target(a_init);
        Exchange { mode, target, m_init, n0, massless, seq: 0, intended: n0 as f64, injected: 0, misplaced: 0.0, flow_nm: 0, split: 1 }
    }
}

/// R3 sequence point n in [0, 1)^3 (Roberts 2018: additive recurrence with powers of 1/phi_3, phi_3^4 = phi_3 + 1).
pub fn r3(n: u64) -> [f64; 3] {
    let g = 1.220_744_084_605_759_5_f64;
    let al = [1.0 / g, 1.0 / (g * g), 1.0 / (g * g * g)];
    let mut out = [0.0; 3];
    for j in 0..3 {
        out[j] = (0.5 + al[j] * n as f64).fract();
    }
    out
}

impl Pm {
    /// Switch on uniform exchange (see `Exchange`). Must be called at the start, before any step.
    pub fn set_exchange(&mut self, ex: Exchange) {
        assert!(self.cola.is_none(), "exchange is for plain PM");
        assert_eq!(ex.n0, self.particles());
        self.exchange = Some(ex);
        self.compute_force();
    }

    /// Bring the total weight to the target after a step (see `Exchange`).
    pub fn exchange_step(&mut self) {
        let mut ex = self.exchange.take().expect("exchange");
        let goal = ex.n0 as f64 * (ex.target)(self.a) / ex.m_init;
        let tol = 1e-12 * ex.n0 as f64;
        let changed = if ex.massless {
            let dw = goal - ex.intended;
            assert!(dw >= -tol, "massless exchange: creation only");
            if dw > tol {
                self.inject(&mut ex, dw, 0.0);
                ex.intended = goal;
                true
            } else {
                false
            }
        } else {
            if self.w.is_empty() {
                self.w = vec![1.0; self.particles()];
            }
            let cur: f64 = self.w.iter().map(|&v| v as f64).sum();
            let dw = goal - cur;
            if dw > tol && ex.mode == 3 {
                self.grow(&mut ex, dw);
            } else if dw > tol {
                let k = (dw * ex.split as f64).ceil();
                self.inject(&mut ex, dw, dw / k);
            } else if dw < -tol {
                self.remove(&mut ex, -dw);
            }
            ex.intended = goal;
            dw.abs() > tol
        };
        self.exchange = Some(ex);
        if changed {
            self.compute_force();
        }
    }

    fn inject(&mut self, ex: &mut Exchange, dw: f64, weight: f64) {
        let k = (dw * ex.split as f64).ceil() as usize;
        let boxl = self.boxl;
        let pos: Vec<[f64; 3]> = (0..k).map(|i| {
            let u = r3(ex.seq + i as u64);
            [u[0] * boxl, u[1] * boxl, u[2] * boxl]
        }).collect();
        ex.seq += k as u64;
        let mom = if ex.mode == 1 { self.flow_momentum(&pos, if ex.flow_nm > 0 { ex.flow_nm } else { self.nm }) } else { vec![[0.0; 3]; k] };
        if self.w.is_empty() {
            self.w = vec![1.0; self.particles()];
        }
        for (q, m) in pos.iter().zip(&mom) {
            for j in 0..3 {
                self.x.push((q[j].rem_euclid(boxl)) as f32);
                self.p.push(m[j] as f32);
                self.g.push(0.0);
            }
            self.w.push(weight as f32);
        }
        ex.injected += k;
    }

    /// Mass-weighted momentum at `pos`: TSC deposits of w p and w on the force mesh, TSC-interpolated, divided.
    /// Zero where there is no mass.
    fn flow_momentum(&self, pos: &[[f64; 3]], nm: usize) -> Vec<[f64; 3]> {
        let mut f = vec![[0.0f64; 4]; nm * nm * nm];
        let (w, p) = (&self.w, &self.p);
        deposit_with(&self.x, self.boxl, nm, 3, |ip, c, wt| {
            let m = wt * if w.is_empty() { 1.0 } else { w[ip] as f64 };
            for j in 0..3 {
                f[c][j] += m * p[3 * ip + j] as f64;
            }
            f[c][3] += m;
        });
        let xs: Vec<f32> = pos.iter().flat_map(|q| q.iter().map(|&v| v.rem_euclid(self.boxl) as f32)).collect();
        let mut out = vec![[0.0f64; 4]; pos.len()];
        deposit_with(&xs, self.boxl, nm, 3, |ip, c, wt| {
            for j in 0..4 {
                out[ip][j] += wt * f[c][j];
            }
        });
        out.iter().map(|o| if o[3] > 1e-12 { [o[0] / o[3], o[1] / o[3], o[2] / o[3]] } else { [0.0; 3] }).collect()
    }

    /// Remove weight `dw` uniformly per volume at the mesh resolution (paper 3 round 3): every mesh cell c loses
    /// r = dw / nm^3 of the weight that TSC attributes to it, so particle i loses the fraction
    /// r sum_c W_c(x_i) / rho_c of its weight (rho_c the TSC-deposited weight of cell c). Summed over particles this
    /// is exactly r per non-empty cell. Capped at 1; the shortfall of capped particles and of empty cells is taken
    /// from all particles in proportion to their weight, and both are summed in `misplaced`.
    /// (Rounds 1-2 used r / rho_i, rho_i the TSC-interpolated rho at the particle: at production amplitude only
    /// 69-82 % of a step was then uniform per volume, the rest proportional to weight. An NGP version, the first one,
    /// failed S2: at linear amplitude cells hold 0, 1 or 2 particles and per-cell removal followed the discreteness.)
    fn remove(&mut self, ex: &mut Exchange, dw: f64) {
        let (frac, empty, r) = self.per_volume_fraction(dw);
        let (mut removed, mut capped) = (0.0, 0.0);
        for (wi, &frac) in self.w.iter_mut().zip(&frac) {
            let old = *wi as f64;
            let cut = frac.min(1.0);
            if frac > 1.0 && old > 0.0 {
                capped += old * (frac.min(1e30) - 1.0);
            }
            removed += old * cut;
            *wi = (old * (1.0 - cut)) as f32;
        }
        let residual = dw - removed;
        let tot: f64 = self.w.iter().map(|&v| v as f64).sum();
        let s = (tot - residual) / tot;
        for wi in self.w.iter_mut() {
            *wi = (*wi as f64 * s) as f32;
        }
        ex.misplaced += (capped + empty * r).min(dw) * ex.m_init / ex.n0 as f64;
    }

    /// Fraction of its weight particle i must gain (or lose) so that every non-empty mesh cell c changes by
    /// r = dw / nm^3 of the weight TSC attributes to it: r sum_c W_c(x_i) / rho_c. Returns (fractions, empty cells, r).
    fn per_volume_fraction(&self, dw: f64) -> (Vec<f64>, f64, f64) {
        let nm = self.nm;
        let mut rho = vec![0.0f64; nm * nm * nm];
        let w = &self.w;
        deposit_with(&self.x, self.boxl, nm, 3, |ip, c, wt| rho[c] += wt * w[ip] as f64);
        let r = dw / (nm * nm * nm) as f64;
        let empty = rho.iter().filter(|&&v| v <= 0.0).count() as f64;
        let mut frac = vec![0.0f64; self.particles()];
        deposit_with(&self.x, self.boxl, nm, 3, |ip, c, wt| {
            if rho[c] > 0.0 {
                frac[ip] += wt * r / rho[c];
            }
        });
        (frac, empty, r)
    }

    /// B1p (mode 3, paper 3 PREDICTIONS_B1PRIME.md): add weight `dw` to the existing particles, uniformly per volume
    /// (the removal kernel with the sign reversed); particle number and momenta are unchanged. The share of empty cells
    /// cannot be placed locally: it goes to all particles in proportion to weight and is summed in `misplaced`.
    fn grow(&mut self, ex: &mut Exchange, dw: f64) {
        let (frac, _, _) = self.per_volume_fraction(dw);
        let mut placed = 0.0;
        for (wi, &frac) in self.w.iter_mut().zip(&frac) {
            let old = *wi as f64;
            placed += old * frac;
            *wi = (old * (1.0 + frac)) as f32;
        }
        let residual = dw - placed;
        let tot: f64 = self.w.iter().map(|&v| v as f64).sum();
        let goal = ex.n0 as f64 * (ex.target)(self.a) / ex.m_init;
        let s = goal / tot;
        for wi in self.w.iter_mut() {
            *wi = (*wi as f64 * s) as f32;
        }
        ex.misplaced += residual.max(0.0) * ex.m_init / ex.n0 as f64;
    }
}

/// The LPT trajectory of a COLA run: x_LPT(q, a) = q + D1(a) psi1(q) + D2(a) psi2(q) (psi2 empty for a Zel'dovich
/// start). Its momentum is p_LPT = a^2 H (f1 D1 psi1 + f2 D2 psi2).
pub struct Cola {
    pub psi1: Vec<f32>,
    pub psi2: Vec<f32>,
}

impl Pm {
    /// Particles started as `zeldovich` (lpt = 1) or `lpt2` (lpt = 2), set up for COLA stepping: the LPT displacements
    /// are kept (+12 or +24 bytes per particle) and the relative momentum starts at 0.
    #[allow(clippy::too_many_arguments)]
    pub fn cola_start(np: usize, nm: usize, boxl: f64, bg: Background, delta0: &[f64], a_init: f64, threads: usize, deconv: i32, lpt: u8) -> Self {
        assert!(bg.h0 > 0.0, "PM needs an expanding background");
        assert!(lpt == 1 || lpt == 2);
        let psi1 = zeldovich_displacement(delta0, np, boxl, threads);
        let psi2 = if lpt == 2 { crate::lpt2::second_order_displacement(delta0, np, boxl, threads) } else { Vec::new() };
        let len = np * np * np;
        let cola = Cola { psi1: psi1.iter().map(|&v| v as f32).collect(), psi2: psi2.iter().map(|&v| v as f32).collect() };
        let dq = boxl / np as f64;
        let mut pm = Pm::from_parts(np, nm, boxl, bg, a_init, vec![0.0; 3 * len], vec![0.0; 3 * len], vec![0.0; 3 * len], threads, deconv);
        let (d1, d2) = pm.lpt_growth(a_init);
        for f in 0..len {
            let q = [(f % np) as f64 * dq, ((f / np) % np) as f64 * dq, (f / (np * np)) as f64 * dq];
            for j in 0..3 {
                let s2 = if cola.psi2.is_empty() { 0.0 } else { d2.0 * cola.psi2[3 * f + j] as f64 };
                pm.x[3 * f + j] = (q[j] + d1.0 * cola.psi1[3 * f + j] as f64 + s2).rem_euclid(boxl) as f32;
            }
        }
        pm.cola = Some(cola);
        pm.compute_force();
        pm
    }

    /// ((D1, f1), (D2, f2)) of the LPT trajectory at a (D2 from the 2LPT growth ODE, LCDM).
    fn lpt_growth(&self, a: f64) -> ((f64, f64), (f64, f64)) {
        let d1 = (self.bg.growth(a), growth_rate(&self.bg, a));
        let two = self.cola.as_ref().is_none_or(|c| !c.psi2.is_empty());
        let d2 = if two && self.bg.ext.is_none() {
            let (_, _, d2, f2) = crate::lpt2::growth2(&self.bg, a);
            (d2, f2)
        } else {
            (0.0, 0.0)
        };
        (d1, d2)
    }

    /// p_LPT per particle at a, in f64 (3 per particle).
    fn p_lpt(&self, a: f64) -> Vec<f64> {
        let c = self.cola.as_ref().unwrap();
        let ((d1, f1), (d2, f2)) = self.lpt_growth(a);
        let h = a * a * self.bg.h0 * self.bg.e(a);
        let (c1, c2) = (h * f1 * d1, h * f2 * d2);
        (0..c.psi1.len()).map(|i| c1 * c.psi1[i] as f64 + if c.psi2.is_empty() { 0.0 } else { c2 * c.psi2[i] as f64 }).collect()
    }

    /// The momenta p = a^2 dx/dt (for COLA: the relative momentum plus p_LPT).
    pub fn momenta(&self) -> std::borrow::Cow<'_, [f32]> {
        if self.cola.is_none() {
            return std::borrow::Cow::Borrowed(&self.p);
        }
        let pl = self.p_lpt(self.a);
        std::borrow::Cow::Owned(self.p.iter().zip(pl).map(|(v, l)| (*v as f64 + l) as f32).collect())
    }

    /// The LPT force at a: g_LPT = a^2 H dp_LPT/da (central difference in a), 3 per particle.
    fn g_lpt(&self, a: f64) -> Vec<f64> {
        let e = 1e-4;
        let (lo, hi) = (self.p_lpt(a * (1.0 - e)), self.p_lpt(a * (1.0 + e)));
        let c = a * a * self.bg.h0 * self.bg.e(a) / (2.0 * a * e);
        lo.iter().zip(hi).map(|(l, h)| c * (h - l)).collect()
    }

    /// Kick of the relative momentum: v += [int da / (a^2 H)] (g - g_LPT), both at the time of the force (self.a), so
    /// in the linear regime (g = g_LPT) v stays 0 and the motion is the exact LPT one (Tassev et al. 2013, Sec. 3).
    fn cola_kick(&mut self, a0: f64, a1: f64) {
        let bg = self.bg;
        let k = simpson(|a| 1.0 / (a * a * bg.h0 * bg.e(a)), a0, a1);
        let gl = self.g_lpt(self.a);
        for (i, (p, g)) in self.p.iter_mut().zip(&self.g).enumerate() {
            *p = (*p as f64 + k * (*g as f64 - gl[i])) as f32;
        }
    }

    fn cola_drift(&mut self, a0: f64, a1: f64) {
        let bg = self.bg;
        let d = simpson(|a| 1.0 / (a * a * a * bg.h0 * bg.e(a)), a0, a1);
        let ((d10, _), (d20, _)) = self.lpt_growth(a0);
        let ((d11, _), (d21, _)) = self.lpt_growth(a1);
        let (dd1, dd2) = (d11 - d10, d21 - d20);
        let boxl = self.boxl;
        let c = self.cola.as_ref().unwrap();
        for (i, (x, p)) in self.x.iter_mut().zip(&self.p).enumerate() {
            let s2 = if c.psi2.is_empty() { 0.0 } else { dd2 * c.psi2[i] as f64 };
            *x = (*x as f64 + dd1 * c.psi1[i] as f64 + s2 + d * *p as f64).rem_euclid(boxl) as f32;
        }
    }

    /// One COLA kick-drift-kick step: the LPT part of the motion is exact, the residual is stepped as in the PM.
    fn cola_step(&mut self, a1: f64) {
        let a0 = self.a;
        assert!(a1 > a0);
        let mid = (a0 * a1).sqrt();
        self.cola_kick(a0, mid);
        self.cola_drift(a0, a1);
        self.a = a1;
        self.compute_force();
        self.cola_kick(mid, a1);
    }
}

/// PM steps uniform in ln a from a0 to a_end; j is the index of the step the particles are at.
pub struct PmSchedule {
    pub a0: f64,
    pub a_end: f64,
    pub steps: usize,
    pub j: usize,
}

impl PmSchedule {
    pub fn a(&self, j: usize) -> f64 {
        if j >= self.steps { self.a_end } else { self.a0 * (self.a_end / self.a0).powf(j as f64 / self.steps as f64) }
    }
}
