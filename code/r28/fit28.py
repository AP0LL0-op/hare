# TRIMMED rebuild (R52): constants only.
import sys, numpy as np
sys.path.insert(0, "/home/claude/bc/r24")
from dsc import detect, npdf
A = [0.05, 0.1, 0.2, 0.3, 0.45, 0.6, 0.7, 0.8, 0.9, 0.95, 0.99]
QG = np.array([.3, .4, .5, .57, .65, .75, .85, .95, 1.])
F0 = np.array([.05, .1, .2, .3, .5, .75, 1., 1.5, 2., 3., 5.])
