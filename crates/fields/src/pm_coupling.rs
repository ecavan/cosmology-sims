//! The symmetron field stepped on the particle-mesh density (from kz3d pm.rs, 566f633).
use crate::symmetron::Symmetron;
use gravity::pm::{Pm, PmSchedule};

/// As Symmetron::run_to, advancing the particles whenever the field passes the end of the density bracket.
pub fn run_with_pm(s: &mut Symmetron, p: &mut Pm, sched: &mut PmSchedule, a_end: f64, refresh: usize, r_s: f64) {
    run_with_pm_hook(s, p, sched, a_end, refresh, r_s, 0, &mut |_, _, _, _| false);
}

/// As `run_with_pm`, starting with `k0` field steps already taken towards `a_end` (resume). After every
/// particle-mesh step, `hook(s, p, sched, k)` is called; the state then is complete (eps is about to be
/// recomputed), so it can be checkpointed. Returns true, and stops, as soon as the hook returns true.
#[allow(clippy::too_many_arguments)]
pub fn run_with_pm_hook(
    s: &mut Symmetron, p: &mut Pm, sched: &mut PmSchedule, a_end: f64, refresh: usize, r_s: f64, k0: usize,
    hook: &mut dyn FnMut(&Symmetron, &Pm, &PmSchedule, usize) -> bool,
) -> bool {
    let n = s.m.n;
    let mut scratch = Vec::new();
    let mut k = k0;
    let mut stale = true;
    // eps is not stored: it is evaluated from the bracket inside the field force, with the interpolation weight
    // frozen at the last refresh (the same values eps_into would have stored then)
    let mut a_ref = 0.0;
    while s.a < a_end {
        while sched.j < sched.steps && s.a > s.dens.as_ref().unwrap().a1 {
            sched.j += 1;
            p.step_to(sched.a(sched.j));
            let b = s.dens.as_mut().unwrap();
            // the older grid is no longer needed: overwrite it with the new density
            std::mem::swap(&mut b.d0, &mut b.d1);
            b.a0 = b.a1;
            p.density_into(n, r_s, &mut b.d1);
            b.a1 = p.a;
            stale = true;
            if hook(s, p, sched, k) {
                return true;
            }
        }
        let b = s.dens.take().unwrap();
        if stale || k % refresh == 0 {
            a_ref = s.a.min(b.a1);
            stale = false;
        }
        let (pref, wt, cap) = s.bracket_coeffs(&b, a_ref);
        s.step_with_by(|f| (pref * ((1.0 - wt) * b.d0[f] as f64 + wt * b.d1[f] as f64) - 1.0).clamp(-1.0, cap), &mut scratch);
        s.dens = Some(b);
        k += 1;
    }
    false
}
