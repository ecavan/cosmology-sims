//! B6: global cosmic strings (fields::strings). Pass marks fixed before the run:
//!  (a) straight static string: a 2D lattice relaxation (dx = 0.1 / m, boundary held at the ODE solution, half-width
//!      10 / m) gives |phi| / eta within 1e-3 of the radial ODE solution f(r) for 0.5 / m <= r <= 8 / m;
//!  (b) the plaquette winding finder is exact on an analytic two-string configuration (one string along x, an
//!      anti-string along z): exactly the plaquettes containing the two lines, with windings +1 / -1, and no others;
//!  (c) winding conserved through evolution: four straight strings (+, -, -, + in the four quadrants of every
//!      z-plane, periodic box 64^3, 1 % noise), damped evolution to t = 20 / m: in every z-plane, every quadrant
//!      holds exactly one pierced z-plaquette with its initial sign, at every output (t = 0, 5, 10, 15, 20).
use fields::strings::{find_strings, radial_profile, StringField};
use std::collections::BTreeSet;

#[test]
fn a_static_string_profile() {
    let m = 1.0;
    let prof = radial_profile(m, 12.0, 120_000);
    let f_at = |r: f64| {
        let i = ((r / 12.0) * 120_000.0) as usize;
        let (r0, f0) = prof[i.saturating_sub(1)];
        let (r1, f1) = prof[i];
        f0 + (f1 - f0) * (r - r0) / (r1 - r0)
    };
    assert!(prof.len() == 120_000, "shot left the solution before r_max");
    let dx = 0.1;
    let n = 200; // half-width 10, string centre between grid points
    let c = (n as f64 - 1.0) / 2.0;
    let pos = |i: usize| (i as f64 - c) * dx;
    let (mut re, mut im) = (vec![0.0; n * n], vec![0.0; n * n]);
    for j in 0..n {
        for i in 0..n {
            let (x, y) = (pos(i), pos(j));
            let r = (x * x + y * y).sqrt();
            let f = f_at(r.min(11.9));
            re[j * n + i] = f * x / r;
            im[j * n + i] = f * y / r;
        }
    }
    // red-black Newton-Gauss-Seidel on lap phi = m^2 (|phi|^2 - 1) phi, boundary rows/columns fixed
    let inv = 1.0 / (dx * dx);
    let mut change = 1.0;
    let mut sweeps = 0;
    while change > 1e-13 && sweeps < 200_000 {
        change = 0.0;
        for colour in 0..2 {
            for j in 1..n - 1 {
                for i in 1..n - 1 {
                    if (i + j) % 2 != colour {
                        continue;
                    }
                    let f = j * n + i;
                    let (a, b) = (re[f], im[f]);
                    let lr = inv * (re[f - 1] + re[f + 1] + re[f - n] + re[f + n] - 4.0 * a);
                    let li = inv * (im[f - 1] + im[f + 1] + im[f - n] + im[f + n] - 4.0 * b);
                    let s = a * a + b * b - 1.0;
                    let (fa, fb) = (lr - m * m * s * a, li - m * m * s * b);
                    // Jacobian of (fa, fb) w.r.t. (a, b)
                    let j11 = -4.0 * inv - m * m * (s + 2.0 * a * a);
                    let j22 = -4.0 * inv - m * m * (s + 2.0 * b * b);
                    let j12 = -m * m * 2.0 * a * b;
                    let det = j11 * j22 - j12 * j12;
                    let da = (fa * j22 - fb * j12) / det;
                    let db = (fb * j11 - fa * j12) / det;
                    re[f] -= da;
                    im[f] -= db;
                    change = f64::max(change, da.abs().max(db.abs()));
                }
            }
        }
        sweeps += 1;
    }
    let mut worst: f64 = 0.0;
    for j in 0..n {
        for i in 0..n {
            let (x, y) = (pos(i), pos(j));
            let r = (x * x + y * y).sqrt();
            if (0.5..=8.0).contains(&r) {
                let f = j * n + i;
                worst = worst.max(((re[f] * re[f] + im[f] * im[f]).sqrt() - f_at(r)).abs());
            }
        }
    }
    println!("static string: {sweeps} sweeps (last change {change:.1e}); max | |phi| - f(r) | for 0.5 <= r <= 8: {worst:.2e}; f(1) = {:.6}", f_at(1.0));
    assert!(worst < 1e-3);
}

