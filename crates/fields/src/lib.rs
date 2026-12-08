//! A phi^4 field on a periodic N^3 lattice with noise (overdamped Langevin dynamics), in which
//! every site crosses the transition at its own time, set by a smooth random landscape g(x):
//!
//!   d phi/dt = lap(phi) - eps_i(t) phi - phi^3 + noise,        <noise noise> = 2 T delta delta
//!   eps_i(t) = clamp( -(min(t, t_stop) - t0_i) / tau_Q, -1, +1 ),   t0_i = tau_Q * A * g_i
//!
//! Low points of g ("voids") cross first. The ramp stops at t_stop = tau_Q * A * c, so only sites
//! with g < c have crossed: the rest stay unbroken for ever, like the dense sheets and filaments
//! in the symmetron model (Llinares & Pogosian 2014). Lattice spacing 1, microscopic length and
//! time 1. Each z-plane has its own random stream, so results do not depend on the thread count.

pub mod fofr;
pub mod ndgp;
pub mod pm_coupling;
pub mod scalar;
pub mod strings;
pub mod symmetron;
pub use analysis::{basins, components, components_labelled, count_links, measure, neighbours, Outcome};
pub use gravity::{idx, rng};
use gravity::rng::Rng;

#[derive(Clone, Copy, Debug)]
pub struct Params {
    pub n: usize,
    pub dt: f64,
    pub temp: f64,
    pub threads: usize,
}

impl Params {
    pub fn check(&self) {
        assert!(self.n >= 4 && self.threads >= 1);
        assert!(self.dt < 1.0 / 6.0, "unstable: need dt < 1/6 in 3D with spacing 1");
    }
    pub fn len(&self) -> usize {
        self.n * self.n * self.n
    }
}

pub struct Field {
    pub p: Params,
    pub phi: Vec<f64>,
    scratch: Vec<f64>,
    rngs: Vec<Rng>,
}

impl Field {
    pub fn new(p: Params, seed: u64) -> Self {
        p.check();
        let rngs = (0..p.n).map(|z| Rng::new(seed.wrapping_mul(0x9E37_79B9).wrapping_add(z as u64 * 7919 + 1))).collect();
        Field { p, phi: vec![0.0; p.len()], scratch: vec![0.0; p.len()], rngs }
    }

    /// One Euler-Maruyama step. `eps_of(i)` gives eps at flat index i.
    pub fn step<F: Fn(usize) -> f64 + Sync>(&mut self, eps_of: F) {
        let (n, dt) = (self.p.n, self.p.dt);
        let amp = (2.0 * self.p.temp * dt).sqrt();
        let phi = &self.phi;
        let plane = n * n;
        let per = n.div_ceil(self.p.threads);
        std::thread::scope(|s| {
            for (chunk, rngs) in self.scratch.chunks_mut(per * plane).zip(self.rngs.chunks_mut(per)).enumerate().map(|(c, (a, b))| ((c, a), b)) {
                let (c, out) = chunk;
                let eps_of = &eps_of;
                s.spawn(move || {
                    for (dz, (pl, rng)) in out.chunks_mut(plane).zip(rngs.iter_mut()).enumerate() {
                        let z = c * per + dz;
                        let (zm, zp) = (if z == 0 { n - 1 } else { z - 1 }, if z == n - 1 { 0 } else { z + 1 });
                        for y in 0..n {
                            let (ym, yp) = (if y == 0 { n - 1 } else { y - 1 }, if y == n - 1 { 0 } else { y + 1 });
                            for x in 0..n {
                                let (xm, xp) = (if x == 0 { n - 1 } else { x - 1 }, if x == n - 1 { 0 } else { x + 1 });
                                let f = idx(n, x, y, z);
                                let c0 = phi[f];
                                let lap = phi[idx(n, xm, y, z)] + phi[idx(n, xp, y, z)] + phi[idx(n, x, ym, z)] + phi[idx(n, x, yp, z)]
                                    + phi[idx(n, x, y, zm)] + phi[idx(n, x, y, zp)] - 6.0 * c0;
                                let kick = if amp > 0.0 { amp * rng.gaussian() } else { 0.0 };
                                pl[y * n + x] = c0 + dt * (lap - eps_of(f) * c0 - c0 * c0 * c0) + kick;
                            }
                        }
                    }
                });
            }
        });
        std::mem::swap(&mut self.phi, &mut self.scratch);
    }
}

