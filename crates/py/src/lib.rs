//! cosmology_sims._core: the Rust crates exposed to Python. The friendly API is in python/cosmology_sims.

use ::background as bgcore;
use bgcore::effective::{anchored_omega_m, fit_cpl, w_eff, Z_STAR};
use bgcore::{Cosmo, DarkEnergy};
use fields::pm_coupling::run_with_pm;
use fields::symmetron::{DensityBracket, Model, Symmetron};
use gravity::cosmo::Background as PmBackground;
use gravity::ics::{linear_field as lin_field, transfer_eh_nowiggle, LinearSpectrum};
use gravity::pm::{Pm, PmSchedule};
use numpy::{PyArray1, PyArray2, PyArray3, PyArrayMethods, PyReadonlyArray1, PyReadonlyArray3, PyUntypedArrayMethods};
use pyo3::exceptions::PyValueError;
use pyo3::prelude::*;
use std::collections::HashMap;

// ---------------------------------------------------------------- background (cosmo_bg.Cosmology, unchanged API)

#[pyclass(name = "Background", skip_from_py_object)]
#[derive(Clone)]
struct PyBackground {
    inner: Cosmo,
}

#[pymethods]
impl PyBackground {
    #[new]
    #[pyo3(signature = (h=0.6736, ombh2=0.02237, omch2=0.1200, neff=3.044, tcmb=2.7255, model="lcdm", w0=-1.0, wa=0.0, nu=0.0, m_nu=0.0, z1=1.0, z2=2.0))]
    #[allow(clippy::too_many_arguments)]
    fn new(h: f64, ombh2: f64, omch2: f64, neff: f64, tcmb: f64, model: &str, w0: f64, wa: f64, nu: f64, m_nu: f64,
           z1: f64, z2: f64) -> PyResult<Self> {
        let de = DarkEnergy::from_name(model, w0, wa, nu, z1, z2).map_err(PyValueError::new_err)?;
        Ok(PyBackground { inner: Cosmo { h, omega_b: ombh2, omega_c: omch2, t_cmb: tcmb, n_eff: neff, m_nu, de } })
    }
    fn e_of_z(&self, zs: Vec<f64>) -> Vec<f64> {
        zs.iter().map(|&z| self.inner.e_of_z(z)).collect()
    }
    fn d_m(&self, zs: Vec<f64>) -> Vec<f64> {
        self.inner.d_c_many(&zs)
    }
    fn d_h(&self, zs: Vec<f64>) -> Vec<f64> {
        zs.iter().map(|&z| self.inner.d_h(z)).collect()
    }
    fn d_l(&self, zs: Vec<f64>) -> Vec<f64> {
        zs.iter().zip(self.inner.d_c_many(&zs)).map(|(&z, d)| (1.0 + z) * d).collect()
    }
    fn d_v(&self, zs: Vec<f64>) -> Vec<f64> {
        zs.iter().map(|&z| self.inner.d_v(z)).collect()
    }
    fn z_drag_eh98(&self) -> f64 {
        self.inner.z_drag_eh98()
    }
    /// Sound horizon r_s(z) [Mpc] without recombination physics (use ratios).
    fn sound_horizon(&self, z: f64) -> f64 {
        self.inner.sound_horizon(z)
    }
    fn r_d_integral(&self) -> f64 {
        self.inner.r_d_integral()
    }
    fn omegas(&self) -> HashMap<&'static str, f64> {
        let o = self.inner.omegas();
        HashMap::from([("b", o.b), ("c", o.c), ("gamma", o.gamma), ("nu", o.nu), ("r", o.r), ("nu_m", o.nu_m), ("de", o.de)])
    }
    /// Observer's effective w(z) with matter anchored at z_anchor.
    #[pyo3(signature = (zs, z_anchor=Z_STAR))]
    fn w_eff(&self, zs: Vec<f64>, z_anchor: f64) -> Vec<f64> {
        let om = anchored_omega_m(&self.inner, z_anchor);
        zs.iter().map(|&z| w_eff(&self.inner, 1.0 / (1.0 + z), om)).collect()
    }
    /// CPL projection (w0, wa, rms) of the observer's dark energy over (0, z_max].
    #[pyo3(signature = (z_max=2.5, n=400, z_anchor=Z_STAR))]
    fn fit_cpl(&self, z_max: f64, n: usize, z_anchor: f64) -> Option<(f64, f64, f64)> {
        let om = anchored_omega_m(&self.inner, z_anchor);
        fit_cpl(&self.inner, om, z_max, n).map(|f| (f.w0, f.wa, f.rms))
    }
    fn __repr__(&self) -> String {
        format!("{:?}", self.inner)
    }
}

// ---------------------------------------------------------------- linear field and spectrum

fn spec(om: f64, ob: f64, h: f64, ns: f64, sigma8: f64) -> LinearSpectrum {
    LinearSpectrum { om, ob, h, ns, sigma8 }
}

fn contiguous<T: numpy::Element + Clone, D: numpy::ndarray::Dimension>(a: &numpy::PyReadonlyArray<'_, T, D>, what: &str) -> PyResult<Vec<T>> {
    a.as_slice().map(|s| s.to_vec()).map_err(|_| PyValueError::new_err(format!("{what} must be C-contiguous")))
}

/// Gaussian linear density contrast today on an n^3 grid (gravity::ics; same draws as make_density.py).
#[pyfunction]
#[pyo3(signature = (n, boxl, seed, smooth=0.0, om=0.315, ob=0.049, h=0.674, ns=0.965, sigma8=0.811, threads=4, fixed=false))]
#[allow(clippy::too_many_arguments)]
fn linear_field<'py>(py: Python<'py>, n: usize, boxl: f64, seed: u64, smooth: f64, om: f64, ob: f64, h: f64, ns: f64,
                     sigma8: f64, threads: usize, fixed: bool) -> PyResult<Bound<'py, PyArray3<f64>>> {
    if !n.is_power_of_two() {
        return Err(PyValueError::new_err("n must be a power of two"));
    }
    let s = spec(om, ob, h, ns, sigma8);
    let g = if fixed {
        let amp = s.amplitude();
        let pk = |k: f64| amp * k.powf(s.ns) * transfer_eh_nowiggle(k, s.om, s.ob, s.h).powi(2);
        py.detach(|| gravity::ics::linear_field_opts(n, boxl, seed, smooth, pk, threads, true))
    } else {
        py.detach(|| lin_field(n, boxl, seed, smooth, &s, threads)).0
    };
    PyArray1::from_vec(py, g).reshape([n, n, n])
}

