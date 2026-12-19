//! Checkpoint of a `symm --density pm` run: everything needed to continue bitwise-identically.
//! Little-endian binary: magic, scalars, the CSV text printed so far, the arrays, an end marker (so a
//! file cut short by a crash is refused on load). There is no random-number state to keep: the field is
//! seeded once at the start (noise enters only there) and the particle-mesh run is deterministic.
use std::borrow::Cow;
use std::io::{BufReader, BufWriter, Read, Write};

const MAGIC: &[u8; 8] = b"KZCK0002";
const END: &[u8; 8] = b"KZCKEND!";

/// Borrowed when saving (no copy of the large arrays), owned when loaded.
pub struct Checkpoint<'a> {
    /// output index the run was working towards
    pub out: u64,
    /// field steps already taken inside run_with_pm for that output (sets the eps refresh phase)
    pub k: u64,
    pub sched_j: u64,
    pub sched_steps: u64,
    pub sched_a0: f64,
    pub sched_a_end: f64,
    /// field scale factor
    pub a: f64,
    pub pm_a: f64,
    pub dens_a0: f64,
    pub dens_a1: f64,
    pub csv: Cow<'a, str>,
    pub chi: Cow<'a, [f64]>,
    pub pi: Cow<'a, [f64]>,
    pub g: Cow<'a, [f32]>,
    pub d0: Cow<'a, [f32]>,
    pub d1: Cow<'a, [f32]>,
    pub x: Cow<'a, [f32]>,
    pub p: Cow<'a, [f32]>,
    pub pm_g: Cow<'a, [f32]>,
}

fn put_vec(w: &mut impl Write, v: &[f64]) -> std::io::Result<()> {
    w.write_all(&(v.len() as u64).to_le_bytes())?;
    for x in v {
        w.write_all(&x.to_le_bytes())?;
    }
    Ok(())
}

fn put_vec32(w: &mut impl Write, v: &[f32]) -> std::io::Result<()> {
    w.write_all(&(v.len() as u64).to_le_bytes())?;
    for x in v {
        w.write_all(&x.to_le_bytes())?;
    }
    Ok(())
}

fn get_vec32(r: &mut impl Read) -> Vec<f32> {
    let len = u64::from_le_bytes(get8(r)) as usize;
    (0..len)
        .map(|_| {
            let mut b = [0u8; 4];
            r.read_exact(&mut b).expect("checkpoint cut short");
            f32::from_le_bytes(b)
        })
        .collect()
}

fn get8(r: &mut impl Read) -> [u8; 8] {
    let mut b = [0u8; 8];
    r.read_exact(&mut b).expect("checkpoint cut short");
    b
}

fn get_vec(r: &mut impl Read) -> Vec<f64> {
    let len = u64::from_le_bytes(get8(r)) as usize;
    (0..len).map(|_| f64::from_le_bytes(get8(r))).collect()
}

impl Checkpoint<'_> {
    /// Write to `{dir}/{name}.bin`, or `{name}_r1.bin`, `_r2`, ... if that exists: never overwrites. Returns the path.
    pub fn save(&self, dir: &str, name: &str) -> String {
        std::fs::create_dir_all(dir).expect("create checkpoint dir");
        let (path, file) = (0..)
            .find_map(|r| {
                let path = if r == 0 { format!("{dir}/{name}.bin") } else { format!("{dir}/{name}_r{r}.bin") };
                match std::fs::OpenOptions::new().write(true).create_new(true).open(&path) {
                    Ok(f) => Some((path, f)),
                    Err(e) if e.kind() == std::io::ErrorKind::AlreadyExists => None,
                    Err(e) => panic!("open {path}: {e}"),
                }
            })
            .unwrap();
        let mut w = BufWriter::with_capacity(1 << 22, file);
        let res = (|| {
            w.write_all(MAGIC)?;
            for u in [self.out, self.k, self.sched_j, self.sched_steps] {
                w.write_all(&u.to_le_bytes())?;
            }
            for f in [self.sched_a0, self.sched_a_end, self.a, self.pm_a, self.dens_a0, self.dens_a1] {
                w.write_all(&f.to_le_bytes())?;
            }
            w.write_all(&(self.csv.len() as u64).to_le_bytes())?;
            w.write_all(self.csv.as_bytes())?;
            for v in [&self.chi, &self.pi] {
                put_vec(&mut w, v.as_ref())?;
            }
            for v in [&self.g, &self.d0, &self.d1, &self.x, &self.p, &self.pm_g] {
                put_vec32(&mut w, v.as_ref())?;
            }
            w.write_all(END)?;
            w.flush()
        })();
        res.unwrap_or_else(|e| panic!("write {path}: {e}"));
        path
    }

    pub fn load(path: &str) -> Checkpoint<'static> {
        let mut r = BufReader::with_capacity(1 << 22, std::fs::File::open(path).unwrap_or_else(|e| panic!("open {path}: {e}")));
        assert_eq!(&get8(&mut r), MAGIC, "{path} is not a kz3d checkpoint");
        let mut u = || u64::from_le_bytes(get8(&mut r));
        let (out, k, sched_j, sched_steps) = (u(), u(), u(), u());
        let mut f = || f64::from_le_bytes(get8(&mut r));
        let (sched_a0, sched_a_end, a, pm_a, dens_a0, dens_a1) = (f(), f(), f(), f(), f(), f());
        let len = u64::from_le_bytes(get8(&mut r)) as usize;
        let mut buf = vec![0u8; len];
        r.read_exact(&mut buf).expect("checkpoint cut short");
        let csv = Cow::Owned(String::from_utf8(buf).expect("checkpoint CSV text"));
        let (chi, pi) = (Cow::Owned(get_vec(&mut r)), Cow::Owned(get_vec(&mut r)));
        let mut v = || Cow::Owned(get_vec32(&mut r));
        let (g, d0, d1, x, p, pm_g) = (v(), v(), v(), v(), v(), v());
        assert_eq!(&get8(&mut r), END, "{path}: no end marker (file cut short?)");
        Checkpoint { out, k, sched_j, sched_steps, sched_a0, sched_a_end, a, pm_a, dens_a0, dens_a1, csv, chi, pi, g, d0, d1, x, p, pm_g }
    }
}
