//! Known-answer tests for the FFT and the particle-mesh gravity code.
use gravity::cosmo::Background;
use gravity::fft::{fft3, C};
use fields::landscape;
use gravity::pm::*;
use analysis::power_spectrum;
use fields::pm_coupling::*;
use gravity::rng::Rng;
use std::f64::consts::PI;

fn random_grid(n: usize, seed: u64) -> Vec<C> {
    let mut r = Rng::new(seed);
    (0..n * n * n).map(|_| C::new(r.gaussian(), r.gaussian())).collect()
}

/// The 3D transform equals the defining sum, on a small grid.
#[test]
fn fft_matches_direct_sum() {
    let n = 4;
    let a = random_grid(n, 1);
    let mut b = a.clone();
    fft3(&mut b, n, false, 2);
    for kz in 0..n {
        for ky in 0..n {
            for kx in 0..n {
                let (mut re, mut im) = (0.0, 0.0);
                for z in 0..n {
                    for y in 0..n {
                        for x in 0..n {
                            let ph = -2.0 * PI * (kx * x + ky * y + kz * z) as f64 / n as f64;
                            let v = a[(z * n + y) * n + x];
                            re += v.re * ph.cos() - v.im * ph.sin();
                            im += v.re * ph.sin() + v.im * ph.cos();
                        }
                    }
                }
                let got = b[(kz * n + ky) * n + kx];
                assert!((got.re - re).abs() < 1e-10 && (got.im - im).abs() < 1e-10);
            }
        }
    }
}

/// Forward then inverse returns the input, and the result does not depend on the thread count.
#[test]
fn fft_round_trip_and_threads() {
    let n = 32;
    let a = random_grid(n, 2);
    let (mut b, mut c) = (a.clone(), a.clone());
    fft3(&mut b, n, false, 1);
    fft3(&mut c, n, false, 3);
    assert!(b == c, "forward transform depends on the thread count");
    fft3(&mut b, n, true, 2);
    let worst = a.iter().zip(&b).map(|(u, v)| (u.re - v.re).abs().max((u.im - v.im).abs())).fold(0.0, f64::max);
    assert!(worst < 1e-12, "round trip error {worst}");
}

fn bg() -> Background {
    Background::lcdm(0.315)
}

/// T1. A plane wave follows the Zel'dovich solution x = q + D(a) psi(q) exactly until shells cross.
/// delta_0 = A cos(k x) gives psi = -(A / k) sin(k q); shells cross at D A = 1. We stop at D A = 0.5.
#[test]
fn plane_wave_follows_zeldovich() {
    let (np, nm, boxl, amp) = (64usize, 64usize, 100.0, 2.0);
    let k = 2.0 * PI / boxl;
    let dq = boxl / np as f64;
    let delta0: Vec<f64> = (0..np * np * np).map(|f| amp * (k * (f % np) as f64 * dq).cos()).collect();
    let mut pm = Pm::zeldovich(np, nm, boxl, bg(), &delta0, 0.02, 2, 2);
    // a at which D = 0.25
    let (mut lo, mut hi) = (0.02, 1.0);
    for _ in 0..60 {
        let mid = 0.5 * (lo + hi);
        if bg().growth(mid) < 0.25 { lo = mid } else { hi = mid }
    }
    let a_end = 0.5 * (lo + hi);
    pm.run_to(a_end, 100);
    let d = bg().growth(a_end);
    let mut worst: f64 = 0.0;
    for f in 0..np * np * np {
        let q = (f % np) as f64 * dq;
        let exact = (q - d * amp / k * (k * q).sin()).rem_euclid(boxl);
        let mut e = (pm.x[3 * f] as f64 - exact).abs();
        e = e.min(boxl - e);
        worst = worst.max(e);
        // no motion across the wave (positions are stored in f32: compare with the stored starting value)
        let qy = (((f / np) % np) as f64 * dq) as f32 as f64;
        let ey = (pm.x[3 * f + 1] as f64 - qy).abs();
        assert!(ey.min(boxl - ey) < 1e-9);
    }
    let cell = boxl / nm as f64;
    println!("T1 plane wave: worst position error {:.2e} Mpc/h = {:.2e} mesh cells (displacement amplitude {:.2} cells)", worst, worst / cell, d * amp / k / cell);
    assert!(worst / cell < 2e-2, "plane wave departs from Zel'dovich by {} cells", worst / cell);
}

