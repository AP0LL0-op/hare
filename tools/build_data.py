#!/usr/bin/env python3
"""Build the prepared development data inside a run folder made by tools/setup_run.py.

P7.pkl: the 7 original development sets, each built from raw files by m1w.load (code/r54/m1w.py).
P8.pkl: P7 plus Foucault exp 1, built by code/r84/data84.py.
"""
import os, pickle, sys

RUN = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RUN, "r54"))
import m1w as W  # noqa: E402

p7 = os.path.join(RUN, "P7.pkl")
if not os.path.exists(p7):
    P = {w: W.load(w) for w in W.SETS}
    pickle.dump(P, open(p7, "wb"))
    print("P7.pkl:", {w: len(v) for w, v in P.items()})

sys.path.insert(0, os.path.join(RUN, "r84"))
import data84  # noqa: E402

P8 = data84.load_all()
print("P8.pkl:", {w: len(v) for w, v in P8.items()}, "total", sum(len(v) for v in P8.values()))
