"""M1g: metaplastic noise learner (plan: claude/m1g-plan.md). HARE agent mode, commit share V0."""
import math, numpy as np
from sim1 import R, U, ETA, tpdf

def run_hare_m(x, a, k, meta=True, c=.5, eta_min=.003, eta_max=.1, m_rate=.05, s0=R / 20.):
    n = len(x); P = np.empty(n); B = R / 2.; A, Bn = s0 * s0, 1.0; rs = 0.; cq = [0., 0.]; prev = None; tau = .5; mz = 0.
    for t in range(n):
        S = A / Bn; s2w = S * (2 - .3) / 2; sh = math.sqrt(s2w)
        P[t] = B; d = x[t] - B
        if prev is not None:
            r_p, ord_p, x_p, sh_p = prev
            g = (abs(x[t] - ord_p) - abs(x[t] - x_p)) / sh_p
            cq[0] *= (1 - ETA); cq[1] *= (1 - ETA); cq[0] += r_p * max(g, 0.); cq[1] += r_p * abs(g)
        q = (cq[0] + 1) / (cq[1] + 2); H = (rs + 1) / (t + 2)
        s2 = S * (Bn + 1) / Bn; nu = max(Bn, 1e-3)
        r = H * U / (H * U + (1 - H) * tpdf(d, s2 * k * k, nu)); D = q * r
        prev = (r, B + max(tau, a) * d, x[t], sh)
        B = min(max(B + (D + (1 - D) * max(tau, a)) * d, 0.), R)
        Uv = D * s2w + (1 - D) * tau * s2w + D * (1 - D) * (d * (1 - tau)) ** 2
        tau = Uv / (Uv + s2w)
        w = 1 - r
        if meta:
            z = d * d / s2
            mz += m_rate * w * ((z - 1) - mz)
            eta = eta_min + (eta_max - eta_min) * min(1., abs(mz) / c)
        else:
            eta = ETA
        A *= (1 - eta); Bn *= (1 - eta); A += w * d * d; Bn += w; rs += r
    return P
