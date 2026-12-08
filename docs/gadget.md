# Gadget-2 snapshot export

`Gravity.save_gadget(path)` writes one Gadget-2 file in format 1 (SnapFormat = 1), following the GADGET-2 user's
guide (Springel 2005), Sec. 6.1, Tables 2 and 4:

- Fortran-style blocks: a 4-byte length before and after each.
- A 256-byte header in Table 4's field order.
- Then `float pos[N][3]`, `float vel[N][3]` and `unsigned int id[N]`.

All particles are type 1 ("Halo") with one mass in the header's mass table, so there is no mass block.

Units are the guide's default system: h⁻¹ kpc, km/s and 10¹⁰ h⁻¹ M_sun. Velocities are Gadget's u = v/√a, where v
is the peculiar velocity. IDs run from 1 to N in the particle grid's order. Ω_Λ = 1 − Ω_m, and h comes from the
Cosmology.

Test (B3): `tests/test_gadget.py` writes a snapshot and reads it back with a reader written from the guide (no code
shared with the writer) and with pynbody 2.8. Positions, velocities, IDs and every header field are bitwise equal.
