"""N21: Python port of the Nassar, Waltz, Albrecht, Gold & Frank 2021 (Brain) model, 'bin_2CE' (reduced Bayesian learner + update-size-dependent
non-updates + two context-error rates), from their public code (fitFrugFunSchiz_selectBin.m + getTrialVarsFromPEs_cannon.m, Brain2021Code).
Ported line by line, including two quirks of the original: (1) the context-error update width uses the main width wt (their wt_alt line takes
max(.0001, wt)); (2) soft binarization uses N(UP; 0, 1) for the no-update component. justZero = true, useNorm = true, unifMix = .05, as in their
model comparison. Adaptations for our data (documented in the R112 prereg): outcome space and uniform mixture use the task range (300 or 360);
all trials are scored (no skipLike) so BIC is comparable with our models; maximum likelihood without priors (as in their recovery script);
oddball blocks get a unit base drift (their driftRate array is not in our files), scaled by the fitted driftScale.
Parameter vector (their order, transformed space): 0 hazard, 1 LW, 3 log UD, 4 log UPint, 5 UPslope, 7 log driftScale, 8 pScale(bin max),
10 wrongContext (oddball), 11 wrongContext (change-point), 12 log binWidth. Fixed: 2 heliVisVar (unused), 6 log noiseScale = 0, 9 dof (unused)."""
import math, numpy as np
from scipy.optimize import minimize
LB = np.array([1e-9, 1e-9, 1e-9, 0, 0, 0, -3, -3, 0, -3, 0, 0, 0], float)
UB = np.array([1 - 1e-9, 1 - 1e-9, 1e10, 10, 4, 1, 3, 3, 1, 6, 1, 1, 6], float)
EXP = np.array([0, 0, 0, 1, 1, 0, 1, 1, 0, 1, 0, 0, 1], bool)
FIXED = np.array([.1, 1, 0, 0, 0, .01, 0, 0, 0, 4, .1, .1, 0], float)          # their allFixedPoints row for bin_2CE
FIT_ALL = [0, 1, 3, 4, 5, 7, 8, 10, 11, 12]                                     # whichParams for bin_2CE (10 parameters)
FIT_CP = [0, 1, 3, 4, 5, 8, 11, 12]                                             # change-point-only data: drift and oddball context error unused
PRIOR_MEAN = dict(zip(FIT_ALL, [.28032826, .57686742, 1.53506987, 1.64607967, .10600987, 1.47891359, .77835644, .26841249, .12900568, 2.19974892]))
SQ2PI = math.sqrt(2*math.pi)
def npdf(x, m, s): return np.exp(-.5*((x - m)/s)**2)/(s*SQ2PI)
def trialvars(noise, PE, H, newBlock, lw, ud, driftRate, isOdd, space, initRU=.99):
    n = len(PE); RU = np.empty(n); CPP = np.empty(n); LR = np.empty(n); LRa = np.empty(n)
    for i in range(n):
        if newBlock[i]: ru = initRU
        else:
            nVar = noise[i-1]**2; cp = CPP[i-1]; tPE = PE[i-1]; inRU = RU[i-1]; runLength = (1 - inRU)/inRU
            if not isOdd[i]: num = cp*nVar + (1 - cp)*inRU*nVar + cp*(1 - cp)*(tPE*(1 - inRU))**2
            else: num = cp*nVar/runLength + (1 - cp)*nVar/(runLength + 1) + cp*(1 - cp)*(tPE*inRU)**2
            if driftRate[i] > 0: num += driftRate[i]**2
            num /= ud; ru = num/(num + nVar)
        RU[i] = ru; totUnc = noise[i]**2/(1 - ru)
        pSame = (1 - H)*(math.exp(-.5*PE[i]**2/totUnc)/math.sqrt(2*math.pi*totUnc))**lw; pNew = H*(1/space)**lw
        c = pNew/(pSame + pNew) if (pSame + pNew) > 0 else 1.; CPP[i] = c
        if not isOdd[i]: LR[i] = ru + c - ru*c; LRa[i] = ru - ru*c
        else: LR[i] = ru - ru*c; LRa[i] = ru + c - ru*c
    return LR*PE, LRa*PE
def full_params(x, fit):
    t = FIXED.copy(); t[fit] = x
    if 11 not in fit: t[11] = t[10]
    t = np.minimum(np.maximum(t, LB), UB); t = t.copy(); t[EXP] = np.exp(t[EXP]); return t
