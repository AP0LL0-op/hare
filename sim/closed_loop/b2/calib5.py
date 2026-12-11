"""B2 calibration round 5 (narrow around #39): balance top-share compression vs small-share tails."""
import sys, os, json, itertools, numpy as np; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from b2.calib4 import evalc2
part,nparts=int(sys.argv[1]),int(sys.argv[2])
C=[dict(G=g,sigma=s,I0=i0,J_IE=a,J_EI=128.,Tw=200.,ne=50,I0_i=0.) for g,s,i0,a in itertools.product([.35,.4,.45,.5,.6],[.5,.6,.7,.8],[5.,6.5],[150.,300.])]
out={}
for i in range(part,len(C),nparts):
    r=evalc2(C[i]); out[i]=dict(cfg=C[i],tv=r[0],fresh_logbias=r[1],logerr=r[2],spikes=r[3]); print(i,C[i],"TV %.3f freshlogbias %.2f logerr %.3f spikes %.0f"%r,flush=True)
json.dump(out,open(f"b2/calib5_{part}.json","w"))
