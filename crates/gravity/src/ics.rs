//! Gaussian linear density field today with the LCDM spectrum: a port of cosmology-research
//! p2-kibble-zurek/python/walls/make_density.py (566f633).
//!
//! P(k) = A k^ns T(k)^2, T = Eisenstein & Hu (1998) no-wiggle transfer function (eqs. 26, 28-31), A set so that
//! the top-hat rms at 8 Mpc/h is sigma8. White noise is drawn with numpy's default generator
//! (`np.random.default_rng(seed).standard_normal`: SeedSequence -> PCG64 -> ziggurat), reproduced here, so the
//! same seed gives the same field as the Python script. Optional Gaussian filter exp(-k^2 R^2 / 2).
//! Output: delta on the n^3 grid, flat index (z * n + y) * n + x, lengths in Mpc/h.

use crate::fft::{fft3, freq, C};
use std::f64::consts::PI;

#[derive(Clone, Copy, Debug)]
pub struct LinearSpectrum {
    pub om: f64,
    pub ob: f64,
    pub h: f64,
    pub ns: f64,
    pub sigma8: f64,
}

impl Default for LinearSpectrum {
    /// make_density.py defaults
    fn default() -> Self {
        LinearSpectrum { om: 0.315, ob: 0.049, h: 0.674, ns: 0.965, sigma8: 0.811 }
    }
}

/// Eisenstein & Hu 1998 no-wiggle transfer function, k in h/Mpc.
pub fn transfer_eh_nowiggle(k: f64, om: f64, ob: f64, h: f64) -> f64 {
    let tcmb = 2.7255;
    let (omh2, obh2, fb) = (om * h * h, ob * h * h, ob / om);
    let theta = tcmb / 2.7;
    let s = 44.5 * (9.83 / omh2).ln() / (1.0 + 10.0 * obh2.powf(0.75)).sqrt();
    let alpha = 1.0 - 0.328 * (431.0 * omh2).ln() * fb + 0.38 * (22.3 * omh2).ln() * fb * fb;
    let kmpc = k * h;
    let gamma = om * h * (alpha + (1.0 - alpha) / (1.0 + (0.43 * kmpc * s).powi(4)));
    let q = k * theta * theta / gamma;
    let l0 = (2.0 * std::f64::consts::E + 1.8 * q).ln();
    let c0 = 14.2 + 731.0 / (1.0 + 62.5 * q);
    l0 / (l0 + c0 * q * q)
}

impl LinearSpectrum {
    /// rms of the unnormalised spectrum in a top-hat sphere of radius r (Mpc/h), as make_density.sigma_r
    /// (4000 log-spaced k from 1e-4 to 1e2, trapezoid in ln k).
    pub fn sigma_r_unnorm(&self, r: f64) -> f64 {
        let m = 4000;
        let lk: Vec<f64> = (0..m).map(|i| -4.0 + 6.0 * i as f64 / (m - 1) as f64).collect();
        let f = |l: f64| {
            let k = 10f64.powf(l);
            let x = k * r;
            let w = 3.0 * (x.sin() - x * x.cos()) / x.powi(3);
            k.powi(3) * k.powf(self.ns) * transfer_eh_nowiggle(k, self.om, self.ob, self.h).powi(2) * w * w / (2.0 * PI * PI)
        };
        let ln10 = 10f64.ln();
        let mut s = 0.0;
        for i in 0..m - 1 {
            s += 0.5 * (f(lk[i]) + f(lk[i + 1])) * (lk[i + 1] - lk[i]) * ln10;
        }
        s.sqrt()
    }
    pub fn amplitude(&self) -> f64 {
        (self.sigma8 / self.sigma_r_unnorm(8.0)).powi(2)
    }
    /// P(k) in (Mpc/h)^3 for k in h/Mpc
    pub fn pk(&self, k: f64) -> f64 {
        if k > 0.0 { self.amplitude() * k.powf(self.ns) * transfer_eh_nowiggle(k, self.om, self.ob, self.h).powi(2) } else { 0.0 }
    }
}

/// The linear density contrast today on an n^3 grid of side `boxl` (Mpc/h), as make_density.make(n, box, seed,
/// smooth). Returns (delta, amplitude A).
pub fn linear_field(n: usize, boxl: f64, seed: u64, smooth: f64, spec: &LinearSpectrum, threads: usize) -> (Vec<f64>, f64) {
    let amp = spec.amplitude();
    let pk = |k: f64| amp * k.powf(spec.ns) * transfer_eh_nowiggle(k, spec.om, spec.ob, spec.h).powi(2);
    (linear_field_with(n, boxl, seed, smooth, pk, threads), amp)
}

