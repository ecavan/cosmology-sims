//! Particle-mesh gravity: FFT, Zel'dovich and linear-field initial conditions, PM stepping, checkpoints.
//! Copied from kz3d (cosmology-research 566f633); `ics` is a port of python/walls/make_density.py.

pub mod checkpoint;
pub mod cosmo;
pub mod fft;
pub mod gadget;
pub mod ics;
pub mod lpt2;
pub mod mg;
pub mod pm;
pub mod rng;

#[inline]
pub fn idx(n: usize, x: usize, y: usize, z: usize) -> usize {
    (z * n + y) * n + x
}
