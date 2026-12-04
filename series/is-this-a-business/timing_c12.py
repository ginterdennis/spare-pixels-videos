"""Scene times for Case 12 (src/c12p1.json) from the measured voice lines (lines_c12.words.json).
Target <= 22 s, stamp + new shot at 1.4 s (A9), HIS PAY in the last ~3 s, then the loop (no ask line)."""
import json, re
W = json.load(open("lines_c12.words.json"))
def d(k): return W[k]["dur"]
def wt(k, word, occ=0):
    hits = [s for w, s, e in W[k]["words"] if re.sub(r"[^a-z0-9]", "", w.lower()).startswith(word)]
    if not hits:
        raise SystemExit(f"word {word!r} not found in {k}: {W[k]['words']}")
    return hits[occ]
T = {"reveal": 1.4}
T["h1"] = round(d("hook"), 2)                            # the hook card stays while the hook is spoken
k0 = d("hook") + 0.06                                    # "In this cold, a battery loses 60 percent of its power."
T["k0"] = round(k0, 2)
T["drain0"] = round(k0 + wt("cold", "loses"), 2)
T["drain1"] = round(k0 + wt("cold", "60") + 0.35, 2)
sB1 = round(k0 + d("cold") + 0.08, 2)
T["sA"] = [0.0, T["reveal"]]
T["sB"] = [T["reveal"], sB1]
c0 = sB1 + 0.06                                          # "Roadside help was 2 hours away."
T["wait"] = round(c0 + wt("call", "hours"), 2)
sC1 = round(c0 + d("call") + 0.08, 2)
T["sC"] = [sB1, sC1]
d0 = sC1 + 0.06                                          # "Then his neighbor's car died too, and the next one."
T["dead2"] = round(d0 + wt("next", "died"), 2)
T["dead3"] = round(d0 + wt("next", "next") + 0.15, 2)
sD1 = round(d0 + d("next") + 0.08, 2)
T["sD"] = [sC1, sD1]
e0 = sD1 + 0.06                                          # "By 8 AM, 12 cars on his street were dead."
T["dead4"] = round(e0 + wt("all", "12"), 2)
T["dead12"] = round(e0 + wt("all", "dead"), 2)
sE1 = round(e0 + d("all") + 0.08, 2)
T["sE"] = [sD1, sE1]
f0 = sE1 + 0.06                                          # "So Jonas bought a jump starter and went car to car."
T["jump"] = round(f0 + wt("idea", "jump"), 2)
T["rcpt"] = round(f0 + d("idea") + 0.08, 2)
p0 = T["rcpt"] + 0.05                                    # "At 15 dollars a car, that's 180 dollars a morning."
T["charge"] = round(p0 + wt("pay", "15"), 2)
T["pros"] = round(T["charge"] + 0.45, 2)
T["n12"] = round(p0 + wt("pay", "that") , 2)
T["pay"] = round(p0 + wt("pay", "180") + 0.1, 2)
T["payEnd"] = round(p0 + d("pay"), 2)
T["cardOut"] = round(T["payEnd"] + 0.75, 2)              # hold, then the loop pre-roll (scene A at t - end)
T["end"] = round(T["cardOut"] + 0.55, 2)
T["sF"] = [sE1, T["cardOut"]]
# 12 cars start one after another, slow at first, then faster and faster (x^0.7), the last one just before HIS PAY
T["starts"] = [round(T["jump"] + (T["pay"] - 0.12 - T["jump"]) * (k / 11) ** 0.7, 3) for k in range(12)]
order = ["end", "reveal", "h1", "k0", "sA", "drain0", "drain1", "sB", "wait", "sC", "dead2", "dead3", "sD", "dead4", "dead12",
         "sE", "jump", "sF", "starts", "rcpt", "pros", "charge", "n12", "pay", "payEnd", "cardOut"]
json.dump({k: T[k] for k in order}, open("src/c12p1.json", "w"), indent=1)
print(json.dumps({k: T[k] for k in order}))
print(f"pay lands {T['end'] - T['pay']:.2f} s before the end; length {T['end']:.2f} s")
