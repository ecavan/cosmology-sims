//! symm --density pm stopped and resumed from a checkpoint gives bitwise the same CSV and final state as the
//! uninterrupted run, for two different stopping points (before and after the first output).
use gravity::checkpoint::Checkpoint;
use std::process::Command;

const N: usize = 32;
const SIGMA: f64 = 3.0;

fn symm(dir: &str, glin: &str, extra: &[&str]) -> String {
    let mut args: Vec<String> = format!(
        "--n {N} --box 32 --lc 2 --zstar -0.3 --lseed 1 --noise 0 --outs 0.25,0.1,0,-0.1,-0.2 --threads 3 \
         --density pm --glin {glin} --np {N} --pmsteps 40 --deconv 2 --smooth 1.5 --ckdir {dir}"
    )
    .split_whitespace()
    .map(String::from)
    .collect();
    args.extend(extra.iter().map(|s| s.to_string()));
    let out = Command::new(env!("CARGO_BIN_EXE_symm")).args(&args).output().expect("run symm");
    assert!(out.status.success(), "symm failed: {}", String::from_utf8_lossy(&out.stderr));
    String::from_utf8(out.stdout).unwrap()
}

fn bits(v: &[f64]) -> Vec<u64> {
    v.iter().map(|x| x.to_bits()).collect()
}

fn bits32(v: &[f32]) -> Vec<u32> {
    v.iter().map(|x| x.to_bits()).collect()
}

#[test]
fn stop_and_resume_is_bitwise_identical() {
    let root = std::env::temp_dir().join(format!("kz3d_ck_{}", std::process::id()));
    let root = root.to_str().unwrap().to_string();
    std::fs::create_dir_all(&root).unwrap();
    // linear field: smooth Gaussian, correlation length 4 cells, rms SIGMA, strong enough that walls condense
    let glin: Vec<u8> = fields::landscape(N, 4.0, 5).iter().flat_map(|v| ((SIGMA * v) as f32).to_le_bytes()).collect();
    let gpath = format!("{root}/glin.f32");
    std::fs::write(&gpath, glin).unwrap();

    let full = symm(&format!("{root}/full"), &gpath, &[]);
    assert_eq!(full.lines().count(), 2 + 5, "CSV: {full}");
    // the field must actually condense, or the comparison is trivial
    let mean_abs: f64 = full.lines().last().unwrap().rsplit(',').next().unwrap().parse().unwrap();
    assert!(mean_abs > 0.3, "field did not condense: {full}");
    let ref_ck = Checkpoint::load(&format!("{root}/full/ck_final.bin"));

    // PM steps 1-13 are taken before the field starts (a_init = 0.3); output z = 0.25 is reached near step 36
    for stop in [30, 37] {
        let dir = format!("{root}/stop{stop}");
        let part = symm(&dir, &gpath, &["--stopat", &stop.to_string()]);
        let ck = Checkpoint::load(&format!("{dir}/ck_j{stop:04}.bin"));
        assert_eq!(ck.sched_j, stop as u64);
        assert_eq!(ck.out, if stop == 30 { 0 } else { 1 }, "stop {stop} should fall in a different output interval");
        assert!(full.starts_with(&part), "partial CSV is not a prefix of the full one");
        let resumed = symm(&dir, &gpath, &["--resume", &format!("{dir}/ck_j{stop:04}.bin")]);
        assert_eq!(resumed, full, "CSV differs after resuming at PM step {stop}");
        let fin = Checkpoint::load(&format!("{dir}/ck_final.bin"));
        assert_eq!(bits(&fin.chi), bits(&ref_ck.chi), "final chi differs (stop {stop})");
        assert_eq!(bits(&fin.pi), bits(&ref_ck.pi), "final chi' differs (stop {stop})");
        assert_eq!(bits32(&fin.x), bits32(&ref_ck.x), "final particle positions differ (stop {stop})");
        assert_eq!(bits32(&fin.p), bits32(&ref_ck.p), "final particle momenta differ (stop {stop})");
        assert_eq!(fin.a.to_bits(), ref_ck.a.to_bits());
    }
    // a second checkpoint with the same name goes to a new file
    let again = symm(&format!("{root}/stop30"), &gpath, &["--stopat", "30"]);
    assert!(full.starts_with(&again));
    assert!(std::path::Path::new(&format!("{root}/stop30/ck_j0030_r1.bin")).exists());
}
