"""078 timing: one source of truth for render.py and audio.py. Line durations and word times come from words.json
(Fish "adrian" takes, untouched; Whisper word timestamps by words.py). About 0.4 s between sentences."""
import json, os, re
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = {"hook": 0.12}
PAD = 0.4
LOOP_PAUSE = 0.40   # after the last line the video lands on frame 0 and the hook line starts again

TEXT = {k: s for k, s in LINES}
_W = {}
_path = os.path.join(HERE, "words.json")
if os.path.isfile(_path):
    _W = json.load(open(_path))


def _norm(w):
    w = w.lower().replace("’", "'").replace("ñ", "n")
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
A["stakes"] = 1.50                                   # A9: cut to the calendar card + SUNDAY NIGHT stamp
for k, w in [("night", ("sunday", "night")), ("geminids", ("sunday", "geminids")), ("n120", ("sunday", "120")),
             ("hour", ("sunday", "hour")), ("earth", ("road", "earth")), ("loop1", ("road", "loop")),
             ("sun1", ("road", "sun")), ("car", ("road", "car")), ("track", ("road", "track")),
             ("gravel", ("road", "gravel")), ("curve1", ("road", "curve")), ("december", ("grit", "december")),
             ("curve2", ("grit", "curve")), ("each", ("grit", "each")), ("grain", ("grit", "grain")),
             ("burns", ("grit", "burns")), ("air", ("grit", "air")), ("trails", ("comet", "trails")),
             ("icy", ("comet", "icy")), ("comets", ("comet", "comets")), ("this", ("comet", "this")),
             ("rock1", ("comet", "rock")), ("asteroid", ("answer", "asteroid")), ("phaethon", ("answer", "called")),
             ("dives", ("answer", "dives")), ("sun2", ("answer", "sun")), ("mercury", ("answer", "mercury")),
             ("pieces", ("answer", "pieces")), ("broke", ("answer", "broke")), ("way", ("answer", "way")),
             ("streak", ("loop", "streak")), ("sunday2", ("loop", "sunday")), ("crumb", ("loop", "crumb")),
             ("rock2", ("loop", "rock"))]:
    A[k] = wt(*w)
A["phaethon"] = wt("answer", "called", end=True) + 0.05
S2 = A["stakes"]                # scene 2: the calendar card (SUNDAY NIGHT, DEC 13)
S2B = A["geminids"] - 0.08      # scene 2b: close-up of Gemini, the radiant, meteors
S3 = T["road"] - 0.12           # scene 3: a car on a loop track, gravel on one curve
S4 = T["grit"] - 0.12           # scene 4: the track becomes Earth's orbit, the grit trail (DECEMBER)
S4B = A["each"] - 0.06          # scene 4b: close-up of the air, grains burning up
S5 = T["comet"] - 0.12          # scene 5: specimen cards: COMET vs ROCK
S6 = T["answer"] - 0.12         # scene 6: Phaethon's orbit inside Mercury's; pieces break off
S7 = T["loop"] - 0.12           # scene 7: back to the sky; every streak is a crumb; into frame 0
T_BACK = END - 0.9

if __name__ == "__main__":
    for k, _ in LINES:
        print(f"{k:8s} {T[k]:6.2f}  +{DUR[k]:.2f}")
    print("END", END)
    for k, v in A.items():
        print(f"  {k:10s} {v:6.2f}")
