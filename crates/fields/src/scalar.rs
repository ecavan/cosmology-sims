//! Screened scalar fields on a density grid: chameleon and dilaton, quasi-static (Newton-Gauss-Seidel relaxation of
//! lap(phi) = dV_eff/dphi) and dynamic (phi'' = lap(phi) - dV_eff/dphi - damping phi', leapfrog as the symmetron's).
//! Lattice spacing dx, periodic, flat index (z * n + y) * n + x. Units are the caller's: the models are written in the
//! form the cited papers give them, with the field equation lap(phi) = dV_eff/dphi(phi, rho).
//!
//! Chameleon (Khoury & Weltman 2004, PRD 69, 044026, eqs. 7-8): V = Lambda phi^-n (lam = M^(4+n)), coupling kappa =
//! beta / M_Pl taken to first order in beta phi / M_Pl (as in their eq. 23):  dV_eff/dphi = -n lam phi^-(n+1) + kappa rho.
//!   phi_min = (n lam / (kappa rho))^(1/(n+1)),  m^2 = n (n+1) lam phi_min^-(n+2).
//! Dilaton (Brax, van de Bruck, Davis & Shaw 2010, PRD 82, 063519, eq. 31; A = 1 + A2 dphi^2 / 2, eq. 29/33), in
//! dphi = phi - phi_0 and units where lambda^2 kappa_4^2 / 2 = s:
//!   dV_eff/dphi = s [ -Vc e^-dphi + (rho + 4 Vc e^-dphi) A2 dphi ],  minimum where A2 dphi (rho + 4 Vc e^-dphi) = Vc e^-dphi
//!   (their eq. 35), found by Newton's method.

use gravity::idx;

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum Model {
    Chameleon { n: f64, lam: f64, kappa: f64 },
    Dilaton { vc: f64, a2: f64, s: f64 },
    /// Hu-Sawicki f(R), n = 1, quasi-static, in phi = -f_R > 0 and rho = 1 + delta (see crate::fofr):
    /// lap phi = (a^2 / 3) [3 H0^2 (Om a^-3 rho + 4 (1 - Om)) - R0 (|f_R0| / phi)^(1/2)], R0 = 3 H0^2 (Om + 4 (1 - Om)).
    HuSawicki { a: f64, om: f64, fr0: f64, h0: f64 },
    /// A user model from tables: dV_eff/dphi = V'(phi) + A'(phi) rho (see CustomPot).
    Custom(&'static CustomPot),
}

/// A user potential and coupling, tabulated: V'(phi) and A'(phi) at increasing nodes phi (any spacing), so that
/// dV_eff/dphi = V'(phi) + A'(phi) rho. Interpolated with the 4-point Lagrange polynomial through the nearest nodes;
/// V'' and A'' are that polynomial's derivative. If phi[0] > 0 the field is kept positive (as the chameleon's).
#[derive(Debug, PartialEq)]
pub struct CustomPot {
    pub phi: Vec<f64>,
    pub dv: Vec<f64>,
    pub da: Vec<f64>,
}

impl CustomPot {
    /// Leaked so Model stays Copy (one table per field).
    // ponytail: leaked; an Arc if many models are made in one process
    pub fn leak(self) -> &'static CustomPot {
        assert!(self.phi.len() >= 4 && self.dv.len() == self.phi.len() && self.da.len() == self.phi.len(), "table shape");
        assert!(self.phi.windows(2).all(|w| w[1] > w[0]), "phi must increase");
        Box::leak(Box::new(self))
    }
    /// (V', V'', A', A'') at phi.
    #[inline]
    pub fn eval(&self, x: f64) -> (f64, f64, f64, f64) {
        let n = self.phi.len();
        let i = self.phi.partition_point(|&p| p <= x).clamp(2, n - 2) - 2;
        let p = &self.phi[i..i + 4];
        let (mut v, mut dv, mut a, mut da) = (0.0, 0.0, 0.0, 0.0);
        for j in 0..4 {
            // L_j(x) and L_j'(x)
            let (mut l, mut dl) = (1.0, 0.0);
            for m in 0..4 {
                if m != j {
                    let den = p[j] - p[m];
                    dl = dl * (x - p[m]) / den + l / den;
                    l *= (x - p[m]) / den;
                }
            }
            v += l * self.dv[i + j];
            dv += dl * self.dv[i + j];
            a += l * self.da[i + j];
            da += dl * self.da[i + j];
        }
        (v, dv, a, da)
    }
}

