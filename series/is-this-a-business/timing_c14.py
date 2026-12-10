"""Scene times for Case 14 (src/c14p1.json) from the measured voice lines (lines_c14.words.json).
Adrian, untouched takes, 0.4 s between lines (the length follows the script; A14 target <= 25 s), stamp + new shot at
1.4 s (A9), a new shot about every 2-3 s through second 12, HIS PAY in the last ~3 s, then the loop (no ask line)."""
import json, re
import narrator
L = narrator.lines("lines_c14.py")
W = json.load(open("lines_c14.words.json"))
NUM = {"one": "1", "seven": "7", "ten": "10"}


def d(k): return W[k]["dur"]


def wt(k, word, occ=0):
    norm = lambda w: NUM.get(re.sub(r"[^a-z0-9]", "", w.lower()), re.sub(r"[^a-z0-9]", "", w.lower()))
    hits = [s for w, s, e in W[k]["words"] if norm(w).startswith(word)]
    if not hits:
        raise SystemExit(f"word {word!r} not found in {k}: {W[k]['words']}")
    return hits[occ]


G1, G2 = L.GAP1, L.GAP2                                  # cut after a line, next line after the cut (0.2 + 0.2 = 0.4 s)
T = {"reveal": 1.4}
T["h1"] = round(d("hook"), 2)                            # the hook card stays while the hook is spoken
T["w7"] = round(wt("hook", "7"), 2)
b0 = d("hook") + G1 + G2                                 # "Then the whole building knocked, because everyone was leaving town."
T["b0"] = round(b0, 2)
T["wwhole"] = round(b0 + wt("knock", "whole"), 2)
T["wknock"] = round(b0 + wt("knock", "knocked"), 2)
T["wevery"] = round(b0 + wt("knock", "everyone"), 2)
T["wtown"] = round(b0 + wt("knock", "town"), 2)
sB1 = round(b0 + d("knock") + G1, 2)
T["sA"] = [0.0, T["reveal"]]
T["sB"] = [T["reveal"], round(T["wwhole"] - 0.08, 2)]    # the door: 3A with the dog, ME TOO!
T["sQ"] = [T["sB"][1], sB1]                              # the queue down the stairs
c0 = sB1 + G2                                            # "Feeding each pet twice a day meant 14 visits a day."
T["c0"] = round(c0, 2)
T["wtwice"] = round(c0 + wt("visits", "twice"), 2)
T["wmeant"] = round(c0 + wt("visits", "meant"), 2)
T["w14"] = round(c0 + wt("visits", "14"), 2)
sC1 = round(c0 + d("visits") + G1, 2)
T["sC"] = [sB1, round(T["wmeant"] - 0.06, 2)]            # the feeding chart (AM / PM ticks)
T["sC2"] = [T["sC"][1], sC1]                             # the house in cross-section, Jonas runs the 14 visits
d0 = sC1 + G2                                            # "And the owners wanted photos every hour."
T["wowners"] = round(d0 + wt("photos", "owners"), 2)
T["wphotos"] = round(d0 + wt("photos", "photos"), 2)
T["wevery2"] = round(d0 + wt("photos", "every"), 2)
T["whour"] = round(d0 + wt("photos", "hour"), 2)
sD1 = round(d0 + d("photos") + G1, 2)
T["sD"] = [sC1, sD1]
e0 = sD1 + G2                                            # "So now Jonas sells feeding visits for 15 dollars each."
T["e0"] = round(e0, 2)
T["go"] = round(e0 + wt("idea", "sells"), 2)
T["charge"] = round(e0 + wt("idea", "15"), 2)            # the receipt comes up on "for 15 dollars each"
T["rcpt"] = round(T["charge"] - 0.4, 2)
T["pros"] = round(T["rcpt"] + 0.12, 2)
p0 = round(e0 + d("idea") + G1 + G2, 2)                  # "That's 2,100 dollars for 10 days."
T["p0"] = p0
T["n140"] = round(p0 - 0.05, 2)
T["pay"] = round(p0 + wt("pay", "2") + 0.1, 2)
T["w10"] = round(p0 + wt("pay", "10"), 2)
T["payEnd"] = round(p0 + d("pay"), 2)
T["cardOut"] = round(T["payEnd"] + 0.65, 2)              # hold, then the loop pre-roll (scene A at t - end)
T["end"] = round(T["cardOut"] + 0.5, 2)
T["sE"] = [sD1, T["cardOut"]]
# 7 doors get a visit one after another, slow at first, then faster and faster (x^0.7), the last just before HIS PAY
T["visitsE"] = [round(T["go"] + (T["pay"] - 0.15 - T["go"]) * (k / 6) ** 0.7, 3) for k in range(7)]
order = ["end", "reveal", "h1", "w7", "b0", "c0", "e0", "p0", "sA", "sB", "wwhole", "wknock", "wevery", "wtown", "sQ",
         "wtwice", "wmeant", "w14", "sC", "sC2", "wowners", "wphotos", "wevery2", "whour", "sD", "go", "sE", "visitsE",
         "rcpt", "pros", "charge", "n140", "pay", "w10", "payEnd", "cardOut"]
json.dump({k: T[k] for k in order}, open("src/c14p1.json", "w"), indent=1)
print(json.dumps({k: T[k] for k in order}))
print(f"pay lands {T['end'] - T['pay']:.2f} s before the end; length {T['end']:.2f} s")
