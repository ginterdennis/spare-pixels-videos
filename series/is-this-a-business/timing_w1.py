"""Scene times for "Worth paying for?" episode 1 (src/w1.json) from the measured voice lines (lines_w1.words.json).
Fish "ethan", untouched takes, 0.4 s between sentences (claude/narration-rules.md): the length follows the script.
Stakes stamp + a cut at 1.4 s (A9), a new shot every 2-3 s, the verdict + twist at the end, then the loop (no ask)."""
import json, re
import narrator
L = narrator.lines("lines_w1.py")
W = json.load(open("lines_w1.words.json"))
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
# --- diy: "Jonas took 4 hours, so if his time is worth 30 dollars an hour, his cost was 120 dollars."
b0 = d("hook") + G1 + G2
T["b0"] = round(b0, 2)
T["w4h"] = round(b0 + wt("diy", "4"), 2)
T["wso"] = round(b0 + wt("diy", "so"), 2)
T["wtime"] = round(b0 + wt("diy", "time"), 2)
T["w30"] = round(b0 + wt("diy", "30"), 2)
T["wcost"] = round(b0 + wt("diy", "cost"), 2)
T["w120"] = round(b0 + wt("diy", "120"), 2)
sB1 = round(T["wso"] - 0.12, 2)                                 # the receipt starts printing on "so if his time ..."
T["sA"] = [0.0, T["reveal"]]
T["sB"] = [T["reveal"], sB1]
sC1 = round(b0 + d("diy") + G1, 2)
T["sC"] = [sB1, sC1]
T["zC"] = round(T["wcost"] - 0.15, 2)                           # zoom onto the total on "his cost"
# --- pro: "Practice lets a bike mechanic do it in about 45 minutes, so the shop's cost is about 40 dollars."
c0 = sC1 + G2
T["c0"] = round(c0, 2)
T["wprac"] = round(c0 + wt("pro", "practice"), 2)
T["wmech"] = round(c0 + wt("pro", "mechanic"), 2)
T["w45"] = round(c0 + wt("pro", "45"), 2)
T["wsoP"] = round(c0 + wt("pro", "so"), 2)
T["wshop"] = round(c0 + wt("pro", "shops"), 2)
T["w40"] = round(c0 + wt("pro", "40"), 2)
sD1 = round(T["wsoP"] - 0.1, 2)
T["sD"] = [sC1, sD1]                                            # the bike shop: she builds it fast
sE1 = round(c0 + d("pro") + G1, 2)
T["sD2"] = [sD1, sE1]                                           # the shop's cost card
# --- gap: "The 80 dollars between his cost and the shop's cost is value created, and the price splits it between them."
d0 = sE1 + G2
T["d0"] = round(d0, 2)
T["w80"] = round(d0 + wt("gap", "80"), 2)
T["whis"] = round(d0 + wt("gap", "his"), 2)
T["wshopc"] = round(d0 + wt("gap", "shops"), 2)
T["wval"] = round(d0 + wt("gap", "value"), 2)
T["wprice"] = round(d0 + wt("gap", "price"), 2)
T["wsplit"] = round(d0 + wt("gap", "splits"), 2)
T["wthem"] = round(d0 + wt("gap", "them"), 2)
sF1 = round(d0 + d("gap") + G1, 2)
T["sE"] = [sE1, sF1]                                            # the value ruler
# --- even: "His break-even hour is 25 dollars, so he should pay if his hour is worth more."
e0 = sF1 + G2
T["e0"] = round(e0, 2)
T["wbreak"] = round(e0 + wt("even", "break"), 2)
T["w25"] = round(e0 + wt("even", "25"), 2)
T["wsoE"] = round(e0 + wt("even", "so"), 2)
T["wpay"] = round(e0 + wt("even", "pay"), 2)
T["wmore"] = round(e0 + wt("even", "more"), 2)
sF2 = round(T["wsoE"] - 0.1, 2)
T["sF"] = [sF1, sF2]                                            # the break-even card
sG1 = round(e0 + d("even") + G1, 2)
T["sF2"] = [sF2, sG1]                                           # at the shop counter: PAY stamp
# --- twist: "But if you can build it right in an hour, it's cheaper to do it yourself."
f0 = sG1 + G2
T["f0"] = round(f0, 2)
T["wbuild"] = round(f0 + wt("twist", "build"), 2)
T["wright"] = round(f0 + wt("twist", "right"), 2)
T["whour1"] = round(f0 + wt("twist", "hour"), 2)
T["wcheap"] = round(f0 + wt("twist", "cheaper"), 2)
T["wself"] = round(f0 + wt("twist", "yourself"), 2)
T["selfEnd"] = round(f0 + wt("twist", "yourself", end=True), 2)
sG2 = round(T["wcheap"] - 0.15, 2)
T["sG"] = [sG1, sG2]                                            # a neighbor builds it in an hour
T["end"] = round(T["selfEnd"] + 1.05, 2)                         # last word, a beat to read the stamp, then the hook again (loop)
T["cardOut"] = round(T["end"] - 0.45, 2)                         # the loop pre-roll (scene A at t - end)
T["sG2"] = [sG2, T["cardOut"]]                                  # DO IT YOURSELF
order = ["end", "reveal", "h1", "b0", "c0", "d0", "e0", "f0", "sA", "sB", "w4h", "wso", "wtime", "w30", "sC", "zC", "wcost",
         "w120", "wprac", "wmech", "w45", "sD", "wsoP", "wshop", "w40", "sD2", "w80", "whis", "wshopc", "wval", "wprice",
         "wsplit", "wthem", "sE", "wbreak", "w25", "wsoE", "wpay", "wmore", "sF", "sF2", "wbuild", "wright", "whour1", "sG",
         "wcheap", "wself", "selfEnd", "sG2", "cardOut"]
json.dump({k: T[k] for k in order}, open("src/w1.json", "w"), indent=1)
print(json.dumps({k: T[k] for k in order}))
print(f"length {T['end']:.2f} s; last word ends {T['end'] - T['selfEnd']:.2f} s before the loop")