/// Gaussian linear density contrast today from a tabulated P(k) (k in h/Mpc, P in (Mpc/h)^3; interpolated in
/// ln k - ln P). Same white noise per seed as `linear_field`.
#[pyfunction]
#[pyo3(signature = (n, boxl, seed, k, p, smooth=0.0, threads=4, fixed=false))]
#[allow(clippy::too_many_arguments)]
fn linear_field_table<'py>(py: Python<'py>, n: usize, boxl: f64, seed: u64, k: Vec<f64>, p: Vec<f64>, smooth: f64,
                           threads: usize, fixed: bool) -> PyResult<Bound<'py, PyArray3<f64>>> {
    if !n.is_power_of_two() {
        return Err(PyValueError::new_err("n must be a power of two"));
    }
    let t = gravity::ics::TabulatedPk::new(&k, &p).map_err(PyValueError::new_err)?;
    let g = py.detach(|| gravity::ics::linear_field_opts(n, boxl, seed, smooth, |kk| t.pk(kk), threads, fixed));
    PyArray1::from_vec(py, g).reshape([n, n, n])
}

/// Linear P(k) today in (Mpc/h)^3 (EH no-wiggle, normalised to sigma8), k in h/Mpc.
#[pyfunction]
#[pyo3(signature = (k, om=0.315, ob=0.049, h=0.674, ns=0.965, sigma8=0.811))]
fn linear_pk(k: Vec<f64>, om: f64, ob: f64, h: f64, ns: f64, sigma8: f64) -> Vec<f64> {
    let s = spec(om, ob, h, ns, sigma8);
    let a = s.amplitude();
    k.iter().map(|&k| if k > 0.0 { a * k.powf(ns) * transfer_eh_nowiggle(k, om, ob, h).powi(2) } else { 0.0 }).collect()
}

/// Linear growth factor D(a), D(1) = 1 (the particle mesh's flat LCDM background).
#[pyfunction]
fn growth(om: f64, a: f64) -> f64 {
    PmBackground::lcdm(om).growth(a)
}

/// (D1, f1, D2, f2): linear and second-order growth and their log rates (D1(1) = 1), flat LCDM.
#[pyfunction]
fn growth2(om: f64, a: f64) -> (f64, f64, f64, f64) {
    gravity::lpt2::growth2(&PmBackground::lcdm(om), a)
}

fn mod_gravity(kind: &str, p1: f64, p2: f64) -> PyResult<Option<gravity::mg::ModGravity>> {
    use gravity::mg::ModGravity;
    Ok(match kind {
        "gr" => None,
        "yukawa" => Some(ModGravity::Yukawa { beta: p1, mu: p2 }),
        "fr" => Some(ModGravity::LinearFR { m: p1 }),
        "hs_linear" => Some(ModGravity::HuSawickiLinear { fr0: p1, om: p2, h0: 1.0 / gravity::cosmo::HUBBLE_LENGTH }),
        "dgp_linear" => Some(ModGravity::DgpLinear { rc_h0: p1, om: p2 }),
        _ => return Err(PyValueError::new_err("kind must be gr, yukawa, fr or hs_linear")),
    })
}

/// Linear growth D(k, a) / D(k, a_init) per k with G_eff(k, a) (gravity::mg::linear_growth).
#[pyfunction]
#[pyo3(signature = (om, kind, ks, a_init, a, p1=0.0, p2=0.0))]
fn mg_linear_growth(om: f64, kind: &str, ks: Vec<f64>, a_init: f64, a: f64, p1: f64, p2: f64) -> PyResult<Vec<f64>> {
    let mg = mod_gravity(kind, p1, p2)?;
    let bg = PmBackground::lcdm(om);
    Ok(ks.iter().map(|&k| gravity::mg::linear_growth(&bg, mg, k, a_init, a)).collect())
}

/// D(k, a) / D(k, a_init) and f(k, a) at increasing scale factors `a_out`, per k, for a background (LCDM or a user
/// E(a), m(a)) and a G_eff: kind as `mg_linear_growth`, or "table" with `table` = (lnk0, dlnk, nk, lna0, dlna, na, v).
/// `decay_nu` != 0: homogeneous vacuum decay (running vacuum, Psi = 3 nu H; `linear_growth_path_decay`), user background only.
/// Returns a list over k of lists over a of (D, f).
#[pyfunction]
#[pyo3(signature = (om, kind, ks, a_init, a_out, p1=0.0, p2=0.0, table=None, e_fn=None, m_fn=None, decay_nu=0.0))]
#[allow(clippy::too_many_arguments, clippy::type_complexity)]
fn growth_path(py: Python<'_>, om: f64, kind: &str, ks: Vec<f64>, a_init: f64, a_out: Vec<f64>, p1: f64, p2: f64,
               table: Option<(f64, f64, usize, f64, f64, usize, Vec<f64>)>, e_fn: Option<Py<PyAny>>, m_fn: Option<Py<PyAny>>,
               decay_nu: f64) -> PyResult<Vec<Vec<(f64, f64)>>> {
    let mg = match table {
        Some((lnk0, dlnk, nk, lna0, dlna, na, v)) => {
            if nk < 4 || na < 4 || v.len() != nk * na {
                return Err(PyValueError::new_err("table shape"));
            }
            Some(gravity::mg::ModGravity::Table(gravity::mg::MgTable { lnk0, dlnk, nk, lna0, dlna, na, v }.leak()))
        }
        None => mod_gravity(kind, p1, p2)?,
    };
    if a_out.windows(2).any(|w| w[1] < w[0]) || a_out.first().is_some_and(|&a| a < a_init) {
        return Err(PyValueError::new_err("a_out must increase from a_init"));
    }
    let bg = pm_background(om, e_fn, m_fn);
    let custom = bg.ext.is_some();
    if decay_nu != 0.0 && !custom {
        return Err(PyValueError::new_err("decay_nu needs the running-vacuum background (e_fn, m_fn)"));
    }
    let run = || ks.iter().map(|&k| gravity::mg::linear_growth_path_decay(&bg, mg, k, a_init, &a_out, decay_nu)).collect();
    // a user E(a) calls back into Python, so the GIL stays held
    Ok(if custom { run() } else { py.detach(run) })
}