#[test]
fn b_winding_finder_exact() {
    let n = 24;
    let (y1, z1) = (7.3, 15.6); // string along x through (y1, z1)
    let (x2, y2) = (16.4, 11.8); // anti-string along z through (x2, y2)
    let mut theta = vec![0.0; n * n * n];
    for z in 0..n {
        for y in 0..n {
            for x in 0..n {
                let (xf, yf, zf) = (x as f64, y as f64, z as f64);
                // phi = [(y - y1) + i (z - z1)] [(x - x2) - i (y - y2)]
                let (ar, ai) = (yf - y1, zf - z1);
                let (br, bi) = (xf - x2, -(yf - y2));
                theta[gravity::idx(n, x, y, z)] = (ar * bi + ai * br).atan2(ar * br - ai * bi);
            }
        }
    }
    let got: BTreeSet<_> = find_strings(&theta, n, false).into_iter().map(|p| (p.normal, p.corner, p.w)).collect();
    let mut want = BTreeSet::new();
    let (j1, k1) = (y1.floor() as usize, z1.floor() as usize);
    let (i2, j2) = (x2.floor() as usize, y2.floor() as usize);
    for x in 0..n {
        want.insert((0u8, (x, j1, k1), 1)); // normal x: plaquette in the (y, z) plane, phase winds +1 (y -> z)
    }
    for z in 0..n {
        want.insert((2u8, (i2, j2, z), -1)); // normal z: (x, y) plane, the second factor winds -1
    }
    println!("winding finder: {} pierced plaquettes found, {} expected", got.len(), want.len());
    assert_eq!(got, want);
}

#[test]
fn c_winding_conserved() {
    let (n, dx, m) = (64usize, 0.5f64, 1.0f64);
    let mut s = StringField::new(n, dx, 2.0 * m * m, 1.0, 8);
    let l = n as f64 * dx;
    let mut rng = gravity::rng::Rng::new(11);
    let tw = 2.0 * std::f64::consts::PI / l;
    let (x0, y0) = (0.25 * l + 0.13, 0.25 * l + 0.07);
    for z in 0..n {
        for y in 0..n {
            for x in 0..n {
                let f = gravity::idx(n, x, y, z);
                // zeros at (x0, y0), (x0 + L/2, y0), (x0, y0 + L/2), (x0 + L/2, y0 + L/2): windings +, -, -, +
                s.re[f] = (tw * (x as f64 * dx - x0)).sin() + 0.01 * rng.gaussian();
                s.im[f] = (tw * (y as f64 * dx - y0)).sin() + 0.01 * rng.gaussian();
            }
        }
    }
    let quadrant = |x: usize, y: usize| (2 * x / n) + 2 * (2 * y / n);
    let pattern = |s: &StringField| {
        let mut per = vec![[0i32; 4]; n];
        let mut count = vec![[0usize; 4]; n];
        for p in s.strings() {
            if p.normal == 2 {
                let (x, y, z) = p.corner;
                per[z][quadrant(x, y)] += p.w;
                count[z][quadrant(x, y)] += 1;
            }
        }
        (per, count)
    };
    let (w0, _) = pattern(&s);
    let sign = w0[0];
    println!("initial windings per quadrant (z = 0): {sign:?}");
    assert_eq!(sign.iter().map(|w| w.abs()).sum::<i32>(), 4);
    let dt = 0.2 * dx;
    let mut t = 0.0;
    for out in 0..=4 {
        let target = 5.0 * out as f64;
        while t < target - 1e-9 {
            s.step(dt, 1.0);
            t += dt;
        }
        let (w, c) = pattern(&s);
        let ok = (0..n).all(|z| w[z] == sign && c[z] == [1, 1, 1, 1]);
        let total: usize = s.strings().len();
        println!("t = {t:.1}: per-plane quadrant windings conserved: {ok}; {total} pierced plaquettes in all orientations");
        assert!(ok, "winding changed at t = {t}");
    }
}
