"""H1: people vs closed-loop learners on the same outcome sequences (Nassar et al. 2021 helicopter task, CP context, sigma 20, h .125, 0-300).
Each person's CP files are concatenated in their original order; every learner sees exactly the outcomes that person saw.
Score = mean |prediction - true helicopter position| (sim1.score, trial 1 excluded per session). Exploratory, not preregistered."""
import sys, os, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sim1 import run_rbo, run_delta, score
from agent3 import run_bocpd
from agent18 import run_bank1
from agent19 import run_bank2
from dev_bench import calm
PATH = sys.argv[1] if len(sys.argv) > 1 else "/home/claude/hdata/nassar2021.txt"
B21 = dict(mode=1, G=.5, I0=.5, J_IE=12., J_EI=128., sd_ge=.3, t_ref=2., ne=50, ni=20, Tw=200., I0_i=0.)
def load(ctx="CP"):
    P = {}
    for line in open(PATH).read().split("#BEGIN DATA\n")[1].split("\n#END DATA")[0].splitlines():
        g, s, fo, c, f, n, o, p, mu, ch = (line.split("\t") + [""])[:10]
        if c != ctx: continue
        o, p, mu = (np.array(z.split(), float) for z in (o, p, mu))
        cp = np.zeros(len(o), bool); cp[0] = True
        if ch.strip(): cp[[int(i) for i in ch.split()]] = True
        P.setdefault((g, s), []).append((int(fo), o, p, mu, cp))
    S = []
    for (g, s), v in sorted(P.items()):
        v = sorted(v, key=lambda r: r[0]); S.append(dict(group=g, id=s, x=np.concatenate([r[1] for r in v]), pred=np.concatenate([r[2] for r in v]),
                                                       mu=np.concatenate([r[3] for r in v]), cp=np.concatenate([r[4] for r in v])))
    return S
L = {"Human": None, "HARE rate bank": lambda x: run_bank1(x), "HARE spiking B1.3": lambda x: run_bank1(x, inp="spikes", lik="bump", post="spikes"),
     "HARE B2.1 (LIF)": lambda x: run_bank2(x, hs=.7, lif=B21), "BOCPD (strong dev tuning)": lambda x: run_bocpd(x, h=.02, a0=20., b0=8000.),
     "delta .3": lambda x: run_delta(x, .3), "RBO told (true sigma, h)": lambda x: run_rbo(x, np.full(len(x), 20.), .125)}
def job(a):
    nm, i, ctx = a; s = load(ctx)[i]; P = s["pred"] if L[nm] is None else L[nm](s["x"]); m = score(P, s["mu"], s["cp"])
    return nm, i, m[0], m[1], m[2]
if __name__ == "__main__":
    out = {}
    for ctx in ("CP", "OB"):
        S = load(ctx); n = len(S)
        with Pool(os.cpu_count()) as pool: R = pool.map(job, [(nm, i, ctx) for nm in L for i in range(n)])
        grp = np.array([s["group"] for s in S]); out[ctx] = {}
        print(f"\n== {ctx} context: {n} people ({(grp == 'Normal Controls').sum()} controls, {(grp != 'Normal Controls').sum()} patients), {np.mean([len(s['x']) for s in S]):.0f} trials each on average")
        H = np.array([r[2] for r in R if r[0] == "Human"])
        for nm in L:
            e = np.array([r[2] for r in R if r[0] == nm]); ea = np.array([r[3] for r in R if r[0] == nm]); el = np.array([r[4] for r in R if r[0] == nm])
            c = grp == "Normal Controls"
            row = dict(all=float(e.mean()), controls=float(e[c].mean()), patients=float(e[~c].mean()) if (~c).any() else None,
                       after_change=float(np.nanmean(ea)), stable=float(np.nanmean(el)), beats_human=int((e < H).sum()), n=n)
            out[ctx][nm] = row
            print(f"{nm:28s} all {row['all']:6.2f} | controls {row['controls']:6.2f} | after change (1-5) {row['after_change']:6.2f} | stable (>20) {row['stable']:6.2f} | better than the person in {row['beats_human']}/{n}")
    json.dump(out, open("human/h1_nassar2021.json", "w"), indent=1)
