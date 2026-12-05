"""066 timing: one source of truth for render.py and audio.py. Line durations and word times come from words.json
(voice A+ takes, tightened +10 % by vo.py, Whisper word timestamps by words.py)."""
import json, os, re
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = {"hook": 0.03, "old": 0.08, "tree": 0.08, "ear": 0.08, "check": 0.06, "mark": 0.10, "answer": 0.10}
PAD = 0.2
LOOP_PAUSE = 0.28   # after the last line the video lands on frame 0 and the hook line starts again

TEXT = {k: s for k, s in LINES}
_W = {}
_path = os.path.join(HERE, "words.json")
if os.path.isfile(_path):
    _W = json.load(open(_path))


def _norm(w):
    w = w.lower().replace("’", "'")
    w = re.sub(r"(\d{4})'s", r"\1s", w)
    return re.sub(r"[^a-z0-9]", "", w)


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
A["n40"] = wt("old", "40")
A["stakes"] = round(min(1.5, max(1.0, A["n40"] + 0.02)), 3)    # A9: stakes beat <= 1.5 s
A["not"] = wt("old", "not")
A["close"] = wt("old", "close")
A["tree"] = wt("tree", "tree")
A["grows"] = wt("tree", "grows")
A["ring"] = wt("tree", "ring")
A["year"] = wt("tree", "year")
A["too"] = wt("ear", "too")
A["stone"] = wt("ear", "stone")
A["ear"] = wt("ear", "ear")
A["count"] = wt("check", "count")
A["nuclear"] = wt("check", "nuclear")
A["fifties"] = wt("check", "1950s")
A["marked"] = wt("mark", "marked")
A["alive"] = wt("mark", "alive")
A["rings"] = wt("mark", "rings")
A["years"] = wt("mark", "years")
A["n130"] = wt("answer", "130")
A["hatched"] = wt("answer", "hatched")
A["titanic"] = wt("answer", "titanic")
A["most"] = wt("loop", "most")
A["n90"] = wt("loop", "90")
A["guess"] = wt("loop", "guess")
S2 = T["tree"] - 0.05           # scene 2: a tree's rings
S3 = T["ear"] - 0.05            # scene 3: the fish's head, x-ray, the ear stone
S4 = T["check"] - 0.05          # scene 4: the stone's slice + the carbon-14 chart
S5 = T["answer"] - 0.05         # scene 5: back to the fish, 130, most over 90, into frame 0
T_BACK = END - 0.9

if __name__ == "__main__":
    for k, _ in LINES:
        print(f"{k:8s} {T[k]:6.2f}  +{DUR[k]:.2f}")
    print("END", END)
    for k, v in A.items():
        print(f"  {k:10s} {v:6.2f}")
