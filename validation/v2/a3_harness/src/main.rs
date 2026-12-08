// A3: PM np = 64, box 64, 50 steps (uniform in ln a, 0.02 -> 1), seed-1 linear field: old kz3d vs new gravity.
fn main() {
    let a: Vec<String> = std::env::args().collect();
    let bytes = std::fs::read(&a[1]).unwrap();
    let d: Vec<f64> = bytes.chunks_exact(4).map(|b| f32::from_le_bytes([b[0], b[1], b[2], b[3]]) as f64).collect();
    let (np, boxl, steps, a0) = (64usize, 64.0, 50usize, 0.02f64);
    let mut old = kz3d::pm::Pm::zeldovich(np, np, boxl, kz3d::cosmo::Background::lcdm(0.315), &d, a0, 4, 2);
    let mut new = gravity::pm::Pm::zeldovich(np, np, boxl, gravity::cosmo::Background::lcdm(0.315), &d, a0, 4, 2);
    for j in 1..=steps {
        let aj = a0 * (1.0 / a0).powf(j as f64 / steps as f64);
        old.step_to(aj);
        new.step_to(aj);
    }
    let xb = |v: &[f32]| v.iter().map(|x| x.to_bits()).collect::<Vec<_>>();
    let same_x = xb(&old.x) == xb(&new.x);
    let same_p = xb(&old.p) == xb(&new.p);
    let po = kz3d::pm::power_spectrum(&old.deposit(np, 3), np, boxl, 3, 4);
    let pn = analysis::power_spectrum(&new.deposit(np, 3), np, boxl, 3, 4);
    let same_pk = po.len() == pn.len() && po.iter().zip(&pn).all(|(o, n)| o.0.to_bits() == n.0.to_bits() && o.1.to_bits() == n.1.to_bits() && o.2 == n.2);
    let nd = old.x.iter().zip(&new.x).filter(|(a, b)| a.to_bits() != b.to_bits()).count();
    println!("a = {}: positions bitwise {same_x} ({nd} differ of {}), momenta bitwise {same_p}, P(k) bitwise {same_pk} ({} shells)", new.a, old.x.len(), pn.len());
    std::process::exit(if same_x && same_p && same_pk { 0 } else { 1 });
}
