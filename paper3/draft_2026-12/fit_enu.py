"""Post hoc (not registered) fit E(nu) = a nu + b nu^2, all nu points, weights 1/SE^2.
Rule: FIGURE_NOTES.md, "Post hoc fit E(nu) = a nu + b nu^2 over all nu points" (written before fitting).
Inputs copied (in %) from STAGE8 / out/round7/scores.txt and STAGE9 / out/round8/scores.txt.
Run: nice -n 15 python fit_enu.py > fit_enu.txt
"""
import numpy as np
from scipy.stats import chi2 as chi2d

NU = np.array([-0.05, -0.02, -0.01, 0.01, 0.02, 0.035, 0.05])
# (mean %, SE %); B2 at nu < 0 = B1 (bitwise equal P(k))
DATA = {
    "B1": [(-5.799, 0.148), (-2.122, 0.090), (-1.043, 0.046), (0.936, 0.046), (1.823, 0.093), (3.009, 0.154), (4.012, 0.201)],
    "B2": [(-5.799, 0.148), (-2.122, 0.090), (-1.043, 0.046), (2.635, 0.064), (5.279, 0.131), (9.162, 0.206), (13.011, 0.272)],
}


def fit(nu, e, se):
    X = np.column_stack([nu, nu**2])
    w = 1 / se**2
    cov = np.linalg.inv(X.T @ (X * w[:, None]))
    beta = cov @ (X.T @ (w * e))
    c2 = float(np.sum(((e - X @ beta) / se) ** 2))
    return beta, cov, c2


def selftest():
    nu = np.linspace(-0.05, 0.05, 7)
    beta, _, c2 = fit(nu, 1.5 * nu - 2.0 * nu**2, np.full(7, 1e-3))
    assert np.allclose(beta, [1.5, -2.0]) and c2 < 1e-20


if __name__ == "__main__":
    selftest()
    print("Post hoc (not registered): E = a nu + b nu^2, E as a fraction, WLS weights 1/SE^2, 7 points per variant")
    print("nu:", NU.tolist())
    for v, d in DATA.items():
        e, se = np.array(d).T / 100
        beta, cov, c2 = fit(NU, e, se)
        sa, sb = np.sqrt(np.diag(cov))
        dof = len(NU) - 2
        print(f"{v}: a = {beta[0]:.4f} ± {sa:.4f}, b = {beta[1]:.3f} ± {sb:.3f}, corr(a, b) = {cov[0, 1] / sa / sb:+.2f}, "
              f"chi2/dof = {c2:.2f}/{dof} = {c2 / dof:.2f}, p = {chi2d.sf(c2, dof):.3g}")
        res = (e - (beta[0] * NU + beta[1] * NU**2)) / se
        print(f"   residuals/SE: " + ", ".join(f"{n:+.3f}: {r:+.2f}" for n, r in zip(NU, res)))
