"""Voice A+ takes with long inner pauses shortened (Chatterbox leaves up to ~1.9 s of silence mid-line).
Import this BEFORE using voice.say/measure/narrate: it patches voice.say so every caller gets tight takes."""
import sys
sys.path.insert(0, "/home/claude/kit")
import numpy as np
import voice
voice.use("ethan")                       # Fish Official Ethan (user, 10 Dec); Fish takes are never tightened

SR = voice.SR
_orig_say = voice.say
KEEP = {}                                 # per-line pause overrides (none)
MAX_PAUSE = 0.6                           # cap only glitch-long silences (Chatterbox can leave ~1.9 s); keep natural pauses
TEMPO = 1.0                               # normal speed (narration-rules.md)


def tighten(x, keep=MAX_PAUSE, thr=0.035):
    hop = int(0.01 * SR)
    n = len(x) // hop
    rms = np.sqrt(np.mean(x[: n * hop].reshape(n, hop) ** 2, axis=1))
    silent = rms < thr * (np.max(np.abs(x)) or 1)
    out, i, last = [], 0, 0
    while i < n:
        if silent[i]:
            j = i
            while j < n and silent[j]:
                j += 1
            run = (j - i) * hop
            if i > 0 and j < n and run > keep * SR:
                cut0 = i * hop + int(keep * SR / 2)
                cut1 = j * hop - int(keep * SR / 2)
                seg = x[last:cut0].copy()
                fade = int(0.02 * SR)
                seg[-fade:] *= np.linspace(1, 0, fade)
                out.append(seg)
                last = cut1
                nxt = x[cut1:cut1 + fade]
                x = x.copy(); x[cut1:cut1 + fade] = nxt * np.linspace(0, 1, len(nxt))
            i = j
        else:
            i += 1
    out.append(x[last:])
    return np.concatenate(out).astype(np.float32)


def speed(x, tempo=TEMPO):
    import subprocess
    r = subprocess.run(["ffmpeg", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", f"atempo={tempo}", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-"],
                       input=np.asarray(x, np.float32).tobytes(), capture_output=True, check=True)
    y = np.frombuffer(r.stdout, np.float32).copy()
    return y / (np.max(np.abs(y)) or 1)


_cache = {}


def say(text, check=True, tries=5):
    if text not in _cache:
        _cache[text] = speed(tighten(_orig_say(text, check=check, tries=tries), keep=KEEP.get(text, MAX_PAUSE) * TEMPO))
    return _cache[text]


# voice.say = say   # no tightening or tempo change (claude/narration-rules.md)


# Whisper writes "kilometers" as "km" and "CO2" in several ways: compare them as the same word
_orig_words = voice._words
_ALIAS = {"kilometers": "km", "kilometer": "km", "kilometres": "km", "kilometre": "km", "tonnes": "tons",
          "fifteen": "15", "eighteen": "18", "wakeup": "wake", "bedtimes": "bedtime"}


def _words(s):
    import re as _re
    out = []
    s = _re.sub(r"(?<=\d),(?=\d{3})", "", s)          # "175,000" == "175000"; kit/voice.py handles "$"
    s = _re.sub(r"(\d)\.(\d)", r"\1 point \2", s)        # "1.7" == "one point seven"
    s = _re.sub(r"(\d)\s?-\s?(\d)", r"\1 to \2", s)        # "7-9" == "7 to 9"
    s = _re.sub(r"(?i)\ba week\b", "awake", s)               # Whisper hears "awake" as "a week"
    s = s.replace("-", " ")                                 # "wake-up" == "wake up"
    s = _re.sub(r"(?i)(\d{4})\s?'s\b", r"\1s", s)      # "1950's" / "1950 's" == "1950s"
    s = _re.sub(r"(?i)\bnineteen[\s-]fifties\b", "1950s", s)
    s = _re.sub(r"(?i)\bone hundred (and )?thirty\b", "130", s)
    s = _re.sub(r"(?i)\bone[\s-]thirty\b", "130", s)
    for w in _orig_words(s.replace("%", " percent")):
        out.append(_ALIAS.get(w, w))
    return out


voice._words = _words
