//! Complex FFT on a periodic n^3 grid, n a power of two. No external crates.
//!
//! Layout: flat index (z * n + y) * n + x, as everywhere in this crate. Forward transform:
//! F_k = sum_x f_x exp(-2 pi i k.x / n), no normalisation. Inverse: f_x = n^-3 sum_k F_k exp(+2 pi i k.x / n).
//! Threads split the grid into disjoint sets of lines, so the result does not depend on the thread count.

#[derive(Clone, Copy, Debug, PartialEq, Default)]
pub struct C {
    pub re: f64,
    pub im: f64,
}

impl C {
    #[inline]
    pub fn new(re: f64, im: f64) -> Self {
        C { re, im }
    }
    #[inline]
    pub fn norm2(self) -> f64 {
        self.re * self.re + self.im * self.im
    }
    #[inline]
    pub fn scale(self, s: f64) -> Self {
        C::new(self.re * s, self.im * s)
    }
    #[inline]
    pub fn conj(self) -> Self {
        C::new(self.re, -self.im)
    }
    /// multiply by i * s
    #[inline]
    pub fn times_i(self, s: f64) -> Self {
        C::new(-self.im * s, self.re * s)
    }
}

#[inline]
fn mul(a: C, b: C) -> C {
    C::new(a.re * b.re - a.im * b.im, a.re * b.im + a.im * b.re)
}

/// Twiddle factors and bit-reversal table for one length.
pub struct Plan {
    pub n: usize,
    rev: Vec<u32>,
    /// exp(-2 pi i j / n), j < n / 2
    tw: Vec<C>,
}

impl Plan {
    pub fn new(n: usize) -> Self {
        assert!(n.is_power_of_two() && n >= 2, "FFT length must be a power of two, got {n}");
        let bits = n.trailing_zeros();
        let rev = (0..n as u32).map(|i| i.reverse_bits() >> (32 - bits)).collect();
        let tw = (0..n / 2).map(|j| {
            let t = -2.0 * std::f64::consts::PI * j as f64 / n as f64;
            C::new(t.cos(), t.sin())
        }).collect();
        Plan { n, rev, tw }
    }

    /// In-place transform of one line. `inverse` conjugates the twiddles; no normalisation here.
    pub fn line(&self, a: &mut [C], inverse: bool) {
        let n = self.n;
        debug_assert_eq!(a.len(), n);
        for i in 0..n {
            let j = self.rev[i] as usize;
            if i < j {
                a.swap(i, j);
            }
        }
        let mut len = 2;
        while len <= n {
            let (half, stride) = (len / 2, n / len);
            for start in (0..n).step_by(len) {
                for j in 0..half {
                    let mut w = self.tw[j * stride];
                    if inverse {
                        w.im = -w.im;
                    }
                    let (u, v) = (a[start + j], mul(a[start + j + half], w));
                    a[start + j] = C::new(u.re + v.re, u.im + v.im);
                    a[start + j + half] = C::new(u.re - v.re, u.im - v.im);
                }
            }
            len *= 2;
        }
    }
}

/// Raw pointer that threads may share. Every use below gives each thread a disjoint set of indices.
#[derive(Clone, Copy)]
struct Shared(*mut C);
unsafe impl Send for Shared {}
unsafe impl Sync for Shared {}

/// In-place 3D transform of an n^3 grid.
pub fn fft3(a: &mut [C], n: usize, inverse: bool, threads: usize) {
    assert_eq!(a.len(), n * n * n);
    let plan = Plan::new(n);
    let plan = &plan;
    let threads = threads.max(1);
    // x: contiguous lines
    let per = (n * n).div_ceil(threads) * n;
    std::thread::scope(|s| {
        for chunk in a.chunks_mut(per) {
            s.spawn(move || {
                for line in chunk.chunks_mut(n) {
                    plan.line(line, inverse);
                }
            });
        }
    });
    // y: each z-plane is independent and contiguous
    let per = n.div_ceil(threads) * n * n;
    std::thread::scope(|s| {
        for chunk in a.chunks_mut(per) {
            s.spawn(move || {
                let mut buf = vec![C::default(); n];
                for plane in chunk.chunks_mut(n * n) {
                    for x in 0..n {
                        for y in 0..n {
                            buf[y] = plane[y * n + x];
                        }
                        plan.line(&mut buf, inverse);
                        for y in 0..n {
                            plane[y * n + x] = buf[y];
                        }
                    }
                }
            });
        }
    });
    // z: a line is the set {(x, y, z) : z < n}; threads own disjoint ranges of y
    let ptr = Shared(a.as_mut_ptr());
    let per = n.div_ceil(threads);
    std::thread::scope(|s| {
        for t in 0..threads {
            let (y0, y1) = ((t * per).min(n), ((t + 1) * per).min(n));
            s.spawn(move || {
                let p = ptr;
                let mut buf = vec![C::default(); n];
                for y in y0..y1 {
                    for x in 0..n {
                        let base = y * n + x;
                        for z in 0..n {
                            // SAFETY: index (z, y, x) with y in this thread's own range: no other thread touches it.
                            buf[z] = unsafe { *p.0.add(z * n * n + base) };
                        }
                        plan.line(&mut buf, inverse);
                        for z in 0..n {
                            unsafe { *p.0.add(z * n * n + base) = buf[z] };
                        }
                    }
                }
            });
        }
    });
    if inverse {
        let norm = 1.0 / (n * n * n) as f64;
        let per = a.len().div_ceil(threads);
        std::thread::scope(|s| {
            for chunk in a.chunks_mut(per) {
                s.spawn(move || {
                    for v in chunk {
                        *v = v.scale(norm);
                    }
                });
            }
        });
    }
}

/// Signed integer wavenumber of index i on a grid of n points: 0, 1, ..., n/2, -(n/2 - 1), ..., -1.
#[inline]
pub fn freq(i: usize, n: usize) -> f64 {
    if i <= n / 2 { i as f64 } else { i as f64 - n as f64 }
}

/// As `freq`, but zero at the Nyquist index. Used for odd operators (gradients) so that the result of
/// transforming a real field back stays real.
#[inline]
pub fn freq_odd(i: usize, n: usize) -> f64 {
    if i == n / 2 { 0.0 } else { freq(i, n) }
}
