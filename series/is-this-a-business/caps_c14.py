"""Case 14: the narrator cues (shared with audio_c14p1.py) and the A8 word-by-word captions.
python3 caps_c14.py -> src/c14caps.json: chunks of 1-3 words with Whisper word times of the final voice track
(each take is placed at its cue time unchanged, so take-relative Whisper times + cue = track times;
verify_caps_c14.py re-checks them against Whisper on the rendered narration)."""
import json, re, importlib.util

FUNC = {"a", "the", "of", "to", "his", "and", "at", "on", "in", "by", "so", "was", "were", "its", "for", "had", "it", "but"}
NUMW = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten".split()) if w != "one"}  # "one screw" stays a word


def _mod():
    spec = importlib.util.spec_from_file_location("L14", "lines_c14.py")
    L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
    return L


def load_lines():
    return _mod().LINES


def cues(T, TX):
    G2 = _mod().GAP2                                        # as in timing_c14.py
    return [
        (0.0, TX["hook"]),
        (T["b0"], TX["knock"]),
        (T["c0"], TX["visits"]),
        (T["sD"][0] + G2, TX["photos"]),
        (T["e0"], TX["idea"]),
        (T["p0"], TX["pay"]),
    ]


def display_words(raw):
    """Whisper words [w, s, e] -> display words [text, s, e, ends_phrase]."""
    out = []
    i = 0
    while i < len(raw):
        w, s, e = raw[i]
        nxt = raw[i + 1][0] if i + 1 < len(raw) else ""
        if w.lower() == "a" and nxt.lower().startswith(".m"):
            out.append(["AM", s, raw[i + 1][2], nxt.endswith((",", "."))]); i += 2; continue
        if re.fullmatch(r"[ap]\.m\.[,.]?", w.lower()):
            out.append([w[0].upper() + "M", s, e, w.endswith((",", "."))]); i += 1; continue
        if re.fullmatch(r",\d{3}[,.]?", w) and out and re.fullmatch(r"\$?\d+", out[-1][0]):
            out[-1][0] += w.rstrip(",."); out[-1][2] = e; out[-1][3] = w.endswith((",", ".")); i += 1; continue
        if w == "%" and out:
            out[-1][0] += "%"; out[-1][2] = e; i += 1; continue
        if w.lower().strip(".,") in ("dollars", "dollar") and out and re.fullmatch(r"\$?\d+", out[-1][0]):
            out[-1][0] = "$" + out[-1][0].lstrip("$"); out[-1][2] = e; out[-1][3] = w.endswith((",", ".")); i += 1; continue
        punct = w.endswith((",", ".", "!", "?"))
        core = re.sub(r"^[^\w$]+|[^\w%]+$", "", w)
        core = NUMW.get(core.lower(), core)
        out.append([core, s, e, punct])
        i += 1
    if out:
        out[0][0] = out[0][0][:1].upper() + out[0][0][1:]
    return out


def chunk_line(words, max_chars=14, max_words=3):
    chunks, cur = [], []
    for k, (w, s, e, p) in enumerate(words):
        if cur:
            chars = len(" ".join(x[0] for x in cur)) + 1 + len(w)
            gap = s - cur[-1][2]
            if len(cur) >= max_words or chars > max_chars or cur[-1][3] or gap > 0.45:
                chunks.append(cur); cur = []
        cur.append([w, s, e, p])
    if cur:
        chunks.append(cur)
    # never end a chunk on "a", "the", "of", ... when the next chunk can take it
    for k in range(len(chunks) - 1):
        while len(chunks[k]) > 1 and chunks[k][-1][0].lower() in FUNC and not chunks[k][-1][3] and len(chunks[k + 1]) < max_words:
            chunks[k + 1].insert(0, chunks[k].pop())
    return chunks


def build(placed, W, keys, T):
    caps = []
    for (t0, text), k in zip(placed, keys):
        if k == "hook":
            continue                                        # the big hook card is the caption for the hook line
        words = [[w, t0 + s, t0 + e, p] for w, s, e, p in display_words(W[k]["words"])]
        spec = getattr(_mod(), "CHUNKS", {}).get(k)
        if spec:
            if sum(spec) != len(words):
                raise SystemExit(f"CHUNKS[{k!r}] = {spec} but Whisper gives {len(words)} display words: {[w[0] for w in words]}")
            parts, i = [], 0
            for n in spec:
                parts.append(words[i:i + n]); i += n
        else:
            parts = chunk_line(words)
        for ch in parts:
            caps.append({"at": round(ch[0][1] - 0.05, 3), "end": round(ch[-1][2], 3),
                         "words": [{"w": w, "t": round(s, 3)} for w, s, e, p in ch], "line": k})
    for i, c in enumerate(caps):
        nxt = caps[i + 1]["at"] if i + 1 < len(caps) else T["cardOut"] - 0.05
        same = i + 1 < len(caps) and caps[i + 1]["line"] == c["line"]
        c["until"] = round(nxt if same else min(nxt, c["end"] + 0.3), 3)
    return [{"at": c["at"], "until": c["until"], "words": c["words"]} for c in caps]


if __name__ == "__main__":
    import narrator; narrator.setup("lines_c14.py")         # Fish "adrian", the same takes audio_c14p1.py uses
    from voice import place
    T = json.load(open("src/c14p1.json"))
    W = json.load(open("lines_c14.words.json"))
    LINES = load_lines()
    TX = dict(LINES)
    cl = cues(T, TX)
    placed = place(cl, end=T["end"], max_late=0.4)
    keys = [next(k for k, v in LINES if v == text) for _, text in placed]
    caps = build(placed, W, keys, T)
    json.dump(caps, open("src/c14caps.json", "w"), indent=1)
    for c in caps:
        print(f"{c['at']:6.2f}-{c['until']:6.2f}  " + " ".join(w["w"] for w in c["words"]))
