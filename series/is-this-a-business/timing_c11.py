"""Scene times for Case 11 (src/c11p1.json) from the measured voice lines (lines_c11.words.json).
Target <= 22 s, HIS PAY in the last ~3 s, then the loop."""
import json, re
W = json.load(open("lines_c11.words.json"))
def d(k): return W[k]["dur"]
def wt(k, word, occ=0):
    hits = [s for w, s, e in W[k]["words"] if re.sub(r"[^a-z0-9]", "", w.lower()).startswith(word)]
    if not hits:
        raise SystemExit(f"word {word!r} not found in {k}: {W[k]['words']}")
    return hits[occ]
T = {"reveal": 2.6}
k0 = max(T["reveal"] + 0.05, d("hook") + 0.08)          # "The paper was 2 inches too short."
T["k0"] = round(k0, 2)
sA1 = round(k0 + d("short") + 0.08, 2)
T["sA"] = [0.0, sA1]
b0 = sA1 + 0.06                                          # "Then the tape ran out, ..."
T["tapeOut"] = round(b0 + wt("tape", "out") + 0.05, 2)
sB1 = round(b0 + d("tape") + 0.08, 2)
T["sB"] = [sA1, sB1]
c0 = sB1 + 0.06                                          # "By 11 at night, every corner looked like this."
T["corner"] = round(c0 + wt("night", "corner"), 2)
T["c180"] = round(c0 + wt("night", "this"), 2)
sC1 = round(c0 + d("night") + 0.08, 2)
T["sC"] = [sB1, sC1]
d0 = sC1 + 0.06                                          # "And all 10 apartments had the same pile."
T["wins0"] = round(d0 + wt("block", "apartments"), 2)
T["wins1"] = round(d0 + wt("block", "pile"), 2)
sD1 = round(d0 + d("block") + 0.08, 2)
T["sD"] = [sC1, sD1]
e0 = sD1 + 0.06                                          # "Now Jonas wraps everyone's gifts for 4 dollars each."
T["rcpt"] = round(e0 + d("idea") + 0.08, 2)
p0 = T["rcpt"] + 0.05                                    # "For 120 gifts, that's 480 dollars."
T["pros"] = round(T["rcpt"] + 0.1, 2)
T["charge"] = round(T["rcpt"] + 0.25, 2)
T["n120"] = round(p0 + wt("pay", "120"), 2)
T["pay"] = round(p0 + wt("pay", "480") + 0.1, 2)
T["ask"] = round(p0 + d("pay") + 0.1, 2)                 # "Is this a business?"
T["sE"] = [sD1, T["ask"]]
T["card"] = T["ask"]
T["cardOut"] = round(T["ask"] + max(1.15, d("ask") + 0.12), 2)
T["end"] = round(T["cardOut"] + 0.55, 2)
order = ["end", "reveal", "k0", "sA", "tapeOut", "sB", "corner", "c180", "sC", "wins0", "wins1", "sD", "sE", "rcpt", "pros",
         "charge", "n120", "pay", "ask", "card", "cardOut"]
json.dump({k: T[k] for k in order}, open("src/c11p1.json", "w"), indent=1)
print(json.dumps({k: T[k] for k in order}))
print(f"pay lands {T['end'] - T['pay']:.2f} s before the end")
