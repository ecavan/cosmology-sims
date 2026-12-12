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
    /// A user G_eff(k, a) / G, tabulated (see MgTable).
    Table(&'static MgTable),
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
            ModGravity::Table(t) => t.eval(k, a),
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

/// A user G_eff(k, a) / G: the values of G_eff / G - 1 on a grid uniform in ln k (nk points from lnk0, step dlnk) and
/// in ln a (na points from lna0, step dlna), flat index ia * nk + ik, interpolated with 4-point Lagrange polynomials in
/// both directions (clamped to the grid outside it). A table of zeros (G_eff = 1) is exactly GR: 1 + 0 = 1.
#[derive(Debug, PartialEq)]
pub struct MgTable {
    pub lnk0: f64,
    pub dlnk: f64,
    pub nk: usize,
    pub lna0: f64,
    pub dlna: f64,
    pub na: usize,
    pub v: Vec<f64>,
}

impl MgTable {
    pub fn eval(&self, k: f64, a: f64) -> f64 {
        use crate::cosmo::lagr4;
        let (ia, wa) = lagr4((a.ln() - self.lna0) / self.dlna, self.na);
        let (ik, wk) = lagr4((k.ln() - self.lnk0) / self.dlnk, self.nk);
        let mut s = 0.0;
        for (j, wj) in wa.iter().enumerate() {
            let row = &self.v[(ia + j) * self.nk + ik..][..4];
            s += wj * (wk[0] * row[0] + wk[1] * row[1] + wk[2] * row[2] + wk[3] * row[3]);
        }
        1.0 + s
    }
    /// Leaked so ModGravity stays Copy (one table per simulation; a few MB).
    // ponytail: leaked; an Arc if many tables are made in one process
    pub fn leak(self) -> &'static MgTable {
        assert!(self.nk >= 4 && self.na >= 4 && self.v.len() == self.nk * self.na, "table shape");
        Box::leak(Box::new(self))
    }
}

/// Linear growth D(k, a) / D(k, a_init) with G_eff(k, a), by RK4 in ln a:
///   D'' + (2 + dlnE/dlna) D' - 3/2 Om(a) [G_eff/G](k, a) D = 0,
/// starting from the GR growing mode at a_init (D' = f_GR D). Flat LCDM, or the user background of `bg`.
pub fn linear_growth(bg: &Background, mg: Option<ModGravity>, k: f64, a_init: f64, a: f64) -> f64 {
    let f0 = crate::pm::growth_rate(bg, a_init);
    let n = 4000;
    let (x0, x1) = (a_init.ln(), a.ln());
    let h = (x1 - x0) / n as f64;
    let rhs = |x: f64, y: [f64; 2]| {
        let a = x.exp();
        let g = mg.map_or(1.0, |m| m.ratio(k, a));
        if bg.ext.is_some() {
            let (e, eps) = (bg.e(a), 1e-5);
            let dlne = (bg.e(a * (1.0 + eps)).ln() - bg.e(a * (1.0 - eps)).ln()) / ((1.0 + eps).ln() - (1.0 - eps).ln());
            let om_a = bg.om * bg.matter(a) / (a * a * a * e * e);
            return [y[1], -(2.0 + dlne) * y[1] + 1.5 * om_a * g * y[0]];
        }
        let e2 = bg.om / (a * a * a) + 1.0 - bg.om;
        let om_a = bg.om / (a * a * a) / e2;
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

/// D(k, a) / D(k, a_init) and f = dlnD/dln a at each of the increasing scale factors `a_out`, from one integration of
/// the same ODE and RK4 scheme as `linear_growth` (4000 steps per ln(a_end / a_init), split over the outputs).
pub fn linear_growth_path(bg: &Background, mg: Option<ModGravity>, k: f64, a_init: f64, a_out: &[f64]) -> Vec<(f64, f64)> {
    linear_growth_path_decay(bg, mg, k, a_init, a_out, 0.0)
}

/// `linear_growth_path` with homogeneous vacuum decay into matter (running vacuum, Gomez-Valent & Sola: the vacuum is
/// unperturbed and the matter source is Psi = 3 nu H):
///   D'' + (2 + dlnE/dlna + 3 nu) D' - (3/2 Om_m(a) G_eff/G - 6 nu - 3 nu dlnE/dlna) D = 0,  Om_m(a) = Om m(a) / (a^3 E^2).
/// nu = 0 is `linear_growth_path` exactly. nu != 0 needs a user background (the running-vacuum E(a), m(a)) and starts
/// on the matter-era growing mode f = 1 - 3 nu.
pub fn linear_growth_path_decay(bg: &Background, mg: Option<ModGravity>, k: f64, a_init: f64, a_out: &[f64], nu: f64)
                                -> Vec<(f64, f64)> {
    assert!(nu == 0.0 || bg.ext.is_some(), "vacuum decay needs the running-vacuum background");
    let f0 = if nu == 0.0 { crate::pm::growth_rate(bg, a_init) } else { 1.0 - 3.0 * nu };
    let rhs = |x: f64, y: [f64; 2]| {
        let a = x.exp();
        let g = mg.map_or(1.0, |m| m.ratio(k, a));
        if bg.ext.is_some() {
            let (e, eps) = (bg.e(a), 1e-5);
            let dlne = (bg.e(a * (1.0 + eps)).ln() - bg.e(a * (1.0 - eps)).ln()) / ((1.0 + eps).ln() - (1.0 - eps).ln());
            let om_a = bg.om * bg.matter(a) / (a * a * a * e * e);
            if nu != 0.0 {
                return [y[1], -(2.0 + dlne + 3.0 * nu) * y[1] + (1.5 * om_a * g - 6.0 * nu - 3.0 * nu * dlne) * y[0]];
            }
            return [y[1], -(2.0 + dlne) * y[1] + 1.5 * om_a * g * y[0]];
        }
        let e2 = bg.om / (a * a * a) + 1.0 - bg.om;
        let om_a = bg.om / (a * a * a) / e2;
        [y[1], -(2.0 - 1.5 * om_a) * y[1] + 1.5 * om_a * g * y[0]]
    };
    let mut y = [1.0, f0];
    let mut x = a_init.ln();
    let mut out = Vec::with_capacity(a_out.len());
    let span = a_out.last().map_or(1.0, |a| (a.ln() - x).max(1e-12));
    for &a in a_out {
        let x1 = a.ln();
        assert!(x1 >= x, "a_out must increase from a_init");
        let n = ((4000.0 * (x1 - x) / span).ceil() as usize).max(1);
        let h = (x1 - x) / n as f64;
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
        x = x1;
        out.push((y[0], y[1] / y[0]));
    }
    out
}
