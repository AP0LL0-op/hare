"""Research diagnostics (no fixes): where does BOCPD's edge over HARE come from? Dev worlds only."""
import sys, math, json, numpy as np
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
from sim1 import R, score
from dev_bench import DEV, calm, bocpd_dev
import agent10
from agent10 import run_hare_u, tpdf
NAMES = ["cp10/.05","cp10/.15","cp25/.05","cp25/.15","nswitch","mixed","regime","N1drift","N2","N3t","N4","N5","s5/.05","s5/.15","s40/.05","s40/.15","sw5-40","s20/.03","s60/.1","sw8-30","reg30","s12/.2","sw6-35","ramp8-40","s25/.05","reg20","s50/.15"]
H, B0 = bocpd_dev()["knobs"]

def bocpd_x(x, s=None, N=250, noise="nig", h=H, b0=B0):
    """BOCPD variants. noise: 'nig' learns per-run (standard); 'oracle' uses true s[t]; 'global' uses one forgetting estimate."""
    n = len(x); P = np.empty(n); w = np.array([1.]); mu = np.array([R / 2.]); kap = np.array([.01]); al = np.array([1.]); be = np.array([b0])
    gA, gB = b0, 1.
    for t in range(n):
        P[t] = float(np.dot(w, mu))
        if noise == "nig":
            sc2 = be * (kap + 1) / (al * kap); nu = 2 * al
            lp = (np.array([math.lgamma(v) for v in (nu + 1) / 2]) - np.array([math.lgamma(v) for v in nu / 2]) - .5 * np.log(nu * math.pi * sc2) - (nu + 1) / 2 * np.log1p((x[t] - mu) ** 2 / (nu * sc2)))
        else:
            v = s[t] ** 2 if noise == "oracle" else gA / gB
            pv = v * (1 + 1 / kap) if True else v
            pv = np.where(kap < .5, (R ** 2) / 12., pv)          # fresh run: prior predictive ~ uniform-ish
            lp = -.5 * np.log(2 * math.pi * pv) - .5 * (x[t] - mu) ** 2 / pv
        pr = np.exp(lp - lp.max()); grow = w * pr * (1 - h); cpm = float(np.sum(w * pr * h))
        if noise == "global":
            pc = cpm / (cpm + grow.sum()); e = x[t] - P[t]; gA = .985 * gA + (1 - pc) * e * e; gB = .985 * gB + (1 - pc)
        w = np.concatenate([[cpm], grow]); w /= w.sum()
        mu_n = (kap * mu + x[t]) / (kap + 1); be_n = be + kap * (x[t] - mu) ** 2 / (2 * (kap + 1))
        mu = np.concatenate([[R / 2.], mu_n]); kap = np.concatenate([[.01], kap + 1]); al = np.concatenate([[1.], al + .5]); be = np.concatenate([[b0], be_n])
        if len(w) > N:                                            # MP-N pruning: drop the lowest-weight run lengths
            keep = np.sort(np.argsort(w)[-N:]); w = w[keep] / w[keep].sum(); mu, kap, al, be = mu[keep], kap[keep], al[keep], be[keep]
    return P

def seg_oracle(x, cp):                                            # knows change times, not means: running mean since last change
    P = np.empty(len(x)); m = R / 2.; c = 0
    for t in range(len(x)):
        if cp[t]: m, c = R / 2., 0
        P[t] = m; c += 1; m += (x[t] - m) / c
    return P

def bench2(f):
    per = []; cal = []
    for S in DEV:
        Ps = [f(s) for s in S]
        per.append(float(np.mean([score(p, s[1], s[2])[0] for p, s in zip(Ps, S)])))
        cal.append(float(np.nanmean([calm(p, s[1], s[2]) for p, s in zip(Ps, S)])))
    return per, cal

HU = lambda s: run_hare_u(s[0], .1, 1., unc="bg", meta=True, mc=1., eta_max=.1, adapt=True, eta_a=.02)
L = {"HARE 1-node best": HU, "BOCPD full": lambda s: bocpd_x(s[0])}
for N in (1, 2, 3, 5, 10, 20): L[f"BOCPD MP-{N}"] = lambda s, N=N: bocpd_x(s[0], N=N)
L["BOCPD oracle noise"] = lambda s: bocpd_x(s[0], s[3], noise="oracle")
L["BOCPD global noise"] = lambda s: bocpd_x(s[0], noise="global")
L["segment oracle"] = lambda s: seg_oracle(s[0], s[2])
out = {}
if __name__ == "__main__":
  for nm, f in L.items():
    per, cal = bench2(f); out[nm] = dict(per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)))
    print(f"{nm:20s} mean {out[nm]['mean']:.3f} calm {out[nm]['calm']:.3f}", flush=True)
if __name__ == "__main__": json.dump(out, open("diag3.json", "w"))