/// As `linear_field`, with any spectrum: `pk(k)` in (Mpc/h)^3 for k > 0 in h/Mpc (the same white noise per seed).
pub fn linear_field_with<P: Fn(f64) -> f64>(n: usize, boxl: f64, seed: u64, smooth: f64, pk: P, threads: usize) -> Vec<f64> {
    linear_field_opts(n, boxl, seed, smooth, pk, threads, false)
}

/// As `linear_field_with`; `fixed` sets every Fourier mode of the white noise to its expected modulus sqrt(n^3), keeping
/// its phase, so each mode's power is the ensemble mean ("fixed" initial conditions, Angulo & Pontzen 2016, MNRAS 462,
/// L1, arXiv:1603.05253). The pair partner of a run is the same field with the sign flipped (all phases + pi).
pub fn linear_field_opts<P: Fn(f64) -> f64>(n: usize, boxl: f64, seed: u64, smooth: f64, pk: P, threads: usize, fixed: bool) -> Vec<f64> {
    linear_field_mode(n, boxl, seed, smooth, pk, threads, fixed, IcMode::Legacy)
}

/// How the white noise of the initial conditions is drawn.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum IcMode {
    /// Real-space white noise cell by cell (numpy's default_rng stream), then a Fourier transform: the field depends on
    /// n, so the same seed at two resolutions gives two different universes. Every result up to v2.1.4 used this.
    Legacy,
    /// Each Fourier mode drawn on its own from a counter-based generator keyed on (seed, kx, ky, kz) as signed
    /// integers (`fourier_noise`), so a mode's value does not depend on n: the same seed at two resolutions shares all
    /// modes below the coarser Nyquist frequency (as in N-GenIC and monofonIC).
    Fourier,
}

/// splitmix64 finaliser (Steele, Lea & Flood 2014): a bijective 64-bit mix.
#[inline]
fn mix64(mut z: u64) -> u64 {
    z = (z ^ (z >> 30)).wrapping_mul(0xbf58476d1ce4e5b9);
    z = (z ^ (z >> 27)).wrapping_mul(0x94d049bb133111eb);
    z ^ (z >> 31)
}

/// Unit complex Gaussian u(k) for the signed integer wavevector (kx, ky, kz) and seed: E|u|^2 = 1, real and imaginary
/// parts independent N(0, 1/2) (Box-Muller from two uniforms of a counter-based hash). Depends only on its arguments.
pub fn mode_noise(seed: u64, kx: i64, ky: i64, kz: i64) -> C {
    let mut h = mix64(seed ^ 0x6a09e667f3bcc909);
    for (v, c) in [(kx, 0x9e3779b97f4a7c15u64), (ky, 0xc2b2ae3d27d4eb4f), (kz, 0x165667b19e3779f9)] {
        h = mix64(h ^ (v as u64).wrapping_mul(c));
    }
    let (b1, b2) = (mix64(h ^ 0x243f6a8885a308d3), mix64(h ^ 0x13198a2e03707344));
    let u1 = ((b1 >> 11) as f64 + 0.5) * (1.0 / (1u64 << 53) as f64); // in (0, 1)
    let u2 = ((b2 >> 11) as f64 + 0.5) * (1.0 / (1u64 << 53) as f64);
    let r = (-u1.ln()).sqrt(); // sqrt(-2 ln u1) / sqrt(2)
    let t = 2.0 * PI * u2;
    C::new(r * t.cos(), r * t.sin())
}

/// Fourier-space white noise on the n^3 grid (layout as fft3's output): w_k = n^(3/2) u(k), the same per-mode variance
/// as the transform of unit real-space white noise. Hermitian: only the half kz > 0, or kz = 0 and ky > 0, or
/// kz = ky = 0 and kx > 0 is drawn, and w(-k) = conj w(k), so the field is real. The k = 0 mode and every mode with a
/// component on a Nyquist plane (|k_i| = n/2, which has no distinct partner -k on the grid) are set to zero.
pub fn fourier_noise(n: usize, seed: u64) -> Vec<C> {
    let amp = (n as f64).powf(1.5);
    let mut d = fourier_unit_noise(n, seed);
    d.iter_mut().for_each(|v| *v = v.scale(amp));
    d
}

/// The unit noise u(k) of `fourier_noise` (E|u|^2 = 1 on the drawn modes, zero on k = 0 and the Nyquist planes), before
/// the n^(3/2) scaling: the value at a mode is bitwise the same for every n.
pub fn fourier_unit_noise(n: usize, seed: u64) -> Vec<C> {
    assert!(n >= 2 && n % 2 == 0, "fourier_noise needs an even n");
    let half = (n / 2) as i64;
    let s = |i: usize| if (i as i64) <= half { i as i64 } else { i as i64 - n as i64 };
    let mut d = vec![C::default(); n * n * n];
    for z in 0..n {
        for y in 0..n {
            for x in 0..n {
                let (kx, ky, kz) = (s(x), s(y), s(z));
                if kx == half || ky == half || kz == half || (kx == 0 && ky == 0 && kz == 0) {
                    continue;
                }
                let upper = kz > 0 || (kz == 0 && (ky > 0 || (ky == 0 && kx > 0)));
                let u = if upper { mode_noise(seed, kx, ky, kz) } else { mode_noise(seed, -kx, -ky, -kz).conj() };
                d[(z * n + y) * n + x] = u;
            }
        }
    }
    d
}

