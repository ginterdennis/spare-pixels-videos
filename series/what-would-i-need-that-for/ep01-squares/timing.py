"""Episode 1 timing: one source of truth for render.py and audio.py. Line durations and word times come from
words.json (untouched narrator takes + Whisper word timestamps, words.py). About 0.4 s between sentences."""
import json, os, re
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = 0.4
LOOP_PAUSE = 0.6     # after the last line the video lands on frame 0 and the hook line starts again

TEXT = {k: s for k, s in LINES}
_W = {}
_path = os.path.join(HERE, "words.json")
if os.path.isfile(_path):
    _W = json.load(open(_path))
VOICE = _W.get("_voice", "?")


def _norm(w):
    return re.sub(r"[^a-z0-9]", "", w.lower())


DUR = {}
for k, s in LINES:
    DUR[k] = _W[k]["dur"] if k in _W else 0.36 * len(s.split()) + 0.3

T = {}
t = 0.0
for k, _ in LINES:
    T[k] = round(t, 3)
    t += DUR[k] + GAP
END = round(T["verdict"] + DUR["verdict"] + LOOP_PAUSE, 2)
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
A["squares"] = wt("hook", "squares")
A["drive"] = wt("stakes", "drive")
A["stamp"] = round(min(2.9, max(2.2, T["stakes"] + 0.15)), 3)       # STOP IN TIME? lands as the stakes line starts
A["time"] = wt("stakes", "time")
A["30"] = wt("thirty", "30")
A["brake30"] = wt("thirty", "braking")
A["45"] = wt("thirty", "45")
A["double"] = wt("sixty", "double")
A["60"] = wt("sixty", "60")
A["90"] = wt("sixty", "90")
A["but"] = wt("sixty", "but")
A["180"] = wt("sixty", "180")
A["four"] = wt("why", "four")
A["square"] = wt("why", "square")
A["speed"] = wt("why", "speed")
A["twice"] = wt("energy", "twice")
A["fourE"] = wt("energy", "four")
A["energy"] = wt("energy", "energy")
A["burn"] = wt("energy", "burn")
A["engineers"] = wt("roads", "engineers")
A["sq2"] = wt("roads", "square")
A["see"] = wt("roads", "see")
A["curve"] = wt("roads", "curve")
A["use"] = wt("verdict", "use")
A["drive2"] = wt("verdict", "drive")
A["remember"] = wt("verdict", "remember")

if __name__ == "__main__":
    print("voice", VOICE)
    for k, _ in LINES:
        print(f"{k:8s} {T[k]:6.2f}  +{DUR[k]:.2f}")
    print("END", END)
    for k, v in A.items():
        print(f"  {k:10s} {v:6.2f}")
