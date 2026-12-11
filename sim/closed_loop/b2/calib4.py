"""B2 calibration round 4: soften the WTA tails (small shares were crushed). Proxy adds small-share log error."""
import sys, os, json, itertools, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agent19 import run_bank2
from b2.calib1 import SES
def evalc2(lif):
    E=[];L=[];S=[]
    for x in SES:
        lg=[]; run_bank2(x,lif=lif,log=lg); E+=[d['exact'] for d in lg]; L+=[d['lif'] for d in lg]; S.append(np.mean([d['cnt'].sum() for d in lg]))
    E=np.array(E);L=np.array(L); tv=np.abs(E-L).sum(1).mean()/2
    f=E[:,-1]; g=L[:,-1]; mk=(f>.003)&(f<.1); fl=float(np.mean(np.log(g[mk]+1e-4)-np.log(f[mk])))   # signed log bias of small fresh shares
    lt=float(np.mean(np.abs(np.log(L+.003)-np.log(E+.003))))
    return float(tv), fl, lt, float(np.mean(S))
if __name__=="__main__":
    part,nparts=int(sys.argv[1]),int(sys.argv[2])
    C=[dict(G=g,sigma=s,I0=i0,J_IE=a,J_EI=128.,Tw=200.,ne=50,I0_i=0.) for g,s,i0,a in itertools.product([.15,.25,.35,.5],[.35,.6,.9,1.2],[3.5,5.],[30.,150.])]
    out={}
    for i in range(part,len(C),nparts):
        r=evalc2(C[i]); out[i]=dict(cfg=C[i],tv=r[0],fresh_logbias=r[1],logerr=r[2],spikes=r[3]); print(i,C[i],"TV %.3f freshlogbias %.2f logerr %.3f spikes %.0f"%r,flush=True)
    json.dump(out,open(f"b2/calib4_{part}.json","w"))
