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

use crate::cosmo::{Background, Symmetron};
use crate::fft::{fft3, freq, freq_odd, C};
use std::f64::consts::PI;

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
    /// mesh buffers of compute_force (density / potential in k-space, one force component), kept between steps
    buf: Vec<C>,
    buf2: Vec<C>,
    /// the symmetron fifth force on the particles (follow-up 20 rung B, off by default): None = gravity only
    pub fifth: Option<Fifth>,
}

/// Symmetron fifth force (Davis, Li, Mota & Winther 2012, arXiv:1108.3081, the particle equation of motion
/// dp/dt = -(1/a) grad Phi - (phi/M^2) grad phi, quasi-static: the phi-dot p term is dropped).
/// With chi = phi / phi_0 and beta = phi_0 M_pl / M^2, phi grad phi / M^2 = coef chi grad chi, where
/// coef = phi_0^2 / M^2 = beta^2 rho_SSB / (mu^2 M_pl^2) = 6 beta^2 Om (H0 L_C)^2 / a_*^3
/// (rho_SSB = mu^2 M^2 = 3 H0^2 M_pl^2 Om / a_*^3, mu^2 = 1 / (2 L_C^2)). In this module's units
/// (dp/da = g / (a^2 H), so dp/dt = g / a) the extra force is g5 = -a grad(Phi5), Phi5 = coef chi^2 / 2,
/// evaluated on the force mesh (which must be the field lattice) and added to the potential before the gradient.
pub struct Fifth {
    pub coef: f64,
    /// chi on the field lattice (= force mesh), copied from the field before every PM step
    pub chi: Vec<f32>,
    /// scale factor of the positions the force is computed for (set by step_to)
    pub a: f64,
}

impl Fifth {
    pub fn coef(beta: f64, om: f64, h0: f64, lc: f64, a_star: f64) -> f64 {
        6.0 * beta * beta * om * (h0 * lc).powi(2) / a_star.powi(3)
    }
}

