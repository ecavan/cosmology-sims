//! Power spectrum of a grid (from kz3d pm.rs, 566f633).
use gravity::fft::{fft3, freq, C};
use gravity::pm::window;
use std::f64::consts::PI;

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
