"""R126 analysis: HARE vs noise-aware and noise-blind comparison models.  python analyze126.py"""
import json, numpy as np
B = "/home/apollo/biological computing/r110run/bc"
new = {(r["w"], r["id"]): r for r in json.load(open(f"{B}/r126/results126.json"))}
st = {}
def _list(path):
    x = json.load(open(path)); return x["R"] if isinstance(x, dict) else x
for r in _list(f"{B}/r115/results115_dev.json") + _list(f"{B}/r115/results115_sealed.json"):
    st[(r["w"], r["id"])] = dict(GD=r["GD"]["bic"], T1=r["T1"]["bic"], RBOS=r["RBOS"]["bic"], N21=r["N21"]["bic"], group=r.get("group"))
for h in "AB":
    for r in json.load(open(f"{B}/r116/results116_{h}.json"))["R"]: st[(r["w"], r["id"])] = dict(GD=r["GD"]["bic"], T1=r["T1"]["bic"], RBOS=r["RBOS"]["bic"], N21=r["N21"]["bic"])
    for r in json.load(open(f"{B}/r122/results122_{h}.json"))["R"]: st[(r["w"], r["id"])] = dict(GD=r["GD"]["bic"], RBOS=r["RBOS"]["bic"], N21=r["N21"]["bic"])
rows = []
for k, r in new.items():
    s = st.get(k)
    if s is None: continue
    rows.append(dict(w=k[0], group=s.get("group"), GD=r["GD"], GDst=s["GD"], T1=s.get("T1", r.get("T1")), RBOS=s["RBOS"], RBOSB=r["RBOSB"], N21=s["N21"], N21B=r["N21B"]))
print(f"merged {len(rows)} of {len(new)} people; GD identity check max |refit - stored| = {max(abs(x['GD'] - x['GDst']) for x in rows):.3g}")
def fam(w):
    return {"wallA": "Wall", "wallB": "Wall", "sim1A": "Simoens", "sim1B": "Simoens", "sim2A": "Simoens", "sim2B": "Simoens", "seowA": "Seow", "seowB": "Seow"}.get(w, w)
groups = {}
for x in rows: groups.setdefault(fam(x["w"]), []).append(x)
groups["ALL"] = rows
out = {}
cmp = [("GD", "N21"), ("GD", "N21B"), ("T1", "N21"), ("GD", "RBOS"), ("GD", "RBOSB"), ("T1", "RBOS"), ("N21B", "N21"), ("RBOSB", "RBOS"), ("GD", "T1")]
print(f"\n{'dataset':10s} {'n':>5s} " + " ".join(f"{a+'-'+b:>12s}" for a, b in cmp))
for g, X in sorted(groups.items(), key=lambda kv: (kv[0] == "ALL", kv[0])):
    vals = {}
    for a, b in cmp:
        d = np.array([x[a] - x[b] for x in X if x[a] is not None and x[b] is not None])
        vals[f"{a}-{b}"] = dict(sum=float(d.sum()), better=int((d < 0).sum()), n=len(d))
    out[g] = vals
    print(f"{g:10s} {len(X):5d} " + " ".join(f"{vals[f'{a}-{b}']['sum']:+12.0f}" for a, b in cmp))
print("\n(negative = left model better; GD = HARE blind, T1 = HARE told the true SD; N21/RBOS = told the true SD, N21B/RBOSB = noise-blind)")
json.dump(out, open(f"{B}/r126/summary126.json", "w"), indent=1)
