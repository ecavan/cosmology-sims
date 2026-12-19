//! Paper 3 rulings (2026-12-15): (1) the mass deposit used for P(k) is weight-aware: half the particles split into two
//! coincident copies of weight 0.5 give the same 1 + delta; (2) the removal cap of reading B's exchange fires and is
//! recorded in `misplaced` when the removal per cell exceeds the local mass, and stays 0 when it does not.
use gravity::cosmo::Background;
use gravity::pm::{Exchange, Pm};

fn lcg(seed: &mut u64) -> f64 {
    *seed = seed.wrapping_mul(6364136223846793005).wrapping_add(1442695040888963407);
    (*seed >> 11) as f64 / (1u64 << 53) as f64
}

fn pm_at(np: usize, nm: usize, boxl: f64, x: Vec<f32>) -> Pm {
    let n3 = 3 * np * np * np;
    Pm::from_parts(np, nm, boxl, Background::lcdm(0.315), 1.0, x, vec![0.0; n3], vec![0.0; n3], 1, 2)
}

#[test]
fn deposit_split_half_weight_equals_unweighted() {
    let (np, boxl) = (8usize, 32.0);
    let n = np * np * np;
    let mut s = 7u64;
    let x: Vec<f32> = (0..3 * n).map(|_| (lcg(&mut s) * boxl) as f32).collect();
    let a = pm_at(np, 8, boxl, x.clone());
    let mut b = pm_at(np, 8, boxl, x.clone());
    let h = n / 2;
    b.x.extend_from_slice(&x[..3 * h]);
    b.p.extend(vec![0.0f32; 3 * h]);
    b.g.extend(vec![0.0f32; 3 * h]);
    b.w = (0..n + h).map(|i| if i < h || i >= n { 0.5 } else { 1.0 }).collect();
    for order in [1, 2, 3] {
        let (da, db) = (a.deposit(16, order), b.deposit(16, order));
        let m = da.iter().zip(&db).map(|(u, v)| (u - v).abs()).fold(0.0, f64::max);
        assert!(m < 1e-9, "order {order}: max |diff| {m}");
    }
}

fn removal(x: Vec<f32>, np: usize, nm: usize, boxl: f64, keep: f64) -> (f64, f64, f64) {
    let mut pm = pm_at(np, nm, boxl, x);
    pm.a = 0.5;
    let n0 = pm.particles();
    pm.set_exchange(Exchange::new(1, Box::new(move |a: f64| if a < 0.75 { 1.0 } else { keep }), 0.5, n0, false));
    pm.a = 1.0;
    pm.exchange_step();
    let tot: f64 = pm.w.iter().map(|&v| v as f64).sum();
    let ex = pm.exchange.as_ref().unwrap();
    (tot, n0 as f64 * keep, ex.misplaced)
}

#[test]
fn removal_cap_is_counted() {
    let (np, nm, boxl) = (4usize, 4usize, 16.0);
    let n = np * np * np;
    // 60 particles packed in one corner cell, 4 isolated in far cells: removing half the mass per unit volume
    // exceeds the isolated particles' local mass, so the cap must fire.
    let mut s = 11u64;
    let mut x = Vec::new();
    for i in 0..n {
        if i < n - 4 {
            for _ in 0..3 {
                x.push((0.5 + 2.0 * lcg(&mut s)) as f32);
            }
        } else {
            let c = [[10.0, 10.0, 10.0], [10.0, 2.0, 10.0], [2.0, 10.0, 10.0], [10.0, 10.0, 2.0]][i - (n - 4)];
            x.extend(c.iter().map(|&v| v as f32));
        }
    }
    let (tot, goal, mis) = removal(x, np, nm, boxl, 0.5);
    assert!((tot - goal).abs() < 1e-3 * goal, "total weight {tot} vs goal {goal}");
    assert!(mis > 0.0, "cap fired but misplaced = {mis}");
    // uniform lattice, 10 % removal: every cell holds about one particle, the cap never fires, misplaced stays 0
    let dq = boxl / np as f64;
    let lat: Vec<f32> = (0..n).flat_map(|f| [(f % np) as f64, ((f / np) % np) as f64, (f / (np * np)) as f64]).map(|q| ((q + 0.5) * dq) as f32).collect();
    let (tot, goal, mis) = removal(lat, np, nm, boxl, 0.9);
    assert!((tot - goal).abs() < 1e-3 * goal);
    assert_eq!(mis, 0.0);
}