impl Model {
    /// dV_eff / dphi
    #[inline]
    pub fn dv(&self, phi: f64, rho: f64) -> f64 {
        match *self {
            Model::Chameleon { n, lam, kappa } => -n * lam * phi.powf(-(n + 1.0)) + kappa * rho,
            Model::Custom(t) => {
                let (v, _, a, _) = t.eval(phi);
                v + a * rho
            }
            Model::Dilaton { vc, a2, s } => {
                let e = vc * (-phi).exp();
                s * (-e + (rho + 4.0 * e) * a2 * phi)
            }
            Model::HuSawicki { a, om, fr0, h0 } => {
                let r0 = 3.0 * h0 * h0 * (om + 4.0 * (1.0 - om));
                a * a / 3.0 * (3.0 * h0 * h0 * (om / (a * a * a) * rho + 4.0 * (1.0 - om)) - r0 * (fr0 / phi).sqrt())
            }
        }
    }
    /// d^2 V_eff / dphi^2
    #[inline]
    pub fn d2v(&self, phi: f64, rho: f64) -> f64 {
        match *self {
            Model::Chameleon { n, lam, .. } => n * (n + 1.0) * lam * phi.powf(-(n + 2.0)),
            Model::Custom(t) => {
                let (_, v2, _, a2) = t.eval(phi);
                v2 + a2 * rho
            }
            Model::Dilaton { vc, a2, s } => {
                let e = vc * (-phi).exp();
                s * (e + a2 * (rho + 4.0 * e) - 4.0 * e * a2 * phi)
            }
            Model::HuSawicki { a, om, fr0, h0 } => {
                let r0 = 3.0 * h0 * h0 * (om + 4.0 * (1.0 - om));
                a * a / 3.0 * r0 * fr0.sqrt() * 0.5 * phi.powf(-1.5)
            }
        }
    }
    /// d(dV_eff/dphi) / d rho: the source strength of a density perturbation
    pub fn drho(&self, phi: f64) -> f64 {
        match *self {
            Model::Chameleon { kappa, .. } => kappa,
            Model::Custom(t) => t.eval(phi).2,
            Model::Dilaton { a2, s, .. } => s * a2 * phi,
            Model::HuSawicki { a, om, h0, .. } => h0 * h0 * om / a,
        }
    }
    /// Field value minimising V_eff at density rho.
    pub fn phi_min(&self, rho: f64) -> f64 {
        match *self {
            Model::Chameleon { n, lam, kappa } => (n * lam / (kappa * rho)).powf(1.0 / (n + 1.0)),
            Model::HuSawicki { a, om, fr0, h0 } => {
                let r0 = 3.0 * h0 * h0 * (om + 4.0 * (1.0 - om));
                let r = 3.0 * h0 * h0 * (om / (a * a * a) * rho + 4.0 * (1.0 - om));
                fr0 * (r0 / r) * (r0 / r)
            }
            Model::Dilaton { .. } | Model::Custom(_) => {
                // dv < 0 at lo and increasing: bracket [lo, hi] and safeguarded Newton (custom: within the table)
                let (mut lo, mut hi) = match self {
                    Model::Custom(t) => (t.phi[0], t.phi[t.phi.len() - 1]),
                    _ => (0.0f64, 1.0f64),
                };
                while self.dv(hi, rho) < 0.0 {
                    if matches!(self, Model::Custom(_)) {
                        return hi;
                    }
                    lo = hi;
                    hi *= 2.0;
                }
                let mut x = lo;
                for _ in 0..200 {
                    let f = self.dv(x, rho);
                    if f == 0.0 {
                        return x;
                    }
                    if f < 0.0 {
                        lo = x;
                    } else {
                        hi = x;
                    }
                    let mut nx = x - f / self.d2v(x, rho);
                    if !(nx > lo && nx < hi) {
                        nx = 0.5 * (lo + hi);
                    }
                    if (nx - x).abs() <= 1e-15 * nx.abs() {
                        return nx;
                    }
                    x = nx;
                }
                x
            }
        }
    }
    /// mass^2 of small fluctuations about phi_min(rho)
    pub fn mass2(&self, rho: f64) -> f64 {
        self.d2v(self.phi_min(rho), rho)
    }
    fn positive(&self) -> bool {
        match self {
            Model::Custom(t) => t.phi[0] > 0.0,
            _ => matches!(self, Model::Chameleon { .. } | Model::HuSawicki { .. }),
        }
    }
}

