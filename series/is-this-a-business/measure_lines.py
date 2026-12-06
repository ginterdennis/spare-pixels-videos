"""python3 measure_lines.py lines_c13.py -> takes + durations + Whisper word times -> <name>.words.json
Since 6 Dec: if the lines file sets NARRATOR (ethan / adrian / A+), that voice is used, untouched (no tightening,
no tempo-up). Old lines files without NARRATOR keep the old tight A+ takes (vo_tight), for re-renders only."""
import json, sys
import numpy as np
import narrator

f = sys.argv[1]
L = narrator.lines(f)
if getattr(L, "NARRATOR", None):
    narrator.setup(f)
else:
    import vo_tight  # noqa: F401  (legacy A+ cases only)
import voice
from voice import SR

out = {}
for k, text in L.LINES:
    x = voice.say(text)
    voice.hear(x[:SR])
    import librosa
    a = librosa.resample(np.asarray(x, np.float32), orig_sr=SR, target_sr=16000)
    segs, _ = voice._asr.transcribe(a, language="en", beam_size=5, word_timestamps=True)
    words = [[w.word.strip(), round(w.start, 3), round(w.end, 3)] for s in segs for w in s.words]
    out[k] = {"dur": round(len(x) / SR, 3), "text": text, "words": words}
    print(f"{k:8s} {len(x)/SR:5.2f}s  " + " ".join(f"{w}@{s:.2f}" for w, s, _ in words), flush=True)
out["_narrator"] = voice.current() if getattr(L, "NARRATOR", None) else "A+ (tight)"
json.dump(out, open(f.replace(".py", ".words.json"), "w"), indent=1)
