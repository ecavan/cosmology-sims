# QUMOND solver: follow-up to tests c and e

Written and committed before any run below. In the first round 22 of 24 checks passed. Two FAILED and stay FAILED:
c (`simple`, `total`): 5.8 % from the published far-field form, mark 5 %; e (`simple`, `arg`): self-acceleration 0.0051 a0, mark 0.005.
What was already seen when these marks were set: the self-acceleration does not shrink with the mesh spacing when a body is always 4 cells in
radius (0.0037, 0.0051, 0.0057 a0), and it is zero in an exact integral for a point mass; most of it comes from inside the body.

| | question | setup | pass mark |
|---|---|---|---|
| e2 | does the self-acceleration vanish when the body is resolved? | one body of fixed radius 1.25 kau, L = 40 kau, N = 128, 256, 512, so 4, 8, 16 cells in radius; both nu, both readings | at 16 cells below 0.001 a0 in all four cases, **and** smaller at each step 4 to 8 to 16 |
| p2 | does the error reach the pair? | pair at s = 2 and 10 kau, 60 deg, L = 8 s, body radius s/8, with 4 cells (N = 256) and 8 cells (N = 512); both nu, both readings | velocity boost changes by less than 0.003 in all eight cases |
| c2 | is the solver right where the far-field form is not? | one body, L = 200 kau, N = 256, against an independent solution: multipoles l = 0 to 24 of the phantom source of a point mass, by direct quadrature in (r, cos theta), no mesh and no FFT; both nu, both readings | radial g within 1 % at every node with 15 <= r <= 50 kau |

If e2 or p2 fails, the pair table is not quoted. If all pass, it is quoted with the first round's failures named beside it.
