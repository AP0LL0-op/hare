"""M1 sim (Dec 10 2026): closed-loop equation HARE vs baselines in change-point tracking worlds.

HARE here makes its OWN predictions and learns from its OWN errors (closed loop), with the two M0 fixes:
  - no non-causal first-trial fill: the noise learner starts from a weak prior S0 = (R/20)^2 with 1 pseudo-count
    (same blind guess the noise-blind comparison models used in R126);
  - one change belief r (Student-t, scaled by k^2) used everywhere (noise weighting, hazard, commit share, D).
No response stage (hold, scatter, lapse): this measures the learner itself, not human motor output.
"""
import math, numpy as np

R = 300.0
ETA = 0.015                     # forgetting rate of the noise learner and commit counts (group35 eta_min)
U = 1.0 / R                     # uniform density over the range (information parity: the range is visible)

# ---------------- worlds ----------------
def world(kind, n, rng, sigma=15., h=.1):
    """Returns outcomes x, true means mu, change flags cp, and the per-trial true sigma."""
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); sig = np.full(n, sigma, float)
    m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        if kind == "noise_switch":
            sig[t] = 10. if (t // 150) % 2 == 0 else 25.
        if t > 0 and rng.random() < h:
            m = rng.uniform(0, R); cp[t] = True
        if kind == "mixed" and t > 0:
            m = float(np.clip(m + rng.normal(0, 2.), 0, R))
        mu[t] = m
        if kind == "mixed" and rng.random() < .05:
            x[t] = rng.uniform(0, R)          # outlier: does not move the mean
        else:
            x[t] = float(np.clip(rng.normal(m, sig[t]), 0, R))
    return x, mu, cp, sig

# ---------------- agents ----------------
def tpdf(d, s2, nu):
    return math.exp(math.lgamma((nu + 1) / 2) - math.lgamma(nu / 2)) / math.sqrt(nu * math.pi * s2) * (1 + d * d / (nu * s2)) ** (-(nu + 1) / 2)

def run_hare(x, a, k, rng, s0=R / 20., su=None):
    n = len(x); P = np.empty(n); B = R / 2.
    A, Bn = s0 * s0, 1.0          # noise learner: forgetting sums of w*d^2 and w (prior: 1 pseudo-count)
    rs = 0.; cq = [0., 0.]; prev = None; m = 0.
    for t in range(n):
        P[t] = B; d = x[t] - B
        if prev is not None:      # commit check for the previous trial, now that this outcome is known
            r_p, ord_p, x_p, sh_p = prev
            g = (abs(x[t] - ord_p) - abs(x[t] - x_p)) / sh_p
            cq[0] *= (1 - ETA); cq[1] *= (1 - ETA); cq[0] += r_p * max(g, 0.); cq[1] += r_p * abs(g)
        q = (cq[0] + 1) / (cq[1] + 2)
        H = (rs + 1) / (t + 2)
        S = A / Bn; s2 = S * (Bn + 1) / Bn; nu = max(Bn, 1e-3); sh = math.sqrt(S * (2 - a) / 2)
        gl = tpdf(d, s2 * k * k, nu)
        r = H * U / (H * U + (1 - H) * gl)
        D = q * r
        prev = (r, B + a * d, x[t], sh)
        if su is None: at = a + (1 - a) * D
        else:                     # D123 settling counter: learning rate decays with trials since the last likely change
            sset = su / (m + su); at = a + (1 - a) * (1 - (1 - sset) * (1 - D)); m = 1 + (1 - D) * m
        if rng.random() < D: B = x[t]
        else: B = B + min(at, .999) * d
        B = min(max(B, 0.), R)
        A *= (1 - ETA); Bn *= (1 - ETA); A += (1 - r) * d * d; Bn += (1 - r)
        rs += r
    return P

def run_delta(x, alpha):
    P = np.empty(len(x)); B = R / 2.
    for t in range(len(x)):
        P[t] = B; B += alpha * (x[t] - B)
    return P

def run_rbo(x, sig, h):
    """Reduced Bayesian observer (Nassar et al. 2010/2012). sig: per-trial noise SD it is TOLD (array)."""
    P = np.empty(len(x)); B = R / 2.; tau = .5
    for t in range(len(x)):
        P[t] = B; s2 = sig[t] ** 2; d = x[t] - B; v = tau * s2 / (1 - tau)   # uncertainty about the mean
        dens = math.exp(-.5 * d * d / (s2 + v)) / math.sqrt(2 * math.pi * (s2 + v))
        om = h * U / (h * U + (1 - h) * dens)
        al = om + (1 - om) * tau
        B = min(max(B + al * d, 0.), R)
        Uv = om * s2 + (1 - om) * tau * s2 + om * (1 - om) * (d * (1 - tau)) ** 2
        tau = Uv / (Uv + s2)
    return P

# ---------------- scoring ----------------
def score(P, mu, cp):
    e = np.abs(P - mu)                        # error against the TRUE hidden mean (task performance)
    since = np.zeros(len(mu), int); c = 0
    for t in range(len(mu)):
        c = 0 if cp[t] else c + 1; since[t] = c
    early = (since >= 1) & (since <= 5); late = since > 20
    return float(e[1:].mean()), float(e[early].mean()) if early.any() else np.nan, float(e[late].mean()) if late.any() else np.nan
