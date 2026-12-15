//! V2.5-V2.7 (paper/ojap/V2_TESTS.md): physics known-answer tests of the symmetron solver.
//! Run: cargo test --release -p cosmology-sims-fields --test v2_symmetron -- --nocapture --test-threads=1
use fields::symmetron::{Background, Model, Symmetron};

const OM: f64 = 0.315;

fn model(n: usize, dx: f64, dt: f64, a_star: f64) -> Model {
    Model { n, dx, dt, lc: 1.0, a_star, eps_cap: 30.0, threads: 4, bg: Background::lcdm(OM) }
}

/// RK4 of chi'' + 2 Hc chi' = -a^2/(2 L_C^2) (eps chi + chi^3), da/deta = a^2 H0 E(a), for a homogeneous field.
fn reference(bg: &Background, a_star: f64, lc: f64, chi0: f64, a0: f64, eta_end: f64, h: f64) -> (f64, f64) {
    let rhs = |y: [f64; 3]| -> [f64; 3] {
        let (c, v, a) = (y[0], y[1], y[2]);
        let eps = ((a_star / a).powi(3) - 1.0).clamp(-1.0, 30.0);
        let acc = -2.0 * bg.hc(a) * v - a * a / (2.0 * lc * lc) * (eps * c + c * c * c);
        [v, acc, a * bg.hc(a)]
    };
    let mut y = [chi0, 0.0, a0];
    let steps = (eta_end / h).round() as usize;
    let h = eta_end / steps as f64;
    for _ in 0..steps {
        let k1 = rhs(y);
        let k2 = rhs([y[0] + 0.5 * h * k1[0], y[1] + 0.5 * h * k1[1], y[2] + 0.5 * h * k1[2]]);
        let k3 = rhs([y[0] + 0.5 * h * k2[0], y[1] + 0.5 * h * k2[1], y[2] + 0.5 * h * k2[2]]);
        let k4 = rhs([y[0] + h * k3[0], y[1] + h * k3[1], y[2] + h * k3[2]]);
        for i in 0..3 {
            y[i] += h / 6.0 * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]);
        }
    }
    (y[0], y[2])
}

/// Homogeneous run of the package solver; returns (eta, a, chi) at the first step reaching each target a.
fn homogeneous(dx: f64, dt: f64, a_star: f64, chi0: f64, a0: f64, targets: &[f64]) -> Vec<(f64, f64, f64)> {
    let n = 8;
    let mut s = Symmetron::new(model(n, dx, dt, a_star), vec![0.0; n * n * n], a0);
    s.chi.iter_mut().for_each(|c| *c = chi0);
    s.start_from_rest();
    let mut scratch = Vec::new();
    let (mut out, mut eta, mut k) = (Vec::new(), 0.0, 0);
    while k < targets.len() {
        let eps = s.eps_field(s.a);
        s.step_with(&eps, &mut scratch);
        eta += dt;
        if s.a >= targets[k] {
            out.push((eta, s.a, s.chi[0]));
            k += 1;
        }
    }
    out
}

#[test]
fn v2_5_homogeneous_vs_ode() {
    let (lc, a_star, a0, chi0) = (1.0, 0.5, 0.1, 1e-4);
    let bg = Background::lcdm(OM);
    let targets = [0.6, 0.8, 1.0];
    let mut worst_marked = 0.0f64;
    for (cfl, marked) in [(0.4, true), (0.1, false), (0.04, false)] {
        let dx = 0.5 * lc;
        let dt = cfl * dx;
        let got = homogeneous(dx, dt, a_star, chi0, a0, &targets);
        for (eta, a, chi) in got {
            let (want, a_ref) = reference(&bg, a_star, lc, chi0, a0, eta, dt / 50.0);
            let rel = (chi - want).abs() / want.abs();
            println!("V2.5 dt = {cfl} dx: a = {a:.4} (ref a {a_ref:.6}), chi = {chi:.6}, ODE {want:.6}, rel diff {rel:.2e}");
            if marked {
                worst_marked = worst_marked.max(rel);
            }
        }
    }
    println!("V2.5 worst rel diff at the marked step (dt = 0.4 dx): {worst_marked:.2e} (mark 1e-3): {}",
             if worst_marked <= 1e-3 { "PASS" } else { "FAIL" });
}

#[test]
fn v2_7_oscillation_frequency() {
    let (lc, dx) = (1.0, 0.5);
    let dt = 0.4 * dx;
    let n = 8;
    let mut s = Symmetron::new(model(n, dx, dt, 1e-6), vec![0.0; n * n * n], 0.5);
    s.chi.iter_mut().for_each(|c| *c = 1.0 + 1e-3);
    s.start_from_rest();
    let mut scratch = Vec::new();
    let (mut eta, mut prev) = (0.0, s.chi[0] - 1.0);
    let mut crossings: Vec<(f64, f64)> = Vec::new(); // (eta, a)
    while crossings.len() < 41 {
        let eps = s.eps_field(s.a);
        s.step_with(&eps, &mut scratch);
        eta += dt;
        let u = s.chi[0] - 1.0;
        if prev.signum() != u.signum() && prev != 0.0 {
            let t = eta - dt * u / (u - prev);
            crossings.push((t, s.a));
        }
        prev = u;
    }
    let mut worst = 0.0f64;
    for w in crossings.windows(3).step_by(2) {
        let period = w[2].0 - w[0].0;
        let a_mid = w[1].1;
        let want = 2.0 * std::f64::consts::PI * lc / a_mid; // omega = sqrt(2) a mu = a / L_C
        worst = worst.max((period / want - 1.0).abs());
    }
    println!("V2.7 20 periods from a = 0.5 to {:.4}: worst |period / (2 pi L_C / a) - 1| = {worst:.2e} (mark 2e-2): {}",
             s.a, if worst <= 0.02 { "PASS" } else { "FAIL" });
}

#[test]
fn v2_6_static_wall() {
    let (lc, n) = (1.0, 128usize);
    let dx = 0.5 * lc;
    let dt = 0.4 * dx;
    let (x1, x2) = (16.0 * lc, 48.0 * lc);
    let profile = |x: f64, a: f64| ((a * (x - x1) / (2.0 * lc)).tanh()) * ((a * (x2 - x) / (2.0 * lc)).tanh());
    let mut s = Symmetron::new(model(n, dx, dt, 1e-6), vec![0.0; n * n * n], 0.5);
    for z in 0..n {
        for y in 0..n {
            for x in 0..n {
                s.chi[fields::idx(n, x, y, z)] = profile(x as f64 * dx, 0.5);
            }
        }
    }
    s.start_from_rest();
    let mut scratch = Vec::new();
    let mut worst_all = 0.0f64;
    for target in [0.75, 1.0] {
        while s.a < target {
            let eps = s.eps_field(s.a);
            s.step_with(&eps, &mut scratch);
        }
        let mut worst = 0.0f64;
        for x in 0..n {
            let got = s.chi[fields::idx(n, x, 3, 5)];
            worst = worst.max((got - profile(x as f64 * dx, s.a)).abs());
        }
        let spread = (0..n * n).map(|j| (s.chi[fields::idx(n, 7, j % n, j / n)] - s.chi[fields::idx(n, 7, 0, 0)]).abs()).fold(0.0, f64::max);
        println!("V2.6 a = {:.4}: worst |chi - tanh profile| = {worst:.2e}; spread across y, z {spread:.1e}", s.a);
        worst_all = worst_all.max(worst);
    }
    println!("V2.6 worst {worst_all:.2e} (mark 1e-2): {}", if worst_all <= 0.01 { "PASS" } else { "FAIL" });
}
