"""063 timing: one source of truth for render.py and audio.py. Line durations and word times come from words.json
(voice A+ takes, tightened +10 % by vo.py, Whisper word timestamps by words.py)."""
import json, os, re
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = {"hook": 0.06, "inv": 0.14, "news": 0.16, "trick": 0.10, "hand": 0.16, "stars": 0.16, "close": 0.10}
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


def words_abs():
    """Every spoken word with absolute start/end (for the burned-in captions), line by line."""
    out = []
    for k, _ in LINES:
        if k in _W:
            out.append((k, [(w, T[k] + s, T[k] + e) for w, s, e in _W[k]["words"]]))
    return out


A = {}
A["stakes"] = round(min(1.5, max(1.0, wt("inv", "invisible") + 0.02)), 3)   # A9: stakes beat <= 1.5 s
A["nolight"] = wt("inv", "no")
A["week"] = wt("news", "week")
A["gaia"] = wt("news", "gaia")
A["n23"] = wt("news", "23")
A["trick"] = wt("trick", "trick")
A["spin"] = wt("trick", "spin")
A["glow"] = wt("trick", "glow")
A["string"] = wt("trick", "string")
A["dark"] = wt("trick", "dark")
A["hand"] = wt("hand", "hand")
A["circling"] = wt("hand", "circling")
A["tracked"] = wt("stars", "tracked")
A["billion"] = wt("stars", "billion")
A["nothing"] = wt("stars", "nothing")
A["closest"] = wt("close", "closest")
A["suns"] = wt("close", "sons")           # homophone: Whisper writes "sons"
A["crushed"] = wt("close", "crushed")
A["m37"] = wt("close", "37")
A["ly650"] = wt("loop", "650")
A["know"] = wt("loop", "know")
S1 = T["news"] - 0.05           # scene 2: the galaxy map, 23 new
S2 = T["trick"] - 0.05          # scene 3: the glow stick
S3 = T["stars"] - 0.05          # scene 4: a star circling nothing
S4 = T["close"] - 0.05          # scene 5: the black hole, 10 Suns, 37 miles
S5 = T["loop"] - 0.05           # scene 6: back to the field, the answer, into frame 0
T_BACK = END - 0.9

if __name__ == "__main__":
    for k, _ in LINES:
        print(f"{k:8s} {T[k]:6.2f}  +{DUR[k]:.2f}")
    print("END", END)
    for k, v in A.items():
        print(f"  {k:10s} {v:6.2f}")
