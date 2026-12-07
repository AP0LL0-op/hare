"""Loads the 8 development sets (7 original + Foucault exp 1). Foucault exp 2 is NOT loaded (lockbox; half-A IDs unavailable)."""
import sys, os, pickle, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(HERE)
sys.path.insert(0, HERE); import m1sh as M; W = M.W
sys.path.insert(0, os.path.join(BASE, "r69")); import foucault_load as FL
SETS = W.SETS + ("fou1",)
def load_all():
    f = os.path.join(BASE, "P8.pkl")
    if os.path.exists(f): return pickle.load(open(f, "rb"))
    P = pickle.load(open(os.path.join(BASE, "P7.pkl"), "rb")); out = []
    for x in FL.runs_foucault():
        p = W.add_dists(x, W.F6.flatten_b(x, True), True); p["w"] = "fou1"; p["runs"] = W.runs_abs(x, True); out.append(p)
    P["fou1"] = out; pickle.dump(P, open(f, "wb")); return P