fn linear_run(np: usize, threads: usize, deconv: i32) -> (Pm, Vec<f64>) {
    let boxl = 10.0 * np as f64;
    let delta0: Vec<f64> = landscape(np, np as f64 / 8.0, 7).iter().map(|v| 0.05 * v).collect();
    (Pm::zeldovich(np, np, boxl, bg(), &delta0, 0.02, threads, deconv), delta0)
}

/// T2. Small perturbations grow as the linear growth factor: P(k, a) / P(k, a_init) = (D(a) / D(a_init))^2.
/// deconv 2: the three lowest shells within 1 % at a = 0.25, 0.5, 1. deconv 0: the two lowest within 3 % at
/// a = 0.25 only, where NOTES.md measured it. Its force is smoothed below ~2 cells, so the deficit grows with time
/// (second shell 0.963 at a = 0.5): checked at later times it would fail, and the output shows by how much.
#[test]
fn linear_growth() {
    for (deconv, shells, tol, a_max) in [(2, 3, 0.01, 1.0), (0, 2, 0.03, 0.25)] {
        linear_growth_case(deconv, shells, tol, a_max);
    }
}

fn linear_growth_case(deconv: i32, shells: usize, tol: f64, a_max: f64) {
    let np = 64;
    let (mut pm, _) = linear_run(np, 2, deconv);
    let spec = |pm: &Pm| power_spectrum(&pm.deposit(np, 3), np, pm.boxl, 3, 2);
    let p0 = spec(&pm);
    let d0 = bg().growth(pm.a);
    for (a, steps) in [(0.25, 60), (0.5, 20), (1.0, 20)] {
        pm.run_to(a, steps);
        let p = spec(&pm);
        let want = (bg().growth(a) / d0).powi(2);
        for b in 0..4 {
            let got = p[b].1 / p0[b].1;
            println!("T2 deconv={deconv} a={a} k={:.4} h/Mpc: growth of P {:.4e}, linear theory {:.4e}, ratio {:.4}", p[b].0, got, want, got / want);
            if b < shells && a <= a_max { assert!((got / want - 1.0).abs() < tol, "deconv {deconv} a={a} bin {b}: {got} vs {want}"); }
        }
    }
}

/// T3. Total momentum stays zero.
#[test]
fn momentum_is_conserved() {
    let (mut pm, _) = linear_run(32, 2, 2);
    pm.run_to(1.0, 40);
    let m = pm.momentum_imbalance();
    println!("T3 momentum imbalance {:?}", m);
    assert!(m.iter().all(|v| v.abs() < 1e-6), "{m:?}");
}

/// T4. Same seed gives the same particles, whatever the thread count.
#[test]
fn does_not_depend_on_thread_count() {
    let (mut a, _) = linear_run(16, 1, 2);
    let (mut b, _) = linear_run(16, 3, 2);
    a.run_to(0.5, 20);
    b.run_to(0.5, 20);
    assert!(a.x == b.x && a.p == b.p);
}

/// The initial particles carry the input spectrum: P measured at a_init equals D(a_init)^2 times the spectrum
/// of delta_0 at low k.
#[test]
fn initial_conditions_carry_the_input_spectrum() {
    let np = 64;
    let (pm, delta0) = linear_run(np, 2, 2);
    let p = power_spectrum(&pm.deposit(np, 3), np, pm.boxl, 3, 2);
    let q = power_spectrum(&delta0, np, pm.boxl, 0, 2);
    let d2 = bg().growth(pm.a).powi(2);
    for b in 0..4 {
        let r = p[b].1 / (d2 * q[b].1);
        println!("IC k={:.4}: measured / input = {:.4}", p[b].0, r);
        assert!((r - 1.0).abs() < 0.02, "bin {b}: {r}");
    }
}

/// The density grid has mean 1 and the Gaussian filter keeps the mean.
#[test]
fn density_grid_has_unit_mean() {
    let (mut pm, _) = linear_run(16, 2, 2);
    pm.run_to(0.5, 10);
    for r_s in [0.0, 20.0] {
        let g = pm.density(32, r_s);
        let mean = g.iter().sum::<f64>() / g.len() as f64;
        assert!((mean - 1.0).abs() < 1e-9, "r_s={r_s}: mean {mean}");
    }
}

