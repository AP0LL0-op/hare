"""H1 side check for D1 (exploratory): same 78 Nassar 2021 people, CP context, D1 frozen."""
import sys, os, json, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from human.h1_nassar2021 import load, B21
from agent25 import run_bank7
from sim1 import score
def job(i):
    s = load("CP")[i]; P = run_bank7(s["x"], lif=B21, syn="set", nm="pools", P_pool=50, n_pool=40, T_pool=400, cJ=0., mis=0., n_nm=500, rmax=10., tau_r=3., rec="spikes", vig=0.); return score(P, s["mu"], s["cp"])
if __name__ == "__main__":
    n = len(load("CP"))
    with Pool(os.cpu_count()) as p: R = np.array(p.map(job, range(n)))
    H = json.load(open("human/h1_nassar2021.json"))["CP"]
    hum = np.array([score(s["pred"], s["mu"], s["cp"])[0] for s in load("CP")])
    out = dict(all=float(R[:, 0].mean()), after_change=float(np.nanmean(R[:, 1])), stable=float(np.nanmean(R[:, 2])), beats_human=int((R[:, 0] < hum).sum()), n=n)
    print("D1 on people's CP sequences:", out, "| people", round(H["Human"]["all"], 2), "| B2.1", round(H["HARE B2.1 (LIF)"]["all"], 2))
    json.dump(out, open("human/h1f_d1.json", "w"), indent=1)
