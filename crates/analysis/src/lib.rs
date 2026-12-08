//! Measurements on lattice fields: watershed basins, connected components, links, walls and domains
//! (`measure`), and the power spectrum of a density grid. Copied from kz3d (cosmology-research 566f633).

pub mod fof;
pub mod spectrum;
pub use gravity::idx;
pub use spectrum::power_spectrum;

/// The six neighbours of a flat index on the periodic lattice.
#[inline]
pub fn neighbours(n: usize, f: usize) -> [usize; 6] {
    let (x, y, z) = (f % n, (f / n) % n, f / (n * n));
    let (xm, xp) = (if x == 0 { n - 1 } else { x - 1 }, if x == n - 1 { 0 } else { x + 1 });
    let (ym, yp) = (if y == 0 { n - 1 } else { y - 1 }, if y == n - 1 { 0 } else { y + 1 });
    let (zm, zp) = (if z == 0 { n - 1 } else { z - 1 }, if z == n - 1 { 0 } else { z + 1 });
    [idx(n, xm, y, z), idx(n, xp, y, z), idx(n, x, ym, z), idx(n, x, yp, z), idx(n, x, y, zm), idx(n, x, y, zp)]
}

/// Watershed basins of the landscape: every site slides to its lowest neighbour until it reaches
/// a local minimum. Returns (basin label per site, number of basins = number of local minima).
pub fn basins(n: usize, g: &[f64]) -> (Vec<u32>, usize) {
    let len = g.len();
    let down: Vec<usize> = (0..len)
        .map(|f| {
            let mut best = f;
            for nb in neighbours(n, f) {
                if g[nb] < g[best] {
                    best = nb;
                }
            }
            best
        })
        .collect();
    let mut label = vec![u32::MAX; len];
    let mut count = 0u32;
    let mut path = Vec::new();
    for f in 0..len {
        if label[f] != u32::MAX {
            continue;
        }
        path.clear();
        let mut cur = f;
        while label[cur] == u32::MAX && down[cur] != cur {
            path.push(cur);
            cur = down[cur];
        }
        if label[cur] == u32::MAX {
            label[cur] = count;
            count += 1;
        }
        let l = label[cur];
        for &q in &path {
            label[q] = l;
        }
    }
    (label, count as usize)
}

/// Connected components (6-neighbour) of the sites where `key(i)` is Some, joining neighbours with
/// equal keys. Returns the component sizes.
pub fn components<K: PartialEq + Copy, F: Fn(usize) -> Option<K>>(n: usize, key: F) -> Vec<usize> {
    let len = n * n * n;
    let mut seen = vec![false; len];
    let mut sizes = Vec::new();
    let mut stack = Vec::new();
    for f in 0..len {
        if seen[f] {
            continue;
        }
        let Some(k) = key(f) else { continue };
        seen[f] = true;
        stack.push(f);
        let mut size = 0;
        while let Some(c) = stack.pop() {
            size += 1;
            for nb in neighbours(n, c) {
                if !seen[nb] && key(nb) == Some(k) {
                    seen[nb] = true;
                    stack.push(nb);
                }
            }
        }
        sizes.push(size);
    }
    sizes
}

/// Like `components`, but also returns a label per site (u32::MAX where the key is None).
pub fn components_labelled<K: PartialEq + Copy, F: Fn(usize) -> Option<K>>(n: usize, key: F) -> (Vec<u32>, Vec<usize>) {
    let len = n * n * n;
    let mut label = vec![u32::MAX; len];
    let mut sizes = Vec::new();
    let mut stack = Vec::new();
    for f in 0..len {
        if label[f] != u32::MAX {
            continue;
        }
        let Some(k) = key(f) else { continue };
        let id = sizes.len() as u32;
        label[f] = id;
        stack.push(f);
        let mut size = 0;
        while let Some(c) = stack.pop() {
            size += 1;
            for nb in neighbours(n, c) {
                if label[nb] == u32::MAX && key(nb) == Some(k) {
                    label[nb] = id;
                    stack.push(nb);
                }
            }
        }
        sizes.push(size);
    }
    (label, sizes)
}

