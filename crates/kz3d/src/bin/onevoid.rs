//! One round void: how big must it be for the field to settle into a valley?
//!   onevoid [--n 48] [--e0 0.1] [--eout 0.1] [--time 3000] [--temp 1e-8] [--radii 5,6,7,7.5,8,9,10]
//! Inside radius R: eps = -e0 (two valleys). Outside: eps = +eout (one valley).
//! The field at zero is unstable only if the operator -lap + eps(x) has a negative eigenvalue.
//! For a spherical well that is the textbook condition  k cot(kR) = -kappa, with k = sqrt(e0),
//! kappa = sqrt(eout), so the critical radius is  R_c = (pi - atan(k / kappa)) / k.
use kz3d::*;
use std::collections::HashMap;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let mut o: HashMap<String, String> = HashMap::new();
    let mut i = 0;
    while i + 1 < args.len() {
        o.insert(args[i].trim_start_matches("--").to_string(), args[i + 1].clone());
        i += 2;
    }
    let num = |k: &str, d: f64| o.get(k).map(|v| v.parse::<f64>().expect("number")).unwrap_or(d);
    let radii: Vec<f64> = o.get("radii").cloned().unwrap_or("5,6,7,7.5,8,9,10".into()).split(',').map(|v| v.parse().unwrap()).collect();
    let p = Params { n: num("n", 48.0) as usize, dt: 0.1, temp: num("temp", 1e-8), threads: num("threads", 2.0) as usize };
    let (e0, eout, time) = (num("e0", 0.1), num("eout", 0.1), num("time", 3000.0));
    let (k, kappa) = (e0.sqrt(), eout.sqrt());
    let rc = (std::f64::consts::PI - (k / kappa).atan()) / k;
    println!("# n={} e0={} eout={} time={} temp={}  predicted critical radius R_c = {:.3}", p.n, e0, eout, time, p.temp, rc);
    println!("radius,centre_field_over_valley,settled");
    let n = p.n;
    let c = n as f64 / 2.0;
    for r in radii {
        let inside: Vec<bool> = (0..p.len())
            .map(|f| {
                let (x, y, z) = ((f % n) as f64 - c, ((f / n) % n) as f64 - c, (f / (n * n)) as f64 - c);
                x * x + y * y + z * z < r * r
            })
            .collect();
        let mut fld = Field::new(p, 11);
        for _ in 0..(time / p.dt) as usize {
            fld.step(|f| if inside[f] { -e0 } else { eout });
        }
        let centre = fld.phi[idx(n, n / 2, n / 2, n / 2)].abs() / e0.sqrt();
        println!("{},{:.4},{}", r, centre, if centre > 0.1 { "yes" } else { "no" });
    }
}
