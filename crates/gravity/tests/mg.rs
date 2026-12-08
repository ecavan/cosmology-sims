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
