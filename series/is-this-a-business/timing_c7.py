"""Scene times for Case 7 (src/c7p1.json) from the measured voice lines (lines_c7.words.json)."""
import json, re
W = json.load(open("lines_c7.words.json"))
def d(k): return W[k]["dur"]
def wt(k, word, occ=0):
    hits = [s for w, s, e in W[k]["words"] if re.sub(r"[^a-z0-9]", "", w.lower()).startswith(word)]
    return hits[occ]
T = {"reveal": 2.6}
k0 = d("hook") + 0.15
sA1 = round(k0 + d("knot") + 0.2, 2)
T["sA"] = [0.0, sA1]
d0 = sA1 + 0.1
sB1 = round(d0 + d("dark") + 0.25, 2)
T["sB"] = [sA1, sB1]
T["plug"] = round(d0 + wt("dark", "plugs"), 2)
l0 = sB1 + 0.1
T["jan"] = round(l0 + d("ladder") + 0.2, 2)
j0 = T["jan"] + 0.05
sC1 = round(j0 + d("jan") + 0.2, 2)
T["sC"] = [sB1, sC1]
i0 = sC1 + 0.1
T["rcpt"] = round(i0 + d("idea") + 0.15, 2)
p0 = T["rcpt"] + 0.05
T["pros"] = round(T["rcpt"] + 0.1, 2)
T["charge"] = round(p0 + wt("price", "charges"), 2)
T["pay"] = round(p0 + wt("price", "pay") + 0.3, 2)
T["ask"] = round(p0 + d("price") + 0.2, 2)
T["sD"] = [sC1, T["ask"]]
T["card"] = T["ask"]
T["cardOut"] = round(T["ask"] + max(2.3, d("ask") + 0.6), 2)
T["end"] = round(T["cardOut"] + 0.75, 2)
order = ["end", "reveal", "sA", "sB", "plug", "sC", "jan", "sD", "rcpt", "pros", "charge", "pay", "ask", "card", "cardOut"]
json.dump({k: T[k] for k in order}, open("src/c7p1.json", "w"), indent=1)
print(json.dumps({k: T[k] for k in order}))
