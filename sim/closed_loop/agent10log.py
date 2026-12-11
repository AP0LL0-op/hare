"""M2 round 3: stop background change-belief from propping up uncertainty.
  unc='excess': uncertainty update uses only the part of D above the learned background hazard H:
                De = max(0, (D - H)/(1 - H))   (local: D and H are both at hand)
  unc='sq'    : uses D^2 (small, diffuse beliefs count much less than strong ones)
Base = round-1 winner (variance noise learner, hazard counts committed D), floor a fixed."""
import math, numpy as np
from sim1 import R, U, ETA, tpdf

def run_hare_log(x, a, k, unc="plain", bg_rate=.05, meta=False, mc=.5, eta_min=.003, eta_max=.1, adapt=False, eta_a=.02, a_lo=.005, a_hi=.6, s0=R / 20.):
    n = len(x); P = np.empty(n); LOG = []; B = R / 2.; A, Bn = s0 * s0, 1.0; rs = 0.; cq = [0., 0.]; prev = None; tau = .5; bD = .02; mz = 0.; la = math.log(max(a, a_lo)); dprev = None
    for t in range(n):
        S = A / Bn; s2 = S * (Bn + 1) / Bn; nu = max(Bn, 1e-3); s2w = S * (2 - .3) / 2; sh = math.sqrt(s2w)
        P[t] = B; d = x[t] - B
        af = math.exp(la) if adapt else a
        if prev is not None:
            r_p, ord_p, x_p, sh_p = prev
            g = (abs(x[t] - ord_p) - abs(x[t] - x_p)) / sh_p
            cq[0] *= (1 - ETA); cq[1] *= (1 - ETA); cq[0] += r_p * max(g, 0.); cq[1] += r_p * abs(g)
        q = (cq[0] + 1) / (cq[1] + 2); H = (rs + 1) / (t + 2)
        r = H * U / (H * U + (1 - H) * tpdf(d, s2 * k * k, nu)); D = q * r
        if adapt and dprev is not None:       # whiteness check (round 2): same-sign errors raise the floor, alternating lower it
            c = max(-3., min(3., d * dprev / S)); la = min(max(la + eta_a * (1 - r) * c, math.log(a_lo)), math.log(a_hi))
        dprev = d
        prev = (r, B + max(tau, af) * d, x[t], sh)
        rate = D + (1 - D) * max(tau, af); LOG.append((rate, D, math.sqrt(S), tau, af, H))
        B = min(max(B + (D + (1 - D) * max(tau, af)) * d, 0.), R)
        if unc == "bg":                       # background = running average of D on ordinary (non-change-like) trials
            Du = max(0., (D - bD) / (1 - bD))
            if D < .5: bD += bg_rate * (D - bD)
        else:
            Du = D if unc == "plain" else (max(0., (D - H) / (1 - H)) if unc == "excess" else D * D)
        Uv = Du * s2w + (1 - Du) * tau * s2w + Du * (1 - Du) * (d * (1 - tau)) ** 2
        tau = Uv / (Uv + s2w)
        if meta:                              # metaplastic noise learner (M1g): forget faster when the scale estimate is stale
            mz += .05 * (1 - r) * ((d * d / s2 - 1) - mz); eta = eta_min + (eta_max - eta_min) * min(1., abs(mz) / mc)
        else: eta = ETA
        A *= (1 - eta); Bn *= (1 - eta); A += (1 - r) * d * d; Bn += (1 - r); rs += D
    return P, np.array(LOG)
