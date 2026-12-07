import glob, os, numpy as np, pandas as pd
BASE = "/home/claude/bc/bruckner_untrusted/repo/al_data"
EXP = {1: "first_experiment", 2: "follow_up_experiment", 3: "third_experiment"}
def raw(exp):
    out = []
    for f in sorted(glob.glob(f"{BASE}/{EXP[exp]}/**/*_task-helicopter_behav.tsv", recursive=True)):
        D = pd.read_csv(f, sep="\t")
        if exp == 2: keepc = D.cond == "main_noPush"
        elif exp == 3: keepc = D.cond.str.startswith("stable")
        else: keepc = pd.Series(True, index=D.index)
        out.append((os.path.basename(f).split("_task")[0], D, keepc.values))
    return out
