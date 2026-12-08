//! Hu-Sawicki f(R) gravity, n = 1, with chameleon screening, in the particle mesh (quasi-static).
//!
//! Hu & Sawicki 2007 (PRD 76, 064004); field equations as in Oyaizu 2008 (PRD 78, 123523): with c = 1, comoving
//! coordinates and f_R = -phi,
//!   lap phi = (a^2 / 3) [R(rho) - R(phi)],  R(phi) = R0 (|f_R0| / phi)^(1/2)  (n = 1, high-curvature limit),
//!   R(rho) = 3 H0^2 (Om a^-3 (1 + delta) + 4 (1 - Om)),   R0 = 3 H0^2 (Om + 4 (1 - Om)),
//!   lap(phi~) = 2 Om H0^2 delta - (a^3 / 6) delta_R,     delta_R = R(phi) - Rbar(a),
//! for the PM's phi~ = a Phi. Where the field is screened, R(phi) tracks R(rho) and the force is GR's; where it is not
//! (delta_R -> 0) gravity is 4/3 stronger. The field is solved on the force mesh every time the force is computed
//! (Newton-CG, warm-started from the previous solution rescaled by the background).

use crate::scalar::{Model, ScalarLattice};
use gravity::pm::SourceHook;
use std::sync::{Arc, Mutex};

/// Solver statistics of the last call: (a, Newton steps, CG iterations, residual, max over the mesh of phi / phi_bar).
pub type FofRStats = Arc<Mutex<Vec<(f64, usize, usize, f64, f64)>>>;

/// The PM source hook for Hu-Sawicki f(R): S = (4/3) delta - a^3 delta_R / (9 Om H0^2).
pub fn hu_sawicki_hook(fr0: f64, om: f64, h0: f64, nm: usize, boxl: f64, threads: usize) -> (SourceHook, FofRStats) {
    let stats: FofRStats = Arc::new(Mutex::new(Vec::new()));
    let st = stats.clone();
    let mut lat = ScalarLattice::new(nm, boxl / nm as f64, Model::HuSawicki { a: 1.0, om, fr0, h0 }, threads);
    let mut last_a: Option<f64> = None;
    let hook = move |delta: &[f64], a: f64| -> Vec<f64> {
        let model = Model::HuSawicki { a, om, fr0, h0 };
        let rho: Vec<f64> = delta.iter().map(|d| (1.0 + d).max(0.0)).collect();
        let bar = model.phi_min(1.0);
        match last_a {
            // first call: start from the background value everywhere (the local minimum is a poor start)
            None => lat.phi.iter_mut().for_each(|v| *v = bar),
            Some(a0) => {
                let bar0 = Model::HuSawicki { a: a0, om, fr0, h0 }.phi_min(1.0);
                lat.phi.iter_mut().for_each(|v| *v *= bar / bar0);
            }
        }
        lat.model = model;
        // tolerance: 1e-6 of the matter source (a^2/3) 3 H0^2 Om a^-3 for delta = 1
        let tol = 1e-6 * h0 * h0 * om / a;
        let (it, cg, res) = lat.newton_cg(&rho, tol, 40, 1e-6);
        last_a = Some(a);
        let r0 = 3.0 * h0 * h0 * (om + 4.0 * (1.0 - om));
        let rbar = 3.0 * h0 * h0 * (om / (a * a * a) + 4.0 * (1.0 - om));
        let maxr = lat.phi.iter().fold(0.0f64, |m, v| m.max(v / bar));
        st.lock().unwrap().push((a, it, cg, res, maxr));
        delta
            .iter()
            .zip(&lat.phi)
            .map(|(d, p)| {
                let dr = r0 * (fr0 / p).sqrt() - rbar;
                4.0 / 3.0 * d - a * a * a * dr / (9.0 * om * h0 * h0)
            })
            .collect()
    };
    (Box::new(hook), stats)
}
