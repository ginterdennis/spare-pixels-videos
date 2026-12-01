"""055 timing: one source of truth for render.py and audio.py. Line durations and word times come from words.json
(voice A+ takes, tightened +10 % by vo.py, Whisper word timestamps by words.py)."""
import json, os, re
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = {"hook": 0.2, "string": 0.2, "pull": 0.22, "kwh": 0.22, "bill": 0.25, "led": 0.25}
PAD = 0.2
LOOP_PAUSE = 0.15    # the loop line runs straight into the hook line ("...one house with" > "10,000 Christmas lights.")

TEXT = {k: s for k, s in LINES}
_W = {}
_path = os.path.join(HERE, "words.json")
if os.path.isfile(_path):
    _W = json.load(open(_path))


def _norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


DUR = {}
for k, s in LINES:
    DUR[k] = _W[k]["dur"] if k in _W else 0.30 * len(s.split()) + 0.3

T = {}
t = 0.0
for k, _ in LINES:
    T[k] = round(t, 3)
    t += DUR[k] + GAP.get(k, PAD)
END = round(T["loop"] + DUR["loop"] + LOOP_PAUSE, 2)
T["end"] = END


def wt(key, word, end=False, occ=0):
    """Absolute time of a word inside a narrator line (start, or end with end=True)."""
    want = _norm(word)
    if key in _W:
        hits = [w for w in _W[key]["words"] if _norm(w[0]) == want]
        if len(hits) <= occ:
            hits = [w for w in _W[key]["words"] if want and _norm(w[0]).startswith(want)]
        if len(hits) > occ:
            return T[key] + (hits[occ][2] if end else hits[occ][1])
    s = TEXT[key].lower()
    i = -1
    for _ in range(occ + 1):
        i = s.find(word.lower(), i + 1)
    i = max(i, 0)
    frac = (i + (len(word) if end else 0)) / len(s)
    return T[key] + DUR[key] * frac


A = {}
A["guess"] = wt("hook", "guess")
A["stakes"] = round(min(2.6, T["hook"] + DUR["hook"]), 3)   # 6 HOURS A NIGHT. ALL DECEMBER. + the bill starts
A["n100"] = wt("string", "100")
A["cut_str"] = max(wt("string", "old"), A["stakes"] + 1.3)  # stamp over the house, then the string close-up
A["w40"] = wt("string", "40")
A["all"] = wt("pull", "all")
A["w4000"] = wt("pull", "4")
A["old40"] = wt("pull", "40")
A["old40"] = max(A["old40"], A["w4000"] + 0.5)
A["n31"] = wt("kwh", "31")
A["k744"] = wt("kwh", "744")
A["avg"] = wt("bill", "average")
A["c18"] = wt("bill", "18")
A["d135"] = wt("bill", "135")
A["swap"] = wt("led", "swap")
A["d25"] = wt("led", "25")
A["house"] = wt("loop", "house")

if __name__ == "__main__":
    for k, _ in LINES:
        print(f"{k:8s} {T[k]:6.2f}  +{DUR[k]:.2f}")
    print("END", END)
    for k, v in A.items():
        print(f"  {k:10s} {v:6.2f}")
