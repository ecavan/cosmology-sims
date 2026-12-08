//! B8 test 1: Vainshtein screening around a top hat. The nDGP equation lap psi + alpha [(lap psi)^2 - psi_ij^2] = s
//! (fields::ndgp; Winther et al. 2015, MNRAS, doi:10.1093/mnras/stv2253, eq. 16 in the PM's variable psi) is solved on a 128^3 periodic
//! lattice (dx = 1) for a top hat of radius R = 10 (s = 1 inside, mean subtracted), with alpha set so that the
//! Vainshtein radius r_V = (8 alpha m)^(1/3) is 3 R. Spherical symmetry integrates the equation once (as their
//! eqs. 18-19): psi'/r = [-1 + sqrt(1 + 8 alpha m(r) / r^3)] / (4 alpha), m(r) = int_0^r s r'^2 dr'.
//! Pass mark (fixed before the run): the shell-averaged radial gradient psi' within 5 % of this solution in every
//! unit-width shell with 0.5 R <= r <= 2.5 R. (m(r) uses the lattice sphere's volume and the subtracted mean.)
use fields::ndgp::Galileon;

#[test]
fn vainshtein_top_hat() {
    let (n, r_th) = (128usize, 10.0f64);
    let len = n * n * n;
    let c = n as f64 / 2.0;
    let pos = |f: usize| ((f % n) as f64 - c, ((f / n) % n) as f64 - c, (f / (n * n)) as f64 - c);
    let inside: Vec<bool> = (0..len).map(|f| {
        let (x, y, z) = pos(f);
        (x * x + y * y + z * z).sqrt() < r_th
    }).collect();
    let n_in = inside.iter().filter(|&&b| b).count() as f64;
    let sbar = n_in / len as f64;
    let s: Vec<f64> = inside.iter().map(|&b| if b { 1.0 } else { 0.0 } - sbar).collect();
    let r_eff = (3.0 * n_in / (4.0 * std::f64::consts::PI)).cbrt();
    let m_tot = r_eff.powi(3) / 3.0;
    let alpha = (3.0 * r_th).powi(3) / (8.0 * m_tot);
    let mut g = Galileon::new(n, 1.0, 8);
    let t = std::time::Instant::now();
    let (it, kr, res) = g.solve(alpha, &s, 1e-10, 40);
    println!("alpha = {alpha:.3}, r_V = {:.2}: {it} Newton steps, {kr} Krylov iterations, residual {res:.1e}, {:.1} s",
             (8.0 * alpha * m_tot).cbrt(), t.elapsed().as_secs_f64());
    assert!(res < 1e-8, "solver did not converge");
    let m_of = |r: f64| r.min(r_eff).powi(3) / 3.0 - sbar * r.powi(3) / 3.0;
    let exact = |r: f64| r * (-1.0 + (1.0 + 8.0 * alpha * m_of(r) / r.powi(3)).sqrt()) / (4.0 * alpha);
    let nb = (2.5 * r_th) as usize + 1;
    let (mut sum, mut cnt) = (vec![0.0; nb + 1], vec![0usize; nb + 1]);
    let at = |x: i64, y: i64, z: i64| g.psi[(((z.rem_euclid(n as i64)) as usize * n + y.rem_euclid(n as i64) as usize) * n) + x.rem_euclid(n as i64) as usize];
    for f in 0..len {
        let (x, y, z) = pos(f);
        let r = (x * x + y * y + z * z).sqrt();
        if r < 0.5 * r_th || r > 2.5 * r_th {
            continue;
        }
        let (i, j, k) = ((f % n) as i64, ((f / n) % n) as i64, (f / (n * n)) as i64);
        let gx = 0.5 * (at(i + 1, j, k) - at(i - 1, j, k));
        let gy = 0.5 * (at(i, j + 1, k) - at(i, j - 1, k));
        let gz = 0.5 * (at(i, j, k + 1) - at(i, j, k - 1));
        let b = r.floor() as usize;
        sum[b] += (gx * x + gy * y + gz * z) / r;
        cnt[b] += 1;
    }
    let mut worst: f64 = 0.0;
    for b in 0..=nb {
        if cnt[b] == 0 {
            continue;
        }
        let r = b as f64 + 0.5;
        if r < 0.5 * r_th || r > 2.5 * r_th {
            continue;
        }
        let ratio = sum[b] / cnt[b] as f64 / exact(r);
        worst = worst.max((ratio - 1.0).abs());
        let lin = r * m_of(r) / r.powi(3); // alpha -> 0 (no screening)
        if b % 3 == 0 {
            println!("  r = {r:5.1}: psi' / exact = {ratio:.4}   (screening: exact / linear = {:.3})", exact(r) / lin);
        }
    }
    println!("max |psi' / exact - 1| for 0.5 R <= r <= 2.5 R: {worst:.4}");
    assert!(worst < 0.05);
}
