"""Scene times for Case 9 (src/c9p1.json) from the measured voice lines (lines_c9.words.json)."""
import json, re
W = json.load(open("lines_c9.words.json"))
def d(k): return W[k]["dur"]
def wt(k, word, occ=0):
    hits = [s for w, s, e in W[k]["words"] if re.sub(r"[^a-z0-9]", "", w.lower()).startswith(word)]
    return hits[occ]
T = {"reveal": 2.6}
k0 = max(T["reveal"] + 0.05, d("hook") + 0.1)
T["k0"] = round(k0, 2)
sA1 = round(k0 + d("sweep") + 0.2, 2)
T["sA"] = [0.0, sA1]
b0 = sA1 + 0.1
T["slap1"] = round(b0 + wt("t1", "65"), 2)
sB1 = round(b0 + d("t1") + 0.2, 2)
T["sB"] = [sA1, sB1]
c0 = sB1 + 0.1
sC1 = round(c0 + d("circle") + 0.2, 2)
T["sC"] = [sB1, sC1]
d0 = sC1 + 0.1
T["yr0"] = round(d0 + 0.2, 2)
T["yr1"] = round(d0 + wt("year", "7"), 2)   # Whisper hears "$7.80" for "780"
sD1 = round(d0 + d("year") + 0.2, 2)
T["sD"] = [sC1, sD1]
i0 = sD1 + 0.1
T["rcpt"] = round(i0 + d("idea") + 0.15, 2)
p0 = T["rcpt"] + 0.05
T["pros"] = round(T["rcpt"] + 0.1, 2)
T["charge"] = round(p0 + wt("price", "charges"), 2)
T["pay"] = round(p0 + wt("price", "pay") + 0.3, 2)
T["ask"] = round(p0 + d("price") + 0.2, 2)
T["sE"] = [sD1, T["ask"]]
T["card"] = T["ask"]
T["cardOut"] = round(T["ask"] + max(2.3, d("ask") + 0.6), 2)
T["end"] = round(T["cardOut"] + 0.75, 2)
order = ["end", "reveal", "k0", "sA", "sB", "slap1", "sC", "sD", "yr0", "yr1", "sE", "rcpt", "pros", "charge", "pay", "ask", "card", "cardOut"]
json.dump({k: T[k] for k in order}, open("src/c9p1.json", "w"), indent=1)
print(json.dumps({k: T[k] for k in order}))
