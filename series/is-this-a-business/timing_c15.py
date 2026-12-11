"""Scene times for Case 15 (src/c15p1.json) from the measured voice lines (lines_c15.words.json).
Adrian, untouched takes, 0.4 s between lines (the length follows the script; A14 target <= 25 s), stamp + new shot at
1.4 s (A9), a new shot about every 2-3 s through second 12, HIS PAY in the last ~3 s, then the loop (no ask line)."""
import json, re
import narrator
L = narrator.lines("lines_c15.py")
W = json.load(open("lines_c15.words.json"))
NUM = {"one": "1", "two": "2", "four": "4", "fifty": "50"}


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
b0 = d("hook") + G1 + G2                                 # "After an hour in line, his box was the wrong size."
T["b0"] = round(b0, 2)
T["whour"] = round(b0 + wt("wrong", "hour"), 2)
T["wbox"] = round(b0 + wt("wrong", "box"), 2)
T["wwrong"] = round(b0 + wt("wrong", "wrong"), 2)
sC1 = round(b0 + d("wrong") + G1, 2)
T["sA"] = [0.0, T["reveal"]]
T["sB"] = [T["reveal"], round(T["whour"] - 0.1, 2)]      # wide: the line out the door, OUT THE DOOR!
T["sC"] = [T["sB"][1], sC1]                              # inside at the counter: 1h 00m, WRONG SIZE!
c0 = sC1 + G2                                            # "He repacked it and started the line again."
T["c0"] = round(c0, 2)
T["wrepack"] = round(c0 + wt("again", "repacked"), 2)
T["wstarted"] = round(c0 + wt("again", "started"), 2)
T["wagain"] = round(c0 + wt("again", "again"), 2)
sD1 = round(c0 + d("again") + G1, 2)
T["sD"] = [sC1, sD1]                                     # back out to the end of the line (2h 00m)
d0 = sD1 + G2                                            # "And his whole building had gifts to ship."
T["d0"] = round(d0, 2)
T["wwhole"] = round(d0 + wt("all", "whole"), 2)
T["wgifts"] = round(d0 + wt("all", "gifts"), 2)
T["wship"] = round(d0 + wt("all", "ship"), 2)
sE1 = round(d0 + d("all") + G1, 2)
T["sE"] = [sD1, sE1]                                     # the building at night: 10 windows, 20h 00m
T["wins"] = [round(T["wwhole"] - 0.1 + (T["wship"] + 0.25 - T["wwhole"] + 0.1) * k / 9, 3) for k in range(10)]
e0 = sE1 + G2                                            # "So now Jonas packs and labels everyone's boxes for 4 dollars each."
T["e0"] = round(e0, 2)
T["go"] = round(e0 + wt("idea", "packs"), 2)
T["wlabels"] = round(e0 + wt("idea", "labels"), 2)
T["charge"] = round(e0 + wt("idea", "4"), 2)             # the receipt comes up on "for 4 dollars each"
T["rcpt"] = round(T["charge"] - 0.4, 2)
T["pros"] = round(T["rcpt"] + 0.12, 2)
p0 = round(e0 + d("idea") + G1 + G2, 2)                  # "For 50 boxes, that's 200 dollars."
T["p0"] = p0
T["n50"] = round(p0 + wt("pay", "50") - 0.05, 2)
T["pay"] = round(p0 + wt("pay", "200") + 0.1, 2)
T["payEnd"] = round(p0 + d("pay"), 2)
T["cardOut"] = round(T["payEnd"] + 0.65, 2)              # hold, then the loop pre-roll (scene A at t - end)
T["end"] = round(T["cardOut"] + 0.5, 2)
T["sF"] = [sE1, T["cardOut"]]
# 50 boxes get packed one after another, slow at first, then faster and faster (x^0.6), the last just before HIS PAY
T["boxesF"] = [round(T["go"] + (T["pay"] - 0.15 - T["go"]) * (k / 49) ** 0.6, 3) for k in range(50)]
order = ["end", "reveal", "h1", "b0", "c0", "d0", "e0", "p0", "sA", "sB", "whour", "wbox", "wwrong", "sC", "wrepack",
         "wstarted", "wagain", "sD", "wwhole", "wgifts", "wship", "sE", "wins", "go", "wlabels", "sF", "boxesF",
         "rcpt", "pros", "charge", "n50", "pay", "payEnd", "cardOut"]
json.dump({k: T[k] for k in order}, open("src/c15p1.json", "w"), indent=1)
print(json.dumps({k: T[k] for k in order if k not in ("boxesF",)}))
print(f"pay lands {T['end'] - T['pay']:.2f} s before the end; length {T['end']:.2f} s")