/// As `linear_field_opts`, with the noise drawn per `mode` (`IcMode::Legacy` is `linear_field_opts` exactly).
#[allow(clippy::too_many_arguments)]
pub fn linear_field_mode<P: Fn(f64) -> f64>(n: usize, boxl: f64, seed: u64, smooth: f64, pk: P, threads: usize, fixed: bool,
                                           mode: IcMode) -> Vec<f64> {
    let mut d: Vec<C> = match mode {
        IcMode::Legacy => {
            let mut g = NumpyNormal::new(seed);
            let mut d: Vec<C> = (0..n * n * n).map(|_| C::new(g.standard_normal(), 0.0)).collect();
            fft3(&mut d, n, false, threads);
            d
        }
        IcMode::Fourier => fourier_noise(n, seed),
    };
    if fixed {
        let m = ((n * n * n) as f64).sqrt();
        for v in d.iter_mut() {
            let a = (v.re * v.re + v.im * v.im).sqrt();
            if a > 0.0 {
                *v = v.scale(m / a);
            }
        }
    }
    let kf = 2.0 * PI / boxl;
    let vol = (n as f64).powi(3) / boxl.powi(3);
    for z in 0..n {
        for y in 0..n {
            for x in 0..n {
                let (kx, ky, kz) = (freq(x, n) * kf, freq(y, n) * kf, freq(z, n) * kf);
                let k = (kx * kx + ky * ky + kz * kz).sqrt();
                let p = if k > 0.0 { pk(k) } else { 0.0 };
                let f = (z * n + y) * n + x;
                d[f] = d[f].scale((p * vol).sqrt() * (-0.5 * (k * smooth).powi(2)).exp());
            }
        }
    }
    fft3(&mut d, n, true, threads);
    d.iter().map(|c| c.re).collect()
}

/// A tabulated P(k) (k in h/Mpc increasing, P in (Mpc/h)^3, e.g. CAMB or CLASS output), interpolated linearly in
/// (ln k, ln P). Outside the table the end slopes are continued (power laws).
#[derive(Clone, Debug)]
pub struct TabulatedPk {
    lk: Vec<f64>,
    lp: Vec<f64>,
}

impl TabulatedPk {
    pub fn new(k: &[f64], p: &[f64]) -> Result<Self, String> {
        if k.len() != p.len() || k.len() < 2 {
            return Err("need at least two (k, P) points of equal length".into());
        }
        if k.windows(2).any(|w| !(w[1] > w[0])) || k[0] <= 0.0 || p.iter().any(|v| !(*v > 0.0)) {
            return Err("k must be positive and increasing, P positive".into());
        }
        Ok(TabulatedPk { lk: k.iter().map(|v| v.ln()).collect(), lp: p.iter().map(|v| v.ln()).collect() })
    }
    pub fn pk(&self, k: f64) -> f64 {
        let x = k.ln();
        let n = self.lk.len();
        let i = match self.lk.binary_search_by(|v| v.partial_cmp(&x).unwrap()) {
            Ok(i) => return self.lp[i].exp(),
            Err(i) => i.clamp(1, n - 1),
        };
        let (x0, x1, y0, y1) = (self.lk[i - 1], self.lk[i], self.lp[i - 1], self.lp[i]);
        (y0 + (y1 - y0) * (x - x0) / (x1 - x0)).exp()
    }
}

/// numpy's `default_rng(seed).standard_normal()`: SeedSequence(seed) -> PCG64 (XSL-RR 128/64) -> ziggurat
/// (numpy/random/src/distributions/distributions.c, random_standard_normal).
pub struct NumpyNormal {
    state: u128,
    inc: u128,
    ki: [u64; 256],
    wi: [f64; 256],
    fi: [f64; 256],
}

const PCG_MULT: u128 = (2549297995355413924u128 << 64) | 4865540595714422341u128;
const ZIG_R: f64 = 3.654_152_885_361_008_8;

