//! Do domains follow the voids in 3D?
//!   voids [--n 96] [--ell 8] [--amp 1] [--runs 2] [--threads 2] [--temp 0.0001] [--hold 100]
//!         [--tauqs 16,64,256] [--cs -1.5,-1.0,-0.5,0.0] [--deep 0.1] [--seed 1]
//!         [--holds 100,400,1600] [--save DIR]   (measure at several waiting times; save fields to DIR)
//!         [--flat 1]    (control: flat landscape, uniform quench to eps = -c; --cs are then positive depths)
//!         [--noise 0]   (which draw of the thermal noise; 0 reproduces earlier runs; the landscape is unchanged)
//! For each threshold c (how much of the box ends up broken) and quench time tau_Q, prints the
//! measured wall links next to the prediction: half the links between different landscape basins
//! inside the broken region.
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
    let list = |k: &str, d: &str| -> Vec<f64> { o.get(k).cloned().unwrap_or(d.to_string()).split(',').map(|v| v.parse().expect("number")).collect() };
    let p = Params { n: num("n", 96.0) as usize, dt: num("dt", 0.1), temp: num("temp", 1e-4), threads: num("threads", 2.0) as usize };
    let (ell, amp, runs, hold, deep, seed0) = (num("ell", 8.0), num("amp", 1.0), num("runs", 2.0) as usize, num("hold", 100.0), num("deep", 0.1), num("seed", 1.0) as u64);
    let holds: Vec<f64> = if o.contains_key("holds") { list("holds", "") } else { vec![hold] };
    let save = o.get("save").cloned();
    let noise = num("noise", 0.0) as u64;
    // control: no landscape. Every site is ramped from eps = +1 down to eps = -c at rate 1/tau_q, so --cs
    // must be positive final depths (e.g. 0.25,0.5,1.0). Ordinary Kibble-Zurek quench, then coarsening.
    let flat = num("flat", 0.0) != 0.0;
    if let Some(d) = &save {
        std::fs::create_dir_all(d).expect("create save dir");
    }
    let (tauqs, cs) = (list("tauqs", "16,64,256"), list("cs", "-1.5,-1.0,-0.5,0.0"));
    if flat {
        assert!(cs.iter().all(|&c| c > 0.0 && c <= 1.0), "--flat needs --cs in (0, 1]: the final depth, eps = -c");
    }
    println!("# n={} ell={} amp={} temp={} dt={} holds={:?} deep={} runs={} seed={} noise={} flat={}", p.n, ell, amp, p.temp, p.dt, holds, deep, runs, seed0, noise, flat);
    println!("c,tau_q,run,hold,broken_frac,minima_below,void_pieces,pieces_condensed,largest_piece_frac,basin_links,wall_links,wall_links_condensed,domains,domains_condensed");
    for r in 0..runs {
        let g = if flat { vec![0.0; p.len()] } else { landscape(p.n, ell, seed0 + r as u64) };
        if let Some(d) = &save {
            save_landscape(&format!("{d}/g_n{}_ell{}_r{}.f32", p.n, ell, r), &g);
        }
        for &c in &cs {
            for &tq in &tauqs {
                let t = std::time::Instant::now();
                let prefix = save.as_ref().map(|d| format!("{d}/phi_n{}_ell{}_r{}_c{}_tq{}{}", p.n, ell, r, c, tq, if noise > 0 { format!("_noise{noise}") } else { String::new() }) + if flat { "_flat" } else { "" });
                let outs = run_multi(p, &g, tq, amp, c, &holds, deep, 1000 * seed0 + 17 * r as u64 + tq as u64 + 7919 * noise, prefix.as_deref());
                for out in outs {
                    println!(
                        "{},{},{},{},{:.4},{},{},{},{:.3},{},{},{},{},{}",
                        c, tq, r, out.hold, out.broken_frac, out.minima_below, out.void_pieces, out.pieces_condensed, out.largest_piece_frac,
                        out.basin_links, out.wall_links, out.wall_links_condensed, out.domains, out.domains_condensed
                    );
                }
                eprintln!("  c={c} tau_q={tq} run={r}: {:.0}s", t.elapsed().as_secs_f64());
            }
        }
    }
}