/// Power spectrum of a grid in shells one fundamental wide: (k, P, modes). `order` divides out the assignment window.
#[pyfunction]
#[pyo3(signature = (grid, boxl, order=0, threads=4))]
fn power_spectrum(py: Python<'_>, grid: PyReadonlyArray3<f64>, boxl: f64, order: i32, threads: usize) -> PyResult<(Vec<f64>, Vec<f64>, Vec<usize>)> {
    let n = grid.shape()[0];
    let g = contiguous(&grid, "grid")?;
    let r = py.detach(|| analysis::power_spectrum(&g, n, boxl, order, threads));
    Ok((r.iter().map(|v| v.0).collect(), r.iter().map(|v| v.1).collect(), r.iter().map(|v| v.2).collect()))
}

// ---------------------------------------------------------------- particle mesh

#[pyclass(name = "Pm")]
struct PyPm {
    inner: Pm,
    fofr: Option<fields::fofr::FofRStats>,
    ndgp: Option<fields::ndgp::NdgpStats>,
    hook_state: Option<fields::fofr::HookState>,
}

/// A Python callable of one float as a Rust closure (the GIL is taken for each call; the PM releases it).
fn py_fn(f: Py<PyAny>, what: &'static str) -> Box<dyn Fn(f64) -> f64 + Send + Sync> {
    Box::new(move |a: f64| {
        Python::attach(|py| f.call1(py, (a,)).and_then(|v| v.extract::<f64>(py)))
            .unwrap_or_else(|e| panic!("user {what}({a}) failed: {e}"))
    })
}

/// The PM background: flat LCDM, or a user E(a) (and matter dilution m(a); default 1).
fn pm_background(om: f64, e_fn: Option<Py<PyAny>>, m_fn: Option<Py<PyAny>>) -> PmBackground {
    match e_fn {
        None => PmBackground::lcdm(om),
        Some(e) => {
            let m = m_fn.map_or_else(|| Box::new(|_: f64| 1.0) as Box<dyn Fn(f64) -> f64 + Send + Sync>, |m| py_fn(m, "matter"));
            PmBackground::custom(om, gravity::cosmo::BgExt::new(om, py_fn(e, "E"), m))
        }
    }
}

