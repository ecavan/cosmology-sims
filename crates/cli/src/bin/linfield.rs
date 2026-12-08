//! Linear density contrast today on an n^3 grid with the LCDM spectrum (gravity::ics, the port of make_density.py).
//!   linfield --n 256 --box 256 [--seed 1] [--smooth 0] [--threads 4] --out FILE.f32
//! Writes little-endian f32, x fastest (the format `symm --glin` and `pm --glin` read).
use gravity::ics::{linear_field, LinearSpectrum};
use std::collections::HashMap;

fn main() {
    let args: Vec<String> = std::env::args().skip(1).collect();
    let o: HashMap<String, String> = args.chunks(2).map(|c| (c[0].trim_start_matches("--").to_string(), c[1].clone())).collect();
    let num = |k: &str, d: f64| o.get(k).map(|v| v.parse::<f64>().expect("number")).unwrap_or(d);
    let n = num("n", 0.0) as usize;
    assert!(n > 0 && n.is_power_of_two(), "--n must be a power of two");
    let (g, amp) = linear_field(n, num("box", 0.0), num("seed", 1.0) as u64, num("smooth", 0.0), &LinearSpectrum::default(), num("threads", 4.0) as usize);
    let out = o.get("out").expect("--out FILE");
    let bytes: Vec<u8> = g.iter().flat_map(|v| (*v as f32).to_le_bytes()).collect();
    std::fs::write(out, bytes).expect("write");
    let mean = g.iter().sum::<f64>() / g.len() as f64;
    let rms = (g.iter().map(|v| (v - mean).powi(2)).sum::<f64>() / g.len() as f64).sqrt();
    eprintln!("wrote {out}: n={n} rms={rms:.3} amplitude={amp:.6e}");
}
