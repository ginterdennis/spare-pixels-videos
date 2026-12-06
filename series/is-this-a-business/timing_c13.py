"""Scene times for Case 13 (src/c13p1.json) from the measured voice lines (lines_c13.words.json).
v1 target <= 22 s (v2, 6 Dec: Adrian, untouched takes, 0.4 s between lines; the length follows the script), stamp + new shot at 1.4 s (A9), a new shot about every 2-3 s through second 10,
HIS PAY in the last ~3 s, then the loop (no ask line)."""
import json, re
import narrator
L = narrator.lines("lines_c13.py")
W = json.load(open("lines_c13.words.json"))
NUM = {"one": "1", "four": "4", "ten": "10"}


def d(k): return W[k]["dur"]


def wt(k, word, occ=0):
    norm = lambda w: NUM.get(re.sub(r"[^a-z0-9]", "", w.lower()), re.sub(r"[^a-z0-9]", "", w.lower()))
    hits = [s for w, s, e in W[k]["words"] if norm(w).startswith(word)]
    if not hits:
        raise SystemExit(f"word {word!r} not found in {k}: {W[k]['words']}")
    return hits[occ]


G1, G2 = L.GAP1, L.GAP2                                  # cut after a line, next line after the cut (v2: 0.2 + 0.2 = 0.4 s)
T = {"reveal": 1.4}
T["h1"] = round(d("hook"), 2)                            # the hook card stays while the hook is spoken
b0 = d("hook") + G1 + G2                                 # "The box said 30 minutes, but it had 84 parts."
T["b0"] = round(b0, 2)
T["w30"] = round(b0 + wt("parts", "30"), 2)
T["wbut"] = round(b0 + wt("parts", "but"), 2)
T["w84"] = round(b0 + wt("parts", "84"), 2)
sB1 = round(b0 + d("parts") + G1, 2)
T["sA"] = [0.0, T["reveal"]]
T["sB"] = [T["reveal"], sB1]
c0 = sB1 + G2                                          # "The instructions had no words, just pictures."
T["wwords"] = round(c0 + wt("pics", "words"), 2)
T["wpics"] = round(c0 + wt("pics", "pictures"), 2)
sC1 = round(c0 + d("pics") + G1, 2)
T["sC"] = [sB1, sC1]
d0 = sC1 + G2                                          # "At midnight, one screw was missing."
T["wmid"] = round(d0 + wt("screw", "midnight"), 2)
T["wmiss"] = round(d0 + wt("screw", "missing"), 2)
sD1 = round(d0 + d("screw") + G1, 2)
T["sD"] = [sC1, sD1]
e0 = sD1 + G2                                          # "By 1 AM, the handlebars were backwards."
T["w1am"] = round(e0 + wt("back", "1"), 2)
T["wback"] = round(e0 + wt("back", "backwards"), 2)
sE1 = round(e0 + d("back") + G1, 2)
T["sE"] = [sD1, sE1]
f0 = sE1 + G2                                          # "And every apartment had a box like this."
T["wins0"] = round(f0 + wt("block", "apartment"), 2)
T["wins1"] = round(f0 + wt("block", "this"), 2)
sF1 = round(f0 + d("block") + G1, 2)
T["sF"] = [sE1, sF1]
g0 = sF1 + G2                                          # "Now Jonas builds everyone's gifts for 40 dollars each."
T["go"] = round(g0 + wt("idea", "builds"), 2)
T["charge"] = round(g0 + wt("idea", "40"), 2)            # the receipt comes up on "for 40 dollars each"
T["rcpt"] = round(T["charge"] - 0.4, 2)
T["pros"] = round(T["rcpt"] + 0.12, 2)
p0 = round(g0 + d("idea") + G1 + G2, 2)                  # "For 10 gifts, that's 400 dollars."
T["p0"] = p0
T["n10"] = round(p0 + wt("pay", "10"), 2)
T["pay"] = round(p0 + wt("pay", "400") + 0.1, 2)
T["payEnd"] = round(p0 + d("pay"), 2)
T["cardOut"] = round(T["payEnd"] + 0.65, 2)              # hold, then the loop pre-roll (scene A at t - end)
T["end"] = round(T["cardOut"] + 0.5, 2)
T["sG"] = [sF1, T["cardOut"]]
# 10 gifts get built one after another, slow at first, then faster and faster (x^0.7), the last just before HIS PAY
T["builds"] = [round(T["go"] + (T["pay"] - 0.12 - T["go"]) * (k / 9) ** 0.7, 3) for k in range(10)]
order = ["end", "reveal", "h1", "b0", "p0", "sA", "w30", "wbut", "w84", "sB", "wwords", "wpics", "sC", "wmid", "wmiss", "sD",
         "w1am", "wback", "sE", "wins0", "wins1", "sF", "go", "sG", "builds", "rcpt", "pros", "charge", "n10", "pay",
         "payEnd", "cardOut"]
json.dump({k: T[k] for k in order}, open("src/c13p1.json", "w"), indent=1)
print(json.dumps({k: T[k] for k in order}))
print(f"pay lands {T['end'] - T['pay']:.2f} s before the end; length {T['end']:.2f} s")