#[pymethods]
impl PyPm {
    /// Particles on the np^3 grid of `delta0` (linear contrast today), displaced to a_init with the Zel'dovich
    /// approximation (lpt = 1) or 2LPT (lpt = 2). Force mesh = np^3.
    #[new]
    /// e_fn, m_fn: optional user background E(a) and matter dilution a^3 rho_m(a) / rho_m0 (gravity::cosmo::BgExt).
    /// cola: COLA stepping (gravity::pm::Cola) from the same start.
    #[pyo3(signature = (delta0, boxl, om=0.315, a_init=0.02, threads=4, deconv=2, lpt=1, e_fn=None, m_fn=None, cola=false))]
    #[allow(clippy::too_many_arguments)]
    fn new(py: Python<'_>, delta0: PyReadonlyArray3<f64>, boxl: f64, om: f64, a_init: f64, threads: usize, deconv: i32, lpt: u8,
           e_fn: Option<Py<PyAny>>, m_fn: Option<Py<PyAny>>, cola: bool) -> PyResult<Self> {
        let np = delta0.shape()[0];
        let d = contiguous(&delta0, "delta0")?;
        let bg = pm_background(om, e_fn, m_fn);
        if cola {
            if lpt != 1 && lpt != 2 {
                return Err(PyValueError::new_err("lpt must be 1 or 2"));
            }
            let inner = if bg.ext.is_some() {
                Pm::cola_start(np, np, boxl, bg, &d, a_init, threads, deconv, lpt)
            } else {
                py.detach(|| Pm::cola_start(np, np, boxl, bg, &d, a_init, threads, deconv, lpt))
            };
            return Ok(PyPm { inner, fofr: None, ndgp: None, hook_state: None });
        }
        let inner = match lpt {
            1 => py.detach(|| Pm::zeldovich(np, np, boxl, bg, &d, a_init, threads, deconv)),
            2 => py.detach(|| Pm::lpt2(np, np, boxl, bg, &d, a_init, threads, deconv)),
            _ => return Err(PyValueError::new_err("lpt must be 1 (Zel'dovich) or 2 (2LPT)")),
        };
        Ok(PyPm { inner, fofr: None, ndgp: None, hook_state: None })
    }
    /// A particle set from a saved state (positions, momenta, forces for those positions, a): continues bitwise.
    #[staticmethod]
    #[pyo3(signature = (x, p, g, a, boxl, om=0.315, threads=4, deconv=2, e_fn=None, m_fn=None))]
    #[allow(clippy::too_many_arguments)]
    fn from_state(x: numpy::PyReadonlyArray2<f32>, p: numpy::PyReadonlyArray2<f32>, g: numpy::PyReadonlyArray2<f32>, a: f64, boxl: f64,
                  om: f64, threads: usize, deconv: i32, e_fn: Option<Py<PyAny>>, m_fn: Option<Py<PyAny>>) -> PyResult<Self> {
        let (x, p, g) = (contiguous(&x, "x")?, contiguous(&p, "p")?, contiguous(&g, "g")?);
        let np = ((x.len() / 3) as f64).cbrt().round() as usize;
        if 3 * np * np * np != x.len() || p.len() != x.len() || g.len() != x.len() {
            return Err(PyValueError::new_err("x, p, g must be (np^3, 3) arrays"));
        }
        let inner = Pm::from_parts(np, np, boxl, pm_background(om, e_fn, m_fn), a, x, p, g, threads, deconv);
        Ok(PyPm { inner, fofr: None, ndgp: None, hook_state: None })
    }
    /// Paper 3, reading B: uniform exchange (gravity::pm::Exchange). mode 1 = B1 (created with the local flow),
    /// 2 = B2 (created at rest), 3 = B1p (created mass given to existing particles, uniform per volume); target(a) = a^3 rho_m(a) / rho_m0 (usually the background's m(a)); massless: injected
    /// particles weigh nothing (test). Call before the first step.
    /// flow_mesh (B1 flow-momentum mesh, 0 = force mesh) and split (created particles per unit weight) are diagnostics.
    #[pyo3(signature = (mode, target, massless=false, flow_mesh=0, split=1))]
    fn set_exchange(&mut self, py: Python<'_>, mode: u8, target: Py<PyAny>, massless: bool, flow_mesh: usize, split: usize) -> PyResult<()> {
        if !(1..=3).contains(&mode) {
            return Err(PyValueError::new_err("mode is 1 (B1), 2 (B2) or 3 (B1p)"));
        }
        if self.inner.cola.is_some() {
            return Err(PyValueError::new_err("exchange is for plain PM"));
        }
        if split == 0 {
            return Err(PyValueError::new_err("split >= 1"));
        }
        let mut ex = gravity::pm::Exchange::new(mode, py_fn(target, "exchange target"), self.inner.a, self.inner.particles(), massless);
        ex.flow_nm = flow_mesh;
        ex.split = split;
        self.inner.set_exchange(ex);
        Ok(())
    }
    /// Multiply every momentum by s (plain PM, before the first step): sets the initial growth rate of a run whose
    /// gravity the core's IC table does not know (running G, mg = g(a)); s = f_true(a_init) / f_core(a_init).
    fn scale_momenta(&mut self, s: f32) -> PyResult<()> {
        if self.inner.cola.is_some() {
            return Err(PyValueError::new_err("scale_momenta is for plain PM"));
        }
        for v in self.inner.p.iter_mut() {
            *v *= s;
        }
        Ok(())
    }
    /// Particle weights (N,) in units of an initial particle (all 1 if none were set).
    fn weights<'py>(&self, py: Python<'py>) -> Bound<'py, PyArray1<f32>> {
        if self.inner.w.is_empty() {
            PyArray1::from_vec(py, vec![1.0f32; self.inner.particles()])
        } else {
            PyArray1::from_slice(py, &self.inner.w)
        }
    }
    /// Exchange bookkeeping: total weight, intended weight, n0, m_init, injected, misplaced (units rho_m0 V).
    fn exchange_stats(&self) -> Option<HashMap<&'static str, f64>> {
        let tot: f64 = if self.inner.w.is_empty() { self.inner.particles() as f64 } else { self.inner.w.iter().map(|&v| v as f64).sum() };
        self.inner.exchange.as_ref().map(|e| HashMap::from([
            ("total_weight", tot), ("intended_weight", e.intended), ("n0", e.n0 as f64), ("m_init", e.m_init),
            ("injected", e.injected as f64), ("misplaced", e.misplaced), ("particles", self.inner.particles() as f64),
        ]))
    }
    /// Forces g = -grad(phi~) at the particles (N, 3), f32: part of the state for a bitwise restart.
    fn forces<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyArray2<f32>>> {
        PyArray1::from_slice(py, &self.inner.g).reshape([self.inner.g.len() / 3, 3])
    }
    /// D(a) of this run's background (D(1) = 1) and its rate dlnD/dlna.
    fn growth(&self, a: f64) -> (f64, f64) {
        (self.inner.bg.growth(a), gravity::pm::growth_rate(&self.inner.bg, a))
    }
    /// The screened-gravity solver's state (field on the mesh, a of its last solve; NaN before the first), or None.
    fn hook_state<'py>(&self, py: Python<'py>) -> Option<(Bound<'py, PyArray1<f64>>, f64)> {
        self.hook_state.as_ref().map(|s| {
            let g = s.lock().unwrap();
            (PyArray1::from_slice(py, &g.0), g.1)
        })
    }
    fn set_hook_state(&mut self, field: PyReadonlyArray1<f64>, last_a: f64) -> PyResult<()> {
        let s = self.hook_state.as_ref().ok_or_else(|| PyValueError::new_err("no screened-gravity solver"))?;
        let mut g = s.lock().unwrap();
        let f = field.as_slice()?;
        if f.len() != g.0.len() {
            return Err(PyValueError::new_err("field size"));
        }
        g.0.copy_from_slice(f);
        g.1 = last_a;
        Ok(())
    }
    /// A user G_eff(k, a) / G: values of G_eff / G - 1 on a grid uniform in ln k and ln a, shape (na, nk), flattened.
    #[allow(clippy::too_many_arguments)]
    fn set_mod_gravity_table(&mut self, py: Python<'_>, lnk0: f64, dlnk: f64, nk: usize, lna0: f64, dlna: f64, na: usize, v: Vec<f64>) -> PyResult<()> {
        if nk < 4 || na < 4 || v.len() != nk * na {
            return Err(PyValueError::new_err("table must be (na, nk) with na, nk >= 4"));
        }
        let t = gravity::mg::MgTable { lnk0, dlnk, nk, lna0, dlna, na, v }.leak();
        let p = &mut self.inner;
        py.detach(|| p.set_mod_gravity(Some(gravity::mg::ModGravity::Table(t))));
        Ok(())
    }
    #[getter]
    fn a(&self) -> f64 {
        self.inner.a
    }
    #[getter]
    fn np(&self) -> usize {
        self.inner.np
    }
    /// One kick-drift-kick step to scale factor a1.
    fn step_to(&mut self, py: Python<'_>, a1: f64) {
        let p = &mut self.inner;
        py.detach(|| p.step_to(a1));
    }
    /// Steps uniform in ln a from the current a to a_end.
    fn run_to(&mut self, py: Python<'_>, a_end: f64, steps: usize) {
        let p = &mut self.inner;
        py.detach(|| p.run_to(a_end, steps));
    }
    /// Comoving positions (N, 3), Mpc/h, f32.
    fn positions<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyArray2<f32>>> {
        PyArray1::from_slice(py, &self.inner.x).reshape([self.inner.x.len() / 3, 3])
    }
    /// Momenta p = a^2 dx/dt (N, 3), f32 (for COLA: the relative momentum plus the LPT one).
    fn momenta<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyArray2<f32>>> {
        let m = self.inner.momenta();
        PyArray1::from_slice(py, &m).reshape([m.len() / 3, 3])
    }
    /// The stored momentum array as is (for COLA the momentum relative to the LPT trajectory): checkpoint state.
    fn raw_momenta<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyArray2<f32>>> {
        PyArray1::from_slice(py, &self.inner.p).reshape([self.inner.p.len() / 3, 3])
    }
    /// The COLA LPT displacements (psi1, psi2; psi2 empty for a Zel'dovich start), or None for plain PM.
    fn cola_state<'py>(&self, py: Python<'py>) -> Option<(Bound<'py, PyArray1<f32>>, Bound<'py, PyArray1<f32>>)> {
        self.inner.cola.as_ref().map(|c| (PyArray1::from_slice(py, &c.psi1), PyArray1::from_slice(py, &c.psi2)))
    }
    /// Restore COLA stepping on a particle set made with from_state (whose p is then the relative momentum).
    fn set_cola_state(&mut self, psi1: PyReadonlyArray1<f32>, psi2: PyReadonlyArray1<f32>) -> PyResult<()> {
        let (a, b) = (psi1.as_slice()?.to_vec(), psi2.as_slice()?.to_vec());
        if a.len() != self.inner.p.len() || !(b.is_empty() || b.len() == a.len()) {
            return Err(PyValueError::new_err("psi sizes"));
        }
        self.inner.cola = Some(gravity::pm::Cola { psi1: a, psi2: b });
        Ok(())
    }
    /// 1 + delta on an n^3 grid (TSC), Gaussian-filtered with radius r_s (Mpc/h; 0 = none).
    #[pyo3(signature = (n, r_s=0.0))]
    fn density<'py>(&self, py: Python<'py>, n: usize, r_s: f64) -> PyResult<Bound<'py, PyArray3<f64>>> {
        let p = &self.inner;
        let d = py.detach(|| p.density(n, r_s));
        PyArray1::from_vec(py, d).reshape([n, n, n])
    }
    /// Mass deposit (1 + delta) with assignment order 1 (NGP), 2 (CIC) or 3 (TSC), unfiltered.
    #[pyo3(signature = (n, order=3))]
    fn deposit<'py>(&self, py: Python<'py>, n: usize, order: i32) -> PyResult<Bound<'py, PyArray3<f64>>> {
        let p = &self.inner;
        let d = py.detach(|| p.deposit(n, order));
        PyArray1::from_vec(py, d).reshape([n, n, n])
    }
    fn release_buffers(&mut self) {
        self.inner.release_buffers();
    }
    /// Modified gravity in the Poisson solve: kind "gr", "yukawa" (beta, mu) or "fr" (m, unused); masses physical, h/Mpc.
    #[pyo3(signature = (kind, p1=0.0, p2=0.0))]
    fn set_mod_gravity(&mut self, py: Python<'_>, kind: &str, p1: f64, p2: f64) -> PyResult<()> {
        let mg = mod_gravity(kind, p1, p2)?;
        let p = &mut self.inner;
        py.detach(|| p.set_mod_gravity(mg));
        Ok(())
    }
    /// Screened Hu-Sawicki f(R) (n = 1): f_R solved on the force mesh at every force calculation (fields::fofr).
    /// compute: recompute the force now (False when restoring a saved state, whose forces are kept).
    #[pyo3(signature = (fr0, compute=true))]
    fn set_hu_sawicki(&mut self, py: Python<'_>, fr0: f64, compute: bool) {
        let p = &mut self.inner;
        let (hook, stats, state) = fields::fofr::hu_sawicki_hook(fr0, p.bg.om, p.bg.h0, p.nm, p.boxl, p.threads);
        p.source = Some(hook);
        self.fofr = Some(stats);
        self.hook_state = Some(state);
        let p = &mut self.inner;
        if compute {
            py.detach(|| p.compute_force());
        }
    }
    /// Normal-branch DGP with Vainshtein screening (fields::ndgp), crossover scale rc_h0 = r_c H0.
    #[pyo3(signature = (rc_h0, compute=true))]
    fn set_ndgp(&mut self, py: Python<'_>, rc_h0: f64, compute: bool) {
        let p = &mut self.inner;
        let (hook, stats, state) = fields::ndgp::ndgp_hook(rc_h0, p.bg.om, p.bg.h0, p.nm, p.boxl, p.threads);
        p.source = Some(hook);
        self.ndgp = Some(stats);
        self.hook_state = Some(state);
        let p = &mut self.inner;
        if compute {
            py.detach(|| p.compute_force());
        }
    }
    /// nDGP solver statistics per force calculation: (a, Newton steps, Krylov iterations, residual).
    fn ndgp_stats(&self) -> Vec<(f64, usize, usize, f64)> {
        self.ndgp.as_ref().map_or(Vec::new(), |s| s.lock().unwrap().clone())
    }
    /// f(R) solver statistics per force calculation: (a, Newton steps, CG iterations, residual, max phi / phi_bar).
    fn fofr_stats(&self) -> Vec<(f64, usize, usize, f64, f64)> {
        self.fofr.as_ref().map_or(Vec::new(), |s| s.lock().unwrap().clone())
    }
    /// Write a Gadget-2 format-1 snapshot (kpc/h, km/s, 1e10 M_sun/h; type-1 particles, IDs 1..N).
    fn write_gadget(&self, path: &str, particle_mass: f64, h: f64) -> PyResult<()> {
        gravity::gadget::write_snapshot(path, &self.inner, particle_mass, h).map(|_| ()).map_err(|e| PyValueError::new_err(e.to_string()))
    }
}

