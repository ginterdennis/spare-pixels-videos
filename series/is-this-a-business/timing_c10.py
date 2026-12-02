"""Scene times for Case 10 (src/c10p1.json) from the measured voice lines (lines_c10.words.json). Target <= 22 s."""
import json, re
W = json.load(open("lines_c10.words.json"))
def d(k): return W[k]["dur"]
def wt(k, word, occ=0):
    hits = [s for w, s, e in W[k]["words"] if re.sub(r"[^a-z0-9]", "", w.lower()).startswith(word)]
    return hits[occ] if hits else 0.0
T = {"reveal": 2.6}
k0 = max(T["reveal"] + 0.05, d("hook") + 0.08)
T["k0"] = round(k0, 2)
sA1 = round(k0 + d("miss") + 0.12, 2)
T["sA"] = [0.0, sA1]
b0 = sA1 + 0.08
sB1 = round(b0 + d("pile") + 0.12, 2)
T["sB"] = [sA1, sB1]
T["pile0"] = round(b0 + 0.1, 2)
T["pile1"] = round(sB1 - 0.35, 2)
c0 = sB1 + 0.08
T["notes"] = round(c0 + d("racc") + 0.05, 2)
sC1 = round(T["notes"] + 0.75, 2)
T["sC"] = [sB1, sC1]
i0 = sC1 + 0.08
T["rcpt"] = round(i0 + d("idea") + 0.1, 2)
p0 = T["rcpt"] + 0.05
T["pros"] = round(T["rcpt"] + 0.1, 2)
T["charge"] = round(T["rcpt"] + 0.25, 2)
T["pay"] = round(p0 + wt("pay", "100") + 0.15, 2)
T["ask"] = round(p0 + d("pay") + 0.12, 2)
T["sD"] = [sC1, T["ask"]]
T["card"] = T["ask"]
T["cardOut"] = round(T["ask"] + max(1.9, d("ask") + 0.15), 2)
T["end"] = round(T["cardOut"] + 0.7, 2)
order = ["end", "reveal", "k0", "sA", "sB", "pile0", "pile1", "sC", "notes", "sD", "rcpt", "pros", "charge", "pay", "ask", "card", "cardOut"]
json.dump({k: T[k] for k in order}, open("src/c10p1.json", "w"), indent=1)
print(json.dumps({k: T[k] for k in order}))
