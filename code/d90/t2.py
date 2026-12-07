"""D90 T2: closed-loop play of M1S-h across a x c; accuracy surface."""
import sys, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, "/home/claude/bc/r84"); import data84 as D, swap84 as M
PS, N, W = M.PS, M.N, M.W
AG = [.3, .45, .6, .7, .8]; CG = [0., .15, .3, .45, .6, .8, 1.0]
P = D.load_all(); SETS = D.SETS; PK = json.load(open("/home/claude/bc/r84/knobs84b.json"))["PK"]["N"]
def play(runs, k, a, c, U, circ, z0, rng):
    wr = W.F5.wrap if circ else (lambda z: z); Nz = N.Noise(); rs = 0.; t_all = 0; cq = [0., 0.]; err = []; sh_last = 360/6.
    for r_ in runs:
        b = 0.; prev = None
        for t in range(len(r_["x"])):
            x = r_["x"][t]; d = float(wr(x - b)); H = (rs + 1)/(t_all + 2)
            if Nz.ready(): s2, nu = Nz.pred(a); g = N.tpdf(d, s2, nu); rr = H*U/(H*U + (1 - H)*g); sh = Nz.sh(a); sh_last = sh
            else: rr = 0.; sh = sh_last
            if prev is not None and Nz.ready():
                rp, xp, bp, dp = prev; W.fade_add(cq, rp, (abs(wr(x - (bp + a*dp))) - abs(wr(x - xp)))/sh)
            q = W.frac(cq)
            if r_["m"][t]: err.append(abs(d))
            if rng.random() < k["pi0"]: y = 0.
            elif rng.random() < q*rr: y = rng.normal(d, k["floor"]*sh)
            else:
                u = a*(d + rng.normal()*k["floor"]*sh)
                y = 0. if abs(u)/sh < k["th"] else rng.normal(u, np.sqrt((c*u)**2 + z0**2))
            y = float(wr(y)); prev = (rr, x, b, d); Nz.update(d, 1 - rr); rs += rr; t_all += 1; b = float(wr(b + y))
    return float(np.mean(err))
def J(x):
    w, i = x; p = P[w][i]; k = PK[w]; out = dict(w=w, id=p["id"], acc={})
    for a in AG:
        for c in CG:
            rng = np.random.default_rng(9200 + 1000*SETS.index(w) + i); out["acc"][f"{a}|{c}"] = float(np.mean([play(p["runs"], k, a, c, p["U"], p["circ"], p["z0"], rng) for _ in range(3)]))
    return out
if __name__ == "__main__":
    rs = np.random.default_rng(92); jobs = [(w, int(i)) for w in SETS for i in rs.choice(len(P[w]), min(40, len(P[w])), replace=False)]
    with Pool(2) as pool: R = pool.map(J, jobs, chunksize=2)
    json.dump(dict(R=R, PK=PK), open("t2.json", "w")); print("done", flush=True)
