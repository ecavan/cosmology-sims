//! Gadget-2 snapshot files, format 1 (SnapFormat = 1), as specified in the GADGET-2 user's guide (V. Springel 2005),
//! Sec. 6.1, Tables 2 and 4: Fortran-style blocks (4-byte length before and after each), a 256-byte header, then
//! float pos[N][3], float vel[N][3], unsigned int id[N]. All particles are type 1 ("Halo") with one mass in
//! Massarr, so there is no mass block. Little-endian.
//! Units: the guide's default system, h^-1 kpc, km/s, 1e10 h^-1 M_sun. Velocities u = v / sqrt(a) (peculiar v).

use crate::pm::Pm;
use std::io::{BufWriter, Write};

/// Speed of light in km/s (exact, SI definition of the metre).
pub const C_KMS: f64 = 299_792.458;

#[derive(Clone, Debug, PartialEq)]
pub struct Header {
    pub npart: [u32; 6],
    pub massarr: [f64; 6],
    pub time: f64,
    pub redshift: f64,
    pub flag_sfr: i32,
    pub flag_feedback: i32,
    pub nall: [u32; 6],
    pub flag_cooling: i32,
    pub num_files: i32,
    pub box_size: f64,
    pub omega0: f64,
    pub omega_lambda: f64,
    pub hubble_param: f64,
    pub flag_age: i32,
    pub flag_metals: i32,
    pub nall_hw: [u32; 6],
    pub flag_entr_ics: i32,
}

impl Header {
    /// The 256 bytes of Table 4 (fields in order, then zero fill).
    pub fn to_bytes(&self) -> Vec<u8> {
        let mut b = Vec::with_capacity(256);
        self.npart.iter().for_each(|v| b.extend(v.to_le_bytes()));
        self.massarr.iter().for_each(|v| b.extend(v.to_le_bytes()));
        b.extend(self.time.to_le_bytes());
        b.extend(self.redshift.to_le_bytes());
        b.extend(self.flag_sfr.to_le_bytes());
        b.extend(self.flag_feedback.to_le_bytes());
        self.nall.iter().for_each(|v| b.extend(v.to_le_bytes()));
        b.extend(self.flag_cooling.to_le_bytes());
        b.extend(self.num_files.to_le_bytes());
        for v in [self.box_size, self.omega0, self.omega_lambda, self.hubble_param] {
            b.extend(v.to_le_bytes());
        }
        b.extend(self.flag_age.to_le_bytes());
        b.extend(self.flag_metals.to_le_bytes());
        self.nall_hw.iter().for_each(|v| b.extend(v.to_le_bytes()));
        b.extend(self.flag_entr_ics.to_le_bytes());
        assert_eq!(b.len(), 196);
        b.resize(256, 0);
        b
    }
}

fn block<W: Write>(w: &mut W, data: &[u8]) -> std::io::Result<()> {
    let n = u32::try_from(data.len()).expect("Gadget format 1 blocks must be < 4 GB");
    w.write_all(&n.to_le_bytes())?;
    w.write_all(data)?;
    w.write_all(&n.to_le_bytes())
}

/// Write a single-file snapshot of a particle-mesh state. `particle_mass` in 1e10 h^-1 M_sun; `h` is H0 / 100.
pub fn write_snapshot(path: &str, pm: &Pm, particle_mass: f64, h: f64) -> std::io::Result<Header> {
    let n = pm.x.len() / 3;
    assert!(n < u32::MAX as usize, "more than 2^32 - 1 particles");
    let a = pm.a;
    let hd = Header {
        npart: [0, n as u32, 0, 0, 0, 0],
        massarr: [0.0, particle_mass, 0.0, 0.0, 0.0, 0.0],
        time: a,
        redshift: 1.0 / a - 1.0,
        flag_sfr: 0,
        flag_feedback: 0,
        nall: [0, n as u32, 0, 0, 0, 0],
        flag_cooling: 0,
        num_files: 1,
        box_size: pm.boxl * 1000.0,
        omega0: pm.bg.om,
        omega_lambda: 1.0 - pm.bg.om,
        hubble_param: h,
        flag_age: 0,
        flag_metals: 0,
        nall_hw: [0; 6],
        flag_entr_ics: 0,
    };
    let mut w = BufWriter::new(std::fs::File::create(path)?);
    block(&mut w, &hd.to_bytes())?;
    // positions: Mpc/h -> kpc/h
    let pos: Vec<u8> = pm.x.iter().flat_map(|&v| ((v as f64 * 1000.0) as f32).to_le_bytes()).collect();
    block(&mut w, &pos)?;
    drop(pos);
    // p = a^2 dx/dt (c = 1) -> peculiar v = p / a (units of c) -> u = v / sqrt(a), km/s
    let fac = C_KMS / (a * a.sqrt());
    let vel: Vec<u8> = pm.momenta().iter().flat_map(|&v| ((v as f64 * fac) as f32).to_le_bytes()).collect();
    block(&mut w, &vel)?;
    drop(vel);
    let ids: Vec<u8> = (1..=n as u32).flat_map(|i| i.to_le_bytes()).collect();
    block(&mut w, &ids)?;
    w.flush()?;
    Ok(hd)
}
