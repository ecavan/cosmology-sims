//! Follow-up 20 rung B: the symmetron fifth force option of kz3d::pm (off by default).
use kz3d::cosmo::Background;
use kz3d::pm::{Fifth, Pm};
use std::f64::consts::PI;

fn lattice(np: usize, boxl: f64) -> Vec<f32> {
    let dq = boxl / np as f64;
    let mut x = vec![0.0f32; 3 * np * np * np];
    for f in 0..np * np * np {
        x[3 * f] = ((f % np) as f64 * dq) as f32;
        x[3 * f + 1] = (((f / np) % np) as f64 * dq) as f32;
        x[3 * f + 2] = ((f / (np * np)) as f64 * dq) as f32;
    }
    x
}

fn pm(np: usize, boxl: f64, x: &[f32]) -> Pm {
    let len = 3 * np * np * np;
    Pm::from_parts(np, np, boxl, Background::lcdm(0.315), 0.5, x.to_vec(), vec![0.0; len], vec![0.0; len], 2, 2)
}

/// chi = 0 everywhere: the force is bitwise the gravity-only force (perturbed particles, deconv 2)
#[test]
fn zero_field_is_bitwise_gravity() {
    let (np, boxl) = (16, 32.0);
    let mut x = lattice(np, boxl);
    for (i, v) in x.iter_mut().enumerate() {
        *v = (*v as f64 + 0.3 * ((i * 7919 % 101) as f64 / 101.0 - 0.5)).rem_euclid(boxl) as f32;
    }
    let mut a = pm(np, boxl, &x);
    a.compute_force();
    let mut b = pm(np, boxl, &x);
    b.fifth = Some(Fifth { coef: 1e-3, chi: vec![0.0; np * np * np], a: 0.7 });
    b.compute_force();
    assert!(a.g.iter().zip(&b.g).all(|(u, v)| u.to_bits() == v.to_bits()));
}

/// chi = cos(k x) on the lattice, particles on the nodes (no gravity: uniform deposit): g5_x = -a d/dx (coef chi^2 / 2)
/// = (a coef k / 2) sin(2 k x), times the triangular-shaped-cloud interpolation factor 0.75 + 0.25 cos(2 k dq) at nodes.
#[test]
fn cosine_field_gives_the_analytic_force() {
    let (np, boxl, coef, a5) = (16, 32.0, 2e-3, 0.8);
    let x = lattice(np, boxl);
    let k = 2.0 * PI / boxl;
    let dq = boxl / np as f64;
    let chi: Vec<f32> = (0..np * np * np).map(|f| ((f % np) as f64 * dq * k).cos() as f32).collect();
    let mut p = pm(np, boxl, &x);
    p.fifth = Some(Fifth { coef, chi, a: a5 });
    p.compute_force();
    let tsc = 0.75 + 0.25 * (2.0 * k * dq).cos();
    for f in 0..np * np * np {
        let xx = (f % np) as f64 * dq;
        let want = 0.5 * a5 * coef * k * (2.0 * k * xx).sin() * tsc;
        let got = p.g[3 * f] as f64;
        assert!((got - want).abs() < 1e-3 * a5 * coef * k, "f {f}: got {got}, want {want}");
        assert!((p.g[3 * f + 1] as f64).abs() < 1e-6 * a5 * coef * k && (p.g[3 * f + 2] as f64).abs() < 1e-6 * a5 * coef * k);
    }
}

#[test]
fn coefficient() {
    // 6 beta^2 Om (H0 L_C)^2 / a_*^3
    let c = Fifth::coef(1.0, 0.315, 1.0 / 2997.92458, 1.0, 1.0 / 1.3);
    assert!((c - 6.0 * 0.315 / 2997.92458f64.powi(2) * 1.3f64.powi(3)).abs() < 1e-18);
}