pub struct ScalarLattice {
    pub n: usize,
    pub dx: f64,
    pub model: Model,
    pub threads: usize,
    pub phi: Vec<f64>,
    /// phi' at the half step before the current time (dynamic mode)
    pub pi: Vec<f64>,
    scratch: Vec<f64>,
}

impl ScalarLattice {
    pub fn new(n: usize, dx: f64, model: Model, threads: usize) -> Self {
        let len = n * n * n;
        ScalarLattice { n, dx, model, threads: threads.max(1), phi: vec![0.0; len], pi: vec![0.0; len], scratch: vec![0.0; len] }
    }

    /// phi = phi_min(rho) site by site (the usual starting guess), pi = 0.
    pub fn init_min(&mut self, rho: &[f64]) {
        for (p, &r) in self.phi.iter_mut().zip(rho) {
            *p = self.model.phi_min(r);
        }
        self.pi.iter_mut().for_each(|v| *v = 0.0);
    }

    #[inline]
    fn lap_at(phi: &[f64], n: usize, x: usize, y: usize, z: usize) -> f64 {
        let (xm, xp) = (if x == 0 { n - 1 } else { x - 1 }, if x == n - 1 { 0 } else { x + 1 });
        let (ym, yp) = (if y == 0 { n - 1 } else { y - 1 }, if y == n - 1 { 0 } else { y + 1 });
        let (zm, zp) = (if z == 0 { n - 1 } else { z - 1 }, if z == n - 1 { 0 } else { z + 1 });
        phi[idx(n, xm, y, z)] + phi[idx(n, xp, y, z)] + phi[idx(n, x, ym, z)] + phi[idx(n, x, yp, z)] + phi[idx(n, x, y, zm)]
            + phi[idx(n, x, y, zp)]
            - 6.0 * phi[idx(n, x, y, z)]
    }

    /// Largest |lap(phi) - dV_eff/dphi| on the lattice.
    pub fn residual(&self, rho: &[f64]) -> f64 {
        let (n, inv) = (self.n, 1.0 / (self.dx * self.dx));
        let mut worst: f64 = 0.0;
        for z in 0..n {
            for y in 0..n {
                for x in 0..n {
                    let f = idx(n, x, y, z);
                    worst = worst.max((inv * Self::lap_at(&self.phi, n, x, y, z) - self.model.dv(self.phi[f], rho[f])).abs());
                }
            }
        }
        worst
    }