/// Smooth random landscape: zero mean, unit variance, correlation exp(-r^2 / (2 ell^2)).
/// White noise smoothed by a separable Gaussian kernel.
pub fn landscape(n: usize, ell: f64, seed: u64) -> Vec<f64> {
    let mut rng = Rng::new(seed ^ 0x5EED_1A5D_5CA9_E000);
    let mut g: Vec<f64> = (0..n * n * n).map(|_| rng.gaussian()).collect();
    let s = ell / 2f64.sqrt();
    let half = ((4.5 * s).ceil() as usize).min(n / 2 - 1);
    let kernel: Vec<f64> = (0..=2 * half).map(|j| (-((j as f64 - half as f64).powi(2)) / (2.0 * s * s)).exp()).collect();
    let mut tmp = vec![0.0; g.len()];
    for axis in 0..3 {
        let stride = [1, n, n * n][axis];
        for f in 0..g.len() {
            let c = (f / stride) % n;
            let base = f - c * stride;
            let mut acc = 0.0;
            for (j, k) in kernel.iter().enumerate() {
                acc += k * g[base + ((c + n + j - half) % n) * stride];
            }
            tmp[f] = acc;
        }
        std::mem::swap(&mut g, &mut tmp);
    }
    let mean = g.iter().sum::<f64>() / g.len() as f64;
    let sd = (g.iter().map(|v| (v - mean).powi(2)).sum::<f64>() / g.len() as f64).sqrt();
    g.iter().map(|v| (v - mean) / sd).collect()
}

/// Run one quench. `c` is the threshold in units of the landscape's standard deviation: sites with
/// g < c end up broken. `hold` is how long to wait after the ramp stops. "Deep" means eps < -deep.
pub fn run(p: Params, g: &[f64], tau_q: f64, amp: f64, c: f64, hold: f64, deep: f64, seed: u64) -> Outcome {
    run_multi(p, g, tau_q, amp, c, &[hold], deep, seed, None).pop().unwrap()
}

/// As `run`, but measures at each waiting time in `holds` (increasing) during one simulation.
/// With `save = Some(prefix)`, the field at each waiting time is written to
/// `<prefix>_h<hold>.i8`: one signed byte per site, value = round(100 * phi) clamped to +-127,
/// in lattice order (x fastest). Measurements can then be redefined without rerunning.
#[allow(clippy::too_many_arguments)]
pub fn run_multi(p: Params, g: &[f64], tau_q: f64, amp: f64, c: f64, holds: &[f64], deep: f64, seed: u64, save: Option<&str>) -> Vec<Outcome> {
    let n = p.n;
    assert!(!holds.is_empty() && holds.windows(2).all(|w| w[0] < w[1]), "holds must be increasing");
    let mut fld = Field::new(p, seed);
    let gmin = g.iter().cloned().fold(f64::INFINITY, f64::min);
    let t_stop = tau_q * amp * c;
    let t_start = tau_q * amp * gmin - tau_q; // every site at eps = +1
    let eps_at = |f: usize, t: f64| (-(t.min(t_stop) - tau_q * amp * g[f]) / tau_q).clamp(-1.0, 1.0);
    for _ in 0..(10.0 / p.dt) as usize {
        fld.step(|_| 1.0);
    }
    let mut t = t_start;
    let mut out = Vec::new();
    for &hold in holds {
        let steps = ((t_stop + hold - t) / p.dt).ceil().max(0.0) as usize;
        for _ in 0..steps {
            fld.step(|f| eps_at(f, t));
            t += p.dt;
        }
        let mut o = measure(n, g, &fld.phi, |f| eps_at(f, t_stop), deep);
        o.hold = hold;
        if let Some(prefix) = save {
            let bytes: Vec<u8> = fld.phi.iter().map(|v| (100.0 * v).round().clamp(-127.0, 127.0) as i8 as u8).collect();
            std::fs::write(format!("{prefix}_h{hold}.i8"), bytes).expect("write field");
        }
        out.push(o);
    }
    out
}

/// Write the landscape as little-endian f32, lattice order (x fastest).
pub fn save_landscape(path: &str, g: &[f64]) {
    let mut bytes = Vec::with_capacity(g.len() * 4);
    for v in g {
        bytes.extend_from_slice(&(*v as f32).to_le_bytes());
    }
    std::fs::write(path, bytes).expect("write landscape");
}
