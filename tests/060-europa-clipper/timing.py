"""060 timing: one source of truth for render.py and audio.py. Line durations and word times come from words.json
(voice A+ takes, tightened +10 % by vo.py, Whisper word timestamps by words.py)."""
import json, os, re
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = {"hook": 0.12, "news": 0.15, "truck": 0.08, "bounce": 0.15, "earth": 0.12, "fuel": 0.12, "answer": 0.12}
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
A["stakes"] = round(min(2.8, max(2.2, wt("hook", "earth", end=True) + 0.05)), 3)   # 2-3 s beat: punch-in, DEC 3
A["thu"] = wt("news", "thursday")
A["m2000"] = wt("news", "2")                # Whisper splits "2,000" into "2" + ",000"
A["gps"] = wt("news", "gps")
A["throw"] = wt("truck", "throw")
A["truckw"] = wt("truck", "truck")
A["toward"] = wt("truck", "toward")
A["bounces"] = wt("bounce", "bounces")
A["faster"] = wt("bounce", "faster")
A["steals"] = wt("bounce", "steals")
A["earthw"] = wt("earth", "earth")
A["etruck"] = wt("earth", "truck")
A["sun"] = wt("earth", "sun")
A["m67"] = wt("earth", "67")                 # Whisper splits "67,000" into "67" + ",000"
A["launch"] = wt("fuel", "launch")
A["half"] = wt("fuel", "half")
A["fuelw"] = wt("fuel", "fuel")
A["braking"] = wt("fuel", "breaking")        # homophone: Whisper writes "breaking"
A["jupiter"] = wt("fuel", "jupiter")
A["swung"] = wt("answer", "swung")
A["steal"] = wt("answer", "steal")
A["speed"] = wt("answer", "speed")
A["free"] = wt("answer", "free")
S1 = T["truck"] - 0.05          # scene 2: the truck
S2 = T["earth"] - 0.05          # scene 3: Earth is the truck
S3 = T["fuel"] - 0.05           # scene 4: the fuel
S4 = T["answer"] - 0.05         # scene 5: the swing (runs into frame 0)
T_BACK = END - 0.85

if __name__ == "__main__":
    for k, _ in LINES:
        print(f"{k:8s} {T[k]:6.2f}  +{DUR[k]:.2f}")
    print("END", END)
    for k, v in A.items():
        print(f"  {k:10s} {v:6.2f}")