    /// One red-black Newton-Gauss-Seidel sweep of lap(phi) = dV_eff/dphi. Each colour: new values computed in parallel
    /// from the other colour (into scratch), then copied back, so the result does not depend on the thread count.
    pub fn sweep(&mut self, rho: &[f64]) {
        let (n, inv) = (self.n, 1.0 / (self.dx * self.dx));
        let model = self.model;
        let plane = n * n;
        let per = n.div_ceil(self.threads);
        for colour in 0..2usize {
            let phi = &self.phi;
            std::thread::scope(|s| {
                for (c, chunk) in self.scratch.chunks_mut(per * plane).enumerate() {
                    s.spawn(move || {
                        for (dz, pl) in chunk.chunks_mut(plane).enumerate() {
                            let z = c * per + dz;
                            for y in 0..n {
                                for x in 0..n {
                                    if (x + y + z) % 2 != colour {
                                        continue;
                                    }
                                    let f = idx(n, x, y, z);
                                    let p = phi[f];
                                    let res = inv * Self::lap_at(phi, n, x, y, z) - model.dv(p, rho[f]);
                                    let jac = -6.0 * inv - model.d2v(p, rho[f]);
                                    let mut q = p - res / jac;
                                    if model.positive() && q <= 0.0 {
                                        q = 0.5 * p;
                                    }
                                    pl[y * n + x] = q;
                                }
                            }
                        }
                    });
                }
            });
            for z in 0..n {
                for y in 0..n {
                    for x in 0..n {
                        if (x + y + z) % 2 == colour {
                            let f = idx(n, x, y, z);
                            self.phi[f] = self.scratch[f];
                        }
                    }
                }
            }
        }
    }

    /// Relax until the residual is below `tol` (checked every 10 sweeps) or `max_sweeps`; returns (sweeps, residual).
    pub fn relax(&mut self, rho: &[f64], tol: f64, max_sweeps: usize) -> (usize, f64) {
        let mut done = 0;
        loop {
            for _ in 0..10 {
                self.sweep(rho);
            }
            done += 10;
            let r = self.residual(rho);
            if r < tol || done >= max_sweeps {
                return (done, r);
            }
        }
    }

    /// Newton's method for lap(phi) = dV_eff/dphi: each step solves (-lap + V'') delta = lap(phi) - V' (symmetric
    /// positive definite where V'' > 0) by Jacobi-preconditioned conjugate gradients (threaded) to relative tolerance
    /// `cg_tol`, then phi += t delta with t <= 1 chosen so a chameleon-type field stays above a tenth of its old value.
    /// Stops when the residual (max norm) is below `tol`. Returns (Newton steps, total CG iterations, residual).
    pub fn newton_cg(&mut self, rho: &[f64], tol: f64, max_newton: usize, cg_tol: f64) -> (usize, usize, f64) {
        let (n, inv, threads) = (self.n, 1.0 / (self.dx * self.dx), self.threads);
        let len = n * n * n;
        let plane = n * n;
        let per = n.div_ceil(threads) * plane;
        let model = self.model;
        // out = -lap(v) + diag * v   (diag = None: out = lap(v))
        let apply = |v: &[f64], diag: Option<&[f64]>, out: &mut [f64]| {
            std::thread::scope(|s| {
                for (c, chunk) in out.chunks_mut(per).enumerate() {
                    s.spawn(move || {
                        for (o, val) in chunk.iter_mut().enumerate() {
                            let f = c * per + o;
                            let (x, y, z) = (f % n, (f / n) % n, f / plane);
                            let l = inv * Self::lap_at(v, n, x, y, z);
                            *val = match diag {
                                Some(d) => -l + d[f] * v[f],
                                None => l,
                            };
                        }
                    });
                }
            });
        };
        let dot = |a: &[f64], b: &[f64]| -> f64 {
            let parts: Vec<f64> = std::thread::scope(|s| {
                let hs: Vec<_> = a.chunks(per).zip(b.chunks(per)).map(|(x, y)| s.spawn(move || x.iter().zip(y).map(|(p, q)| p * q).sum::<f64>())).collect();
                hs.into_iter().map(|h| h.join().unwrap()).collect()
            });
            parts.iter().sum()
        };
        let mut r = vec![0.0; len];
        let (mut d, mut p, mut ap, mut res, mut diag, mut zv) =
            (vec![0.0; len], vec![0.0; len], vec![0.0; len], vec![0.0; len], vec![0.0; len], vec![0.0; len]);
        let mut cg_total = 0;
        for it in 0..max_newton {
            apply(&self.phi, None, &mut r);
            for f in 0..len {
                r[f] -= model.dv(self.phi[f], rho[f]);
                diag[f] = model.d2v(self.phi[f], rho[f]);
            }
            let rmax = r.iter().fold(0.0f64, |m, v| m.max(v.abs()));
            if rmax < tol {
                return (it, cg_total, rmax);
            }
            // PCG on A d = r, A = -lap + diag(V''), M = diag(6/dx^2 + V'')
            d.iter_mut().for_each(|v| *v = 0.0);
            res.copy_from_slice(&r);
            for f in 0..len {
                zv[f] = res[f] / (6.0 * inv + diag[f]);
            }
            p.copy_from_slice(&zv);
            let mut rz = dot(&res, &zv);
            let r0 = dot(&res, &res).sqrt();
            for _ in 0..10 * n {
                apply(&p, Some(&diag), &mut ap);
                let alpha = rz / dot(&p, &ap);
                std::thread::scope(|s| {
                    for ((dc, rc), (pc, ac)) in d.chunks_mut(per).zip(res.chunks_mut(per)).zip(p.chunks(per).zip(ap.chunks(per))) {
                        s.spawn(move || {
                            for i in 0..dc.len() {
                                dc[i] += alpha * pc[i];
                                rc[i] -= alpha * ac[i];
                            }
                        });
                    }
                });
                cg_total += 1;
                if dot(&res, &res).sqrt() <= cg_tol * r0 {
                    break;
                }
                for f in 0..len {
                    zv[f] = res[f] / (6.0 * inv + diag[f]);
                }
                let rz_new = dot(&res, &zv);
                let beta = rz_new / rz;
                rz = rz_new;
                std::thread::scope(|s| {
                    for (pc, zc) in p.chunks_mut(per).zip(zv.chunks(per)) {
                        s.spawn(move || {
                            for i in 0..pc.len() {
                                pc[i] = zc[i] + beta * pc[i];
                            }
                        });
                    }
                });
            }
            let mut t: f64 = 1.0;
            if model.positive() {
                for f in 0..len {
                    if d[f] < 0.0 {
                        t = t.min(0.9 * self.phi[f] / -d[f]);
                    }
                }
            }
            for f in 0..len {
                self.phi[f] += t * d[f];
            }
        }
        apply(&self.phi, None, &mut r);
        let rmax = (0..len).map(|f| (r[f] - model.dv(self.phi[f], rho[f])).abs()).fold(0.0f64, f64::max);
        (max_newton, cg_total, rmax)
    }

