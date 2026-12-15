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
