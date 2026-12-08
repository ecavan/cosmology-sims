//! Known-answer tests for the 3D code.
use fields::*;
use std::f64::consts::PI;

fn p(n: usize, dt: f64, temp: f64, threads: usize) -> Params {
    Params { n, dt, temp, threads }
}

/// A small ripple above the transition decays at rate k^2 + eps (lattice k^2 = sum of 2 - 2 cos k_i).
#[test]
fn ripple_decays_at_k2_plus_eps() {
    let n = 32;
    let mut f = Field::new(p(n, 0.002, 0.0, 2), 1); // small step: Euler's error in the rate is rate*dt/2
    let k = [2.0 * PI * 2.0 / n as f64, 2.0 * PI * 1.0 / n as f64, 0.0];
    let wave = |i: usize| (k[0] * (i % n) as f64 + k[1] * ((i / n) % n) as f64).cos();
    for i in 0..f.phi.len() {
        f.phi[i] = 1e-3 * wave(i);
    }
    let (eps, t) = (0.05, 10.0);
    for _ in 0..(t / 0.002_f64).round() as usize {
        f.step(|_| eps);
    }
    let rate: f64 = k.iter().map(|q| 2.0 - 2.0 * q.cos()).sum::<f64>() + eps;
    let amp: f64 = 2.0 / f.phi.len() as f64 * (0..f.phi.len()).map(|i| f.phi[i] * wave(i)).sum::<f64>();
    let expected = 1e-3 * (-rate * t).exp();
    assert!((amp / expected - 1.0).abs() < 1e-3, "{amp} vs {expected}");
}

/// Noise strength: equilibrium variance at eps > 0 equals the exact lattice sum (1/N^3) sum_k T / (m2 + k^2).
#[test]
fn thermal_variance_matches_lattice_sum() {
    let (n, temp, eps) = (16, 0.01, 1.0);
    let mut f = Field::new(p(n, 0.01, temp, 2), 3);
    for _ in 0..2000 {
        f.step(|_| eps);
    }
    let (mut acc, mut cnt) = (0.0, 0usize);
    for _ in 0..300 {
        for _ in 0..50 {
            f.step(|_| eps);
        }
        acc += f.phi.iter().map(|v| v * v).sum::<f64>();
        cnt += f.phi.len();
    }
    let var = acc / cnt as f64;
    let sum = |m2: f64| {
        let mut s = 0.0;
        for a in 0..n {
            for b in 0..n {
                for c in 0..n {
                    let k2: f64 = [a, b, c].iter().map(|&q| 2.0 - 2.0 * (2.0 * PI * q as f64 / n as f64).cos()).sum();
                    s += temp / (m2 + k2);
                }
            }
        }
        s / (n * n * n) as f64
    };
    let mut m2 = eps;
    for _ in 0..20 {
        m2 = eps + 3.0 * sum(m2);
    }
    let expected = sum(m2);
    assert!((var / expected - 1.0).abs() < 0.03, "{var} vs {expected}");
}

/// Wall dynamics: with no noise a round domain of radius R shrinks as R^2 = R0^2 - 4 t (motion by curvature).
#[test]
fn round_domain_shrinks_by_curvature() {
    let n = 64;
    let mut f = Field::new(p(n, 0.05, 0.0, 2), 1);
    let (c, r0) = (n as f64 / 2.0, 20.0);
    for i in 0..f.phi.len() {
        let (x, y, z) = ((i % n) as f64 - c, ((i / n) % n) as f64 - c, (i / (n * n)) as f64 - c);
        let r = (x * x + y * y + z * z).sqrt();
        f.phi[i] = ((r0 - r) / 2f64.sqrt()).tanh();
    }
    let radius = |phi: &[f64]| (3.0 * phi.iter().filter(|v| **v > 0.0).count() as f64 / (4.0 * PI)).cbrt();
    let t = 50.0;
    for _ in 0..(t / 0.05) as usize {
        f.step(|_| -1.0);
    }
    let expected = (r0 * r0 - 4.0 * t).sqrt();
    let got = radius(&f.phi);
    assert!((got / expected - 1.0).abs() < 0.04, "radius {got} vs {expected}");
}

/// Same seed gives the same field whatever the number of threads.
#[test]
fn result_does_not_depend_on_thread_count() {
    let run = |threads| {
        let mut f = Field::new(p(16, 0.05, 1e-3, threads), 9);
        for _ in 0..40 {
            f.step(|_| -0.5);
        }
        f.phi
    };
    let (a, b) = (run(1), run(5));
    assert!(a.iter().zip(&b).all(|(x, y)| x == y));
}

#[test]
fn landscape_statistics() {
    let (n, ell) = (64, 5.0);
    let g = landscape(n, ell, 2);
    let var = g.iter().map(|v| v * v).sum::<f64>() / g.len() as f64;
    let lag = ell as usize;
    let corr = (0..g.len()).map(|i| g[i] * g[i - (i % n) + ((i % n) + lag) % n]).sum::<f64>() / g.len() as f64;
    assert!((var - 1.0).abs() < 1e-9);
    assert!((corr - (-0.5f64).exp()).abs() < 0.06, "correlation at lag ell: {corr}");
}

