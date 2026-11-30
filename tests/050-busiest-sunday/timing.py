"""050 timing: one source of truth for render.py and audio.py. Line durations and word times come from words.json
(voice A+ takes, tightened +10 % by vo.py, Whisper word timestamps by words.py)."""
import json, os, re
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = {"hook": 0.25, "second": 0.25, "thu": 0.3, "out": 0.15, "eat": 0.2, "back": 0.15, "last": 0.3}
PAD = 0.2
LOOP_PAUSE = 0.45    # after the last line the video lands on frame 0 and the hook line starts again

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
A["stakes"] = round(min(2.8, max(2.2, wt("hook", "security", end=True) + 0.05)), 3)   # 2-3 s beat: 3,043,874 slams in
A["n35"] = wt("second", "35")
A["sec"] = wt("second", "second")
A["thu"] = wt("thu", "thanksgiving")
A["half"] = wt("thu", "half")
A["tue"] = wt("out", "tuesday")
A["wed"] = wt("out", "wednesday")
A["table"] = wt("eat", "table")
A["fewer"] = wt("eat", "fewer")
A["monday"] = wt("back", "monday")
A["home"] = wt("back", "home")
A["weekend"] = wt("back", "weekend")
A["sunday"] = wt("last", "sunday")
A["lastw"] = wt("last", "last")
A["same"] = wt("last", "same")

if __name__ == "__main__":
    for k, _ in LINES:
        print(f"{k:8s} {T[k]:6.2f}  +{DUR[k]:.2f}")
    print("END", END)
    for k, v in A.items():
        print(f"  {k:10s} {v:6.2f}")