/// numpy SeedSequence(entropy = seed).generate_state(4, uint64), pool size 4, no spawn key.
fn seed_sequence_state(seed: u64) -> [u64; 4] {
    const INIT_A: u32 = 0x43b0_d7e5;
    const MULT_A: u32 = 0x931e_8875;
    const INIT_B: u32 = 0x8b51_f9dd;
    const MULT_B: u32 = 0x58f3_8ded;
    const MIX_L: u32 = 0xca01_f9dd;
    const MIX_R: u32 = 0x4973_f715;
    let mut entropy = vec![];
    let mut s = seed;
    loop {
        entropy.push(s as u32);
        s >>= 32;
        if s == 0 {
            break;
        }
    }
    let mut hc = INIT_A;
    let hashmix = |v: u32, hc: &mut u32| {
        let mut v = v ^ *hc;
        *hc = hc.wrapping_mul(MULT_A);
        v = v.wrapping_mul(*hc);
        v ^ (v >> 16)
    };
    let mix = |x: u32, y: u32| {
        let r = MIX_L.wrapping_mul(x).wrapping_sub(MIX_R.wrapping_mul(y));
        r ^ (r >> 16)
    };
    let mut pool = [0u32; 4];
    for i in 0..4 {
        pool[i] = hashmix(if i < entropy.len() { entropy[i] } else { 0 }, &mut hc);
    }
    for src in 0..4 {
        for dst in 0..4 {
            if src != dst {
                let h = hashmix(pool[src], &mut hc);
                pool[dst] = mix(pool[dst], h);
            }
        }
    }
    for &e in entropy.iter().skip(4) {
        for dst in 0..4 {
            let h = hashmix(e, &mut hc);
            pool[dst] = mix(pool[dst], h);
        }
    }
    let mut hb = INIT_B;
    let mut words = [0u32; 8];
    for (i, w) in words.iter_mut().enumerate() {
        let mut v = pool[i % 4] ^ hb;
        hb = hb.wrapping_mul(MULT_B);
        v = v.wrapping_mul(hb);
        *w = v ^ (v >> 16);
    }
    let mut out = [0u64; 4];
    for i in 0..4 {
        out[i] = words[2 * i] as u64 | (words[2 * i + 1] as u64) << 32;
    }
    out
}

impl NumpyNormal {
    pub fn new(seed: u64) -> Self {
        let v = seed_sequence_state(seed);
        let initstate = (v[0] as u128) << 64 | v[1] as u128;
        let initseq = (v[2] as u128) << 64 | v[3] as u128;
        let mut g = NumpyNormal { state: 0, inc: (initseq << 1) | 1, ki: [0; 256], wi: [0.0; 256], fi: [0.0; 256] };
        g.step();
        g.state = g.state.wrapping_add(initstate);
        g.step();
        g.tables();
        g
    }
    fn step(&mut self) {
        self.state = self.state.wrapping_mul(PCG_MULT).wrapping_add(self.inc);
    }
    pub fn next_u64(&mut self) -> u64 {
        self.step();
        let s = self.state;
        ((s >> 64) as u64 ^ s as u64).rotate_right((s >> 122) as u32)
    }
    pub fn next_double(&mut self) -> f64 {
        (self.next_u64() >> 11) as f64 * (1.0 / 9007199254740992.0)
    }
    /// Ziggurat tables (256 layers, 52-bit), generated as numpy's ziggurat_constants.h were.
    fn tables(&mut self) {
        let m1 = 4503599627370496.0; // 2^52
        let v = 0.00492867323399;
        let mut dn = ZIG_R;
        let mut tn = dn;
        let q = v / (-0.5 * dn * dn).exp();
        self.ki[0] = ((dn / q) * m1) as u64;
        self.ki[1] = 0;
        self.wi[0] = q / m1;
        self.wi[255] = dn / m1;
        self.fi[0] = 1.0;
        self.fi[255] = (-0.5 * dn * dn).exp();
        for i in (1..=254).rev() {
            dn = (-2.0 * (v / dn + (-0.5 * dn * dn).exp()).ln()).sqrt();
            self.ki[i + 1] = ((dn / tn) * m1) as u64;
            tn = dn;
            self.fi[i] = (-0.5 * dn * dn).exp();
            self.wi[i] = dn / m1;
        }
    }
    pub fn standard_normal(&mut self) -> f64 {
        loop {
            let mut r = self.next_u64();
            let idx = (r & 0xff) as usize;
            r >>= 8;
            let sign = r & 1;
            let rabs = (r >> 1) & 0x000f_ffff_ffff_ffff;
            let mut x = rabs as f64 * self.wi[idx];
            if sign == 1 {
                x = -x;
            }
            if rabs < self.ki[idx] {
                return x;
            }
            if idx == 0 {
                loop {
                    let xx = -(1.0 / ZIG_R) * (-self.next_double()).ln_1p();
                    let yy = -(-self.next_double()).ln_1p();
                    if yy + yy > xx * xx {
                        return if (rabs >> 8) & 1 == 1 { -(ZIG_R + xx) } else { ZIG_R + xx };
                    }
                }
            } else if (self.fi[idx - 1] - self.fi[idx]) * self.next_double() + self.fi[idx] < (-0.5 * x * x).exp() {
                return x;
            }
        }
    }
}
