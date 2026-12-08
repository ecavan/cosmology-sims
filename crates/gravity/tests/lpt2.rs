//! B1 (2LPT) known-answer test 1: the second-order growth D2 from its ODE against the standard approximation
//! D2 = -(3/7) D1^2 Om(a)^(-1/143) within 1 % for a = 0.02 .. 1 (pass mark fixed in the v2 plan before the run).
//! The approximation is the instructor's stated form, usually attributed to Bouchet, Colombi, Hivon & Juszkiewicz
//! 1995 (A&A 296, 575); that paper was not opened here, so no equation number is quoted.
//! Also: D1 from the same ODE equals the particle mesh's growth factor (Background::growth) to 1e-6.
use gravity::cosmo::Background;
use gravity::lpt2::growth2;

#[test]
fn second_order_growth_matches_approximation() {
    for om in [0.315, 0.25, 0.4] {
        let bg = Background::lcdm(om);
        let mut worst: f64 = 0.0;
        let mut worst1: f64 = 0.0;
        for i in 0..=60 {
            let a = 0.02 * (1.0f64 / 0.02).powf(i as f64 / 60.0);
            let (d1, _, d2, f2) = growth2(&bg, a);
            let om_a = om / (a * a * a) / (om / (a * a * a) + 1.0 - om);
            let approx = -3.0 / 7.0 * d1 * d1 * om_a.powf(-1.0 / 143.0);
            worst = worst.max((d2 / approx - 1.0).abs());
            worst1 = worst1.max((d1 / bg.growth(a) - 1.0).abs());
            assert!(f2 > 0.9 && f2 < 2.01, "f2 = {f2} at a = {a}"); // 2 Om(a)^(6/11): ~2 early, ~1.07 today for Om = 0.315
        }
        println!("Om = {om}: max |D2 / approx - 1| = {worst:.2e}, max |D1 / growth - 1| = {worst1:.2e}");
        assert!(worst < 0.01, "D2 off by {worst} (Om = {om})");
        assert!(worst1 < 1e-6, "D1 off by {worst1}");
    }
}
