//! Known-answer tests for the expanding-background symmetron stepper.
use fields::symmetron::*;
use fields::idx;
use std::f64::consts::PI;

fn model(n: usize, dx: f64, dt: f64, lc: f64, a_star: f64, bg: Background) -> Model {
    Model { n, dx, dt, lc, a_star, eps_cap: 30.0, threads: 2, bg }
}
const STATIC: Background = Background { om: 1.0, h0: 0.0, ext: None };

/// Static box, uniform density above rho_*: a small ripple oscillates with the exact leapfrog-lattice frequency
/// sin^2(w dt / 2) = (dt^2 / 4) [ k_lat^2 + a^2 mu^2 eps ], k_lat^2 = sum (2 - 2 cos(k_i dx)) / dx^2.
#[test]
fn ripple_oscillates_at_lattice_frequency() {
    let (n, dx, dt, lc) = (16usize, 0.5, 0.1, 1.0);
    // a = 1, a_star chosen so that eps = (a_star/a)^3 - 1 = 3
    let m = model(n, dx, dt, lc, 4f64.cbrt(), STATIC);
    let mut s = Symmetron::new(m, vec![0.0; n * n * n], 1.0);
    let k = 2.0 * PI * 2.0 / (n as f64 * dx);
    let wave = |f: usize| (k * dx * (f % n) as f64).cos();
    for f in 0..s.chi.len() {
        s.chi[f] = 1e-6 * wave(f);
    }
    s.start_from_rest();
    let klat2 = (2.0 - 2.0 * (k * dx).cos()) / (dx * dx);
    let om2 = klat2 + 3.0 / (2.0 * lc * lc);
    let w = 2.0 / dt * (0.5 * dt * om2.sqrt()).asin();
    let steps = 400;
    s.run_to_steps(steps);
    let amp: f64 = 2.0 / s.chi.len() as f64 * (0..s.chi.len()).map(|f| s.chi[f] * wave(f)).sum::<f64>();
    let expected = 1e-6 * (w * steps as f64 * dt).cos();
    assert!((amp - expected).abs() < 2e-9, "{amp} vs {expected}");
    // and close to the continuum answer
    assert!((w / (k * k + 1.5f64).sqrt() - 1.0).abs() < 0.02);
}

/// Static box, deep void (eps = -1): a wall-antiwall pair with the analytic profile tanh(x / (2 L_C)) stays put.
#[test]
fn static_wall_keeps_its_profile() {
    let (n, dx, lc) = (64usize, 0.5, 1.0);
    let m = model(n, dx, 0.2, lc, 1e-3, STATIC); // (a_star/a)^3 ~ 0: eps = -1
    let mut s = Symmetron::new(m, vec![0.0; n * n * n], 1.0);
    let prof = |x: usize| {
        let (x, l) = (x as f64 * dx, n as f64 * dx);
        ((x - 0.25 * l) / (2.0 * lc)).tanh() * (-(x - 0.75 * l) / (2.0 * lc)).tanh()
    };
    for f in 0..s.chi.len() {
        s.chi[f] = prof(f % n);
    }
    s.start_from_rest();
    s.run_to_steps(500); // time 100
    let worst = (0..n).map(|x| (s.chi[idx(n, x, 3, 5)] - prof(x)).abs()).fold(0.0, f64::max);
    assert!(worst < 0.02, "wall moved or changed shape: {worst}");
}

/// Static box: energy is conserved (nonlinear, random start). The kinetic term uses
/// pi(t - dt/2) * pi(t + dt/2), the form the leapfrog conserves.
#[test]
fn energy_is_conserved_without_expansion() {
    let (n, dx, lc) = (16usize, 0.5, 1.0);
    let m = model(n, dx, 0.05, lc, 1e-3, STATIC); // eps = -1 everywhere
    let mut s = Symmetron::new(m, vec![0.0; n * n * n], 1.0);
    s.seed(0.3, 7);
    let mut e = Vec::new();
    for _ in 0..40 {
        s.run_to_steps(49);
        let (before, chi) = (s.pi.clone(), s.chi.clone());
        s.run_to_steps(1);
        let mut tot = 0.0;
        for f in 0..chi.len() {
            let (x, y, z) = (f % n, (f / n) % n, f / (n * n));
            let c = chi[f];
            let grad2 = [idx(n, (x + 1) % n, y, z), idx(n, x, (y + 1) % n, z), idx(n, x, y, (z + 1) % n)].iter().map(|&q| (chi[q] - c).powi(2)).sum::<f64>() / (dx * dx);
            tot += 0.5 * before[f] * s.pi[f] + 0.5 * grad2 + (1.0 / (2.0 * lc * lc)) * (-0.5 * c * c + 0.25 * c.powi(4));
        }
        e.push(tot);
    }
    let (lo, hi) = e.iter().fold((f64::MAX, f64::MIN), |(l, h), &v| (l.min(v), h.max(v)));
    assert!((hi - lo) / e[0].abs() < 3e-3, "energy drift {lo} .. {hi}"); // bounded, O(dt^2); 2e-5 at dt = 0.0125
}

