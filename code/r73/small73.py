"""R73: small-move variants on top of C (M1N + circular geometry). S1 = commit after noise; S2 = noise on the perceived error. (trimmed: imports used by R80)"""
import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r72"); import circ72 as Cm; N = Cm.N; W = Cm.W
from noiseN import npdf, A, F0, TP, LP, BE, C
GX, GW = np.polynomial.hermite.hermgauss(16); GW = GW/np.sqrt(np.pi); GX = GX*np.sqrt(2)
def hold(v, sh, th): return 1/(1 + np.exp(-(th - np.abs(v)/sh)/BE))
