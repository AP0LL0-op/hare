"""M2 round 2: adaptive learning-rate floor from error autocorrelation (local; one stored previous error).
Base = round-1 winner (variance noise learner, hazard counts committed changes D)."""
import math, numpy as np
from sim1 import R, U, ETA, tpdf

def run_hare_af(x, a, k, adapt=True, eta_a=.05, a_lo=.005, a_hi=.6, s0=R / 20.):
    n = len(x); P = np.empty(n); B = R / 2.; A, Bn = s0 * s0, 1.0; rs = 0.; cq = [0., 0.]; prev = None; tau = .5
    la = math.log(max(a, a_lo)); dprev = None
    for t in range(n):
        S = A / Bn; s2 = S * (Bn + 1) / Bn; nu = max(Bn, 1e-3); s2w = S * (2 - .3) / 2; sh = math.sqrt(s2w)
        af = math.exp(la) if adapt else a
        P[t] = B; d = x[t] - B
        if prev is not None:
            r_p, ord_p, x_p, sh_p = prev
            g = (abs(x[t] - ord_p) - abs(x[t] - x_p)) / sh_p
            cq[0] *= (1 - ETA); cq[1] *= (1 - ETA); cq[0] += r_p * max(g, 0.); cq[1] += r_p * abs(g)
        q = (cq[0] + 1) / (cq[1] + 2); H = (rs + 1) / (t + 2)
        r = H * U / (H * U + (1 - H) * tpdf(d, s2 * k * k, nu)); D = q * r
        if adapt and dprev is not None:            # whiteness check on calm trials: same-sign errors -> raise floor
            c = max(-3., min(3., d * dprev / S)); la += eta_a * (1 - r) * c
            la = min(max(la, math.log(a_lo)), math.log(a_hi))
        dprev = d
        prev = (r, B + max(tau, af) * d, x[t], sh)
        B = min(max(B + (D + (1 - D) * max(tau, af)) * d, 0.), R)
        Uv = D * s2w + (1 - D) * tau * s2w + D * (1 - D) * (d * (1 - tau)) ** 2
        tau = Uv / (Uv + s2w)
        A *= (1 - ETA); Bn *= (1 - ETA); A += (1 - r) * d * d; Bn += (1 - r); rs += D
    return P