/// The density bracket: grids holding the lognormal density at a0 and a1 reproduce the lognormal eps there
/// (exactly, for the f32-rounded grids it stores; and to f32 precision against the f64 lognormal), and at the
/// midpoint eps follows the linear interpolation of the two grids.
#[test]
fn density_bracket_reproduces_lognormal() {
    use fields::symmetron::{DensityBracket, Model, Symmetron};
    let n = 16;
    let g: Vec<f64> = landscape(n, 3.0, 5).iter().map(|v| 1.2 * v).collect();
    let m = Model { n, dx: 0.5, dt: 0.2, lc: 1.0, a_star: 0.8, eps_cap: 30.0, threads: 3, bg: bg() };
    let mut s = Symmetron::new(m, g.clone(), 0.3);
    let lognormal = |a: f64| -> Vec<f64> {
        let d = bg().growth(a);
        g.iter().map(|v| (d * v - 0.5 * d * d * s.g_var).exp()).collect()
    };
    let (a0, a1) = (0.5, 0.6);
    let (e0, e1) = (s.eps_field(a0), s.eps_field(a1));
    let f32s = |v: Vec<f64>| -> Vec<f32> { v.iter().map(|&x| x as f32).collect() };
    let (d0, d1) = (f32s(lognormal(a0)), f32s(lognormal(a1)));
    // eps from the f32 grids, written out as eps_into's lognormal-free formula
    let eps_of = |d: &[f32], a: f64| -> Vec<f64> { d.iter().map(|&v| ((0.8f64 / a).powi(3) * v as f64 - 1.0).clamp(-1.0, 30.0)).collect() };
    let (want0, want1) = (eps_of(&d0, a0), eps_of(&d1, a1));
    s.dens = Some(DensityBracket { a0, a1, d0: d0.clone(), d1: d1.clone() });
    assert!(s.eps_field(a0) == want0 && s.eps_field(a1) == want1, "bracket ends differ from the eps of the stored grids");
    let worst = e0.iter().zip(&want0).chain(e1.iter().zip(&want1)).map(|(a, b)| (a - b).abs() / (1.0 + a.abs())).fold(0.0, f64::max);
    assert!(worst < 1e-6, "f32 bracket departs from the lognormal eps by {worst}");
    let (d0, d1): (Vec<f64>, Vec<f64>) = (d0.iter().map(|&v| v as f64).collect(), d1.iter().map(|&v| v as f64).collect());
    let am = 0.5 * (a0 + a1);
    let pref = (0.8f64 / am).powi(3);
    let em = s.eps_field(am);
    for i in 0..g.len() {
        let want = (pref * (0.5 * d0[i] + 0.5 * d1[i]) - 1.0).clamp(-1.0, 30.0);
        assert!((em[i] - want).abs() < 1e-12, "site {i}: {} vs {want}", em[i]);
    }
}

/// With outputs past z = 0 the PM schedule runs to the last output, so the density bracket keeps advancing
/// past a = 1 instead of freezing at its a = 1 value.
#[test]
fn bracket_advances_past_a_equal_one() {
    use fields::symmetron::{DensityBracket, Model, Symmetron};
    let (n, boxl, a_init, a_end) = (16, 32.0, 0.8, 1.25);
    let delta0: Vec<f64> = landscape(n, 3.0, 9).iter().map(|v| 0.5 * v).collect();
    let mut p = Pm::zeldovich(n, n, boxl, bg(), &delta0, 0.02, 2, 0);
    let mut sched = PmSchedule { a0: 0.02, a_end, steps: 40, j: 0 };
    while sched.a(sched.j + 1) <= a_init {
        sched.j += 1;
        p.step_to(sched.a(sched.j));
    }
    let f32s = |v: Vec<f64>| -> Vec<f32> { v.iter().map(|&x| x as f32).collect() };
    let d0 = p.density(n, 0.0);
    let a0 = p.a;
    sched.j += 1;
    p.step_to(sched.a(sched.j));
    let m = Model { n, dx: boxl / n as f64, dt: 0.5, lc: 4.0, a_star: 0.9, eps_cap: 30.0, threads: 2, bg: bg() };
    let mut s = Symmetron::new(m, d0.clone(), a_init);
    s.dens = Some(DensityBracket { a0, a1: p.a, d0: f32s(d0), d1: f32s(p.density(n, 0.0)) });
    let mut at_one = None;
    for a in [1.0, a_end] {
        run_with_pm(&mut s, &mut p, &mut sched, a, 4, 0.0);
        if a == 1.0 {
            at_one = Some(f32s(p.density(n, 0.0)));
        }
    }
    let b = s.dens.as_ref().unwrap();
    assert!(sched.j == sched.steps && p.a == a_end, "particles stopped at a = {}", p.a);
    assert!(b.a0 > 1.0 && b.a1 == a_end, "bracket [{}, {}]", b.a0, b.a1);
    assert!(b.d1 != at_one.unwrap(), "density froze after a = 1");
}