// ---------------------------------------------------------------- symmetron on the particle-mesh density

/// The symmetron field on a particle-mesh density, set up exactly as `symm --density pm`.
#[pyclass(name = "SymmetronPm")]
struct PySymmetronPm {
    s: Symmetron,
    p: Pm,
    sched: PmSchedule,
    g32: Vec<f32>,
    refresh: usize,
    r_s: f64,
}

#[pymethods]
impl PySymmetronPm {
    #[new]
    #[pyo3(signature = (delta0, boxl, n, lc, zstar, z_end, r_s, om=0.315, pmsteps=200, pm_a_init=0.02, a_init=None,
                        deconv=2, cap=30.0, cfl=0.4, refresh=4, amp=1e-4, lseed=1, noise=0, threads=4))]
    #[allow(clippy::too_many_arguments)]
    fn new(py: Python<'_>, delta0: PyReadonlyArray3<f64>, boxl: f64, n: usize, lc: f64, zstar: f64, z_end: f64, r_s: f64,
           om: f64, pmsteps: usize, pm_a_init: f64, a_init: Option<f64>, deconv: i32, cap: f64, cfl: f64, refresh: usize,
           amp: f64, lseed: u64, noise: u64, threads: usize) -> PyResult<Self> {
        let np = delta0.shape()[0];
        let d = contiguous(&delta0, "delta0")?;
        let dx = boxl / n as f64;
        if dx > 0.75 * lc {
            return Err(PyValueError::new_err(format!("lattice too coarse: need dx <= 0.75 L_C (dx = {dx}, L_C = {lc})")));
        }
        let a_star = 1.0 / (1.0 + zstar);
        let a_init = a_init.unwrap_or((0.4 * a_star).min(0.3));
        if pm_a_init > a_init {
            return Err(PyValueError::new_err("pm_a_init must not be after a_init"));
        }
        let m = Model { n, dx, dt: cfl * dx, lc, a_star, eps_cap: cap, threads, bg: PmBackground::lcdm(om) };
        let out = py.detach(move || {
            // as symm.rs (--density pm)
            let mut p = Pm::zeldovich(np, np, boxl, m.bg, &d, pm_a_init, threads, deconv);
            let mut sched = PmSchedule { a0: pm_a_init, a_end: 1.0 / (1.0 + z_end), steps: pmsteps, j: 0 };
            while sched.a(sched.j + 1) <= a_init {
                sched.j += 1;
                p.step_to(sched.a(sched.j));
            }
            let (mut d0, mut d1) = (vec![0.0f32; n * n * n], vec![0.0f32; n * n * n]);
            p.density_into(n, r_s, &mut d0);
            let a0 = p.a;
            sched.j += 1;
            p.step_to(sched.a(sched.j));
            p.density_into(n, r_s, &mut d1);
            p.release_buffers();
            let b = DensityBracket { a0, a1: p.a, d0, d1 };
            let g32 = b.d0.clone();
            let mut s = Symmetron::new(m, g32.iter().map(|&v| v as f64).collect(), a_init);
            s.g = Vec::new();
            s.dens = Some(b);
            s.seed(amp, 1000 * lseed + 7919 * noise + 13);
            (s, p, sched, g32)
        });
        Ok(PySymmetronPm { s: out.0, p: out.1, sched: out.2, g32: out.3, refresh, r_s })
    }
    #[getter]
    fn a(&self) -> f64 {
        self.s.a
    }
    #[getter]
    fn g_rms(&self) -> f64 {
        self.s.g_var.sqrt()
    }
    /// Evolve field and particles to redshift z.
    fn run_to(&mut self, py: Python<'_>, z: f64) {
        let (s, p, sched, refresh, r_s) = (&mut self.s, &mut self.p, &mut self.sched, self.refresh, self.r_s);
        py.detach(|| {
            run_with_pm(s, p, sched, 1.0 / (1.0 + z), refresh, r_s);
            p.release_buffers();
        });
    }
    /// eps(x) at the current time, as symm evaluates it at an output.
    fn eps<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyArray3<f64>>> {
        let n = self.s.m.n;
        let a = self.s.dens.as_ref().map_or(self.s.a, |b| self.s.a.min(b.a1));
        PyArray1::from_vec(py, self.s.eps_field(a)).reshape([n, n, n])
    }
    fn chi<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyArray3<f64>>> {
        let n = self.s.m.n;
        PyArray1::from_slice(py, &self.s.chi).reshape([n, n, n])
    }
    /// 1 + delta at the start of the field run (the density `measure` uses for basins), f32 values as f64.
    fn start_density<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyArray3<f64>>> {
        let n = self.s.m.n;
        PyArray1::from_vec(py, self.g32.iter().map(|&v| v as f64).collect()).reshape([n, n, n])
    }
    /// The particle positions (N, 3).
    fn positions<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyArray2<f32>>> {
        PyArray1::from_slice(py, &self.p.x).reshape([self.p.x.len() / 3, 3])
    }
    /// symm's CSV row as a dict (same rule and numbers).
    #[pyo3(signature = (deep=0.1))]
    fn measure(&self, py: Python<'_>, deep: f64) -> HashMap<&'static str, f64> {
        let s = &self.s;
        let g32 = &self.g32;
        py.detach(|| {
            let n = s.m.n;
            let eps = s.eps_field(s.dens.as_ref().map_or(s.a, |b| s.a.min(b.a1)));
            let g64: Vec<f64> = g32.iter().map(|&v| v as f64).collect();
            let o = analysis::measure(n, &g64, &s.chi, |f| eps[f], deep);
            let boxl = s.m.dx * n as f64;
            let mean_abs = s.chi.iter().map(|v| v.abs()).sum::<f64>() / s.chi.len() as f64;
            outcome_dict(&o, s.a, o.wall_links_condensed as f64 * s.m.dx * s.m.dx / boxl.powi(3), mean_abs)
        })
    }
}

