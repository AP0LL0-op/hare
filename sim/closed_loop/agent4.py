"""M1d: agent-mode HARE (core + tau) with self-tuning commit share (V0/V1/V2) and the new test worlds."""
import math, numpy as np
from sim1 import R, U, ETA, tpdf

def run_hare_v(x, a, k, variant="V0", s0=R / 20., T=.05):
    n = len(x); P = np.empty(n); B = R / 2.; A, Bn = s0 * s0, 1.0; rs = 0.; prev = None; tau = .5
    etas = (ETA,) if variant == "V0" else (ETA, .1)
    cq = [[0., 0.] for _ in etas]; loss = [0. for _ in etas]
    for t in range(n):
        S = A / Bn; sh = math.sqrt(S * (2 - .3) / 2); s2w = sh * sh
        P[t] = B; d = x[t] - B
        qs = [(c[0] + 1) / (c[1] + 2) for c in cq]
        if prev is not None:
            r_p, ord_p, x_p, sh_p, qs_p = prev
            g = (abs(x[t] - ord_p) - abs(x[t] - x_p)) / sh_p
            target = 1. if g > 0 else 0.
            for j, e in enumerate(etas):
                c = cq[j]; c[0] *= (1 - e); c[1] *= (1 - e); c[0] += r_p * max(g, 0.); c[1] += r_p * abs(g)
                loss[j] = (1 - .05) * loss[j] + .05 * r_p * (qs_p[j] - target) ** 2
            qs = [(c[0] + 1) / (c[1] + 2) for c in cq]
        if variant == "V0": q = qs[0]
        elif variant == "V1": q = (qs[0] + qs[1]) / 2
        else:
            w = [math.exp(-l / T) for l in loss]; q = sum(wi * qi for wi, qi in zip(w, qs)) / sum(w)
        H = (rs + 1) / (t + 2)
        s2 = S * (Bn + 1) / Bn; nu = max(Bn, 1e-3)
        r = H * U / (H * U + (1 - H) * tpdf(d, s2 * k * k, nu)); D = q * r
        prev = (r, B + max(tau, a) * d, x[t], sh, list(qs))
        B = min(max(B + (D + (1 - D) * max(tau, a)) * d, 0.), R)
        Uv = D * s2w + (1 - D) * tau * s2w + D * (1 - D) * (d * (1 - tau)) ** 2
        tau = Uv / (Uv + s2w)
        A *= (1 - ETA); Bn *= (1 - ETA); A += (1 - r) * d * d; Bn += (1 - r); rs += r
    return P

def world_new(kind, n, rng):
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); sig = np.full(n, 15.)
    m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        if kind == "N1":   # drift only
            sig[t] = 10.
            if t > 0: m = float(np.clip(m + rng.normal(0, 3.), 0, R))
            mu[t] = m; x[t] = float(np.clip(rng.normal(m, 10.), 0, R)); continue
        if kind == "N2": h = .02 if (t // 200) % 2 == 0 else .2
        elif kind == "N3": h = .05; sig[t] = 10.
        elif kind == "N4": clean = (t // 60) % 2 == 0; h = .1 if clean else .02
        else: h = .08
        if t > 0 and rng.random() < h: m = rng.uniform(0, R); cp[t] = True
        mu[t] = m
        if kind == "N3": x[t] = float(np.clip(m + 10. * rng.standard_t(3), 0, R))
        elif kind == "N4" and not clean and rng.random() < .25: x[t] = rng.uniform(0, R)
        else: x[t] = float(np.clip(rng.normal(m, sig[t]), 0, R))
    return x, mu, cp, sig
