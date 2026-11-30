"""Scene times for Case 8 (src/c8p1.json) from the measured voice lines (lines_c8.words.json)."""
import json, re
W = json.load(open("lines_c8.words.json"))
def d(k): return W[k]["dur"]
def wt(k, word, occ=0):
    hits = [s for w, s, e in W[k]["words"] if re.sub(r"[^a-z0-9]", "", w.lower()).startswith(word)]
    return hits[occ]
T = {"reveal": 2.6}
k0 = max(T["reveal"] + 0.05, d("hook") + 0.1)
T["k0"] = round(k0, 2)
sA1 = round(k0 + d("rule") + 0.2, 2)
T["sA"] = [0.0, sA1]
T["leave"] = round(sA1 - 1.5, 2)
b0 = sA1 + 0.1
T["slap1"] = round(b0 + wt("t1", "100"), 2)
sB1 = round(b0 + d("t1") + 0.2, 2)
T["sB"] = [sA1, sB1]
c0 = sB1 + 0.1
T["slap2"] = round(c0 + wt("t2", "150"), 2)
T["slip"] = round(c0 + wt("t2", "slipped"), 2)
sC1 = round(c0 + d("t2") + 0.2, 2)
T["sC"] = [sB1, sC1]
e0 = sC1 + 0.1
T["slap3"] = round(e0 + wt("t3", "250"), 2)
T["note"] = round(e0 + wt("t3", "landlord") - 0.1, 2)
sD1 = round(e0 + d("t3") + 0.2, 2)
T["sD"] = [sC1, sD1]
i0 = sD1 + 0.1
T["rcpt"] = round(i0 + d("idea") + 0.15, 2)
p0 = T["rcpt"] + 0.05
T["pros"] = round(T["rcpt"] + 0.1, 2)
T["charge"] = round(p0 + wt("price", "charges"), 2)
T["pay"] = round(p0 + wt("price", "pays") + 0.3, 2)
T["ask"] = round(p0 + d("price") + 0.2, 2)
T["sE"] = [sD1, T["ask"]]
T["card"] = T["ask"]
T["cardOut"] = round(T["ask"] + max(2.3, d("ask") + 0.6), 2)
T["end"] = round(T["cardOut"] + 0.75, 2)
order = ["end", "reveal", "k0", "sA", "leave", "sB", "slap1", "sC", "slap2", "slip", "sD", "note", "slap3", "sE", "rcpt", "pros", "charge", "pay", "ask", "card", "cardOut"]
json.dump({k: T[k] for k in order}, open("src/c8p1.json", "w"), indent=1)
print(json.dumps({k: T[k] for k in order}))
