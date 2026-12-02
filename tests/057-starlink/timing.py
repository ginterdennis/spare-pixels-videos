"""057 timing: one source of truth for render.py and audio.py. Line durations and word times come from words.json
(voice A+ takes, tightened +10 % by vo.py, Whisper word timestamps by words.py)."""
import json, os, re
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = {"hook": 0.12, "num": 0.15, "why": 0.08, "old": 0.12, "low": 0.1, "catch": 0.1, "answer": 0.15}
PAD = 0.2
LOOP_PAUSE = 0.3    # after the last line the video lands on frame 0 and the hook line starts again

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
A["stakes"] = round(min(2.8, max(2.2, wt("hook", "company", end=True) + 0.05)), 3)   # 2-3 s beat: 2 of 3 dots turn cyan
A["sl"] = wt("num", "startling")   # Whisper hears "Starlink" as "startling" here
A["n11"] = wt("num", "11")
A["old"] = wt("why", "old")
A["m22"] = wt("why", "22")
A["third"] = wt("old", "third")
A["lags"] = wt("old", "lags")
A["half"] = wt("old", "half")
A["lower"] = wt("low", "lower")
A["lag2"] = wt("low", "lag")
A["disap"] = wt("low", "disappears")
A["circle"] = wt("catch", "circle")
A["races"] = wt("catch", "races")
A["mph"] = wt("catch", "17")
A["above"] = wt("answer", "above")
A["thousands"] = wt("answer", "thousands")
S1 = T["why"] - 0.05
S2 = T["low"] - 0.05
S3 = T["answer"] - 0.05
T_BACK = END - 0.85

if __name__ == "__main__":
    for k, _ in LINES:
        print(f"{k:8s} {T[k]:6.2f}  +{DUR[k]:.2f}")
    print("END", END)
    for k, v in A.items():
        print(f"  {k:10s} {v:6.2f}")
