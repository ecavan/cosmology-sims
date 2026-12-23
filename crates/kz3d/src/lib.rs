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

pub mod checkpoint;
pub mod cosmo;
pub mod fft;
pub mod pm;
pub mod rng;
use rng::Rng;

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

#[inline]
pub fn idx(n: usize, x: usize, y: usize, z: usize) -> usize {
    (z * n + y) * n + x
}

/// The six neighbours of a flat index on the periodic lattice.
#[inline]
pub fn neighbours(n: usize, f: usize) -> [usize; 6] {
    let (x, y, z) = (f % n, (f / n) % n, f / (n * n));
    let (xm, xp) = (if x == 0 { n - 1 } else { x - 1 }, if x == n - 1 { 0 } else { x + 1 });
    let (ym, yp) = (if y == 0 { n - 1 } else { y - 1 }, if y == n - 1 { 0 } else { y + 1 });
    let (zm, zp) = (if z == 0 { n - 1 } else { z - 1 }, if z == n - 1 { 0 } else { z + 1 });
    [idx(n, xm, y, z), idx(n, xp, y, z), idx(n, x, ym, z), idx(n, x, yp, z), idx(n, x, y, zm), idx(n, x, y, zp)]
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

/// Watershed basins of the landscape: every site slides to its lowest neighbour until it reaches
/// a local minimum. Returns (basin label per site, number of basins = number of local minima).
pub fn basins(n: usize, g: &[f64]) -> (Vec<u32>, usize) {
    let len = g.len();
    let down: Vec<usize> = (0..len)
        .map(|f| {
            let mut best = f;
            for nb in neighbours(n, f) {
                if g[nb] < g[best] {
                    best = nb;
                }
            }
            best
        })
        .collect();
    let mut label = vec![u32::MAX; len];
    let mut count = 0u32;
    let mut path = Vec::new();
    for f in 0..len {
        if label[f] != u32::MAX {
            continue;
        }
        path.clear();
        let mut cur = f;
        while label[cur] == u32::MAX && down[cur] != cur {
            path.push(cur);
            cur = down[cur];
        }
        if label[cur] == u32::MAX {
            label[cur] = count;
            count += 1;
        }
        let l = label[cur];
        for &q in &path {
            label[q] = l;
        }
    }
    (label, count as usize)
}

/// Connected components (6-neighbour) of the sites where `key(i)` is Some, joining neighbours with
/// equal keys. Returns the component sizes.
pub fn components<K: PartialEq + Copy, F: Fn(usize) -> Option<K>>(n: usize, key: F) -> Vec<usize> {
    let len = n * n * n;
    let mut seen = vec![false; len];
    let mut sizes = Vec::new();
    let mut stack = Vec::new();
    for f in 0..len {
        if seen[f] {
            continue;
        }
        let Some(k) = key(f) else { continue };
        seen[f] = true;
        stack.push(f);
        let mut size = 0;
        while let Some(c) = stack.pop() {
            size += 1;
            for nb in neighbours(n, c) {
                if !seen[nb] && key(nb) == Some(k) {
                    seen[nb] = true;
                    stack.push(nb);
                }
            }
        }
        sizes.push(size);
    }
    sizes
}

/// Like `components`, but also returns a label per site (u32::MAX where the key is None).
pub fn components_labelled<K: PartialEq + Copy, F: Fn(usize) -> Option<K>>(n: usize, key: F) -> (Vec<u32>, Vec<usize>) {
    let len = n * n * n;
    let mut label = vec![u32::MAX; len];
    let mut sizes = Vec::new();
    let mut stack = Vec::new();
    for f in 0..len {
        if label[f] != u32::MAX {
            continue;
        }
        let Some(k) = key(f) else { continue };
        let id = sizes.len() as u32;
        label[f] = id;
        stack.push(f);
        let mut size = 0;
        while let Some(c) = stack.pop() {
            size += 1;
            for nb in neighbours(n, c) {
                if label[nb] == u32::MAX && key(nb) == Some(k) {
                    label[nb] = id;
                    stack.push(nb);
                }
            }
        }
        sizes.push(size);
    }
    (label, sizes)
}

/// Number of nearest-neighbour links (each counted once) whose two ends are both in the mask and
/// for which `differ(a, b)` is true.
pub fn count_links<M: Fn(usize) -> bool, D: Fn(usize, usize) -> bool>(n: usize, mask: M, differ: D) -> usize {
    let mut c = 0;
    for f in 0..n * n * n {
        if !mask(f) {
            continue;
        }
        let nb = neighbours(n, f);
        for &q in &[nb[1], nb[3], nb[5]] {
            if mask(q) && differ(f, q) {
                c += 1;
            }
        }
    }
    c
}

#[derive(Clone, Debug)]
pub struct Outcome {
    pub broken_frac: f64,
    /// local minima of the landscape lying below the threshold: the independent "choices"
    pub minima_below: usize,
    /// connected pieces of the deep broken region ("isolated voids"), and the largest one's share of it
    pub void_pieces: usize,
    pub largest_piece_frac: f64,
    /// links between different basins inside the deep broken region. Prediction for walls: half of this.
    pub basin_links: usize,
    /// measured: links inside the deep broken region across which the field changes sign
    pub wall_links: usize,
    /// same-sign connected domains inside the deep broken region (size >= 8)
    pub domains: usize,
    /// waiting time after the ramp stopped, at which this was measured
    pub hold: f64,
    /// void pieces (size >= 8) in which the field has actually settled into a valley:
    /// mean phi^2 over the piece exceeds a quarter of its equilibrium value, mean(-eps)
    pub pieces_condensed: usize,
    /// sign-change links counted only inside condensed pieces (excludes noise in voids too small to condense)
    pub wall_links_condensed: usize,
    /// same-sign domains (size >= 8) inside condensed pieces
    pub domains_condensed: usize,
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

pub fn measure<E: Fn(usize) -> f64>(n: usize, g: &[f64], phi: &[f64], eps_final: E, deep: f64) -> Outcome {
    let len = g.len();
    let (label, _) = basins(n, g);
    let is_deep = |f: usize| eps_final(f) < -deep;
    let broken = (0..len).filter(|&f| eps_final(f) < 0.0).count();
    let minima_below = (0..len).filter(|&f| is_deep(f) && neighbours(n, f).iter().all(|&q| g[q] >= g[f])).count();
    let (piece_of, pieces) = components_labelled(n, |f| if is_deep(f) { Some(0u8) } else { None });
    let deep_total: usize = pieces.iter().sum();
    // which pieces have condensed?
    let (mut s_phi2, mut s_eps) = (vec![0.0f64; pieces.len()], vec![0.0f64; pieces.len()]);
    for f in 0..len {
        let l = piece_of[f];
        if l != u32::MAX {
            s_phi2[l as usize] += phi[f] * phi[f];
            s_eps[l as usize] += -eps_final(f);
        }
    }
    let condensed: Vec<bool> = (0..pieces.len()).map(|i| s_phi2[i] > 0.25 * s_eps[i]).collect();
    let in_condensed = |f: usize| piece_of[f] != u32::MAX && condensed[piece_of[f] as usize];
    let wall_links_condensed = count_links(n, in_condensed, |a, b| (phi[a] >= 0.0) != (phi[b] >= 0.0));
    let doms_c = components(n, |f| if in_condensed(f) { Some(phi[f] >= 0.0) } else { None });
    let basin_links = count_links(n, is_deep, |a, b| label[a] != label[b]);
    let wall_links = count_links(n, is_deep, |a, b| (phi[a] >= 0.0) != (phi[b] >= 0.0));
    let doms = components(n, |f| if is_deep(f) { Some(phi[f] >= 0.0) } else { None });
    Outcome {
        broken_frac: broken as f64 / len as f64,
        minima_below,
        void_pieces: pieces.iter().filter(|&&s| s >= 8).count(),
        largest_piece_frac: pieces.iter().cloned().max().unwrap_or(0) as f64 / deep_total.max(1) as f64,
        basin_links,
        wall_links,
        domains: doms.iter().filter(|&&s| s >= 8).count(),
        hold: f64::NAN,
        pieces_condensed: (0..pieces.len()).filter(|&i| pieces[i] >= 8 && condensed[i]).count(),
        wall_links_condensed,
        domains_condensed: doms_c.iter().filter(|&&s| s >= 8).count(),
    }
}