fn outcome_dict(o: &analysis::Outcome, a: f64, area: f64, mean_abs: f64) -> HashMap<&'static str, f64> {
    HashMap::from([
        ("a", a), ("broken_frac", o.broken_frac), ("void_pieces", o.void_pieces as f64), ("pieces_condensed", o.pieces_condensed as f64),
        ("wall_links", o.wall_links as f64), ("wall_links_condensed", o.wall_links_condensed as f64), ("wall_area_per_volume", area),
        ("domains", o.domains as f64), ("domains_condensed", o.domains_condensed as f64), ("mean_abs_chi", mean_abs),
        ("minima_below", o.minima_below as f64), ("basin_links", o.basin_links as f64), ("largest_piece_frac", o.largest_piece_frac),
    ])
}

/// Friends-of-friends groups of positions (N, 3) in a periodic box with linking length `ll`: (group id per particle,
/// group sizes). Ids are numbered by each group's lowest particle index.
#[pyfunction]
fn fof<'py>(py: Python<'py>, positions: numpy::PyReadonlyArray2<f32>, boxl: f64, ll: f64) -> PyResult<(Bound<'py, PyArray1<u32>>, Vec<usize>)> {
    let x = contiguous(&positions, "positions")?;
    let (label, sizes) = py.detach(|| analysis::fof::fof(&x, boxl, ll));
    Ok((PyArray1::from_vec(py, label), sizes))
}

