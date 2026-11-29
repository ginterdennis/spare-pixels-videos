"""Scene times for Case 6 (src/c6p1.json) from the measured voice lines (lines_c6.words.json)."""
import json, re
W = json.load(open("lines_c6.words.json"))
def d(k): return W[k]["dur"]
def wt(k, word, occ=0):
    hits = [s for w, s, e in W[k]["words"] if re.sub(r"[^a-z0-9]", "", w.lower()).startswith(word)]
    return hits[occ]
T = {"reveal": 2.6, "walkIn": 0.0}
d0 = d("hook") + 0.15
sA1 = round(d0 + d("drip") + 0.2, 2)
T["sA"] = [0.0, sA1]
s0 = sA1 + 0.1
sB1 = round(s0 + d("super") + 0.2, 2)
T["sB"] = [sA1, sB1]
T["noteGap"] = round(max(0.5, (s0 + wt("super", "three") - 0.2 - (sA1 + 0.25)) / 2), 2)
T["weeks3"] = round(s0 + wt("super", "weeks"), 2)
y0 = sB1 + 0.1
sC1 = round(y0 + d("year") + 0.35, 2)
T["sC"] = [sB1, sC1]
T["gal"] = round(y0 + wt("year", "3"), 2)
T["s180"] = round(y0 + d("year") + 0.1, 2)
h0 = sC1 + 0.1
sD1 = round(h0 + d("house") + 0.2, 2)
T["sD"] = [sC1, sD1]
i0 = sD1 + 0.1
T["rcpt"] = round(i0 + d("idea") + 0.15, 2)
p0 = T["rcpt"] + 0.05
T["part"] = round(T["rcpt"] + 0.15, 2)
T["charge"] = round(p0 + wt("price", "60"), 2)
T["pay"] = round(p0 + wt("price", "420"), 2)
T["ask"] = round(p0 + d("price") + 0.2, 2)
T["sE"] = [sD1, T["ask"]]
T["card"] = T["ask"]
T["cardOut"] = round(T["ask"] + max(2.3, d("ask") + 0.6), 2)
T["end"] = round(T["cardOut"] + 0.75, 2)
order = ["end", "reveal", "walkIn", "sA", "sB", "noteGap", "weeks3", "sC", "gal", "s180", "sD", "sE", "rcpt", "part", "charge", "pay", "ask", "card", "cardOut"]
json.dump({k: T[k] for k in order}, open("src/c6p1.json", "w"), indent=2)
print(json.dumps({k: T[k] for k in order}))