    /// One leapfrog step of phi'' = lap(phi) - dV_eff/dphi - damping phi' (damping = 2 H in an expanding box), with the
    /// friction term centred (as cosmo.rs for the symmetron).
    pub fn step(&mut self, rho: &[f64], dt: f64, damping: f64) {
        let (n, inv) = (self.n, 1.0 / (self.dx * self.dx));
        let model = self.model;
        let h = 0.5 * damping * dt;
        let (c1, c2) = ((1.0 - h) / (1.0 + h), dt / (1.0 + h));
        let plane = n * n;
        let per = n.div_ceil(self.threads);
        let phi = &self.phi;
        std::thread::scope(|s| {
            for (c, (chunk, pchunk)) in self.scratch.chunks_mut(per * plane).zip(self.pi.chunks_mut(per * plane)).enumerate() {
                s.spawn(move || {
                    for (dz, (pl, pp)) in chunk.chunks_mut(plane).zip(pchunk.chunks_mut(plane)).enumerate() {
                        let z = c * per + dz;
                        for y in 0..n {
                            for x in 0..n {
                                let f = idx(n, x, y, z);
                                let force = inv * Self::lap_at(phi, n, x, y, z) - model.dv(phi[f], rho[f]);
                                let v = c1 * pp[y * n + x] + c2 * force;
                                pp[y * n + x] = v;
                                let mut q = phi[f] + dt * v;
                                if model.positive() && q <= 0.0 {
                                    q = 0.5 * phi[f];
                                }
                                pl[y * n + x] = q;
                            }
                        }
                    }
                });
            }
        });
        std::mem::swap(&mut self.phi, &mut self.scratch);
    }
}