/// Walls, domains and pieces of a field phi on the lattice (`analysis::measure`): deep region eps < -deep.
#[pyfunction]
#[pyo3(signature = (g, phi, eps, deep=0.1))]
fn measure(py: Python<'_>, g: PyReadonlyArray3<f64>, phi: PyReadonlyArray3<f64>, eps: PyReadonlyArray3<f64>, deep: f64) -> PyResult<HashMap<&'static str, f64>> {
    let n = g.shape()[0];
    let (g, phi, eps) = (contiguous(&g, "g")?, contiguous(&phi, "phi")?, contiguous(&eps, "eps")?);
    Ok(py.detach(|| {
        let o = analysis::measure(n, &g, &phi, |f| eps[f], deep);
        let mean_abs = phi.iter().map(|v| v.abs()).sum::<f64>() / phi.len() as f64;
        outcome_dict(&o, f64::NAN, f64::NAN, mean_abs)
    }))
}

// ---------------------------------------------------------------- lattice phi^4 with noise

#[pyclass(name = "Lattice")]
struct PyLattice {
    inner: fields::Field,
}

#[pymethods]
impl PyLattice {
    /// Overdamped phi^4 field with noise on a periodic n^3 lattice (spacing 1): d phi/dt = lap phi - eps phi - phi^3 + noise.
    #[new]
    #[pyo3(signature = (n, dt=0.1, temp=0.0, seed=1, threads=4))]
    fn new(n: usize, dt: f64, temp: f64, seed: u64, threads: usize) -> PyResult<Self> {
        if n < 4 || dt >= 1.0 / 6.0 {
            return Err(PyValueError::new_err("need n >= 4 and dt < 1/6"));
        }
        Ok(PyLattice { inner: fields::Field::new(fields::Params { n, dt, temp, threads }, seed) })
    }
    /// `steps` Euler-Maruyama steps with a fixed eps(x) (flattened, x fastest).
    #[pyo3(signature = (eps, steps=1))]
    fn step(&mut self, py: Python<'_>, eps: PyReadonlyArray1<f64>, steps: usize) -> PyResult<()> {
        let e = contiguous(&eps, "eps")?;
        if e.len() != self.inner.phi.len() {
            return Err(PyValueError::new_err("eps has the wrong size"));
        }
        let f = &mut self.inner;
        py.detach(|| {
            for _ in 0..steps {
                f.step(|i| e[i]);
            }
        });
        Ok(())
    }
    fn phi<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyArray3<f64>>> {
        let n = self.inner.p.n;
        PyArray1::from_slice(py, &self.inner.phi).reshape([n, n, n])
    }
}

// ---------------------------------------------------------------- screened scalars (chameleon, dilaton)

#[pyclass(name = "ScreenedField")]
struct PyScreened {
    inner: fields::scalar::ScalarLattice,
}

fn screened_model(kind: &str, p: (f64, f64, f64)) -> PyResult<fields::scalar::Model> {
    use fields::scalar::Model;
    match kind {
        "chameleon" => Ok(Model::Chameleon { n: p.0, lam: p.1, kappa: p.2 }),
        "dilaton" => Ok(Model::Dilaton { vc: p.0, a2: p.1, s: p.2 }),
        _ => Err(PyValueError::new_err("kind must be chameleon (n, lam, kappa) or dilaton (vc, a2, s)")),
    }
}

#[pymethods]
impl PyScreened {
    #[new]
    #[pyo3(signature = (n, dx, kind, p1, p2, p3, threads=4))]
    #[allow(clippy::too_many_arguments)]
    fn new(n: usize, dx: f64, kind: &str, p1: f64, p2: f64, p3: f64, threads: usize) -> PyResult<Self> {
        Ok(PyScreened { inner: fields::scalar::ScalarLattice::new(n, dx, screened_model(kind, (p1, p2, p3))?, threads) })
    }
    /// A user model: dV_eff/dphi = V'(phi) + A'(phi) rho, tabulated at increasing phi (fields::scalar::CustomPot).
    #[staticmethod]
    #[pyo3(signature = (n, dx, phi, dv, da, threads=4))]
    fn custom(n: usize, dx: f64, phi: Vec<f64>, dv: Vec<f64>, da: Vec<f64>, threads: usize) -> PyResult<Self> {
        if phi.len() < 4 || dv.len() != phi.len() || da.len() != phi.len() || phi.windows(2).any(|w| w[1] <= w[0]) {
            return Err(PyValueError::new_err("need >= 4 increasing phi with V' and A' of the same length"));
        }
        let t = fields::scalar::CustomPot { phi, dv, da }.leak();
        Ok(PyScreened { inner: fields::scalar::ScalarLattice::new(n, dx, fields::scalar::Model::Custom(t), threads) })
    }
    fn phi_min(&self, rho: f64) -> f64 {
        self.inner.model.phi_min(rho)
    }
    fn mass2(&self, rho: f64) -> f64 {
        self.inner.model.mass2(rho)
    }
    fn init_min(&mut self, rho: PyReadonlyArray3<f64>) -> PyResult<()> {
        let r = contiguous(&rho, "rho")?;
        self.inner.init_min(&r);
        Ok(())
    }
    /// Quasi-static solve (Newton-CG): returns (Newton steps, CG iterations, residual).
    #[pyo3(signature = (rho, tol, max_newton=50, cg_tol=1e-8))]
    fn solve(&mut self, py: Python<'_>, rho: PyReadonlyArray3<f64>, tol: f64, max_newton: usize, cg_tol: f64) -> PyResult<(usize, usize, f64)> {
        let r = contiguous(&rho, "rho")?;
        let f = &mut self.inner;
        Ok(py.detach(|| f.newton_cg(&r, tol, max_newton, cg_tol)))
    }
    /// `steps` damped leapfrog steps of phi'' = lap phi - V_eff' - damping phi'.
    #[pyo3(signature = (rho, dt, damping, steps=1))]
    fn step(&mut self, py: Python<'_>, rho: PyReadonlyArray3<f64>, dt: f64, damping: f64, steps: usize) -> PyResult<()> {
        let r = contiguous(&rho, "rho")?;
        let f = &mut self.inner;
        py.detach(|| {
            for _ in 0..steps {
                f.step(&r, dt, damping);
            }
        });
        Ok(())
    }
    fn phi<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyArray3<f64>>> {
        let n = self.inner.n;
        PyArray1::from_slice(py, &self.inner.phi).reshape([n, n, n])
    }
}

// ---------------------------------------------------------------- global strings

#[pyclass(name = "Strings")]
struct PyStrings {
    inner: fields::strings::StringField,
}

#[pymethods]
impl PyStrings {
    /// Complex field with V = (lambda/4)(|phi|^2 - eta^2)^2 on a periodic n^3 lattice, started from Gaussian noise of
    /// rms `amp` per component (seed), at rest.
    #[new]
    #[pyo3(signature = (n, dx, lam=2.0, eta=1.0, amp=0.1, seed=1, threads=4))]
    #[allow(clippy::too_many_arguments)]
    fn new(n: usize, dx: f64, lam: f64, eta: f64, amp: f64, seed: u64, threads: usize) -> Self {
        let mut f = fields::strings::StringField::new(n, dx, lam, eta, threads);
        let mut rng = gravity::rng::Rng::new(seed);
        for i in 0..f.re.len() {
            f.re[i] = amp * rng.gaussian();
            f.im[i] = amp * rng.gaussian();
        }
        PyStrings { inner: f }
    }
    /// Set the field from arrays (n, n, n) of real and imaginary parts; momenta set to zero.
    fn set_field(&mut self, re: PyReadonlyArray3<f64>, im: PyReadonlyArray3<f64>) -> PyResult<()> {
        self.inner.re = contiguous(&re, "re")?;
        self.inner.im = contiguous(&im, "im")?;
        self.inner.pre.iter_mut().for_each(|v| *v = 0.0);
        self.inner.pim.iter_mut().for_each(|v| *v = 0.0);
        Ok(())
    }
    #[pyo3(signature = (dt, damping=0.0, steps=1))]
    fn step(&mut self, py: Python<'_>, dt: f64, damping: f64, steps: usize) {
        let f = &mut self.inner;
        py.detach(|| {
            for _ in 0..steps {
                f.step(dt, damping);
            }
        });
    }
    /// Radiation-era evolution in conformal time from tau0 to tau1 with a = tau / tau_ref:
    /// phi'' + (2 / tau) phi' = lap phi - a^2 (lambda / 2)(|phi|^2 - eta^2) phi (the physical equation; cores shrink).
    #[pyo3(signature = (tau0, tau1, dt, tau_ref))]
    fn evolve_radiation(&mut self, py: Python<'_>, tau0: f64, tau1: f64, dt: f64, tau_ref: f64) {
        let f = &mut self.inner;
        py.detach(|| {
            let steps = ((tau1 - tau0) / dt).ceil().max(1.0) as usize;
            let h = (tau1 - tau0) / steps as f64;
            for i in 0..steps {
                let tau = tau0 + (i as f64 + 0.5) * h;
                let a = tau / tau_ref;
                f.step_scaled(h, 2.0 / tau, a * a);
            }
        });
    }
    fn modulus<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyArray3<f64>>> {
        let n = self.inner.n;
        let v: Vec<f64> = self.inner.re.iter().zip(&self.inner.im).map(|(a, b)| (a * a + b * b).sqrt()).collect();
        PyArray1::from_vec(py, v).reshape([n, n, n])
    }
    fn phase<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyArray3<f64>>> {
        let n = self.inner.n;
        PyArray1::from_vec(py, self.inner.phase()).reshape([n, n, n])
    }
    /// Pierced plaquettes as an (N, 5) int array: normal axis, x, y, z (lower corner), winding.
    fn strings<'py>(&self, py: Python<'py>) -> PyResult<Bound<'py, PyArray2<i64>>> {
        let s = self.inner.strings();
        let v: Vec<i64> = s.iter().flat_map(|p| [p.normal as i64, p.corner.0 as i64, p.corner.1 as i64, p.corner.2 as i64, p.w as i64]).collect();
        PyArray1::from_vec(py, v).reshape([s.len(), 5])
    }
}

