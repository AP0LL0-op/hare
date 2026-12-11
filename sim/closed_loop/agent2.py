"""M1b: HARE agent mode with candidate fixes (Dec 10 2026).
Agent mode = expected update (no dice roll) + D123 settling counter (c = .5).
Fixes screened:
  q0      commit-share prior: pseudo-counts so q starts at q0 instead of .5 (strength 2)
  q_eta   faster forgetting of the commit counts (learns/relearns faster)
  confirm one-trial confirmation of a surprise: a surprising outcome is held as a candidate; the next outcome
          decides (via a local likelihood comparison) whether to commit to it or treat it as an outlier
All of these use only local state: counters, one stored candidate value, the learned noise scale.
"""
import math, numpy as np
from sim1 import R, U, ETA, tpdf

def npdf(x, m, s): return math.exp(-.5 * ((x - m) / s) ** 2) / (s * math.sqrt(2 * math.pi))

def run_agent(x, a, k, q0=.5, q_eta=ETA, confirm=False, su=.5, s0=R / 20.):
    n = len(x); P = np.empty(n); B = R / 2.
    A, Bn = s0 * s0, 1.0
    rs = 0.
    # pseudo-counts: q = (c0 + 1)/(c1 + 2) starts at q0 (q0 = .5 → no extra counts, as in HARE v2)
    c1 = 2.0; c0 = q0 * (c1 + 2) - 1; cq = [c0, c1] if q0 != .5 else [0., 0.]
    prev = None; m = 0.; cand = None
    for t in range(n):
        S = A / Bn; sh = math.sqrt(S * (2 - a) / 2)
        P[t] = B; d = x[t] - B                    # prediction is recorded BEFORE this outcome is used
        if cand is not None:                      # then resolve last trial's candidate with this outcome
            xc, rc = cand; cand = None
            Lc = npdf(x[t], xc, math.sqrt(2) * sh + 1e-9); Lb = npdf(x[t], B, sh + 1e-9)
            post = rc * Lc / (rc * Lc + (1 - rc) * Lb + 1e-300)
            B = B + post * ((xc + x[t]) / 2 - B)  # commit toward the confirmed new level
        if prev is not None:
            r_p, ord_p, x_p, sh_p = prev
            g = (abs(x[t] - ord_p) - abs(x[t] - x_p)) / sh_p
            cq[0] *= (1 - q_eta); cq[1] *= (1 - q_eta); cq[0] += r_p * max(g, 0.); cq[1] += r_p * abs(g)
        q = (cq[0] + 1) / (cq[1] + 2)
        H = (rs + 1) / (t + 2)
        s2 = S * (Bn + 1) / Bn; nu = max(Bn, 1e-3)
        r = H * U / (H * U + (1 - H) * tpdf(d, s2 * k * k, nu))
        D = q * r
        prev = (r, B + a * d, x[t], sh)
        sset = su / (m + su); at = min(a + (1 - a) * (1 - (1 - sset) * (1 - D)), .999); m = 1 + (1 - D) * m
        if confirm:
            B = B + (1 - D) * at * (x[t] - B)     # ordinary part now (from the possibly updated B); the jump waits for confirmation
            if D > .05: cand = (x[t], D)
        else:
            B = B + (D + (1 - D) * at) * d
        B = min(max(B, 0.), R)
        A *= (1 - ETA); Bn *= (1 - ETA); A += (1 - r) * d * d; Bn += (1 - r)
        rs += r
    return P

def run_agent_tau(x, a, k, s0=R / 20.):
    """HARE learning core + an uncertainty state tau (RBO-style dynamics) driven by HARE's OWN learned noise
    and HARE's change signal D (instead of a told sigma and hazard). Learning rate = D + (1 - D)*max(tau, a)."""
    n = len(x); P = np.empty(n); B = R / 2.; A, Bn = s0 * s0, 1.0; rs = 0.; cq = [0., 0.]; prev = None; tau = .5
    for t in range(n):
        S = A / Bn; sh = math.sqrt(S * (2 - .3) / 2); s2w = sh * sh
        P[t] = B; d = x[t] - B
        if prev is not None:
            r_p, ord_p, x_p, sh_p = prev
            g = (abs(x[t] - ord_p) - abs(x[t] - x_p)) / sh_p
            cq[0] *= (1 - ETA); cq[1] *= (1 - ETA); cq[0] += r_p * max(g, 0.); cq[1] += r_p * abs(g)
        q = (cq[0] + 1) / (cq[1] + 2); H = (rs + 1) / (t + 2)
        s2 = S * (Bn + 1) / Bn; nu = max(Bn, 1e-3)
        r = H * U / (H * U + (1 - H) * tpdf(d, s2 * k * k, nu)); D = q * r
        prev = (r, B + max(tau, a) * d, x[t], sh)
        al = D + (1 - D) * max(tau, a)
        B = min(max(B + al * d, 0.), R)
        Uv = D * s2w + (1 - D) * tau * s2w + D * (1 - D) * (d * (1 - tau)) ** 2
        tau = Uv / (Uv + s2w)
        A *= (1 - ETA); Bn *= (1 - ETA); A += (1 - r) * d * d; Bn += (1 - r); rs += r
    return P
