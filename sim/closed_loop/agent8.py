"""M2 round 1: break the false-alarm loop.
  noise='quant': learn the error scale by local quantile tracking of |d| (running median, multiplicative steps),
                 which needs no change-exclusion, so a too-small estimate cannot feed itself.
  hazard='D'   : hazard counter accumulates committed changes D instead of raw change belief r.
Everything else as agent-mode HARE V0 (core + tau, commit share)."""
import math, numpy as np
from sim1 import R, U, ETA, tpdf
MED = 0.6745                                    # median |N(0,1)|

def npdf_(d, s2): return math.exp(-.5 * d * d / s2) / math.sqrt(2 * math.pi * s2)

def run_hare_r(x, a, k, noise="var", hazard="r", qeta=.05, s0=R / 20.):
    n = len(x); P = np.empty(n); B = R / 2.; A, Bn = s0 * s0, 1.0; rs = 0.; cq = [0., 0.]; prev = None; tau = .5
    lm = math.log(s0 * MED)                     # log running median of |d|
    for t in range(n):
        if noise == "var":
            S = A / Bn; s2 = S * (Bn + 1) / Bn; nu = max(Bn, 1e-3); s2w = S * (2 - .3) / 2
        else:
            se = math.exp(lm) / MED; s2 = se * se; s2w = s2 * (1 - tau)
        sh = math.sqrt(max(s2w, 1e-9))
        P[t] = B; d = x[t] - B
        if prev is not None:
            r_p, ord_p, x_p, sh_p = prev
            g = (abs(x[t] - ord_p) - abs(x[t] - x_p)) / sh_p
            cq[0] *= (1 - ETA); cq[1] *= (1 - ETA); cq[0] += r_p * max(g, 0.); cq[1] += r_p * abs(g)
        q = (cq[0] + 1) / (cq[1] + 2); H = (rs + 1) / (t + 2)
        lik = tpdf(d, s2 * k * k, nu) if noise == "var" else npdf_(d, s2 * k * k)
        r = H * U / (H * U + (1 - H) * lik); D = q * r
        prev = (r, B + max(tau, a) * d, x[t], sh)
        B = min(max(B + (D + (1 - D) * max(tau, a)) * d, 0.), R)
        Uv = D * s2w + (1 - D) * tau * s2w + D * (1 - D) * (d * (1 - tau)) ** 2
        tau = Uv / (Uv + s2w)
        if noise == "var":
            A *= (1 - ETA); Bn *= (1 - ETA); A += (1 - r) * d * d; Bn += (1 - r)
        else:
            lm += qeta * ((1. if abs(d) > math.exp(lm) else 0.) - .5) * 2
        rs += (D if hazard == "D" else r)
    return P