/// Radial profile (r, f) of a straight static global string, f'' + f'/r - f/r^2 = m^2 (f^2 - 1) f.
#[pyfunction]
#[pyo3(signature = (m=1.0, r_max=8.0, steps=8000))]
fn string_profile(m: f64, r_max: f64, steps: usize) -> (Vec<f64>, Vec<f64>) {
    let p = fields::strings::radial_profile(m, r_max, steps);
    (p.iter().map(|v| v.0).collect(), p.iter().map(|v| v.1).collect())
}

/// Smooth Gaussian random landscape (zero mean, unit variance, correlation exp(-r^2 / 2 ell^2)), in lattice sites.
#[pyfunction]
fn landscape<'py>(py: Python<'py>, n: usize, ell: f64, seed: u64) -> PyResult<Bound<'py, PyArray3<f64>>> {
    PyArray1::from_vec(py, fields::landscape(n, ell, seed)).reshape([n, n, n])
}

#[pymodule]
fn _core(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_class::<PyBackground>()?;
    m.add_class::<PyPm>()?;
    m.add_class::<PySymmetronPm>()?;
    m.add_class::<PyLattice>()?;
    m.add_class::<PyScreened>()?;
    m.add_class::<PyStrings>()?;
    m.add_function(wrap_pyfunction!(string_profile, m)?)?;
    m.add_function(wrap_pyfunction!(linear_field, m)?)?;
    m.add_function(wrap_pyfunction!(linear_pk, m)?)?;
    m.add_function(wrap_pyfunction!(linear_field_table, m)?)?;
    m.add_function(wrap_pyfunction!(growth, m)?)?;
    m.add_function(wrap_pyfunction!(growth2, m)?)?;
    m.add_function(wrap_pyfunction!(mg_linear_growth, m)?)?;
    m.add_function(wrap_pyfunction!(growth_path, m)?)?;
    m.add_function(wrap_pyfunction!(power_spectrum, m)?)?;
    m.add_function(wrap_pyfunction!(measure, m)?)?;
    m.add_function(wrap_pyfunction!(fof, m)?)?;
    m.add_function(wrap_pyfunction!(landscape, m)?)?;
    m.add("__version__", env!("CARGO_PKG_VERSION"))?;
    m.add("__git_hash__", env!("COSMOLOGY_SIMS_GIT_HASH"))?;
    Ok(())
}
