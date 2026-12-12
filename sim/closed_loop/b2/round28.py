"""B3 dev rounds 28 (broad) and 29 (narrower spreads, after r28 showed wider = worse): learned synapses. Reference B2.1 dev 17.812 (24/27), B1.3 17.800."""
import sys, os, json, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from b2.benchmp import benchmp
from agent20 import run_bank3
from dev_bench import leak
B21 = dict(mode=1, G=.5, I0=.5, J_IE=12., J_EI=128., sd_ge=.3, t_ref=2., ne=50, ni=20, Tw=200., I0_i=0.)
GRID = [("A pure", dict(a1=0., a2=0.)), ("B a2 1", dict(a2=1.)), ("B a2 .5", dict(a2=.5)), ("B a2 2", dict(a2=2.)),
        ("B a1 .3 a2 1", dict(a1=.3, a2=1.)), ("B a2 1 qmin 1e-2", dict(a2=1., qmin=1e-2)), ("B a2 1 corr v", dict(a2=1., corr="v"))]
GRIDS = {"29": [("B a2 .25", dict(a2=.25)), ("B a2 .35", dict(a2=.35)), ("B a2 .7", dict(a2=.7)), ("B a2 .5 qmin 1e-9", dict(a2=.5, qmin=1e-9)),
                ("B a2 .1", dict(a2=.1))],
         "30": [("R b2 1", dict(a1=0., a2=0., read=(0., 1.))), ("R b2 .5", dict(a1=0., a2=0., read=(0., .5))), ("R b2 1.5", dict(a1=0., a2=0., read=(0., 1.5))),
                ("R b1 .2 b2 .5", dict(a1=0., a2=0., read=(.2, .5)))],
         "31": [("B a2 .5 q1e-30", dict(a2=.5, qmin=1e-30)), ("B a2 1 q1e-30", dict(a2=1., qmin=1e-30)), ("R b2 1 q1e-30", dict(a1=0., a2=0., read=(0., 1.), qmin=1e-30)),
                ("B a2 .7 q1e-30", dict(a2=.7, qmin=1e-30))],
         "32": [("P nu10 R b2 .5", dict(a1=0., a2=0., read=(0., .5), nu0p=10.)), ("P nu3 R b2 .5", dict(a1=0., a2=0., read=(0., .5), nu0p=3.)),
                ("P nu10 B a2 .5", dict(a2=.5, nu0p=10.)), ("P nu3 B a2 .5", dict(a2=.5, nu0p=3.))]}
if __name__ == "__main__":
    tag = sys.argv[1] if len(sys.argv) > 1 else "28"; grid = GRID if tag == "28" else GRIDS[tag]
    B = json.load(open("results/bocpd_best.json")); fn = f"b2/round{tag}.json"; out = json.load(open(fn)) if os.path.exists(fn) else {}
    for nm, kw in grid:
        if nm in out: continue
        kw = dict(kw, lif=B21); assert leak(lambda z: run_bank3(z, **kw))
        per, cal = benchmp(run_bank3, kw); w = sum(p < q for p, q in zip(per, B["per"]))
        out[nm] = dict(kw={k: v for k, v in kw.items() if k != "lif"}, per=per, cal=cal, mean=float(np.mean(per)), calm=float(np.nanmean(cal)), wins=w)
        print(f"{nm:22s} {np.mean(per):.3f} calm {np.nanmean(cal):.3f} wins {w}/27", flush=True); json.dump(out, open(fn, "w"))
