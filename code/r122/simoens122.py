"""R122 loader: Simoens et al., 'Two time scales of adaptation in human learning rates' (eLife RP108223; OSF be4td, behavioural data).
Crab-fishing task: linear screen in % of width (0-100). Each block = one island visit; a new latent mean is drawn per block, crabs spread from
one point ~ N(mu, sigma) truncated at 1.65 sigma; sigma per island 6.25 / 12.5 / 18.75 %. Trial 1 cage is forced to screen centre.
Exp 1 (online, n = 50): 60 blocks x 10 trials (+ 3 practice blocks in 'block' 0, dropped as the authors do); cage steps 1 %.
Exp 2 (fMRI, n = 53): 60 long blocks x 8 trials + 60 short 2-trial blocks; pixels centred on 0, screen 1024 px (sigma 64 px = 6.25 %), cage steps 10 px.
Per block (template = R116 Wall loader): d = crab - cage (outcome minus prediction), y = next cage - cage; flatten drops each block's first trial
(as for every block-structured set). Short 2-trial blocks leave nothing after that and drop out. Constants: U = 1/100, z0 = 1 (one response step), linear.
Context label 'CP' (each block start is a change). Half B files are verified against LEDGER_simoens.json before parsing."""
import sys, os, json, hashlib, glob, re, numpy as np, pandas as pd
B = "/home/apollo/biological computing/r110run/bc"; HERE = f"{B}/r122"
sys.path.insert(0, f"{B}/r84"); import data84 as D
W = D.W; L = json.load(open(f"{HERE}/data/LEDGER_simoens.json"))
def _files(exp, half):
    d = f"{HERE}/data/{exp}_" + ("halfA" if half == "A" else "halfB_sealed"); names = L["files"][exp]["halfA" if half == "A" else "halfB"]
    if half == "B":
        for f in names:
            if hashlib.sha256(open(f"{d}/{f}", "rb").read()).hexdigest() != L["files"][exp]["halfB_sha256"][f]: sys.exit(f"HASH MISMATCH {exp}/{f} - abort")
    return [(f, f"{d}/{f}") for f in names]
def _blocks1(df):
    df = df.reset_index(drop=True); df["ep"] = np.arange(len(df))//10       # 63 episodes of 10 rows (authors' trial_list)
    for ep, g in df.groupby("ep"):
        if int(g["block"].iloc[0]) == 0: continue                                # practice
        yield g["stimulus"].to_numpy(float), g["response"].to_numpy(float), g["sigma"].to_numpy(float)
def _blocks2(df):
    df = df[df["trial"] >= 0]
    for blk, g in df.groupby("block", sort=True):
        g = g.sort_values("trial")
        yield g["crab"].to_numpy(float)/10.24 + 50, g["cage"].to_numpy(float)/10.24 + 50, g["sigma"].to_numpy(float)/64*6.25
def load(half, exps=("exp1", "exp2")):
    if half == "B": print("half B file hashes verified against the ledger", flush=True) if all(_files(e, "B") for e in exps) else None
    P = []
    for e in exps:
        for name, path in _files(e, half):
            df = pd.read_csv(path); pid = int(re.search(r"(\d+)\.csv", name).group(1))
            df["sigma"] = df["sigma"].astype(float)   # R122 fix (Dec 8): pandas 3 refuses to write 6.25 into an int column
            if e == "exp1" and pid == 29:   # authors' fix: this participant's sigma was logged on a different scale
                df.loc[df["sigma"] == 5, "sigma"] = 6.25; df.loc[df["sigma"] == 10, "sigma"] = 12.5; df.loc[df["sigma"] == 15, "sigma"] = 18.75
            seq = []
            for o, b, sd in (_blocks1(df) if e == "exp1" else _blocks2(df)):
                if len(o) >= 4: seq.append(dict(ctx="CP", d=o[:-1] - b[:-1], y=b[1:] - b[:-1], sig=sd[:-1], H=float("nan")))
            x = dict(id=f"sim{e[-1]}_{pid}", seq=seq, U=1/100., z0=1.0, rng=100.); p = W.add_dists(x, W.F6.flatten_b(x, False), False)
            p["w"] = f"sim{e[-1]}" + half; P.append(p)
    return P
if __name__ == "__main__":   # structure check on half A only
    P = load("A")
    for w in ("sim1A", "sim2A"):
        Q = [p for p in P if p["w"] == w]; n = [len(p["d"]) for p in Q]; y = np.concatenate([p["y"] for p in Q]); d = np.concatenate([p["d"] for p in Q])
        print(w, len(Q), "people; trials/person", min(n), "-", max(n), "; exact-zero share", round(float(np.mean(y == 0)), 3),
              "; |d| median", round(float(np.median(np.abs(d))), 2), "; y/d median (d!=0)", round(float(np.median(y[d != 0]/d[d != 0])), 2),
              "; sig values", sorted(set(np.round(np.concatenate([p["sig"] for p in Q]), 2))))
