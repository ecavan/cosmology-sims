//! Particle-mesh run on its own, for validation: power spectra at chosen scale factors and void statistics.
//!   pm --glin FILE.f32 --np 256 [--box 256] [--om 0.315] [--ainit 0.02] [--steps 200] [--deconv 0]
//!      [--outs 0.25,0.5,1] [--threads 14] [--out PREFIX] [--stats 0,0.5,1,2 --statn 512]
//! --steps is the number of steps from ainit to a = 1, uniform in ln a; a run ending earlier takes its share.
//! Writes PREFIX_a<a>.csv (k [h/Mpc], P [(Mpc/h)^3], modes; TSC deposit on the particle grid, window divided
//! out), PREFIX_a<ainit>.csv for the start, and, with --stats, PREFIX_stats.csv at the last output: for each
//! Gaussian filter R_s, the variance of delta on a statn^3 grid, the share of cells with 1 + delta <= 0
//! (empty), and the share of cells with delta < -0.5 and < -0.8. Timings go to stderr.
use gravity::cosmo::Background;
use analysis::power_spectrum;
use gravity::pm::Pm;
use std::collections::HashMap;
use std::io::Write;
use std::time::Instant;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let o: HashMap<String, String> = args.chunks(2).map(|c| (c[0].trim_start_matches("--").to_string(), c[1].clone())).collect();
    let num = |k: &str, d: f64| o.get(k).map(|v| v.parse::<f64>().unwrap_or_else(|_| panic!("--{k} needs a number"))).unwrap_or(d);
    let list = |k: &str, d: &str| -> Vec<f64> { o.get(k).map_or(d, |v| v.as_str()).split(',').filter(|v| !v.is_empty()).map(|v| v.parse().expect("number")).collect() };
    let np = num("np", 256.0) as usize;
    let boxl = num("box", 256.0);
    let (a_init, steps, deconv, threads) = (num("ainit", 0.02), num("steps", 200.0) as usize, num("deconv", 0.0) as i32, num("threads", 14.0) as usize);
    let outs = list("outs", "0.25,0.5,1");
    assert!(outs[0] > a_init && outs.windows(2).all(|w| w[0] < w[1]), "--outs must increase from after --ainit");
    let prefix = o.get("out").cloned().unwrap_or_else(|| "pm".into());
    let path = o.get("glin").expect("--glin FILE");
    let bytes = std::fs::read(path).expect("read --glin");
    assert_eq!(bytes.len(), 4 * np * np * np, "--glin file has the wrong size for np = {np}");
    let delta0: Vec<f64> = bytes.chunks_exact(4).map(|b| f32::from_le_bytes([b[0], b[1], b[2], b[3]]) as f64).collect();
    drop(bytes);
    let t = Instant::now();
    let mut pm = Pm::zeldovich(np, np, boxl, Background::lcdm(num("om", 0.315)), &delta0, a_init, threads, deconv);
    drop(delta0);
    eprintln!("start: {:.1}s", t.elapsed().as_secs_f64());
    let spectrum = |pm: &Pm| {
        let f = format!("{prefix}_a{}.csv", pm.a);
        let mut w = std::fs::File::create(&f).expect("create spectrum file");
        writeln!(w, "k,P,modes").unwrap();
        for (k, p, m) in power_spectrum(&pm.deposit(np, 3), np, boxl, 3, threads) {
            writeln!(w, "{k:.6},{p:.6e},{m}").unwrap();
        }
    };
    spectrum(&pm);
    let span = (1.0 / a_init).ln();
    let (mut done, t_run) = (0usize, Instant::now());
    for &a in &outs {
        let target = ((steps as f64 * (a / a_init).ln() / span).round() as usize).max(done + 1);
        let r = (a / pm.a).powf(1.0 / (target - done) as f64);
        for i in done..target {
            let t = Instant::now();
            let a1 = if i + 1 == target { a } else { pm.a * r };
            pm.step_to(a1);
            eprintln!("step {} a={:.5} {:.2}s", i + 1, pm.a, t.elapsed().as_secs_f64());
        }
        done = target;
        spectrum(&pm);
        eprintln!("output a={a}: {done} steps, {:.0}s so far", t_run.elapsed().as_secs_f64());
    }
    let stats = list("stats", "");
    if !stats.is_empty() {
        let n = num("statn", 512.0) as usize;
        let mut w = std::fs::File::create(format!("{prefix}_stats.csv")).expect("create stats file");
        writeln!(w, "a,n,r_s,var_delta,empty,below_m0.5,below_m0.8").unwrap();
        for r_s in stats {
            let g = pm.density(n, r_s);
            let len = g.len() as f64;
            let var = g.iter().map(|v| (v - 1.0) * (v - 1.0)).sum::<f64>() / len;
            let share = |f: &dyn Fn(f64) -> bool| g.iter().filter(|&&v| f(v)).count() as f64 / len;
            writeln!(w, "{},{n},{r_s},{var:.6},{:.6},{:.6},{:.6}", pm.a, share(&|v| v <= 0.0), share(&|v| v < 0.5), share(&|v| v < 0.2)).unwrap();
        }
    }
}
