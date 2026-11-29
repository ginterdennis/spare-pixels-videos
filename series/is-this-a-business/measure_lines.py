"""python3 measure_lines.py lines_c6.py -> tight A+ takes (vo_tight) + durations + Whisper word times -> <name>.words.json"""
import json, os, sys, importlib.util
import vo_tight  # noqa: F401
import voice, numpy as np
from voice import SR
f = sys.argv[1]
spec = importlib.util.spec_from_file_location("L", f); L = importlib.util.module_from_spec(spec); spec.loader.exec_module(L)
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
json.dump(out, open(f.replace(".py", ".words.json"), "w"), indent=1)