/// Ruling 6 (P2 check): created particles get the local mass-weighted momentum (B1, mode 1) or zero (B2, mode 2).
/// In a box moving with one uniform momentum, every particle created by B1 must carry that momentum; B2's are at rest.
#[test]
fn created_particle_momenta() {
    let (np, nm, boxl) = (8usize, 8usize, 32.0);
    let n = np * np * np;
    let dq = boxl / np as f64;
    let lat: Vec<f32> = (0..n).flat_map(|f| [(f % np) as f64, ((f / np) % np) as f64, (f / (np * np)) as f64]).map(|q| ((q + 0.3) * dq) as f32).collect();
    for mode in [1u8, 2] {
        let mut pm = pm_at(np, nm, boxl, lat.clone());
        for i in 0..n {
            pm.p[3 * i] = 3.0;
            pm.p[3 * i + 1] = -2.0;
            pm.p[3 * i + 2] = 0.5;
        }
        pm.a = 0.5;
        pm.set_exchange(Exchange::new(mode, Box::new(|a: f64| if a < 0.75 { 1.0 } else { 1.25 }), 0.5, n, false));
        pm.a = 1.0;
        pm.exchange_step();
        let made = pm.particles() - n;
        assert!(made > 0);
        let want = if mode == 1 { [3.0f32, -2.0, 0.5] } else { [0.0; 3] };
        for i in n..pm.particles() {
            for j in 0..3 {
                assert!((pm.p[3 * i + j] - want[j]).abs() < 1e-4, "mode {mode}: particle {i} p[{j}] = {}", pm.p[3 * i + j]);
            }
        }
        let tot: f64 = pm.w.iter().map(|&v| v as f64).sum();
        assert!((tot - 1.25 * n as f64).abs() < 1e-3 * n as f64);
    }
}

/// Paper 3 round 3 (rewritten in round 6 on the unnormalised deposit): removal is uniform per volume. In a strongly clustered box (half the particles uniform, half in
/// three Gaussian clumps; no empty cell) a 5 % removal leaves no misplaced mass and the removed mass field has no
/// large-scale structure: its fundamental Fourier mode is below 2 % of its mean (the round 1-2 scheme gives about
/// 8.5 %, since only ~77 % of each step was uniform there; the density's own fundamental mode is ~44 %).
#[test]
fn removal_uniform_per_volume_clustered() {
    let (np, nm, boxl) = (16usize, 16usize, 32.0);
    let n = np * np * np;
    let mut s = 3u64;
    let gauss = |s: &mut u64| (-2.0 * lcg(s).max(1e-300).ln()).sqrt() * (2.0 * std::f64::consts::PI * lcg(s)).cos();
    let centres: Vec<[f64; 3]> = (0..3).map(|_| [lcg(&mut s) * boxl, lcg(&mut s) * boxl, lcg(&mut s) * boxl]).collect();
    let mut x = Vec::with_capacity(3 * n);
    for i in 0..n {
        for j in 0..3 {
            let v = if i < n / 2 { lcg(&mut s) * boxl } else { centres[i % 3][j] + 1.5 * gauss(&mut s) };
            x.push(v.rem_euclid(boxl) as f32);
        }
    }
    let mut pm = pm_at(np, nm, boxl, x);
    let before = pm.deposit(nm, 3);
    assert!(before.iter().all(|&v| v > 0.0), "test needs no empty cell");
    pm.a = 0.5;
    pm.set_exchange(Exchange::new(1, Box::new(|a: f64| if a < 0.75 { 1.0 } else { 0.95 }), 0.5, n, false));
    pm.a = 1.0;
    pm.exchange_step();
    let tot: f64 = pm.w.iter().map(|&v| v as f64).sum();
    assert!((tot - 0.95 * n as f64).abs() < 1e-9 * n as f64 * 10.0, "total weight {tot}");
    assert_eq!(pm.exchange.as_ref().unwrap().misplaced, 0.0);
    // deposit() divides by the mean weight (1 + delta); undo that so `d` is the removed mass per cell (round 6
    // item 0: the round-3 version compared two normalised fields and could not fail). Before: all weights 1.
    let after: Vec<f64> = pm.deposit(nm, 3).iter().map(|v| v * tot / n as f64).collect();
    let d: Vec<f64> = before.iter().zip(&after).map(|(b, a)| b - a).collect();
    assert!((d.iter().sum::<f64>() - 0.05 * n as f64).abs() < 1e-6 * n as f64, "removed mass {}", d.iter().sum::<f64>());
    let mean: f64 = d.iter().sum::<f64>();
    let mut worst = 0.0f64;
    for axis in 0..3 {
        let (mut re, mut im) = (0.0, 0.0);
        for (c, v) in d.iter().enumerate() {
            let idx = [c / (nm * nm), (c / nm) % nm, c % nm][axis];
            let ph = 2.0 * std::f64::consts::PI * idx as f64 / nm as f64;
            re += v * ph.cos();
            im += v * ph.sin();
        }
        worst = worst.max((re * re + im * im).sqrt() / mean);
    }
    assert!(worst < 0.02, "removed field's fundamental mode / mean = {worst}");
}

