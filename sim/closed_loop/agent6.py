"""M1f candidates (plan: claude/m1f-plan.md). HARE agent mode (core + tau), commit share V0."""
import math, numpy as np
from sim1 import R, U, ETA, tpdf

def run_hare_x(x, a, k, x1=False, x2=False, x3=False, x4=False, s0=R / 20.):
    n = len(x); P = np.empty(n); B = R / 2.; A, Bn = s0 * s0, 1.0; cq = [0., 0.]; prev = None; tau = .5
    eta_n = .005 if x3 else ETA
    rs, rn = (2., 20.) if x2 else (1., 2.)          # hazard = (rs)/(rn): prior .1 with strength 20 (X2) or (Σr+1)/(t+2)
    for t in range(n):
        S = A / Bn
        s2w = S * (1 - tau) if x4 else S * (2 - .3) / 2; sh = math.sqrt(max(s2w, 1e-9))
        P[t] = B; d = x[t] - B
        if prev is not None:
            r_p, ord_p, x_p, sh_p = prev
            g = (abs(x[t] - ord_p) - abs(x[t] - x_p)) / sh_p
            cq[0] *= (1 - ETA); cq[1] *= (1 - ETA); cq[0] += r_p * max(g, 0.); cq[1] += r_p * abs(g)
        q = (cq[0] + 1) / (cq[1] + 2); H = rs / rn
        s2 = S * (Bn + 1) / Bn; nu = max(Bn, 1e-3)
        r = H * U / (H * U + (1 - H) * tpdf(d, s2 * k * k, nu)); D = q * r
        prev = (r, B + max(tau, a) * d, x[t], sh)
        B = min(max(B + (D + (1 - D) * max(tau, a)) * d, 0.), R)
        Uv = D * s2w + (1 - D) * tau * s2w + D * (1 - D) * (d * (1 - tau)) ** 2
        tau = Uv / (Uv + s2w)
        w = (1 - D) if x1 else (1 - r)
        A *= (1 - eta_n); Bn *= (1 - eta_n); A += w * d * d; Bn += w
        rs += r; rn += 1
    return P
