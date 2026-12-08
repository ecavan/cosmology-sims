//! B2 (friends-of-friends) known-answer test: exact membership on synthetic Plummer spheres.
//! Five Plummer spheres (scale radius 1, 1500 particles each; one straddles the periodic corner) plus 3000 uniform
//! background particles in a 60^3 box. Pass mark (fixed before the run): the cell-list FoF partition equals, exactly,
//! the partition from a brute-force O(N^2) search with the same linking length (connected components of the
//! "distance < ll" graph). Extra check (added by the implementer, not the instructor's mark): for ll >= 0.3, every
//! particle within 0.5 scale radii of a centre is in that sphere's group and no two spheres share a group. As first
//! written (1.5 scale radii, all ll) it failed at ll = 0.15, correctly: the mean spacing at r = 1.5 is ~0.38 > ll.
use analysis::fof::fof;
use gravity::rng::Rng;

fn sample() -> (Vec<f32>, Vec<i32>, Vec<[f64; 3]>) {
    let boxl = 60.0;
    let centres = [[10.0, 10.0, 10.0], [40.0, 15.0, 30.0], [25.0, 45.0, 50.0], [50.0, 50.0, 12.0], [0.3, 59.8, 0.5]];
    let mut rng = Rng::new(7);
    let (mut x, mut tag) = (Vec::new(), Vec::new());
    for (s, c) in centres.iter().enumerate() {
        for _ in 0..1500 {
            // Plummer: enclosed mass fraction u = r^3 / (r^2 + 1)^(3/2)  ->  r = 1 / sqrt(u^(-2/3) - 1)
            let u = rng.uniform().clamp(1e-9, 0.999);
            let r = 1.0 / (u.powf(-2.0 / 3.0) - 1.0).sqrt();
            let (ct, ph) = (2.0 * rng.uniform() - 1.0, 2.0 * std::f64::consts::PI * rng.uniform());
            let st = (1.0 - ct * ct).sqrt();
            let p = [c[0] + r * st * ph.cos(), c[1] + r * st * ph.sin(), c[2] + r * ct];
            for v in p {
                x.push(v.rem_euclid(boxl) as f32);
            }
            tag.push(s as i32);
        }
    }
    for _ in 0..3000 {
        for _ in 0..3 {
            x.push((boxl * rng.uniform()) as f32);
        }
        tag.push(-1);
    }
    (x, tag, centres.to_vec())
}

fn brute(x: &[f32], boxl: f64, ll: f64) -> Vec<usize> {
    let n = x.len() / 3;
    let mut p: Vec<usize> = (0..n).collect();
    fn find(p: &mut [usize], mut i: usize) -> usize {
        while p[i] != i {
            p[i] = p[p[i]];
            i = p[i];
        }
        i
    }
    for i in 0..n {
        for j in i + 1..n {
            let mut s = 0.0;
            for k in 0..3 {
                let mut d = (x[3 * i + k] as f64 - x[3 * j + k] as f64).abs();
                if d > boxl / 2.0 {
                    d = boxl - d;
                }
                s += d * d;
            }
            if s < ll * ll {
                let (a, b) = (find(&mut p, i), find(&mut p, j));
                p[a.max(b)] = a.min(b);
            }
        }
    }
    (0..n).map(|i| find(&mut p, i)).collect()
}

#[test]
fn plummer_membership_exact() {
    let (x, tag, centres) = sample();
    let boxl = 60.0;
    for ll in [0.15, 0.3, 0.6] {
        let (label, sizes) = fof(&x, boxl, ll);
        let root = brute(&x, boxl, ll);
        let n = tag.len();
        // same partition: i ~ j in one iff i ~ j in the other (compare via first-member maps)
        let mut map_a = std::collections::HashMap::new();
        let mut map_b = std::collections::HashMap::new();
        for i in 0..n {
            let a = *map_a.entry(label[i]).or_insert(i);
            let b = *map_b.entry(root[i]).or_insert(i);
            assert_eq!(a, b, "ll = {ll}: particle {i} grouped differently");
        }
        assert_eq!(sizes.iter().sum::<usize>(), n);
        let mut sphere_group = vec![u32::MAX; centres.len()];
        for i in 0..n {
            if tag[i] < 0 {
                continue;
            }
            let c = centres[tag[i] as usize];
            let mut r2 = 0.0;
            for k in 0..3 {
                let mut d = (x[3 * i + k] as f64 - c[k].rem_euclid(boxl)).abs();
                if d > boxl / 2.0 {
                    d = boxl - d;
                }
                r2 += d * d;
            }
            if ll >= 0.3 && r2 < 0.5 * 0.5 {
                let g = &mut sphere_group[tag[i] as usize];
                if *g == u32::MAX {
                    *g = label[i];
                }
                assert_eq!(*g, label[i], "ll = {ll}: core of sphere {} split", tag[i]);
            }
        }
        let mut uniq = sphere_group.clone();
        uniq.sort();
        uniq.dedup();
        if ll >= 0.3 {
            assert_eq!(uniq.len(), centres.len(), "ll = {ll}: spheres merged");
        }
        let big: Vec<usize> = sphere_group.iter().filter(|&&g| g != u32::MAX).map(|&g| sizes[g as usize]).collect();
        println!("ll = {ll}: {} groups; sphere groups sizes {big:?}; identical to brute force", sizes.len());
    }
}
