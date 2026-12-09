//! Global cosmic strings: a complex scalar phi with V = (lambda / 4) (|phi|^2 - eta^2)^2 on a periodic n^3 lattice,
//!   phi'' + damping phi' = lap(phi) - (lambda / 2) (|phi|^2 - eta^2) phi,
//! leapfrog with the friction term centred (as the symmetron). Strings are found as plaquettes around which the phase
//! winds: the sum of the four phase differences, each wrapped into (-pi, pi], is 2 pi w with w = +-1 (or 0).
//! A straight static string is phi = eta f(r) e^{i theta} with f'' + f'/r - f/r^2 = m^2 (f^2 - 1) f, m^2 = lambda eta^2 / 2,
//! f(0) = 0, f(inf) = 1 (`radial_profile`, by shooting).

use gravity::idx;
use std::f64::consts::PI;

pub struct StringField {
    pub n: usize,
    pub dx: f64,
    pub lambda: f64,
    pub eta: f64,
    pub threads: usize,
    pub re: Vec<f64>,
    pub im: Vec<f64>,
    pub pre: Vec<f64>,
    pub pim: Vec<f64>,
}

/// A plaquette pierced by a string: `normal` axis (0 = x, 1 = y, 2 = z), lower corner (x, y, z), winding w.
#[derive(Clone, Copy, Debug, PartialEq, Eq, PartialOrd, Ord)]
pub struct Pierced {
    pub normal: u8,
    pub corner: (usize, usize, usize),
    pub w: i32,
}

#[inline]
fn wrap(d: f64) -> f64 {
    let mut d = d % (2.0 * PI);
    if d > PI {
        d -= 2.0 * PI;
    } else if d <= -PI {
        d += 2.0 * PI;
    }
    d
}

/// Winding of every plaquette of a phase field theta (n^3, flat index x fastest). With `periodic` false, only
/// plaquettes lying fully inside the grid are tested.
pub fn find_strings(theta: &[f64], n: usize, periodic: bool) -> Vec<Pierced> {
    let mut out = Vec::new();
    let top = if periodic { n } else { n - 1 };
    for z in 0..n {
        for y in 0..n {
            for x in 0..n {
                let c = [x, y, z];
                for normal in 0..3usize {
                    let (a, b) = ((normal + 1) % 3, (normal + 2) % 3);
                    if c[a] >= top || c[b] >= top {
                        continue;
                    }
                    let step = |p: [usize; 3], ax: usize| {
                        let mut q = p;
                        q[ax] = (q[ax] + 1) % n;
                        q
                    };
                    let p0 = c;
                    let p1 = step(p0, a);
                    let p2 = step(p1, b);
                    let p3 = step(p0, b);
                    let t = |p: [usize; 3]| theta[idx(n, p[0], p[1], p[2])];
                    let s = wrap(t(p1) - t(p0)) + wrap(t(p2) - t(p1)) + wrap(t(p3) - t(p2)) + wrap(t(p0) - t(p3));
                    let w = (s / (2.0 * PI)).round() as i32;
                    if w != 0 {
                        out.push(Pierced { normal: normal as u8, corner: (x, y, z), w });
                    }
                }
            }
        }
    }
    out
}

impl StringField {
    pub fn new(n: usize, dx: f64, lambda: f64, eta: f64, threads: usize) -> Self {
        let len = n * n * n;
        StringField { n, dx, lambda, eta, threads: threads.max(1), re: vec![0.0; len], im: vec![0.0; len], pre: vec![0.0; len], pim: vec![0.0; len] }
    }

    pub fn phase(&self) -> Vec<f64> {
        self.im.iter().zip(&self.re).map(|(i, r)| i.atan2(*r)).collect()
    }

    pub fn strings(&self) -> Vec<Pierced> {
        find_strings(&self.phase(), self.n, true)
    }

    /// One leapfrog step (dt < dx / sqrt(3) for stability).
    pub fn step(&mut self, dt: f64, damping: f64) {
        self.step_scaled(dt, damping, 1.0)
    }

