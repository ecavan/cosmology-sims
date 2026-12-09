//! Scale-dependent modified gravity in the particle mesh: the Poisson equation's G becomes G_eff(k, a), a pure
//! multiplication in Fourier space (no screening).
//!
//!   Yukawa:     G_eff / G = 1 + beta mu_c^2 / (k^2 + mu_c^2),   mu_c = a mu   (mu: physical mass, h/Mpc)
//!   LinearFR:   G_eff / G = 1 + (1/3) k^2 / (k^2 + a^2 m^2)      (linear f(R)-type form; m: physical mass, h/Mpc)
//!
//! The Yukawa form is a generic fifth force with user-chosen strength beta and mass mu: a point mass has the potential
//! -G M (1 + beta - beta e^{-mu r}) / r, Newtonian well inside 1/mu and G (1 + beta) well beyond it (stronger on large
//! scales for beta > 0). It is not MOG cosmology: MOG's own structure-formation treatments change the background and
//! the matter content (no cold dark matter), which a G_eff(k, a) on a LCDM background cannot represent
//! (docs/modified_gravity.md).

use crate::cosmo::Background;

#[derive(Clone, Copy, Debug, PartialEq)]
pub enum ModGravity {
    Yukawa { beta: f64, mu: f64 },
    LinearFR { m: f64 },
    /// Linearised Hu-Sawicki f(R) (n = 1): the LinearFR form with the scalaron mass of the background,
    /// m^2(a) = R(a) / (6 |f_R(a)|), R(a) = 3 H0^2 (Om a^-3 + 4 (1 - Om)), f_R(a) = f_R0 (R0 / R(a))^2.
    HuSawickiLinear { fr0: f64, om: f64, h0: f64 },
    /// Linearised normal-branch DGP: G_eff / G = 1 + 1 / (3 beta(a)), beta = 1 + 2 (H/H0)(rc H0)(1 - Om(a)/2).
    DgpLinear { rc_h0: f64, om: f64 },
}

impl ModGravity {
    /// G_eff / G at comoving wavenumber k (h/Mpc) and scale factor a.
    #[inline]
    pub fn ratio(&self, k: f64, a: f64) -> f64 {
        match *self {
            ModGravity::Yukawa { beta, mu } => {
                let mc2 = (a * mu) * (a * mu);
                1.0 + beta * mc2 / (k * k + mc2)
            }
            ModGravity::LinearFR { m } => 1.0 + k * k / (3.0 * (k * k + a * a * m * m)),
            ModGravity::DgpLinear { rc_h0, om } => {
                let e2 = om / (a * a * a) + 1.0 - om;
                let om_a = om / (a * a * a) / e2;
                1.0 + 1.0 / (3.0 * (1.0 + 2.0 * e2.sqrt() * rc_h0 * (1.0 - 0.5 * om_a)))
            }
            ModGravity::HuSawickiLinear { fr0, om, h0 } => {
                let r = 3.0 * h0 * h0 * (om / (a * a * a) + 4.0 * (1.0 - om));
                let r0 = 3.0 * h0 * h0 * (om + 4.0 * (1.0 - om));
                let fr = fr0 * (r0 / r) * (r0 / r);
                let m2 = r / (6.0 * fr);
                1.0 + k * k / (3.0 * (k * k + a * a * m2))
            }
        }
    }
}

/// Linear growth D(k, a) / D(k, a_init) with G_eff(k, a), by RK4 in ln a:
///   D'' + (2 + dlnE/dlna) D' - 3/2 Om(a) [G_eff/G](k, a) D = 0,
/// starting from the GR growing mode at a_init (D' = f_GR D). Flat LCDM background.
pub fn linear_growth(bg: &Background, mg: Option<ModGravity>, k: f64, a_init: f64, a: f64) -> f64 {
    let f0 = crate::pm::growth_rate(bg, a_init);
    let n = 4000;
    let (x0, x1) = (a_init.ln(), a.ln());
    let h = (x1 - x0) / n as f64;
    let rhs = |x: f64, y: [f64; 2]| {
        let a = x.exp();
        let e2 = bg.om / (a * a * a) + 1.0 - bg.om;
        let om_a = bg.om / (a * a * a) / e2;
        let g = mg.map_or(1.0, |m| m.ratio(k, a));
        [y[1], -(2.0 - 1.5 * om_a) * y[1] + 1.5 * om_a * g * y[0]]
    };
    let mut y = [1.0, f0];
    let mut x = x0;
    for _ in 0..n {
        let k1 = rhs(x, y);
        let k2 = rhs(x + 0.5 * h, [y[0] + 0.5 * h * k1[0], y[1] + 0.5 * h * k1[1]]);
        let k3 = rhs(x + 0.5 * h, [y[0] + 0.5 * h * k2[0], y[1] + 0.5 * h * k2[1]]);
        let k4 = rhs(x + h, [y[0] + h * k3[0], y[1] + h * k3[1]]);
        for i in 0..2 {
            y[i] += h / 6.0 * (k1[i] + 2.0 * k2[i] + 2.0 * k3[i] + k4[i]);
        }
        x += h;
    }
    y[0]
}