/// Two wells side by side: two basins, split at the midplane.
#[test]
fn watershed_finds_two_wells() {
    let n = 24;
    let well = |x: f64, c: f64| {
        let d = (x - c).abs().min(n as f64 - (x - c).abs());
        -(-d * d / 18.0).exp()
    };
    let g: Vec<f64> = (0..n * n * n)
        .map(|i| {
            let (x, y, z) = ((i % n) as f64, ((i / n) % n) as f64, (i / (n * n)) as f64);
            let r2 = (y - 12.0).powi(2) + (z - 12.0).powi(2);
            (well(x, 6.0) + well(x, 18.0)) * (-r2 / 18.0).exp() + 1e-9 * (i as f64 * 0.37).sin()
        })
        .collect();
    let (label, count) = basins(n, &g);
    let (a, b) = (label[idx(n, 6, 12, 12)], label[idx(n, 18, 12, 12)]);
    assert_ne!(a, b);
    assert_eq!(label[idx(n, 9, 12, 12)], a);
    assert_eq!(label[idx(n, 15, 12, 12)], b);
    assert!(count >= 2);
}

#[test]
fn components_and_links_on_a_hand_made_field() {
    let n = 8;
    // left half +1, right half -1 (two domains on the periodic box, two walls of n*n links each)
    let phi: Vec<f64> = (0..n * n * n).map(|i| if i % n < 4 { 1.0 } else { -1.0 }).collect();
    let doms = components(n, |f| Some(phi[f] >= 0.0));
    assert_eq!(doms.len(), 2);
    assert_eq!(count_links(n, |_| true, |a, b| (phi[a] >= 0.0) != (phi[b] >= 0.0)), 2 * n * n);
    // masking out the right half removes both walls
    assert_eq!(count_links(n, |f| f % n < 4, |a, b| (phi[a] >= 0.0) != (phi[b] >= 0.0)), 0);
}

/// Size cutoff: a round void holds the field only above R_c = (pi - atan(k/kappa)) / k,
/// with k = sqrt(e0) inside and kappa = sqrt(eout) outside (the bound-state condition of a spherical well).
#[test]
fn void_condenses_only_above_critical_radius() {
    let (n, e0, eout) = (32usize, 0.2f64, 0.2f64);
    let rc = (PI - (e0.sqrt() / eout.sqrt()).atan()) / e0.sqrt(); // 5.27
    let centre_after = |r: f64| {
        let c = n as f64 / 2.0;
        let inside: Vec<bool> = (0..n * n * n)
            .map(|f| ((f % n) as f64 - c).powi(2) + (((f / n) % n) as f64 - c).powi(2) + ((f / (n * n)) as f64 - c).powi(2) < r * r)
            .collect();
        let mut fld = Field::new(p(n, 0.1, 1e-8, 2), 5);
        for _ in 0..10_000 {
            fld.step(|f| if inside[f] { -e0 } else { eout });
        }
        fld.phi[idx(n, n / 2, n / 2, n / 2)].abs() / e0.sqrt()
    };
    assert!(centre_after(rc - 1.0) < 0.01, "a void smaller than R_c must stay empty");
    assert!(centre_after(rc + 1.0) > 0.3, "a void larger than R_c must fill");
}

/// The settled-only count ignores sign flips of noise in a void where the field never settled.
#[test]
fn condensed_count_ignores_unsettled_voids() {
    let n = 16;
    let g = vec![0.0; n * n * n];
    // two slabs of void (eps = -0.5): x in 1..=4 and x in 9..=12; eps = +1 elsewhere
    let eps = |f: usize| if (1..=4).contains(&(f % n)) || (9..=12).contains(&(f % n)) { -0.5 } else { 1.0 };
    // first slab: settled, one wall across it (x = 1,2 up; 3,4 down). second slab: tiny noise of alternating sign.
    let phi: Vec<f64> = (0..n * n * n)
        .map(|f| match f % n {
            1 | 2 => 0.7,
            3 | 4 => -0.7,
            9..=12 => if (f % n) % 2 == 0 { 1e-3 } else { -1e-3 },
            _ => 0.0,
        })
        .collect();
    let o = measure(n, &g, &phi, eps, 0.1);
    assert_eq!(o.void_pieces, 2);
    assert_eq!(o.pieces_condensed, 1);
    assert_eq!(o.wall_links, n * n + 3 * n * n); // one real wall, three sheets of noise flips
    assert_eq!(o.wall_links_condensed, n * n);
    assert_eq!(o.domains_condensed, 2);
}

/// Control with a flat landscape (what `voids --flat 1` runs): every site is quenched to eps = -c.
/// Known behaviour of a uniform quench: the whole box is one settled piece; a faster quench leaves more
/// wall soon after the quench (Kibble-Zurek); and with nothing to pin them the walls keep shrinking
/// while waiting (coarsening).
#[test]
fn flat_landscape_is_an_ordinary_quench_that_coarsens() {
    let n = 32;
    let g = vec![0.0; n * n * n];
    let par = p(n, 0.1, 1e-4, 2);
    let fast = run_multi(par, &g, 4.0, 1.0, 0.5, &[20.0, 80.0, 320.0], 0.1, 3, None);
    let slow = run_multi(par, &g, 256.0, 1.0, 0.5, &[20.0], 0.1, 3, None);
    for o in fast.iter().chain(slow.iter()) {
        assert_eq!(o.broken_frac, 1.0);
        assert_eq!((o.void_pieces, o.pieces_condensed), (1, 1));
        assert_eq!(o.wall_links, o.wall_links_condensed);
    }
    assert!(fast[0].wall_links_condensed > 2 * slow[0].wall_links_condensed.max(1), "fast {} vs slow {}", fast[0].wall_links_condensed, slow[0].wall_links_condensed);
    assert!(fast[0].wall_links_condensed > fast[1].wall_links_condensed && fast[1].wall_links_condensed >= fast[2].wall_links_condensed,
        "no coarsening: {:?}", fast.iter().map(|o| o.wall_links_condensed).collect::<Vec<_>>());
}
