//! Friends-of-friends groups (Davis, Efstathiou, Frenk & White 1985): particles closer than the linking length are
//! in the same group, transitively. Periodic box. Cell list (cells at least one linking length wide, at most one cell
//! per particle on average) and union-find; distances in f64. Deterministic: group ids are numbered in order of each
//! group's lowest particle index.

/// Group id per particle (0 .. groups-1) and the size of each group, for linking length `ll` (same units as x).
/// `x` holds 3 coordinates per particle in [0, boxl).
pub fn fof(x: &[f32], boxl: f64, ll: f64) -> (Vec<u32>, Vec<usize>) {
    let n = x.len() / 3;
    assert!(ll > 0.0 && ll < boxl / 3.0, "linking length must be in (0, box/3)");
    let max_cells = ((n as f64).cbrt().floor() as usize).max(3);
    let nc = ((boxl / ll).floor() as usize).clamp(3, max_cells);
    let cw = boxl / nc as f64;
    let cell_of = |i: usize| {
        let c = |j: usize| (((x[3 * i + j] as f64 / cw).floor() as isize).rem_euclid(nc as isize)) as usize;
        (c(2) * nc + c(1)) * nc + c(0)
    };
    // counting sort of particles by cell
    let ncell = nc * nc * nc;
    let mut start = vec![0u32; ncell + 1];
    let cells: Vec<usize> = (0..n).map(cell_of).collect();
    for &c in &cells {
        start[c + 1] += 1;
    }
    for c in 0..ncell {
        start[c + 1] += start[c];
    }
    let mut fill = start.clone();
    let mut order = vec![0u32; n];
    for (i, &c) in cells.iter().enumerate() {
        order[fill[c] as usize] = i as u32;
        fill[c] += 1;
    }
    drop(fill);
    let mut parent: Vec<u32> = (0..n as u32).collect();
    fn find(p: &mut [u32], mut i: u32) -> u32 {
        while p[i as usize] != i {
            let g = p[p[i as usize] as usize];
            p[i as usize] = g;
            i = g;
        }
        i
    }
    let ll2 = ll * ll;
    let half = 0.5 * boxl;
    let d = |i: usize, j: usize| {
        let mut s = 0.0;
        for k in 0..3 {
            let mut dd = (x[3 * i + k] as f64 - x[3 * j + k] as f64).abs();
            if dd > half {
                dd = boxl - dd;
            }
            s += dd * dd;
        }
        s
    };
    for cz in 0..nc {
        for cy in 0..nc {
            for cx in 0..nc {
                let c = (cz * nc + cy) * nc + cx;
                let own = &order[start[c] as usize..start[c + 1] as usize];
                // the 27 neighbouring cells (each pair of cells visited from both sides; pairs tested once by i < j)
                for dz in [nc - 1, 0, 1] {
                    for dy in [nc - 1, 0, 1] {
                        for dx in [nc - 1, 0, 1] {
                            let o = (((cz + dz) % nc) * nc + (cy + dy) % nc) * nc + (cx + dx) % nc;
                            let other = &order[start[o] as usize..start[o + 1] as usize];
                            for &i in own {
                                for &j in other {
                                    if i < j && d(i as usize, j as usize) < ll2 {
                                        let (a, b) = (find(&mut parent, i), find(&mut parent, j));
                                        if a != b {
                                            parent[a.max(b) as usize] = a.min(b);
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
    let mut label = vec![u32::MAX; n];
    let mut sizes = Vec::new();
    let mut id_of_root = vec![u32::MAX; n];
    for i in 0..n {
        let r = find(&mut parent, i as u32) as usize;
        if id_of_root[r] == u32::MAX {
            id_of_root[r] = sizes.len() as u32;
            sizes.push(0);
        }
        label[i] = id_of_root[r];
        sizes[label[i] as usize] += 1;
    }
    (label, sizes)
}