/// Number of nearest-neighbour links (each counted once) whose two ends are both in the mask and
/// for which `differ(a, b)` is true.
pub fn count_links<M: Fn(usize) -> bool, D: Fn(usize, usize) -> bool>(n: usize, mask: M, differ: D) -> usize {
    let mut c = 0;
    for f in 0..n * n * n {
        if !mask(f) {
            continue;
        }
        let nb = neighbours(n, f);
        for &q in &[nb[1], nb[3], nb[5]] {
            if mask(q) && differ(f, q) {
                c += 1;
            }
        }
    }
    c
}

#[derive(Clone, Debug)]
pub struct Outcome {
    pub broken_frac: f64,
    /// local minima of the landscape lying below the threshold: the independent "choices"
    pub minima_below: usize,
    /// connected pieces of the deep broken region ("isolated voids"), and the largest one's share of it
    pub void_pieces: usize,
    pub largest_piece_frac: f64,
    /// links between different basins inside the deep broken region. Prediction for walls: half of this.
    pub basin_links: usize,
    /// measured: links inside the deep broken region across which the field changes sign
    pub wall_links: usize,
    /// same-sign connected domains inside the deep broken region (size >= 8)
    pub domains: usize,
    /// waiting time after the ramp stopped, at which this was measured
    pub hold: f64,
    /// void pieces (size >= 8) in which the field has actually settled into a valley:
    /// mean phi^2 over the piece exceeds a quarter of its equilibrium value, mean(-eps)
    pub pieces_condensed: usize,
    /// sign-change links counted only inside condensed pieces (excludes noise in voids too small to condense)
    pub wall_links_condensed: usize,
    /// same-sign domains (size >= 8) inside condensed pieces
    pub domains_condensed: usize,
}

pub fn measure<E: Fn(usize) -> f64>(n: usize, g: &[f64], phi: &[f64], eps_final: E, deep: f64) -> Outcome {
    let len = g.len();
    let (label, _) = basins(n, g);
    let is_deep = |f: usize| eps_final(f) < -deep;
    let broken = (0..len).filter(|&f| eps_final(f) < 0.0).count();
    let minima_below = (0..len).filter(|&f| is_deep(f) && neighbours(n, f).iter().all(|&q| g[q] >= g[f])).count();
    let (piece_of, pieces) = components_labelled(n, |f| if is_deep(f) { Some(0u8) } else { None });
    let deep_total: usize = pieces.iter().sum();
    // which pieces have condensed?
    let (mut s_phi2, mut s_eps) = (vec![0.0f64; pieces.len()], vec![0.0f64; pieces.len()]);
    for f in 0..len {
        let l = piece_of[f];
        if l != u32::MAX {
            s_phi2[l as usize] += phi[f] * phi[f];
            s_eps[l as usize] += -eps_final(f);
        }
    }
    let condensed: Vec<bool> = (0..pieces.len()).map(|i| s_phi2[i] > 0.25 * s_eps[i]).collect();
    let in_condensed = |f: usize| piece_of[f] != u32::MAX && condensed[piece_of[f] as usize];
    let wall_links_condensed = count_links(n, in_condensed, |a, b| (phi[a] >= 0.0) != (phi[b] >= 0.0));
    let doms_c = components(n, |f| if in_condensed(f) { Some(phi[f] >= 0.0) } else { None });
    let basin_links = count_links(n, is_deep, |a, b| label[a] != label[b]);
    let wall_links = count_links(n, is_deep, |a, b| (phi[a] >= 0.0) != (phi[b] >= 0.0));
    let doms = components(n, |f| if is_deep(f) { Some(phi[f] >= 0.0) } else { None });
    Outcome {
        broken_frac: broken as f64 / len as f64,
        minima_below,
        void_pieces: pieces.iter().filter(|&&s| s >= 8).count(),
        largest_piece_frac: pieces.iter().cloned().max().unwrap_or(0) as f64 / deep_total.max(1) as f64,
        basin_links,
        wall_links,
        domains: doms.iter().filter(|&&s| s >= 8).count(),
        hold: f64::NAN,
        pieces_condensed: (0..pieces.len()).filter(|&i| pieces[i] >= 8 && condensed[i]).count(),
        wall_links_condensed,
        domains_condensed: doms_c.iter().filter(|&&s| s >= 8).count(),
    }
}