    /// As `step`, with the potential force multiplied by `pot_scale`: a^2 for the radiation-era equation in conformal
    /// time, phi'' + 2 (a'/a) phi' = lap phi - a^2 (lambda / 2)(|phi|^2 - eta^2) phi (then damping = 2 / tau).
    pub fn step_scaled(&mut self, dt: f64, damping: f64, pot_scale: f64) {
        let (n, inv) = (self.n, 1.0 / (self.dx * self.dx));
        let k = 0.5 * self.lambda * pot_scale;
        let e2 = self.eta * self.eta;
        let h = 0.5 * damping * dt;
        let (c1, c2) = ((1.0 - h) / (1.0 + h), dt / (1.0 + h));
        let (re, im) = (&self.re, &self.im);
        let len = n * n * n;
        let mut fr = vec![0.0; len];
        let mut fi = vec![0.0; len];
        let plane = n * n;
        let per = n.div_ceil(self.threads);
        std::thread::scope(|s| {
            for (c, (ar, ai)) in fr.chunks_mut(per * plane).zip(fi.chunks_mut(per * plane)).enumerate() {
                s.spawn(move || {
                    for (dz, (pr, pi_)) in ar.chunks_mut(plane).zip(ai.chunks_mut(plane)).enumerate() {
                        let z = c * per + dz;
                        let (zm, zp) = (if z == 0 { n - 1 } else { z - 1 }, if z == n - 1 { 0 } else { z + 1 });
                        for y in 0..n {
                            let (ym, yp) = (if y == 0 { n - 1 } else { y - 1 }, if y == n - 1 { 0 } else { y + 1 });
                            for x in 0..n {
                                let (xm, xp) = (if x == 0 { n - 1 } else { x - 1 }, if x == n - 1 { 0 } else { x + 1 });
                                let f = idx(n, x, y, z);
                                let nb = [idx(n, xm, y, z), idx(n, xp, y, z), idx(n, x, ym, z), idx(n, x, yp, z), idx(n, x, y, zm), idx(n, x, y, zp)];
                                let (r0, i0) = (re[f], im[f]);
                                let lr = nb.iter().map(|&q| re[q]).sum::<f64>() - 6.0 * r0;
                                let li = nb.iter().map(|&q| im[q]).sum::<f64>() - 6.0 * i0;
                                let pot = k * (r0 * r0 + i0 * i0 - e2);
                                pr[y * n + x] = inv * lr - pot * r0;
                                pi_[y * n + x] = inv * li - pot * i0;
                            }
                        }
                    }
                });
            }
        });
        for f in 0..len {
            self.pre[f] = c1 * self.pre[f] + c2 * fr[f];
            self.pim[f] = c1 * self.pim[f] + c2 * fi[f];
            self.re[f] += dt * self.pre[f];
            self.im[f] += dt * self.pim[f];
        }
    }
}

/// Radial profile f(r) of a straight static global string, f'' + f'/r - f/r^2 = m^2 (f^2 - 1) f, by shooting on the
/// slope f'(0) (bisection to machine precision, RK4 with `steps` steps on [0, r_max]). Returns the profile on that grid;
/// past the point where the shot leaves the true solution (|f - 1| grows again) the values are not reliable, so use
/// r_max well inside where f is still converging (r_max ~ 8 / m is safe).
pub fn radial_profile(m: f64, r_max: f64, steps: usize) -> Vec<(f64, f64)> {
    let h = r_max / steps as f64;
    let rhs = |r: f64, y: [f64; 2]| [y[1], -y[1] / r + y[0] / (r * r) + m * m * (y[0] * y[0] - 1.0) * y[0]];
    let shoot = |a: f64, keep: bool| -> (i32, Vec<(f64, f64)>) {
        // series start: f = a r (1 - m^2 r^2 / 8 + ...), small r0
        let r0 = 1e-6 * r_max;
        let mut y = [a * r0, a];
        let mut r = r0;
        let mut out = Vec::new();
        for _ in 0..steps {
            let k1 = rhs(r, y);
            let k2 = rhs(r + 0.5 * h, [y[0] + 0.5 * h * k1[0], y[1] + 0.5 * h * k1[1]]);
            let k3 = rhs(r + 0.5 * h, [y[0] + 0.5 * h * k2[0], y[1] + 0.5 * h * k2[1]]);
            let k4 = rhs(r + h, [y[0] + h * k3[0], y[1] + h * k3[1]]);
            y = [y[0] + h / 6.0 * (k1[0] + 2.0 * k2[0] + 2.0 * k3[0] + k4[0]), y[1] + h / 6.0 * (k1[1] + 2.0 * k2[1] + 2.0 * k3[1] + k4[1])];
            r += h;
            if keep {
                out.push((r, y[0]));
            }
            if y[0] > 1.0 {
                return (1, out); // overshoot
            }
            if y[1] < 0.0 {
                return (-1, out); // turned back
            }
        }
        (0, out)
    };
    let (mut lo, mut hi) = (0.0, 10.0 * m);
    for _ in 0..200 {
        let mid = 0.5 * (lo + hi);
        match shoot(mid, false).0 {
            1 => hi = mid,
            _ => lo = mid,
        }
        if hi - lo <= f64::EPSILON * hi {
            break;
        }
    }
    shoot(0.5 * (lo + hi), true).1
}
