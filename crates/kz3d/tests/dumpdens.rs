//! symm --dumpdens: (i) the CSV is bitwise the same with the option off and on; (ii) at every output, eps recomputed
//! from the dumped bracket with eps_into's interpolation and clip equals the saved eps to f32 rounding.
//! n = np = 64, K = 1 (every density refresh dumped).
use std::process::Command;

const N: usize = 64;
const SIGMA: f64 = 3.0;
const ZSTAR: f64 = -0.3;
const CAP: f64 = 30.0;

fn symm(glin: &str, extra: &[&str]) -> String {
    let mut args: Vec<String> = format!(
        "--n {N} --box 64 --lc 2 --zstar {ZSTAR} --lseed 1 --noise 0 --outs 0.25,0.1,0,-0.1,-0.2 --threads 3 \
         --cap {CAP} --density pm --glin {glin} --np {N} --pmsteps 40 --deconv 2 --smooth 1.5"
    )
    .split_whitespace()
    .map(String::from)
    .collect();
    args.extend(extra.iter().map(|s| s.to_string()));
    let out = Command::new(env!("CARGO_BIN_EXE_kz-symm")).args(&args).output().expect("run symm");
    assert!(out.status.success(), "symm failed: {}", String::from_utf8_lossy(&out.stderr));
    String::from_utf8(out.stdout).unwrap()
}

fn read_f32(path: &str) -> Vec<f32> {
    std::fs::read(path).unwrap_or_else(|_| panic!("read {path}")).chunks_exact(4)
        .map(|b| f32::from_le_bytes([b[0], b[1], b[2], b[3]])).collect()
}

#[test]
fn dumps_leave_the_run_unchanged_and_reproduce_eps() {
    let root = std::env::temp_dir().join(format!("kz3d_dump_{}", std::process::id()));
    let root = root.to_str().unwrap().to_string();
    std::fs::create_dir_all(&root).unwrap();
    let glin: Vec<u8> = kz3d::landscape(N, 4.0, 5).iter().flat_map(|v| ((SIGMA * v) as f32).to_le_bytes()).collect();
    let gpath = format!("{root}/glin.f32");
    std::fs::write(&gpath, glin).unwrap();

    let off = symm(&gpath, &[]);
    assert_eq!(off.lines().count(), 2 + 5, "CSV: {off}");
    let mean_abs: f64 = off.lines().last().unwrap().rsplit(',').next().unwrap().parse().unwrap();
    assert!(mean_abs > 0.3, "field did not condense: {off}");
    let (dd, sd) = (format!("{root}/dumps"), format!("{root}/save"));
    let on = symm(&gpath, &["--dumpdens", &dd, "--dumpevery", "1", "--save", &sd]);
    assert_eq!(on, off, "CSV changed with --dumpdens");

    let index = std::fs::read_to_string(format!("{dd}/dumps.txt")).unwrap();
    let grids: Vec<(f64, String)> = index.lines().filter(|l| !l.starts_with('#'))
        .map(|l| { let mut w = l.split_whitespace(); (w.next().unwrap().parse().unwrap(), w.next().unwrap().to_string()) })
        .collect();
    // 40 PM steps uniform in ln a from 0.02 to 1.25; the field starts at a = 0.3, so 13 refreshes follow (K = 1)
    assert_eq!(grids.len(), 13, "expected a grid at every density refresh");
    assert!(grids.windows(2).all(|w| w[0].0 < w[1].0), "grids not in increasing a");
    let grid = |a: f64| -> Vec<f32> {
        let (_, f) = grids.iter().find(|(x, _)| x.to_bits() == a.to_bits()).unwrap_or_else(|| panic!("no grid at a = {a}"));
        read_f32(&format!("{dd}/{f}"))
    };
    let outs: Vec<&str> = index.lines().filter(|l| l.starts_with("# out")).collect();
    assert_eq!(outs.len(), 5);
    let a_star = 1.0 / (1.0 + ZSTAR);
    let mut worst = 0u32;
    for l in outs {
        let kv = |k: &str| l.split_whitespace().find_map(|w| w.strip_prefix(&format!("{k}="))).unwrap().to_string();
        let (z, a, a0, a1): (String, f64, f64, f64) = (kv("z"), kv("a_eval").parse().unwrap(), kv("a0").parse().unwrap(), kv("a1").parse().unwrap());
        let (d0, d1) = (grid(a0), grid(a1));
        let saved = read_f32(&format!("{sd}/eps_n{N}_box64_lc2_zs{ZSTAR}_l1_noise0_z{z}.f32"));
        let (pref, w) = ((a_star / a).powi(3), (a - a0) / (a1 - a0));
        let mut neg = 0;
        for f in 0..saved.len() {
            let e = (pref * ((1.0 - w) * d0[f] as f64 + w * d1[f] as f64) - 1.0).clamp(-1.0, CAP) as f32;
            worst = worst.max(e.to_bits().abs_diff(saved[f].to_bits()));
            neg += (e < 0.0) as usize;
        }
        assert!(neg > 0 && neg < saved.len(), "z = {z}: eps has no sign change, the test is trivial");
    }
    assert!(worst <= 1, "recomputed eps differs from the saved eps by {worst} ulp");
}
