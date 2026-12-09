//! B5: chameleon and dilaton fields (fields::scalar). Pass marks fixed before the run:
//!  (a) uniform density: the field relaxes to the analytic phi_min(rho) within 1e-4 (relative), both quasi-static
//!      (Newton-CG) and dynamic (damped leapfrog), both models;
//!  (b) small-amplitude response to a Gaussian density bump (sigma = 5 cells, amplitude 1e-3 of the background, 128^3,
//!      m dx = 0.15): delta phi matches the continuum Yukawa solution -drho_coupling delta_rho_k / (k^2 + m^2) of mass
//!      m(rho) within 1 % wherever |prediction| > 1 % of its peak, both models;
//!  (c) thin shell: chameleon n = 1 around a sphere (R = 24 cells, rho_c / rho_inf = 14, m_inf dx = 0.05,
//!      Delta R / R ~ 0.07): phi_inf - phi(r), averaged in radial shells over r in [R + 3, 3R], within 15 % (about twice
//!      Delta R / R, the order of the approximation) of Khoury & Weltman 2004 (PRD 69, 044026) eqs. (27)-(28), which
//!      with M_c = 4 pi R^3 rho_c / 3 and Phi_c = M_c / (8 pi M_Pl^2 R) read phi(r) = phi_inf - (phi_inf - phi_c) R e^{-m_inf (r - R)} / r.
use fields::scalar::{Model, ScalarLattice};
use gravity::fft::{fft3, freq, C};
use std::f64::consts::PI;

fn chameleon_for(m: f64, rho: f64) -> Model {
    // n = 1, kappa = 1: phi_min = sqrt(lam / rho), m^2 = 2 lam phi^-3 = 2 rho^1.5 / sqrt(lam)
    let lam = (2.0 * rho.powf(1.5) / (m * m)).powi(2);
    Model::Chameleon { n: 1.0, lam, kappa: 1.0 }
}

fn dilaton_for(m: f64, rho: f64) -> Model {
    let unit = Model::Dilaton { vc: 1.0, a2: 50.0, s: 1.0 };
    let s = m * m / unit.mass2(rho);
    Model::Dilaton { vc: 1.0, a2: 50.0, s }
}

#[test]
fn a_uniform_density_relaxes_to_phi_min() {
    for (name, model) in [("chameleon", chameleon_for(0.3, 2.0)), ("dilaton", dilaton_for(0.3, 2.0))] {
        let n = 16;
        let rho = vec![2.0; n * n * n];
        let pm = model.phi_min(2.0);
        // quasi-static, from 1.7 x phi_min (chameleon) or 0 (dilaton)
        let mut f = ScalarLattice::new(n, 1.0, model, 2);
        f.phi.iter_mut().for_each(|v| *v = if name == "chameleon" { 1.7 * pm } else { 0.0 });
        let (it, _, r) = f.newton_cg(&rho, 1e-14, 50, 1e-10);
        let worst = f.phi.iter().map(|v| (v / pm - 1.0).abs()).fold(0.0, f64::max);
        println!("{name}: quasi-static {it} Newton steps, residual {r:.1e}, max |phi/phi_min - 1| = {worst:.1e}");
        assert!(worst < 1e-4);
        // dynamic: damped leapfrog from 1.3 x phi_min (chameleon) / 2 x phi_min (dilaton), damping 0.5, dt 0.2
        let mut g = ScalarLattice::new(n, 1.0, model, 2);
        g.phi.iter_mut().for_each(|v| *v = if name == "chameleon" { 1.3 * pm } else { 2.0 * pm });
        for _ in 0..3000 {
            g.step(&rho, 0.2, 0.5);
        }
        let worst = g.phi.iter().map(|v| (v / pm - 1.0).abs()).fold(0.0, f64::max);
        println!("{name}: dynamic 3000 steps, max |phi/phi_min - 1| = {worst:.1e}");
        assert!(worst < 1e-4);
    }
}

#[test]
fn b_small_response_is_yukawa() {
    let (n, sigma, m, rho0, amp) = (128usize, 5.0f64, 0.15f64, 1.0f64, 1e-3f64);
    let len = n * n * n;
    let c = n as f64 / 2.0;
    let rho: Vec<f64> = (0..len)
        .map(|f| {
            let (x, y, z) = ((f % n) as f64 - c, ((f / n) % n) as f64 - c, (f / (n * n)) as f64 - c);
            rho0 * (1.0 + amp * (-(x * x + y * y + z * z) / (2.0 * sigma * sigma)).exp())
        })
        .collect();
    for (name, model) in [("chameleon", chameleon_for(m, rho0)), ("dilaton", dilaton_for(m, rho0))] {
        let t = std::time::Instant::now();
        let mut f = ScalarLattice::new(n, 1.0, model, 8);
        f.init_min(&rho);
        let p0 = model.phi_min(rho0);
        let mass2 = model.mass2(rho0);
        assert!((mass2.sqrt() / m - 1.0).abs() < 1e-9);
        let scale = model.drho(p0) * rho0 * amp;
        let (it, cg, r) = f.newton_cg(&rho, 1e-9 * scale, 30, 1e-10);
        // continuum Yukawa: delta phi_k = -g delta_rho_k / (k^2 + m^2), periodic box
        let mut dk: Vec<C> = rho.iter().map(|&v| C::new(v - rho0, 0.0)).collect();
        fft3(&mut dk, n, false, 8);
        let kf = 2.0 * PI / n as f64;
        for (i, v) in dk.iter_mut().enumerate() {
            let k2 = kf * kf * (freq(i % n, n).powi(2) + freq((i / n) % n, n).powi(2) + freq(i / (n * n), n).powi(2));
            *v = v.scale(-model.drho(p0) / (k2 + mass2));
        }
        fft3(&mut dk, n, true, 8);
        let peak = dk.iter().map(|v| v.re.abs()).fold(0.0, f64::max);
        let mut worst: f64 = 0.0;
        for i in 0..len {
            if dk[i].re.abs() > 0.01 * peak {
                worst = worst.max(((f.phi[i] - p0) / dk[i].re - 1.0).abs());
            }
        }
        println!("{name}: {it} Newton steps, {cg} CG iterations, residual {r:.1e}; max |dphi / Yukawa - 1| = {worst:.2e} ({:.1} s)", t.elapsed().as_secs_f64());
        assert!(worst < 0.01, "{name}: {worst}");
    }
}

