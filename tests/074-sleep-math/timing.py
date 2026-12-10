"""Timing: one source of truth for the Remotion scenes (rm/src/timing.json) and audio.py.
Line durations and word times come from words.json (voice A+ takes, Whisper word timestamps)."""
import json, os, re
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
GAP = {"hook": 0.45, "doubled": 0.6, "under": 0.6, "anchor": 0.55, "settle": 0.85}   # scene changes; 0.4 between sentences
TAIL = 1.6
TEXT = {k: s for k, s in LINES}
_W = json.load(open(os.path.join(HERE, "words.json"))) if os.path.isfile(os.path.join(HERE, "words.json")) else {}

DUR = {k: (_W[k]["dur"] if k in _W else 0.33 * len(s.split()) + 0.3) for k, s in LINES}
T, t = {}, 0.15
for k, _ in LINES:
    T[k] = round(t, 3)
    t += DUR[k] + GAP.get(k, 0.4)
END = round(T["end"] + DUR["end"] + TAIL, 2)


def _n(w):
    w = w.lower().replace("’", "'")
    w = re.sub(r"(\d)-(\d)", r"\1 \2", w)
    return re.sub(r"[^a-z0-9]", "", w)


def words(k):
    """the SCRIPT's words with times from Whisper (aligned; unmatched words are interpolated)"""
    script = TEXT[k].split()
    if k not in _W:
        step = (DUR[k] - 0.3) / len(script)
        return [[w, round(T[k] + 0.1 + i * step, 3), round(T[k] + 0.1 + (i + 1) * step, 3)] for i, w in enumerate(script)]
    import difflib
    heard = _W[k]["words"]
    a = [_n(w) for w in script]
    b = [_n(w[0]) for w in heard]
    st = [None] * len(script)
    en = [None] * len(script)
    for blk in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        tag, i1, i2, j1, j2 = blk
        if tag == "equal" or (tag == "replace" and j2 > j1):
            for n, i in enumerate(range(i1, i2)):
                j0 = j1 + (n * (j2 - j1)) // (i2 - i1)
                j9 = j1 + ((n + 1) * (j2 - j1) - 1) // (i2 - i1)
                st[i], en[i] = heard[j0][1], heard[max(j0, j9)][2]
    for i in range(len(script)):                       # fill gaps by interpolation
        if st[i] is None:
            prev = en[i - 1] if i and en[i - 1] is not None else 0.0
            nxt = next((st[j] for j in range(i + 1, len(script)) if st[j] is not None), DUR[k] - 0.1)
            st[i], en[i] = prev, max(prev + 0.05, (prev + nxt) / 2)
    return [[w, round(T[k] + s0, 3), round(T[k] + e0, 3)] for w, s0, e0 in zip(script, st, en)]


GOOD = {"which", "because", "and", "but", "so", "until", "is", "has", "that", "for", "at", "even"}
STICKY_AFTER = {"the", "a", "an", "your", "to", "of", "per", "on", "at", "just", "only", "every", "that", "this"}


def _cost(chunk, nxt):
    txt = " ".join(w[0] for w in chunk)
    c = (len(txt) - 24) ** 2 * 0.02 + (200 if len(txt) > 32 else 0) + max(0, 12 - len(txt)) * 6
    if nxt is not None:
        last, first = chunk[-1][0].lower().strip(",.?!"), nxt[0].lower()
        if re.fullmatch(r"[\d.]+", last):
            c += 40                                     # "sleep 9 | hours", "7 | to 9"
        if last in STICKY_AFTER:
            c += 40
        if first in ("of", "hours", "hour", "to"):
            c += 25
        if first in GOOD:
            c -= 8
    return c


def captions():
    """phrase chunks: every clause (up to , . ? !) split where it reads best, about 20 characters a chunk"""
    out = []
    for k, _ in LINES:
        ws = words(k)
        clauses, cur = [], []
        for w in ws:
            cur.append(w)
            if re.search(r"[.,?!]$", w[0]):
                clauses.append(cur); cur = []
        if cur:
            clauses.append(cur)
        # merge a tiny clause ("all day,") into its neighbour when both fit on one line
        merged = []
        for c in clauses:
            if merged and len(" ".join(w[0] for w in merged[-1] + c)) <= 30 and (len(c) <= 2 or len(merged[-1]) <= 2):
                merged[-1] = merged[-1] + c
            else:
                merged.append(c)
        for c in merged:
            n = len(c)
            best = [(0.0, [])] + [(1e9, None)] * n          # DP over split points
            for j in range(1, n + 1):
                for i in range(j):
                    if best[i][1] is None:
                        continue
                    cost = best[i][0] + _cost(c[i:j], c[j] if j < n else None)
                    if cost < best[j][0]:
                        best[j] = (cost, best[i][1] + [(i, j)])
            for i, j in best[n][1]:
                chunk = c[i:j]
                out.append({"k": k, "text": " ".join(w[0] for w in chunk), "t0": chunk[0][1], "t1": chunk[-1][2]})
    for a, b in zip(out, out[1:]):                      # hold each chunk until the next one starts
        a["t1"] = round(b["t0"], 3) if b["t0"] - a["t1"] < 0.6 else round(a["t1"] + 0.3, 3)
    out[-1]["t1"] = round(out[-1]["t1"] + 0.3, 3)
    return out


if __name__ == "__main__":
    data = {"fps": 30, "end": END, "T": T, "D": DUR, "W": {k: words(k) for k, _ in LINES}, "cap": captions()}
    json.dump(data, open(os.path.join(HERE, "rm/src/timing.json"), "w"), indent=0)
    for k, _ in LINES:
        print(f"{k:8s} {T[k]:6.2f}  {DUR[k]:5.2f}")
    print("END", END, "| real words:", sorted(_W))
