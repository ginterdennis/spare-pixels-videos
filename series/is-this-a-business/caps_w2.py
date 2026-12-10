""""Worth paying for?" episode 2: the narrator cues (shared with audio_w2.py) and the A8 word-by-word captions.
python3 caps_w2.py -> src/w2caps.json: chunks of 1-3 words with Whisper word times of the final voice track
(each take is placed at its cue time unchanged, so take-relative Whisper times + cue = track times;
verify_caps_w2.py re-checks them against Whisper on the rendered narration). Built like caps_c13.py."""
import json, re
import narrator

LINES_FILE = "lines_w2.py"
NUMW = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten".split()) if w != "one"}


def _mod():
    return narrator.lines(LINES_FILE)


def load_lines():
    return _mod().LINES


def cues(T, TX):
    return [
        (0.0, TX["hook"]),
        (T["b0"], TX["diy"]),
        (T["c0"], TX["pro"]),
        (T["e0"], TX["even"]),
        (T["f0"], TX["twist"]),
    ]


def display_words(raw):
    """Whisper words [w, s, e] -> display words [text, s, e, ends_phrase]."""
    out = []
    i = 0
    while i < len(raw):
        w, s, e = raw[i]
        nxt = raw[i + 1][0] if i + 1 < len(raw) else ""
        if w.lower().strip(".,") == "break" and nxt.lower().strip(".,").startswith("even"):   # "break" "even" -> "break-even"
            out.append(["break-even", s, raw[i + 1][2], nxt.endswith((",", "."))]); i += 2; continue
        if w.lower().strip(".,") in ("dollars", "dollar") and out and re.fullmatch(r"\$?\d+", out[-1][0]):
            out[-1][0] = "$" + out[-1][0].lstrip("$"); out[-1][2] = e; out[-1][3] = w.endswith((",", ".")); i += 1; continue
        punct = w.endswith((",", ".", "!", "?"))
        core = re.sub(r"^[^\w$]+|[^\w%]+$", "", w)
        core = NUMW.get(core.lower(), core)
        out.append([core, s, e, punct])
        i += 1
    for w in out[1:]:                                       # Whisper starts a new sentence mid-line ("minutes. So if")
        if w[0] not in ("I",) and w[0][:1].isalpha():
            w[0] = w[0].lower()
    if out:
        out[0][0] = out[0][0][:1].upper() + out[0][0][1:]
    return out


def build(placed, W, keys, T):
    spec_all = getattr(_mod(), "CHUNKS", {})
    caps = []
    for (t0, text), k in zip(placed, keys):
        if k == "hook":
            continue                                        # the big hook card is the caption for the hook line
        words = [[w, t0 + s, t0 + e, p] for w, s, e, p in display_words(W[k]["words"])]
        spec = spec_all[k]
        n = sum(spec)
        if len(words) > n and words[n - 1][3]:              # Whisper adds a word after the line's last word (a breath)
            print(f"  {k}: dropping trailing {[w[0] for w in words[n:]]} (not in the line)")
            words = words[:n]
        if n != len(words):
            raise SystemExit(f"CHUNKS[{k!r}] = {spec} but Whisper gives {len(words)} display words: {[w[0] for w in words]}")
        parts, i = [], 0
        for m in spec:
            parts.append(words[i:i + m]); i += m
        for ch in parts:
            caps.append({"at": round(ch[0][1] - 0.05, 3), "end": round(ch[-1][2], 3),
                         "words": [{"w": w, "t": round(s, 3)} for w, s, e, p in ch], "line": k})
    for i, c in enumerate(caps):
        nxt = caps[i + 1]["at"] if i + 1 < len(caps) else T["cardOut"] - 0.05
        same = i + 1 < len(caps) and caps[i + 1]["line"] == c["line"]
        c["until"] = round(nxt if same else min(nxt, c["end"] + 0.3), 3)
    return [{"at": c["at"], "until": c["until"], "words": c["words"]} for c in caps]


if __name__ == "__main__":
    narrator.setup(LINES_FILE)                              # Fish "ethan", the same takes audio_w2.py uses
    from voice import place
    T = json.load(open("src/w2.json"))
    W = json.load(open("lines_w2.words.json"))
    LINES = load_lines()
    TX = dict(LINES)
    placed = place(cues(T, TX), end=T["end"], max_late=0.4)
    keys = [next(k for k, v in LINES if v == text) for _, text in placed]
    caps = build(placed, W, keys, T)
    json.dump(caps, open("src/w2caps.json", "w"), indent=1)
    for c in caps:
        print(f"{c['at']:6.2f}-{c['until']:6.2f}  " + " ".join(w["w"] for w in c["words"]))
