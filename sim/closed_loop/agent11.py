"""M2 round 6: two-node HARE (old estimate + one candidate), in the spirit of Wilson, Nassar & Gold (2013).
Each node: mean and effective count (learning rate 1/(n+1), floored by a). Candidate starts at a surprising outcome.
Weights updated each trial by predictive likelihood vs a fresh change (hazard H x uniform). Candidate is promoted when it
wins, dropped when it fades. HARE parts kept: learned noise (with metaplastic forgetting), learned hazard (committed
changes), commit share q scaling the prior on 'fresh change'. All state is a handful of local scalars."""
import math, numpy as np
from sim1 import R, U, ETA

def npdf(x, m, v): return math.exp(-.5 * (x - m) ** 2 / v) / math.sqrt(2 * math.pi * v)

def run_hare2(x, a, k, use_q=True, meta=True, mc=1., eta_min=.003, eta_max=.1, s0=R / 20.):
    n = len(x); P = np.empty(n)
    m0, n0 = R / 2., 1.; m1, n1, w1 = 0., 1., 0.          # old node; candidate node (w1 = candidate weight)
    A, Bn = s0 * s0, 1.0; mz = 0.; rs = 0.; cq = [0., 0.]; prev = None; nmax = 1. / max(a, 1e-3)
    for t in range(n):
        S = A / Bn; s2 = S * (2 - .3) / 2                  # world-noise variance estimate
        P[t] = (1 - w1) * m0 + w1 * m1 if w1 > 0 else m0
        d = x[t] - P[t]
        if prev is not None:                               # commit check, as in HARE
            r_p, ord_p, x_p, sh_p = prev
            g = (abs(x[t] - ord_p) - abs(x[t] - x_p)) / sh_p
            cq[0] *= (1 - ETA); cq[1] *= (1 - ETA); cq[0] += r_p * max(g, 0.); cq[1] += r_p * abs(g)
        q = (cq[0] + 1) / (cq[1] + 2) if use_q else 1.
        H = (rs + 1) / (t + 2)
        L0 = npdf(x[t], m0, k * k * s2 * (1 + 1 / n0)); L1 = npdf(x[t], m1, k * k * s2 * (1 + 1 / n1)) if w1 > 0 else 0.
        p_old = (1 - w1) * (1 - H) * L0; p_cand = w1 * (1 - H) * L1; p_new = q * H * U
        Z = p_old + p_cand + p_new + 1e-300; p_old, p_cand, p_new = p_old / Z, p_cand / Z, p_new / Z
        r = p_new                                          # belief that a change happened on this trial
        prev = (r, m0 + (x[t] - m0) / (n0 + 1), x[t], math.sqrt(s2))
        # update nodes
        m0 += (x[t] - m0) / (n0 + 1); n0 = min(n0 + 1, nmax)
        if p_new > p_cand:                                 # a fresh change is the better new hypothesis: candidate restarts here
            m1, n1 = x[t], 1.
        elif w1 > 0:
            m1 += (x[t] - m1) / (n1 + 1); n1 = min(n1 + 1, nmax)
        w1 = p_cand + p_new
        if w1 > .5:                                        # promote candidate
            m0, n0, w1 = m1, n1, 1 - w1
            m1, n1 = m0, n0                                # (old node now carries little weight; restart candidate at same place)
            w1 = 0.
        elif w1 < .01: w1 = 0.
        # noise learner: calm-trial errors from the old node
        wn = p_old
        if meta:
            mz += .05 * wn * (((x[t] - m0) ** 2 / (s2 + 1e-9) - 1) - mz); eta = eta_min + (eta_max - eta_min) * min(1., abs(mz) / mc)
        else: eta = ETA
        e0 = x[t] - P[t]
        A *= (1 - eta); Bn *= (1 - eta); A += wn * e0 * e0; Bn += wn
        rs += r
    return P
