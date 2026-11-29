"""Scene times for Case 5 US (src/c5us.json) from the measured voice lines (lines_c5us.words.json)."""
import json, re
W = json.load(open("lines_c5us.words.json"))
def d(k): return W[k]["dur"]
def wt(k, word):
    for w, s, e in W[k]["words"]:
        if re.sub(r"[^a-z0-9]", "", w.lower()).startswith(word):
            return s
    raise KeyError(word)
T = {}
T["reveal"] = 2.6
r0 = max(T["reveal"] + 0.05, d("hook") + 0.15)
T["kg15"] = round(r0 + wt("reveal", "27"), 2)
sA1 = round(max(r0 + d("reveal") + 0.25, 6.6), 2)
T["sA"] = [0.0, sA1]
m0 = sA1 + 0.1
sB1 = round(m0 + d("month") + 0.2, 2)
T["sB"] = [sA1, sB1]
y0 = sB1 + 0.1
sC1 = round(y0 + d("year") + 0.2, 2)
T["sC"] = [sB1, sC1]
T["car"] = round(y0 + wt("year", "car") - 0.1, 2)
T["sD"] = [sC1, sC1]
i0 = sC1 + 0.1
T["rcpt"] = round(i0 + d("idea") + 0.15, 2)
p0 = T["rcpt"] + 0.05
T["ask"] = round(p0 + d("price") + 0.2, 2)
T["sE"] = [sC1, T["ask"]]
T["card"] = T["ask"]
T["cardOut"] = round(T["ask"] + max(2.3, d("ask") + 0.6), 2)
T["end"] = round(T["cardOut"] + 0.75, 2)
order = ["end", "reveal", "kg15", "sA", "sB", "sC", "car", "sD", "sE", "rcpt", "ask", "card", "cardOut"]
json.dump({k: T[k] for k in order}, open("src/c5us.json", "w"), indent=2)
print(json.dumps({k: T[k] for k in order}))
