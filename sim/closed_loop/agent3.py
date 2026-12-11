"""M1c (Dec 10 2026): agent-mode HARE with an uncertainty state tau, a tunable commit-share forgetting rate,
a regime-switching world, and a Bayesian opponent that also LEARNS the noise (BOCPD, Adams & MacKay 2007,
Normal-inverse-gamma model: unknown mean and variance per run; hazard fixed at a blind guess)."""
import math, numpy as np
from sim1 import R, U, ETA, tpdf

def run_hare_tau(x, a, k, q_eta=ETA, q_fixed=None, s0=R / 20.):
    n = len(x); P = np.empty(n); B = R / 2.; A, Bn = s0 * s0, 1.0; rs = 0.; cq = [0., 0.]; prev = None; tau = .5
    for t in range(n):
        S = A / Bn; sh = math.sqrt(S * (2 - .3) / 2); s2w = sh * sh
        P[t] = B; d = x[t] - B
        if prev is not None:
            r_p, ord_p, x_p, sh_p = prev
            g = (abs(x[t] - ord_p) - abs(x[t] - x_p)) / sh_p
            cq[0] *= (1 - q_eta); cq[1] *= (1 - q_eta); cq[0] += r_p * max(g, 0.); cq[1] += r_p * abs(g)
        q = q_fixed if q_fixed is not None else (cq[0] + 1) / (cq[1] + 2)
        H = (rs + 1) / (t + 2)
        s2 = S * (Bn + 1) / Bn; nu = max(Bn, 1e-3)
        r = H * U / (H * U + (1 - H) * tpdf(d, s2 * k * k, nu)); D = q * r
        prev = (r, B + max(tau, a) * d, x[t], sh)
        B = min(max(B + (D + (1 - D) * max(tau, a)) * d, 0.), R)
        Uv = D * s2w + (1 - D) * tau * s2w + D * (1 - D) * (d * (1 - tau)) ** 2
        tau = Uv / (Uv + s2w)
        A *= (1 - ETA); Bn *= (1 - ETA); A += (1 - r) * d * d; Bn += (1 - r); rs += r
    return P

def run_bocpd(x, h=.1, maxrun=250, mu0=R / 2., k0=.01, a0=1., b0=(R / 20.) ** 2):
    """Bayesian online change-point detection with unknown mean and variance (learns the noise). Prediction =
    posterior-mean of the next outcome, averaged over run lengths. Hazard is a fixed blind guess."""
    n = len(x); P = np.empty(n)
    w = np.array([1.]); mu = np.array([mu0]); kap = np.array([k0]); al = np.array([a0]); be = np.array([b0])
    for t in range(n):
        P[t] = float(np.dot(w, mu))
        # predictive Student-t for each run length
        sc2 = be * (kap + 1) / (al * kap); nu = 2 * al
        lp = (np.array([math.lgamma(v) for v in (nu + 1) / 2]) - np.array([math.lgamma(v) for v in nu / 2])
              - .5 * np.log(nu * math.pi * sc2) - (nu + 1) / 2 * np.log1p((x[t] - mu) ** 2 / (nu * sc2)))
        pr = np.exp(lp - lp.max())
        grow = w * pr * (1 - h); cp = float(np.sum(w * pr * h))
        w = np.concatenate([[cp], grow]); w /= w.sum()
        # update sufficient statistics (new run starts from the prior)
        mu_n = (kap * mu + x[t]) / (kap + 1); be_n = be + kap * (x[t] - mu) ** 2 / (2 * (kap + 1))
        mu = np.concatenate([[mu0], mu_n]); kap = np.concatenate([[k0], kap + 1])
        al = np.concatenate([[a0], al + .5]); be = np.concatenate([[b0], be_n])
        if len(w) > maxrun:
            w = w[:maxrun]; w /= w.sum(); mu, kap, al, be = mu[:maxrun], kap[:maxrun], al[:maxrun], be[:maxrun]
    return P

def world_regime(n, rng, sigma=15.):
    """Alternating 100-trial regimes: 'clean' (h .1, no outliers) and 'outlier' (h .02, 15% outliers)."""
    mu = np.empty(n); x = np.empty(n); cp = np.zeros(n, bool); sig = np.full(n, sigma)
    m = rng.uniform(0, R); cp[0] = True
    for t in range(n):
        clean = (t // 100) % 2 == 0; h = .1 if clean else .02
        if t > 0 and rng.random() < h: m = rng.uniform(0, R); cp[t] = True
        mu[t] = m
        x[t] = rng.uniform(0, R) if (not clean and rng.random() < .15) else float(np.clip(rng.normal(m, sigma), 0, R))
    return x, mu, cp, sig
