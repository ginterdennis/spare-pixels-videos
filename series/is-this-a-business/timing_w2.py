"""Scene times for "Worth paying for?" episode 2 (src/w2.json) from the measured voice lines (lines_w2.words.json).
Fish "ethan", untouched takes, 0.4 s between sentences (claude/narration-rules.md): the length follows the script.
Stakes stamp + a cut at 1.4 s (A9), a new shot every 2-3 s, the verdict + twist at the end, then the loop (no ask)."""
import json, re
import narrator
L = narrator.lines("lines_w2.py")
W = json.load(open("lines_w2.words.json"))
NUM = {"one": "1", "four": "4", "ten": "10"}


def d(k): return W[k]["dur"]


def norm(w):
    w = re.sub(r"[^a-z0-9]", "", w.lower())
    return NUM.get(w, w)


def wt(k, word, occ=0, end=False):
    hits = [(s, e) for w, s, e in W[k]["words"] if norm(w).startswith(word)]
    if len(hits) <= occ:
        raise SystemExit(f"word {word!r} ({occ}) not found in {k}: {W[k]['words']}")
    return hits[occ][1 if end else 0]


G1, G2 = L.GAP1, L.GAP2
T = {"reveal": 1.4}
T["h1"] = round(d("hook"), 2)                                   # the hook card stays while the hook is spoken
# --- diy: "Shoveling takes about 25 minutes, so if your time is worth 30 dollars an hour, your cost is about 13 dollars."
b0 = d("hook") + G1 + G2
T["b0"] = round(b0, 2)
T["w25"] = round(b0 + wt("diy", "25"), 2)
T["wso"] = round(b0 + wt("diy", "so"), 2)
T["w30"] = round(b0 + wt("diy", "30"), 2)
T["wcost"] = round(b0 + wt("diy", "cost"), 2)
T["w13"] = round(b0 + wt("diy", "13"), 2)
sB1 = round(T["wso"] - 0.12, 2)                                 # the receipt starts printing on "so if your time ..."
T["sA"] = [0.0, T["reveal"]]
T["sB"] = [T["reveal"], sB1]                                    # the time-lapse: 6:00 to 6:25 AM
sC1 = round(b0 + d("diy") + G1, 2)
T["sC"] = [sB1, sC1]                                            # the DIY receipt
T["zC"] = round(T["wcost"] - 0.15, 2)                           # zoom onto the total on "your cost"
# --- pro: "Scale makes the plow fast, but with the drive between houses their cost is about the same, so there's almost
#           no value created and the price buys convenience."
c0 = sC1 + G2
T["c0"] = round(c0, 2)
T["wscale"] = round(c0 + wt("pro", "scale"), 2)
T["wfast"] = round(c0 + wt("pro", "fast"), 2)
T["wbut"] = round(c0 + wt("pro", "but"), 2)
T["wdrive"] = round(c0 + wt("pro", "drive"), 2)
T["wtheir"] = round(c0 + wt("pro", "their"), 2)
T["wsame"] = round(c0 + wt("pro", "same"), 2)
T["wsoP"] = round(c0 + wt("pro", "so"), 2)
T["walmost"] = round(c0 + wt("pro", "almost"), 2)
T["wval"] = round(c0 + wt("pro", "value"), 2)
T["wprice"] = round(c0 + wt("pro", "price"), 2)
T["wconv"] = round(c0 + wt("pro", "convenience"), 2)
sD1 = round(T["wbut"] - 0.12, 2)
T["sD"] = [sC1, sD1]                                            # the plow truck clears the driveway (SCALE)
sD2 = round(T["wtheir"] - 0.12, 2)
T["sD1"] = [sD1, sD2]                                           # the route: 20 driveways, 15 minutes each with the drive
sE0 = round(T["wsoP"] - 0.12, 2)
T["sD2"] = [sD2, sE0]                                           # their cost receipt
sF1 = round(c0 + d("pro") + G1, 2)
T["sE"] = [sE0, sF1]                                            # the value ruler: no gap, the price buys convenience
# --- even: "Your break-even hour is 120 dollars, so pay only if your hour is worth more."
e0 = sF1 + G2
T["e0"] = round(e0, 2)
T["wbreak"] = round(e0 + wt("even", "break"), 2)
T["w120"] = round(e0 + wt("even", "120"), 2)
T["wsoE"] = round(e0 + wt("even", "so"), 2)
T["wpay"] = round(e0 + wt("even", "pay"), 2)
T["wmore"] = round(e0 + wt("even", "more"), 2)
sF2 = round(T["wsoE"] - 0.1, 2)
T["sF"] = [sF1, sF2]                                            # the break-even card
sG1 = round(e0 + d("even") + G1, 2)
T["sF2"] = [sF2, sG1]                                           # back on the driveway: PAY IF YOUR HOUR > $120
# --- twist: "But a big storm can take hours to shovel, and then the plow is worth it."
f0 = sG1 + G2
T["f0"] = round(f0, 2)
T["wbig"] = round(f0 + wt("twist", "big"), 2)
T["whours"] = round(f0 + wt("twist", "hours"), 2)
T["wthen"] = round(f0 + wt("twist", "then"), 2)
T["wplow"] = round(f0 + wt("twist", "plow"), 2)
T["wit"] = round(f0 + wt("twist", "it"), 2)
T["itEnd"] = round(f0 + wt("twist", "it", end=True), 2)
sG2 = round(T["wthen"] - 0.15, 2)
T["sG"] = [sG1, sG2]                                            # a big storm: hours of shoveling
T["end"] = round(T["itEnd"] + 1.05, 2)                           # last word, a beat to read the stamp, then the hook again (loop)
T["cardOut"] = round(T["end"] - 0.45, 2)                         # the loop pre-roll (scene A at t - end)
T["sG2"] = [sG2, T["cardOut"]]                                  # the plow takes the big one: PAY
order = ["end", "reveal", "h1", "b0", "c0", "e0", "f0", "sA", "sB", "w25", "wso", "w30", "sC", "zC", "wcost", "w13",
         "wscale", "wfast", "sD", "wbut", "wdrive", "sD1", "wtheir", "wsame", "sD2", "wsoP", "walmost", "wval", "wprice",
         "wconv", "sE", "wbreak", "w120", "wsoE", "wpay", "wmore", "sF", "sF2", "wbig", "whours", "sG", "wthen", "wplow",
         "wit", "itEnd", "sG2", "cardOut"]
json.dump({k: T[k] for k in order}, open("src/w2.json", "w"), indent=1)
print(json.dumps({k: T[k] for k in order}))
print(f"length {T['end']:.2f} s; last word ends {T['end'] - T['itEnd']:.2f} s before the loop")
