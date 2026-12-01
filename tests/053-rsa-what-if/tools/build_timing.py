"""Place the narration lines on a timeline, build captions from Whisper word times, write
src/timing.json and public/voice.wav. With --estimate, fake word times from the script (for layout checks)."""
import glob, json, sys, re
import numpy as np
import soundfile as sf
sys.path.insert(0, "/home/claude/voice")
from voice import norm, SR
import os
SR = int(os.environ.get("VSR", SR))
VOUT = os.environ.get("VOUT", "/home/claude/voice/out")

V = "/home/claude/voice"
script = json.load(open(f"{V}/script.json"))
CAPS = {
    "L01": "A rumor says AI just broke | the lock on your bank account.",
    "L02": "It spread so fast, | Germany's cyber agency started checking.",
    "N03": "There's no proof yet. | But what if it's true?",
    "L03": "That lock is called RSA. | It guards your bank, | your email, | your online shopping.",
    "L04": "Multiplying two giant prime numbers? | Easy.",
    "L05": "Working backwards to find them? | One normal computer would need | longer than the age of the universe.",
    "N06": "Now imagine an AI found a shortcut | that does it in minutes.",
    "N07": "First, fake websites. | Scammers could pose as your bank, | and your browser | would still show the lock.",
    "N08": "Fake updates. | Your laptop or phone | could install malware | that looks officially signed.",
    "N09": "Fake emails that pass security checks, | from almost any company's address.",
    "N10": "And some old messages | hackers recorded years ago | could suddenly be opened.",
    "N11": "The fix already exists: | new quantum-safe locks. | But swapping every lock on the internet | takes years.",
    "L12": "So, is your bank's lock broken? | Nobody has shown that. | But the next rumor | will sound just like this.",
}
if os.environ.get("HUMAN"):
    CAPS.update({'L02': "It spread so fast | that Germany's cyber agency started checking.", 'L03': 'That lock is called RSA. | It guards your bank, | your email, | and your online shopping.', 'L04': "Multiplying two giant prime numbers? | That's easy.", 'N07': 'First, fake websites. | Scammers could pose as your bank account, | and your browser | would still show the lock.', 'N10': 'And some old messages | that hackers recorded years ago | could suddenly be opened.'})
GAP_AFTER = {"L01": 0.12, "L02": 0.25, "N03": 0.35, "L03": 0.18, "L04": 0.12, "L05": 0.30, "N06": 0.40,
             "N07": 0.25, "N08": 0.25, "N09": 0.25, "N10": 0.35, "N11": 0.35, "L12": 0.0}
START, TAIL, FPS = 0.10, 0.70, 30
estimate = "--estimate" in sys.argv

report = {}
for f in glob.glob(f"{VOUT}/report_*.json"):
    report.update(json.load(open(f)))


def compress_pauses(wav, maxp=0.42, thr_db=-38):
    """shorten silences longer than maxp seconds (inside a line) to maxp; return wav and a time-map function"""
    hop = int(0.01 * SR)
    fr = np.array([np.sqrt(np.mean(wav[i:i + hop] ** 2) + 1e-12) for i in range(0, len(wav), hop)])
    db = 20 * np.log10(fr / (fr.max() + 1e-12))
    quiet = db < thr_db
    cuts, i = [], 0
    while i < len(quiet):
        if quiet[i]:
            j = i
            while j < len(quiet) and quiet[j]:
                j += 1
            if i > 0 and j < len(quiet) and (j - i) * 0.01 > maxp:
                keep = maxp / 2
                a, b = (i * 0.01 + keep), (j * 0.01 - keep)
                cuts.append((a, b))
            i = j
        else:
            i += 1
    out, last = [], 0
    for a, b in cuts:
        out.append(wav[last:int(a * SR)]); last = int(b * SR)
    out.append(wav[last:])
    new = np.concatenate(out)

    def tmap(x):
        sh = 0.0
        for a, b in cuts:
            if x >= b:
                sh += b - a
            elif x > a:
                return a - sh
        return x - sh
    return new, tmap, cuts


def norm_words_with_times(words):
    out = []
    for w, a, b in words:
        parts = norm(w).split()
        if not parts:
            continue
        step = (b - a) / len(parts)
        for i, p in enumerate(parts):
            out.append((p, a + i * step, a + (i + 1) * step))
    return out


def chunks(text, maxw=6):
    if "|" in text:
        return [p.split() for p in text.split("|")]
    toks = text.split()
    phrases, cur = [], []
    for t in toks:
        cur.append(t)
        if re.search(r"[.?!,]$", t):
            phrases.append(cur); cur = []
    if cur:
        phrases.append(cur)
    # glue one-word phrases ("So,") onto the next one
    merged = []
    carry = []
    for ph in phrases:
        ph = carry + ph; carry = []
        if len(ph) < 2:
            carry = ph
        else:
            merged.append(ph)
    if carry:
        merged[-1] += carry
    out = []
    for ph in merged:
        k = -(-len(ph) // maxw)
        size = -(-len(ph) // k)
        for i in range(0, len(ph), size):
            out.append(ph[i:i + size])
    # glue a lone trailing word onto the chunk before it
    fixed = []
    for c in out:
        if len(c) == 1 and fixed and len(fixed[-1]) < maxw + 1:
            fixed[-1] += c
        else:
            fixed.append(c)
    return fixed

t = START
lines = {}
voice = np.zeros(int(SR * 150), dtype=np.float32)
for ln in script["lines"]:
    i = ln["id"]
    if estimate or i not in report:
        nw = len(norm(ln["text"]).split())
        dur = nw / 3.6
        nws = [(w, k * dur / nw, (k + 1) * dur / nw) for k, w in enumerate(norm(ln["text"]).split())]
        wav = None
    else:
        wav, sr = sf.read(f"{VOUT}/{i}.wav", dtype="float32")
        wav, tmap, cuts = compress_pauses(wav)
        if cuts:
            print(f"{i}: shortened pauses {[(round(a, 2), round(b - a, 2)) for a, b in cuts]}")
        dur = len(wav) / SR
        nws = [(w, tmap(a), tmap(b)) for w, a, b in norm_words_with_times(report[i]["words"])]
    # map caption tokens onto normalized spoken words
    caps, k = [], 0
    for ch in chunks(CAPS[i]):
        toks = []
        for tok in ch:
            n = max(1, len(norm(tok).split()))
            seg = nws[k:k + n] if k < len(nws) else [nws[-1]]
            toks.append({"w": tok, "s": round(t + seg[0][1], 3), "e": round(t + seg[-1][2], 3)})
            k += n
        caps.append({"toks": toks, "s": toks[0]["s"], "e": toks[-1]["e"]})
    if k != len(nws):
        print(f"WARN {i}: caption words {k} vs spoken {len(nws)}")
    if wav is not None:
        s0 = int(t * SR); voice[s0:s0 + len(wav)] += wav
    lines[i] = {"start": round(t, 3), "end": round(t + dur, 3), "caps": caps}
    t += dur + GAP_AFTER[i] * float(os.environ.get("GAPSCALE", "1"))

total = t + TAIL
frames = int(round(total * FPS))
total = frames / FPS
json.dump({"fps": FPS, "frames": frames, "total": total, "lines": lines}, open("/home/claude/rsa/src/timing.json", "w"), indent=1)
if not estimate:
    sf.write("/home/claude/rsa/public/voice.wav", voice[: int(total * SR)], SR)
print(f"total {total:.2f}s, {frames} frames; starts:", {k: v["start"] for k, v in lines.items()})