def loglik(x, fit, D, space, unif=.05, ret_parts=False):
    """D: dict with PE, UP, nn, newBlock, isOdd, driftBase. Returns per-trial log-likelihood (all trials scored)."""
    t = full_params(x, fit); NN = np.maximum(D["nn"]*t[6], 1e-4)
    UPm, UPa = trialvars(NN, D["PE"], t[0], D["newBlock"], t[1], t[3], D["driftBase"]*t[7], D["isOdd"], space)
    wt = np.maximum(t[4] + np.abs(UPm)*t[5], 1e-4)
    like = npdf(D["UP"] - UPm, 0, wt); alt = npdf(D["UP"] - UPa, 0, wt)          # original quirk: alt width = wt
    ce = np.where(D["isOdd"], t[10], t[11])
    pScale = t[8]/npdf(0, 0, t[12])
    noU = npdf(UPm, 0, t[12])*pScale; totU = np.zeros_like(noU)                  # justZero
    sf = np.where(noU + totU > 1, 1/np.maximum(noU + totU, 1e-300), 1.); noU, totU = noU*sf, totU*sf
    noUc = npdf(UPa, 0, t[12])*pScale; totUc = npdf(UPa, D["PE"], t[12])*pScale
    sfc = np.where(noUc + totUc > 1, 1/np.maximum(noUc + totUc, 1e-300), 1.); noUc, totUc = noUc*sfc, totUc*sfc
    noP = noU*(1 - ce) + noUc*ce; totP = totU*(1 - ce) + totUc*ce
    tb = np.clip(noU + totU, 0, 1); tbc = np.clip(noUc + totUc, 0, 1)
    a = (1 - ce)*(1 - tb); b = ce*(1 - tbc); s = a + noP + totP + b
    a, noP, totP, b = a/s, noP/s, totP/s, b/s
    with np.errstate(divide="ignore"):
        ll = np.log(a*like + npdf(D["UP"], 0, 1)*noP + npdf(D["UP"], D["PE"], 1)*totP + alt*b)
    sc = ll + math.log(1 - unif); u = math.log(unif) + math.log(1/space)
    ll = np.logaddexp(sc, u)
    ll[ll == -np.inf] = -10000; ll[ll == np.inf] = 10000
    if ret_parts: return ll, dict(UPm=UPm, UPa=UPa, wt=wt, ce=ce, noP=noP, totP=totP)
    return ll
def prep(p):
    """Our person dict -> N21 inputs. Uses Mish's wrapped d (PE) and y (UP); blocks from p['blk']."""
    blk = np.asarray(p["blk"]); nb = np.r_[True, blk[1:] != blk[:-1]]; odd = np.array([c == "OB" for c in p["ctx"]])
    return dict(PE=np.asarray(p["d"], float), UP=np.asarray(p["y"], float), nn=np.asarray(p["sig"], float), newBlock=nb, isOdd=odd,
                driftBase=odd.astype(float))
def fit(p, starts=3, seed=0):
    D = prep(p); space = float(p["rng"]); fitset = FIT_ALL if D["isOdd"].any() else FIT_CP
    lb, ub = LB[fitset], UB[fitset]; rng = np.random.default_rng(seed); best = None
    x0s = [np.array([PRIOR_MEAN[i] for i in fitset])] + [lb + rng.random(len(fitset))*(np.minimum(ub, [1e3]*len(ub)) - lb) for _ in range(starts)]
    for x0 in x0s:
        x0 = np.clip(x0, lb + 1e-6, np.minimum(ub, 1e3) - 1e-6)
        r = minimize(lambda x: -loglik(x, fitset, D, space).sum(), x0, method="L-BFGS-B", bounds=list(zip(lb, np.minimum(ub, 1e3))),
                     options=dict(maxiter=2000))
        if best is None or r.fun < best.fun: best = r
    n = len(D["UP"]); k = len(fitset)
    return dict(bic=float(2*best.fun + k*math.log(n)), k=k, x=best.x.tolist(), fit=fitset, n=n)
def simY(p, k, rng):
    """Simulate updates from fitted N21 (their simulation code, open loop on the person's own prediction errors)."""
    D = prep(p); ll, P = loglik(np.array(k["x"]), k["fit"], D, float(p["rng"]), ret_parts=True); n = len(D["UP"])
    up = np.where(rng.random(n) < P["ce"], P["UPa"], P["UPm"]) + rng.normal(0, 1, n)*P["wt"]
    cf = rng.random(n); up = np.where(cf < P["noP"], 0., np.where(cf < P["noP"] + P["totP"], D["PE"], up)); return up
