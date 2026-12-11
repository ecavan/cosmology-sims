//! B4 test 1: Yukawa modified gravity with beta = 0 (and the linear f(R) form with m -> infinity is not used here) gives
//! bitwise the same particles as GR. Pass mark (fixed before the run): positions and momenta bitwise equal after 30
//! steps, np = 32, box 64.
use gravity::cosmo::Background;
use gravity::mg::ModGravity;
use gravity::pm::Pm;

#[test]
fn yukawa_beta_zero_is_gr_bitwise() {
    let n = 32;
    let delta0: Vec<f64> = gravity::ics::linear_field(n, 64.0, 5, 0.0, &Default::default(), 2).0;
    let bg = Background::lcdm(0.315);
    let mut gr = Pm::zeldovich(n, n, 64.0, bg, &delta0, 0.02, 2, 2);
    let mut yk = Pm::zeldovich(n, n, 64.0, bg, &delta0, 0.02, 2, 2);
    yk.set_mod_gravity(Some(ModGravity::Yukawa { beta: 0.0, mu: 0.05 }));
    assert_eq!(gr.g, yk.g);
    gr.run_to(1.0, 30);
    yk.run_to(1.0, 30);
    let bits = |v: &[f32]| v.iter().map(|x| x.to_bits()).collect::<Vec<_>>();
    assert_eq!(bits(&gr.x), bits(&yk.x));
    assert_eq!(bits(&gr.p), bits(&yk.p));
    // and a non-zero beta does change them
    let mut yk2 = Pm::zeldovich(n, n, 64.0, bg, &delta0, 0.02, 2, 2);
    yk2.set_mod_gravity(Some(ModGravity::Yukawa { beta: 1.0, mu: 0.05 }));
    yk2.run_to(1.0, 30);
    assert_ne!(bits(&gr.x), bits(&yk2.x));
}

/// A tabulated G_eff (C1a): zeros give exactly 1 (GR), and the 4-point Lagrange interpolation reproduces a cubic in
/// (ln k, ln a) to rounding.
#[test]
fn mg_table_interpolation() {
    use gravity::mg::MgTable;
    let (nk, na) = (40, 30);
    let (lnk0, dlnk, lna0, dlna) = (-5.0, 0.1, -4.0, 0.12);
    let zeros = MgTable { lnk0, dlnk, nk, lna0, dlna, na, v: vec![0.0; nk * na] }.leak();
    assert_eq!(ModGravity::Table(zeros).ratio(0.3, 0.7), 1.0);
    let f = |x: f64, y: f64| 0.2 * x * x * x - 0.1 * x * y * y + 0.05 * y * y * y + 0.3 * x - 1.0;
    let mut v = vec![0.0; nk * na];
    for ia in 0..na {
        for ik in 0..nk {
            v[ia * nk + ik] = f(lnk0 + ik as f64 * dlnk, lna0 + ia as f64 * dlna);
        }
    }
    let t = MgTable { lnk0, dlnk, nk, lna0, dlna, na, v }.leak();
    for &(k, a) in &[(0.05f64, 0.1f64), (0.3, 0.5), (0.25, 0.55), (0.0123, 0.03)] {
        let want = 1.0 + f(k.ln(), a.ln());
        assert!((t.eval(k, a) - want).abs() < 1e-12, "k {k} a {a}: {} vs {want}", t.eval(k, a));
    }
}