/// Add the cloud-in-cell (order 2) or triangular-shaped-cloud (order 3) weights of every particle at `x` to
/// an n^3 grid through `add(cell, weight)`.
fn deposit_with<F: FnMut(usize, f64)>(x: &[f32], boxl: f64, n: usize, order: i32, mut add: F) {
    assert!(order == 2 || order == 3);
    let scale = n as f64 / boxl;
    let wrap = |i: i64| i.rem_euclid(n as i64) as usize;
    for q in x.chunks_exact(3) {
        let (mut i0, mut w) = ([0i64; 3], [[0.0f64; 3]; 3]);
        for j in 0..3 {
            let u = q[j] as f64 * scale;
            if order == 2 {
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
                    add((z * n + y) * n + wrap(i0[0] + a as i64), wzy * w[0][a]);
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
        assert!((0..=2).contains(&deconv), "deconv must be 0, 1 or 2");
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
        assert!((0..=2).contains(&deconv), "deconv must be 0, 1 or 2");
        assert!(x.len() == 3 * np * np * np && p.len() == x.len() && g.len() == x.len());
        Pm { np, nm, boxl, bg, a, x, p, g, threads, deconv, buf: Vec::new(), buf2: Vec::new(), fifth: None }
    }

    /// Free the mesh buffers (they are allocated again by the next force calculation).
    pub fn release_buffers(&mut self) {
        self.buf = Vec::new();
        self.buf2 = Vec::new();
    }

    pub fn particles(&self) -> usize {
        self.np * self.np * self.np
    }

    /// 1 + delta on an n^3 grid by cloud-in-cell (order 2) or triangular-shaped-cloud (order 3) assignment.
    pub fn deposit(&self, n: usize, order: i32) -> Vec<f64> {
        let mut grid = vec![0.0; n * n * n];
        deposit_with(&self.x, self.boxl, n, order, |i, w| grid[i] += w);
        let norm = (n as f64 / self.np as f64).powi(3);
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
        deposit_with(&self.x, self.boxl, n, 3, |i, w| dk[i].re += w);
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
        let pref = 1.5 * self.bg.om * self.bg.h0 * self.bg.h0;
        let len = nm * nm * nm;
        let (mut dk, mut w) = (std::mem::take(&mut self.buf), std::mem::take(&mut self.buf2));
        dk.clear();
        dk.resize(len, C::default());
        w.resize(len, C::default());
        deposit_with(&self.x, self.boxl, nm, 3, |i, wt| dk[i].re += wt);
        let norm = (nm as f64 / self.np as f64).powi(3);
        for v in dk.iter_mut() {
            *v = C::new(v.re * norm - 1.0, 0.0);
        }
        fft3(&mut dk, nm, false, threads);
        // Green's function 1 / k^2, divided by the assignment window `deconv` times. Dividing it out boosts the
        // modes near the mesh Nyquist frequency (up to ~3000x at the corner for deconv = 2).
        let dec = self.deconv;
        for z in 0..nm {
            for y in 0..nm {
                for x in 0..nm {
                    let k2 = kf * kf * (freq(x, nm).powi(2) + freq(y, nm).powi(2) + freq(z, nm).powi(2));
                    let f = (z * nm + y) * nm + x;
                    let w = if dec > 0 { window(3, nm, freq(x, nm), freq(y, nm), freq(z, nm)).powi(dec) } else { 1.0 };
                    dk[f] = if k2 > 0.0 { dk[f].scale(pref / (k2 * w)) } else { C::default() };
                }
            }
        }
        if let Some(f5) = &self.fifth {
            // dk holds -phi~ (g = grad of its transform); subtract a Phi5 (no assignment window: chi is on the nodes)
            assert_eq!(f5.chi.len(), len, "fifth force: the field lattice must be the force mesh");
            let mut q: Vec<C> = f5.chi.iter().map(|&c| C::new(0.5 * f5.coef * c as f64 * c as f64, 0.0)).collect();
            fft3(&mut q, nm, false, threads);
            for (d, v) in dk.iter_mut().zip(&q) {
                *d = C::new(d.re - f5.a * v.re, d.im - f5.a * v.im);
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
        let a0 = self.a;
        assert!(a1 > a0);
        let mid = (a0 * a1).sqrt();
        self.kick(a0, mid);
        self.drift(a0, a1);
        if let Some(f5) = self.fifth.as_mut() {
            f5.a = a1;
        }
        self.compute_force();
        self.kick(mid, a1);
        self.a = a1;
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

/// Power spectrum of a density contrast grid (values 1 + delta or delta; the mean is removed), in shells one
/// fundamental wide. `order` divides out the assignment window (0 = none). Returns (mean k, P(k), modes) per
/// shell; k in h/Mpc, P in (Mpc/h)^3.
pub fn power_spectrum(grid: &[f64], n: usize, boxl: f64, order: i32, threads: usize) -> Vec<(f64, f64, usize)> {
    let mean = grid.iter().sum::<f64>() / grid.len() as f64;
    let mut dk: Vec<C> = grid.iter().map(|&v| C::new(v - mean, 0.0)).collect();
    fft3(&mut dk, n, false, threads);
    let kf = 2.0 * PI / boxl;
    let bins = n / 2;
    let (mut sk, mut sp, mut cnt) = (vec![0.0; bins + 1], vec![0.0; bins + 1], vec![0usize; bins + 1]);
    let norm = boxl.powi(3) / (n as f64).powi(6);
    for z in 0..n {
        for y in 0..n {
            for x in 0..n {
                let (mx, my, mz) = (freq(x, n), freq(y, n), freq(z, n));
                let m = (mx * mx + my * my + mz * mz).sqrt();
                let b = m.round() as usize;
                if b == 0 || b > bins {
                    continue;
                }
                let w = if order > 0 { window(order, n, mx, my, mz).powi(2) } else { 1.0 };
                sk[b] += m * kf;
                sp[b] += dk[(z * n + y) * n + x].norm2() * norm / w;
                cnt[b] += 1;
            }
        }
    }
    (1..=bins).filter(|&b| cnt[b] > 0).map(|b| (sk[b] / cnt[b] as f64, sp[b] / cnt[b] as f64, cnt[b])).collect()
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

/// As Symmetron::run_to, advancing the particles whenever the field passes the end of the density bracket.
pub fn run_with_pm(s: &mut Symmetron, p: &mut Pm, sched: &mut PmSchedule, a_end: f64, refresh: usize, r_s: f64) {
    run_with_pm_hook(s, p, sched, a_end, refresh, r_s, 0, &mut |_, _, _, _| false);
}

/// As `run_with_pm`, starting with `k0` field steps already taken towards `a_end` (resume). After every
/// particle-mesh step, `hook(s, p, sched, k)` is called; the state then is complete (eps is about to be
/// recomputed), so it can be checkpointed. Returns true, and stops, as soon as the hook returns true.
#[allow(clippy::too_many_arguments)]
pub fn run_with_pm_hook(
    s: &mut Symmetron, p: &mut Pm, sched: &mut PmSchedule, a_end: f64, refresh: usize, r_s: f64, k0: usize,
    hook: &mut dyn FnMut(&Symmetron, &Pm, &PmSchedule, usize) -> bool,
) -> bool {
    let n = s.m.n;
    let mut scratch = Vec::new();
    let mut k = k0;
    let mut stale = true;
    // eps is not stored: it is evaluated from the bracket inside the field force, with the interpolation weight
    // frozen at the last refresh (the same values eps_into would have stored then)
    let mut a_ref = 0.0;
    while s.a < a_end {
        while sched.j < sched.steps && s.a > s.dens.as_ref().unwrap().a1 {
            sched.j += 1;
            if let Some(f5) = p.fifth.as_mut() {
                for (c, &v) in f5.chi.iter_mut().zip(&s.chi) {
                    *c = v as f32;
                }
            }
            p.step_to(sched.a(sched.j));
            let b = s.dens.as_mut().unwrap();
            // the older grid is no longer needed: overwrite it with the new density
            std::mem::swap(&mut b.d0, &mut b.d1);
            b.a0 = b.a1;
            p.density_into(n, r_s, &mut b.d1);
            b.a1 = p.a;
            stale = true;
            if hook(s, p, sched, k) {
                return true;
            }
        }
        let b = s.dens.take().unwrap();
        if stale || k % refresh == 0 {
            a_ref = s.a.min(b.a1);
            stale = false;
        }
        let (pref, wt, cap) = s.bracket_coeffs(&b, a_ref);
        s.step_with_by(|f| (pref * ((1.0 - wt) * b.d0[f] as f64 + wt * b.d1[f] as f64) - 1.0).clamp(-1.0, cap), &mut scratch);
        s.dens = Some(b);
        k += 1;
    }
    false
}
