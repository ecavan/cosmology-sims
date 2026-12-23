//! Symmetron walls in an expanding universe with a prescribed, growing matter density.
//!   symm [--n 128] [--box 64] [--lc 1.0] [--zstar 1.0] [--om 0.315] [--ainit min(0.4 a_star, 0.3)]
//!        [--landscape FILE.f32 | --ell 6 --sigma 1.5]  [--lseed 1] [--noise 0] [--amp 1e-4]
//!        [--outs 0.5,0.25,0.0] [--deep 0.1] [--cap 30] [--cfl 0.4] [--refresh 4] [--threads 4] [--save DIR]
//!        [--density pm --glin FILE.f32 --np N --pmsteps S --deconv D --smooth R_s [--pmainit 0.02]]
//!        [--ckdir DIR [--ckevery J] [--stopat J]] [--resume FILE.bin] [--dumpdens DIR [--dumpfrom A] [--dumpevery K]]
//!        [--beta B]   (--density pm only: the symmetron fifth force on the particles, kz3d::pm::Fifth; default 0 = off)
//!        [--saveat Z1,Z2,...]   (with --save: write the chi/eps fields only at these output redshifts; output only:
//!                                the run, its CSV and its density dumps are unchanged; default: every output)
//! Lengths in Mpc/h (comoving). --landscape is the linear density contrast today, little-endian f32,
//! n^3 values, x fastest (python/make_density.py writes one with the LCDM spectrum). Without it a smooth
//! Gaussian field with correlation length `ell` sites and rms `sigma` is used. The density is lognormal:
//! 1 + delta = exp(D G - D^2 s^2 / 2). --lseed picks the landscape, --noise the draw of the initial field.
//! One CSV row per output redshift.
//! --density pm replaces the lognormal density by a particle-mesh run (kz3d::pm): N^3 particles from the linear
//! field FILE (N^3 f32, python/walls/make_density.py --smooth 0), force mesh = particle grid, S steps uniform in
//! ln a from --pmainit to the last output. 1 + delta is deposited on the n^3 lattice (TSC, Gaussian filter R_s Mpc/h) at two
//! consecutive PM steps bracketing the field's time and interpolated linearly in a.
//! Checkpoints (--density pm only, kz3d::checkpoint): with --ckdir, the state is written after every J-th PM step
//! (--ckevery J, 0 = none) and at the end (ck_final.bin), each time to a new file. --stopat J writes a checkpoint
//! after PM step J and exits. --resume FILE continues from one, with the same other arguments; it reprints the
//! CSV lines written before the checkpoint, so its output is the whole CSV.
//! --dumpdens DIR (--density pm only): at every K-th density refresh (PM step j with j % K == 0) whose scale factor is
//! >= A, write the new density grid 1 + delta (the array eps_into interpolates, after smoothing, f32, x fastest) to
//! DIR/dens_a{a:.6}.f32, and at each output both grids of the bracket in use. DIR/dumps.txt lists every grid as
//! "a file" (a in full f64 precision), and each output as "# out z=.. a_eval=.. a0=.. a1=.." (eps at the output is
//! eps_into(a_eval) from the grids at a0 and a1). Writing dumps does not change the run: the CSV is bitwise the same.
use kz3d::cosmo::*;
use kz3d::checkpoint::Checkpoint;
use kz3d::pm::{run_with_pm_hook, PmSchedule};
use std::borrow::Cow;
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
    let num = |k: &str, d: f64| o.get(k).map(|v| v.parse::<f64>().unwrap_or_else(|_| panic!("--{k} needs a number"))).unwrap_or(d);
    let n = num("n", 128.0) as usize;
    let boxl = num("box", 64.0);
    let dx = boxl / n as f64;
    let (lc, zstar, om) = (num("lc", 1.0), num("zstar", 1.0), num("om", 0.315));
    let a_star = 1.0 / (1.0 + zstar);
    let a_init = num("ainit", (0.4 * a_star).min(0.3));
    let threads = num("threads", 4.0) as usize;
    let (lseed, noise) = (num("lseed", 1.0) as u64, num("noise", 0.0) as u64);
    let outs: Vec<f64> = o.get("outs").cloned().unwrap_or("0.5,0.25,0.0".into()).split(',').map(|v| v.parse().expect("number")).collect();
    assert!(outs.windows(2).all(|w| w[0] > w[1]), "--outs must be decreasing redshifts");
    assert!(1.0 / (1.0 + outs[0]) > a_init, "first output redshift is before the start (a_init = {a_init})");
    let m = Model { n, dx, dt: num("cfl", 0.4) * dx, lc, a_star, eps_cap: num("cap", 30.0), threads, bg: Background::lcdm(om) };
    assert!(dx <= 0.75 * lc, "lattice too coarse: need dx <= 0.75 L_C to resolve a wall (dx = {dx}, L_C = {lc})");
    let (deep, refresh) = (num("deep", 0.1), num("refresh", 4.0) as usize);
    let save = o.get("save").cloned();
    // FU24 item 3: output only. None = save at every output (unchanged behaviour).
    let saveat: Option<Vec<f64>> = o.get("saveat").map(|v| v.split(',').map(|x| x.parse().expect("--saveat needs numbers")).collect());
    if let Some(sa) = &saveat {
        assert!(save.is_some(), "--saveat needs --save");
        assert!(sa.iter().all(|z| outs.contains(z)), "--saveat redshifts must be in --outs");
    }
    if let Some(d) = &save {
        std::fs::create_dir_all(d).expect("create save dir");
    }
    let pm_mode = match o.get("density").map(String::as_str) {
        None | Some("lognormal") => false,
        Some("pm") => true,
        Some(v) => panic!("--density must be lognormal or pm, got {v}"),
    };
    let mut pm = None;
    let r_s = num("smooth", 0.0);
    let ckdir = o.get("ckdir").cloned();
    let (ckevery, stopat) = (num("ckevery", 0.0) as usize, num("stopat", 0.0) as usize);
    let dumpdir = o.get("dumpdens").cloned();
    let (dumpfrom, dumpevery) = (num("dumpfrom", 0.0), num("dumpevery", 1.0) as usize);
    assert!(dumpdir.is_none() || pm_mode, "--dumpdens needs --density pm");
    assert!(dumpevery >= 1, "--dumpevery must be >= 1");
    if let Some(d) = &dumpdir {
        std::fs::create_dir_all(d).expect("create dumpdens dir");
    }
    let mut resume = o.get("resume").map(|f| Checkpoint::load(f));
    assert!(pm_mode || (ckdir.is_none() && resume.is_none()), "checkpoints need --density pm");
    assert!(stopat == 0 || ckdir.is_some(), "--stopat needs --ckdir");
    // PM mode: the density at the field's start, kept in f32 for g_rms and for the basins in `measure`
    let mut g32: Vec<f32> = Vec::new();
    let take = |c: &mut Cow<'static, [f32]>| std::mem::take(c).into_owned();
    let (g, bracket) = if let Some(ck) = resume.as_mut() {
        let np = num("np", n as f64) as usize;
        assert_eq!(ck.x.len(), 3 * np * np * np, "checkpoint is for another --np");
        let (x, pp, pg) = (take(&mut ck.x), take(&mut ck.p), take(&mut ck.pm_g));
        let p = kz3d::pm::Pm::from_parts(np, np, boxl, m.bg, ck.pm_a, x, pp, pg, threads, num("deconv", 0.0) as i32);
        let sched = PmSchedule { a0: ck.sched_a0, a_end: ck.sched_a_end, steps: ck.sched_steps as usize, j: ck.sched_j as usize };
        assert_eq!(sched.steps, num("pmsteps", 200.0) as usize, "checkpoint is for another --pmsteps");
        pm = Some((p, sched));
        g32 = take(&mut ck.g);
        let b = DensityBracket { a0: ck.dens_a0, a1: ck.dens_a1, d0: take(&mut ck.d0), d1: take(&mut ck.d1) };
        (g32.iter().map(|&v| v as f64).collect(), Some(b))
    } else if pm_mode {
        let np = num("np", n as f64) as usize;
        let path = o.get("glin").expect("--density pm needs --glin FILE");
        let bytes = std::fs::read(path).expect("read --glin");
        assert_eq!(bytes.len(), 4 * np * np * np, "--glin file has the wrong size for np = {np}");
        let delta0: Vec<f64> = bytes.chunks_exact(4).map(|b| f32::from_le_bytes([b[0], b[1], b[2], b[3]]) as f64).collect();
        drop(bytes);
        let pm_a0 = num("pmainit", 0.02);
        assert!(pm_a0 <= a_init, "--pmainit must not be after the field's start");
        let mut p = kz3d::pm::Pm::zeldovich(np, np, boxl, m.bg, &delta0, pm_a0, threads, num("deconv", 0.0) as i32);
        drop(delta0);
        // run the particles to the last output, which may lie past a = 1
        let mut sched = PmSchedule { a0: pm_a0, a_end: 1.0 / (1.0 + outs[outs.len() - 1]), steps: num("pmsteps", 200.0) as usize, j: 0 };
        while sched.a(sched.j + 1) <= a_init {
            sched.j += 1;
            p.step_to(sched.a(sched.j));
        }
        let (mut d0, mut d1) = (vec![0.0f32; n * n * n], vec![0.0f32; n * n * n]);
        p.density_into(n, r_s, &mut d0);
        let a0 = p.a;
        sched.j += 1;
        p.step_to(sched.a(sched.j));
        p.density_into(n, r_s, &mut d1);
        p.release_buffers();
        let b = DensityBracket { a0, a1: p.a, d0, d1 };
        g32 = b.d0.clone();
        pm = Some((p, sched));
        (g32.iter().map(|&v| v as f64).collect(), Some(b))
    } else {
        let g: Vec<f64> = match o.get("landscape") {
            Some(path) => {
                let bytes = std::fs::read(path).expect("read landscape");
                assert_eq!(bytes.len(), 4 * n * n * n, "landscape file has the wrong size for n = {n}");
                bytes.chunks_exact(4).map(|b| f32::from_le_bytes([b[0], b[1], b[2], b[3]]) as f64).collect()
            }
            None => {
                let sigma = num("sigma", 1.5);
                landscape(n, num("ell", 6.0), lseed).iter().map(|v| sigma * v).collect()
            }
        };
        (g, None)
    };
    let mut s = Symmetron::new(m, g, a_init);
    if pm_mode {
        // only g_var was needed from it; g32 keeps the values
        s.g = Vec::new();
    }
    s.dens = bracket;
    // follow-up 20 rung B: the symmetron fifth force on the particles (off unless --beta is given and nonzero)
    let beta = num("beta", 0.0);
    if beta != 0.0 {
        let (p, _) = pm.as_mut().expect("--beta needs --density pm");
        assert_eq!(p.nm, n, "--beta needs the field lattice to be the force mesh (--np = --n)");
        let coef = kz3d::pm::Fifth::coef(beta, om, m.bg.h0, lc, a_star);
        eprintln!("fifth force on: beta {beta}, coef phi_0^2/M^2 = {coef:e}");
        p.fifth = Some(kz3d::pm::Fifth { coef, chi: s.chi.iter().map(|&v| v as f32).collect(), a: p.a });
    }
    // the CSV so far, kept for checkpoints
    let mut csv = String::new();
    let (start, mut k0) = match resume.as_mut() {
        Some(ck) => {
            assert_eq!(ck.chi.len(), n * n * n, "checkpoint is for another --n");
            s.a = ck.a;
            s.chi = std::mem::take(&mut ck.chi).into_owned();
            s.pi = std::mem::take(&mut ck.pi).into_owned();
            csv.push_str(&ck.csv);
            print!("{csv}");
            (ck.out as usize, ck.k as usize)
        }
        None => {
            s.seed(num("amp", 1e-4), 1000 * lseed + 7919 * noise + 13);
            csv += &format!(
                "# n={n} box={boxl} dx={dx} lc={lc} zstar={zstar} om={om} a_init={a_init} g_rms={:.4} lseed={lseed} noise={noise} amp={} cap={} dt={}\n",
                s.g_var.sqrt(), num("amp", 1e-4), m.eps_cap, m.dt
            );
            csv += "z,a,broken_frac,void_pieces,pieces_condensed,wall_links,wall_links_condensed,wall_area_per_volume,domains,domains_condensed,mean_abs_chi\n";
            print!("{csv}");
            (0, 0)
        }
    };
    drop(resume);
    let checkpoint = |s: &Symmetron, p: &kz3d::pm::Pm, sched: &PmSchedule, out: usize, k: usize, csv: &str, name: &str| {
        let b = s.dens.as_ref().unwrap();
        let ck = Checkpoint {
            out: out as u64, k: k as u64, sched_j: sched.j as u64, sched_steps: sched.steps as u64, sched_a0: sched.a0,
            sched_a_end: sched.a_end, a: s.a, pm_a: p.a, dens_a0: b.a0, dens_a1: b.a1, csv: Cow::Borrowed(csv),
            chi: Cow::Borrowed(&s.chi), pi: Cow::Borrowed(&s.pi), g: Cow::Borrowed(&g32), d0: Cow::Borrowed(&b.d0),
            d1: Cow::Borrowed(&b.d1), x: Cow::Borrowed(&p.x), p: Cow::Borrowed(&p.p), pm_g: Cow::Borrowed(&p.g),
        };
        eprintln!("  checkpoint {}", ck.save(ckdir.as_deref().unwrap(), name));
    };
    let tag = format!("n{n}_box{boxl}_lc{lc}_zs{zstar}_l{lseed}_noise{noise}");
    for (i, &z) in outs.iter().enumerate().skip(start) {
        let t = std::time::Instant::now();
        match &mut pm {
            None => s.run_to(1.0 / (1.0 + z), refresh),
            Some((p, sched)) => {
                let mut hook = |s: &Symmetron, p: &kz3d::pm::Pm, sched: &PmSchedule, k: usize| {
                    let due = |every: usize| every > 0 && sched.j % every == 0;
                    if ckdir.is_some() && (due(ckevery) || sched.j == stopat) {
                        checkpoint(s, p, sched, i, k, &csv, &format!("ck_j{:04}", sched.j));
                    }
                    if let Some(d) = &dumpdir {
                        let b = s.dens.as_ref().unwrap();
                        if sched.j % dumpevery == 0 && b.a1 >= dumpfrom {
                            dump_density(d, b.a1, &b.d1);
                        }
                    }
                    sched.j == stopat
                };
                if run_with_pm_hook(&mut s, p, sched, 1.0 / (1.0 + z), refresh, r_s, k0, &mut hook) {
                    eprintln!("stopped after PM step {stopat}");
                    return;
                }
                k0 = 0;
            }
        }
        // the last field step may end just past a = 1, the end of the PM run
        // the PM mesh buffers are not needed while measuring
        if let Some((p, _)) = &mut pm {
            p.release_buffers();
        }
        let a_eval = s.dens.as_ref().map_or(s.a, |b| s.a.min(b.a1));
        let eps = s.eps_field(a_eval);
        if let (Some(d), Some(b)) = (&dumpdir, s.dens.as_ref()) {
            dump_density(d, b.a0, &b.d0);
            dump_density(d, b.a1, &b.d1);
            append_index(d, &format!("# out z={z} a_eval={a_eval:?} a0={:?} a1={:?}", b.a0, b.a1));
        }
        let g64: Vec<f64> = g32.iter().map(|&v| v as f64).collect();
        let out = measure(n, if pm_mode { &g64 } else { &s.g }, &s.chi, |f| eps[f], deep);
        drop(g64);
        let mean_abs = s.chi.iter().map(|v| v.abs()).sum::<f64>() / s.chi.len() as f64;
        let row = format!(
            "{},{:.5},{:.4},{},{},{},{},{:.6},{},{},{:.4}\n",
            z, s.a, out.broken_frac, out.void_pieces, out.pieces_condensed, out.wall_links, out.wall_links_condensed,
            out.wall_links_condensed as f64 * dx * dx / boxl.powi(3), out.domains, out.domains_condensed, mean_abs
        );
        print!("{row}");
        csv += &row;
        if let (Some(d), true) = (&save, saveat.as_ref().map_or(true, |sa| sa.contains(&z))) {
            let bytes: Vec<u8> = s.chi.iter().map(|v| (100.0 * v).round().clamp(-127.0, 127.0) as i8 as u8).collect();
            std::fs::write(format!("{d}/chi_{tag}_z{z}.i8"), bytes).expect("write field");
            let eb: Vec<u8> = eps.iter().flat_map(|v| (*v as f32).to_le_bytes()).collect();
            std::fs::write(format!("{d}/eps_{tag}_z{z}.f32"), eb).expect("write eps");
        }
        eprintln!("  z={z}: {:.0}s", t.elapsed().as_secs_f64());
    }
    if let (Some(_), Some((p, sched))) = (&ckdir, &pm) {
        checkpoint(&s, p, sched, outs.len(), 0, &csv, "ck_final");
    }
}


/// Write one density grid to DIR/dens_a{a:.6}.f32 and list it in DIR/dumps.txt, unless that file exists already
/// (the same grid at an output, or a run resumed from a checkpoint).
fn dump_density(dir: &str, a: f64, d: &[f32]) {
    let name = format!("dens_a{a:.6}.f32");
    let path = format!("{dir}/{name}");
    if std::path::Path::new(&path).exists() {
        return;
    }
    let bytes: Vec<u8> = d.iter().flat_map(|v| v.to_le_bytes()).collect();
    std::fs::write(&path, bytes).expect("write density dump");
    append_index(dir, &format!("{a:?} {name}"));
}

fn append_index(dir: &str, line: &str) {
    use std::io::Write;
    let mut f = std::fs::OpenOptions::new().create(true).append(true).open(format!("{dir}/dumps.txt")).expect("dumps.txt");
    writeln!(f, "{line}").expect("write dumps.txt");
}