#[test]
#[ignore = "B5.3 FAILS (KW04 approximation at m_inf R = 1.2; see STATUS.md); run with --ignored"]
fn c_thin_shell_matches_khoury_weltman() {
    let (n, r_s, m_inf, contrast) = (128usize, 24.0f64, 0.05f64, 14.0f64);
    // n = 1, kappa = 1, phi_inf = 1: rho_inf = m_inf^2 phi_inf / 2, lam = rho_inf phi_inf^2
    let rho_inf = m_inf * m_inf / 2.0;
    let model = Model::Chameleon { n: 1.0, lam: rho_inf, kappa: 1.0 };
    let rho_c = contrast * rho_inf;
    let (phi_inf, phi_c) = (model.phi_min(rho_inf), model.phi_min(rho_c));
    assert!((model.mass2(rho_inf).sqrt() / m_inf - 1.0).abs() < 1e-12);
    let dr_over_r = (phi_inf - phi_c) / (1.0 * rho_c * r_s * r_s); // KW04 eq. (28) in these units
    let len = n * n * n;
    let c = n as f64 / 2.0;
    let rad = |f: usize| {
        let (x, y, z) = ((f % n) as f64 - c, ((f / n) % n) as f64 - c, (f / (n * n)) as f64 - c);
        (x * x + y * y + z * z).sqrt()
    };
    let rho: Vec<f64> = (0..len).map(|f| if rad(f) < r_s { rho_c } else { rho_inf }).collect();
    let mut f = ScalarLattice::new(n, 1.0, model, 8);
    f.init_min(&rho);
    let t = std::time::Instant::now();
    let (it, cg, r) = f.newton_cg(&rho, 1e-10 * rho_c, 60, 1e-10);
    println!("thin shell: Delta R / R = {dr_over_r:.3}, m_c = {:.3}; {it} Newton steps, {cg} CG, residual {r:.1e}, {:.1} s",
             model.mass2(rho_c).sqrt(), t.elapsed().as_secs_f64());
    let nb = (2.0 * r_s) as usize;
    let (mut sum, mut cnt) = (vec![0.0; nb + 1], vec![0usize; nb + 1]);
    for i in 0..len {
        let rr = rad(i);
        if rr >= r_s + 3.0 && rr <= 3.0 * r_s {
            let b = (rr - r_s).floor() as usize;
            sum[b] += phi_inf - f.phi[i];
            cnt[b] += 1;
        }
    }
    let mut worst: f64 = 0.0;
    for b in 3..=nb {
        if cnt[b] == 0 {
            continue;
        }
        let rr = r_s + b as f64 + 0.5;
        let kw = (phi_inf - phi_c) * r_s * (-m_inf * (rr - r_s)).exp() / rr;
        let ratio = sum[b] / cnt[b] as f64 / kw;
        worst = worst.max((ratio - 1.0).abs());
        if b % 8 == 3 {
            println!("  r = {rr:.1}: (phi_inf - phi) / KW04 = {ratio:.4}");
        }
    }
    println!("thin shell: max |ratio - 1| over r in [R+3, 3R] = {worst:.3}");
    assert!(worst < 0.15);
}

/// Regression (found 2026-12-08 while making the gallery): the dilaton phi_min left an exact root when the Newton
/// residual was exactly zero and could return a value 260x too large (rho = 5). phi_min must satisfy dV/dphi = 0 to
/// rounding over six decades of density, for both models.
#[test]
fn phi_min_is_the_minimum_over_six_decades() {
    for model in [Model::Dilaton { vc: 1.0, a2: 50.0, s: 1.0 }, Model::Chameleon { n: 1.0, lam: 2.0, kappa: 1.0 }] {
        for i in 0..=60 {
            let rho = 10f64.powf(-2.0 + 6.0 * i as f64 / 60.0);
            let p = model.phi_min(rho);
            let scale = model.d2v(p, rho) * p.abs().max(1e-300);
            assert!(model.dv(p, rho).abs() <= 1e-12 * scale, "{model:?} rho = {rho}: dV = {}", model.dv(p, rho));
        }
    }
}
