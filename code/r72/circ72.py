"""R72 variant C: M1N with circular move geometry on circular sets (wrapped residuals in the likelihood, wrapped simulated moves). See PREREG.md."""
import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r62"); import noiseN as N; W = N.W
from noiseN import npdf, A, F0, TP, LP, BE, C
wrap = W.F5.wrap
def wr_(p): return wrap if p["circ"] else (lambda z: np.asarray(z, float))
