"""B3.1 dev sweep — one command, uses every CPU core. Broad round, then an automatic narrow round by a rule fixed BEFORE running:

Broad: B3 reference + H, W, H+W, D variants (and B2.1 set-synapse reference through the same code path).
Narrow rule: take the B3.1 variant with the lowest dev mean. Re-run its family with the main strength x{0.5, 1.5, 2} and its width/cap
parameter one step either side; plus the best variant combined with the best variant of each other family.
Prints one table (dev mean over 27 dev worlds, calm-stretch error, worlds beaten vs BOCPD). Paste the table back.
Usage:  python3 b31_sweep.py          (results also saved to b31_sweep.json)"""
import os, sys, json, time, numpy as np
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sim1 import score
from dev_bench import DEV, calm
from agent21 import run_bank31
from agent20 import run_bank3
B21 = dict(mode=1, G=.5, I0=.5, J_IE=12., J_EI=128., sd_ge=.3, t_ref=2., ne=50, ni=20, Tw=200., I0_i=0.)

def learner(cfg):
    if cfg.get("ref") == "B2.1": return lambda x: run_bank3(x, lif=B21, setbump=True, qmin=1e-300, corr="v")
    kw = {k: v for k, v in cfg.items() if k != "ref"}; return lambda x: run_bank31(x, lif=B21, **kw)

def _job(a):
    name, cfg, j, i = a; s = DEV[j][i]; p = learner(cfg)(s[0]); return name, j, score(p, s[1], s[2])[0], calm(p, s[1], s[2])

CK = "b31_sweep_partial.json"
def run(grid, pool, B):
    done = json.load(open(CK)) if os.path.exists(CK) else {}; res = {}
    for nm, cfg in grid:                                               # one config at a time, checkpointed
        if nm in done: res[nm] = done[nm]; continue
        jobs = [(nm, cfg, j, i) for j in range(len(DEV)) for i in range(len(DEV[j]))]
        out = pool.map(_job, jobs, chunksize=2)
        per = [float(np.mean([o[2] for o in out if o[0] == nm and o[1] == j])) for j in range(len(DEV))]
        cal = [float(np.nanmean([o[3] for o in out if o[0] == nm and o[1] == j])) for j in range(len(DEV))]
        res[nm] = dict(cfg=cfg, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=int(sum(p < q for p, q in zip(per, B["per"]))), per=per)
        done[nm] = res[nm]; json.dump(done, open(CK, "w")); print(f"  {nm:46s} {res[nm]['mean']:.3f} calm {res[nm]['calm']:.3f} wins {res[nm]['wins']}/27", flush=True)
    return res

BROAD = [("ref B2.1 (set synapses)", dict(ref="B2.1")), ("ref B3 (learned, no fix)", dict()),
         ("H1 r3", dict(H=1.)), ("H3 r3", dict(H=3.)), ("H1 r2", dict(H=1., r_out=2.)),
         ("W1 cap1.5", dict(W=1.)), ("W2 cap1.2", dict(W=2., wcap=1.2)),
         ("H1 r3 + W1", dict(H=1., W=1.)),
         ("D.5 kd2", dict(Dd=.5)), ("D1 kd2", dict(Dd=1.)), ("D1 kd1", dict(Dd=1., kd=1.))]
FAM = {"H": ("H", "r_out", 1.), "W": ("W", "wcap", .2), "Dd": ("Dd", "kd", .5)}

def narrow(best_name, best_cfg, broad):
    fam = [f for f in FAM if best_cfg.get(f, 0) > 0]; g = []
    for f in fam:
        key, wk, step = FAM[f]; base = dict(best_cfg)
        for mult in (.5, 1.5, 2.): g.append((f"{best_name} | {key} x{mult}", dict(base, **{key: base[key] * mult})))
        w0 = base.get(wk, {"r_out": 3., "wcap": 1.5, "kd": 2.}[wk])
        for dw in (-step, step):
            if w0 + dw > 0: g.append((f"{best_name} | {wk} {w0 + dw:g}", dict(base, **{wk: w0 + dw})))
    for f in FAM:                                                         # combine with best of each other family
        if f in fam: continue
        cand = [(r["mean"], nm, r["cfg"]) for nm, r in broad.items() if r["cfg"].get(f, 0) > 0 and len([k for k in FAM if r["cfg"].get(k, 0) > 0]) == 1]
        if cand:
            _, nm2, c2 = min(cand); g.append((f"{best_name} + {nm2}", dict(best_cfg, **{k: v for k, v in c2.items() if k in (FAM[f][0], FAM[f][1])})))
    return g

if __name__ == "__main__":
    t0 = time.time(); B = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "bocpd_best.json")))
    print(f"cores: {os.cpu_count()}; BOCPD dev mean {np.mean(B['per']):.3f}", flush=True)
    with Pool(os.cpu_count()) as pool:
        broad = run(BROAD, pool, B); print(f"broad done in {(time.time() - t0) / 60:.1f} min", flush=True)
        cands = {nm: r for nm, r in broad.items() if not nm.startswith("ref")}
        bn = min(cands, key=lambda k: cands[k]["mean"])
        nar = run(narrow(bn, cands[bn]["cfg"], broad), pool, B)
    allr = dict(broad, **nar); json.dump(allr, open("b31_sweep.json", "w"), indent=1)
    print(f"\nB3.1 dev sweep ({(time.time() - t0) / 60:.1f} min). Narrow round around: {bn}")
    print(f"{'variant':48s} {'dev mean':>8s} {'calm':>6s} {'wins':>5s}")
    for nm, r in sorted(allr.items(), key=lambda kv: kv[1]["mean"]): print(f"{nm:48s} {r['mean']:8.3f} {r['calm']:6.3f} {r['wins']:3d}/27")