/// Paper 3 B1p (PREDICTIONS_B1PRIME.md U1): mode 3 gives the created mass to existing particles, uniformly per volume.
/// Clustered box with no empty cell, target +5 %: particle count and momenta unchanged, total weight on the schedule,
/// nothing misplaced, and the added mass field has no large-scale structure (fundamental mode < 2 % of its mean).
#[test]
fn growth_uniform_per_volume_clustered() {
    let (np, nm, boxl) = (16usize, 16usize, 32.0);
    let n = np * np * np;
    let mut s = 3u64;
    let gauss = |s: &mut u64| (-2.0 * lcg(s).max(1e-300).ln()).sqrt() * (2.0 * std::f64::consts::PI * lcg(s)).cos();
    let centres: Vec<[f64; 3]> = (0..3).map(|_| [lcg(&mut s) * boxl, lcg(&mut s) * boxl, lcg(&mut s) * boxl]).collect();
    let mut x = Vec::with_capacity(3 * n);
    for i in 0..n {
        for j in 0..3 {
            let v = if i < n / 2 { lcg(&mut s) * boxl } else { centres[i % 3][j] + 1.5 * gauss(&mut s) };
            x.push(v.rem_euclid(boxl) as f32);
        }
    }
    let mut pm = pm_at(np, nm, boxl, x);
    for (i, v) in pm.p.iter_mut().enumerate() {
        *v = (i % 7) as f32 - 3.0;
    }
    let p0 = pm.p.clone();
    let before = pm.deposit(nm, 3);
    assert!(before.iter().all(|&v| v > 0.0), "test needs no empty cell");
    pm.a = 0.5;
    pm.set_exchange(Exchange::new(3, Box::new(|a: f64| if a < 0.75 { 1.0 } else { 1.05 }), 0.5, n, false));
    pm.a = 1.0;
    pm.exchange_step();
    assert_eq!(pm.particles(), n, "B1p must not create particles");
    assert_eq!(pm.p, p0, "B1p must not change momenta");
    let tot: f64 = pm.w.iter().map(|&v| v as f64).sum();
    assert!((tot - 1.05 * n as f64).abs() < 1e-8 * n as f64, "total weight {tot}");
    assert_eq!(pm.exchange.as_ref().unwrap().misplaced, 0.0);
    // deposit() divides by the mean weight; undo that so the difference is the added mass (before: all weights 1)
    let after: Vec<f64> = pm.deposit(nm, 3).iter().map(|v| v * tot / n as f64).collect();
    let d: Vec<f64> = before.iter().zip(&after).map(|(b, a)| a - b).collect();
    let mean: f64 = d.iter().sum::<f64>();
    assert!(mean > 0.0, "added mass {mean}");
    let mut worst = 0.0f64;
    for axis in 0..3 {
        let (mut re, mut im) = (0.0, 0.0);
        for (c, v) in d.iter().enumerate() {
            let idx = [c / (nm * nm), (c / nm) % nm, c % nm][axis];
            let ph = 2.0 * std::f64::consts::PI * idx as f64 / nm as f64;
            re += v * ph.cos();
            im += v * ph.sin();
        }
        worst = worst.max((re * re + im * im).sqrt() / mean);
    }
    assert!(worst < 0.02, "added field's fundamental mode / mean = {worst}");
}

/// PREDICTIONS_B1PRIME.md U2: with empty cells, their share r cannot be placed locally; it goes to all particles in
/// proportion to weight (total still on the schedule) and is counted: misplaced = empty x r x m_init / N0.
#[test]
fn growth_empty_cells_counted() {
    let (np, nm, boxl) = (4usize, 8usize, 16.0);
    let n = np * np * np;
    let mut s = 11u64;
    let mut x = Vec::new();
    for i in 0..n {
        if i < n - 4 {
            for _ in 0..3 {
                x.push((0.5 + 2.0 * lcg(&mut s)) as f32);
            }
        } else {
            let c = [[10.0, 10.0, 10.0], [10.0, 2.0, 10.0], [2.0, 10.0, 10.0], [10.0, 10.0, 2.0]][i - (n - 4)];
            x.extend(c.iter().map(|&v| v as f32));
        }
    }
    let mut pm = pm_at(np, nm, boxl, x);
    let empty = pm.deposit(nm, 3).iter().filter(|&&v| v <= 0.0).count() as f64;
    assert!(empty > 0.0, "test needs empty cells");
    pm.a = 0.5;
    pm.set_exchange(Exchange::new(3, Box::new(|a: f64| if a < 0.75 { 1.0 } else { 1.5 }), 0.5, n, false));
    pm.a = 1.0;
    pm.exchange_step();
    assert_eq!(pm.particles(), n);
    let tot: f64 = pm.w.iter().map(|&v| v as f64).sum();
    let goal = 1.5 * n as f64;
    assert!((tot - goal).abs() < 1e-6 * goal, "total weight {tot} vs goal {goal}");
    let want = empty * (0.5 * n as f64 / (nm * nm * nm) as f64) / n as f64;   // m_init = 1
    let mis = pm.exchange.as_ref().unwrap().misplaced;
    assert!((mis - want).abs() < 1e-9 * want, "misplaced {mis} vs empty x r / N0 = {want}");
}