/// Expansion: a homogeneous field with no force obeys chi' ~ a^-2 (Hubble friction).
#[test]
fn hubble_friction_scales_as_a_minus_two() {
    let n = 4usize;
    let bg = Background { om: 1.0, h0: 1.0 / HUBBLE_LENGTH, ext: None };
    let mut m = model(n, 1.0, 0.5, 1e9, 1.0, bg); // huge L_C: no potential
    m.eps_cap = 0.0;
    let mut s = Symmetron::new(m, vec![0.0; n * n * n], 0.2);
    for p in s.pi.iter_mut() {
        *p = 1.0;
    }
    let a0 = s.a; // pi is held half a step earlier; the error from that is O(dt * Hc) ~ 1e-4
    s.run_to(0.8, 10);
    let expected = (a0 / s.a).powi(2);
    assert!((s.pi[0] / expected - 1.0).abs() < 2e-3, "{} vs {expected}", s.pi[0]);
}

/// Growth factor: equals a in a matter-only universe, and solves the growth equation in LCDM.
#[test]
fn growth_factor() {
    let eds = Background { om: 1.0, h0: 1.0, ext: None };
    for a in [0.1, 0.5, 0.9] {
        assert!((eds.growth(a) / a - 1.0).abs() < 1e-4);
    }
    // LCDM: integrate D'' + (3/a + E'/E) D' = 1.5 om D / (a^5 E^2) in a, from deep matter era
    let bg = Background::lcdm(0.3);
    let rhs = |a: f64, d: f64, v: f64| {
        let e2 = bg.om / a.powi(3) + 1.0 - bg.om;
        let dlne = -1.5 * bg.om / a.powi(4) / e2;
        (v, -(3.0 / a + dlne) * v + 1.5 * bg.om * d / (a.powi(5) * e2))
    };
    let (mut a, mut d, mut v) = (1e-3, 1e-3, 1.0);
    let h = 1e-4;
    let mut at_half = 0.0;
    while a < 1.0 - 1e-12 {
        let (k1d, k1v) = rhs(a, d, v);
        let (k2d, k2v) = rhs(a + 0.5 * h, d + 0.5 * h * k1d, v + 0.5 * h * k1v);
        let (k3d, k3v) = rhs(a + 0.5 * h, d + 0.5 * h * k2d, v + 0.5 * h * k2v);
        let (k4d, k4v) = rhs(a + h, d + h * k3d, v + h * k3v);
        d += h / 6.0 * (k1d + 2.0 * k2d + 2.0 * k3d + k4d);
        v += h / 6.0 * (k1v + 2.0 * k2v + 2.0 * k3v + k4v);
        a += h;
        if (a - 0.5).abs() < 0.5 * h {
            at_half = d;
        }
    }
    assert!((bg.growth(0.5) / (at_half / d) - 1.0).abs() < 2e-3, "{} vs {}", bg.growth(0.5), at_half / d);
}

/// Uniform universe: after the mean density drops below rho_*, the field follows the moving minimum sqrt(1 - (a_*/a)^3).
#[test]
fn uniform_universe_follows_the_minimum() {
    let n = 4usize;
    let m = model(n, 0.5, 0.25, 1.0, 0.5, Background::lcdm(0.3));
    let mut s = Symmetron::new(m, vec![0.0; n * n * n], 0.4);
    for c in s.chi.iter_mut() {
        *c = 1e-3;
    }
    s.start_from_rest();
    s.run_to(1.0, 4);
    let want = (1.0f64 - (0.5f64 / s.a).powi(3)).sqrt();
    assert!((s.chi[0] / want - 1.0).abs() < 0.02, "{} vs {want}", s.chi[0]);
}
